"""Shared plumbing: shoot an SVG with headless Chromium, geometry helpers, noise, command line."""
import argparse, glob, math, os, shutil, subprocess, tempfile
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
TMP = os.path.join(HERE, 'tmp')
W, H = 1080, 1920


def shoot(body, defs=''):
    """SVG body -> RGB PIL image"""
    os.makedirs(TMP, exist_ok=True)
    shell = sorted(glob.glob(os.path.expanduser('~/Library/Caches/ms-playwright/chromium_headless_shell-*/*/*headless*shell*')))[-1]
    d = tempfile.mkdtemp(prefix='shot-', dir=TMP)
    try:
        html, png = os.path.join(d, 'p.html'), os.path.join(d, 'p.png')
        with open(html, 'w') as f:
            f.write(f'<body style="margin:0;overflow:hidden"><svg width="{W}" height="{H}" viewBox="0 0 {W} {H}" style="display:block" xmlns="http://www.w3.org/2000/svg"><defs>{defs}</defs>{body}</svg>')
        subprocess.run([shell, f'--window-size={W},{H}', '--hide-scrollbars', '--force-device-scale-factor=1',
                        f'--user-data-dir={d}/u', f'--screenshot={png}', 'file://' + html], check=True, timeout=50, capture_output=True)
        return Image.open(png).convert('RGB')
    finally:
        shutil.rmtree(d, ignore_errors=True)


# ---- geometry ----
def curve(pts, closed=True, n=10):
    """Catmull-Rom through pts. A point given as (x, y, 1) is a sharp corner."""
    p = [(q[0], q[1]) for q in pts]
    sharp = [len(q) > 2 for q in pts]
    m = len(p)
    out = []
    for i in range(m if closed else m - 1):
        a, b = i, (i + 1) % m
        p1, p2 = p[a], p[b]
        p0 = p1 if sharp[a] or (not closed and a == 0) else p[(a - 1) % m]
        p3 = p2 if sharp[b] or (not closed and b == m - 1) else p[(b + 1) % m]
        for k in range(n):
            t = k / n
            out.append(tuple(.5 * (2 * p1[j] + (p2[j] - p0[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t * t
                                   + (3 * p1[j] - p0[j] - 3 * p2[j] + p3[j]) * t ** 3) for j in (0, 1)))
    if not closed:
        out.append(p[-1])
    return out


def D(poly, closed=True):
    return 'M' + ' L'.join(f'{x:.1f} {y:.1f}' for x, y, *_ in poly) + ('Z' if closed else '')


def oval(cx, cy, rx, ry, rot=0, n=40):
    c, s = math.cos(math.radians(rot)), math.sin(math.radians(rot))
    return [(cx + rx * math.cos(a) * c - ry * math.sin(a) * s, cy + rx * math.cos(a) * s + ry * math.sin(a) * c)
            for a in (2 * math.pi * i / n for i in range(n))]


def capsule(a, ra, b, rb, n=14):
    """tapered limb as a polygon"""
    ang = math.atan2(b[1] - a[1], b[0] - a[0])
    out = [(a[0] + ra * math.cos(ang + math.pi / 2 + math.pi * i / n), a[1] + ra * math.sin(ang + math.pi / 2 + math.pi * i / n)) for i in range(n + 1)]
    out += [(b[0] + rb * math.cos(ang - math.pi / 2 + math.pi * i / n), b[1] + rb * math.sin(ang - math.pi / 2 + math.pi * i / n)) for i in range(n + 1)]
    return out


def path(d, fill, extra=''):
    return f'<path d="{d}" fill="{fill}" {extra}/>'


def line(d, col, w, extra=''):
    return f'<path d="{d}" fill="none" stroke="{col}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round" {extra}/>'


def g(inner, tr):
    return f'<g transform="{tr}">{inner}</g>'


class Clips:
    def __init__(self): self.defs, self.n = [], 0
    def __call__(self, inner_d, content):
        self.n += 1
        self.defs.append(f'<clipPath id="k{self.n}"><path d="{inner_d}"/></clipPath>')
        return f'<g clip-path="url(#k{self.n})">{content}</g>'


# ---- noise ----
def noise(cell_x, cell_y, seed, w=W, h=H):
    r = np.random.RandomState(seed).randint(0, 256, (max(2, h // cell_y), max(2, w // cell_x))).astype(np.uint8)
    return np.asarray(Image.fromarray(r).resize((w, h), Image.BICUBIC), np.float32) / 255


def run(render, steps, pose):
    ap = argparse.ArgumentParser()
    ap.add_argument('--t', type=float, default=2.3)
    ap.add_argument('--out', default='still.png')
    ap.add_argument('--step', help='one making-step picture: ' + ' '.join(steps))
    ap.add_argument('--all', metavar='DIR')
    ap.add_argument('--from', dest='a', type=int, default=0)
    ap.add_argument('--to', type=int, default=120)
    args = ap.parse_args()
    if args.all:
        os.makedirs(args.all, exist_ok=True)
        done = {}
        for i in range(args.a, args.to):
            p, out = pose(i), os.path.join(args.all, f'{i:03d}.png')
            if p in done:
                shutil.copyfile(done[p], out)
            else:
                render(p / 30).save(out); done[p] = out
    elif args.step:
        st = steps[args.step]
        render(st.get('t', 2.3), st).save(args.out)
    else:
        render(args.t).save(args.out)
