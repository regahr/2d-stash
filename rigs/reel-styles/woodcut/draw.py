"""Cordel-style relief cut: pure black on cream. Gouge marks follow the forms, chatter left in cleared areas.
python3.11 draw.py --t 2.3 --out still.png"""
import math, random
import numpy as np
from PIL import Image
from base import *
from story import state, mouth_of_cup, splash, drops, DESK_Y, EDGE

K, C = '#000000', '#FFFFFF'          # black = ink, white = paper (coloured at the end)
CL = Clips()
STEP = 7                             # making step being drawn (see STEPS)
RECUT = 0                            # 0 at 2.3 s; every other pose is cut a little differently
FIGURE = False                       # True while a figure is drawn: only figures are re-cut, the room stays




def chisel(pts, n=3, jit=2.6, seed=1):
    """a cut outline: short straight bites instead of a smooth curve"""
    poly = curve(pts, True, n)
    r = random.Random(seed + RECUT * 97 if FIGURE else seed)
    return [(x + r.uniform(-jit, jit), y + r.uniform(-jit, jit)) for x, y in poly]


def gouge(pts, w, col=C, head=.22):
    """one stroke of a V gouge: enters blunt, swells, leaves to a needle point"""
    if STEP < (3 if col == C else 4): return ''
    if FIGURE and RECUT:
        r = random.Random(int(pts[0][0] * 7 + pts[0][1] * 13 + pts[-1][0]) + RECUT * 131)
        pts = [(x + r.uniform(-2.5, 2.5), y + r.uniform(-2.5, 2.5)) for x, y in pts]
        w *= r.uniform(.86, 1.14)
    c = curve(pts, False, 12) if len(pts) > 2 else [(pts[0][0] + (pts[1][0] - pts[0][0]) * i / 12, pts[0][1] + (pts[1][1] - pts[0][1]) * i / 12) for i in range(13)]
    m = len(c); L, R = [], []
    for i, (x, y) in enumerate(c):
        a, b = c[max(0, i - 1)], c[min(m - 1, i + 1)]
        dx, dy = b[0] - a[0], b[1] - a[1]; d = math.hypot(dx, dy) or 1
        u = i / (m - 1)
        k = w / 2 * (.35 + .65 * u / head if u < head else (1 - (u - head) / (1 - head)) ** .9)
        L.append((x - dy / d * k, y + dx / d * k)); R.append((x + dy / d * k, y - dx / d * k))
    return path(D(L + R[::-1]), col)


def block(pts, fill, inner='', w=13, seed=1, jit=2.6, n=3, rim=K):
    poly = chisel(pts, n, jit, seed)
    d = D(poly)
    if STEP < 2 and fill == K: fill = C
    return path(d, fill) + (CL(d, inner) if inner else '') + line(d, rim, w, 'stroke-linejoin="miter" stroke-miterlimit="3"')


def chatter(x0, y0, x1, y1, n, ang, seed, L=46, w=8):
    """ridges the gouge left behind in a cleared field, in loose clusters"""
    r = random.Random(seed); o = []
    for _ in range(n):
        x, y = r.uniform(x0, x1), r.uniform(y0, y1)
        a = math.radians(ang + r.uniform(-9, 9))
        for j in range(r.randint(2, 5)):
            l = r.uniform(L * .4, L)
            ox, oy = x - math.sin(a) * j * 15 + r.uniform(-8, 8), y + math.cos(a) * j * 15
            o.append(gouge([(ox, oy), (ox + l * math.cos(a), oy + l * math.sin(a))], r.uniform(w * .4, w), K, .4))
    return ''.join(o)


def room():
    global FIGURE
    FIGURE = False
    o = [path('M0 0H1080V1920H0Z', C)]
    # sun rays fanning from behind the man
    r = random.Random(5)
    for i in range(27 if STEP >= 5 else 0):
        a = math.radians(160 + i * 220 / 26 + r.uniform(-1.5, 1.5))
        r0 = 300 + r.uniform(0, 80) + (i % 2) * 70
        p0 = (324 + r0 * math.cos(a), 660 + r0 * math.sin(a))
        p1 = (324 + 1500 * math.cos(a), 660 + 1500 * math.sin(a))
        o.append(gouge([p1, p0], (46 if i % 2 else 28), K, .06))
    o.append(chatter(40, 40, 1040, 300, 8, 8, 3, 40, 7) + chatter(900, 760, 1030, 1150, 7, -6, 13, 60, 8))
    if STEP >= 5:
        patch = [(430, 1250, 1), (452, 960), (512, 790), (626, 694), (730, 686), (772, 780), (776, 940), (768, 1250, 1)]
        hatch = ''.join(gouge([(440 + (i % 2) * 40, 718 + i * 29), (640, 710 + i * 29 + (i % 3) * 4), (830 - (i % 3) * 22, 722 + i * 29)], 13, C, .5) for i in range(19))
        o.append(block(patch, K, hatch, w=10, seed=61, jit=5, n=7))
    # window
    o.append(block([(636, 244, 1), (978, 238, 1), (984, 660, 1), (632, 666, 1)], K, w=8, seed=2, n=8))
    view = [(670, 278, 1), (944, 276, 1), (946, 624, 1), (668, 628, 1)]
    sky = ''.join(gouge([(866, 356), (866 + 340 * math.cos(a), 356 + 340 * math.sin(a))], 17, K, .9) for a in (i * math.tau / 18 for i in range(18)))
    sky += block(oval(866, 356, 44, 44, 0, 10), C, w=11)
    sky += block([(640, 640, 1), (650, 548), (730, 470, 1), (800, 552), (852, 512, 1), (980, 600), (980, 650, 1)], K,
                 ''.join(gouge([(730, 486), (730 + dx, 556 + abs(dx) * .4), (730 + dx * 1.7, 640)], 11) for dx in (-56, -28, 4, 34, 62)), seed=8)
    o.append(block(view, C, sky, w=7, n=8))
    o.append(path('M798 276H818V628H798Z M668 440H946V462H668Z', K))
    o.append(gouge([(806, 284), (808, 612)], 6) + gouge([(676, 450), (936, 452)], 6))
    o.append(gouge([(650, 262), (966, 256)], 9) + gouge([(652, 278), (648, 646)], 9) + gouge([(964, 300), (968, 644)], 9))
    o.append(block([(612, 654, 1), (1000, 648, 1), (996, 690, 1), (618, 694, 1)], C, gouge([(620, 680), (990, 672)], 14, K, .5), w=12, n=8))
    # floor: a black block with the planks cut out of it
    o.append(block([(-30, 1540, 1), (1110, 1530, 1), (1110, 1950, 1), (-30, 1950, 1)], K, seed=11, n=20))
    for i in range(22):
        x = -20 + i * 52
        o.append(gouge([(540 + (x - 540) * .72, 1560 + r.uniform(0, 30)), (x, 1720), (540 + (x - 540) * 1.5, 1930)], r.uniform(9, 22), C, .6))
    o.append(gouge([(0, 1542), (1080, 1534)], 14, C, .5))
    o.append(chatter(0, 1290, 1080, 1500, 16, 0, 9, 70, 9))
    return ''.join(o)


def man(s):
    global FIGURE
    FIGURE = True
    b, k = s['bob'], s['shock']
    o = []
    o.append(block([(274, 744, 1), (378, 744, 1), (390, 868 + b, 1), (260, 868 + b, 1)], C,
                   ''.join(gouge([(262, y), (312, y + 30), (392, y - 4)], 15, K) for y in (766, 792, 818)), seed=3))
    body = [(74, 1260, 1), (88, 1020), (132, 886 + b), (238, 832 + b), (324, 850 + b), (414, 832 + b), (516, 884 + b), (566, 1020), (576, 1260, 1)]
    cuts = ''
    for sd in (-1, 1):
        for i in range(8):
            x = 324 + sd * (82 + i * 26)
            cuts += gouge([(324 + sd * (60 + i * 16), 862 + b + i * 11), (x + sd * 22, 910 + b + i * 12), (x + sd * 20, 1010 + i * 8), (x + sd * 4, 1180)], 15 - i * .9)
    cuts += ''.join(gouge([(324, 900 + b + i * 28), (300 - i * 3, 930 + b + i * 30)], 9) + gouge([(330, 900 + b + i * 28), (352 + i * 3, 930 + b + i * 30)], 9) for i in range(6))
    o.append((line(D(chisel(body)), C, 38) if STEP >= 5 else '') + block(body, K, cuts, w=16, seed=4))
    o.append(block([(258, 828 + b, 1), (324, 912 + b, 1), (392, 828 + b, 1), (372, 822 + b, 1), (324, 878 + b, 1), (278, 822 + b, 1)], C, w=10, seed=5))
    h = []
    tx, ty = 20 * s['hturn'], 16 * (s['hdown'] - .55)
    for sd in (-1, 1):
        h.append(block(oval(sd * 154, 12, 30, 44, 0, 9), C, gouge([(sd * 150, -20), (sd * 172, 6), (sd * 148, 38)], 13, K), seed=6 + sd))
    face = [(0, -190), (104, -168), (148, -74), (150, 36), (118, 118, 1), (60, 170, 1), (-52, 172, 1), (-116, 116, 1), (-150, 36), (-148, -74), (-106, -168)]
    # shadow side cut as curving lines that follow the jaw
    shade = ''.join(gouge([(-170 + i * 5, -60 + i * 26), (-122 + i * 7, -28 + i * 30), (-96 + i * 12, 26 + i * 30)], 15 - i, K, .15) for i in range(6))
    shade += gouge([(142, 40), (124, 104), (72, 160)], 17, K, .4) + gouge([(128, 30), (112, 84), (80, 128)], 9, K, .4)
    h.append(block(face, C, shade, w=15, seed=7, jit=2))
    f = []
    px, py = s['lx'] * (17 + 8 * k), s['ly'] * (13 + 13 * k)
    up = 28 * k
    for sd in (-1, 1):
        x = sd * 66
        op = 29 + 19 * k
        eye = [(x - 47, 2, 1), (x - 20, -op * .9), (x + 22, -op * .9), (x + 48, -2, 1), (x + 20, op * .75), (x - 20, op * .75)]
        d = D(curve(eye))
        f.append(path(d, C) + CL(d, path(D(oval(x + px, -2 + py, 21, 22)), K) + path(D(oval(x + px - 7, -10 + py, 6, 6)), C)) + line(d, K, 7))
        f.append(gouge([(x - 52, 2), (x - 10, -op - 1), (x + 30, -op * .85), (x + 60, -8)], 20, K, .4))
        f.append(gouge([(sd * 16, -54 - up * .6), (sd * 54, -90 - up), (sd * 100, -86 - up), (sd * 134, -54 - up * .6)], 36, K, .3))
        f.append(''.join(gouge([(sd * (76 + j * 17), 46 + j * 3), (sd * (64 + j * 17), 80 + j * 2)], 8, K) for j in range(4)))
    f.append(gouge([(16, -32), (12, 10), (32, 48), (4, 60)], 19, K, .7) + gouge([(6, 58), (-22, 52)], 13, K))
    f.append(gouge([(-6, -150), (-2, -96)], 7, K) + gouge([(14, -146), (12, -104)], 6, K))
    if k < .2:
        f.append(gouge([(-42, 112), (0, 130), (44, 108)], 18, K, .5))
    else:
        mo = oval(2, 120, 22 + 15 * k, 10 + 32 * k, 0, 14)
        inner = path(D(oval(2, 120 - 14 - 28 * k, 30, 15)), C) + path(D(oval(4, 120 + 16 + 30 * k, 28, 16)), C) + gouge([(4, 128 + 30 * k), (2, 160 + 30 * k)], 7, K)
        f.append(block(mo, K, inner, w=11, seed=12, jit=1.5))
    h.append(g(''.join(f), f'translate({tx:.1f} {ty:.1f})'))
    hair = [(-160, -2, 1), (-188, -112), (-142, -210), (-44, -238), (40, -270, 1), (52, -244), (134, -216), (180, -138), (166, -8, 1), (140, -52, 1), (126, -116, 1), (86, -100, 1),
            (62, -134, 1), (20, -108, 1), (-22, -142, 1), (-62, -116, 1), (-92, -150, 1), (-122, -104), (-142, -70)]
    cuts = ''.join(gouge([(30 + x * .2, -246 + abs(x) * .12), (x, -202 + abs(x) * .1), (x * 1.14 - 14, -140 + abs(x) * .16)], 11 if i % 2 else 7) for i, x in enumerate(range(-140, 160, 27)))
    cuts += gouge([(-166, -110), (-160, -50), (-148, -20)], 11) + gouge([(172, -124), (164, -60), (154, -24)], 11)
    h.append(block(hair, K, cuts, w=9, seed=13))
    tilt = 2 * k + 5 * s['hturn'] + b * .15
    o.append(g(''.join(h), f'translate({324 + 10 * s["hturn"]:.1f} {655 + b * .5 - 14 * k:.1f}) rotate({tilt:.2f} 0 160)'))
    return ''.join(o)


def laptop():
    lid = [(66, 978, 1), (456, 964, 1), (488, 1226, 1), (94, 1228, 1)]
    inner = ''.join(gouge([(60 + i * 17, 960), (96 + i * 19, 1236)], max(3, 17 - i * 2.6), K, .5) for i in range(7))
    inner += ''.join(gouge([(292 + 38 * math.cos(a), 1092 + 38 * math.sin(a)), (292 + 92 * math.cos(a), 1092 + 92 * math.sin(a))], 16, K) for a in (i * math.tau / 12 for i in range(12)))
    inner += block(oval(292, 1092, 27, 27, 0, 9), K, gouge([(280, 1082), (304, 1090)], 9), w=6)
    return block(lid, C, inner, w=17, seed=14, n=10) + block([(74, 1222, 1), (516, 1220, 1), (510, 1250, 1), (80, 1252, 1)], K, gouge([(90, 1232), (500, 1230)], 8), w=8, n=10)


def desk():
    o = []
    for x in (48, EDGE - 88):
        o.append(block([(x, 1300, 1), (x + 60, 1300, 1), (x + 52, 1800, 1), (x + 6, 1800, 1)], K,
                       gouge([(x + 17, 1320), (x + 23, 1520), (x + 14, 1760)], 13) + gouge([(x + 40, 1360), (x + 36, 1640)], 7), w=12, seed=x, n=8, rim=K))
        o.append(line(D([(x - 7, 1330), (x - 2, 1800)], False), C, 8))
    top = [(-50, DESK_Y, 1), (EDGE, DESK_Y - 2, 1), (EDGE - 6, DESK_Y + 96, 1), (-50, DESK_Y + 100, 1)]
    r = random.Random(4)
    cuts = gouge([(-10, DESK_Y + 22), (EDGE - 10, DESK_Y + 18)], 16, C, .5)
    for i in range(20):
        x, y = r.uniform(-40, EDGE - 160), DESK_Y + 36 + (i % 5) * 13
        cuts += gouge([(x, y), (x + 90, y + r.uniform(-9, 9)), (x + r.uniform(140, 280), y + r.uniform(-5, 5))], r.uniform(5, 11))
    o.append(block(top, K, cuts, w=12, seed=15, n=16))
    return ''.join(o)


def cat(s):
    o = []
    tail = [(548, 1196), (474, 1204), (420, 1164), (414, 1104), (440, 1080), (434, 1052, 1), (396, 1068), (368, 1116), (376, 1186), (428, 1236), (548, 1240)]
    tcuts = ''.join(gouge([p, q], 30, K, .35) for p, q in (((362, 1100), (424, 1124)), ((362, 1164), (428, 1154)), ((392, 1230), (440, 1188)), ((466, 1250), (480, 1194)), ((390, 1056), (442, 1082))))
    o.append(line(D(curve(tail)), C, 34) + block(tail, C, tcuts, w=13, seed=20))
    # haunches flare out, narrow shoulders: a pointed, wiry cat
    body = [(470, 1242, 1), (466, 1176), (496, 1116), (528, 1038), (566, 990), (628, 974), (690, 1000), (706, 1072), (740, 1150), (742, 1242, 1)]
    st = ''
    for y in (1052, 1100, 1148, 1196):
        st += gouge([(450, y - 6), (520, y + 6), (576, y + 34)], 30, K, .15) + gouge([(764, y - 16), (700, y), (660, y + 28)], 30, K, .15)
    st += ''.join(gouge([(x, y), (x - 3, y + 34)], 7, K) for x, y in ((584, 1046), (608, 1060), (634, 1044), (592, 1096), (626, 1100), (610, 1132)))
    o.append(line(D(chisel(body)), C, 40) + block(body, C, st, w=16, seed=21))
    o.append(gouge([(520, 1236), (508, 1168), (548, 1124)], 20, K, .4))
    for x in (570, 642):
        o.append(block([(x - 32, 1242, 1), (x - 30, 1206), (x - 10, 1190), (x + 18, 1194), (x + 34, 1214), (x + 34, 1242, 1)], C, w=11, seed=x, jit=1.5))
        o.append(gouge([(x - 10, 1242), (x - 12, 1216)], 10, K, .5) + gouge([(x + 12, 1242), (x + 12, 1216)], 10, K, .5))
    h = []
    for sd in (-1, 1):
        h.append(block([(sd * 124, -24, 1), (sd * 130, -178, 1), (sd * 34, -90, 1)], C, path(D([(sd * 108, -58), (sd * 115, -140), (sd * 60, -88)]), K) + gouge([(sd * 100, -70), (sd * 110, -122)], 8), w=13, seed=22 + sd, n=6))
    head = [(0, -104), (78, -94), (124, -44), (134, 4), (176, 22, 1), (140, 36, 1), (168, 58, 1), (124, 62, 1), (132, 90, 1), (80, 88), (0, 108), (-80, 88), (-132, 90, 1), (-124, 62, 1), (-168, 58, 1), (-140, 36, 1), (-176, 22, 1), (-134, 4), (-124, -44), (-78, -94)]
    marks = gouge([(0, -112), (0, -50)], 24, K) + gouge([(-42, -108), (-30, -52)], 20, K) + gouge([(42, -108), (30, -52)], 20, K)
    for sd in (-1, 1):
        marks += gouge([(sd * 170, -34), (sd * 128, -8), (sd * 100, 4)], 26, K, .15) + gouge([(sd * 176, -2), (sd * 120, 22)], 14, K, .2)
        marks += gouge([(sd * 112, -70), (sd * 92, -46), (sd * 86, -26)], 14, K) + gouge([(sd * 14, -46), (sd * 12, -6), (sd * 22, 20)], 9, K)
    h.append(line(D(chisel(head)), C, 34) + block(head, C, marks, w=15, seed=24, jit=2))
    f = []
    lid = s['lid']
    for sd in (-1, 1):
        x = sd * 58
        if lid > .93:
            f.append(gouge([(x - 44, 2), (x, -32), (x + 44, 2)], 20, K, .5))
        else:
            d = D(curve([(x - 40, -6), (x - 22, -38), (x + 22, -38), (x + 40, -6), (x + 20, 22), (x - 20, 22)]))
            cut = -46 + 68 * lid
            f.append(path(d, C) + CL(d, path(D(oval(x - 13, 2, 14, 30)), K) + path(D(oval(x - 18, 0, 5, 8)), C) + path(f'M{x - 50} -60H{x + 50}V{cut}H{x - 50}Z', C) + gouge([(x - 28, cut - 13), (x, cut - 17), (x + 28, cut - 15)], 7, K, .5)) + line(d, K, 10))
            f.append(gouge([(x - 46, cut + 2), (x, cut - 2), (x + 50, cut - 6)], 18, K, .5))
    f.append(path('M-19 22L19 22L3 46L-3 46Z', K))
    m = s['pleased']
    f.append(gouge([(0, 42), (-1, 64)], 12, K, .6) + gouge([(0, 60), (-22, 78 + 4 * m), (-50 - 6 * m, 60 - 16 * m)], 14, K, .25) + gouge([(0, 60), (22, 78 + 4 * m), (50 + 6 * m, 60 - 16 * m)], 14, K, .25))
    for sd in (-1, 1):
        for dy, ey in ((42, 12), (56, 52), (70, 100)):
            wh = [(sd * 62, dy), (sd * 136, dy - 14), (sd * 214, ey)]
            f.append(gouge(wh, 15, C, .3) + gouge(wh, 7, K, .3))
    h.append(g(''.join(f), f'translate({14 * s["turn"]:.1f} 0)'))
    o.append(g(''.join(h), f'translate({594 + 6 * s["turn"]:.1f} 884) rotate({5 * s["turn"] + 1:.2f} 0 90)'))
    return ''.join(o)


def paw(s):
    px, py = s['px'], s['py']
    sx, sy = 664, 1078
    mx, my = (sx + px) / 2, (sy + py) / 2 + 24
    arm = [(sx - 10, sy - 36, 1), (mx, my - 36), (px - 14, py - 30), (px + 16, py - 30), (px + 38, py - 8), (px + 30, py + 24), (px - 4, py + 34), (mx, my + 34), (sx - 4, sy + 50), (sx - 30, sy + 14)]
    st = ''.join(gouge([(mx + d - 6, my - 52), (mx + d + 12, my - 6), (mx + d, my + 30)], 24, K, .15) for d in (-30, 12, 52))
    claws = ''.join(gouge([(px + 44, py + d), (px + 8, py + d - 2)], 9, K) for d in (-10, 8))
    return line(D(chisel(arm)), C, 30) + block(arm, C, st + claws, w=13, seed=25, jit=1.8)


def cup(s):
    body = [(-72, -84, 1), (72, -84, 1), (64, 30), (52, 82, 1), (-52, 82, 1), (-64, 30)]
    handle = curve([(60, -42), (118, -34), (116, 30), (54, 42)], False)
    o = [line(D(handle, False), C, 48), line(D(handle, False), K, 30), gouge([(82, -40), (104, -22), (104, 18), (80, 30)], 9)]
    cuts = ''.join(gouge([(x, -54), (x * .94 + 2, 0), (x * .82, 70)], w, K) for x, w in ((-48, 24), (-22, 11))) + gouge([(48, -50), (44, 60)], 11, K)
    o.append(line(D(chisel(body)), C, 30) + block(body, C, cuts, w=16, seed=26, jit=1.6))
    o.append(block(oval(0, -84, 72, 20, 0, 14), C, w=9, seed=27, jit=1))
    o.append(path(D(oval(0, -82, 55, 11)), K))
    return g(''.join(o), f'translate({s["cx"]:.1f} {s["cy"]:.1f}) rotate({s["cr"]:.1f})')


CUP_IN = 28          # the cup ends a little further from the right edge, so its splash is whole


def placed(t):
    s = state(t)
    s['cx'] -= CUP_IN * max(0, min(1, (s['cx'] - 785) / 77))
    s['px'] -= CUP_IN * max(0, min(1, (s['px'] - 672) / 183))
    return s


def slosh(s):
    """the short wide splash on the rim (story.splash, as in samples/oldcartoon, without its loose dots):
    its outline, and a way to place a point in it"""
    d = splash(s, loose=True).split(' M')[0]
    u = s['spill']
    size = min(1, u / .11) * max(.35, 1 - 3 * max(0, u - .14)) if d else 0
    x, y = mouth_of_cup(s)
    a = math.radians(s['cr'] - 45) * .3
    def P(dx, dy): return (x + (dx * math.cos(a) - dy * math.sin(a)) * size, y + (dx * math.sin(a) + dy * math.cos(a)) * size)
    return d, P


def wide(s, inner):
    """a touch wider and taller than the story's splash, growing from the rim"""
    x, y = mouth_of_cup(s)
    return g(inner, f'translate({x:.0f} {y:.0f}) scale(1.28 1.5) translate({-x:.0f} {-y:.0f})')


def flying(s):
    """five of the story's drops as (x, y, size, angle), plus the ones that trail the falling cup"""
    all_ = drops(s)
    return [(x - CUP_IN, y, sz, a) for x, y, sz, a in (all_[:3] + all_[4:6] + all_[7:])]


def teardrop(r):
    return (f'M0 {-r * 1.7}C{r * .5} {-r * .7} {r} {-r * .2} {r} {r * .25}A{r} {r} 0 0 1 {-r} {r * .25}C{-r} {-r * .2} {-r * .5} {-r * .7} 0 {-r * 1.7}Z')


def coffee(s):
    """solid black splash with three white cuts that follow its bumps, and black drops"""
    u = s['spill']
    if u is None: return ''
    o = []
    d, P = slosh(s)
    if d:
        cuts = gouge([P(-36, -44), P(-72, -82), P(-83, -128)], 10, C, .45) + gouge([P(14, -36), P(2, -82), P(11, -116)], 9, C, .45)
        o.append(wide(s, line(d, C, 22) + path(d, K) + line(d, K, 9) + CL(d, cuts)))
    for x, y, sz, a in flying(s):
        t = teardrop(sz * 1.45)
        o.append(g(line(t, C, 18) + path(t, K), f'translate({x:.0f} {y:.0f}) rotate({a:.0f})'))
    return ''.join(o)


def frame():
    r = random.Random(31)
    def side(ax, ay, bx, by, n):
        return [(ax + (bx - ax) * i / n + r.uniform(-5, 5), ay + (by - ay) * i / n + r.uniform(-5, 5)) for i in range(n)]
    inner = side(36, 38, 1044, 36, 40) + side(1044, 36, 1046, 1882, 60) + side(1046, 1882, 34, 1884, 40) + side(34, 1884, 36, 38, 60)
    return path('M-20 -20H1100V1940H-20Z ' + D(inner), K, 'fill-rule="evenodd"') + line(D([(18, 30), (18, 1890)], False), C, 5, 'stroke-dasharray="190 60 90 30"')


def pose(i): return i // 3 * 3          # on threes


def picture(t):
    global RECUT, FIGURE
    CL.defs.clear(); CL.n = 0
    s = placed(t)
    RECUT = round(t * 30) // 3 - 23
    back = room()
    body = back + man(s) + desk() + laptop() + cat(s) + paw(s) + cup(s) + coffee(s)
    FIGURE = False
    if STEP >= 5: body += frame()
    return body, ''.join(CL.defs)


# making steps: 1 outlines, 2 black masses, 3 white cuts, 4 black marks, 5 the room, 6 movement, 7 pressed on paper
STEPS = {'1': {'n': 1}, '2': {'n': 2}, '3': {'n': 3}, '4': {'n': 4}, '5': {'n': 5}, '6a': {'n': 6, 't': 2.3}, '6b': {'n': 6, 't': 2.4}, '7': {'n': 7}}


TEXTURE = None


def texture():
    global TEXTURE
    if TEXTURE is None:
        yy, xx = np.mgrid[0:H, 0:W]
        dx = (noise(9, 9, 41) - .5) * 4.6 + (noise(3, 3, 42) - .5) * 2.4
        dy = (noise(9, 9, 43) - .5) * 4.6 + (noise(3, 3, 44) - .5) * 2.4
        ix = np.clip(np.rint(xx + dx).astype(int), 0, W - 1)
        iy = np.clip(np.rint(yy + dy).astype(int), 0, H - 1)
        speck = noise(3, 3, 45) * .6 + noise(11, 4, 46) * .4          # where the ink did not take
        TEXTURE = ix, iy, speck > .825, noise(2, 2, 47) > .88
    return TEXTURE


def render(t, step=None):
    global STEP
    STEP = step['n'] if step else 7
    a = np.asarray(shoot(*picture(t)).convert('L'), np.float32) / 255
    if STEP < 7:
        return Image.fromarray((np.where(a < .5, 0, 255)).astype(np.uint8)).convert('RGB')
    ix, iy, hole, dot = texture()
    ink = a[iy, ix] < .5
    ink = (ink & ~hole) | (dot & hole & ~ink)
    out = np.where(ink[..., None], np.array([18, 14, 12], np.uint8), np.array([240, 228, 196], np.uint8)).astype(np.uint8)
    # two tones only; soften the pixel stair at the edges
    return Image.fromarray(out).resize((W * 1, H * 1), Image.LANCZOS)


if __name__ == '__main__':
    run(render, STEPS, pose)
