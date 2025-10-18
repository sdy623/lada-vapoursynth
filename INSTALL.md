# VapourSynth-Demosaic Installation Guide

This plugin is a VapourSynth wrapper for the Lada project, designed for real-time video mosaic removal.

## 📋 Prerequisites

1. **Python 3.11+**
2. **VapourSynth R61+**
3. **NVIDIA GPU** (recommended, optional)
4. **CUDA 11.8+** (if using GPU)

## 🚀 Installation Steps

### Method 1: Local Development Installation (Recommended)

If you already have the Lada project source code:

```bash
# 1. First install the Lada package
cd E:\repos\lada
pip install -e .

# 2. Then install the VapourSynth plugin
cd lada-vapoursynth
pip install -e .
```

### Method 2: Manual Installation

#### Step 1: Install VapourSynth

```bash
# Download and install VapourSynth
# https://github.com/vapoursynth/vapoursynth/releases

# Verify installation
python -c "import vapoursynth; print(vapoursynth.__version__)"
```

#### Step 2: Install Lada Package

```bash
cd lada

# Install all Lada dependencies
pip install torch torchvision --index-url https://download.pytorch.org/whl/cu118
pip install -r packaging/requirements-cli.txt

# Install Lada
pip install -e .
```

#### Step 3: Install VapourSynth Plugin

```bash
cd lada-vapoursynth

# Install plugin (depends on Lada)
pip install -e .
```

#### Step 4: Verify Installation

```bash
# Test if Lada is working properly
python -c "from lada.lib.frame_restorer import FrameRestorer; print('Lada OK')"

# Test VapourSynth plugin
python -c "import vapoursynth as vs; core = vs.core; import vslada.plugin; print('Plugin OK')"
```

## 📥 Prepare Model Files

The plugin requires Lada's model files:

```bash
# Ensure Lada's model directory exists
cd lada
dir model_weights

# Should contain the following files:
# - lada_mosaic_detection_model_v3.1_fast.pt
# - lada_mosaic_restoration_model_generic_v1.2.pth
```

If you don't have the model files, download them from the Lada project's Release page.

## 💡 Usage Example

Create a VapourSynth script `test.vpy`:

```python
import vapoursynth as vs
from vapoursynth import core
import vslada.plugin

# Load video
src = core.ffms2.Source("input.mp4")

# Apply mosaic removal filter
# Use Lada's model paths
restored = vslada.plugin.Restore(
    clip=src,
    detection_model="lada/model_weights/lada_mosaic_detection_model_v3.1_fast.pt",
    restoration_model="lada/model_weights/lada_mosaic_restoration_model_generic_v1.2.pth",
    device="cuda",
    max_frames=7,
    conf_threshold=0.5,
)

# Output
restored.set_output()
```

### Running the Script

```bash
# Preview
vspipe test.vpy -y - | ffplay -

# Render output
vspipe test.vpy -y - | ffmpeg -i - -c:v libx264 -crf 18 output.mp4
```

## 🔧 Dependency Structure

```
lada-vapoursynth
└── vapoursynth (>=61)
└── lada (locally installed)
    ├── torch (>=2.0.0)
    ├── torchvision (>=0.15.0)
    ├── numpy (>=1.24.0)
    ├── opencv-python (>=4.8.0)
    ├── Pillow (>=10.0.0)
    ├── ultralytics (>=8.0.0)
    └── ... (other Lada dependencies)
```

**Important**: This plugin does **not** reinstall these dependencies, but directly uses the functionality provided by the Lada package.

## ❓ FAQ

### Q: Cannot find lada module

```powershell
# Ensure Lada is installed
cd E:\repos\lada
pip install -e .

# Verify
python -c "import lada; print(lada.__file__)"
```

### Q: VapourSynth cannot find plugin

```powershell
# Check if plugin is in Python path
python -c "import sys; print('\n'.join(sys.path))"

# Reinstall plugin
cd E:\repos\vapoursynth-demosaic
pip install -e . --force-reinstall --no-deps
```

### Q: CUDA out of memory

Reduce the `max_frames` parameter in your script:

```python
restored = vslada.plugin.Restore(
    clip=src,
    # ... other parameters
    max_frames=3,  # Reduce to 3 frames
)
```

Or use CPU:

```python
restored = vslada.plugin.Restore(
    clip=src,
    # ... other parameters
    device="cpu",
)
```

### Q: How to update?

```powershell
# Update Lada
cd E:\repos\lada
git pull
pip install -e . --upgrade

# Update plugin
cd E:\repos\vapoursynth-demosaic
git pull
pip install -e . --upgrade --no-deps
```

## 🧪 Testing Installation

```powershell
# Run test suite
cd E:\repos\vapoursynth-demosaic
pytest tests/
```

## 📚 More Resources

- [Lada Project](https://github.com/ladaapp/lada)
- [VapourSynth Documentation](https://www.vapoursynth.com/doc/)
- [Report Issues](https://github.com/ladaapp/vapoursynth-demosaic/issues)

## 🔄 Uninstallation

```powershell
# Uninstall plugin
pip uninstall vapoursynth-demosaic

# If needed, also uninstall Lada
pip uninstall lada
```

---

**Note**: This plugin is a lightweight wrapper for Lada. All core functionality (detection, restoration, model loading, etc.) is provided by the Lada package.
