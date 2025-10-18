"""
VapourSynth Plugin for Lada Demosaic

Based on lada.lib.frame_restorer.FrameRestorer implementation
Wraps Lada's mosaic detection and restoration into VapourSynth filters
"""
import vapoursynth as vs
import numpy as np
import torch
import cv2
from typing import Callable

# Import Lada core components (avoid video_utils to bypass PyAV dependency)
try:
    from lada.lib.mosaic_detection_model import MosaicDetectionModel
    from lada.basicvsrpp.inference import load_model, get_default_gan_inference_config, inference
    from lada.lib import mask_utils, image_utils
except ImportError as e:
    print(f"Error importing Lada modules: {e}")
    print("Please install Lada: cd E:\\repos\\lada && pip install -e .")
    raise


class DemosaicFilter:
    """
    VapourSynth demosaic filter class
    
    Based on FrameRestorer core logic:
    - _restore_clip_frames(): Use BasicVSR++ to restore video clips
    - _restore_frame(): Blend restored clips back into original frames
    """
    def __init__(self, clip: vs.VideoNode, detection_model: str, restoration_model: str, 
                 device: str = "cuda", max_clip_length: int = 7, 
                 conf_threshold: float = 0.25, pad_mode: str = "zero"):
        """
        Initialize demosaic filter
        
        Args:
            clip: VapourSynth video node
            detection_model: YOLO detection model path (.pt)
            restoration_model: BasicVSR++ restoration model path (.pth)
            device: Device ("cuda" or "cpu")
            max_clip_length: Temporal window size (current version duplicates single frame)
            conf_threshold: Detection confidence threshold
            pad_mode: Padding mode
        """
        self.clip = clip
        self.device = device if torch.cuda.is_available() else "cpu"
        self.max_clip_length = max_clip_length
        self.conf_threshold = conf_threshold
        self.pad_mode = pad_mode
        
        print(f"Loading models on {self.device}")
        
        # Load detection model (ref: frame_restorer.load_models)
        self.detection_model = MosaicDetectionModel(
            detection_model, 
            self.device, 
            classes=[0],  # Only NSFW mosaics (class id=0)
            conf=conf_threshold
        )
        
        # Load restoration model
        self.restoration_model_name = "basicvsrpp"
        config = get_default_gan_inference_config()
        self.restoration_model = load_model(config, restoration_model, self.device)
        self.pad_mode = "zero"  # BasicVSR++ uses zero padding
        
        print("Models loaded successfully")
    
    def _process_frame(self, n: int, f: vs.VideoFrame) -> vs.VideoFrame:
        """
        Process a single frame (VapourSynth callback)
        
        Args:
            n: Frame number
            f: Input VapourSynth frame
            
        Returns:
            Processed VapourSynth frame
        """
        # Convert VapourSynth frame to numpy array (H, W, 3), RGB, uint8
        frame_array = self._vs_frame_to_numpy(f)
        
        # Restore the frame
        restored_frame = self._restore_single_frame(frame_array)
        
        # Convert back to VapourSynth frame
        return self._numpy_to_vs_frame(restored_frame, f)
    
    def _vs_frame_to_numpy(self, frame: vs.VideoFrame) -> np.ndarray:
        """
        Convert VapourSynth frame to numpy array
        
        Args:
            frame: VapourSynth frame (RGB24 planar format)
            
        Returns:
            numpy array (H, W, 3), RGB, uint8
        """
        r = np.asarray(frame[0])
        g = np.asarray(frame[1])
        b = np.asarray(frame[2])
        return np.stack([r, g, b], axis=2)
    
    def _numpy_to_vs_frame(self, array: np.ndarray, template: vs.VideoFrame) -> vs.VideoFrame:
        """
        Convert numpy array back to VapourSynth frame
        
        Args:
            array: numpy array (H, W, 3), RGB, uint8
            template: Template frame (for copying attributes)
            
        Returns:
            VapourSynth frame
        """
        out_frame = template.copy()
        np.copyto(np.asarray(out_frame[0]), array[:, :, 0])
        np.copyto(np.asarray(out_frame[1]), array[:, :, 1])
        np.copyto(np.asarray(out_frame[2]), array[:, :, 2])
        return out_frame
    
    def _restore_clip_frames(self, images: list) -> list:
        """
        Restore video clip (multiple frames)
        Ref: FrameRestorer._restore_clip_frames
        
        Args:
            images: List[np.ndarray], each element shape (H, W, 3), RGB uint8
            
        Returns:
            List[np.ndarray], restored images
        """
        return inference(self.restoration_model, images, self.device)
    
    def _restore_frame_with_clips(self, frame: np.ndarray, restored_clips: list) -> np.ndarray:
        """
        Restore mosaic regions in frame using restored clips
        Ref: FrameRestorer._restore_frame
        
        Args:
            frame: Original frame (H, W, 3), RGB uint8
            restored_clips: List of (clip_img, clip_mask, orig_clip_box, orig_crop_shape, pad_after_resize)
            
        Returns:
            Restored frame
        """
        frame = frame.copy()  # Avoid modifying original frame
        
        for clip_img, clip_mask, orig_clip_box, orig_crop_shape, pad_after_resize in restored_clips:
            # Remove padding (restore to size after resize)
            clip_img = image_utils.unpad_image(clip_img, pad_after_resize)
            clip_mask = image_utils.unpad_image(clip_mask, pad_after_resize)
            
            # Resize back to original crop size
            clip_img = image_utils.resize(clip_img, orig_crop_shape[:2])
            clip_mask = image_utils.resize(clip_mask, orig_crop_shape[:2], interpolation=cv2.INTER_NEAREST)
            
            # Blend back to original frame (with feathered edges)
            t, l, b, r = orig_clip_box
            blend_mask = mask_utils.create_blend_mask(clip_mask)
            blended_img = (
                frame[t:b+1, l:r+1, :] * (1 - blend_mask[..., None]) + 
                clip_img * (blend_mask[..., None])
            ).clip(0, 255).astype(np.uint8)
            frame[t:b+1, l:r+1, :] = blended_img
            
        return frame
    
    def _restore_single_frame(self, frame: np.ndarray) -> np.ndarray:
        """
        Restore a single frame
        
        Simplified version: No temporal context, processes single frame only
        (Future enhancement: buffer neighboring frames for true temporal processing)
        
        Args:
            frame: RGB24 format frame data (H, W, 3), uint8
            
        Returns:
            Restored frame
        """
        # Step 1: Use detection model to find mosaic regions
        # Ref: MosaicDetector: preprocess -> inference -> postprocess
        frames_batch = self.detection_model.preprocess([frame])
        inference_results = self.detection_model.inference(frames_batch)
        results = self.detection_model.postprocess(inference_results, frames_batch, [frame])
        
        if results is None or len(results) == 0:
            return frame
        if results[0].boxes is None or len(results[0].boxes) == 0:
            return frame
        
        # Step 2: Process detection results
        boxes = results[0].boxes
        detections = []
        for box in boxes:
            x1, y1, x2, y2 = map(int, box.xyxy[0].cpu().numpy())
            conf = float(box.conf[0])
            if conf >= self.conf_threshold:
                detections.append((x1, y1, x2, y2, conf))
        
        if not detections:
            return frame
        
        # Step 3: Create restoration clips for each detection
        restored_clips = []
        for x1, y1, x2, y2, conf in detections:
            # Crop mosaic region
            crop = frame[y1:y2, x1:x2].copy()
            orig_crop_shape = crop.shape
            
            # Resize and pad to 256x256 (ref: MosaicDetector processing)
            target_size = 256
            h, w = crop.shape[:2]
            
            # Scale while maintaining aspect ratio
            scale = target_size / max(h, w)
            new_h, new_w = int(h * scale), int(w * scale)
            crop_resized = image_utils.resize(crop, (new_h, new_w))
            
            # Apply padding to 256x256 (ref: MosaicDetector)
            crop_padded, pad_after_resize = image_utils.pad_image(
                crop_resized, 
                target_size,  # max_height
                target_size,  # max_width
                mode=self.pad_mode
            )
            
            # Create mask (all white = entire region needs restoration)
            mask = np.ones((target_size, target_size), dtype=np.uint8) * 255
            
            # Prepare image sequence for restoration
            # BasicVSR++ requires minimum 3 frames; current version duplicates single frame
            images = [crop_padded] * max(3, self.max_clip_length)
            
            # Call restoration model
            try:
                restored_images = self._restore_clip_frames(images)
                middle_idx = len(restored_images) // 2
                restored_clip = restored_images[middle_idx]
            except Exception as e:
                print(f"Restoration failed: {e}")
                restored_clip = crop_padded
            
            # Save restoration result
            restored_clips.append((
                restored_clip,           # clip_img
                mask,                    # clip_mask
                (y1, x1, y2-1, x2-1),   # orig_clip_box (t, l, b, r)
                orig_crop_shape,         # orig_crop_shape
                pad_after_resize         # pad_after_resize
            ))
        
        # Step 4: Blend restored content back to original frame
        restored_frame = self._restore_frame_with_clips(frame, restored_clips)
        return restored_frame

def demosaic_filter(
    clip: vs.VideoNode,
    detection_model: str,
    restoration_model: str,
    device: str = "cuda",
    max_frames: int = 7,
    conf_threshold: float = 0.25,
    pad_mode: str = "zero"
) -> vs.VideoNode:
    """
    VapourSynth mosaic removal filter main function
    
    Based on Lada project's FrameRestorer implementation
    
    Args:
        clip: Input VapourSynth video node
        detection_model: Mosaic detection model path (YOLO .pt file)
        restoration_model: Mosaic restoration model path (BasicVSR++ .pth file)
        device: Device ("cuda" or "cpu")
        max_frames: Temporal window size (current version: single-frame processing, duplicated N times)
        conf_threshold: Detection confidence threshold (0.0-1.0)
        pad_mode: Padding mode ("zero" recommended for BasicVSR++)
        
    Returns:
        Restored video node
    
    Usage example:
        import vsdemosaic.plugin as demosaic
        restored = demosaic.Restore(
            clip,
            detection_model="path/to/detection.pt",
            restoration_model="path/to/restoration.pth"
        )
    """
    core = vs.core
    
    # Ensure input is RGB24 format
    if clip.format.id != vs.RGB24:
        clip = core.resize.Bicubic(clip, format=vs.RGB24)
    
    # Create filter instance
    filter_instance = DemosaicFilter(
        clip, detection_model, restoration_model, 
        device, max_frames, conf_threshold, pad_mode
    )
    
    # Apply filter using ModifyFrame
    out_clip = core.std.ModifyFrame(
        clip=clip, 
        clips=[clip], 
        selector=filter_instance._process_frame
    )
    
    return out_clip


# Export main function for VapourSynth
# Usage: import vsdemosaic.plugin as demosaic; demosaic.Restore(clip, ...)
Restore = demosaic_filter
