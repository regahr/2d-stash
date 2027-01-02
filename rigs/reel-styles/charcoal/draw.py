"""Charcoal on rough paper, rubbed-out ghosts behind what moves, and only the cup is red.
python3.11 draw.py --t 2.3 --out still.png"""
import math, random
import numpy as np
from PIL import Image, ImageDraw
import story
from story import state, drops, splash
from geom import *

story.EASE = 'smooth'

STEPS = ['wall', 'masses', 'shade', 'lines', 'faces', 'lights', 'grain', 'red', 'movement']
PICS = {'9a': 1.4, '9b': 2.6}
STEP = len(STEPS)


def on(name): return STEP > STEPS.index(name)


def set_step(n):
    global STEP
    STEP = n


def _tooth():
    a = np.clip(.5 * noise(3.6, 21, W, H) + .3 * noise(8, 22, W, H) + .2 * noise(2.6, 23, W, H, sx=6), 0, 1)
    return (a - a.mean()) / a.std()

TOOTH = _tooth().astype(np.float32)
SMUDGE = noise(120, 24)
SMUDGE2 = noise(38, 25)


def streaks(angle, seed):
    """long parallel rubbing marks"""
    t = noise(2.6, seed, 2600, 2600, sx=22)
    im = Image.fromarray((t * 255).astype(np.uint8)).rotate(angle, Image.BILINEAR).crop((650, 650, 650 + 1200, 650 + 1200))
    a = np.asarray(im, np.float32) / 255
    return a - a.mean()


STREAK = {k: streaks(k, 30 + i) for i, k in enumerate((45, -30, 80, 5))}


class Draw:
    def __init__(s, d=None): s.d = d if d is not None else np.zeros((H, W), np.float32)

    def view(s, box):
        x0, y0, x1, y1 = box
        return s.d[y0:y1, x0:x1]

    def tone(s, polys, val, off=(0, 0), ang=45, tex=.5, form=.35, soft=.8, opaque=1.0, grad=None, shift=26):
        """a rubbed mass of charcoal, darker on the side away from the light"""
        if not on('shade'): form, grad = 0, None
        if not on('lines'): tex *= .15
        box = bbox(polys, 40)
        m = mask(polys, box)
        if m is None: return None
        m = blur(m, soft)
        x0, y0, x1, y1 = box
        v = np.full(m.shape, val, np.float32)
        v += sample(STREAK[ang], box, off) * tex * (.22 + val * .35) + (sample(SMUDGE2, box, off) - .5) * .22 * tex
        if form:
            lit = blur(np.roll(np.roll(m, -shift, 0), -shift, 1), shift * .5)
            v += np.clip(1 - lit, 0, 1) * form
        if grad is not None:
            yy, xx = np.mgrid[y0:y1, x0:x1]
            v += grad(xx, yy)
        view = s.view(box)
        view += (np.clip(v, 0, 1.15) - view) * m * opaque
        return m

    def rub(s, polys, amount, soft=10, off=(0, 0), ang=-30):
        """the eraser or a thumb: lighten (amount > 0) or smear darker (amount < 0)"""
        if not on('lights' if amount > 0 else 'shade'): return
        box = bbox(polys, int(soft * 3 + 4))
        m = mask(polys, box)
        if m is None: return
        m = blur(m, soft) * np.clip(1 + sample(STREAK[ang], box, off) * 2.4, 0, 1.5)
        view = s.view(box)
        if amount > 0: view *= 1 - np.clip(m * amount, 0, 1)
        else: view += m * -amount * (1 - np.clip(view, 0, 1))

    def layer(s, lines, val, clip=None, box=None):
        """lines = [(points, width)], drawn together"""
        if not lines: return
        if box is None: box = bbox([np.asarray(p) for p, _ in lines], 14)
        x0, y0, x1, y1 = box
        if x1 <= x0 or y1 <= y0: return
        im = Image.new('L', ((x1 - x0) * 2, (y1 - y0) * 2), 0)
        d = ImageDraw.Draw(im)
        for p, w in lines:
            d.line([tuple(v) for v in (np.asarray(p) - (x0, y0)) * 2], fill=255, width=max(1, int(w * 2)), joint='curve')
        m = np.asarray(im.resize((x1 - x0, y1 - y0), Image.BOX), np.float32) / 255
        if clip is not None: m = m * mask(clip, box)
        view = s.view(box)
        view += (val - view) * m

    def line(s, pts, w=5.0, val=.95, seed=0, passes=2, taper=True):
        """a charcoal contour: thick in the middle, thin at the ends, gone over twice"""
        if not on('lines'): return
        pts = np.asarray(pts, float)
        L = np.r_[0, np.cumsum(np.hypot(*np.diff(pts, axis=0).T))]
        if L[-1] < 2: return
        u = np.linspace(0, L[-1], max(6, int(L[-1] / 8)))
        q = np.c_[np.interp(u, L, pts[:, 0]), np.interp(u, L, pts[:, 1])]
        r = random.Random(seed)
        for k in range(passes):
            ph, ph2 = r.random() * 6, r.random() * 6
            j = np.c_[np.sin(u / 41 + ph), np.cos(u / 31 + ph2)] * (1.2 + 2.2 * k)
            p = q + j
            segs = []
            n = len(p)
            for i in range(n - 1):
                f = math.sin(math.pi * (i + .5) / (n - 1)) if taper else 1
                segs.append((p[i:i + 2], w * (.45 + .75 * f) * (1 if k == 0 else .45)))
            s.layer(segs, val if k == 0 else val * .75)

    def fur(s, polys, flow, n, length, w, val, off, seed, bend=0, size=None, at=(0, 0)):
        """short strokes inside a shape; they are placed from `off`, so they move with it"""
        if not on('lines'): return
        box = bbox(polys, 10)
        x0, y0, x1, y1 = box
        if x1 <= x0 or y1 <= y0: return
        a = np.vstack(polys)
        w_, h_ = a.max(0) - a.min(0)
        c = (a.max(0) + a.min(0)) / 2
        r = random.Random(seed)
        # offsets from the anchor, rounded so the marks do not swim when the outline changes
        cx, cy = c - off
        if size is not None: (w_, h_), (cx, cy) = size, at
        lines = []
        for _ in range(n):
            p = np.array((off[0] + cx + (r.random() - .5) * w_, off[1] + cy + (r.random() - .5) * h_))
            th = flow(*p) + (r.random() - .5) * .35
            d = np.array((math.cos(th), math.sin(th))) * length * (.5 + r.random())
            mid = p + d / 2 + np.array((-d[1], d[0])) * bend
            lines.append((np.array((p, mid, p + d)), w * (.5 + r.random())))
        s.layer(lines, val, clip=polys, box=box)


def to_image(d, red=None):
    ink = np.clip(d, 0, 1.15)
    # the grain of the paper takes the charcoal on its peaks and leaves the pits pale
    if on('grain'): ink = np.clip(ink * 1.08 + TOOTH * (.045 + .06 * (1 - np.abs(ink * 2 - 1))) * np.clip(ink * 6, 0, 1), 0, 1)
    paper = np.array((226, 221, 211), np.float32) + TOOTH[:, :, None] * 5 * on('grain') + (SMUDGE_FULL[:, :, None] - .5) * 16
    black = np.array((24, 23, 24), np.float32)
    c = paper + (black - paper) * ink[:, :, None]
    if red is not None and on('red'):
        m, shade = red                                       # the one coloured thing
        g = TOOTH * .10 * on('grain')
        s = np.clip(shade + g, 0, 1)[:, :, None]
        mid, dark, light = np.array((196, 30, 36.)), np.array((70, 4, 14.)), np.array((240, 120, 100.))
        rc = np.where(s > .5, mid + (dark - mid) * (s - .5) * 2, light + (mid - light) * s * 2)
        c = c + (rc - c) * (m * np.clip(1 + TOOTH * .10, 0, 1))[:, :, None]
    return Image.fromarray(np.clip(c, 0, 255).astype(np.uint8))


SMUDGE_FULL = sample(SMUDGE, (0, 0, W, H)).astype(np.float32)


def const(a): return lambda x, y: a
def radial(cx, cy, turn=0): return lambda x, y: math.atan2(y - cy, x - cx) + turn


_bg = None


def room():
    g = Draw()
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    edge = np.clip(((xx - 420) / 760) ** 2 + ((yy - 760) / 1050) ** 2, 0, 1.4)
    g.d[:] = .10 + edge * .34 + (SMUDGE_FULL - .5) * .24 + sample(STREAK[45], (0, 0, W, H)) * .10 + sample(STREAK[-30], (0, 0, W, H)) * .05
    g.rub([ellipse(420, 600, 300, 330)], .55, soft=90)
    if not on('masses'): return g
    # window: the light, wiped clean with the eraser
    win = rect(668, 276, 292, 368)
    g.tone([rect(646, 254, 336, 412)], .62, ang=80, form=.2, shift=14)
    g.tone([win], .05, ang=-30, tex=.35, form=0)
    g.tone([P('M668 560 Q740 510 800 545 Q860 500 960 540 L960 644 L668 644 Z')], .34, ang=5, form=0, soft=4)
    g.rub([P('M690 300 L800 290 L700 430 Z')], .8, soft=8)
    for i, q in enumerate((P('M668 276 L960 276 L962 646 L666 644 Z'), P('M812 278 L814 642'), P('M668 452 L960 450'))):
        g.line(q, 10 if i else 7, .88, 3 + i, taper=False)
    g.tone([P('M632 652 L1000 650 L996 680 L640 684 Z')], .45, ang=5, form=.4, shift=10)
    g.line(P('M630 652 L1002 650'), 6, .9, 8)
    # the lower wall and floor sink into black
    g.tone([rect(-20, 1290, 1120, 500)], .62, ang=80, form=0, grad=lambda x, y: (y - 1290) / 1400, soft=8)
    g.tone([rect(-20, 1750, 1120, 190)], .45, ang=5, form=0)
    g.line(P('M-10 1752 L1090 1748'), 5, .9, 9, taper=False)
    return g


def head_xf(s):
    b, k = s['bob'], s['shock']
    return 322 + 10 * s['hturn'], 650 + b * .5 - 14 * k, 2 * k + 6 * s['hturn'] + b * .15


def man_shapes(s, dx=0, dy=0):
    b = s['bob']
    x, y, tilt = head_xf(s)
    T = lambda q: xf(q, x + dx, y + dy, tilt, (0, 160))
    body = P(f'M262 {830+b} C214 {852+b} 158 {852+b} 128 {900+b} C96 960 106 1080 92 1240 L560 1240 C548 1090 566 980 524 {906+b} C494 {856+b} 440 {860+b} 386 {826+b} Z', 22) + (dx * .3, dy * .3)
    neck = P(f'M268 736 L376 730 L386 {852+b} Q326 {884+b} 262 {852+b} Z') + (dx * .6, dy * .6)
    face = T(P('M-6 -184 C84 -184 134 -126 132 -38 C136 6 128 48 118 82 C106 122 62 166 12 172 C-40 172 -94 130 -112 86 C-128 42 -134 0 -134 -40 C-134 -128 -90 -184 -6 -184 Z', 20))
    hair = T(P('M-136 -10 C-164 -80 -158 -150 -118 -180 L-124 -196 L-92 -198 C-70 -226 -40 -228 -18 -220 L-6 -240 L18 -222 C60 -236 104 -222 120 -196 L146 -196 L136 -174 C166 -140 160 -70 134 -2 L122 -20 C126 -70 112 -104 88 -122 C40 -104 -20 -112 -58 -130 C-66 -112 -90 -104 -108 -100 C-122 -72 -122 -40 -120 -16 Z'))
    return x + dx, y + dy, tilt, T, body, neck, face, hair


def man(g, s):
    x, y, tilt, T, body, neck, face, hair = man_shapes(s)
    b, k = s['bob'], s['shock']
    off = (0, b)
    g.tone([neck], .24, off=off, ang=80, grad=lambda xx, yy: np.clip((870 - yy) / 260, 0, .45))
    m = g.tone([body], .68, off=off, ang=-30, form=.32, shift=44)
    g.rub([P(f'M140 {920+b} C170 {870+b} 230 {864+b} 262 {850+b} C220 {920+b} 180 980 160 1100 Z')], .55, soft=16, off=off)
    for i, d in enumerate((f'M262 {834+b} Q322 {900+b} 386 {830+b}', f'M262 {848+b} Q322 {920+b} 392 {842+b}', f'M196 {950+b} Q170 1040 198 1180',
                           f'M214 {962+b} Q230 990 252 1000', f'M480 {940+b} Q450 1040 472 1150')):
        g.line(P(d), 6, .97, 40 + i)
    g.line(body[:-1], 7, .97, 46, taper=False)
    off = (x, y)
    tx, ty = 20 * s['hturn'], 16 * (s['hdown'] - .55)
    F = lambda a, c: tuple(T(np.array([(a + tx, c + ty)], float))[0])
    for sd in (-1, 1):
        ear = T(ellipse(sd * 134, 12, 25, 42, sd * -8))
        g.tone([ear], .34, off=off, form=.3, shift=10); g.line(ear, 4.5, .9, 48 + sd)
        g.line(T(P(f'M{sd*134} -12 Q{sd*152} 4 {sd*130} 30')), 4, .8, 50 + sd)
    g.tone([face], .09, off=off, ang=80, tex=.25, form=.34, shift=44)
    # hard side shadow under brow, nose and jaw
    for d, v in (('M-132 -36 C-132 20 -122 70 -94 110 C-62 150 -40 164 -8 172 C-46 128 -76 90 -90 40 C-98 6 -92 -30 -100 -60 Z', .34),
                 ('M4 -6 C14 30 40 50 50 66 L8 70 Z', .36), ('M-40 152 Q10 180 60 148 Q20 196 -40 152 Z', .5)):
        g.rub([T(P(d) + (tx, ty))], -v * .75, soft=9, off=off, ang=80)
    for sd in (-1, 1): g.rub([ellipse(*F(sd * 56, -6), 50, 36)], -.22, soft=11)
    g.line(face[:-1], 5, .93, 52, taper=False)
    if on('faces'):
        r = random.Random(53)
        dots = []
        for _ in range(260):
            a, c = r.uniform(-92, 92), r.uniform(80, 166)
            if (a / 100) ** 2 + ((c - 66) / 104) ** 2 > 1 or (abs(a) < 50 and c < 130): continue
            p = np.array(F(a, c)); dots.append((np.array((p, p + (1.5, 3))), 2.6))
        g.layer(dots, .55)
        px, py = s['lx'] * 14, s['ly'] * 12
        for sd in (-1, 1):
            cx, cy = F(sd * 55, -2)
            rx, ry = 35 + 3 * k, 15 + 17 * k
            eye = P(f'M{cx-rx} {cy+2} C{cx-rx*.5} {cy-ry*1.25} {cx+rx*.5} {cy-ry*1.25} {cx+rx} {cy} C{cx+rx*.5} {cy+ry*1.1} {cx-rx*.5} {cy+ry*1.1} {cx-rx} {cy+2} Z', 20)
            g.tone([eye], .015, tex=.1, form=0, soft=.5)
            iris = ellipse(cx + px, cy + py * .8, 14 - 2 * k, 14 - 2 * k)
            m = mask([eye], bbox([eye], 20)); box = bbox([eye], 20)
            mi = mask([iris], box) * m
            v = g.view(box); v += (.93 - v) * mi
            g.tone([ellipse(cx + px - 5, cy + py * .8 - 5, 4, 4)], 0, tex=0, form=0)
            g.line(eye[:39], 7.5, 1, 54 + sd, passes=1)
            g.line(eye[38:], 3, .8, 56 + sd, passes=1)
            g.line(P(f'M{cx-rx+4} {cy-ry-9} Q{cx} {cy-ry-24} {cx+rx} {cy-ry-8}'), 3, .6, 58 + sd, passes=1)
            lift = 30 * k
            a, m_, z = F(sd * 100, -38 - lift * .5), F(sd * 58, -54 - lift * 1.3), F(sd * 14, -40 - lift)
            g.line(P(f'M{a[0]} {a[1]} Q{m_[0]} {m_[1]} {z[0]} {z[1]}'), 16, 1, 60 + sd)
        for i, d in enumerate((((8, -24), (10, 20), (26, 54)), ((26, 54), (14, 68), (-2, 60)), ((-18, 52), (-24, 66), (-8, 66)))):
            a, b_, c = (F(*q) for q in d)
            g.line(P(f'M{a[0]} {a[1]} Q{b_[0]} {b_[1]} {c[0]} {c[1]}'), 5, .88, 62 + i)
        mx, my = F(2, 108)
        if k < .2:
            g.line(P(f'M{mx-36} {my} Q{mx} {my+6} {mx+36} {my-2}'), 8, .97, 66)
            g.line(P(f'M{mx-18} {my+20} Q{mx} {my+25} {mx+18} {my+19}'), 4, .7, 67)
        else:
            o = ellipse(mx, my + 2 + 5 * k, 19 + 13 * k, 9 + 28 * k, tilt)
            g.tone([o], .97, tex=.15, form=0)
            g.tone([ellipse(mx, my - 14 - 14 * k + 10, 14 + 8 * k, 5)], .12, tex=0, form=0)
            g.line(o, 6, 1, 68, taper=False)
    # short dark hair: a black mass, strokes combed over it, a few lights wiped out
    g.tone([hair], .90, off=off, ang=45, form=.1)
    g.fur([hair], radial(x + 30, y - 40, 1.9), 190, 38, 3, 1.05, np.array((x, y)), 70, size=(340, 250), at=(0, -125))
    g.fur([T(P('M-100 -200 C-40 -236 60 -232 110 -190 C40 -200 -40 -176 -110 -130 Z'))], radial(x, y, 1.9), 40, 32, 2.6, .38, np.array((x, y)), 71, size=(240, 130), at=(0, -165))
    g.line(hair[:-1], 4, .95, 72, passes=1, taper=False)


def laptop(g):
    lid = P('M64 982 Q66 956 90 956 L434 954 Q458 954 461 980 L490 1224 L96 1228 Z')
    g.tone([lid], .34, ang=45, tex=.8, form=.3, grad=lambda x, y: np.clip((x - 200) / 500, -.2, .45))
    g.rub([P('M130 960 L230 956 L170 1224 L110 1226 Z')], .75, soft=10, ang=80)
    g.line(lid, 7, .98, 80, taper=False)
    g.tone([P('M82 1222 L512 1216 L508 1244 L90 1248 Z')], .62, ang=5, form=.2, shift=8)
    g.line(P('M80 1222 L514 1216'), 6, 1, 81); g.line(P('M90 1248 L508 1244'), 6, 1, 82)
    g.tone([ellipse(277, 1090, 27, 27)], .72, tex=.4, form=0, soft=1.5)


def desk(g):
    for i, d in enumerate(('M62 1300 L106 1302 L98 1762 L64 1760 Z', 'M784 1302 L832 1300 L826 1764 L794 1762 Z')):
        g.tone([P(d)], .78, ang=80, form=.2, shift=16); g.line(P(d), 5, 1, 84 + i)
        g.line(np.array((P(d)[0] + (12, 16), P(d)[3] + (10, -30))), 5, .3, 86 + i)
    top = P('M-20 1236 L876 1236 L878 1266 L-20 1270 Z'); side = P('M-20 1266 L878 1262 L874 1312 L-20 1318 Z')
    g.tone([top], .12, ang=5, form=0); g.tone([side], .66, ang=5, form=.2, shift=10)
    for i, d in enumerate(('M-10 1236 L876 1235', 'M-10 1267 L878 1263', 'M-10 1316 L874 1311', 'M877 1236 L874 1312')):
        g.line(P(d), 5.5, 1, 88 + i, taper=False)
    g.line(P('M60 1290 Q200 1282 340 1292'), 4, .3, 92); g.line(P('M480 1288 Q600 1296 800 1284'), 4, .3, 93)


def cat_shapes(s):
    x, y, rot = 600 + 8 * s['turn'], 882, 6 * s['turn']
    T = lambda q: xf(q, x, y, rot, (0, 90))
    body = P('M574 950 C560 1010 508 1056 498 1130 C488 1210 524 1242 590 1242 L708 1242 C748 1236 752 1180 734 1124 C716 1068 676 1030 662 950 Z', 22)
    head = T(P('M0 -98 C28 -102 56 -92 78 -74 L122 -158 C142 -110 138 -60 116 -30 C124 -8 122 8 114 22 L152 44 L112 46 L128 66 L88 62 C64 88 36 100 0 100 C-36 100 -64 88 -88 62 L-128 66 L-112 46 L-152 44 L-114 22 C-122 8 -124 -8 -116 -30 C-138 -60 -142 -110 -122 -158 L-78 -74 C-56 -92 -28 -102 0 -98 Z', 18))
    return x, y, rot, T, body, head


def cat(g, s):
    x, y, rot, T, body, head = cat_shapes(s)
    tail = limb((560, 1214), (372, 1226), (420, 1066), 30, 15)
    g.tone([tail], .34, ang=-30, form=.35, shift=14)
    g.fur([tail], lambda a, c: math.atan2(c - 1150, a - 470) + 1.5, 90, 26, 3, .82, np.array((470, 1150)), 100)
    for i, d in enumerate(('M412 1094 L446 1104', 'M392 1142 L428 1138', 'M410 1190 L440 1166', 'M458 1220 L472 1190')):
        g.line(P(d), 13, .93, 101 + i)
    g.line(tail[:-1], 5, .97, 106, taper=False)
    g.tone([body], .36, ang=45, form=.38, shift=34)
    g.rub([ellipse(628, 1100, 44, 110)], .75, soft=16, ang=80)
    flow = lambda a, c: math.atan2(c - 980, a - 622) + (.0 if c < 1100 else 0)
    g.fur([body], flow, 300, 24, 2.4, .74, np.array((620, 1100)), 107)
    g.fur([ellipse(628, 1090, 46, 100)], const(1.62), 70, 26, 2.4, .08, np.array((620, 1100)), 108)
    for i, d in enumerate(('M512 1104 Q548 1096 576 1124', 'M500 1148 Q536 1138 566 1164', 'M504 1192 Q534 1186 556 1204',
                           'M726 1110 Q704 1110 688 1130', 'M740 1152 Q716 1150 698 1168', 'M574 1004 Q594 1018 600 1040')):
        g.line(P(d), 12, .92, 110 + i)
    g.line(body[:-1], 5.5, .97, 117, taper=False)
    g.line(P('M548 1128 C530 1170 536 1220 578 1236'), 6, .93, 118)
    for i, px in enumerate((596, 654)):
        paw_ = ellipse(px, 1224, 30, 21)
        g.tone([paw_], .10, form=.4, shift=9); g.line(paw_, 5, .97, 119 + i, taper=False)
        for dx in (-9, 9): g.line(P(f'M{px+dx} 1230 L{px+dx} 1245'), 3.5, .9, 121, passes=1)
    F = lambda a, c: tuple(T(np.array([(a + 15 * s['turn'], c)], float))[0])
    off = np.array((x, y))
    g.rub([ellipse(x + 10, y + 16, 140, 120)], -.22, soft=22)
    g.tone([head], .33, off=off, ang=45, form=.35, shift=30)
    g.fur([head], radial(*F(0, 20)), 330, 18, 2.2, .74, off, 123, size=(300, 270), at=(0, -20))
    for sd in (-1, 1):
        inner = T(P(f'M{sd*84} -76 L{sd*116} -130 Q{sd*124} -90 {sd*108} -52 Z'))
        g.tone([inner], .08, off=off, form=.5, shift=8); g.line(inner, 3, .7, 125 + sd, passes=1)
    for i, d in enumerate(('M0 -96 L0 -58', 'M-32 -90 L-22 -60', 'M32 -90 L22 -60', 'M-118 2 L-86 10', 'M118 2 L86 10', 'M-112 26 L-84 28', 'M112 26 L84 28')):
        q = P(d); g.line(np.array((F(*q[0]), F(*q[-1]))), 9, .93, 130 + i)
    g.rub([ellipse(*F(-25, 48), 36, 28), ellipse(*F(25, 48), 36, 28), ellipse(*F(0, 74), 34, 22)], .9, soft=5)
    g.line(head[:-1], 5, .97, 138, taper=False)
    if not on('faces'): return
    lid = s['lid']
    for sd in (-1, 1):
        cx, cy = F(sd * 50, -10)
        if lid > .9:
            g.line(P(f'M{cx-34} {cy+6} Q{cx} {cy-24} {cx+34} {cy+4}'), 11, 1, 140 + sd)
            continue
        cut = -30 + 56 * lid
        a = np.linspace(0, 2 * math.pi, 60)
        eye = np.c_[cx + 35 * np.cos(a), np.maximum(cy + 28 * np.sin(a) - sd * 4 * np.cos(a), cy + cut)]
        g.tone([eye], .06, tex=.2, form=0, soft=.5, grad=lambda xx, yy: np.clip((cy - yy + 10) / 90, 0, .3))
        u = cx - 12 + 3 * s['turn']
        g.tone([ellipse(u, cy + 6, 9, 20)], .98, tex=0, form=0, soft=.5)
        g.tone([ellipse(u - 4, cy + 4, 4, 4)], 0, tex=0, form=0)
        g.line(eye, 4.5, .95, 142 + sd, passes=1, taper=False)
        g.line(P(f'M{cx-40} {cy+cut+sd*3} Q{cx} {cy+cut-7} {cx+40} {cy+cut-sd*3}'), 9, 1, 144 + sd)
    nx, ny = F(0, 28)
    g.tone([P(f'M{nx-15} {ny} Q{nx} {ny-9} {nx+15} {ny} L{nx} {ny+16} Z')], .82, tex=.2, form=0)
    m = s['pleased']
    g.line(np.array(((nx, ny + 12), (nx, ny + 27))), 5, 1, 146)
    for sd in (-1, 1):
        g.line(P(f'M{nx} {ny+26} Q{nx+sd*20} {ny+47+5*m} {nx+sd*(42+8*m)} {ny+28-13*m}'), 7, 1, 147 + sd)
        for j, (dy, ey) in enumerate(((38, 20), (52, 60), (66, 96))):
            a, b = F(sd * 62, dy), F(sd * 190, ey)
            q = P(f'M{a[0]} {a[1]} Q{(a[0]+b[0])/2} {(a[1]+b[1])/2-9} {b[0]} {b[1]}')
            g.layer([(q + (0, 3), 2.6)], .75); g.layer([(q, 2.6)], .02)


def paw_shape(s):
    px, py = s['px'], s['py']
    sx, sy = 672, 1070
    mx, my = (sx + px) / 2, (sy + py) / 2 + 24
    return sx, sy, px, py, limb((sx, sy), (mx, my), (px - 8, py), 35, 24), ellipse(px, py, 36, 28)


def paw(g, s):
    sx, sy, px, py, a, f = paw_shape(s)
    g.tone([a, f], .30, off=(px, py), ang=-30, form=.4, shift=18)
    flow = const(math.atan2(py - sy, px - sx) + .15)
    if on('lines'):                              # paw fur is placed along the leg, so it stretches with it
        r = random.Random(150)
        S, E, ang = np.array((sx, sy), float), np.array((px, py), float), math.atan2(py - sy, px - sx)
        nr = np.array((-math.sin(ang), math.cos(ang)))
        strands = []
        for _ in range(90):
            p = S + (E - S) * r.random() + nr * (r.random() - .5) * 70
            th = ang + .15 + (r.random() - .5) * .35
            d = np.array((math.cos(th), math.sin(th))) * 20 * (.5 + r.random())
            strands.append((np.array((p, p + d)), 2.3 * (.5 + r.random())))
        g.layer(strands, .72, clip=[a])
    g.rub([ellipse(px + 8, py, 24, 22)], .8, soft=6)
    ang = math.atan2(py - sy, px - sx)
    for i, u in enumerate((.42, .62)):
        c = np.array((sx + (px - sx) * u, sy + (py - sy) * u + 12)); n = np.array((-math.sin(ang), math.cos(ang))) * 30
        g.line(np.array((c - n, c)), 10, .9, 151 + i)
    g.line(a[3:18], 5, .97, 153); g.line(a[28:45], 5, .97, 154)
    g.line(np.vstack([f[-16:], f[:20]]), 5, .97, 155)
    for dy in (-8, 9): g.line(np.array(((px + 17, py + dy), (px + 35, py + dy + 1))), 3.5, .9, 156, passes=1)


def cup_shapes(s):
    cx, cy, cr = s['cx'], s['cy'], s['cr']
    T = lambda q: xf(q, cx, cy, cr)
    body = T(P('M-70 -82 L70 -82 L61 62 Q56 86 32 86 L-32 86 Q-56 86 -61 62 Z'))
    handle = T(P('M56 -50 C150 -66 152 66 52 54 L55 30 C108 42 112 -36 60 -24 Z', 20))
    return T, body, handle


def cup(s):
    """returns (coverage, shade) of the red cup"""
    T, body, handle = cup_shapes(s)
    m = np.zeros((H, W), np.float32); sh = np.zeros((H, W), np.float32) + .5
    box = bbox([body, handle], 20)
    x0, y0, x1, y1 = box
    if x1 <= x0 or y1 <= y0: return m, sh
    cx, cy, a = s['cx'], s['cy'], math.radians(-s['cr'])
    yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
    u = (xx - cx) * math.cos(a) - (yy - cy) * math.sin(a)
    v = (xx - cx) * math.sin(a) + (yy - cy) * math.cos(a)
    shade = .52 + np.clip(-u / 70, -1, 1) * .22 + np.clip(v - 30, 0, 60) / 260 + sample(STREAK[80], box, (cx, cy)) * .5
    shade -= .42 * np.exp(-((u - 24) / 11) ** 2) * (v > -60) * (v < 60)
    rim = mask([T(ellipse(0, -82, 72, 20))], box); liq = mask([T(ellipse(0, -81, 57, 12))], box)
    mm = np.maximum(mask([body, handle], box), rim)
    shade = shade * (1 - rim) + .22 * rim
    sh[y0:y1, x0:x1] = shade
    m[y0:y1, x0:x1] = mm * (1 - liq)
    return m, sh


def cup_lines(g, s):
    T, body, handle = cup_shapes(s)
    liq = T(ellipse(0, -81, 57, 12))
    g.tone([liq], .88, tex=.3, form=0, soft=.5)


def cup_outline(d, s):
    """black charcoal edge drawn on the red cup (kept out of the red)"""
    g = Draw(np.zeros((H, W), np.float32))
    T, body, handle = cup_shapes(s)
    g.line(body[:-1], 5.5, 1, 160, taper=False)
    g.line(handle[:20], 5, 1, 161); g.line(handle[21:], 4, 1, 162)
    g.line(T(ellipse(0, -82, 72, 20)), 4, 1, 163, taper=False)
    return g.d


def coffee(g, s):
    u = s['spill']
    if u is None: return
    d = splash(s)
    off = (s['cx'], s['cy'])
    if d:
        pts = path(d)[0]
        g.rub([(pts - pts.mean(0)) * 1.25 + pts.mean(0)], -.22, soft=18, off=off)
        g.tone([pts], .78, off=off, ang=-30, tex=.9, form=.2, shift=20)
        g.line(pts, 5, 1, 170, taper=False)
        mid = pts.mean(0)
        g.rub([(pts[2:34] - mid) * .55 + mid + (-6, -8)], .62, soft=9, off=off, ang=45)
        g.line((pts[4:30] - mid) * .6 + mid, 5, .12, 171)
        g.line((pts[6:20] - mid) * .74 + mid, 9, .02, 174, passes=1)
    for i, (x, y, sz, a) in enumerate(drops(s)):
        tear = xf(P(f'M0 {-sz*2.1} C{sz*.5} {-sz*.6} {sz*1.15} {-sz*.1} {sz*1.15} {sz*.35} C{sz*1.15} {sz*1.6} {-sz*1.15} {sz*1.6} {-sz*1.15} {sz*.35} C{-sz*1.15} {-sz*.1} {-sz*.5} {-sz*.6} 0 {-sz*2.1} Z'), x, y, a)
        g.tone([tear], .82, off=(x, y), form=.2, shift=7); g.line(tear, 3.5, 1, 172 + i, passes=1)
        g.rub([ellipse(x - sz * .3, y + sz * .1, sz * .35, sz * .5)], .8, soft=2.5)
        g.line(xf(np.array(((0, -sz * 2.6), (0, -sz * 5))), x, y, a), 3, .6, 180 + i, passes=1)
    if u > .25:
        k = min(1, (u - .25) * 1.4)
        st = ellipse(915, 1765, 40 + 90 * k, 12 + 24 * k)
        g.tone([st], .88, form=0, soft=3); g.rub([ellipse(915, 1765, 60 + 110 * k, 24 + 30 * k)], -.35, soft=14)


def ghost(g, t, s):
    """what was drawn a moment ago, half rubbed out: the paw, the cup, the head"""
    for i, (back, val) in enumerate(((.62, .42), (.30, .62))):
        o = state(max(0, t - back))
        # the head: its old place, pushed a little further so the rubbing reads
        h0, h1 = head_xf(o), head_xf(s)
        dx, dy, dr = h0[0] - h1[0], h0[1] - h1[1], h0[2] - h1[2]
        turned = abs(o['shock'] - s['shock']) * 14 + abs(o['hturn'] - s['hturn']) * 12 + abs(o['hdown'] - s['hdown']) * 20
        if turned > 4:
            far = min(1, turned / 14)
            k = (2.4 if i == 0 else 1.6) * far
            *_, body, neck, face, hair = man_shapes(o, dx * k - (34 - 14 * i) * far, dy * k + (22 - 8 * i) * far)
            g.rub([face], -val * .5, soft=7); g.rub([hair], -val * .95, soft=6)
            g.line(face[:-1], 5, val + .2, 200 + i, passes=1, taper=False)
            g.line(hair[:-1], 5, val + .2, 202 + i, passes=1, taper=False)
            for sd in (-1, 1):
                ex, ey = head_xf(o)[0] + dx * (k - 1) - (34 - 14 * i) * far + sd * 55, head_xf(o)[1] + dy * (k - 1) + (22 - 8 * i) * far
                g.line(P(f'M{ex-30} {ey} Q{ex} {ey-18} {ex+30} {ey}'), 4, val + .2, 204 + i, passes=1)
    # the eraser has been along the way the cup and paw went
    if s['spill'] is not None and s['spill'] < .9:
        g.rub([P('M760 1060 Q860 990 960 1080 Q900 1040 770 1090 Z')], .65, soft=9, ang=5)
        g.rub([limb((790, 1150), (900, 1120), (960, 1250), 8, 26)], .6, soft=10, ang=45)


def old_poses(g, s, t, keep):
    """paw and cup as they stood a moment ago: wiped with the eraser, their outline still there"""
    for i, (back, val) in enumerate(((.62, .55), (.30, .85))):
        o = state(max(0, t - back))
        h = Draw(g.d.copy())
        went = abs(o['px'] - s['px']) + abs(o['py'] - s['py'])
        if went > 24:
            sx, sy, px, py, a, f = paw_shape(o)
            up = (0, (58 - 10 * i) * min(1, went / 120))                    # set a little low so it is not hidden by the leg
            h.rub([a + up, f + up], .34 + .14 * i, soft=5, off=(px, py))
            h.line(a[3:18] + up, 5.5, val, 190 + i, passes=1, taper=False)
            h.line(np.vstack([f[-16:], f[:24]]) + up, 5.5, val, 192 + i, passes=1, taper=False)
        went = abs(o['cx'] - s['cx']) + abs(o['cy'] - s['cy']) + abs(o['cr'] - s['cr'])
        if went > 24:
            T, body, handle = cup_shapes(o)
            up = np.array((-70 + 34 * i, -112 + 30 * i)) * np.clip((went - 30) / 60, 0, 1)
            mid = body.mean(0) + up
            c = Draw(g.d.copy())                                # no edge, rim or handle: only a thumb smear
            c.rub([ellipse(mid[0], mid[1], 54, 64, -20)], -(.24 + .08 * i), soft=14, ang=-30)
            c.rub([ellipse(mid[0] - 12, mid[1] - 8, 30, 44, -20)], .35, soft=11, ang=-30)
            left = np.clip(1 - (went - 190) / 140, 0, 1)     # once the cup is far away its old outline has been wiped
            h.d += (c.d - g.d) * left
        g.d += (h.d - g.d) * keep


def picture(t):
    global _bg
    if _bg is None: _bg = room()
    s = state(t)
    g = Draw(_bg.d.copy())
    if not on('masses'): return to_image(g.d)
    # hard shadow on the wall, thrown from the upper left
    *_, body, neck, face, hair = man_shapes(s)
    x, y, rot, T, cbody, chead = cat_shapes(s)
    wall = g.d[:1236].copy()
    g.rub([np.clip(q + (74, 34), 0, 1236) for q in (body, face, hair, cbody, chead)], -.34, soft=7)
    if on('movement'): ghost(g, t, s)
    man(g, s); laptop(g); desk(g)
    g.rub([ellipse(310, 1250, 260, 14), ellipse(640, 1245, 170, 14)], -.6, soft=6)
    if t <= 2.22: g.rub([ellipse(s['cx'], 1245, 84, 12)], -.6, soft=5)
    cat(g, s); paw_behind = False
    m, sh = cup(s)
    edge = cup_outline(g.d, s)
    if not on('red'):                            # until it gets its colour the cup is grey charcoal like the rest
        T, body, handle = cup_shapes(s)
        g.tone([body, handle], .34, off=(s['cx'], s['cy']), form=.4, shift=16)
    cup_lines(g, s)
    # the paw and the coffee lie over the cup: note what they cover
    before = g.d.copy()
    paw(g, s); coffee(g, s)
    sx, sy, px, py, a, f = paw_shape(s)
    cover = [a, f]
    d = splash(s)
    if d: cover.append(path(d)[0])
    box = (0, 0, W, H)
    keep = 1 - mask(cover, box, 1)
    if on('lines'): g.d += (edge - g.d) * np.clip(edge, 0, 1) * keep
    if on('movement'): old_poses(g, s, t, 1 - np.clip(np.maximum(m * keep * 1.5, mask(cover, box, 1) + blur(mask(cover, box, 1), 5)), 0, 1))
    if s['mark'] > .05 and on('faces'):
        for i, d in enumerate(('M506 556 L552 520', 'M524 618 L580 606', 'M492 508 L514 452')):
            g.line(P(d), 10 * s['mark'], .95, 210 + i)
    return to_image(g.d, (m * keep, sh))


if __name__ == '__main__':
    run(picture, set_step, STEPS, PICS, hold=3)
