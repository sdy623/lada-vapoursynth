# VapourSynth Plugin Quick Fix Guide

## Issue: PyAV DLL Load Failed

Current error: `ImportError: DLL load failed while importing _core`

This is because `lada.lib.video_utils` requires PyAV, but PyAV's FFmpeg DLL has compatibility issues.

## Solution

We modified the plugin to **not depend on** `video_utils`, directly using core components instead.

### Step 1: Reinstall Plugin

```bash
cd E:\repos\vapoursynth-demosaic

# Make sure you're in the correct environment
conda activate cv-test

# Reinstall plugin
python -m pip install -e . --force-reinstall --no-deps
```

### Step 2: Test Plugin

```bash
# Run test script
vspipe test_plugin.vpy --info
```

### Step 3: If Issues Persist

#### Option A: Fix PyAV (Recommended)

```bash
# Reinstall PyAV
conda activate cv-test
pip uninstall av -y
pip install av --no-cache-dir

# Or install using conda
conda install -c conda-forge av
```

#### Option B: Use Simplified Plugin (Already Implemented)

The current plugin has been modified to:
- ✅ Directly import `MosaicDetectionModel` (detection)
- ✅ Directly import `basicvsrpp.inference` (restoration)
- ❌ Don't import `frame_restorer` (avoids video_utils)
- ❌ Don't import `video_utils` (avoids PyAV)

This means:
- ✅ Can perform mosaic detection
- ✅ Can perform image restoration
- ⚠️ Need to manually implement frame buffering logic

### Step 4: Test Basic Functionality

Create test script `test_simple.vpy`:

```python
import vapoursynth as vs
vscore = vs.core

# Import plugin (test if it can load)
import vslada.plugin

# Create test clip
blank = vscore.std.BlankClip(width=640, height=480, format=vs.RGB24, length=10)

# Output
blank.set_output()
```

Run:
```bash
vspipe test_simple.vpy --info
```

## Current Plugin Status

### Modified Files
- `src/vslada/plugin.py` - Removed video_utils dependency
- `pyproject.toml` - Fixed configuration conflicts
- Deleted `setup.py` (only using pyproject.toml)

### New Dependency Structure

```
vslada
├── vapoursynth
└── lada
    ├── lada.lib.mosaic_detection_model  ✅ (no PyAV needed)
    └── lada.basicvsrpp.inference        ✅ (no PyAV needed)
```

### For Complete Implementation

If you want full video processing support (frame buffering, temporal processing), there are two options:

1. **Fix PyAV** (Recommended)
   - Reinstall PyAV
   - Or use conda's PyAV package

2. **Reimplement Frame Buffering**
   - Implement directly in VapourSynth plugin
   - Don't depend on Lada's FrameRestorer

## Next Steps

```powershell
# 1. Reinstall plugin
cd E:\repos\vapoursynth-demosaic
python -m pip install -e . --force-reinstall --no-deps

# 2. Test
vspipe test_plugin.vpy --info

# 3. If successful, test with actual video
vspipe examples/advanced_filtering.vpy --info
```

## If Still Failing

Please provide complete error information, including:
1. Which module failed during import
2. Complete traceback
3. Python environment info: `python -c "import sys; print(sys.version)"`
