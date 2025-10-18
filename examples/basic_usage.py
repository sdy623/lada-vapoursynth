import vapoursynth as vs
import vslada.plugin as vslada
core = vs.core

# Load your demosaic filter plugin
core.std.LoadPlugin("path/to/your/plugin.dll")

# Example input video
input_video = core.ffms2.Source("path/to/your/input_video.mp4")

# Apply the demosaic filter
demosaiced_video = vslada.Restore(input_video)

# Output the result
output = core.std.Output(demosaiced_video, "path/to/your/output_video.mp4")

# Run the script
core.std.Save(output)