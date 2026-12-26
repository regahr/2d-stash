"""Every lamp's glow, picture by picture.  python3 checks/glowcheck.py RAW LOOK      (RAW holds A/, B/, C/)
1. Each lamp = one patch of the glass masks of pictures k-1 and k+1 (grown by 6 dots of 270 x 480). Its brightness in the finished picture k
   is held against the mean of k-1 and k+1.
2. Each picture's own glass mask must lie on lime in that picture's render: a mask from another camera does not."""
import glob, os, sys
from multiprocessing import Pool
import numpy as np
from PIL import Image

W, H = 270, 480


def small(path, mode):
    im = Image.open(path); im.draft(mode, (W, H)); return np.asarray(im.convert(mode).resize((W, H), Image.BILINEAR), "f4")


def patches(m):
    """Connected patches of a yes/no picture."""
    left = set(zip(*np.nonzero(m))); out = []
    while left:
        stack = [left.pop()]; part = []
        while stack:
            y, x = stack.pop(); part.append((y, x))
            for q in ((y + 1, x), (y - 1, x), (y, x + 1), (y, x - 1)):
                if q in left: left.remove(q); stack.append(q)
        out.append(part)
    return out


def grow(m, r=6):
    out = m.copy()
    for d in range(1, r + 1):
        out[d:] |= m[:-d]; out[:-d] |= m[d:]
    m2 = out.copy()
    for d in range(1, r + 1):
        out[:, d:] |= m2[:, :-d]; out[:, :-d] |= m2[:, d:]
    return out


def one(job):
    k, raws, masks, look = job
    pics = [small(f"{look}/l{i:04d}.jpg", "L") for i in (k - 1, k, k + 1)]
    near = [small(masks[i], "L") > 90 for i in (k - 1, k + 1)]
    bad = []
    for part in patches(grow(near[0] & near[1])):
        ys, xs = zip(*part)
        if len(part) < 60: continue
        a, b, c = (float(p[ys, xs].mean()) for p in pics)
        d = b - (a + c) / 2
        if d < -4 and abs(a - c) < 4: bad.append((round(d, 1), int(np.mean(xs) * 4), int(np.mean(ys) * 4)))
    m = small(masks[k], "L") > 90; share = -1.
    if m.sum() >= 12:
        rgb = small(raws[k], "RGB"); r, g, bl = rgb[..., 0], rgb[..., 1], rgb[..., 2]
        lime = (g > 120) & (g > bl * 1.25) & (g >= r * .92)
        share = float(lime[grow(m, 2) & m].mean())
    return k, bad, share


if __name__ == "__main__":
    rawroot, look = sys.argv[1], sys.argv[2]
    raws, masks = {}, {}
    for stage, lo, hi in (("A", 0, 105), ("B", 105, 270), ("C", 270, 1062)):
        for p in glob.glob(f"{rawroot}/{stage}/f????.jpg"):
            i = int(os.path.basename(p)[1:5])
            if lo <= i < hi: raws[i] = p; masks[i] = os.path.join(os.path.dirname(p), "mg" + os.path.basename(p)[1:])
    print("pictures", len(raws), "masks", len(masks))
    with Pool(5) as pool: rows = sorted(pool.map(one, [(k, raws, masks, look) for k in sorted(raws) if k - 1 in raws and k + 1 in raws], 8))
    drops = [(k, round(k / 30, 2), bad) for k, bad, _ in rows if bad]
    off = [(k, round(k / 30, 2), round(s, 2)) for k, _, s in rows if 0 <= s < .35]
    print("lamps that drop against both neighbours (picture, second, [levels, x, y]):", len(drops))
    for d in drops[:14]: print("  ", d[0], d[1], d[2][:4])
    print("masks not lying on lime (picture, second, share):", len(off), off[:12])
