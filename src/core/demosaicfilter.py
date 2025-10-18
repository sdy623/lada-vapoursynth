import vapoursynth as vs
import numpy as np
from typing import Callable


class DemosaicFilter:
    """Wrapper that applies a given model per-frame and returns a VideoNode.

    The provided `model` may be:
      - a callable that accepts a numpy HxWx3 uint8 RGB array and returns the
        restored numpy array, or
      - an object exposing `get_frame(n)` which returns either a vapoursynth
        VideoFrame or a numpy array for frame index n.
    """

    def __init__(self, clip: vs.VideoNode, model: object):
        self.clip = clip
        self.model = model

    def _vs_frame_to_numpy(self, frame: vs.VideoFrame) -> np.ndarray:
        # Assumes planar RGB (RGB24)
        r = np.asarray(frame[0])
        g = np.asarray(frame[1])
        b = np.asarray(frame[2])
        return np.stack([r, g, b], axis=2)

    def _numpy_to_vs_frame(self, arr: np.ndarray, template: vs.VideoFrame) -> vs.VideoFrame:
        out = template.copy()
        np.copyto(np.asarray(out[0]), arr[:, :, 0])
        np.copyto(np.asarray(out[1]), arr[:, :, 1])
        np.copyto(np.asarray(out[2]), arr[:, :, 2])
        return out

    def _process_numpy(self, arr: np.ndarray) -> np.ndarray:
        """Process an RGB numpy frame with the provided model (callable)."""
        # If model is callable, call it
        if callable(self.model):
            out = self.model(arr)
            if isinstance(out, np.ndarray):
                return out.astype(np.uint8)
            raise TypeError("Model callable must return a numpy.ndarray")

        # If model has get_frame(n) we can't call it here because we don't have n,
        # the caller should use get_frame via selector. This helper is for
        # pure-callable usage only.
        raise TypeError("Model is not callable; use an object exposing get_frame(n) instead")

    def get_frame(self, n: int) -> vs.VideoFrame:
        """Return the restored frame for frame index n as a vapoursynth VideoFrame.

        This function supports two model styles:
          - object.get_frame(n) -> VideoFrame or numpy array
          - callable(numpy_frame) -> numpy array
        """
        src = self.clip.get_frame(n)

        # If model exposes get_frame, prefer that (allows FrameRestorer-like objects)
        if hasattr(self.model, 'get_frame') and callable(getattr(self.model, 'get_frame')):
            try:
                result = self.model.get_frame(n)
            except TypeError:
                # Some implementations may expect (n, template) or similar; try passing template
                try:
                    result = self.model.get_frame(n, src)
                except Exception as e:
                    raise

            # If the model returned a vapoursynth frame, pass it through
            if isinstance(result, vs.VideoFrame):
                return result

            # If the model returned a numpy array, convert
            if isinstance(result, np.ndarray):
                return self._numpy_to_vs_frame(result.astype(np.uint8), src)

            # Unknown return type
            raise TypeError("model.get_frame returned unsupported type")

        # Otherwise, convert src to numpy and call callable model
        arr = self._vs_frame_to_numpy(src)
        out_arr = self._process_numpy(arr)
        return self._numpy_to_vs_frame(out_arr, src)


def demosaic(clip: vs.VideoNode, model: object) -> vs.VideoNode:
    """Create a VapourSynth VideoNode that applies the given model per-frame.

    Usage:
      - If you have a Lada `FrameRestorer`/`DemosaicFilter`-like object with
        `get_frame(n)`, pass it as `model` and it will be called per-frame.
      - If you have a simple callable that accepts a numpy array and returns
        a numpy array, pass that callable as `model`.
    """
    core = vs.core

    # Ensure clip is RGB24 (planar)
    if clip.format.id != vs.RGB24:
        clip = core.resize.Bicubic(clip, format=vs.RGB24)

    wrapper = DemosaicFilter(clip, model)

    out = core.std.ModifyFrame(clip=clip, clips=clip, selector=lambda n, f: wrapper.get_frame(n))
    return out
