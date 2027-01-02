"""Batik tulis: indigo, soga and cream only; double wax lines; kawung, parang, galaran and cecek fillers.
python3.11 draw.py --t 2.3 --out still.png"""
import math, re
import numpy as np
from PIL import Image
from base import *
from story import state, drops, DESK_Y, EDGE

INDIGO, SOGA, CREAM, WALL = '#1D2A52', '#9A5426', '#F0E0B8', '#4B5170'
WAXC, CLOTH = '#C99545', '#F4E9CC'          # wet wax, and cloth before dyeing
CL = Clips()


def wax(poly, fill, inner='', dye=INDIGO, w=17, closed=True):
    """a dyed area with the double wax outline: undyed cream rope with a fine dye line inside it"""
    d = D(poly, closed)
    o = path(d, fill) if fill else ''
    if inner: o += CL(d, inner)
    o += line(d, dye, w + 7) + line(d, CREAM, w) + line(d, dye, max(3, w * .24))
    return o


def cecek(x0, y0, x1, y1, step, col, r=3.4):
    o = []
    j = 0
    y = y0
    while y < y1:
        x = x0 + (j % 2) * step / 2
        while x < x1:
            o.append(f'M{x - r:.0f} {y:.0f}a{r} {r} 0 1 0 {2 * r} 0a{r} {r} 0 1 0 {-2 * r} 0')
            x += step
        y += step * .87; j += 1
    return path(''.join(o), col)


def dotline(poly, col, gap=17, r=7, closed=False):
    return line(D(poly, closed), col, r, f'stroke-dasharray="0.1 {gap}"')


def kawung(x0, y0, x1, y1, S, col, sw, fill='none', quiet=False):
    """four oval fruit sections around a small square, each with two cecek (kawung picis / bribil layout)"""
    o = []
    y = y0
    while y < y1 + S:
        x = x0
        while x < x1 + S:
            for a in (45, 135, 225, 315):
                c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
                cx, cy = x + c * S * .37, y + s * S * .37
                o.append(path(D(oval(cx, cy, S * .33, S * .2, a, 24)), fill, f'stroke="{col}" stroke-width="{sw}"'))
                if quiet: continue
                o.append(line(f'M{cx - c * S * .17:.0f} {cy - s * S * .17:.0f}L{cx + c * S * .02:.0f} {cy + s * S * .02:.0f}', col, sw * .9))
                o.append(path(D(oval(cx + c * S * .13, cy + s * S * .13, sw * .8, sw * .8, 0, 8)), col))
            k = S * .1
            if quiet:
                x += S; continue
            o.append(path(f'M{x} {y - k}L{x + k} {y}L{x} {y + k}L{x - k} {y}Z', col))
            o.append(path(D(oval(x + S / 2, y + S / 2, sw * 1.2, sw * 1.2, 0, 8)), col))
            x += S
        y += S
    return ''.join(o)


def parang(cx, cy, R, S, col, sw):
    """diagonal rows of linked hooked blades (ukel), with a row of mlinjon diamonds between rows"""
    o = []
    band = S * 1.28
    n = int(R / band) + 1
    for j in range(-n, n + 1):
        y = j * band
        o.append(line(f'M{-R} {y:.0f}H{R}', col, sw * .8))
        o.append(line(f'M{-R} {y + S * .96:.0f}H{R}', col, sw * .8))
        m = int(R / S) + 1
        for i in range(-m, m + 1):
            x = i * S + (j % 2) * S / 2
            # one blade: a thick S that curls at the head and sweeps into the next
            o.append(line(f'M{x} {y + S * .92:.0f} C{x + S * .62:.0f} {y + S * .82:.0f} {x + S * .1:.0f} {y + S * .14:.0f} {x + S * .66:.0f} {y + S * .12:.0f}'
                          f' C{x + S * 1.02:.0f} {y + S * .12:.0f} {x + S * 1.0:.0f} {y + S * .58:.0f} {x + S * .72:.0f} {y + S * .52:.0f}', col, sw * 2.1))
            o.append(path(D(oval(x + S * .71, y + S * .33, sw * 1.15, sw * 1.15, 0, 10)), col))
            mx, my, k = x + S * .25, y + S * 1.12, S * .12
            o.append(path(f'M{mx - k} {my}L{mx} {my - k}L{mx + k} {my}L{mx} {my + k}Z', col))
    return g(''.join(o), f'translate({cx} {cy}) rotate(-45)')


def ukel(x, y, r, ang, col, w, flip=1):
    pts = []
    for i in range(30):
        u = i / 29
        a = math.radians(ang) + flip * u * 3.6 * math.pi / 2 * 1.6
        rr = r * (1 - .78 * u)
        pts.append((x + rr * math.cos(a), y + rr * math.sin(a)))
    return line(D(pts, False), col, w) + path(D(oval(pts[-1][0], pts[-1][1], w * .8, w * .8, 0, 8)), col)


def room():
    o = [path('M0 0H1080V1920H0Z', INDIGO)]
    o.append(kawung(-10, 70, 1080, 1540, 232, WALL, 3.5, quiet=True))
    # window: a frame of undyed cloth, sky with mega mendung clouds (layered cloud lines)
    fr = [(646, 262, 1), (806, 238), (966, 262, 1), (966, 648, 1), (646, 648, 1)]
    o.append(wax(fr, CREAM, cecek(646, 240, 970, 650, 20, SOGA), w=20))
    sky = [(678, 296, 1), (806, 272), (934, 296, 1), (934, 616, 1), (678, 616, 1)]
    def mendung(cx, cy, r):
        """mega mendung cloud (Cirebon): nested outlines of one lobed cloud"""
        shape = [(-1.5, .34), (-1.34, -.12), (-.86, -.16), (-.72, -.62), (-.16, -.8), (.28, -.52), (.72, -.6), (1.06, -.22), (1.52, -.08), (1.62, .34), (.8, .5), (-.6, .52)]
        o = ''
        for j, k in enumerate((1, .74, .5, .28)):
            poly = curve([(cx + x * r * k, cy + y * r * k + (1 - k) * r * .16) for x, y in shape])
            o += path(D(poly), SOGA if j == 3 else INDIGO) + line(D(poly), CREAM, 7)
        return o
    clouds = [mendung(742, 552, 84), mendung(884, 492, 58)]
    sun = path(D(oval(866, 362, 40, 40)), SOGA) + line(D(oval(866, 362, 40, 40), True), CREAM, 10) + dotline(oval(866, 362, 58, 58), CREAM, 19, 8, True)
    o.append(wax(sky, INDIGO, sun + ''.join(clouds), w=12))
    o.append(line('M806 282V612M682 446H930', SOGA, 24) + line('M806 282V612M682 446H930', CREAM, 12))
    o.append(wax([(624, 642, 1), (988, 642, 1), (988, 674, 1), (624, 674, 1)], SOGA, w=9))
    # floor: soga ground with cecek and a scalloped border
    o.append(path('M0 1560H1080V1920H0Z', SOGA) + cecek(0, 1600, 1080, 1920, 46, CREAM, 4.5))
    o.append(line('M0 1560H1080', CREAM, 16) + line('M0 1560H1080', INDIGO, 4) + line(''.join(f'M{x} 1570q45 56 90 0' for x in range(0, 1080, 90)), CREAM, 8))
    o.append(''.join(wax([(x, 1902, 1), (x + 45, 1790, 1), (x + 90, 1902, 1)], INDIGO, cecek(x, 1800, x + 90, 1900, 22, CREAM, 3.4), w=11) for x in range(0, 1080, 90)))
    return ''.join(o)


def man(s):
    b, k = s['bob'], s['shock']
    body = curve([(54, 1250, 1), (62, 990), (112, 866 + b), (252, 824 + b), (324, 840 + b), (396, 824 + b), (530, 866 + b), (584, 990), (590, 1250, 1)])
    o = [wax([(272, 742, 1), (376, 742, 1), (388, 862 + b, 1), (260, 862 + b, 1)], CREAM, w=10, dye=SOGA)]
    o.append(wax(body, INDIGO, parang(324, 1000, 520, 82, CREAM, 6.4), w=20))
    o.append(wax(curve([(254, 830 + b, 1), (324, 924 + b, 1), (394, 830 + b, 1), (358, 822 + b), (324, 862 + b), (290, 822 + b)]), SOGA, w=10))
    h = []
    tx, ty = 20 * s['hturn'], 16 * (s['hdown'] - .55)
    for sd in (-1, 1):
        h.append(wax(oval(sd * 152, 12, 30, 40), CREAM, ukel(sd * 154, 12, 18, 90, SOGA, 5, sd), w=9, dye=SOGA))
    face = curve([(0, -188), (108, -166), (148, -68), (144, 44), (100, 128), (44, 168), (0, 176), (-44, 168), (-100, 128), (-144, 44), (-148, -68), (-108, -166)])
    h.append(wax(face, CREAM, w=14, dye=SOGA))
    f = []
    px, py = s['lx'] * (17 + 9 * k), s['ly'] * (13 + 14 * k)
    up = 26 * k
    for sd in (-1, 1):
        x = sd * 66
        op, w = 30 + 19 * k, 50 - 4 * k
        sharp = (1,) if k < .4 else ()
        eye = curve([(x - w, 2) + sharp, (x - w * .72, -op * .72), (x, -op), (x + w * .72, -op * .72), (x + w, -2) + sharp,
                     (x + w * .72, op * .7), (x, op * (.8 + .2 * k)), (x - w * .72, op * .7)])
        f.append(path(D(eye), '#FFF6DC') + CL(D(eye), path(D(oval(x + px, -2 + py, 23 - 6 * k, 23 - 6 * k)), INDIGO) + path(D(oval(x + px - 7, -9 + py, 6, 6)), CREAM)))
        f.append(line(D(eye), INDIGO, 7) + line(D(curve([(x - w - 6 * (1 - k), 0), (x - w * .72, -op * .78), (x, -op - 3), (x + w * .72, -op * .78), (x + w + 4 * (1 - k), -6)], False)), INDIGO, 12 - 3 * k))
        f.append(line(D(curve([(sd * (20 + 14 * k), -62 - up * 1.3), (sd * (64 + 6 * k), -86 - up * 1.35), (sd * (114 + 6 * k), -68 - up * .9)], False)), INDIGO, 17 - 3 * k))
        f.append(ukel(sd * 104, 66, 24, 180 if sd > 0 else 0, SOGA, 5, sd) + cecek(sd * 104 - 30, 96, sd * 104 + 34, 112, 16, SOGA, 3))
    f.append(line('M6 -26C2 14 -4 38 -20 56C-8 70 12 70 22 60', SOGA, 9))
    f.append(cecek(-8, -124, 9, -90, 15, SOGA, 4))
    if k < .2:
        f.append(line('M-38 112Q0 134 38 112', INDIGO, 12))
    else:
        mo = oval(2, 116, 22 + 14 * k, 10 + 32 * k)
        f.append(path(D(mo), INDIGO) + CL(D(mo), path(D(oval(2, 116 + 12 + 38 * k, 32, 22)), SOGA)) + line(D(mo), SOGA, 9))
    h.append(g(''.join(f), f'translate({tx:.1f} {ty:.1f})'))
    hair = curve([(-160, -4, 1), (-184, -116), (-136, -208), (-40, -236), (54, -252), (132, -214), (178, -140), (164, -14, 1), (140, -44), (124, -126, 1),
                  (44, -140), (-40, -150), (-96, -162, 1), (-116, -110), (-142, -76)])
    curls = ''.join(ukel(x, y, r, a, CREAM, 6, fl) for x, y, r, a, fl in ((-122, -138, 38, 40, 1), (-64, -192, 40, 150, -1), (24, -196, 44, 60, 1), (104, -172, 40, 140, -1), (140, -90, 30, 30, 1), (-150, -62, 24, 0, 1)))
    h.append(wax(hair, INDIGO, curls + cecek(-180, -250, 180, -30, 30, '#B88A55', 3), w=13))
    tilt = 2 * k + 5 * s['hturn'] + b * .15
    o.append(g(''.join(h), f'translate({324 + 10 * s["hturn"]:.1f} {655 + b * .5 - 14 * k:.1f}) rotate({tilt:.2f} 0 160)'))
    return ''.join(o)


def laptop():
    lid = curve([(68, 976), (84, 958, 1), (434, 958), (460, 980, 1), (486, 1226, 1), (94, 1226, 1)], n=8)
    medal = ''.join(wax(oval(272 + 54 * math.cos(a), 1090 + 54 * math.sin(a), 38, 22, math.degrees(a), 18), SOGA, w=7) for a in (i * math.pi / 4 for i in range(8)))
    medal += wax(oval(272, 1090, 36, 36), CREAM, cecek(244, 1064, 304, 1120, 14, SOGA, 3.4), w=9)
    o = wax(lid, CREAM, cecek(60, 955, 500, 1230, 27, SOGA, 3) + dotline([(96, 984), (432, 984), (458, 1196), (114, 1196)], INDIGO, 20, 9, True) + medal, w=14)
    return o + wax([(76, 1220, 1), (512, 1220, 1), (506, 1246, 1), (82, 1246, 1)], SOGA, w=8)


def desk():
    o = []
    for x in (46, EDGE - 80):
        o.append(wax([(x, 1290, 1), (x + 56, 1290, 1), (x + 48, 1800, 1), (x + 8, 1800, 1)], SOGA,
                     ''.join(line(D(curve([(x + d, 1300), (x + d + 7, 1430), (x + d - 5, 1580), (x + d + 4, 1800)], False)), CREAM, 4) for d in (15, 40)), w=12))
    top = [(-60, DESK_Y, 1), (EDGE, DESK_Y, 1), (EDGE, DESK_Y + 98, 1), (-60, DESK_Y + 98, 1)]
    grain = ''.join(line(D(curve([(-60, y), (130, y - 9), (300, y + 8), (470, y - 5), (640, y + 9), (760, y - 8), (900, y + 3)], False)), CREAM, 4) for y in range(DESK_Y + 20, DESK_Y + 100, 20))
    knots = ''.join(ukel(x, DESK_Y + 50, 25, 0, CREAM, 4.5) for x in (190, 520, 780))
    o.append(wax(top, SOGA, grain + knots, w=15))
    return ''.join(o)


def sawut(cx, cy, rx, ry, col, n, L, w=5):
    """radiating short strokes inside an oval edge"""
    o = ''
    for i in range(n):
        a = 2 * math.pi * i / n
        o += f'M{cx + rx * math.cos(a):.0f} {cy + ry * math.sin(a):.0f}L{cx + (rx - L) * math.cos(a):.0f} {cy + (ry - L) * math.sin(a):.0f}'
    return line(o, col, w)


def cat(s):
    o = []
    tail = curve([(536, 1196), (452, 1212), (392, 1168), (392, 1092), (432, 1060), (468, 1080), (456, 1118)], False)
    o.append(line(D(tail, False), INDIGO, 74) + line(D(tail, False), CREAM, 62) + line(D(tail, False), SOGA, 46) + line(D(tail, False), CREAM, 40, 'stroke-dasharray="7 25"') + line(D(tail, False), SOGA, 18))
    body = curve([(478, 1238, 1), (474, 1124), (516, 1016), (588, 978), (668, 990), (718, 1082), (720, 1238, 1)])
    chest = curve([(592, 1020), (642, 1060), (650, 1140), (620, 1226), (566, 1226), (536, 1140), (544, 1060)])
    flanks = ''.join(ukel(x, y, r, a, CREAM, 6.5, fl) for x, y, r, a, fl in ((512, 1090, 34, 0, 1), (510, 1180, 36, 200, -1), (688, 1096, 32, 180, -1), (686, 1188, 34, 20, 1)))
    o.append(wax(body, SOGA, flanks + cecek(470, 980, 730, 1240, 25, CREAM, 3.2) + wax(chest, CREAM, kawung(548, 1048, 660, 1230, 56, SOGA, 3.6), w=8, dye=SOGA), w=17))
    for x in (548, 612):
        paw_ = curve([(x - 36, 1238, 1), (x - 32, 1204), (x, 1192), (x + 32, 1204), (x + 36, 1238, 1)])
        o.append(wax(paw_, SOGA, line(f'M{x - 12} 1238v-20M{x + 12} 1238v-20', CREAM, 6), w=10))
    h = []
    for sd in (-1, 1):
        ear = curve([(sd * 122, -34, 1), (sd * 118, -164, 1), (sd * 30, -96, 1)], n=6)
        h.append(wax(ear, SOGA, path(D(curve([(sd * 100, -62, 1), (sd * 101, -128, 1), (sd * 56, -90, 1)], n=4)), CREAM) + cecek(sd * 78 - 30, -130, sd * 78 + 30, -60, 14, INDIGO, 2.8), w=12))
    head = curve([(0, -108), (80, -98), (128, -46), (134, 6), (160, 34, 1), (126, 46), (100, 88), (0, 110), (-100, 88), (-126, 46), (-160, 34, 1), (-134, 6), (-128, -46), (-80, -98)])
    crown = ukel(-46, -76, 26, 90, CREAM, 6, -1) + ukel(46, -76, 26, 90, CREAM, 6, 1) + line('M0 -106V-60', CREAM, 8) + cecek(-12, -52, 14, -30, 13, CREAM, 3)
    h.append(wax(head, SOGA, crown + sawut(0, 0, 138, 112, CREAM, 44, 20, 4.5), w=16))
    f = [path(D(curve([(0, 16), (36, 20), (68, 48), (56, 84), (0, 100), (-56, 84), (-68, 48), (-36, 20)])), CREAM)]
    lid = s['lid']
    for sd in (-1, 1):
        x = sd * 55
        if lid > .93:
            f.append(line(f'M{x - 36} -6Q{x} -36 {x + 36} -6', CREAM, 24) + line(f'M{x - 34} -6Q{x} -34 {x + 34} -6', INDIGO, 11))
        else:
            e = oval(x, -10, 38, 36)
            cut = -46 + 70 * lid
            f.append(path(D(e), CREAM) + CL(D(e), path(D(oval(x - 13, 2, 15, 28)), INDIGO) + path(D(oval(x - 18, -2, 5, 7)), CREAM)
                                             + path(f'M{x - 50} -60H{x + 50}V{cut}H{x - 50}Z', SOGA) + cecek(x - 38, -44, x + 40, cut - 8, 14, CREAM, 2.6)))
            f.append(line(D(e), INDIGO, 7) + line(f'M{x - 38} {cut}H{x + 38}', INDIGO, 11))
    f.append(path('M-18 28Q0 18 18 28L0 50Z', INDIGO))
    m = s['pleased']
    f.append(line(f'M0 48v12M0 60q-20 {18 + 4 * m} {-42 - 6 * m} {2 - 14 * m}M0 60q20 {18 + 4 * m} {42 + 6 * m} {2 - 14 * m}', INDIGO, 10))
    for sd in (-1, 1):
        for dy, ey in ((46, 26), (60, 62), (74, 96)):
            wh = f'M{sd * 74} {dy}Q{sd * 130} {dy - 8} {sd * 178} {ey}'
            f.append(line(wh, INDIGO, 12) + line(wh, CREAM, 6))
        f.append(cecek(sd * 36 - 14, 50, sd * 36 + 18, 72, 12, SOGA, 2.6))
    h.append(g(''.join(f), f'translate({14 * s["turn"]:.1f} 0)'))
    o.append(g(''.join(h), f'translate({594 + 6 * s["turn"]:.1f} 884) rotate({5 * s["turn"] + 1:.2f} 0 90)'))
    return ''.join(o)


def paw(s):
    px, py = s['px'], s['py']
    sx, sy = 660, 1078
    mx, my = (sx + px) / 2, (sy + py) / 2 + 26
    arm = curve([(sx - 20, sy - 34), (mx, my - 34), (px - 10, py - 30), (px + 30, py - 16), (px + 34, py + 14), (px + 4, py + 32), (mx, my + 32), (sx - 4, sy + 46), (sx - 36, sy + 8)], n=8)
    marks = ''.join(line(f'M{mx + d - 12} {my - 40}q22 38 -2 80', CREAM, 9) for d in (-26, 8, 42))
    return wax(arm, SOGA, marks + cecek(sx - 30, my - 50, px + 30, my + 50, 21, CREAM, 2.8), w=13) + line(f'M{px + 10} {py - 8}l26 2M{px + 8} {py + 12}l26 0', INDIGO, 6)


def cup(s):
    body = curve([(-72, -84, 1), (72, -84, 1), (64, 40), (52, 82), (0, 86), (-52, 82), (-64, 40)])
    handle = curve([(62, -42), (116, -36), (116, 30), (56, 42)], False)
    o = [line(D(handle, False), INDIGO, 40), line(D(handle, False), CREAM, 28), line(D(handle, False), INDIGO, 8)]
    o.append(wax(body, CREAM, kawung(-66, -34, 60, 70, 66, INDIGO, 4.5) + line('M-80 -54H80M-80 58H80', SOGA, 9), w=12))
    o.append(wax(oval(0, -84, 70, 19), SOGA, path(D(oval(0, -82, 56, 11)), INDIGO), w=8))
    return g(''.join(o), f'translate({s["cx"]:.1f} {s["cy"]:.1f}) rotate({s["cr"]:.1f})')


def coffee(s):
    """the coffee unrolls as a ribbon of cloth-like pattern: layered lines and curls"""
    u = s['spill']
    if u is None or u > .72: return ''
    k = min(1, .72 + u * 2.4) + .07 * max(0, min(1, (u - .12) / .18))
    grown = min(1, .45 + u * 4.6)
    x, y = s['cx'] + 34, s['cy'] - 72
    fall = max(0, u - .34)
    o = []
    def P(dx, dy): return (min(1032, x + dx * k * (.84 if dx < 0 else .58)), y + dy * k * .94 + 2600 * fall * fall)
    rib = curve([P(-6, 20) + (1,), P(-44, -50), P(-96, -118), P(-170, -130), P(-196, -206), P(-140, -262), P(-64, -246), P(-30, -296), P(46, -322),
                 P(110, -280), P(104, -208), P(60, -196), P(48, -238), P(22, -232), P(18, -184), P(66, -134), P(140, -112), P(132, -44), P(74, -24), P(58, 30) + (1,)])
    inner = ''
    flow = [P(20, 16), P(6, -60), P(-40, -140), P(-104, -182), P(-140, -206), P(-120, -230)]
    flow2 = [P(34, -40), P(-2, -140), P(-16, -220), P(16, -276), P(64, -274), P(80, -240)]
    for f in (flow, flow2):
        c = curve(f, False)
        inner += line(D(c, False), CREAM, 34) + line(D(c, False), SOGA, 20) + dotline(c, CREAM, 17, 8)
    inner += ''.join(ukel(*P(dx, dy), r * k, a, CREAM, 7, fl) for dx, dy, r, a, fl in ((-140, -190, 40, 90, 1), (56, -272, 36, 180, -1), (88, -74, 38, 270, 1))[:1 + int(grown * 2)])
    o.append(wax(rib, SOGA, inner + cecek(x - 230, y - 340, x + 170, y + 40, 22, CREAM, 3), w=15))
    for dx, dy, r, a in ((-236, -152, 22, 200), (-214, -288, 17, 160), (140, -318, 19, 20), (176, -196, 14, 60), (-96, -318, 13, 100))[:int(grown * 5)]:
        cx, cy = P(dx, dy)
        drop = curve([(cx, cy - r * 2.1, 1), (cx + r, cy), (cx, cy + r), (cx - r, cy)])
        o.append(g(wax(drop, SOGA, path(D(oval(cx, cy, r * .24, r * .24)), CREAM), w=8), f'rotate({a - 90} {cx} {cy})'))
    return ''.join(o)


def picture(t, step=None):
    CL.defs.clear(); CL.n = 0
    s = state(t)
    frame = round(t * 30)
    s['bob'] = (2.5 if POSES.index(pose(frame)) % 2 else -2.5) * (abs(s['bob']) > .01 or t < 1.9)
    body = room() + man(s) + desk() + laptop() + cat(s) + paw(s) + cup(s) + coffee(s)
    return body, ''.join(CL.defs)


# the held poses (picture numbers out of 120)
POSES = [0, 6, 12, 18, 24, 27, 30, 33, 36, 39, 42, 48, 54, 57, 60, 63, 66, 69, 72, 75, 78, 81, 84, 87, 90, 93, 96, 99, 102, 105, 108, 111, 115]


def pose(i): return max(p for p in POSES if p <= i)


# making steps. pattern: fillers drawn; indigo, soga: dyed; off: wax boiled out; cloth: crackle, mottling, weave
def st(n, **kw): return dict(dict(pattern=n >= 2, indigo=n >= 3, soga=n >= 4, off=n >= 5, cloth=n >= 7), **kw)


STEPS = {'1': st(1), '2': st(2), '3': st(3), '4': st(4), '5': st(5), '6a': st(6, t=2.2), '6b': st(6, t=2.4), '7': st(7)}


def before_dye(body, step):
    """the same drawing as it stands part way: wax still on, some dye baths not yet done"""
    if not step['pattern']:
        body = re.sub(r'<path [^>]*stroke-dasharray="0\.1 [^>]*/>', '', body)
    if not step['indigo']:
        body = body.replace(INDIGO, CLOTH).replace(WALL, WAXC)
    if not step['soga']:
        body = body.replace(SOGA, CLOTH)
    if not step['off']:
        body = body.replace(CREAM, WAXC).replace('#FFF6DC', CLOTH).replace('#A98258', WAXC).replace('#B88A55', WAXC)
    return body


# ---- cloth: dye mottling, crackle where the wax broke, weave ----
def cracks(cell, seed):
    rs = np.random.RandomState(seed)
    nx, ny = W // cell + 3, H // cell + 3
    px = (np.arange(nx)[None, :] - 1 + rs.rand(ny, nx)) * cell
    py = (np.arange(ny)[:, None] - 1 + rs.rand(ny, nx)) * cell
    wx = (noise(23, 23, seed + 1) - .5) * 26
    wy = (noise(23, 23, seed + 2) - .5) * 26
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    xx += wx; yy += wy
    gx = np.clip((xx // cell).astype(int) + 1, 1, nx - 2)
    gy = np.clip((yy // cell).astype(int) + 1, 1, ny - 2)
    d1 = np.full((H, W), 1e9, np.float32); d2 = d1.copy()
    for j in (-1, 0, 1):
        for i in (-1, 0, 1):
            d = np.hypot(xx - px[gy + j, gx + i], yy - py[gy + j, gx + i]).astype(np.float32)
            d2 = np.where(d < d1, d1, np.minimum(d2, d))
            d1 = np.minimum(d1, d)
    return np.clip(1 - (d2 - d1) / 3.6, 0, 1)


TEXTURE = None


def texture():
    global TEXTURE
    if TEXTURE is None:
        c = cracks(112, 5) * np.clip((noise(190, 190, 8) - .34) * 4, 0, 1)
        mott = (noise(120, 120, 2) - .5) * .17 + (noise(26, 26, 3) - .5) * .11 + (noise(5, 5, 4) - .5) * .07
        weave = (noise(2, 9, 6) - .5) * .09 + (noise(9, 2, 7) - .5) * .09
        TEXTURE = c, mott, weave
    return TEXTURE


def render(t, step=None):
    global kawung, parang, cecek, ukel, sawut
    keep = kawung, parang, cecek, ukel, sawut
    if step and not step['pattern']:
        kawung = parang = cecek = ukel = sawut = lambda *a, **kw: ''
    body, defs = picture(t)
    kawung, parang, cecek, ukel, sawut = keep
    if step: body = before_dye(body, step)
    a = np.asarray(shoot(body, defs), np.float32)
    if step and not step['cloth']:
        return Image.fromarray(a.astype(np.uint8))
    c, mott, weave = texture()
    light = np.clip((a.mean(2) - 90) / 110, 0, 1)                   # 1 on undyed cloth, 0 on dye
    leak = np.array([122, 66, 34], np.float32)
    yy, xx = np.ogrid[0:H, 0:W]
    face = np.clip(np.hypot((xx - 328) / 150, (yy - 660) / 185) - .65, .15, 1)     # less wax leak over the face
    k = (c * face * light * .95)[..., None]
    a = a * (1 - k) + leak * k
    a *= (1 + mott * (1.25 - light * .55) + weave)[..., None]
    a += (c * (1 - light) * 30)[..., None]
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


if __name__ == '__main__':
    run(render, STEPS, pose)
