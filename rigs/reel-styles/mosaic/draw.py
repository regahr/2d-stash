"""Glass and gold tiles. Every shape is cut into rows that follow its own outline. python3.11 draw.py --t 2.3 --out still.png"""
import math
import numpy as np
from engine import *
from story import state, drops, mouth_of_cup, DESK_Y, EDGE

RND = np.random.default_rng(11).random((1 << 16, 6)).astype(np.float32)


def rgb(*c): return np.array(c, np.float32) / 255


GOLD = rgb(214, 162, 52)


class Wall:
    def __init__(s):
        s.col = np.zeros((H, W, 3), np.float32); s.id = np.zeros((H, W), np.int64)
        s.gap = np.full((H, W), 20, np.float32); s.metal = np.zeros((H, W), np.float32)
        s.lift = np.zeros((H, W), np.float32); s.n = 0
        s.fig = np.full((H, W), 999, np.float32); s.figu = np.zeros((H, W), np.float32)
        s.flat = False; s.glass = True; s.solid = np.zeros((H, W), bool)

    def _hash(s, a, b, k):
        return ((a * 73856093) ^ (b * 19349663) ^ (k * 83492791)) & 0xffff

    def lay(s, poly, col, size=19, long=1.25, metal=0, jit=.085, edge=None, side=None, figure=True, ring=True, n=None):
        """tiles in rows that follow the outline; edge = colour of the outer row; side = (colour, dx, dy) shade on one side"""
        s.n += 1
        if s.flat: jit = 0
        f = F(poly, 60 if figure and ring else 4); S = f.s; d = f.d
        inside = d < 0
        if figure: s.solid[S] |= d < 2.4
        if figure and ring:
            m = d < s.fig[S]; s.fig[S][m] = d[m]; s.figu[S][m] = f.u[m]
        k = np.floor(np.maximum(-d, 0) / size).astype(np.int64)
        L = size * long
        cnt = n or max(1, round(f.len / L)); L = f.len / cnt
        v = f.u / L + (k % 7) * .39 + s.n * .17
        j = np.floor(v).astype(np.int64)
        fd = np.maximum(-d, 0) / size - k; fu = v - j
        gap = np.minimum(np.minimum(fd, 1 - fd) * size, np.minimum(fu, 1 - fu) * L)
        h = s._hash(j, k, np.full(j.shape, s.n))
        base = np.empty(d.shape + (3,), np.float32); base[:] = col
        if side is not None:
            c2, dx, dy = side
            cx, cy = poly[:, 0].mean(), poly[:, 1].mean()
            rx, ry = np.ptp(poly[:, 0]) / 2, np.ptp(poly[:, 1]) / 2
            q = (XX[S] - cx) / rx * dx + (YY[S] - cy) / ry * dy
            qm = q + (RND[h, 3] - .5) * (0 if s.flat else .45)
            base[qm > .38] = c2
        if edge is not None: base[k == 0] = edge
        base *= 1 + (RND[h, 0:1] - .5) * 2 * jit
        base += (RND[h, 1:4] - .5) * jit * .35
        s.col[S][inside] = base[inside]
        s.id[S][inside] = h[inside]
        s.gap[S][inside] = gap[inside]
        s.metal[S][inside] = metal
        s.lift[S][inside] = (np.clip(-d / 45, 0, 1) if figure else 0 * d)[inside]
        rim = (d >= 0) & (d < 2.4)
        s.gap[S][rim] = 0

    def smalt(s, poly, col, shine=True):
        """one cut piece of glass (eyes, lashes): smooth, with grout round it"""
        if not s.glass: return
        s.n += 1
        f = F(poly, 5); S = f.s; d = f.d; m = d < 0
        s.solid[S] |= d < 1.8
        s.col[S][m] = col; s.id[S][m] = s.n * 131 & 0xffff
        s.gap[S][m] = np.clip(-d, 0, 6)[m] + 1.5; s.metal[S][m] = .3; s.lift[S][m] = .6
        s.gap[S][(d >= 0) & (d < 1.8)] = .3

    def paint(s, poly, col, alpha=1.0):
        """recolour the tiles already laid (stripes, cheeks): whole tiles keep their own glint"""
        f = F(poly, 4); S = f.s; h = s.id[S]
        m = f.d + (RND[h, 5] - .5) * 9 < 0
        t = np.empty(f.d.shape + (3,), np.float32); t[:] = col; t *= 1 + (RND[h, 0:1] - .5) * .18
        s.col[S][m] += (t[m] - s.col[S][m]) * alpha

    def finish(s, t, on):
        gap = s.gap
        g = np.clip(gap - .9, 0, 1)[..., None]
        if 'cut' not in on:
            return s.col.copy()
        grout = rgb(44, 32, 26) * (.7 + .6 * noise(2, 6))[..., None]
        if 'tilt' not in on:
            return grout * (1 - g) + s.col * g
        hx = RND[s.id, 4] - .5; hy = RND[s.id, 5] - .5
        bevel = np.clip((gap - 1.3) / 3.5, 0, 1)
        gy, gx = np.gradient(bevel)
        nx = -gx * 1.5 + hx * .55; ny = -gy * 1.5 + hy * .55; nz = np.ones_like(nx)
        inv = 1 / np.sqrt(nx * nx + ny * ny + 1); nx *= inv; ny *= inv; nz *= inv
        L = np.array([-.45, -.6, .66], np.float32); L /= np.linalg.norm(L)
        nd = np.clip(nx * L[0] + ny * L[1] + nz * L[2], 0, 1)
        Hh = L + np.array([0, 0, 1], np.float32); Hh /= np.linalg.norm(Hh)
        sp = np.clip(nx * Hh[0] + ny * Hh[1] + nz * Hh[2], 0, 1)
        img = s.col * (.50 + .72 * nd)[..., None]
        img += (sp ** 40 * (.16 + .55 * s.metal))[..., None] * (s.col * .6 + .45)
        if 'glint' in on:     # a band of light runs over the wall; tiles that lean the right way flash
            band = np.exp(-((XX * .7 + YY - (-250 + 2950 * t / 4)) / 190.0) ** 2)
            flash = np.clip((RND[s.id, 2] - .45) * 2.2, 0, 1)
            img += (band * (.10 + flash * (.22 + .42 * s.metal)))[..., None] * (s.col * .7 + .25)
        img *= (.94 + .12 * noise(3, 5))[..., None]
        return grout * (1 - g) + img * g


def room(P, t):
    # gold ground in gently waving rows
    size = 25
    wy = YY + 7 * np.sin(XX / 150) + 3 * np.sin(XX / 53 + 2)
    k = np.floor(wy / size).astype(np.int64)
    v = XX / 25 + (k % 9) * .37
    j = np.floor(v).astype(np.int64)
    h = P._hash(j, k, np.zeros_like(j) + 900)
    P.id[:] = h
    P.col[:] = GOLD
    P.col *= 1 + (RND[h, 0:1] - .5) * .34
    P.col += (RND[h, 1:4] - .5) * .05
    P.gap[:] = np.minimum(np.minimum(wy / size - k, 1 - (wy / size - k)) * size, np.minimum(v - j, 1 - (v - j)) * 25)
    P.metal[:] = 1
    # a wide soft shine across the gold
    P.col *= (1 + .16 * np.exp(-((XX * .6 + YY - 760) / 330) ** 2))[..., None]
    # dark red stone below the desk
    low = box(0, DESK_Y + 30, W, H)
    P.lay(low, rgb(112, 34, 40), 30, 1.0, figure=False, jit=.14)
    for x in (180, 540, 900):
        dia = np.array([(x, 1440), (x + 130, 1610), (x, 1780), (x - 130, 1610)], np.float32)
        P.lay(dia, rgb(22, 78, 86), 22, 1.0, jit=.16, edge=GOLD, figure=False)
    # arched window: blue glass in a white stone frame
    P.lay(spline([(640, 690, 1), (640, 390), (690, 280), (818, 228), (946, 280), (996, 390), (996, 690, 1)]), rgb(224, 212, 184), 17, 1.4, jit=.06)
    P.lay(spline([(674, 656, 1), (674, 398), (716, 308), (818, 264), (920, 308), (962, 398), (962, 656, 1)]), rgb(44, 118, 190), 18, 1.1, jit=.16)
    P.lay(ell(898, 390, 34, 34), rgb(250, 232, 150), 12, 1.0, metal=1)
    P.lay(spline([(676, 656, 1), (676, 592), (735, 558), (800, 598), (880, 566), (960, 590), (960, 656, 1)]), rgb(40, 132, 96), 15, 1.1, jit=.16)
    for b in (box(809, 268, 18, 388), box(674, 452, 288, 18)): P.lay(b, rgb(224, 212, 184), 9, 1.6)
    # frame round the whole panel
    cols = (rgb(30, 70, 130), rgb(234, 222, 194), rgb(150, 40, 44), rgb(234, 222, 194))
    for x, y, w, h_ in ((0, 0, W, 58), (0, H - 58, W, 58), (0, 58, 58, H - 116), (W - 58, 58, 58, H - 116)):
        P.lay(box(x, y, w, h_), rgb(24, 46, 96), 19, 1.0, figure=False)
    for i in range(0, 1920, 68):
        for x, y in ((29, i + 34), (W - 29, i + 34)) + (((i + 34, 29), (i + 34, H - 29)) if i < 1080 else ()):
            P.lay(np.array([(x, y - 22), (x + 22, y), (x, y + 22), (x - 22, y)], np.float32), cols[(i // 68) % 4], 10, 1.0, metal=.3, figure=False)


def halo(P):
    """two rows of gold that go round the figures before the ground goes straight"""
    size = 21
    d = P.fig
    m = (d >= 2) & (d < 2 + 2 * size)
    m &= (XX > 62) & (XX < W - 62) & ~P.solid
    k = np.floor(np.maximum(d - 2, 0) / size).astype(np.int64)
    v = P.figu / 24 + k * .5
    j = np.floor(v).astype(np.int64)
    h = P._hash(j, k, np.zeros_like(j) + 700)
    fd = (d - 2) / size - k; fu = v - j
    gap = np.minimum(np.minimum(fd, 1 - fd) * size, np.minimum(fu, 1 - fu) * 24)
    c = GOLD * (1.07 + (RND[h, 0:1] - .5) * .3)
    P.col[m] = c[m]; P.gap[m] = gap[m]; P.id[m] = h[m]; P.metal[m] = 1


SKIN, SKIN_D, SKIN_L = rgb(250, 192, 146), rgb(210, 128, 96), rgb(255, 224, 182)
HAIR, HAIR_L = rgb(48, 26, 30), rgb(104, 54, 44)
BLUE, BLUE_D = rgb(40, 96, 192), rgb(22, 52, 120)
INK, WHITE = rgb(30, 18, 22), rgb(246, 240, 226)


def man(P, s):
    """the face as an old icon draws it: calm oval, long straight nose, great almond eyes"""
    b = s['bob']; k = s['shock']
    hx, hy = 324 + 12 * s['hturn'], 650 + b * .5 - 14 * k
    rot = 2 * k + 5 * s['hturn']; tx, ty = 18 * s['hturn'], 14 * (s['hdown'] - .55)
    M = lambda p, dx=0, dy=0: move(move(p, dx, dy), hx, hy, rot)
    F_ = lambda p: M(p, tx, ty)
    P.n = 100
    body = spline([(262, 812+b), (386, 812+b), (470, 844+b), (552, 902+b), (578, 1004), (586, 1250, 1), (70, 1250, 1), (78, 1004), (98, 902+b), (178, 844+b)])
    P.lay(body, BLUE, 22, 1.15, edge=BLUE_D, side=(BLUE_D, -1, .2), jit=.13)
    for sd in (-1, 1):
        P.lay(spline([(324 + sd*112, 848+b, 1), (324 + sd*148, 860+b, 1), (324 + sd*178, 1250, 1), (324 + sd*134, 1250, 1)]), GOLD, 11, 1.1, metal=1)
    P.lay(spline([(288, 730), (360, 730), (370, 846+b), (324, 878+b), (278, 846+b)]), SKIN_D, 12, 1.1)
    P.lay(stroke([(260, 822+b), (284, 862+b), (324, 884+b), (364, 862+b), (388, 822+b)], 15), BLUE_D, 11, 1.0, ring=False)
    P.n = 130
    for sd in (-1, 1): P.lay(M(ell(sd * 126, 14, 20, 38)), SKIN, 9, 1.0, edge=SKIN_D)
    face = M(spline([(-124, -70), (-108, -150), (0, -180), (108, -150), (124, -70), (118, 40), (90, 112), (44, 168), (0, 184), (-44, 168), (-90, 112), (-118, 40)]))
    P.lay(face, SKIN, 12, 1.1, edge=rgb(150, 92, 62), side=(rgb(222, 152, 112), -1, .12), jit=.06)
    for sd in (-1, 1): P.paint(F_(ell(sd * 76, 58, 24, 24)), rgb(226, 104, 88), .8)
    P.paint(F_(ell(0, 158, 24, 13)), SKIN_L, .8)
    P.lay(F_(stroke([(0, -40), (0, 42)], 11)), SKIN_L, 11, .9, figure=False)
    P.smalt(F_(stroke([(-14, -36), (-14, 8), (-13, 40), (-22, 56), (-8, 66), (4, 68), (18, 60)], 4.5, 3.5)), rgb(132, 62, 44))
    lx, ly = s['lx'] * 14, s['ly'] * 9
    for sd in (-1, 1):
        P.n = 170 + sd
        x = sd * 60; op = 21 + 11 * k
        def almond(g, drop=0):
            return spline([(x - 46 - g, 2 + drop, 1), (x - 18, -op - g), (x + 16, -op - g), (x + 46 + g, -6, 1), (x + 16, op * .72 + g), (x - 18, op * .72 + g)])
        P.smalt(F_(almond(7)), INK)
        P.smalt(F_(almond(0)), WHITE)
        P.smalt(F_(ell(x + lx, -4 + ly * .6, 18 - 3 * k, 18 - 3 * k)), rgb(106, 60, 32))
        P.smalt(F_(ell(x + lx, -4 + ly * .6, 9, 9)), INK)
        P.smalt(F_(ell(x + lx + 6, -10 + ly * .6, 4, 4)), WHITE)
        P.smalt(F_(stroke([(x - 46, -op + 2), (x - 14, -op - 17), (x + 20, -op - 16), (x + 48, -op - 2)], 3.4, 2.4)), rgb(144, 78, 56))
        P.paint(F_(stroke([(x - 30, op * .72 + 20), (x, op * .72 + 26), (x + 30, op * .72 + 18)], 7)), rgb(176, 128, 92))
        # long thin brows that fly up and apart
        P.n = 180 + sd
        P.lay(F_(stroke([(sd * (17 + 16 * k), -40 - 44 * k), (sd * (56 + 14 * k), -56 - 48 * k), (sd * (110 + 6 * k), -42 - 30 * k)], 10, 5)), HAIR, 10, 1.3, figure=False, n=26)
    P.n = 200
    if k < .2:
        P.smalt(F_(spline([(-30, 112, 1), (-12, 102), (0, 107), (12, 102), (30, 112, 1), (12, 124), (-12, 124)])), rgb(170, 54, 60))
        P.smalt(F_(stroke([(-30, 112), (0, 113), (30, 112)], 2.6)), INK)
    else:
        rx, ry = 16 + 11 * k, 7 + 27 * k
        P.lay(F_(ell(0, 122, rx + 11, ry + 11)), rgb(180, 60, 62), 11, .9, figure=False, n=18)
        P.smalt(F_(ell(0, 122, rx, ry)), rgb(56, 12, 22))
        P.smalt(F_(spline([(-rx * .65, 122 - ry * .62), (0, 122 - ry * .92), (rx * .65, 122 - ry * .62), (0, 122 - ry * .48)])), WHITE)
    P.n = 220
    hair = M(spline([(-128, 22, 1), (-156, -60), (-140, -152), (-74, -212), (0, -222), (74, -212), (140, -152), (156, -60), (128, 22, 1), (118, -74), (88, -138), (42, -156), (0, -146, 1), (-42, -156), (-88, -138), (-118, -74)]))
    P.lay(hair, HAIR, 13, 1.8, side=(HAIR_L, .2, -1), jit=.17)
    for sd in (-1, 1):
        P.paint(M(stroke([(sd * 8, -196), (sd * 66, -190), (sd * 120, -140), (sd * 136, -70)], 9, 5)), HAIR_L, .9)


CAT, CAT_L, CAT_D, CREAM = rgb(232, 122, 34), rgb(250, 160, 56), rgb(150, 62, 22), rgb(248, 232, 200)


def cat(P, s):
    """a cat as a coat of arms has it: upright, a pointed ruff, a flourishing tail"""
    P.n = 300
    tail = [(556, 1206), (468, 1230), (406, 1190), (412, 1126), (444, 1096), (420, 1052), (446, 1020), (486, 1032)]
    P.lay(stroke(tail, 30, 15), CAT, 12, 1.1, edge=CAT_D)
    for q in (((404, 1178), (446, 1166)), ((400, 1124), (442, 1132)), ((414, 1050), (448, 1060)), ((456, 1008), (466, 1040))): P.paint(stroke(q, 10), CAT_D)
    body = spline([(548, 928), (642, 928), (690, 1016), (716, 1134), (692, 1230), (610, 1244), (500, 1238), (466, 1164), (494, 1078), (532, 1004)])
    P.lay(body, CAT, 14, 1.2, edge=CAT_D, side=(CAT_L, 1, -.2))
    for y, w in ((1092, 30), (1138, 44), (1184, 34)):     # even stripes
        P.paint(stroke([(470, y - 16), (478 + w, y + 10), (470, y + 18)], 10, 5), CAT_D)
        P.paint(stroke([(712, y - 16), (704 - w, y + 10), (712, y + 18)], 10, 5), CAT_D)
    # the ruff: pointed locks in three rows
    P.n = 320
    for row, (y, wid, num) in enumerate(((1060, 54, 3), (1022, 78, 4), (982, 92, 5))):
        for i in range(num):
            x = 606 - wid + 2 * wid * i / (num - 1)
            P.lay(spline([(x - 19, y - 24), (x + 19, y - 24), (x + 15, y + 14), (x, y + 50, 1), (x - 15, y + 14)]), CREAM if row < 2 else rgb(255, 244, 218), 9, 1.2, edge=rgb(206, 150, 92), jit=.05)
    P.n = 340
    P.lay(stroke([(548, 1228), (506, 1184), (528, 1136), (588, 1148), (602, 1216)], 5), CAT_D, 10, 1.1, figure=False)
    for x in (602, 652): P.lay(cap((x, 1112), 21, (x, 1216), 17), CAT, 10, 1.1, edge=CAT_D)
    for x in (600, 654):
        P.lay(ell(x, 1228, 27, 16), CREAM, 9, 1.0)
        for dx in (-9, 9): P.smalt(stroke([(x + dx, 1230), (x + dx, 1244)], 2.4), INK)
    P.n = 360
    px, py = s['px'], s['py']; mx, my = (640 + px) / 2, (1050 + py) / 2 + 24
    P.lay(stroke([(620, 1012), (646, 1068), (mx + 4, my + 4), (px - 8, py + 2)], 41, 23), CAT_L, 13, 1.2, edge=CAT_D, ring=False, n=34)
    P.paint(stroke([((mx + px) / 2 - 22, (my + py) / 2 - 30), ((mx + px) / 2 - 12, (my + py) / 2 + 8)], 8, 3), CAT_D)
    P.paint(stroke([((mx + px) / 2 + 10, (my + py) / 2 - 30), ((mx + px) / 2 + 20, (my + py) / 2 + 8)], 8, 3), CAT_D)
    P.lay(ell(px, py, 34, 27), CREAM, 10, .9, edge=rgb(206, 170, 130), ring=False)
    P.n = 400
    hx, hy = 598 + 8 * s['turn'], 884; rot = 6 * s['turn'] + 1
    M = lambda p, dx=0: move(move(p, dx, 0), hx, hy, rot)
    tx = 16 * s['turn']
    for sd in (-1, 1):
        P.lay(M(spline([(sd * 118, -24), (sd * 118, -176, 1), (sd * 24, -92)])), CAT, 11, 1.1, edge=CAT_D)
        P.lay(M(spline([(sd * 96, -56), (sd * 102, -136, 1), (sd * 52, -88)])), rgb(236, 124, 112), 9, 1.0)
        P.smalt(M(stroke([(sd * 117, -166), (sd * 126, -202)], 6, 1.5)), CAT_D)
    right = [(0, -108), (70, -94), (116, -48), (122, 0), (124, 30), (112, 62), (92, 78), (58, 98), (0, 108)]
    head = M(spline(right + [(-q[0],) + tuple(q[1:]) for q in right[1:-1]][::-1]))
    P.lay(head, CAT, 11, 1.15, edge=CAT_D, side=(CAT_L, 1, -.4))
    P.n = 440
    for q in (((0, -104), (0, -54)), ((-34, -98), (-18, -60), (-10, -50)), ((34, -98), (18, -60), (10, -50)), ((-104, 4), (-86, 12), (-70, 6)), ((104, 4), (86, 12), (70, 6)), ((-106, 38), (-86, 38)), ((106, 38), (86, 38))):
        P.paint(M(stroke(q, 9, 3), tx * .7), CAT_D)
    for x_, y_, rx, ry in ((-26, 52, 36, 28), (26, 52, 36, 28), (0, 80, 28, 19)): P.lay(M(ell(x_, y_, rx, ry), tx), CREAM, 9, 1.0, jit=.05, figure=False)
    lid = s['lid']
    for sd in (-1, 1):
        P.n = 470 + sd
        x = sd * 52
        if lid > .93:
            P.smalt(M(stroke([(x - 36, -18), (x, -2), (x + 36, -18)], 7, 7), tx), INK); continue
        P.smalt(M(spline([(x - sd * 40, -10, 1), (x, -44), (x + sd * 44, -14, 1), (x, 20)]), tx), INK)
        cut = -36 + 46 * lid
        P.smalt(M(spline([(x - sd * 31, max(cut, -8), 1), (x - 11, cut), (x + 11, cut), (x + sd * 34, max(cut, -11), 1), (x + 8, 11), (x - 10, 11)]), tx), rgb(190, 218, 70))
        P.smalt(M(ell(x - 4, (cut + 11) / 2, 7, max(3, (10 - cut) / 2)), tx), INK)
        P.smalt(M(ell(x, cut + 8, 4, 4), tx), WHITE)
    P.n = 500
    P.smalt(M(spline([(-17, 30), (17, 30), (0, 49, 1)]), tx), rgb(200, 62, 80))
    m = s['pleased']
    P.smalt(M(stroke([(-36 - 5 * m, 71 - 13 * m), (-17, 73), (0, 55), (17, 73), (36 + 5 * m, 71 - 13 * m)], 4.5, 4.5), tx), INK)
    for sd in (-1, 1):
        for i in range(3):
            P.n = 520 + i * 2 + sd
            P.smalt(M(stroke([(sd * 46, 50 + i * 12), (sd * 104, 32 + i * 22), (sd * 174, 44 + i * 30)], 3.2, 1.8), tx), WHITE)


def things(P, s):
    P.n = 600
    for x in (64, EDGE - 92): P.lay(box(x, 1296, 46, 500), rgb(122, 66, 36), 12, 2.0, jit=.18)
    P.lay(box(-30, 1238, EDGE + 30, 66), rgb(150, 84, 44), 16, 2.2, jit=.2, edge=rgb(236, 214, 176))
    lid = spline([(58, 978, 1), (88, 954), (438, 954), (466, 978, 1), (492, 1226, 1), (92, 1226, 1)])
    P.lay(lid, rgb(160, 170, 188), 19, 1.0, metal=.7, edge=rgb(92, 100, 124), side=(rgb(124, 132, 154), -1, .4))
    P.smalt(ell(272, 1090, 30, 30), rgb(232, 236, 240))
    P.lay(box(76, 1218, 436, 22), rgb(214, 220, 230), 11, 1.6, metal=.7)


def shift(x):
    """the cup and the paw stay a little further left, clear of the frame"""
    return max(0, x - 800) * .42


def cup(P, s):
    P.n = 700
    Tm = lambda p: move(p, s['cx'], s['cy'], s['cr'])
    P.lay(Tm(stroke([(58, -42), (108, -40), (114, 6), (94, 38), (52, 44)], 15)), rgb(16, 112, 122), 10, 1.2, ring=False)
    P.lay(Tm(spline([(-72, -82, 1), (72, -82, 1), (63, 66), (44, 86), (-44, 86), (-63, 66)])), rgb(30, 178, 178), 14, 1.05, edge=rgb(12, 92, 106), side=(rgb(18, 136, 148), -1, .2), jit=.12, ring=False)
    P.lay(Tm(stroke([(-62, -30), (0, -18), (63, -30)], 10)), GOLD, 10, 1.0, metal=1, figure=False)
    P.lay(Tm(ell(0, -82, 72, 20)), WHITE, 9, 1.0, figure=False)
    P.smalt(Tm(ell(0, -81, 57, 12)), rgb(58, 28, 14))


def tile(P, x, y, r, ang, col):
    """one loose coffee tile: dark glass with a pale cut edge"""
    P.smalt(move(box(-r, -r, 2 * r, 2 * r), x, y, ang), rgb(242, 220, 176))
    P.smalt(move(box(-r + 5, -r + 5, 2 * r - 10, 2 * r - 10), x, y, ang), col)


# places of the tiles inside the slosh, set once, so each tile keeps its place as the slosh grows
SLOSH = [(-22, -34), (-58, -62), (-92, -92), (-94, -132), (-60, -132), (-34, -98), (-2, -68), (14, -122), (20, -30), (-6, -6), (32, -82)]


def coffee(P, s, off):
    P.n = 800
    u = s['spill']
    if u is None: return
    cols = (rgb(92, 44, 20), rgb(124, 66, 30), rgb(60, 28, 14))
    mx, my = mouth_of_cup(s)
    g = min(1, u / .11) * max(.35, 1 - 3 * max(0, u - .14))
    if u <= .3 and g > .2:
        for i, (ax, ay) in enumerate(SLOSH):
            P.n = 800 + i * 3
            tile(P, min(968, mx + ax * g * 1.1), my + ay * g * 1.1, 17 * min(1, g + .25), (i * 37) % 50 - 25, cols[i % 3])
    rng = np.random.default_rng(31)
    for j, (x, y, sz, a) in enumerate(drops(s)):
        P.n = 850 + j * 3
        tile(P, min(975, x - off), y, max(14, sz * 1.15), a * .6 + j * 37 + u * 220 * (1 if j % 2 else -1), cols[j % 3])


# the making steps, in order: add a step here and test for its name in render() or finish()
STEPS = ['plan', 'cut', 'ground', 'halo', 'glass', 'coffee', 'tilt', 'glint']


def render(t, step=None):
    on = set(STEPS[:step or len(STEPS)])
    tq = math.floor(t * 10 + 1e-6) / 10      # the figures move in small held steps; the light runs smoothly
    P = Wall(); s = state(tq)
    off = shift(s['cx'])
    s = dict(s, px=s['px'] - shift(s['px']), cx=s['cx'] - off)
    P.flat = 'cut' not in on; P.glass = 'glass' in on
    if 'ground' in on:
        room(P, t)
    else:
        P.col[:] = rgb(214, 204, 186) * (.94 + .12 * noise(30, 8))[..., None]
    P.fig[:] = 999
    man(P, s); things(P, s); cat(P, s); cup(P, s)
    if 'halo' in on: halo(P)
    if 'coffee' in on: coffee(P, s, off)
    img = P.finish(t, on)
    if 'glint' in on:   # warm candle light from upper left, darker at the corners
        r = np.hypot((XX - 430) / 760, (YY - 760) / 1150)
        img = img * np.clip(1.14 - .4 * r ** 2, 0, 1.14)[..., None]
    return np.clip(img, 0, 1)


if __name__ == '__main__':
    main(render)
