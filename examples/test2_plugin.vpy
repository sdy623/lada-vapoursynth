import vapoursynth as vs
import havsfunc as haf
import mvsfunc as mvf
import vslada.plugin as vslada

VIDEO_FILE_PATH = r""
vscore = vs.core
input = VIDEO_FILE_PATH
START_FRAME = 0
END_FRAME = 1000

src8 = vscore.lsmas.LWLibavSource(input)
vscore.std.SetFieldBased(src8, 0)
cliped = vscore.std.Trim(src8, START_FRAME, END_FRAME)

haf.SMDegrain(cliped, tr=2,thSAD=500,thSADC=200,RefineMotion=True,pel=2,truemotion=False,hpad=16,vpad=16)

res = vslada.Restore(
    clip=cliped,
    detection_model="lada/model_weights/lada_mosaic_detection_model_v3.1_fast.pt",
    restoration_model="lada/model_weights/lada_mosaic_restoration_model_generic_v1.2.pth",
    device="cuda",
    max_frames=7,
    conf_threshold=0.25,  # Using lower threshold to detect more mosaics
    pad_mode="zero",  # BasicVSR++ recommends zero padding
)

# Output the restored result
res.set_output()

# Optional: Output the original clip for comparison
# cliped.set_output(1)