"""Shapes as polygons with exact distance fields (numpy), plus the command line. No randomness between runs."""
import argparse, math, os
import numpy as np
from PIL import Image, ImageFilter

W, H = 1080, 1920
SS = 2                                          # drawn at twice the size, then brought down for clean edges
YY, XX = (np.mgrid[0:H * SS, 0:W * SS].astype(np.float32) + .5) / SS - .5


def spline(pts, n=8):
    """closed smooth outline through pts; a point (x, y, 1) is a sharp corner"""
    P = [(p[0], p[1]) for p in pts]; C = [len(p) > 2 for p in pts]; N = len(P); out = []
    for i in range(N):
        p0, p1, p2, p3 = (np.array(P[(i + k - 1) % N], float) for k in range(4))
        m1 = (p2 - p1) * .5 if C[i] else (p2 - p0) * .5
        m2 = (p2 - p1) * .5 if C[(i + 1) % N] else (p3 - p1) * .5
        if C[i] and C[(i + 1) % N]:
            out.append(p1); continue
        for j in range(n):
            s = j / n; s2 = s * s; s3 = s2 * s
            out.append((2*s3-3*s2+1)*p1 + (s3-2*s2+s)*m1 + (-2*s3+3*s2)*p2 + (s3-s2)*m2)
    return np.array(out, np.float32)


def ell(cx, cy, rx, ry, rot=0, n=48):
    a = np.linspace(0, 2 * np.pi, n, endpoint=False)
    p = np.stack([rx * np.cos(a), ry * np.sin(a)], 1)
    return move(p, cx, cy, rot)


def cap(p0, r0, p1, r1, n=14):
    """a limb: two circles and the straight sides between them"""
    ax, ay = p0; bx, by = p1
    d = max(1e-3, math.hypot(bx - ax, by - ay)); th = math.atan2(by - ay, bx - ax)
    off = math.acos(max(-1, min(1, (r0 - r1) / d)))
    a = [(bx + r1 * math.cos(th + u), by + r1 * math.sin(th + u)) for u in np.linspace(-off, off, n)]
    a += [(ax + r0 * math.cos(th + u), ay + r0 * math.sin(th + u)) for u in np.linspace(off, 2 * math.pi - off, n)]
    return np.array(a, np.float32)


def stroke(pts, r0, r1=None, n=8):
    """a thick line along a smooth open curve"""
    r1 = r0 if r1 is None else r1
    P = [np.array(p, float) for p in pts]; P = [2 * P[0] - P[1]] + P + [2 * P[-1] - P[-2]]; c = []
    for i in range(1, len(P) - 2):
        a, b, cc, d = P[i - 1], P[i], P[i + 1], P[i + 2]
        for j in range(n):
            s = j / n
            c.append(.5 * (2*b + (cc-a)*s + (2*a-5*b+4*cc-d)*s*s + (3*b-a-3*cc+d)*s**3))
    c.append(P[-2]); c = np.array(c)
    t = np.gradient(c, axis=0); t /= np.linalg.norm(t, axis=1)[:, None] + 1e-9
    nr = np.stack([-t[:, 1], t[:, 0]], 1)
    rr = np.linspace(r0, r1, len(c))[:, None]
    end = lambda p, tt, r: [p + r * (math.cos(u) * tt + math.sin(u) * np.array([-tt[1], tt[0]])) for u in np.linspace(math.pi/2, -math.pi/2, 9)[1:-1]]
    L = c + nr * rr; R = c - nr * rr
    return np.array(list(L) + end(c[-1], t[-1], rr[-1, 0]) + list(R[::-1]) + end(c[0], -t[0], rr[0, 0]), np.float32)


def box(x, y, w, h):
    return np.array([(x, y), (x + w, y), (x + w, y + h), (x, y + h)], np.float32)


def move(p, dx=0, dy=0, rot=0, about=(0, 0), sx=1, sy=1):
    p = np.array([(q[0], q[1]) for q in p], np.float32) if not isinstance(p, np.ndarray) else p
    a = math.radians(rot); c, s = math.cos(a), math.sin(a)
    x = (p[:, 0] - about[0]) * sx; y = (p[:, 1] - about[1]) * sy
    return np.stack([about[0] + x * c - y * s + dx, about[1] + x * s + y * c + dy], 1).astype(np.float32)


class F:
    """distance field of one outline inside its box: d < 0 inside, u = length along the outline of the nearest point"""
    def __init__(self, p, pad=4):
        x0 = max(0, int((p[:, 0].min() - pad) * SS)); x1 = min(W * SS, int((p[:, 0].max() + pad) * SS) + 2)
        y0 = max(0, int((p[:, 1].min() - pad) * SS)); y1 = min(H * SS, int((p[:, 1].max() + pad) * SS) + 2)
        x0, y0 = min(x0, W * SS - 2), min(y0, H * SS - 2); x1, y1 = max(x1, x0 + 2), max(y1, y0 + 2)
        self.s = (slice(y0, y1), slice(x0, x1))
        X = XX[self.s]; Y = YY[self.s]
        best = np.full(X.shape, 1e12, np.float32); u = np.zeros(X.shape, np.float32); inside = np.zeros(X.shape, bool)
        L = 0.0
        for i in range(len(p)):
            ax, ay = float(p[i, 0]), float(p[i, 1]); bx, by = float(p[(i + 1) % len(p), 0]), float(p[(i + 1) % len(p), 1])
            ex, ey = bx - ax, by - ay; l2 = ex * ex + ey * ey
            if l2 < 1e-6: continue
            wx = X - ax; wy = Y - ay
            h = np.clip((wx * ex + wy * ey) / l2, 0, 1)
            dx = wx - ex * h; dy = wy - ey * h
            q = dx * dx + dy * dy
            m = q < best
            np.copyto(best, q, where=m); np.copyto(u, L + h * math.sqrt(l2), where=m)
            if ey:
                inside ^= ((ay > Y) != (by > Y)) & (X < ax + ex * (Y - ay) / ey)
            L += math.sqrt(l2)
        d = np.sqrt(best); self.d = np.where(inside, -d, d); self.u = u; self.len = L

    def a(self, soft=1.0):
        """coverage 0..1 with a smooth edge"""
        return np.clip(.5 - self.d / soft, 0, 1)


def blend(dst, f, col, alpha=1.0, soft=1.0, mask=None):
    a = f.a(soft) * alpha
    if mask is not None: a = a * mask[f.s]
    if dst.ndim == 3:
        dst[f.s] += (np.array(col, np.float32) - dst[f.s]) * a[..., None]
    else:
        dst[f.s] += (col - dst[f.s]) * a


def blur(a, r):
    """blur of a 0..1 float picture"""
    k = 4 if r >= 8 else 1
    im = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))
    if k > 1: im = im.resize((W // k, H // k), Image.BILINEAR)
    im = im.filter(ImageFilter.GaussianBlur(r / k))
    if k > 1: im = im.resize((W, H), Image.BILINEAR)
    return np.asarray(im, np.float32) / 255


def noise(cell, seed, w=W, h=H):
    """smooth random field 0..1 with features about `cell` pixels wide"""
    rng = np.random.default_rng(seed)
    a = rng.random((h // cell + 3, w // cell + 3)).astype(np.float32)
    im = Image.fromarray(a, mode='F').resize(((w // cell + 3) * cell, (h // cell + 3) * cell), Image.BICUBIC)
    return np.clip(np.asarray(im, np.float32)[:h, :w], 0, 1)


def splash_outline(s, mouth):
    """the slosh of coffee leaving the cup (or None)"""
    u = s['spill']
    if u is None or u > .3: return None
    g = min(1, u / .11) * max(.35, 1 - 3 * max(0, u - .14))
    if g < .08: return None
    x, y = mouth(s)
    pts = [(-40, -30), (-96, -74), (-112, -128), (-86, -158), (-52, -140), (-62, -108), (-36, -100), (-14, -136), (24, -150), (34, -118), (12, -102), (38, -70), (52, -8), (36, 24)]
    return spline([(x + a * g, y + b * g) for a, b in pts], 6)


def main(render, pics={}):
    """pics: {step number: [(letter, second)]} for steps shown as several pictures"""
    ap = argparse.ArgumentParser()
    ap.add_argument('--t', type=float, default=2.3)
    ap.add_argument('--out', default='still.png')
    ap.add_argument('--all', metavar='DIR')
    ap.add_argument('--from', dest='a', type=int, default=0)
    ap.add_argument('--to', type=int, default=120)
    ap.add_argument('--step', type=int, help='the picture after making step n')
    ap.add_argument('--write-steps', action='store_true', help='draw every step picture that steps.json shows')
    o = ap.parse_args()
    save = lambda t, p: Image.fromarray((np.clip(render(t, o.step), 0, 1) * 255 + .5).astype(np.uint8)).resize((W, H), Image.BOX).save(p)
    if o.write_steps:
        import json
        steps = json.load(open('steps.json'))['steps']
        for n in range(1, len(steps) + 1):
            for letter, t in pics.get(n, []): o.step = n; save(t, f'step-{n}{letter}.png')
            # a step shown as several pictures has no plain one, unless steps.json lists it
            shown = [p['file'] for p in steps[n - 1].get('pics', [])]
            if not shown or f'step-{n}.png' in shown: o.step = n; save(2.3, f'step-{n}.png')
    elif o.all:
        os.makedirs(o.all, exist_ok=True)
        for i in range(o.a, o.to): save(i / 30, os.path.join(o.all, f'{i:03d}.png'))
    else:
        save(o.t, o.out)
