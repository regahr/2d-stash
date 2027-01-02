"""Old crime film. python3.11 draw.py --t 2.3 --out still.png  |  --all frames --from 0 --to 40"""
import math
import numpy as np
from PIL import Image
from engine import *
from coffee import coffee_shapes
from story import state, drops, mouth_of_cup, DESK_Y, EDGE

LAMP = (760, 250)                                   # the hard lamp, up right
KEY = np.array([.84, -.44, .32], np.float32); KEY /= np.linalg.norm(KEY)


class Pic:
    def __init__(s):
        s.al = np.full((H, W), .16, np.float32)      # how light the thing itself is
        s.n = np.zeros((H, W, 3), np.float32); s.n[..., 2] = 1
        s.gl = np.zeros((H, W), np.float32)          # shine
        s.z = np.zeros((H, W), np.float32)           # how far it stands out, bends the blind stripes
        s.fig = np.zeros((H, W), np.float32)
        s.emit = np.zeros((H, W), np.float32); s.em = np.zeros((H, W), np.float32)

    def part(s, poly, al, R=30, gloss=0, z=0, fig=True, soft=1.2, flat=1.0):
        f = F(poly, 6); a = f.a(soft); S = f.s
        t = np.clip(-f.d / R, 0, 1); h = R * flat * np.sqrt(np.clip(1 - (1 - t) ** 2, 0, 1))
        gy, gx = np.gradient(h)
        n = np.stack([-gx, -gy, np.ones_like(h)], -1); n /= np.linalg.norm(n, axis=2)[..., None]
        s.n[S] += (n - s.n[S]) * a[..., None]
        s.al[S] += (al - s.al[S]) * a
        s.gl[S] += (gloss - s.gl[S]) * a
        s.z[S] += (z + h - s.z[S]) * a
        s.em[S] *= 1 - a
        if fig: s.fig[S] += (1 - s.fig[S]) * a
        return f

    def paint(s, poly, al, alpha=1.0, soft=1.5):
        """colour on a surface already there (stripes, features): keeps its roundness"""
        blend(s.al, F(poly, 6), al, alpha, soft)

    def glow(s, poly, v, alpha=1.0, soft=1.5):
        """has its own light (eyes, lamp, window lights)"""
        f = F(poly, 8); a = f.a(soft) * alpha
        s.emit[f.s] += (v - s.emit[f.s]) * a
        s.em[f.s] += (1 - s.em[f.s]) * a


def room(P, t, rain=True):
    P.al[:] = .30 + .05 * (noise(6, 1) - .5) + .10 * (noise(120, 2) - .5)
    P.al[DESK_Y:] = .07
    P.al[1640:] = .30
    for i in range(7):
        P.paint(stroke([(540 + (i - 3) * 130, 1640), (540 + (i - 3) * 300, 1920)], 2.5), .10)
    P.paint(box(0, 1634, W, 8), .40)
    # window: night outside, wet glass
    P.part(box(648, 248, 368, 440), .34, R=10, fig=False)
    gx0, gy0, gw, gh = 674, 276, 316, 386
    P.glow(box(gx0, gy0, gw, gh), .06)
    rng = np.random.default_rng(5)
    for i in range(9):                                 # the town across the street
        x = gx0 + i * 38 - 6; top = gy0 + 170 + int(rng.integers(0, 130))
        P.glow(box(max(gx0, x), top, min(34, gx0 + gw - max(gx0, x)), gy0 + gh - top), .028)
        for _ in range(5):
            wx = x + rng.integers(6, 24); wy = top + rng.integers(10, max(12, gy0 + gh - top - 14))
            if gx0 < wx < gx0 + gw - 10: P.glow(box(wx, wy, 8, 11), float(rng.uniform(.25, .65)), soft=3)
    for i in range(90 if rain else 0):                 # rain
        x0 = rng.uniform(gx0, gx0 + gw + 60); y0 = rng.uniform(0, gh); ln = rng.uniform(24, 70)
        y = gy0 + (y0 + t * 900) % (gh - 10); x = x0 - (y - gy0) * .17
        ln = min(ln, gy0 + gh - y)
        if gx0 + 12 < x < gx0 + gw - 3 and ln > 6:
            P.glow(cap((x, y), 1.3, (x - ln * .17, y + ln), 1.6), float(rng.uniform(.35, .75)), alpha=.75)
    for i in range(46 if rain else 0):                 # drops on the pane
        x = rng.uniform(gx0 + 8, gx0 + gw - 8); y = rng.uniform(gy0 + 8, gy0 + gh - 10); r = rng.uniform(2.5, 7)
        P.glow(ell(x, y, r, r * 1.25), .17); P.glow(ell(x + r * .3, y - r * .3, r * .38, r * .38), .95)
    for b in (box(822, gy0, 18, gh), box(gx0, 462, gw, 16)): P.part(b, .16, R=8, fig=False)
    P.part(box(626, 680, 412, 30), .42, R=12, fig=False, gloss=.4)


def lamp(P):
    P.part(box(LAMP[0] - 5, 0, 10, 200), .05, R=5, fig=False)
    P.part(spline([(LAMP[0]-34, 168), (LAMP[0]+34, 168), (LAMP[0]+104, 262, 1), (LAMP[0]-104, 262, 1)]), .10, R=70, gloss=1, fig=False)
    P.glow(ell(LAMP[0], 262, 100, 13), .62); P.glow(ell(LAMP[0], 268, 44, 22), 1.0, soft=5)


def man(P, s):
    b = s['bob']; k = s['shock']
    # shirt
    P.part(spline([(270, 796+b), (382, 796+b), (452, 826+b), (548, 872+b), (578, 960), (590, 1250, 1), (64, 1250, 1), (78, 960), (106, 872+b), (202, 826+b)]), .50, R=100, z=10)
    P.part(spline([(276, 724), (374, 724), (382, 836+b), (356, 880+b), (326, 900+b), (296, 880+b), (270, 836+b)]), .56, R=55, z=20)
    P.paint(spline([(276, 760), (374, 760), (362, 806), (326, 818), (292, 806)]), .33, .8, 16)
    P.paint(stroke([(330, 826+b), (334, 850+b)], 7, 4), .68, .7, 7)
    # loosened tie, knot pulled low and askew
    P.part(spline([(314, 882+b, 1), (356, 890+b, 1), (368, 926+b), (348, 946+b, 1), (318, 936+b, 1)]), .10, R=16, gloss=.5, z=60)
    P.part(spline([(321, 940+b, 1), (348, 946+b, 1), (376, 1150, 1), (354, 1200, 1), (322, 1154, 1)]), .12, R=22, gloss=.5, z=55)
    for y in (1000, 1048, 1096): P.paint(stroke([(318, y+14), (380, y-10)], 5), .42, .7)
    # open collar: two stiff points, spread
    P.part(spline([(272, 808+b, 1), (306, 880+b, 1), (314, 898+b, 1), (266, 922+b, 1), (204, 838+b, 1)]), .74, R=9, z=52)
    P.part(spline([(380, 808+b, 1), (352, 878+b, 1), (364, 896+b, 1), (428, 908+b, 1), (450, 834+b, 1)]), .74, R=9, z=52)
    P.paint(stroke([(322, 962+b), (300, 1060), (298, 1240)], 2.5), .16)
    for sd in (-1, 1):
        P.paint(stroke([(324+sd*178, 930+b), (324+sd*150, 1010), (324+sd*168, 1120)], 7, 2), .24, .8, 4)
        P.paint(stroke([(324+sd*120, 900+b), (324+sd*90, 950), (324+sd*96, 1020)], 5, 1), .30, .6, 5)
    hx, hy = 324 + 12 * s['hturn'], 646 + b * .5 - 14 * k
    rot = 2 * k + 6 * s['hturn']; tx, ty = 20 * s['hturn'], 14 * (s['hdown'] - .55)
    M = lambda p, dx=0, dy=0: move(move(p, dx, dy), hx, hy, rot)
    F_ = lambda p: M(p, tx, ty)
    for sd in (-1, 1):
        P.part(M(ell(sd * 122, 12, 19, 36, sd * 8)), .54, R=13, z=30)
        P.paint(M(stroke([(sd*122, -8), (sd*130, 10), (sd*120, 30)], 4, 2)), .30, .9, 3)
    P.part(M(spline([(-118, -76), (-102, -156), (0, -182), (102, -156), (120, -76), (116, 20), (108, 86), (74, 142, 1), (32, 174), (-32, 174), (-74, 142, 1), (-108, 86), (-116, 20)])), .66, R=105, z=40)
    f = F(M(spline([(-100, 66), (-60, 96), (0, 100), (60, 96), (100, 66), (74, 142), (30, 174), (-30, 174), (-74, 142)])), 20)
    P.al[f.s] += (.45 + .16 * noise(2, 41)[f.s] - P.al[f.s]) * f.a(30) * .55        # stubble
    for sd in (-1, 1):
        P.paint(F_(stroke([(sd*20, -38 - 30*k), (sd*56, -46 - 34*k), (sd*96, -32 - 26*k)], 7, 4)), .72, .45, 20)
        P.paint(F_(ell(sd * 52, -8, 36, 20)), .40, .75, 20)
        P.paint(F_(ell(sd * 74, 34, 30, 13, -sd * 22)), .80, .6, 22)
        P.paint(F_(spline([(sd*106, 48), (sd*72, 66), (sd*48, 108), (sd*80, 116), (sd*104, 92)])), .42, .7, 24)
        P.paint(F_(stroke([(sd*30, 58), (sd*40, 80), (sd*44, 100)], 3, 1)), .38, .6, 6)
    lx, ly = s['lx'] * 8, s['ly'] * 5
    for sd in (-1, 1):
        x = sd * 52; op = 9 + 7 * k - 2 * (1 - k) * max(0, s['ly'])
        eye = F_(spline([(x - 24, -4, 1), (x - 8, -6 - op), (x + 10, -5 - op), (x + 24, -7, 1), (x + 8, -3 + op * .75), (x - 10, -4 + op * .75)]))
        P.glow(eye, .62)
        e = F(eye); m = np.zeros((H, W), np.float32); m[e.s] = e.a()
        for rr, v in ((9.5 - k, .17), (4.6, .02)):
            g = F(F_(ell(x + lx, -6 + ly, rr, rr))); a = g.a() * m[g.s]
            P.emit[g.s] += (v - P.emit[g.s]) * a
        P.glow(F_(ell(x + lx + 3.5, -10 + ly, 2.4, 2.4)), 1.0)
        P.paint(F_(stroke([(x - 27, -4), (x - 8, -9 - op), (x + 11, -8 - op), (x + 27, -8)], 4, 2.5)), .06)
        P.paint(F_(stroke([(x - 20, 1), (x, op + 1), (x + 20, -1)], 1.8)), .34, .9, 2)
        P.paint(F_(stroke([(x - 24, -14 - op), (x, -20 - op), (x + 24, -17 - op)], 2.2)), .36, .8, 3)
        P.paint(F_(stroke([(x - 18, 16), (x, 20), (x + 18, 15)], 2)), .46, .7, 4)
        # brows: on the shock they fly up and apart
        lvl = math.sin(math.radians(rot)) * k          # both stay up although the head tilts
        brow = [(sd * (17 + 13 * k), -38 - 46 * k), (sd * (54 + 10 * k), -48 - 52 * k), (sd * (94 + 6 * k), -34 - 40 * k)]
        P.part(F_(stroke([(bx_, by_ - bx_ * lvl) for bx_, by_ in brow], 8.5, 3.5)), .07, R=6, z=175)
    P.part(F_(stroke([(0, -26), (1, 10), (3, 46)], 9, 13)), .68, R=15, z=165)
    P.part(F_(ell(3, 54, 19, 16)), .68, R=17, z=185)
    for sd in (-1, 1):
        P.part(F_(ell(3 + sd * 19, 60, 10, 9)), .62, R=9, z=170)
        P.paint(F_(ell(3 + sd * 12, 66, 6, 3.5, sd * 20)), .08)
    P.paint(F_(stroke([(-16, 74), (3, 78), (22, 74)], 3)), .38, .8, 5)
    if k < .2:
        P.part(F_(spline([(-32, 108), (-10, 100), (0, 104), (10, 100), (32, 108), (0, 112)])), .36, R=8, z=150, flat=.6)
        P.part(F_(spline([(-28, 111), (0, 113), (28, 111), (14, 124), (-14, 124)])), .52, R=10, z=150, gloss=.4)
        P.paint(F_(stroke([(-34, 108), (0, 112), (34, 108)], 2.4)), .06)
    else:
        rx, ry = 17 + 7 * k, 7 + 24 * k
        P.part(F_(ell(0, 116, rx + 7, ry + 7)), .40, R=9, z=150, flat=.5)
        P.paint(F_(ell(0, 116, rx, ry)), .015)
        P.paint(F_(spline([(-rx * .65, 116 - ry * .6), (0, 116 - ry * .92), (rx * .65, 116 - ry * .6), (0, 116 - ry * .5)])), .66)
    P.paint(F_(ell(0, 152, 26, 10)), .76, .5, 14)
    # short dark hair, side part, combed and oiled
    P.part(M(spline([(-122, -10, 1), (-140, -86), (-122, -164), (-66, -206), (-44, -196, 1), (4, -222), (84, -212), (136, -164), (140, -80), (122, -8, 1), (110, -56), (104, -104), (80, -132), (24, -128), (-34, -138, 1), (-70, -122), (-102, -100), (-112, -52)])), .05, R=62, gloss=.9, z=100)
    for i in range(6):
        y = -206 + i * 13
        P.paint(M(stroke([(-40 + i * 4, y + 30), (24 + i * 6, y), (94 + i * 7, y + 18 + i * 5)], 2, .6)), .20, .9, 1.5)
    P.glow(M(stroke([(-16, -188), (36, -204), (92, -186), (118, -152)], 5, 1.5)), .82, .75, 7)
    P.glow(M(stroke([(-104, -142), (-82, -174), (-62, -184)], 4, 1.5)), .5, .7, 6)
    P.paint(M(stroke([(-44, -196), (-34, -160), (-34, -136)], 2.5)), .34, .9)


def cat(P, s):
    COAT, DARK, PALE = .50, .14, .84
    def fur(poly, al, R, z, **kw):
        f = P.part(poly, al, R=R, z=z, **kw)
        P.al[f.s] += (noise(3, 61)[f.s] - .5) * .22 * f.a()
    tail = [(548, 1204), (480, 1236), (420, 1218), (398, 1164), (414, 1112), (390, 1074)]
    fur(stroke(tail, 24, 9), COAT, 22, 20)
    for q in (((400, 1184), (438, 1168)), ((394, 1134), (434, 1132)), ((388, 1094), (418, 1082))): P.paint(stroke(q, 7, 2), DARK, .9, 4)
    fur(spline([(566, 948), (624, 944), (662, 1004), (662, 1092), (644, 1170), (636, 1232), (540, 1240), (486, 1220), (470, 1154), (494, 1086), (546, 1030)]), COAT, 76, 30)
    fur(spline([(470, 1162), (496, 1108), (556, 1104), (600, 1150), (594, 1206), (540, 1232), (486, 1216)]), COAT, 52, 55, soft=5)
    P.paint(spline([(590, 976), (634, 980), (644, 1060), (620, 1128), (594, 1088), (582, 1016)]), PALE, .85, 16)
    for q in (((524, 1070), (562, 1100), (566, 1132)), ((492, 1118), (530, 1130), (548, 1160)), ((478, 1164), (508, 1166), (526, 1190)), ((652, 1016), (628, 1030), (626, 1062))):
        P.paint(stroke(q, 7, 1), DARK, .95, 3)
    fur(spline([(526, 1216), (578, 1208), (590, 1230), (566, 1242), (522, 1238)]), .42, 14, 60)
    fur(stroke([(622, 1062), (618, 1140), (622, 1218)], 24, 14), COAT, 20, 70)
    fur(spline([(600, 1214), (632, 1208), (650, 1228), (640, 1242), (602, 1240)]), PALE, 13, 80)
    for dx in (-10, 8): P.paint(stroke([(624 + dx, 1226), (624 + dx, 1242)], 2), DARK)
    px, py = s['px'], s['py']; mx, my = (640 + px) / 2, (1050 + py) / 2 + 22
    fur(stroke([(610, 1012), (644, 1064), (mx + 4, my + 4), (px - 12, py + 2)], 36, 14), COAT, 22, 80)
    fur(spline([(px - 22, py - 14), (px + 8, py - 22), (px + 30, py - 8), (px + 28, py + 14), (px + 2, py + 20), (px - 22, py + 12)]), PALE, 18, 95)
    for dy in (-10, 1, 11): P.paint(stroke([(px + 10, py + dy), (px + 31, py + dy * 1.1)], 1.8), DARK)
    for q in (.3, .6):
        qx, qy = px + (mx - px) * q * 1.6, py + (my - py) * q * 1.6
        P.paint(stroke([(qx - 5, qy - 22), (qx + 3, qy + 4)], 6, 1), DARK, .9, 3)
    hx, hy = 598 + 8 * s['turn'], 884; rot = 6 * s['turn'] + 1
    M = lambda p, dx=0: move(move(p, dx, 0), hx, hy, rot)
    tx = 16 * s['turn']
    for sd in (-1, 1):
        fur(M(spline([(sd * 90, -30), (sd * 104, -96), (sd * 98, -140, 1), (sd * 58, -118), (sd * 22, -72)])), COAT, 16, 40)
        P.part(M(spline([(sd * 82, -56), (sd * 92, -116, 1), (sd * 44, -76)])), .22, R=10, z=50)
        for i in range(3): P.paint(M(stroke([(sd * (78 - i * 8), -62 - i * 2), (sd * (80 - i * 2), -100 + i * 6)], 1.4, .4)), .86, .8, 1.5)
    skull = [(0, -88), (52, -80), (86, -48), (94, -6)]
    ruff = [(118, 24, 1), (100, 30), (112, 50, 1), (78, 56), (80, 74, 1), (42, 78), (0, 90)]
    head = skull + ruff + [(-q[0],) + tuple(q[1:]) for q in ruff[:-1]][::-1] + [(-q[0], q[1]) for q in skull[1:]][::-1]
    fur(M(spline(head)), COAT, 82, 60)
    for q in (((-6, -84), (-8, -50), (-14, -38)), ((10, -84), (10, -54), (16, -40)), ((-34, -76), (-30, -52)), ((34, -76), (30, -52)), ((-92, 0), (-64, 10), (-40, 8)), ((92, 0), (64, 10), (40, 8)), ((-88, 24), (-62, 28)), ((88, 24), (62, 28))):
        P.paint(M(stroke(q, 5, 1), tx * .7), DARK, .95, 2.5)
    P.part(M(stroke([(0, -20), (0, 24)], 12, 18), tx), .62, R=18, z=130, soft=8)
    for sd in (-1, 1): P.part(M(ell(sd * 20, 42, 26, 19, sd * 12), tx), PALE, R=22, z=145, soft=4)
    P.part(M(ell(0, 62, 19, 13), tx), .70, R=15, z=130, soft=4)
    lid = s['lid']
    for sd in (-1, 1):
        x = sd * 43
        if lid > .93:
            P.paint(M(stroke([(x - 22, -12), (x, -4), (x + 22, -14)], 4), tx), .02); continue
        P.paint(M(spline([(x - sd * 30, -5, 1), (x - 7, -34), (x + sd * 32, -26, 1), (x + 7, 9)]), tx), .03)
        cut = -29 + 36 * lid
        P.glow(M(spline([(x - sd * 24, max(cut, -7), 1), (x - 9, cut), (x + 12, cut), (x + sd * 27, max(cut, -21), 1), (x + 6, 4), (x - 11, 3)]), tx), .80)
        P.glow(M(ell(x - 5, (cut + 2) / 2, 4, max(2, (4 - cut) / 2)), tx), .02)
        P.glow(M(ell(x - 1, cut + 5, 2.4, 2.4), tx), 1.0)
    P.part(M(spline([(-12, 27), (12, 27), (4, 39), (0, 41, 1), (-4, 39)]), tx), .24, R=8, gloss=.8, z=190)
    m = s['pleased']
    P.paint(M(stroke([(-26 - 4 * m, 58 - 10 * m), (-12, 60), (0, 49), (12, 60), (26 + 4 * m, 58 - 10 * m)], 2.6), tx), .06)
    P.paint(M(stroke([(0, 39), (0, 50)], 2), tx), .06)
    for sd in (-1, 1):
        for i in range(3):
            for j in range(2): P.paint(M(ell(sd * (16 + i * 9 + j * 3), 38 + j * 9 + i, 1.6, 1.6), tx), .25)
        for i in range(4):
            P.paint(M(stroke([(sd * 30, 40 + i * 6), (sd * 100, 24 + i * 14), (sd * (168 - i * 6), 38 + i * 22)], 1.5, .5), tx), .95, .85, 1.3)


def desk_and_things(P, s):
    P.part(box(70, 1290, 44, 520), .10, R=22, fig=False); P.part(box(EDGE - 90, 1290, 44, 520), .10, R=22, fig=False, gloss=.4)
    P.part(box(-40, 1236, EDGE + 40, 74), .19, R=12, gloss=.5, fig=False)
    g = (noise(3, 9) * .5 + noise(40, 11))
    for y in (1262, 1288): P.paint(stroke([(0, y), (300, y + 5), (600, y - 4), (EDGE - 10, y + 2)], 2), .07, .8)
    # laptop
    P.part(spline([(62, 976, 1), (90, 956), (434, 956), (464, 976, 1), (488, 1226, 1), (94, 1226, 1)]), .20, R=16, gloss=.9, z=60)
    P.part(ell(272, 1090, 24, 24), .42, R=10, gloss=1, z=80)
    P.part(box(78, 1218, 434, 22), .36, R=10, gloss=1, z=70)


def cup(P, s):
    T = lambda p: move(p, s['cx'], s['cy'], s['cr'])
    P.part(T(stroke([(56, -40), (104, -38), (112, 4), (92, 36), (52, 42)], 12)), .30, R=11, gloss=1, z=80)
    P.part(T(spline([(-70, -80, 1), (70, -80, 1), (62, 66), (44, 84), (-44, 84), (-62, 66)])), .56, R=70, gloss=1.4, z=90)
    P.glow(T(stroke([(44, -58), (40, 40)], 6, 3)), .93, .9, 4)
    P.glow(T(stroke([(-66, -80), (0, -96), (66, -80)], 2.5)), .9)
    P.part(T(ell(0, -80, 70, 18)), .66, R=8, gloss=1, z=160)
    P.part(T(ell(0, -79, 57, 11.5)), .015, R=11, gloss=2.2, z=162)
    P.paint(T(stroke([(-62, -38), (0, -30), (63, -38)], 7)), .66)


def coffee(P, s):
    blob, out = coffee_shapes(s)
    if blob is not None:
        P.part(blob, .03, R=24, gloss=3, z=120)
        cx, cy = s['cx'], s['cy']
        P.glow(stroke([(cx + 2, cy - 116), (cx - 42, cy - 142), (cx - 64, cy - 190)], 5, 2), .9, .85, 3)
    for p in out:
        P.part(p, .03, R=14, gloss=3, z=150)


# the making steps, in order: add a step here and test for its name in render()
STEPS = ['shapes', 'round', 'lamp', 'blinds', 'shadow', 'edge', 'rain', 'creep', 'film']


def grey(P):
    return lambda v: np.stack([np.clip(v * (1 - P.em) + P.emit * P.em, 0, 1)] * 3, -1)


def creep(v, t):
    """the camera creeps in, about four in a hundred over the shot"""
    z = 1 - .045 * t / 4
    cx, cy = 560, 900
    im = Image.fromarray(v.astype(np.float32), mode='F').resize((W, H), Image.BICUBIC, box=(cx - cx * z, cy - cy * z, cx + (W - cx) * z, cy + (H - cy) * z))
    return np.array(im, np.float32)


def render(t, step=None):
    on = set(STEPS[:step or len(STEPS)])
    P = Pic(); s = state(t)
    room(P, t, 'rain' in on); lamp(P); man(P, s); desk_and_things(P, s); cat(P, s)
    things = P.fig.copy(); P.fig[:] = 0
    cup(P, s); hot = P.fig.copy(); coffee(P, s)
    P.fig = np.maximum(things, P.fig)
    if 'round' not in on:
        return grey(P)(P.al * 1.15)
    ndl = (P.n * KEY).sum(-1)
    key = np.clip((ndl - .02) / .5, 0, 1)
    if 'lamp' not in on:
        return grey(P)(P.al * (.35 + .75 * np.clip(P.n[..., 2], 0, 1) ** 2))
    dist = np.hypot(XX - 640, (YY - 780) * .8)
    pool = np.clip(1.25 - dist / 900, 0, 1)
    wall = (1 - P.fig) * (YY < DESK_Y)
    floor = (1 - P.fig) * np.clip((YY - 1636) / 6, 0, 1)
    st = np.ones((H, W), np.float32); patch = np.zeros((H, W), np.float32)
    if 'blinds' in on:
        ph = (YY + (XX - 540) * .36 - P.z * .55) / 106.0
        st = np.clip((np.sin(ph * 2 * np.pi) + .25) * 4.5, 0, 1)
        qx = XX + (YY - 800) * .22; qy = YY + (XX - 540) * .36
        patch = np.clip((qy - 330) / 70, 0, 1) * np.clip((1330 - qy) / 120, 0, 1) * np.clip((qx - 30) / 120, 0, 1) * np.clip((1060 - qx) / 90, 0, 1)
        patch *= 1 - .8 * np.clip(1 - np.abs(qx - 545) / 14, 0, 1)
        st = st * (.25 + .75 * np.maximum(patch, P.fig * .8))
        # the stripes go quiet over the eyes, so the looks read
        k = s['shock']
        for cx, cy, rx, ry in ((324 + 32 * s['hturn'], 622 - 44 * k, 130, 96), (598 + 24 * s['turn'], 872, 88, 40)):
            m = np.clip(1.6 - np.hypot((XX - cx) / rx, (YY - cy) / ry) * 1.1, 0, 1) * P.fig
            st += (.9 - st) * m * .85
    sh = np.zeros((H, W), np.float32)
    if 'shadow' in on:
        pool = pool * (1 - wall * (.62 - .62 * patch))
        sh[46:, :-110] = P.fig[:-46, 110:]
        sh = blur(sh, 7) * (1 - P.fig) * (YY < DESK_Y)
    light = key * (.10 + .90 * st) * pool * 1.85 * (1 - .9 * sh)
    fill = .17 + .19 * np.clip(-P.n[..., 0] * .6 + P.n[..., 2] * .6, 0, 1) * P.fig
    v = P.al * (fill * (1 - .5 * sh) + light)
    if 'blinds' in on:   # the same blind on the floor boards, flatter
        fs = np.clip(np.sin((XX * .55 + (YY - 1640) * 2.1) / 150 * 2 * np.pi) * 3, 0, 1)
        fp = np.clip(1 - np.hypot((XX - 500) / 520, (YY - 1790) / 190), 0, 1)
        v += floor * fs * np.clip(fp * 2.2, 0, 1) * .25
        v += floor * .16 * np.exp(-((XX - 760) / 26.0) ** 2) * np.clip(1 - (YY - 1640) / 260, 0, 1) * (.4 + .6 * noise(7, 23))
    rim = np.clip(np.abs(P.n[..., 0]) * 1.6 - .8, 0, 1) * P.fig
    v += rim * .38 * (.4 + .6 * st)
    half = KEY + np.array([0, 0, 1], np.float32); half /= np.linalg.norm(half)
    v += P.gl * np.clip((P.n * half).sum(-1), 0, 1) ** 24 * .75
    v = v * (1 - P.em) + P.emit * P.em
    if 'edge' in on:     # a hard rim light all round the cup and the coffee
        h = (hot > .5).astype(np.float32)
        for dx, dy, w in ((-9, 9, .85), (9, -5, .45), (6, 9, .35)):
            e = h * (1 - np.roll(h, (dy, dx), (0, 1)))
            v = v + (1.05 - v) * np.clip(blur(e, 1) * 1.4, 0, 1) * w
        v += blur(h, 60) * .16 * (1 - h)
        blob, out = coffee_shapes(s)
        for p, w in ([(blob, 1.0)] if blob is not None else []) + [(q, .85) for q in out]:
            f = F(p, 9)
            v[f.s] += (1.02 - v[f.s]) * np.clip(1.6 - np.abs(f.d - 2) / 2.2, 0, 1) * w
    if True:      # the lamp's own beam in the smoky air comes with the lamp
        ang = (XX - LAMP[0]) / np.maximum(YY - 240, 40)
        cone = np.clip(1 - np.abs(ang + .28) / .75, 0, 1) * np.clip((YY - 262) / 90, 0, 1) * np.clip(1 - (YY - 262) / 1150, 0, 1)
        v += cone * (.055 + .05 * noise(90, 17)) * (YY < DESK_Y)
        v += .35 * np.exp(-((XX - LAMP[0]) ** 2 + (YY - 272) ** 2) / 90.0 ** 2)
    if 'creep' not in on:
        return np.stack([np.clip(v, 0, 1)] * 3, -1)
    if 'film' not in on:
        return np.stack([creep(np.clip(v, 0, 1), t)] * 3, -1)
    v += .22 * blur(np.clip(v - .72, 0, 1) * 3, 14)
    v = np.clip((v - .018) * 1.12, 0, None); v = v / (1 + .18 * v) * 1.16
    v *= 1 - .62 * np.clip((np.hypot((XX - 560) / 720, (YY - 900) / 1150) - .45), 0, 1)
    v = np.clip(v, 0, 1)
    v = creep(v, t)
    f = int(round(t * 30))
    v += (noise(2, 100 + f) - .5) * .12 * (1 - .5 * np.clip(v, 0, 1)) + (noise(1, 300 + f) - .5) * .045
    rng = np.random.default_rng(900 + f // 2)
    for _ in range(2):
        x = int(rng.integers(20, W - 20)); v[:, x:x + 2] += .045
    v = np.clip(v, 0, 1)
    return np.stack([v * 1.0, v * .99, v * .965], -1)


if __name__ == '__main__':
    main(render, {8: [('a', 0.0), ('b', 3.97)]})
