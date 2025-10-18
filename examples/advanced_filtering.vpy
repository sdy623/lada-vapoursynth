# VapourSynth Lada - Advanced Filtering Example
# This script demonstrates how to use Lada's VapourSynth plugin for video demosaicing

import vapoursynth as vs
from vapoursynth import vscore
import vslada.plugin as vslada

# Load source video
src = vscore.ffms2.Source(r"path\to\your\video.mp4")

# Apply mosaic removal filter
# Using Lada project's model files
restored = vslada.Restore(
    clip=src,
    detection_model="lada/model_weights/lada_mosaic_detection_model_v3.1_fast.pt",
    restoration_model="lada/model_weights/lada_mosaic_restoration_model_generic_v1.2.pth",
    device="cuda",  # or "cpu"
    max_frames=7,   # Time window size (3-30)
    conf_threshold=0.5,  # Detection confidence threshold
    pad_mode="reflect",  # Padding mode
)

# Optional: Apply additional post-processing filters
# For example, slight sharpening
sharpened = vscore.std.Convolution(restored, matrix=[0, -1, 0, -1, 5, -1, 0, -1, 0])

# Output the final result
sharpened.set_output()