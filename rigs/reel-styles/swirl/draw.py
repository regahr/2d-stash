"""Thick swirling oil paint: every mark is a stroke with bristle grooves and a raised edge, lit from the upper left.
python3.11 draw.py --t 2.3 --out still.png"""
import math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import story
from story import state, drops, splash
from geom import *

story.EASE = 'loose'
SS = 1.0
TWO = 2 * math.pi


class Rng(random.Random):
    """a quick seeded dice with the few calls the strokes need"""
    def rand(s): return s.random()
    def randint(s, a, b): return a + int(s.random() * (b - a))
    def choice(s, a): return a[int(s.random() * len(a))]


STEPS = ['shapes', 'wall', 'sky', 'forms', 'bristles', 'details', 'light', 'movement']
PICS = {'8a': 2.0, '8b': 2.6}
STEP = len(STEPS)


def on(name): return STEP > STEPS.index(name)


def set_step(n):
    global STEP
    STEP = n


def C(h): return np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], float)


def pal(*hs): return np.array([C(h) for h in hs])


class Paint:
    """colour and height, both painted with the same strokes"""
    def __init__(s, col=None, hi=None):
        s.col = col if col is not None else Image.new('RGB', (W, H), (30, 50, 100))
        s.hi = hi if hi is not None else Image.new('L', (W, H), 40)

    def copy(s): return Paint(s.col.copy(), s.hi.copy())

    def region(s, polys, base, draw, wob=5, seed=0):
        """draw(stroker) only inside polys (edge a little ragged, like the end of a brush)"""
        box = bbox(polys, 40)
        x0, y0, x1, y1 = box
        if x1 <= x0 or y1 <= y0: return
        m = mask(polys, box, 2)
        h, w = m.shape
        yy, xx = np.mgrid[0:h, 0:w]
        dx = (np.sin(yy * .19 + seed) + np.sin(yy * .061 + xx * .13 + seed * 2)) * wob * .5
        dy = (np.sin(xx * .17 + seed) + np.sin(xx * .057 + yy * .12 + seed * 3)) * wob * .5
        m = m[np.clip((yy + dy).astype(int), 0, h - 1), np.clip((xx + dx).astype(int), 0, w - 1)]
        mi = Image.fromarray((m * 255).astype(np.uint8))
        col = Image.new('RGB', (w, h), tuple(int(v) for v in base))
        hi = Image.new('L', (w, h), 70)
        draw(Stroker(col, hi, x0, y0, m))
        s.col.paste(col, (x0, y0), mi)
        s.hi.paste(hi, (x0, y0), mi)

    def free(s): return Stroker(s.col, s.hi, 0, 0, None)

    def done(s, t):
        h = np.asarray(s.hi.filter(ImageFilter.GaussianBlur(1.3)), np.float32)
        gy, gx = np.gradient(h)
        lit = np.clip((gx + gy) * .020, -.38, .42) * on('light')    # light from the upper left
        c = np.asarray(s.col, np.float32)
        c = c * (1 + lit)[:, :, None] + (np.clip(lit - .12, 0, 1) * 190)[:, :, None]
        if on('light'): c = c * CANVAS
        return Image.fromarray(np.clip(c, 0, 255).astype(np.uint8))


CANVAS = (.965 + .07 * noise(3, 11, W, H))[:, :, None]


class Stroker:
    def s_rect(s, x0, y0, x1, y1, col):
        s.c.rectangle([x0, y0, x1, y1], fill=col)

    def __init__(s, col, hi, x0, y0, m, sky=False):
        s.c, s.h = ImageDraw.Draw(col), ImageDraw.Draw(hi)
        s.o, s.m = np.array((x0, y0)), m

    def stroke(s, pts, w, col, r, height=150, grooves=True):
        """one loaded brush stroke along pts"""
        q = np.asarray(pts, float) - s.o
        if len(q) < 2: return
        d = np.diff(q, axis=0); d = np.vstack([d, d[-1:]])
        d /= np.sqrt(d[:, 0] * d[:, 0] + d[:, 1] * d[:, 1])[:, None] + 1e-9
        n = np.c_[-d[:, 1], d[:, 0]]
        col = np.clip(col, 0, 255)
        L = lambda a: [tuple(v) for v in a]
        def line(a, ww, c, hv):
            j = 'curve' if ww > 18 else None
            a = L(a)
            s.c.line(a, fill=tuple(int(v) for v in np.clip(c, 0, 255)), width=max(1, int(ww)), joint=j)
            s.h.line(a, fill=int(hv), width=max(1, int(ww)), joint=j)
        line(q, w, col * .93, height * .55)
        for p in (q[0], q[-1]):
            e = [p[0] - w / 2, p[1] - w / 2, p[0] + w / 2, p[1] + w / 2]
            s.c.ellipse(e, fill=tuple(int(v) for v in col * .93)); s.h.ellipse(e, fill=int(height * .55))
        if on('bristles'): line(q, w * .66, col, height)
        if grooves and w >= 7 and on('bristles'):
            k = max(2, int(w / 6))
            for i in range(k):
                off = ((i + .5) / k - .5) * w * .86
                a = int(r.randint(0, max(1, len(q) // 3))); b = len(q) - int(r.randint(0, max(1, len(q) // 3)))
                f = r.choice((.76, .87, 1.14, 1.27))
                if b - a >= 2: line(q[a:b] + n[a:b] * off, max(2, w * .11), col * f + (14 if f > 1 else 0), height * (1.35 if f > 1 else .5))

    def fill(s, flow, palette, w, length, seed, step=None, jit=.09, height=150, origin=(0, 0), pick=None, bound=None, layer='forms', drift=0.0):
        """cover the region with strokes that follow flow(x, y) -> angle; seeds hang on `origin` so they travel with the form.
        With drift, each stroke has slid that far along the flow; its colour stays its own."""
        if not on(layer): return
        r = np.random.RandomState(seed)
        step = step or w * .8
        if bound is not None: x0, y0, x1, y1 = bound
        else:
            x0, y0 = s.o; y1, x1 = y0 + s.m.shape[0], x0 + s.m.shape[1]
        ox, oy = origin
        gx = np.arange(math.floor((x0 - ox) / step) - 1, math.ceil((x1 - ox) / step) + 2)
        gy = np.arange(math.floor((y0 - oy) / (step)) - 1, math.ceil((y1 - oy) / step) + 2)
        cells = [(i, j) for j in gy for i in gx]
        order = np.argsort([((i * 73856093) ^ (j * 19349663) ^ seed) & 0xffff for i, j in cells])
        for k in order:
            i, j = cells[k]
            rr = Rng(int((i * 7919) ^ (j * 104729) ^ (seed * 31)))
            p = np.array((ox + (i + rr.rand()) * step, oy + (j + rr.rand()) * step))
            if s.m is not None:
                lx, ly = (p - s.o).astype(int)
                if not (-w <= lx < s.m.shape[1] + w and -w <= ly < s.m.shape[0] + w): continue
                if s.m[np.clip(ly, 0, s.m.shape[0] - 1), np.clip(lx, 0, s.m.shape[1] - 1)] < .1: continue
            half = length * (.35 + .35 * rr.rand())
            p0 = p
            if drift:
                for _ in range(3):
                    a = flow(p[0], p[1])
                    p = p + drift / 3 * np.array((math.cos(a), math.sin(a)))
            pts = [p]
            for sign in (-1, 1):
                q = p.copy()
                for _ in range(3):
                    a = flow(q[0], q[1])
                    q = q + sign * half / 3 * np.array((math.cos(a), math.sin(a)))
                    pts = [q.copy()] + pts if sign < 0 else pts + [q.copy()]
            col = pick(p0[0], p0[1], rr) if pick else palette[rr.randint(0, len(palette))]
            s.stroke(pts, w * (.8 + .4 * rr.rand()), col * (1 + jit * (rr.rand() - .5) * 2), rr, height * (.8 + .4 * rr.rand()))


def vortex(centres, base=0.0):
    """angle field turning around several centres (x, y, reach, direction)"""
    def f(x, y):
        vx, vy = math.cos(base) * .25, math.sin(base) * .25
        for cx, cy, rad, sg in centres:
            dx, dy = x - cx, y - cy
            d = math.hypot(dx, dy) + 1e-3
            k = sg * math.exp(-(d / rad) ** 2) * 2 + sg * .12 * rad / d
            vx += -dy / d * k; vy += dx / d * k
        return math.atan2(vy, vx)
    return f


def around(*centres):
    """strokes fan around the nearest of these points (eyes), turning into rings"""
    def f(x, y):
        cx, cy = min(centres, key=lambda c: (x - c[0]) ** 2 + (y - c[1]) ** 2)
        return math.atan2(y - cy, x - cx) + math.pi / 2
    return f


def const(a, wave=0, per=60): return lambda x, y: a + wave * math.sin(x / per + y / (per * 1.7))


def along(poly):
    """strokes run along the nearest part of an outline: used for arms, tail, shoulders"""
    p = np.asarray(poly, float)
    ang = np.arctan2(np.gradient(p[:, 1]), np.gradient(p[:, 0]))
    def f(x, y):
        return ang[np.argmin((p[:, 0] - x) ** 2 + (p[:, 1] - y) ** 2)]
    return f


LAMP, HEAD = (205, 262), (326, 660)


def wallflow(x, y):
    """level brush work that bends round the lamp and round the man's head"""
    base = .10 * math.sin(x / 130 + y / 210) + .06 * math.sin(y / 47)
    vx, vy = math.cos(base), math.sin(base)
    for (cx, cy), reach in ((LAMP, 250), (HEAD, 240)):
        dx, dy = x - cx, y - cy
        d = math.hypot(dx, dy * .92) + 1e-3
        k = math.exp(-(d / reach) ** 4) * 1.0
        tx, ty = -dy / d, dx / d
        if tx * vx + ty * vy < 0: tx, ty = -tx, -ty
        vx += (tx - vx) * k; vy += (ty - vy) * k
    return math.atan2(vy, vx)


def wallcol(x, y, r):
    d = math.hypot(x - LAMP[0], (y - LAMP[1] - 40) * .86) + 18 * math.sin(x / 31 + y / 23)
    if d < 105: return pal('#FFE98F', '#FFD84A', '#FFF3BC')[r.randint(0, 3)]
    if d < 190: return pal('#F2C43A', '#E8B62E', '#FFDA5E', '#D9A93A')[r.randint(0, 4)]
    if d < 265: return pal('#C9A447', '#8FA27C', '#5C8FBE', '#E0B33C')[r.randint(0, 4)]
    h = math.hypot(x - HEAD[0], y - HEAD[1])
    if h < 270 and math.sin(h / 23) > .55: return pal('#6FA8DA', '#8EC0E6', '#E6C55A')[r.randint(0, 3)]
    if y > 1090: return pal('#1B3A82', '#1E4390', '#234E9E')[r.randint(0, 3)]
    return pal('#2451A4', '#2F66BC', '#2A5AAE', '#3A74BE', '#1F479A')[r.randint(0, 5)]


def lamp(p):
    r = np.random.RandomState(7)
    f = p.free()
    f.stroke([(205, -10), (205, 90), (205, 196)], 13, C('#16203E'), r, 190)
    shade = P('M160 196 L250 196 L300 292 Q205 316 110 292 Z')
    p.region([shade], C('#1E6E62'), lambda k: k.fill(const(1.35, .5, 60), pal('#1E6E62', '#2B8C74', '#155048', '#48A88A'), 14, 58, 8, layer='forms'), wob=3)
    f = p.free()
    if on('details'): f.stroke(shade[:-1], 7, C('#0B2030'), r, 120, False)
    f.stroke([(176, 306), (205, 312), (234, 306)], 34, C('#FFF2B0'), r, 230, False)


def curtain(p):
    cur = P('M968 236 C1060 240 1090 250 1092 260 L1092 900 Q1040 880 1000 912 C972 800 1030 700 996 600 C968 500 1004 360 968 236 Z')
    p.region([cur], C('#D9932A'), lambda k: k.fill(const(1.5, .22, 44), pal('#E8A62E', '#C97C1E', '#F6C84A', '#A8601A'), 18, 150, 9), wob=4)
    r = np.random.RandomState(9)
    p.free().stroke([(626, 226), (860, 224), (1084, 228)], 15, C('#5A2E12'), r, 210)


_still = None


def below():
    """the lower wall and floor do not move: painted once"""
    p = Paint()
    p.free().s_rect(0, 1240, W, 1790, '#243E78'); p.free().s_rect(0, 1780, W, H, '#A8661E')
    p.free().fill(const(math.pi / 2, .12, 90), pal('#1A2F66', '#223A74', '#2E4A80', '#162650', '#3A4F7A'), 26, 140, 2, step=27, bound=(0, 1240, W, 1790), layer='wall')
    p.free().fill(const(.04, .2, 120), pal('#B9701F', '#D9922A', '#8A4E1C', '#E5AD3C', '#6E3C1E'), 24, 120, 3, step=22, bound=(0, 1780, W, H), layer='wall')
    return p


def room(t):
    global _still
    if _still is None: _still = below()
    p = _still.copy()
    wall = Paint(Image.new('RGB', (W, H), (36, 78, 158)), Image.new('L', (W, H), 40))
    wall.free().fill(wallflow, None, 23, 100, 1, step=21, pick=wallcol, bound=(0, 0, W, 1250), layer='wall', drift=13 * t)
    p.col.paste(wall.col.crop((0, 0, W, 1240)), (0, 0)); p.hi.paste(wall.hi.crop((0, 0, W, 1240)), (0, 0))
    # window: the sky is the only thing that turns
    win = rect(668, 276, 290, 368)
    p.region([rect(640, 250, 346, 424)], C('#C58A22'), lambda k: k.fill(const(1.57), pal('#E8B23A', '#C4871F', '#F6D25E'), 12, 70, 4), wob=3)
    sky = vortex([(745, 370, 80, 1), (900, 500, 75, -1)], -.2)
    def skycol(x, y, r):
        d = math.hypot(x - 890, y - 350)
        if d < 36: return pal('#FFF3A0', '#FFD93A')[r.randint(0, 2)]
        if d < 70: return pal('#F5C430', '#FFE680', '#E99A1E')[r.randint(0, 3)]
        if y > 570 + 26 * math.sin(x / 40): return pal('#16356E', '#0E2450', '#2E6A5A')[r.randint(0, 3)]
        if math.sin(math.hypot(x - 745, y - 370) / 15) > .55: return pal('#EAF3F8', '#BFDCF0', '#F2E291')[r.randint(0, 3)]
        return pal('#2E78C8', '#55A0DC', '#1D5AA8', '#7FBBE6')[r.randint(0, 4)]
    p.region([win], C('#2460AC'), lambda k: k.fill(sky, None, 11, 52, 5, step=10, pick=skycol, layer='sky', drift=11 * t), wob=3)
    f = p.free(); r = np.random.RandomState(6)
    for q in (P('M813 280 L813 461 L811 642'), P('M670 456 L813 457 L956 458'), P('M640 660 L815 660 L990 662')):
        f.stroke(q, 17, C('#E9B33C'), r, 210)
    curtain(p); lamp(p)
    return p


def head_xf(s):
    b, k = s['bob'], s['shock']
    return 322 + 10 * s['hturn'], 652 + b * .5 - 14 * k, 2 * k + 6 * s['hturn'] + b * .15


def person(p, s):
    b, k = s['bob'], s['shock']
    off = (0, b)
    body = P(f'M268 {836+b} C206 {846+b} 150 {866+b} 128 {920+b} C100 990 100 1100 96 1240 L558 1240 C552 1130 548 1000 522 {924+b} C498 {866+b} 440 {848+b} 382 {836+b} Z', 24)
    neck = P(f'M272 748 L374 744 L382 {852+b} Q326 {896+b} 268 {854+b} Z')
    p.region([neck], C('#B9713F'), lambda st: st.fill(const(1.5), pal('#C98252', '#A9603A', '#DE9C66'), 13, 60, 10, origin=off))
    sh = along(P(f'M100 1240 C100 1040 120 {890+b} 268 {836+b} L382 {836+b} C520 {880+b} 556 1040 556 1240', 30))
    def shirt(x, y, r):
        if x < 190 + 30 * math.sin(y / 50): return pal('#0E1F57', '#172E73', '#243F8E')[r.randint(0, 3)]
        if (x - 300) * .7 + (y - 900) < -20 or x > 500: return pal('#49A3E0', '#73C4EA', '#2F7FD0')[r.randint(0, 3)]
        return pal('#1F55BC', '#2B6AD0', '#1A459C', '#3B86D8')[r.randint(0, 4)]
    p.region([body], C('#1D4BA6'), lambda st: st.fill(sh, None, 19, 100, 11, step=15, pick=shirt, origin=off))
    r = np.random.RandomState(12)
    if on('details'): p.free().stroke(P(f'M264 {840+b} Q326 {918+b} 386 {836+b}'), 17, C('#F0D070'), r, 220)
    if on('details'): p.free().stroke(body[:-1], 9, C('#0B1540'), r, 110, False)

    x, y, tilt = head_xf(s)
    T = lambda q: xf(q, x, y, tilt, (0, 150))
    tx, ty = 22 * s['hturn'], 18 * (s['hdown'] - .55)
    F = lambda a, c: tuple(T(np.array([(a + tx, c + ty)], float))[0])
    off = (x, y)
    for sd in (-1, 1):
        ear = T(ellipse(sd * 146, 20, 30, 44))
        p.region([ear], C('#C97E48'), lambda st: st.fill(around(F(sd * 146, 20)), pal('#E8A46A', '#C4743F'), 10, 38, 13 + sd, origin=off))
        if on('details'): p.free().stroke(ear, 6, C('#4A2418'), r, 90, False)
    face = T(P('M0 -182 C92 -182 146 -128 146 -46 C150 40 130 98 96 130 C66 160 34 174 0 174 C-34 174 -66 160 -96 130 C-130 98 -150 40 -146 -46 C-146 -128 -92 -182 0 -182 Z', 20))
    eyes = [F(-56, -6), F(56, -6)]
    cheek = [F(-94, 60), F(94, 60)]
    def skin(a, c, rr):
        if min(math.hypot(a - u, c - v) for u, v in cheek) < 42: return pal('#E9704A', '#F08A4E', '#F5A05A')[rr.randint(0, 3)]
        dx = a - x
        if dx < -74: return pal('#B8663C', '#C9763F', '#9C6A48', '#6E7E62')[rr.randint(0, 4)]
        if min(math.hypot(a - u, c - v) for u, v in eyes) < 66: return pal('#F7C98A', '#FFDFA6', '#EDB274')[rr.randint(0, 3)]
        return pal('#F2B474', '#F8C888', '#E79A5E', '#FFD89A')[rr.randint(0, 4)]
    p.region([face], C('#E29A60'), lambda st: st.fill(around(*eyes), None, 13, 52, 14, step=10, pick=skin, origin=off, height=120), wob=3)
    if on('details'):
        p.free().stroke(face, 8, C('#3A1C20'), r, 80, False)
        # eyes: paint dabbed thick, strokes already fanning round them
        ink = C('#101838')
        px, py = s['lx'] * 16, s['ly'] * 15
        for sd, (cx, cy) in zip((-1, 1), eyes):
            rx, ry = 35 + 4 * k, 24 + 20 * k
            white = ellipse(cx, cy, rx, ry, tilt)
            p.region([white], C('#EFEBD0'), lambda st: st.fill(around((cx, cy)), pal('#FFFBE6', '#DCE8E4', '#F4EBC0'), 8, 28, 16 + sd, origin=(cx, cy), height=110), wob=1.5)
            p.free().stroke(white[27:46], 7, C('#3A1C22'), r, 180, False)
            p.free().stroke(white[3:21], 4, C('#A8603A'), r, 130, False)
            f = p.free()
            cc = np.array((cx + px, cy + py * min(1, ry / 38)))
            f.stroke(ellipse(*cc, 8, 8), 13 - k * 2, C('#1E4E9E'), r, 190, False)
            f.stroke([cc - (2, 1), cc + (2, 1)], 19 - 4 * k, ink, r, 200, False)
            f.stroke([cc - (6, 7), cc - (4, 6)], 8, C('#FFFFFF'), r, 255, False)
            lift = 30 * k
            a, m_, z = F(sd * 96, -48 - lift * .5), F(sd * 58, -66 - lift * 1.4), F(sd * 20, -46 - lift)
            f.stroke(P(f'M{a[0]} {a[1]} Q{m_[0]} {m_[1]} {z[0]} {z[1]}'), 19, C('#1B1430'), r, 230)
        n0, n1, n2, n3 = F(6, -18), F(-2, 30), F(-22, 56), F(14, 58)
        f = p.free()
        f.stroke(P(f'M{n0[0]} {n0[1]} Q{n1[0]} {n1[1]} {n2[0]} {n2[1]}'), 11, C('#A6522E'), r, 220)
        f.stroke(P(f'M{n2[0]} {n2[1]} Q{(n2[0]+n3[0])/2} {n3[1]+10} {n3[0]} {n3[1]}'), 11, C('#A6522E'), r, 200)
        f.stroke([F(10, -6), F(14, 36)], 9, C('#FFE6AE'), r, 240, False)
        mx, my = F(0, 108)
        if k < .2:
            f.stroke(P(f'M{mx-34} {my-4} Q{mx} {my+14} {mx+34} {my-6}'), 12, C('#8E2E2A'), r, 210)
        else:
            o = ellipse(mx, my + 4 + 6 * k, 17 + 14 * k, 9 + 32 * k, tilt)
            p.region([o], C('#3A0E1C'), lambda st: st.fill(around((mx, my + 40)), pal('#4A1220', '#2A0A1C', '#6B1C28'), 10, 34, 20, origin=(mx, my)), wob=1)
            p.free().stroke(o, 9, C('#A83A30'), r, 220, False)
            p.free().stroke(P(f'M{mx-14} {my+26*k+12} Q{mx} {my+20*k} {mx+15} {my+26*k+13}'), 11, C('#E0645A'), r, 190)
    hair = T(P('M-150 -18 C-182 -96 -164 -172 -104 -198 C-82 -246 -12 -252 22 -224 C60 -258 136 -226 134 -190 C188 -166 184 -76 150 -14 L132 -30 C132 -82 112 -112 84 -122 C30 -96 -36 -100 -76 -134 C-88 -104 -112 -92 -128 -86 C-136 -66 -140 -44 -140 -24 Z'))
    hf = vortex([F(-20, -160) + (90, 1), F(100, -150) + (60, -1)], .3)
    p.region([hair], C('#131634'), lambda st: st.fill(hf, pal('#0E1030', '#1B1E46', '#2B2452', '#1A3260', '#090A20', '#4A3050'), 11, 66, 22, step=8, origin=off, height=190), wob=7)


def laptop(p):
    lid = P('M64 982 Q66 956 90 956 L434 956 Q458 956 460 980 L488 1224 L96 1224 Z')
    def col(x, y, r):
        if (x - 60) + (y - 950) * .7 < 190: return pal('#E8F2EE', '#CFE2EC', '#FFFBE0')[r.randint(0, 3)]
        if x > 390: return pal('#5B6C9E', '#6E7FB0', '#48598C')[r.randint(0, 3)]
        return pal('#9FB3D4', '#B6CADF', '#8CA0C8', '#A9C4C8')[r.randint(0, 4)]
    p.region([lid], C('#93A6C8'), lambda st: st.fill(const(1.15, .18, 70), None, 17, 85, 30, step=14, pick=col, height=110), wob=3)
    r = np.random.RandomState(31)
    f = p.free()
    if on('details'): f.stroke(lid[:-1], 9, C('#1C2A5C'), r, 170, False)
    for rad, c in ((30, '#F4C534'), (16, '#FFE680')) if on('details') else ():
        f.stroke(ellipse(276, 1090, rad, rad, 0, 24), 13, C(c), r, 220)
    f.stroke([(86, 1232), (506, 1228)], 22, C('#6C7CA8'), r, 200)


def desk(p):
    r = np.random.RandomState(40)
    for q in ('M72 1300 L70 1760', 'M808 1300 L810 1762'):
        pts = P(q); f = p.free()
        f.stroke(np.linspace(pts[0], pts[-1], 6), 46, C('#7A3C18'), r, 170)
        f.stroke(np.linspace(pts[0] - (10, 0), pts[-1] - (10, 0), 6), 14, C('#D98A30'), r, 210)
    top = P('M-20 1236 L874 1238 L878 1312 L-20 1316 Z')
    def col(x, y, r):
        if y < 1258: return pal('#F4C24A', '#FFD870', '#E8A832')[r.randint(0, 3)]
        if y > 1292: return pal('#5A2810', '#742F12', '#43200F')[r.randint(0, 3)]
        return pal('#C0681E', '#A8521A', '#D98228', '#8E4416')[r.randint(0, 4)]
    p.region([top], C('#A8581C'), lambda st: st.fill(const(0, .09, 80), None, 15, 130, 41, step=12, pick=col), wob=4)


def cat(p, s):
    r = np.random.RandomState(50)
    orange = ('#E8741C', '#F5901F', '#D25E12', '#FFA92E', '#C24E10')
    tail = P('M566 1206 C470 1256 366 1220 374 1130 C380 1070 456 1048 478 1096 C490 1132 448 1150 430 1124 C426 1160 478 1184 570 1150 Z')
    tl = along(P('M560 1176 C470 1210 400 1190 404 1128 C408 1086 446 1078 456 1104', 30))
    def stripes(cols, dark, per, ax=.2, ay=1.0, org=0):
        def f(x, y, rr):
            if math.sin((x * ax + y * ay - org) / per * TWO) > .55: return C(dark[rr.randint(0, len(dark))])
            return C(cols[rr.randint(0, len(cols))])
        return f
    dk = ('#8E2E0C', '#A43A0C', '#6E2410')
    p.region([tail], C('#D2661A'), lambda st: st.fill(tl, None, 12, 60, 51, step=9, pick=stripes(orange, dk, 54, 1.0, .5)), wob=9)
    body = P('M592 958 C528 986 494 1080 494 1160 C492 1226 520 1242 600 1242 L700 1242 C756 1240 764 1190 748 1110 C732 1016 694 962 640 956 Z')
    def bodycol(x, y, rr):
        if ((x - 628) / 58) ** 2 + ((y - 1120) / 104) ** 2 < 1: return pal('#FFF2C8', '#FFE3A8', '#F2D9C0', '#DCE6E4')[rr.randint(0, 4)]
        if x < 546: return pal('#A8400E', '#8A300E', '#C25214')[rr.randint(0, 3)]
        return stripes(orange, dk, 46, .15)(x, y, rr)
    bf = along(P('M520 1240 C488 1110 540 970 640 956 C730 990 752 1110 750 1240', 30))
    p.region([body], C('#D8661A'), lambda st: st.fill(bf, None, 13, 60, 52, step=10, pick=bodycol), wob=9)
    if on('details'): p.free().stroke(P('M596 960 C528 986 494 1080 494 1160 C492 1220 520 1238 556 1240'), 8, C('#3A1208'), r, 100, False)
    if on('details'): p.free().stroke(P('M642 958 C694 962 732 1016 748 1110 C764 1190 756 1236 706 1240'), 8, C('#3A1208'), r, 100, False)
    for i, x in enumerate((592, 654)):
        paw_ = ellipse(x, 1222, 34, 23)
        p.region([paw_], C('#E8D0A0'), lambda st: st.fill(const(1.4), pal('#FFF2C8', '#F2D9A8', '#FFFBE8'), 10, 34, 53 + i), wob=3)
        if on('details'): p.free().stroke(paw_, 6, C('#5A2408'), r, 130, False)
        for dx in (-10, 10) if on('details') else (): p.free().stroke([(x + dx, 1228), (x + dx, 1243)], 4, C('#5A2408'), r, 100, False)
    x, y, rot = 598 + 8 * s['turn'], 884, 6 * s['turn']
    T = lambda q: xf(q, x, y, rot, (0, 80))
    F = lambda a, c: tuple(T(np.array([(a + 16 * s['turn'], c)], float))[0])
    off = (x, y)
    ears = [T(P(f'M{sd*34} -80 L{sd*118} -162 Q{sd*140} -110 {sd*122} -18 Z')) for sd in (-1, 1)]
    head = T(P('M0 -104 L22 -94 L44 -102 C94 -92 128 -54 130 -4 L164 10 L138 24 L166 44 L132 50 L144 74 C110 70 76 108 0 108 C-76 108 -110 70 -144 74 L-132 50 L-166 44 L-138 24 L-164 10 L-130 -4 C-128 -54 -94 -92 -44 -102 L-22 -94 Z'))
    for sd, e in zip((-1, 1), ears):
        p.region([e], C('#D2661A'), lambda st: st.fill(const(1.57 - sd * .6), pal(*orange), 10, 44, 55 + sd, origin=off), wob=5)
        inner = T(P(f'M{sd*66} -84 L{sd*108} -132 Q{sd*120} -100 {sd*108} -56 Z'))
        p.region([inner], C('#C8505A'), lambda st: st.fill(const(1.57 - sd * .6), pal('#E8746A', '#F2968A', '#B8405A'), 8, 30, 57 + sd, origin=off), wob=3)
        if on('details'): p.free().stroke(e, 7, C('#3A1208'), r, 110, False)
    eyes = [F(-52, -12), F(52, -12)]
    muz = [F(-26, 46), F(26, 46), F(0, 74)]
    def headcol(a, c, rr):
        if min(math.hypot(a - u, (c - v) * 1.25) for u, v in muz) < 36: return pal('#FFF2C8', '#FFE3A8', '#FFFBE8', '#DCE6E4')[rr.randint(0, 4)]
        d = min(math.hypot(a - u, c - v) for u, v in eyes)
        if d < 52: return pal('#FFB63C', '#FFCB55', '#F59A22')[rr.randint(0, 3)]
        if c < y - 52 and math.sin((a - x) / 11) > .35: return C(dk[rr.randint(0, 3)])
        if abs(a - x) > 88 and math.sin((c - y) / 9) > .45: return C(dk[rr.randint(0, 3)])
        return C(orange[rr.randint(0, 5)])
    p.region([head], C('#E0701A'), lambda st: st.fill(around(*eyes), None, 11, 46, 59, step=8.5, pick=headcol, origin=off), wob=7)
    if not on('details'): return
    p.free().stroke(head, 7, C('#3A1208'), r, 100, False)
    ink = C('#14102C'); lid = s['lid']; f = p.free()
    for sd, (cx, cy) in zip((-1, 1), eyes):
        if lid > .9:
            f.stroke(P(f'M{cx-32} {cy+6} Q{cx} {cy-24} {cx+32} {cy+6}'), 14, ink, r, 230)
            continue
        cut = -34 + 66 * lid
        a = np.linspace(0, TWO, 60)
        shape = np.c_[cx + 34 * np.cos(a), np.maximum(cy + 33 * np.sin(a), cy + cut)]
        p.region([shape], C('#E8D84A'), lambda st: st.fill(around((cx, cy)), pal('#F4E85A', '#CFE055', '#FFF6A0'), 8, 26, 61 + sd, origin=(cx, cy), height=120), wob=1)
        f = p.free()
        px = cx - 12 + 3 * s['turn']
        f.stroke([(px, max(cy - 12, cy + cut)), (px, cy + 18)], 18, ink, r, 220, False)
        f.stroke([(px - 5, cy + 2), (px - 4, cy + 3)], 8, C('#FFFFFF'), r, 255, False)
        f.stroke(P(f'M{cx-37} {cy+cut} Q{cx} {cy+cut-7} {cx+37} {cy+cut}'), 12, ink, r, 220)
        f.stroke(shape[(shape[:, 1] > cy + cut + 3)], 4, C('#7A2C0C'), r, 150, False)
    nx, ny = F(0, 28)
    f.stroke([(nx - 11, ny), (nx + 11, ny)], 13, C('#D94A5A'), r, 240, False)
    f.stroke([(nx, ny), (nx, ny + 10)], 11, C('#C23A50'), r, 220, False)
    m = s['pleased']
    f.stroke([(nx, ny + 12), (nx, ny + 26)], 6, ink, r, 180, False)
    for sd in (-1, 1):
        f.stroke(P(f'M{nx} {ny+25} Q{nx+sd*20} {ny+46+5*m} {nx+sd*(42+8*m)} {ny+28-13*m}'), 8, ink, r, 200, False)
        for dy, ey in ((36, 16), (52, 58), (66, 92)):
            a, b = F(sd * 66, dy), F(sd * 190, ey)
            f.stroke(P(f'M{a[0]} {a[1]} Q{(a[0]+b[0])/2} {(a[1]+b[1])/2-9} {b[0]} {b[1]}'), 5, C('#FFF6D8'), r, 220, False)


def paw(p, s):
    px, py = s['px'], s['py']
    sx, sy = 668, 1076
    mx, my = (sx + px) / 2, (sy + py) / 2 + 24
    a = limb((sx, sy), (mx, my), (px - 8, py), 38, 27)
    flow = along(P(f'M{sx} {sy} Q{2*mx-(sx+px)/2} {2*my-(sy+py)/2} {px} {py}', 20))
    def col(x, y, r):
        if x > px - 20: return pal('#FFF2C8', '#FFE3A8', '#FFFBE8')[r.randint(0, 3)]
        if math.sin((x - sx) / 11) > .6: return pal('#8E2E0C', '#A43A0C')[r.randint(0, 2)]
        return pal('#F5901F', '#FFA92E', '#E8741C', '#FFB84A')[r.randint(0, 4)]
    p.region([a, ellipse(px, py, 39, 31)], C('#E8741C'), lambda st: st.fill(flow, None, 12, 48, 70, step=8.5, pick=col, origin=(px, py)), wob=4)
    if not on('details'): return
    r = np.random.RandomState(71); f = p.free()
    n = len(a); f.stroke(a[3:18], 7, C('#3A1208'), r, 120, False); f.stroke(a[29:45], 7, C('#3A1208'), r, 120, False)
    f.stroke(ellipse(px, py, 39, 31)[-14:].tolist() + ellipse(px, py, 39, 31)[:18].tolist(), 7, C('#3A1208'), r, 120, False)
    for dy in (-9, 10): f.stroke([(px + 18, py + dy), (px + 37, py + dy + 1)], 5, C('#5A2408'), r, 120, False)


def cup(p, s):
    cx, cy, cr = s['cx'], s['cy'], s['cr']
    T = lambda q: xf(q, cx, cy, cr)
    r = np.random.RandomState(80)
    h = T(P('M58 -44 C142 -58 142 58 54 46'))
    p.free().stroke(h, 24, C('#0E6E74'), r, 200)
    body = T(P('M-70 -82 L70 -82 L61 62 Q56 86 32 86 L-32 86 Q-56 86 -61 62 Z'))
    def col(x, y, rr):
        a = math.radians(-cr)
        u = (x - cx) * math.cos(a) - (y - cy) * math.sin(a)
        if u < -32: return pal('#0A4E62', '#0E6070', '#123C58')[rr.randint(0, 3)]
        if 14 < u < 38: return pal('#A8F0E0', '#7CE0D4', '#D8FAE8')[rr.randint(0, 3)]
        return pal('#14A0A0', '#1FB8B0', '#0E8890', '#2CC8B8')[rr.randint(0, 4)]
    p.region([body], C('#128E92'), lambda st: st.fill(const(math.radians(cr + 90)), None, 13, 66, 81, step=10, pick=col, origin=(cx, cy)), wob=2)
    f = p.free()
    if on('details'): f.stroke(body, 7, C('#08283C'), r, 120, False)
    rim = T(ellipse(0, -82, 70, 19))
    p.region([rim], C('#F0E4C0'), lambda st: st.fill(const(math.radians(cr)), pal('#FFF6D8', '#E8D8A8'), 8, 40, 82, origin=(cx, cy)), wob=1)
    liq = T(ellipse(0, -81, 56, 12))
    p.region([liq], C('#3A1C0E'), lambda st: st.fill(const(math.radians(cr)), pal('#4A2410', '#2E1408', '#6E3A18'), 8, 40, 83, origin=(cx, cy)), wob=1)


def taper(f, q, w0, w1, c, r, hv, shift=(0, 0), n=7):
    """a stroke that thins along its way, drawn as overlapping pieces"""
    step = max(1, (len(q) - 1) // n)
    for i in range(0, len(q) - 1, step):
        u = i / max(1, len(q) - 1)
        seg = q[i:i + step + 2] + np.array(shift)
        f.stroke(seg, w0 + (w1 - w0) * u, C(c), r, hv, False)


def coffee(p, s):
    """one swirling stroke leaves the cup: wide at the rim, curling thin in the air"""
    u = s['spill']
    if u is None: return
    r = np.random.RandomState(90)
    f = p.free()
    mx, my = story.mouth_of_cup(s)
    k = min(1, u / .14); fade = max(0, 1 - max(0, u - .22) * 3.4)
    d = splash(s, loose=True)                       # the old-cartoon splash: short, wide, round bumps
    if d:
        pts = path(d.split(' M')[0], 22)[0]
        top = pts[:-1]
        foot = (pts[0] + top[-1]) / 2
        p.region([pts], C('#4A220C'), lambda st: st.fill(along(top), pal('#3E1C0A', '#5C2E12', '#6E3814'), 11, 44, 92, step=9, origin=(mx, my)), wob=2)
        f = p.free()
        for j, (g_, col, ww) in enumerate(((.86, '#6E3814', 17), (.64, '#8A4A1E', 15), (.42, '#5C2E12', 14))):
            q = foot + (top - foot) * g_
            f.stroke(q[6:-6], ww, C(col), r, 185 + 8 * j)
        f.stroke(pts, 7, C('#1E0C04'), r, 120, False)
        upper = foot + (top - foot) * .93
        f.stroke(upper[10:58], 9, C('#E8AE62'), r, 250, False)       # the one light edge, over the left bumps
    for i, (x, y, sz, a) in enumerate(drops(s)[:5] if d else drops(s)):
        rr = np.random.RandomState(91 + i)
        a = math.radians(a)
        dv = np.array((math.sin(a), -math.cos(a)))
        c = np.array((x, y), float)
        for u_ in np.linspace(0, 1, 9):                 # a smooth tear: dabs growing toward the round end
            q = c + dv * sz * 2.1 * (1 - u_)
            p.free().stroke([q, q - dv], sz * (.25 + 1.65 * u_ ** 1.4), C('#3E1C0A'), rr, 185, False)
        p.free().stroke([c, c - dv * 2], sz * 2, C('#4A220C'), rr, 210, False)
        p.free().stroke([c - (4, 5), c - (1, 2)], sz * .55, C('#E09A50'), rr, 250, False)
    if u > .25:
        g = min(1, (u - .25) * 1.4)
        # a flat pool: level strokes, longest in the middle, with two glints
        for i, (dy, half) in enumerate(((-18, 55), (-9, 92), (1, 112), (11, 98), (20, 62))):
            x = 915 + 8 * math.sin(i * 2.3)
            q = [(x - half * g, 1766 + dy * g), (x, 1766 + dy * g + 3), (x + half * g, 1766 + dy * g - 1)]
            f.stroke(P(f'M{q[0][0]} {q[0][1]} Q{q[1][0]} {q[1][1]} {q[2][0]} {q[2][1]}'), 6 + 12 * g, C(('#3A1A08', '#5C2E12', '#4A220C')[i % 3]), r, 190)
        for x, w in ((-40, 34), (26, 20)):
            f.stroke([(915 + x * g, 1760), (915 + (x + w) * g, 1759)], 5, C('#C8823E'), r, 250, False)


def picture(t):
    p = room(t)
    s = state(t)
    person(p, s); laptop(p); desk(p)
    r = np.random.RandomState(95)
    p.free().stroke(P('M100 1243 L310 1242 L520 1241'), 11, C('#3A1C14'), r, 60, False)
    cat(p, s); cup(p, s); paw(p, s); coffee(p, s)
    if s['mark'] > .05 and on('details'):
        for d in ('M508 556 L556 516', 'M524 620 L582 604', 'M492 506 L516 450'):
            p.free().stroke(P(d), 17 * s['mark'], C('#FFE066'), r, 230)
    return p.done(t)


if __name__ == '__main__':
    run(picture, set_step, STEPS, PICS, hold=3)
