"""The film, picture by picture. Local, or on a rented card (see the README):
  blender -b --factory-startup -P film.py -- OUT SAMPLES PERCENT F0 F1 [STEP]      (ENGINE=EEVEE|CYCLES, default CYCLES)
  python3 film.py post RAW OUT            grade, grain and words on every raw picture, saved 360x640
Picture i is the moment i/30. env: ONLY=12,40  CHECK_ONLY=1  CYCLES_DEVICE=METAL|CUDA|OPTIX|NONE"""
import sys, os, time
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE)); sys.dont_write_bytecode = True


def render(out, samples, pct, f0, f1, step=1):
    import bpy, camlight as C, scene as S
    engine = os.environ.get('ENGINE', 'CYCLES')
    sc = S.Scene(); C.setup(engine, pct, samples)
    only = [int(x) for x in os.environ.get('ONLY', '').split(',') if x]
    frames = only or range(f0, f1, step)
    print('@@ ready', engine, flush=True)
    for i in frames:
        png = Path(out) / ('f%04d.png' % i)
        t0 = time.time(); sc.apply(i / 30)
        if os.environ.get('CHECK_ONLY') or png.exists(): continue
        bpy.context.scene.render.filepath = str(png.with_suffix('.part.png'))
        bpy.ops.render.render(write_still=True)
        os.replace(png.with_suffix('.part.png'), png)               # never a half picture under the real name
        print('@@', i, '%.2fs' % (time.time() - t0), flush=True)


def post(raw, out):
    import numpy as np, words as W
    from PIL import Image
    out.mkdir(parents=True, exist_ok=True)
    dark = []
    for p in sorted(raw.glob('f????.png')):
        i = int(p.stem[1:]); q = out / (p.stem + '.jpg')
        if q.exists() and q.stat().st_mtime > p.stat().st_mtime: continue
        im = W.overlay(W.finish(Image.open(p)), i / 30).resize((360, 640), Image.LANCZOS)
        m = float(np.asarray(im, np.float32).mean())
        if m < 40: dark.append((i, round(m)))
        im.save(q, quality=93)
    print('post done; pictures darker than 40 of 255:', dark)


if __name__ == '__main__':
    if 'post' in sys.argv[1:2]: post(Path(sys.argv[2]), Path(sys.argv[3]))
    else:
        a = sys.argv[sys.argv.index('--') + 1:]
        render(a[0], int(a[1]), int(a[2]), *map(int, a[3:]))
