"""Small shared geometry: bezier paths to polygons, masks, blur, noise, and the command line. No randomness between runs."""
import argparse, math, os, re
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

W, H = 1080, 1920


def path(d, n=14):
    """SVG path (M L Q C Z, absolute) -> list of point arrays"""
    out, cur, p, cmd, start = [], [], (0, 0), None, (0, 0)
    tok = re.findall(r'[MLQCZ]|-?\d*\.?\d+(?:e-?\d+)?', d)
    i = 0
    def num():
        nonlocal i
        x, y = float(tok[i]), float(tok[i + 1]); i += 2
        return (x, y)
    while i < len(tok):
        if tok[i] in 'MLQCZ': cmd = tok[i]; i += 1
        if cmd == 'M':
            if len(cur) > 1: out.append(np.array(cur))
            p = start = num(); cur = [p]; cmd = 'L'
        elif cmd == 'L':
            p = num(); cur.append(p)
        elif cmd == 'Q':
            a, b = num(), num()
            for u in np.linspace(0, 1, n)[1:]:
                v = 1 - u
                cur.append((v * v * p[0] + 2 * v * u * a[0] + u * u * b[0], v * v * p[1] + 2 * v * u * a[1] + u * u * b[1]))
            p = b
        elif cmd == 'C':
            a, b, c = num(), num(), num()
            for u in np.linspace(0, 1, n)[1:]:
                v = 1 - u
                cur.append(tuple(v ** 3 * p[k] + 3 * v * v * u * a[k] + 3 * v * u * u * b[k] + u ** 3 * c[k] for k in (0, 1)))
            p = c
        elif cmd == 'Z':
            cur.append(start); p = start; cmd = None
    if len(cur) > 1: out.append(np.array(cur))
    return out


def P(d, n=14): return path(d, n)[0]


def ellipse(cx, cy, rx, ry, rot=0, n=48):
    a = np.linspace(0, 2 * math.pi, n)
    return xf(np.c_[rx * np.cos(a), ry * np.sin(a)], cx, cy, rot)


def rect(x, y, w, h): return np.array([(x, y), (x + w, y), (x + w, y + h), (x, y + h), (x, y)], float)


def xf(pts, dx=0, dy=0, rot=0, pivot=(0, 0), sx=1):
    """turn (degrees) around pivot, then move"""
    a = math.radians(rot); c, s = math.cos(a), math.sin(a)
    q = np.asarray(pts, float) * (sx, 1) - pivot
    return np.c_[q[:, 0] * c - q[:, 1] * s + pivot[0] + dx, q[:, 0] * s + q[:, 1] * c + pivot[1] + dy]


def limb(a, m, b, r0, r1, n=18, cap=True):
    """a soft limb from a through near m to b, radius r0 to r1 -> polygon"""
    a, m, b = map(np.array, (a, m, b))
    c = 2 * m - (a + b) / 2
    u = np.linspace(0, 1, n)[:, None]
    mid = (1 - u) ** 2 * a + 2 * (1 - u) * u * c + u ** 2 * b
    tg = np.gradient(mid, axis=0); tg /= np.linalg.norm(tg, axis=1)[:, None] + 1e-9
    nr = np.c_[-tg[:, 1], tg[:, 0]]
    r = (r0 + (r1 - r0) * u[:, 0])[:, None]
    L, R = mid + nr * r, mid - nr * r
    def arc(c_, frm, rad):
        a0 = math.atan2(frm[1], frm[0])
        return np.array([c_ + rad * np.array((math.cos(a0 - k), math.sin(a0 - k))) for k in np.linspace(0, math.pi, 10)])
    return np.vstack([L, arc(b, nr[-1], r1), R[::-1], arc(a, -nr[0], r0), L[:1]])


def bbox(polys, pad=4):
    a = np.vstack(polys)
    x0, y0 = np.floor(a.min(0) - pad).astype(int); x1, y1 = np.ceil(a.max(0) + pad).astype(int)
    return max(0, x0), max(0, y0), min(W, x1), min(H, y1)


def mask(polys, box, ss=2):
    """union of polygons as 0..1 coverage inside box (None when the box is off the picture)"""
    x0, y0, x1, y1 = box
    if x1 <= x0 or y1 <= y0: return None
    im = Image.new('L', ((x1 - x0) * ss, (y1 - y0) * ss), 0)
    d = ImageDraw.Draw(im)
    for p in polys:
        d.polygon([tuple(v) for v in (np.asarray(p) - (x0, y0)) * ss], fill=255)
    if ss > 1: im = im.resize((x1 - x0, y1 - y0), Image.BOX)
    return np.asarray(im, np.float32) / 255


def blur(a, r):
    im = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))
    return np.asarray(im.filter(ImageFilter.GaussianBlur(r)), np.float32) / 255


def noise(cell, seed, w=1024, h=1024, sx=1):
    """tileable-enough value noise 0..1"""
    r = np.random.RandomState(seed)
    gw, gh = max(2, int(w / (cell * sx))), max(2, int(h / cell))
    g = r.rand(gh, gw).astype(np.float32)
    g = np.pad(g, 2, mode='wrap')
    im = Image.fromarray(g, 'F').resize((int(w * (gw + 4) / gw), int(h * (gh + 4) / gh)), Image.BICUBIC)
    ox, oy = int(2 * w / gw), int(2 * h / gh)
    return np.clip(np.asarray(im, np.float32)[oy:oy + h, ox:ox + w], 0, 1)


def sample(tile, box, off=(0, 0)):
    """the part of a noise tile under box, fixed to the point off (so it travels with a moving shape)"""
    x0, y0, x1, y1 = box
    ys = (np.arange(y0, y1) - int(round(off[1]))) % tile.shape[0]
    xs = (np.arange(x0, x1) - int(round(off[0]))) % tile.shape[1]
    return tile[ys[:, None], xs[None, :]]


def run(picture, set_step=None, steps=(), pics={}, hold=1):
    """picture(t) -> PIL image 1080x1920. --step n (or 7a) stops after making step n. --all holds each drawing for `hold` frames."""
    ap = argparse.ArgumentParser()
    ap.add_argument('--t', type=float, default=2.3)
    ap.add_argument('--out', default='still.png')
    ap.add_argument('--all', metavar='DIR')
    ap.add_argument('--from', dest='a', type=int, default=0)
    ap.add_argument('--to', type=int, default=120)
    ap.add_argument('--step', help='1 to %d, or a picture name like %s' % (len(steps), ', '.join(pics)))
    args = ap.parse_args()
    t = args.t
    if args.step:
        t = pics.get(args.step, t)
        set_step(int(args.step.rstrip('abc')))
    if args.all:
        os.makedirs(args.all, exist_ok=True)
        last = None
        for i in range(args.a, args.to):
            k = i // hold * hold
            if k != last: im, last = picture(k / 30), k
            im.save(os.path.join(args.all, f'{i:03d}.png'), compress_level=1)
    else:
        picture(t).save(args.out)
