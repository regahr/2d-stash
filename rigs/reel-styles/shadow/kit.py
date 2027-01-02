"""Small drawing kit on top of Skia. Everything is a pure function of time. Shapes are paths. Light is a second shape inside
the first one, with a hard edge. Same kit as rigs/painted-2d, with a lime glow that stays lime over blue-grey air."""
import math
import random
import re
from functools import lru_cache

import numpy as np
import skia as sk

W, H = 1080, 1920
SAFE = (65, 270, 1015, 1152)                                   # words and faces stay inside this box

# palette
ULTRA, NIGHT, VERM, GOLD, LEAF = '#1f3a78', '#0a1024', '#b5301f', '#d9a441', '#f3d488'
UMBER, IVORY, FLESH, VERD, INK = '#4a2c1a', '#f4ead2', '#d9a077', '#3d6b58', '#070810'


# ---------------------------------------------------------------- colour
@lru_cache(maxsize=16384)
def rgb(h):
    h = h.lstrip('#')
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def hexa(t):
    return '#%02x%02x%02x' % tuple(max(0, min(255, round(v))) for v in t)


@lru_cache(maxsize=16384)
def mix(a, b, k):
    """k=0 gives a, k=1 gives b."""
    k = max(0.0, min(1.0, k))
    return hexa([p + (q - p) * k for p, q in zip(rgb(a), rgb(b))])


@lru_cache(maxsize=16384)
def mul(a, b, gain=1.0):
    """Colour a seen under light b."""
    return hexa([p * q / 255 * gain for p, q in zip(rgb(a), rgb(b))])


def ink(h, a=1.0, blend=None, blur=0.0, stroke=0.0, cap='round'):
    p = sk.Paint(AntiAlias=True)
    r, g, b = rgb(h)
    p.setColor4f(sk.Color4f(r / 255, g / 255, b / 255, max(0.0, min(1.0, a))))
    if stroke:
        p.setStyle(sk.Paint.kStroke_Style)
        p.setStrokeWidth(stroke)
        p.setStrokeCap(sk.Paint.kRound_Cap if cap == 'round' else sk.Paint.kButt_Cap)
        p.setStrokeJoin(sk.Paint.kRound_Join)
    if blend:
        p.setBlendMode({'screen': sk.BlendMode.kScreen, 'plus': sk.BlendMode.kPlus, 'mul': sk.BlendMode.kMultiply,
                        'soft': sk.BlendMode.kSoftLight, 'over': sk.BlendMode.kOverlay, 'in': sk.BlendMode.kSrcIn,
                        'dstin': sk.BlendMode.kDstIn, 'dstout': sk.BlendMode.kDstOut, 'atop': sk.BlendMode.kSrcATop}[blend])
    if blur:
        p.setMaskFilter(sk.MaskFilter.MakeBlur(sk.kNormal_BlurStyle, blur))
    return p


def c4(h, a=1.0):
    r, g, b = rgb(h)
    return sk.Color4f(r / 255, g / 255, b / 255, max(0.0, min(1.0, a)))


# ---------------------------------------------------------------- paths
_TOK = re.compile(r'([MmLlHhVvCcSsQqZz])|(-?\d*\.?\d+(?:e-?\d+)?)')


@lru_cache(maxsize=4096)
def P(d):
    """SVG path text to a Skia path (M L H V C S Q Z, big and small letters)."""
    out, nums, cmd = [], [], None
    for m in _TOK.finditer(d):
        if m.group(1):
            if cmd:
                out.append((cmd, nums))
            cmd, nums = m.group(1), []
        else:
            nums.append(float(m.group(2)))
    out.append((cmd, nums))
    p, x, y, sx, sy, lc = sk.Path(), 0.0, 0.0, 0.0, 0.0, None
    for cmd, n in out:
        rel, u = cmd.islower(), cmd.upper()
        if u == 'Z':
            p.close()
            x, y, lc = sx, sy, None
            continue
        size = {'M': 2, 'L': 2, 'H': 1, 'V': 1, 'C': 6, 'S': 4, 'Q': 4}[u]
        for i in range(0, len(n), size):
            a = n[i:i + size]
            if rel:
                a = [v + ((x if (k % 2 == 0) else y) if u not in 'HV' else (x if u == 'H' else y)) for k, v in enumerate(a)]
            if u == 'M' and i == 0:
                p.moveTo(*a)
                sx, sy = a
            elif u in 'ML':
                p.lineTo(*a)
            elif u == 'H':
                a = [a[0], y]
                p.lineTo(*a)
            elif u == 'V':
                a = [x, a[0]]
                p.lineTo(*a)
            elif u == 'C':
                p.cubicTo(*a)
                lc = (a[2], a[3])
            elif u == 'S':
                q = (2 * x - lc[0], 2 * y - lc[1]) if lc else (x, y)
                p.cubicTo(*q, *a)
                lc = (a[0], a[1])
            elif u == 'Q':
                p.quadTo(*a)
            if u not in 'CS':
                lc = None
            x, y = a[-2], a[-1]
    return p


def poly(pts, close=True):
    p = sk.Path()
    p.addPoly([sk.Point(float(x), float(y)) for x, y in pts], close)
    return p


def smooth(pts, close=True, k=0.5):
    """A soft curve through points (Catmull-Rom). k is the softness, 0 gives straight lines."""
    n = len(pts)
    p = sk.Path()
    p.moveTo(*map(float, pts[0]))
    for i in range(n if close else n - 1):
        a, b, c, d = (pts[(i + j) % n] if close else pts[max(0, min(n - 1, i + j))] for j in (-1, 0, 1, 2))
        t = k / 3
        p.cubicTo(b[0] + (c[0] - a[0]) * t, b[1] + (c[1] - a[1]) * t, c[0] - (d[0] - b[0]) * t, c[1] - (d[1] - b[1]) * t, c[0], c[1])
    if close:
        p.close()
    return p


def limb(pts, radii):
    """One solid limb: a line through pts with its own thickness at each point."""
    out = sk.Path()
    for (a, r), (b, s) in zip(zip(pts, radii), zip(pts[1:], radii[1:])):
        dx, dy = b[0] - a[0], b[1] - a[1]
        d = math.hypot(dx, dy) or 1e-6
        seg = sk.Path()
        seg.addCircle(a[0], a[1], r)
        cs = max(-1, min(1, (r - s) / d))
        ang, off = math.atan2(dy, dx), math.acos(cs)
        q = [(a[0] + r * math.cos(ang + off), a[1] + r * math.sin(ang + off)), (b[0] + s * math.cos(ang + off), b[1] + s * math.sin(ang + off)),
             (b[0] + s * math.cos(ang - off), b[1] + s * math.sin(ang - off)), (a[0] + r * math.cos(ang - off), a[1] + r * math.sin(ang - off))]
        seg = sk.Op(seg, poly(q), sk.kUnion_PathOp)
        end = sk.Path()
        end.addCircle(b[0], b[1], s)
        seg = sk.Op(seg, end, sk.kUnion_PathOp)
        out = sk.Op(out, seg, sk.kUnion_PathOp) if not out.isEmpty() else seg
    return out


def union(*ps):
    out = ps[0]
    for p in ps[1:]:
        out = sk.Op(out, p, sk.kUnion_PathOp)
    return out


def minus(a, b):
    return sk.Op(a, b, sk.kDifference_PathOp)


def both(a, b):
    return sk.Op(a, b, sk.kIntersect_PathOp)


def moved(p, x=0, y=0, k=1.0, r=0.0, kx=None):
    m = sk.Matrix()
    m.preTranslate(x, y)
    m.preRotate(r)
    m.preScale(k if kx is None else kx, k)
    q = sk.Path()
    p.transform(m, q)
    return q


def circle(x, y, r):
    p = sk.Path()
    p.addCircle(x, y, r)
    return p


def oval(x, y, rx, ry):
    p = sk.Path()
    p.addOval(sk.Rect.MakeLTRB(x - rx, y - ry, x + rx, y + ry))
    return p


def rect(x, y, w, h, r=0):
    p = sk.Path()
    p.addRoundRect(sk.Rect.MakeXYWH(x, y, w, h), r, r) if r else p.addRect(sk.Rect.MakeXYWH(x, y, w, h))
    return p


def outline(p, n):
    """n points at equal steps along the first outline of a path, for one shape turning into another."""
    m = sk.PathMeasure(p, True)
    ln = m.getLength()
    out = []
    for i in range(n):
        pt, _ = m.getPosTan(ln * i / n)
        out.append((pt.x(), pt.y()))
    return out


# ---------------------------------------------------------------- drawing
class G:
    """with G(c, x, y, k, r): draws inside a moved, scaled and turned space."""
    def __init__(self, c, x=0, y=0, k=1.0, r=0.0, kx=None, alpha=None, blur=0):
        self.c, self.a = c, (x, y, k, r, kx, alpha, blur)

    def __enter__(self):
        c, (x, y, k, r, kx, alpha, blur) = self.c, self.a
        if alpha is not None or blur:
            p = sk.Paint()
            p.setAlphaf(1.0 if alpha is None else max(0.0, min(1.0, alpha)))
            if blur:
                p.setImageFilter(sk.ImageFilters.Blur(blur, blur))
            c.saveLayer(None, p)
        else:
            c.save()
        c.translate(x, y)
        c.rotate(r)
        c.scale(k if kx is None else kx, k)
        return c

    def __exit__(self, *_):
        self.c.restore()


class Clip:
    def __init__(self, c, path):
        self.c, self.p = c, path

    def __enter__(self):
        self.c.save()
        self.c.clipPath(self.p, sk.ClipOp.kIntersect, True)
        return self.c

    def __exit__(self, *_):
        self.c.restore()


def fill(c, path, colour, a=1.0, **k):
    c.drawPath(path, ink(colour, a, **k))


def line(c, path, colour, w, a=1.0, **k):
    c.drawPath(path, ink(colour, a, stroke=w, **k))


def form(c, path, shade, lit, to, rim=None, rim_w=5, mid=None, mid_to=None):
    """A flat shape under a hard light. 'to' is the way the light travels, in pixels: the lit part is what the
    shape's own shadow, moved by 'to', does not cover."""
    fill(c, path, shade)
    with Clip(c, path):
        if mid:
            fill(c, minus(path, moved(path, *(mid_to or (to[0] * 2, to[1] * 2)))), mid)
        fill(c, minus(path, moved(path, *to)), lit)
        if rim:
            d = math.hypot(*to) or 1
            fill(c, minus(path, moved(path, to[0] / d * rim_w, to[1] / d * rim_w)), rim)


def glow(c, x, y, r, colour, a=.6, blend='screen', ry=None, inner=None):
    """Soft pool of light."""
    p = sk.Paint(AntiAlias=True)
    edge = '#DAFA3E' if colour == '#D4FF3F' else colour                    # over blue-grey air lime turns green: its outer light starts a little yellower
    cols = [c4(inner or colour, a), c4(edge, a * .42), c4(edge, a * .12), c4(edge, 0)]
    p.setShader(sk.GradientShader.MakeRadial(sk.Point(0, 0), r, [q.toColor() for q in cols], [0, .35, .68, 1]))
    p.setBlendMode({'screen': sk.BlendMode.kScreen, 'plus': sk.BlendMode.kPlus, 'over': sk.BlendMode.kSrcOver, 'mul': sk.BlendMode.kMultiply}[blend])
    c.save()
    c.translate(x, y)
    if ry:
        c.scale(1, ry / r)
    c.drawCircle(0, 0, r, p)
    c.restore()


def wash(c, box, stops, a=1.0, blend=None, horizontal=False):
    """Colour that runs from top to bottom (or left to right). stops: [(place 0..1, colour, alpha)]"""
    x, y, w, h = box
    p = sk.Paint(AntiAlias=True, Dither=True)
    e = sk.Point(x + w, y) if horizontal else sk.Point(x, y + h)
    p.setShader(sk.GradientShader.MakeLinear([sk.Point(x, y), e], [c4(q, s * a).toColor() for _, q, s in stops], [s for s, _, _ in stops]))
    if blend:
        p.setBlendMode({'screen': sk.BlendMode.kScreen, 'plus': sk.BlendMode.kPlus, 'mul': sk.BlendMode.kMultiply, 'soft': sk.BlendMode.kSoftLight}[blend])
    c.drawRect(sk.Rect.MakeXYWH(x, y, w, h), p)


@lru_cache(maxsize=4)
def grain_tile(size, seed=4):
    """Fine paint grain, drawn once."""
    rng = np.random.default_rng(seed)
    n = rng.normal(0, 1, (size, size)).astype(np.float32)
    n = (n + np.roll(n, 1, 0) + np.roll(n, 1, 1)) / 1.9
    v = np.clip(128 + n * 30, 0, 255).astype(np.uint8)
    px = np.dstack([v, v, v, np.full_like(v, 255)])
    return sk.Image.fromarray(px, colorType=sk.kRGBA_8888_ColorType)


def finish(c, frame=0, grain=.22, vignette=.7, k=1.0):
    """The last pass on each picture: paint grain and darker corners."""
    if grain:
        p = sk.Paint()
        ox, oy = (frame * 7919) % 256, (frame * 104729) % 256
        p.setShader(grain_tile(256).makeShader(sk.TileMode.kRepeat, sk.TileMode.kRepeat, sk.SamplingOptions(), sk.Matrix.Translate(ox, oy)))
        p.setBlendMode(sk.BlendMode.kSoftLight)
        p.setAlphaf(grain)
        c.drawRect(sk.Rect.MakeWH(W, H), p)
    if vignette:
        p = sk.Paint(Dither=True)
        p.setShader(sk.GradientShader.MakeRadial(sk.Point(0, 0), 1, [c4('#050505', 0).toColor(), c4('#050505', 0).toColor(), c4('#050505', vignette).toColor()], [0, .55, 1]))
        c.save()
        c.translate(W / 2, H * .44)
        c.scale(W * .92, H * .72)
        c.drawRect(sk.Rect.MakeLTRB(-2, -2, 2, 2), p)
        c.restore()


# ---------------------------------------------------------------- time
def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def ease(x):
    """Slow, fast, slow."""
    x = clamp(x)
    return x * x * x * (x * (6 * x - 15) + 10)


def out(x, p=3):
    """Fast start, long soft landing."""
    return 1 - (1 - clamp(x)) ** p


def into(x, p=3):
    """Slow start that keeps gaining speed."""
    return clamp(x) ** p


def at(t, a, b, f=ease):
    return f((t - a) / (b - a)) if b > a else float(t >= a)


def keys(t, ks, f=ease):
    """Value between (time, value) or (time, value, curve) marks. Values can be numbers or lists."""
    if t <= ks[0][0]:
        return ks[0][1]
    for a, b in zip(ks, ks[1:]):
        if t < b[0]:
            u = (b[2] if len(b) > 2 else f)((t - a[0]) / (b[0] - a[0]))
            if isinstance(a[1], (tuple, list)):
                return tuple(p + (q - p) * u for p, q in zip(a[1], b[1]))
            return a[1] + (b[1] - a[1]) * u
    return ks[-1][1]


def curve(knots):
    """One smooth path through (time, value) marks that never overshoots. From rigs/one-camera/camera.js."""
    n = len(knots)
    h = [knots[i + 1][0] - knots[i][0] for i in range(n - 1)]
    d = [(knots[i + 1][1] - knots[i][1]) / h[i] for i in range(n - 1)]
    m = [d[0]]
    for i in range(1, n - 1):
        if d[i - 1] * d[i] <= 0:
            m.append(0.0)
        else:
            w1, w2 = 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]
            m.append((w1 + w2) / (w1 / d[i - 1] + w2 / d[i]))
    m.append(d[-1] if n == 2 else 0.0)

    def f(t):
        if t <= knots[0][0]:
            return knots[0][1]
        if t >= knots[-1][0]:
            return knots[-1][1]
        i = 0
        while t > knots[i + 1][0]:
            i += 1
        s = (t - knots[i][0]) / h[i]
        s2, s3 = s * s, s * s * s
        return (2 * s3 - 3 * s2 + 1) * knots[i][1] + (s3 - 2 * s2 + s) * h[i] * m[i] + (-2 * s3 + 3 * s2) * knots[i + 1][1] + (s3 - s2) * h[i] * m[i + 1]
    return f


def wobble(t, hz, seed=0, n=3):
    """Slow uneven movement between about -1 and 1. The same at each run."""
    r = random.Random(seed)
    return sum(math.sin(2 * math.pi * hz * (1 + .37 * i) * t + r.uniform(0, 6.28)) / (i + 1) for i in range(n)) / 1.6


def surface(k=1.0):
    s = sk.Surface(round(W * k), round(H * k))
    s.getCanvas().scale(k, k)
    return s


def pixels(surf):
    return surf.makeImageSnapshot().toarray(colorType=sk.kRGBA_8888_ColorType)[:, :, :3].copy()
