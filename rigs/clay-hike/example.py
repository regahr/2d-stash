"""One still for each scene, from nothing to a sheet.  python3 example.py OUTDIR
Needs Blender 4.3 (BLENDER=/path/to/blender), numpy and Pillow. CYCLES_DEVICE=CUDA|METAL for a graphics card."""
import os, subprocess, sys
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.dont_write_bytecode = True
import post

# scene -> (stage, film picture number)
SCENES = {"lake shore": ("A", 20), "woods": ("B", 150), "gap and log": ("B", 228), "storm ridge": ("C", 312), "lantern field": ("C", 630), "night camp": ("C", 975)}


def main(out):
    out = os.path.abspath(out); raw, look = f"{out}/raw", f"{out}/look"
    spans = {}
    for stage, n in SCENES.values(): spans.setdefault(stage, []).append(f"{n}-{n + 1}")
    env = dict(os.environ, RANGES=";".join(f"{s}:{','.join(v)}" for s, v in spans.items()), PYTHONDONTWRITEBYTECODE="1")
    subprocess.run([os.environ.get("BLENDER", "blender"), "-b", "--factory-startup", "--python-exit-code", "1",
                    "-P", f"{HERE}/build2.py", "--", raw, os.environ.get("SAMPLES", "16"), ",".join(spans)], env=env, check=True)
    post.look(raw, look, 1)
    sheet = Image.new("RGB", (360 * 3, 640 * 2), (0, 0, 0))
    for i, (_stage, n) in enumerate(SCENES.values()):
        sheet.paste(Image.open(f"{look}/l{n:04d}.jpg").resize((360, 640), Image.LANCZOS), (360 * (i % 3), 640 * (i // 3)))
    sheet.save(f"{out}/scenes.jpg", quality=90)
    print(f"{out}/scenes.jpg")


if __name__ == "__main__":
    main(sys.argv[1])
