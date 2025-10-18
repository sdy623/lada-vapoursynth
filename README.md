# lada on vapoursynth

🎬 **VapourSynth plugin** for real-time video mosaic removal, based on the [Lada](https://github.com/ladaapp/lada) project.

## ✨ Features

- 🔍 **Automatic Detection**: Uses YOLO deep learning model to automatically detect mosaics
- 🎨 **High-Quality Restoration**: Video restoration based on BasicVSR++
- ⚡ **Real-time Processing**: Optimized frame processing pipeline
- 🚀 **GPU Acceleration**: CUDA acceleration support
- 📦 **Simple Integration**: Directly uses all Lada functionality

## Architecture

```
vapoursynth-demosaic (VapourSynth wrapper)
    └── lada (core functionality package)
        ├── Mosaic Detection (YOLO)
        ├── Video Restoration (BasicVSR++)
        ├── All dependencies (PyTorch, OpenCV, etc.)
        └── All utility functions
```

**Important**: This plugin is a lightweight wrapper for Lada. It does not reimplement any functionality, but simply adapts Lada's features to the VapourSynth interface.

## 📋 System Requirements

- Python 3.11+
- VapourSynth R61+
- NVIDIA GPU (recommended)
- CUDA 11.8+ (if using GPU)

## 🚀 Quick Installation

```bash
# 1. Install Lada
cd lada
pip install torch torchvision --index-url https://download.pytorch.org/whl/cu118
pip install -r packaging/requirements-cli.txt
pip install -e .

# 2. Install VapourSynth plugin
cd lada-vapoursynth
pip install -e .
```

For detailed installation instructions, see [INSTALL.md](INSTALL.md)

## 💡 Usage Example

``` python
import vapoursynth as vs
from vapoursynth import vscore
import vslada.plugin

# Load video
src = core.ffms2.Source("input.mp4")

# Apply mosaic removal (using Lada's models)
restored = vslada.plugin.Restore(
    clip=src,
    detection_model="lada/model_weights/lada_mosaic_detection_model_v3.1_fast.pt",
    restoration_model="lada/model_weights/lada_mosaic_restoration_model_generic_v1.2.pth",
    device="cuda",
    max_frames=7,
)

restored.set_output()
```

### Running

```bash
# Preview
vspipe basic_usage.vpy -y - | ffplay -

# Render
vspipe basic_usage.vpy -y - | ffmpeg -i - output.mp4
```

## 📦 Dependencies

This plugin depends on the Lada package, which provides:

- ✅ Mosaic detection model (YOLO)
- ✅ Video restoration model (BasicVSR++)
- ✅ All image/video processing utilities
- ✅ All required dependencies (PyTorch, OpenCV, etc.)

**No need to install these dependencies separately!**


## 📚 Documentation

- [Installation Guide](INSTALL.md) - Detailed installation steps
- [Usage Examples](examples/) - More example scripts
- [Lada Project](https://github.com/ladaapp/lada) - Core functionality implementation

## ❓ FAQ

### Can't find lada module?

```bash
# Make sure Lada is installed
cd lada
pip install -e .
```

### CUDA out of memory?

Reduce the `max_frames` parameter or use CPU:

```python
restored = vslada.plugin.Restore(
    # ... other parameters
    max_frames=3,  # Reduce frame count
    device="cpu",  # Or use CPU
)
```

### How to update?

```bash
# Update Lada
cd lada
git pull && pip install -e . --upgrade

# Update plugin
cd vapoursynth-demosaic
git pull && pip install -e . --upgrade --no-deps
```

## 🤝 Contributing

Contributions are welcome! This project is divided into two parts:

- **Core Functionality**: Submit to [Lada](https://github.com/ladaapp/lada)
- **VapourSynth Integration**: Submit to this repository

## 📄 License

Apache License - See [LICENSE](LICENSE) for details

## 🙏 Acknowledgments

- [Lada Project](https://github.com/ladaapp/lada) - Core functionality implementation
- [VapourSynth](https://github.com/vapoursynth/vapoursynth) - Video processing framework
- [BasicVSR++](https://github.com/ckkelvinchan/BasicVSR_PlusPlus) - Video restoration model
- [Ultralytics](https://github.com/ultralytics/ultralytics) - YOLO detection model

---