# A simple self-test script for the vslada VapourSynth plugin
import vapoursynth as vs
from vapoursynth import vscore

# Test importing the plugin
try:
    import vslada.plugin as vslada
    print("✓ Import successful")
except Exception as e:
    print(f"✗ Import failed: {e}")
    import traceback
    traceback.print_exc()
    # Even on failure, output a clip to avoid VapourSynth errors
    blank = vscore.std.BlankClip(width=640, height=480, format=vs.RGB24, length=10)
    blank.set_output()
    raise

# Create a test clip (black frames)
blank = vscore.std.BlankClip(
    width=640,
    height=480,
    format=vs.RGB24,
    length=100,
    fpsnum=30,
    fpsden=1
)

print("✓ Created test clip")

# Test if filter function is available
if hasattr(vslada, 'Restore'):
    print("✓ lada.Restore function is available")
else:
    print("✗ lada.Restore function is not available")

print("\nPlugin test completed")
print("Usage: restored = lada.Restore(clip, detection_model=..., restoration_model=...)")

# Set output to avoid VapourSynth errors
blank.set_output()
