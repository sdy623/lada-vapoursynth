# VapourSynth-Demosaic Quick Installation and Usage Guide

## Installation Process

### 1. Install Lada (Core Functionality Package)

```bash
cd lada

# Install PyTorch (CUDA version)
pip install torch torchvision --index-url https://download.pytorch.org/whl/cu118
# Install Lada
pip install -e .
```

### 2. Install VapourSynth Plugin

```bash
cd lada-vapoursynth

# Install plugin (will use the already installed Lada)
pip install -e .
```

### 3. Verify Installation

```bash
# Test Lada
python -c "from lada.lib.frame_restorer import FrameRestorer; print('✓ Lada OK')"

# Test plugin
python -c "import vslada.plugin; print('✓ Plugin OK')"
```

## Usage

### Create VapourSynth Script (demo.vpy)

```python
import vapoursynth as vs
from vapoursynth import core
import vslada.plugin

# Load video
src = core.ffms2.Source("input.mp4")

# Apply mosaic removal
restored = vslada.plugin.Restore(
    clip=src,
    detection_model="lada/model_weights/lada_mosaic_detection_model_v3.1_fast.pt",
    restoration_model="lada/model_weights/lada_mosaic_restoration_model_generic_v1.2.pth",
    device="cuda",
    max_frames=7,
    conf_threshold=0.5,
)

restored.set_output()
```

### Run Script

```bash
# Preview
vspipe demo.vpy -y - | ffplay -

# Render output
vspipe demo.vpy -y - | ffmpeg -i - -c:v libx264 -crf 18 output.mp4
```

## Project Structure

```
lada-vapoursynth/
├── src/
│   └── vslada/
│       ├── __init__.py
│       └── plugin.py          # VapourSynth filter implementation
├── examples/
│   ├── basic_usage.vpy        # Basic example
│   └── advanced_filtering.vpy # Advanced example
├── setup.py                   # Installation configuration
├── install.ps1                # Auto-installation script
├── INSTALL.md                 # Detailed installation instructions
└── README.md                  # Project description

Dependencies:
    lada/                      # Core functionality package (separate repo)
    ├── lib/
    │   ├── frame_restorer.py  # Frame restorer
    │   ├── mosaic_detector.py # Mosaic detector
    │   └── ...
    └── model_weights/         # Model files
```

## Key Points

1. **VapourSynth plugin does not reimplement functionality**:
   - All detection, restoration, and image processing is provided by the Lada package
   - The plugin is just a wrapper for the VapourSynth interface

2. **Dependencies**:
   - `vslada` → `lada` → `torch`, `opencv`, etc.
   - Only need to install Lada once, all dependencies are included

3. **Model Files**:
   - Located at `lada/model_weights`
   - Two files: detection model (.pt) and restoration model (.pth)

## Troubleshooting

### Cannot find lada module
```bash
cd lada
pip install -e .
```

### VapourSynth cannot find plugin
```bash
cd lada-vapoursynth
pip install -e . --force-reinstall --no-deps
```

### CUDA out of memory
Reduce `max_frames` in the script or use `device="cpu"`

---

For complete documentation, see:
- [README.md](README.md) - Project overview
- [INSTALL.md](INSTALL.md) - Detailed installation steps
- [examples/](examples/) - Usage examples
