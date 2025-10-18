import numpy as np
import cv2

def convert_frame_to_yuv(frame: np.ndarray) -> np.ndarray:
    """
    Convert an RGB frame to YUV color space.
    """
    return cv2.cvtColor(frame, cv2.COLOR_RGB2YUV)

def convert_frame_to_rgb(frame: np.ndarray) -> np.ndarray:
    """
    Convert a YUV frame back to RGB color space.
    """
    return cv2.cvtColor(frame, cv2.COLOR_YUV2RGB)

def resize_frame(frame: np.ndarray, width: int, height: int) -> np.ndarray:
    """
    Resize the given frame to the specified width and height.
    """
    return cv2.resize(frame, (width, height), interpolation=cv2.INTER_LINEAR)

def pad_frame(frame: np.ndarray, pad_width: int) -> np.ndarray:
    """
    Pad the frame with a specified width using reflection.
    """
    return np.pad(frame, pad_width=((pad_width, pad_width), (pad_width, pad_width), (0, 0)), mode='reflect')

def unpad_frame(frame: np.ndarray, pad_width: int) -> np.ndarray:
    """
    Remove padding from the frame.
    """
    return frame[pad_width:-pad_width, pad_width:-pad_width]