"""Frame-by-frame renderer (headless-safe replacement for render(animation=True)).

Blender -b scene.blend -P render_frames.py -- <pct> <samples> <out_prefix> <first> <last>

<out_prefix> is a path prefix, e.g. ~/projects/proj/frames/final
Frames are written as <out_prefix>_0001.png ...; existing frames are skipped so a
killed run resumes. Samples apply to EEVEE (taa_render_samples) or Cycles (samples).
"""
import bpy, os, sys, time

a = sys.argv[sys.argv.index("--") + 1:]
pct, samples, prefix, f0, f1 = int(a[0]), int(a[1]), a[2], int(a[3]), int(a[4])
sc = bpy.context.scene
sc.render.resolution_percentage = pct
if sc.render.engine == "CYCLES":
    sc.cycles.samples = samples
else:
    sc.eevee.taa_render_samples = samples
sc.render.image_settings.file_format = "PNG"
os.makedirs(os.path.dirname(prefix) or ".", exist_ok=True)
for f in range(f0, f1 + 1):
    out = f"{prefix}_{f:04d}.png"
    if os.path.exists(out):
        continue
    t = time.time()
    sc.frame_set(f)
    sc.render.filepath = out
    bpy.ops.render.render(write_still=True)
    print("FRAME", f, round(time.time() - t, 1), flush=True)
