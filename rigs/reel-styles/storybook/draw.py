"""Watercolour children's book. python3.11 draw.py --t 2.3 --out still.png"""
import math
import numpy as np
from PIL import Image, ImageDraw
import story
from story import state, drops, splash
from geom import *

story.EASE = 'float'

N_LOW, N_MID, N_FINE = noise(110, 1), noise(34, 2), noise(5, 3)
N_WX, N_WY = noise(26, 4), noise(26, 5)
N_BLOOM = np.clip(noise(75, 6) * .75 + noise(14, 7) * .25, 0, 1)
TOOTH = np.clip(.55 * noise(4, 8, W, H) + .45 * noise(9, 9, W, H), 0, 1)
PAPER = np.array((.985, .962, .915), np.float32) * (1 - .10 * (TOOTH - .5))[:, :, None]
PENCIL = (.36, .31, .34)


# the making steps in order; a step picture shows only what is listed up to it
STEPS = ['washes', 'colour', 'edges', 'shade', 'pencil', 'faces', 'runover', 'movement']
PICS = {'8a': 1.4, '8b': 2.3}
STEP = len(STEPS)


def on(name): return STEP > STEPS.index(name)


def set_step(n):
    global STEP
    STEP = n


def C(h): return np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)], np.float32)


class Sheet:
    def __init__(s):
        s.figure = False
        s.c = PAPER.copy()
        s.pen = np.zeros((H, W), np.float32)

    def wash(s, polys, col, k=.8, off=(0, 0), opaque=0, wob=7, edge=.9, gran=.5, bloom=.5, soft=1.2, grad=None, fade=None):
        """one wet wash: ragged edge, pigment pooled at the rim, grain settling in the paper, pale blooms"""
        if s.figure and not opaque and not on('shade'): return           # a second, see-through layer is shading
        if s.figure and not on('colour'): return
        if not on('edges'): edge, gran, bloom = 0, 0, 0
        box = bbox(polys, int(wob + soft * 3 + 6))
        m = mask(polys, box, 1)
        if m is None: return
        h, w = m.shape
        dx = ((sample(N_WX, box, off) - .5) * 2 * wob).astype(int)
        dy = ((sample(N_WY, box, off) - .5) * 2 * wob).astype(int)
        yy, xx = np.mgrid[0:h, 0:w]
        m = m[np.clip(yy + dy, 0, h - 1), np.clip(xx + dx, 0, w - 1)]
        m = blur(m, soft)
        x0, y0, x1, y1 = box
        view = s.c[y0:y1, x0:x1]
        if opaque:
            view += (PAPER[y0:y1, x0:x1] - view) * (m * opaque)[:, :, None]
            s.pen[y0:y1, x0:x1] *= 1 - np.clip(m * 1.4 - .2, 0, 1) * opaque
        low, mid = sample(N_LOW, box, off), sample(N_MID, box, off)
        if not on('edges'): low, mid = low * 0 + .5, mid * 0 + .5
        rim = np.clip(m - blur(m, 9), 0, 1) * np.clip(mid * 1.8 - .25, 0, 1.3)
        d = m * k * (.55 + .75 * low + .25 * (mid - .5))
        if bloom:
            b = sample(N_BLOOM, box, off)
            inside = np.clip((b - .62) * 9, 0, 1)
            ring = np.clip(1 - np.abs(b - .62) * 28, 0, 1)
            d *= 1 - .45 * bloom * inside
            d += m * ring * .16 * bloom * k
        d += rim * edge * k * 1.5
        d *= 1 + gran * (.55 - TOOTH[y0:y1, x0:x1]) * 1.1
        if grad is not None: d *= grad(xx + x0, yy + y0)
        if fade is not None: d *= fade[y0:y1, x0:x1]
        view *= 1 - np.clip(d, 0, 1)[:, :, None] * (1 - col)

    def line(s, pts, w=3.0, a=.75, seed=0, gap=True):
        """soft pencil: two thin, slightly wandering passes"""
        if not on('pencil' if gap else 'faces'): return
        pts = np.asarray(pts, float)
        box = bbox([pts], 12)
        x0, y0, x1, y1 = box
        if x1 <= x0 or y1 <= y0: return
        im = Image.new('L', ((x1 - x0) * 2, (y1 - y0) * 2), 0)
        d = ImageDraw.Draw(im)
        # resample so the wander is even along the line
        L = np.r_[0, np.cumsum(np.hypot(*np.diff(pts, axis=0).T))]
        if L[-1] < 1: return
        u = np.linspace(0, L[-1], max(4, int(L[-1] / 9)))
        q = np.c_[np.interp(u, L, pts[:, 0]), np.interp(u, L, pts[:, 1])]
        r = np.random.RandomState(seed)
        for k, (ww, al) in enumerate(((w, 255), (w * .6, 150))):
            ph = r.rand(2) * 6
            j = np.c_[np.sin(u / 37 + ph[0]), np.cos(u / 29 + ph[1])] * (1.0 + 1.6 * k)
            p = [tuple(v) for v in (q + j - (x0, y0)) * 2]
            cut = len(p) if not (gap and k) else int(len(p) * .65)
            d.line(p[:cut], fill=al, width=max(1, int(ww * 2)), joint='curve')
        m = np.asarray(im.resize((x1 - x0, y1 - y0), Image.BOX), np.float32) / 255
        v = s.pen[y0:y1, x0:x1]
        np.maximum(v, m * a, out=v)

    def dot(s, x, y, rx, ry, col, rot=0, a=1.0):
        if not on('faces'): return
        p = ellipse(x, y, rx, ry, rot)
        box = bbox([p], 3)
        m = mask([p], box, 3)
        if m is None: return
        x0, y0, x1, y1 = box
        v = s.c[y0:y1, x0:x1]
        v += (col - v) * (m * a)[:, :, None]
        s.pen[y0:y1, x0:x1] *= 1 - m * a

    def lift(s, x, y, rx, ry, k=.8, soft=12):
        """a thirsty brush takes paint off again: a highlight of bare paper"""
        p = ellipse(x, y, rx, ry)
        box = bbox([p], soft * 3)
        m = mask([p], box, 2)
        if m is None: return
        x0, y0, x1, y1 = box
        m = blur(m, soft) * np.clip(.4 + 1.2 * sample(N_MID, box, (x, y)), 0, 1) * k
        v = s.c[y0:y1, x0:x1]
        v += (PAPER[y0:y1, x0:x1] - v) * m[:, :, None]
        s.pen[y0:y1, x0:x1] *= 1 - m * .7

    def run_over(s, polys, col, k, off, soft=7):
        """a wet drop of colour left to run across the drawn line: the line softens under it"""
        box = bbox(polys, 60)
        m = mask(polys, box, 1)
        if m is not None:
            x0, y0, x1, y1 = box
            s.pen[y0:y1, x0:x1] *= 1 - blur(m, soft) * .6
        s.wash(polys, col, k, off=off, opaque=.2, wob=22, edge=1.2, gran=.6, bloom=.9, soft=soft)

    def done(s):
        pen = s.pen * np.clip(1.35 - 1.1 * TOOTH, 0, 1)
        c = s.c + (np.array(PENCIL, np.float32) - s.c) * pen[:, :, None]
        return Image.fromarray((np.clip(c, 0, 1) * 255 + .5).astype(np.uint8))


_yy, _xx = np.mgrid[0:H, 0:W].astype(np.float32)
# the picture fades to bare paper toward its edges, like a vignette in a book
_r = ((_xx - 540) / 620) ** 2 + ((_yy - 950) / 1000) ** 2 + (sample(N_LOW, (0, 0, W, H)) - .5) * .5
VIG = np.clip((1.12 - _r) * 2.6, 0, 1).astype(np.float32)
_bg = None


def room():
    sh = Sheet()
    sh.wash([ellipse(520, 700, 610, 780)], C('#E9B9A0'), .42, wob=30, bloom=1, fade=VIG, edge=.5)
    sh.wash([ellipse(180, 420, 300, 330)], C('#9EC3C0'), .38, wob=34, bloom=1, fade=VIG, edge=.4)
    sh.wash([ellipse(860, 1000, 300, 330)], C('#C9B7D6'), .34, wob=34, bloom=1, fade=VIG, edge=.4)
    # window: sky, two hills, a tree, and warm light falling in
    win = P('M662 640 L662 390 Q664 268 806 262 Q948 268 950 390 L950 640 Z')
    sh.wash([win], C('#7FB6DE'), .62, opaque=1, wob=5, bloom=1, grad=lambda x, y: np.clip(1.25 - (y - 262) / 420, .2, 1.2))
    sh.wash([ellipse(878, 350, 36, 36)], C('#FFD25A'), .95, opaque=1, wob=4)
    sh.wash([P('M664 560 Q730 470 806 540 Q870 590 948 520 L948 636 L664 636 Z')], C('#8DBB6E'), .75, wob=8)
    sh.wash([P('M664 600 Q800 540 948 606 L948 638 L664 638 Z')], C('#4E8F68'), .7, wob=6)
    sh.wash([ellipse(716, 520, 30, 44), ellipse(738, 540, 24, 30)], C('#4E8F68'), .7, wob=8)
    for i, seg in enumerate((win, P('M806 264 L806 640'), P('M662 450 L950 450'), P('M640 644 L974 644'), P('M646 668 L968 668'))):
        sh.line(seg, 4, .8, i)
    sh.wash([P('M936 232 Q1030 250 1044 330 Q1000 520 1060 720 Q990 760 930 700 Q990 520 940 380 Z')], C('#E8826F'), .6, opaque=.8, wob=9)
    sh.line(P('M938 236 Q1028 252 1042 330 Q1000 520 1058 716'), 3, .6, 9)
    sh.line(P('M610 232 L1040 232'), 5, .7, 11)
    sh.wash([P('M662 300 L950 300 L620 1230 L250 1230 Z')], C('#FFD477'), .22, wob=30, bloom=0, edge=.1, soft=18)
    # a small shelf, above the head
    _shelf(sh)
    return sh


def _up(p): return np.asarray(p, float) - (0, 170)
def _w(sh, polys, *a, **k): sh.wash([_up(p) for p in polys], *a, **k)
def _l(sh, p, *a): sh.line(_up(p), *a)


def _shelf(sh):
    _w(sh, [ellipse(150, 372, 34, 52), ellipse(120, 390, 22, 30), ellipse(178, 396, 20, 26)], C('#6FA37A'), .7, wob=8)
    _w(sh, [P('M122 420 L180 420 L170 470 L132 470 Z')], C('#D98158'), .85, opaque=1, wob=3)
    _l(sh, P('M122 420 L180 420 L170 470 L132 470 Z'), 2.5, .7, 12)
    _w(sh, [rect(54, 470, 280, 18)], C('#B98A66'), .8, wob=4); _l(sh, P('M50 472 L336 470'), 3.5, .8, 13)
    for i, (x, hh, col) in enumerate(((214, 88, '#5C87B8'), (244, 74, '#E3A34A'), (274, 96, '#C76B7A'))):
        q = P(f'M{x} 470 L{x} {470-hh} L{x+24} {470-hh-3} L{x+24} 470 Z')
        _w(sh, [q], C(col), .75, opaque=1, wob=2.5); _l(sh, q, 2.2, .6, 20 + i)

def desk(sh):
    top = P('M-20 1236 Q420 1230 874 1238 Q884 1262 872 1306 Q420 1316 -20 1308 Z')
    sh.wash([P('M60 1300 L104 1302 L92 1760 L62 1758 Z'), P('M782 1302 L828 1300 L820 1762 L792 1760 Z')], C('#A8704F'), .8, opaque=1, wob=3)
    for i, d in enumerate(('M60 1308 L62 1758 L92 1760 L104 1308', 'M782 1308 L792 1760 L820 1762 L828 1306')): sh.line(P(d), 3, .65, 30 + i)
    sh.wash([ellipse(450, 1770, 520, 48)], C('#9AA6C8'), .45, wob=16, fade=VIG)
    sh.wash([top], C('#D89A62'), .82, opaque=1, wob=5, bloom=.8)
    sh.wash([rect(-20, 1276, 892, 32)], C('#9C6448'), .45, wob=5, bloom=.3)
    sh.line(top, 3.5, .75, 33); sh.line(P('M-10 1276 Q400 1270 872 1278'), 2.5, .6, 34)


def head_xf(s):
    b, k = s['bob'], s['shock']
    return 324 + 10 * s['hturn'], 650 + b * .5 - 16 * k, 2 * k + 6 * s['hturn'] + b * .15


def bag(sh):
    """a soft school bag leaning under the desk"""
    sack = P('M214 1774 C190 1700 200 1600 268 1566 C330 1538 420 1556 446 1620 C468 1680 470 1740 452 1776 C380 1792 280 1792 214 1774 Z')
    flap = P('M222 1616 C234 1560 300 1546 348 1552 C404 1556 436 1580 440 1624 L436 1676 Q334 1704 224 1672 Z')
    sh.wash([ellipse(330, 1776, 170, 20)], C('#7B6A9E'), .55, wob=8, edge=.2, bloom=0)
    sh.line(P('M290 1562 C288 1510 372 1506 374 1558'), 7, .7, 160)
    sh.wash([sack], C('#7C9A62'), .8, opaque=1, wob=8, bloom=.9)
    sh.wash([P('M214 1774 C190 1700 200 1600 262 1570 C236 1650 250 1730 290 1784 Z')], C('#4F6E4A'), .5, wob=8)
    sh.wash([flap], C('#5E7C4C'), .85, opaque=1, wob=5, bloom=.6)
    for x in (270, 390):                       # two straps with buckles
        strap = P(f'M{x-11} 1570 L{x+11} 1568 L{x+13} 1712 L{x-9} 1714 Z')
        sh.wash([strap], C('#B9743F'), .9, opaque=1, wob=2, bloom=0); sh.line(strap, 2.4, .6, x)
        sh.wash([rect(x - 13, 1668, 28, 22)], C('#E9C15A'), 1, opaque=1, wob=1.5, bloom=0); sh.line(rect(x - 13, 1668, 28, 22), 2.4, .7, x + 1)
    sh.line(sack, 3.4, .7, 161); sh.line(flap, 3, .7, 162)
    sh.line(P('M244 1734 Q330 1756 436 1730'), 2.6, .55, 163)
    sh.lift(372, 1606, 30, 20, .6, 9)


def run_over(sh, s):
    """last, loose washes that ignore the lines, and paper shining through"""
    x, y, tilt = head_xf(s)
    sh.run_over([ellipse(x - 138, y + 70, 30, 52, 20)], C('#F2A284'), .45, (x, y))
    sh.run_over([ellipse(x + 100, y - 178, 66, 40, 25)], C('#5A4878'), .7, (x, y))
    sh.run_over([ellipse(x - 170, 905 + s['bob'], 52, 46, 10)], C('#4A84CC'), .65, (0, s['bob']))
    cx = 598 + 8 * s['turn']
    sh.run_over([ellipse(cx - 112, 850, 52, 60, -30)], C('#F39024'), .8, (cx, 888))
    sh.run_over([ellipse(734, 1180, 50, 66, 10)], C('#E56A1C'), .72, (0, 0))
    sh.run_over([ellipse(420, 1176, 40, 44)], C('#F39024'), .7, (0, 0))
    sh.lift(x + 46 + 20 * s['hturn'], y - 78, 40, 24, .85, 10)
    sh.lift(x - 112, y + 16, 20, 34, .6, 9)
    sh.lift(cx + 70, 826, 38, 22, .8, 10)
    sh.lift(690, 1040, 22, 56, .7, 11)


def person(sh, s):
    b, k = s['bob'], s['shock']
    off = (0, b)
    body = P(f'M258 {834+b} C180 {842+b} 136 {900+b} 118 990 C100 1080 96 1170 92 1240 L556 1240 C552 1150 546 1040 520 {940+b} C500 {866+b} 446 {842+b} 392 {832+b} Z')
    sh.wash([P(f'M284 760 L368 756 L376 {846+b} Q326 {884+b} 274 {848+b} Z')], C('#F0A985'), .6, opaque=1, off=off, wob=3)
    sh.wash([body], C('#4C7FC4'), .8, opaque=1, off=off, wob=8)
    sh.wash([P(f'M118 990 C100 1080 96 1170 92 1240 L230 1240 C190 1140 190 1000 232 {880+b} C180 {895+b} 140 930 118 990 Z')], C('#34589C'), .45, off=off, wob=10)
    sh.line(body, 3.5, .7, 40); sh.line(P(f'M262 {836+b} Q326 {900+b} 390 {834+b}'), 4, .75, 41)
    sh.line(P(f'M200 {960+b} Q176 1060 196 1150'), 3, .5, 42)
    x, y, tilt = head_xf(s)
    T = lambda p: xf(p, x, y, tilt, (0, 140))
    tx, ty = 22 * s['hturn'], 18 * (s['hdown'] - .55)
    F = lambda px, py: tuple(T(np.array([(px + tx, py + ty)]))[0])
    off = (x, y)
    for sd in (-1, 1):
        ear = T(ellipse(sd * 150, 16, 28, 36))
        sh.wash([ear], C('#F2AC85'), .6, opaque=1, off=off, wob=3); sh.line(ear, 2.6, .65, 44 + sd)
    face = T(P('M0 -180 C96 -180 150 -110 148 -8 C146 96 88 162 0 162 C-88 162 -146 96 -148 -8 C-150 -110 -96 -180 0 -180 Z'))
    sh.wash([face], C('#F6BE98'), .55, opaque=1, off=off, wob=4, bloom=.4, edge=.7)
    sh.wash([T(P('M-148 -20 C-150 96 -88 162 0 162 C-60 120 -104 60 -100 -40 Z'))], C('#E8896C'), .35, off=off, wob=8)
    sh.line(face, 3.2, .62, 46)
    for sd in (-1, 1):
        sh.wash([ellipse(*F(sd * 92, 52), 38, 27)], C('#F0716C'), .55, off=off, wob=10, edge=0, soft=11, bloom=0, gran=.3)
    ink = C('#2E2430')
    px, py = s['lx'] * 14, s['ly'] * 13
    for sd in (-1, 1):
        cx, cy = F(sd * 56, 0)
        if k > .12:                                     # eyes grow round and white when startled
            rx, ry = 20 + 20 * k, 22 + 24 * k
            sh.dot(cx, cy, rx, ry, C('#FFFDF6'), tilt); sh.line(ellipse(cx, cy, rx, ry, tilt), 2.8, .85, 50 + sd)
        sh.dot(cx + px, cy + py, 16 - 1.5 * k, 19 - 3 * k, ink)
        sh.dot(cx + px - 6, cy + py - 7, 5.5, 5.5, C('#FFFDF6'))
        lift = 30 * k
        a, m_, z = F(sd * 88, -50 - lift * .6), F(sd * 56, -66 - lift * 1.3), F(sd * 26, -52 - lift)
        sh.line(P(f'M{a[0]} {a[1]} Q{m_[0]} {m_[1]} {z[0]} {z[1]}'), 9, .9, 53 + sd, gap=False)
    n0, n1, n2 = F(2, 26), F(-16, 52), F(6, 54)
    sh.line(P(f'M{n0[0]} {n0[1]} Q{n1[0]} {n1[1]} {n2[0]} {n2[1]}'), 3, .65, 55)
    mx, my = F(0, 100)
    if k < .2:
        sh.line(P(f'M{mx-28} {my-6} Q{mx} {my+14} {mx+28} {my-6}'), 5, .85, 56, gap=False)
    else:
        o = ellipse(mx, my + 4 + 6 * k, 16 + 13 * k, 9 + 30 * k, tilt)
        sh.dot(mx, my + 4 + 6 * k, 16 + 13 * k, 9 + 30 * k, C('#7A3440'), tilt)
        sh.dot(mx, my + 10 + 28 * k, 11 + 7 * k, 5 + 7 * k, C('#D9676A'), tilt)
        sh.line(o, 3.4, .8, 57)
    hair = T(P('M-158 10 C-196 -60 -184 -150 -118 -184 C-110 -232 -40 -244 -8 -220 C30 -258 118 -242 124 -196 C180 -184 198 -104 164 -36 C156 -8 156 8 146 22 C140 -40 132 -72 108 -96 C70 -74 30 -76 8 -108 C-10 -76 -56 -64 -96 -86 C-100 -60 -124 -48 -134 -40 C-140 -10 -144 4 -158 10 Z'))
    sh.wash([hair], C('#4A3340'), .95, opaque=1, off=off, wob=8, bloom=.7)
    sh.wash([T(P('M-110 -180 C-60 -225 40 -225 100 -195 C40 -190 -50 -170 -110 -130 Z'))], C('#8A5A52'), .35, off=off, wob=8)
    sh.line(hair, 3, .55, 58)
    for i, d in enumerate(('M-20 -222 Q8 -262 46 -250', 'M-118 -140 Q-70 -200 -10 -204', 'M40 -200 Q110 -190 138 -130')):
        sh.line(T(P(d)), 3, .7, 60 + i)


def laptop(sh):
    lid = P('M66 982 Q66 958 90 958 L432 954 Q456 954 460 978 L490 1222 L98 1226 Z')
    sh.wash([lid], C('#B9BED0'), .68, opaque=1, wob=4, bloom=.8, grad=lambda x, y: np.clip(1.4 - (x - 60) / 520, .45, 1.35))
    sh.line(lid, 3.5, .8, 70)
    base = P('M84 1220 L510 1214 Q524 1230 506 1242 L90 1248 Q74 1234 84 1220 Z')
    sh.wash([base], C('#8D93AC'), .75, opaque=1, wob=3); sh.line(base, 3, .75, 71)
    sh.wash([P('M272 1062 C284 1040 322 1076 272 1118 C222 1076 260 1040 272 1062 Z')], C('#E8826F'), .75, opaque=1, wob=3)


def cat(sh, s):
    off = (0, 0)
    orange, deep, cream = C('#F2963A'), C('#CF6420'), C('#FFF1D8')
    tail = P('M560 1200 C470 1250 372 1214 378 1130 C382 1070 448 1048 472 1092 C486 1124 452 1142 434 1122 C424 1158 466 1190 570 1160 Z')
    sh.wash([tail], orange, .88, opaque=1, off=off, wob=7)
    sh.wash([P('M472 1092 C448 1048 382 1070 378 1130 C410 1090 430 1100 434 1122 C452 1142 486 1124 472 1092 Z')], deep, .6, off=off, wob=7)
    sh.line(tail, 3, .6, 80)
    body = P('M590 960 C528 990 492 1100 494 1170 C496 1236 530 1240 600 1240 L704 1238 C752 1236 760 1190 744 1110 C728 1020 690 962 640 958 Z')
    sh.wash([body], orange, .85, opaque=1, off=off, wob=8, bloom=.8)
    sh.wash([P('M590 960 C528 990 492 1100 494 1170 C496 1236 530 1240 580 1240 C530 1170 544 1060 610 980 Z')], deep, .55, off=off, wob=10)
    sh.wash([ellipse(622, 1118, 58, 96)], cream, .9, opaque=.92, off=off, wob=10, edge=.05, soft=5)
    sh.line(body, 3.4, .68, 81)
    for i, d in enumerate(('M512 1118 Q540 1112 562 1132', 'M504 1154 Q534 1150 556 1170', 'M736 1082 Q714 1082 698 1100')):
        sh.wash([limb(*[tuple(P(d)[j]) for j in (0, 7, -1)], 9, 2)], deep, .75, off=off, wob=3)
    for i, x in enumerate((590, 652)):
        f = ellipse(x, 1224, 34, 22)
        sh.wash([f], cream, .55, opaque=1, wob=3); sh.line(f, 2.8, .7, 83 + i)
        sh.line(P(f'M{x-9} 1230 L{x-9} 1244'), 2, .6, 85); sh.line(P(f'M{x+10} 1230 L{x+10} 1244'), 2, .6, 86)
    # head: wide, low, fluffy cheeks
    x, y, rot = 598 + 8 * s['turn'], 888, 6 * s['turn']
    T = lambda p: xf(p, x, y, rot, (0, 80))
    F = lambda px, py: tuple(T(np.array([(px + 16 * s['turn'], py)]))[0])
    off = (x, y)
    ears = [T(P(f'M{sd*36} -82 Q{sd*104} -152 {sd*124} -144 Q{sd*136} -90 {sd*116} -20 Z')) for sd in (-1, 1)]
    head = T(P('M0 -100 C84 -104 134 -52 130 4 C134 24 156 34 150 44 C132 40 136 58 140 66 C114 62 84 100 0 100 C-84 100 -114 62 -140 66 C-136 58 -132 40 -150 44 C-156 34 -134 24 -130 4 C-134 -52 -84 -104 0 -100 Z'))
    sh.wash(ears, orange, .86, opaque=1, off=off, wob=5)
    for sd, e in zip((-1, 1), ears):
        sh.wash([T(P(f'M{sd*66} -86 Q{sd*100} -128 {sd*112} -124 Q{sd*116} -96 {sd*106} -58 Z'))], C('#EE8A86'), .75, off=off, wob=4)
        sh.line(e, 3, .65, 88 + sd)
    sh.wash([head], orange, .86, opaque=1, off=off, wob=5)
    sh.wash([T(P('M-130 4 C-134 -52 -84 -104 -30 -100 C-90 -60 -100 20 -80 80 C-110 72 -130 40 -130 4 Z'))], deep, .42, off=off, wob=9)
    for i, (a, b, c) in enumerate((((0, -97), (0, -76), (0, -58)), ((-32, -93), (-27, -76), (-23, -64)), ((32, -93), (27, -76), (23, -64)))):
        sh.wash([limb(*[tuple(T(np.array([v]))[0]) for v in (a, b, c)], 8, 2)], deep, .8, off=off, wob=2.5)
    sh.wash([ellipse(*F(-26, 48), 42, 32), ellipse(*F(26, 48), 42, 32), ellipse(*F(0, 72), 38, 24)], cream, .8, opaque=.9, off=off, wob=7, edge=.06, soft=4)
    sh.line(head, 3.2, .65, 89)
    for sd in (-1, 1): sh.wash([ellipse(*F(sd * 88, 36), 26, 16)], C('#F0605C'), .25 + .45 * s['pleased'], off=off, edge=0, soft=8, bloom=0)
    ink = C('#33222C'); lid = s['lid']
    for sd in (-1, 1):
        cx, cy = F(sd * 51, -12)
        if lid > .9:
            sh.line(P(f'M{cx-29} {cy+6} Q{cx} {cy-22} {cx+29} {cy+6}'), 8, .95, 92 + sd, gap=False)
            continue
        sh.dot(cx, cy, 28, 29, C('#F6E89A'), rot)
        sh.dot(cx - 13 + 3 * s['turn'], cy + 4, 11, 22, ink, rot)
        sh.dot(cx - 18, cy - 1, 4, 5, C('#FFFDF6'))
        if not on('faces'): continue
        cut = -30 + 58 * lid                                                # upper lid
        a = np.linspace(0, 2 * math.pi, 80)
        pts = np.c_[cx + 31 * np.cos(a), np.minimum(cy + 32 * np.sin(a), cy + cut)]
        m = mask([pts], bbox([pts], 3), 3); x0, y0, x1, y1 = bbox([pts], 3)
        v = sh.c[y0:y1, x0:x1]; v += (C('#E57F2E') - v) * m[:, :, None]
        sh.line(P(f'M{cx-31} {cy+cut} Q{cx} {cy+cut+5} {cx+31} {cy+cut}'), 5.5, .95, 94 + sd, gap=False)
        sh.line(ellipse(cx, cy, 30, 31, rot), 2, .45, 96 + sd)
    nx, ny = F(0, 30)
    sh.dot(nx, ny, 15, 11, C('#D96672'))
    m = s['pleased']
    sh.line(P(f'M{nx} {ny+9} L{nx} {ny+24}'), 3.4, .85, 97)
    for sd in (-1, 1):
        sh.line(P(f'M{nx} {ny+23} Q{nx+sd*20} {ny+44+5*m} {nx+sd*(40+8*m)} {ny+26-12*m}'), 4.2, .9, 98 + sd, gap=False)
        for j, (dy, ey) in enumerate(((34, 18), (50, 58), (64, 88))):
            a, b = F(sd * 74, dy), F(sd * 188, ey)
            sh.line(P(f'M{a[0]} {a[1]} Q{(a[0]+b[0])/2} {(a[1]+b[1])/2-7} {b[0]} {b[1]}'), 2, .6, 100 + j + sd)


def paw(sh, s):
    px, py = s['px'], s['py']
    sx, sy = 668, 1076
    mx, my = (sx + px) / 2, (sy + py) / 2 + 24
    a = limb((sx, sy), (mx, my), (px - 8, py), 38, 27)
    f = ellipse(px, py, 38, 30)
    sh.wash([a, f], C('#F2963A'), .88, opaque=1, off=(px, py), wob=4)
    sh.wash([ellipse(px + 12, py + 2, 28, 24)], C('#FFF1D8'), .75, opaque=.9, off=(px, py), wob=5, edge=.1, soft=3)
    n = len(a); sh.line(a[4:18], 3, .65, 110); sh.line(a[30:44], 3, .65, 111)
    sh.line(f[:40], 3, .7, 112)
    for dy in (-9, 9): sh.line(P(f'M{px+16} {py+dy} L{px+36} {py+dy+1}'), 2.4, .7, 113)


def cup(sh, s):
    cx, cy, cr = s['cx'], s['cy'], s['cr']
    T = lambda p: xf(p, cx, cy, cr)
    off = (cx, cy)
    sh.wash([T(P('M58 -46 C142 -60 142 60 54 50 L56 30 C108 36 110 -34 60 -26 Z'))], C('#1F8F96'), .9, opaque=1, off=off, wob=3)
    sh.line(T(P('M58 -46 C142 -60 142 60 54 50')), 3, .75, 120); sh.line(T(P('M60 -26 C110 -34 108 36 56 30')), 2.5, .7, 121)
    body = T(P('M-70 -82 L70 -82 L61 62 Q56 86 32 86 L-32 86 Q-56 86 -61 62 Z'))
    sh.wash([body], C('#25A9AE'), .86, opaque=1, off=off, wob=4, bloom=.8)
    sh.wash([T(P('M-70 -82 L-30 -82 Q-44 0 -28 86 L-32 86 Q-56 86 -61 62 Z'))], C('#15686F'), .6, off=off, wob=5)
    sh.dot(*T(np.array([(22, -6)]))[0], 10, 42, C('#DDF3EE'), cr + 3, .55)
    sh.line(body, 3.4, .8, 122)
    rim, liq = T(ellipse(0, -82, 70, 19)), T(ellipse(0, -81, 56, 12))
    sh.wash([rim], C('#F4E6D0'), .6, opaque=1, off=off, wob=2); sh.wash([liq], C('#5A3222'), 1, opaque=1, off=off, wob=2)
    sh.line(rim, 3, .8, 123)


def coffee(sh, s):
    """the coffee spreads like wet paint: a ragged bloom, then running drops"""
    u = s['spill']
    if u is None: return
    brown = C('#8A4E2C')
    d = splash(s)
    off = (s['cx'], s['cy'])
    if d:
        pts = path(d)[0]
        mid = pts.mean(0)
        sh.wash([(pts - mid) * 1.18 + mid], C('#C88A5A'), .55, off=off, wob=22, bloom=1, edge=1)
        sh.wash([pts], brown, .95, opaque=.7, off=off, wob=11, bloom=.9, edge=1.1)
        sh.line(pts, 2, .35, 130)
    for i, (x, y, sz, a) in enumerate(drops(s)):
        tear = xf(P(f'M0 {-sz*1.8} C{sz*.6} {-sz*.6} {sz*1.15} {-sz*.1} {sz*1.15} {sz*.35} C{sz*1.15} {sz*1.6} {-sz*1.15} {sz*1.6} {-sz*1.15} {sz*.35} C{-sz*1.15} {-sz*.1} {-sz*.6} {-sz*.6} 0 {-sz*1.8} Z'), x, y, a)
        sh.wash([tear], brown, 1, opaque=.6, off=(x, y), wob=3.5, edge=1.2, bloom=0)
    if u > .25:                                           # the stain it leaves on the floor
        g = min(1, (u - .25) * 1.4)
        sh.wash([ellipse(915, 1765, 40 + 75 * g, 12 + 24 * g)], brown, .8, wob=20, bloom=1, edge=1.2)


def picture(t):
    global _bg
    if _bg is None: _bg = room()
    sh = Sheet(); sh.c, sh.pen = _bg.c.copy(), _bg.pen.copy()
    sh.figure = True
    s = state(t)
    person(sh, s); laptop(sh); desk(sh)
    # soft violet contact shadows
    sh.wash([ellipse(300, 1250, 250, 13), ellipse(620, 1244, 160, 13)], C('#7B6A9E'), .6, wob=5, edge=.2, bloom=0)
    if t <= 2.22: sh.wash([ellipse(s['cx'], 1240, 80, 10)], C('#7B6A9E'), .6, wob=4, bloom=0)
    bag(sh); cat(sh, s); cup(sh, s); paw(sh, s); coffee(sh, s)
    if s['mark'] > .05:
        for i, d in enumerate(('M506 558 L548 524', 'M524 620 L574 608', 'M492 508 L512 460')):
            sh.line(P(d), 6, .7 * s['mark'], 140 + i, gap=False)
    if on('runover'): run_over(sh, s)
    return sh.done()


if __name__ == '__main__':
    run(picture, set_step, STEPS, PICS)
