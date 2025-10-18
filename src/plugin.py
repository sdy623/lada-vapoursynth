import vapoursynth as vs
from vapoursynth import core
from .core.demosaicfilter import DemosaicFilter

def demosaic(input_clip, model_path, detection_threshold=0.5):
    """
    Apply the demosaic filter to the input clip.

    Parameters:
        input_clip (vs.VideoNode): The input video clip.
        model_path (str): Path to the model used for restoration.
        detection_threshold (float): Threshold for mosaic detection.

    Returns:
        vs.VideoNode: The processed video clip with mosaics removed.
    """
    # Create an instance of the DemosaicFilter
    demosaic_filter = DemosaicFilter(model_path, detection_threshold)
    
    # Apply the filter to the input clip
    return demosaic_filter.process(input_clip)

# Register the plugin with VapourSynth
core.demosaic = demosaic