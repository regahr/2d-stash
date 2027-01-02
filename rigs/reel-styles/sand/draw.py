"""Sand on a light table: one sheet of sand thickness over warm glass. python3.11 draw.py --t 2.3 --out still.png"""
import math, os
import numpy as np
from engine import *
from coffee import coffee_shapes
from story import state, drops, mouth_of_cup, cup_at, DESK_Y, EDGE

EDGE_N = None; FINE = None; CRUMB = None


def fields():
    global EDGE_N, FINE, CRUMB
    if EDGE_N is None:
        EDGE_N = (noise(9, 3) - .5) * 14 + (noise(3, 4) - .5) * 9
        FINE = np.random.default_rng(7).random((H, W)).astype(np.float32)
        CRUMB = noise(2, 8)


def pile(T, poly, v, soft=9, rag=1.0, var=0.0, seed=20, bank=0.0):
    """lay sand of thickness v inside an outline, with a ragged edge; bank = extra sand pushed up along the rim"""
    f = F(poly, 26); S = f.s
    d = f.d + EDGE_N[S] * rag
    a = np.clip(.5 - d / soft, 0, 1)
    val = v
    if var: val = v + (noise(46, seed)[S] - .5) * var
    if bank: val = val + bank * np.exp(-((d + 9) / 8.0) ** 2)
    T[S] += (val - T[S]) * a


def wipe(T, poly, to=.04, soft=3, bank=.22, rag=.35):
    """a finger or a nail draws a clear line: glass shows, sand heaps up beside it"""
    f = F(poly, 30); S = f.s
    d = f.d + EDGE_N[S] * rag
    if bank: T[S] += bank * np.exp(-((d - 7) / 5.0) ** 2) * np.clip(T[S] * 1.6, 0, 1)
    a = np.clip(.5 - d / soft, 0, 1)
    T[S] += (to - T[S]) * a


def line(T, pts, r0, r1=None, **kw): wipe(T, stroke(pts, r0, r1), **kw)
def dark(T, poly, v=1.25, soft=3): pile(T, poly, v, soft, .25)
def dline(T, pts, r0, r1=None, v=1.2): dark(T, stroke(pts, r0, r1), v)


def glass(T):
    T[:] = .13 + (noise(260, 1) - .5) * .16 + (noise(40, 2) - .5) * .07
    # the wall: wide finger sweeps through a thin veil
    for i, (y, a) in enumerate(((170, 60), (330, -40), (520, 50), (1000, -50))):
        pts = [(-60, y + a), (260, y - a * .4), (560, y + a * .3), (860, y - a), (1150, y + a * .5)]
        T_ = stroke(pts, 46, 38); f = F(T_, 20); k = f.a(60)
        T[f.s] += (.045 - T[f.s]) * k * .75
        for off in (-52, 52): line(T, [(x, yy + off) for x, yy in pts], 5, 2, bank=.07)


def window(T):
    frame = spline([(650, 690, 1), (650, 380), (700, 278), (820, 236), (940, 278), (988, 380), (988, 690, 1)])
    pile(T, frame, .68, var=.2, bank=.12)
    wipe(T, spline([(680, 652, 1), (680, 392), (722, 304), (820, 270), (918, 304), (958, 392), (958, 652, 1)]), .02, 8, bank=.18)
    dline(T, [(819, 272), (821, 460), (819, 652)], 9, v=.95); dline(T, [(680, 456), (820, 462), (958, 454)], 9, v=.95)
    dark(T, ell(896, 380, 30, 30), .42, 14)
    dline(T, [(622, 702), (820, 708), (1014, 700)], 13, 10, v=.9)


def man(T, s):
    """one round head on a round hill: what fingers can make"""
    b = s['bob']; k = s['shock']
    body = spline([(324, 806+b), (470, 850+b), (566, 990), (590, 1250, 1), (58, 1250, 1), (82, 990), (178, 850+b)])
    pile(T, body, .80, 12, 1.1, var=.26, seed=21, bank=.14)
    wipe(T, stroke([(246, 838+b), (276, 884+b), (324, 902+b), (372, 884+b), (402, 838+b)], 13), .08, 6, bank=.14)
    hx, hy = 324 + 12 * s['hturn'], 652 + b * .5 - 14 * k
    rot = 2 * k + 5 * s['hturn']; tx, ty = 22 * s['hturn'], 16 * (s['hdown'] - .55)
    M = lambda p, dx=0, dy=0: move(move(p, dx, dy), hx, hy, rot)
    F_ = lambda p: M(p, tx, ty)
    pts = lambda l: [tuple(q) for q in F_(l)]
    for sd in (-1, 1): pile(T, M(ell(sd * 154, 12, 30, 36)), .44, 9, bank=.18)
    pile(T, M(ell(0, -4, 156, 176)), .31, 9, .8, var=.06, bank=.18)
    lx, ly = s['lx'] * 15, s['ly'] * 13
    for sd in (-1, 1):
        x = sd * 62; ry = 22 + 17 * k
        wipe(T, F_(ell(x, -2, 36 + 5 * k, ry)), .01, 4, bank=.2, rag=.35)
        dark(T, F_(ell(x + lx, -2 + ly * .6, 15 - 2 * k, min(ry - 4, 16 - 2 * k))), 1.25, 3)
        # brows: one thick dab each, high and wide apart when startled
        dline(T, pts([(sd * (24 + 14 * k), -42 - 38 * k), (sd * (62 + 12 * k), -56 - 46 * k), (sd * (100 + 8 * k), -42 - 34 * k)]), 10, 6)
    wipe(T, F_(stroke([(2, 8), (-8, 52), (14, 60)], 7, 6)), .1, 5, bank=.1)
    if k < .2:
        wipe(T, F_(stroke([(-34, 106), (0, 120), (34, 106)], 10)), .02, 4, bank=.18)
    else:
        rx, ry = 20 + 14 * k, 10 + 34 * k
        wipe(T, F_(ell(0, 122, rx + 6, ry + 6)), .01, 4, bank=.22)
        dark(T, F_(ell(0, 124, rx * .62, ry * .66)), 1.15, 6)
    hair = M(spline([(-156, -30, 1), (-170, -126), (-112, -200), (0, -226), (112, -204), (170, -128), (156, -32, 1), (116, -120), (40, -142), (-40, -134), (-116, -116)]))
    pile(T, hair, 1.22, 9, 1.2, bank=.1)


def hairline(T, s):
    b = s['bob']; k = s['shock']
    hx, hy = 324 + 12 * s['hturn'], 652 + b * .5 - 14 * k
    M = lambda p: move(p, hx, hy, 2 * k + 5 * s['hturn'])
    for i in range(4):
        x = -84 + i * 52
        line(T, [tuple(q) for q in M([(x - 16, -160), (x + 8, -190), (x + 46, -202)])], 5, 1.5, to=.45, bank=0)


def laptop(T):
    lid = spline([(58, 978, 1), (88, 954), (438, 954), (466, 978, 1), (492, 1228, 1), (92, 1228, 1)])
    wipe(T, stroke([(54, 1230), (52, 968), (84, 942), (262, 940), (442, 942), (474, 968), (500, 1230)], 12), .03, 5, bank=.15)
    pile(T, lid, .50, var=.16, seed=25)
    for i in range(3): line(T, [(108 + i * 30, 1190), (150 + i * 44, 1080), (206 + i * 52, 990)], 13 - i * 3, 3, to=.2, soft=14, bank=0)
    wipe(T, ell(274, 1092, 30, 30), .05, 4, bank=.4)
    dline(T, [(74, 1232), (290, 1236), (500, 1232)], 12, 12, v=1.05)


def desk(T):
    pile(T, box(-60, 1240, EDGE + 60, 66), .92, var=.22, seed=26, bank=.14)
    line(T, [(-20, 1250), (300, 1254), (600, 1247), (EDGE - 10, 1251)], 5, 3)
    for y, x0, x1 in ((1280, 40, 360), (1292, 420, 820)): line(T, [(x0, y), ((x0+x1)/2, y - 7), (x1, y + 2)], 3.5, 1, to=.3, bank=.1)
    for x, w in ((64, 46), (EDGE - 92, 46)):
        pile(T, spline([(x, 1290, 1), (x + w, 1290, 1), (x + w - 8, 1800), (x + 10, 1806)]), .86, var=.3, seed=27, bank=.1)
        line(T, [(x + w * .5, 1330), (x + w * .45, 1740)], 4, 1, to=.25, bank=0)
    # the floor: sand brushed into waves
    for i in range(5):
        y = 1790 + i * 36
        pts = [(-40, y + 10), (260, y - 22), (540, y + 14), (820, y - 20), (1120, y + 8)]
        dark(T, stroke(pts, 13, 13), .72 - i * .04, 22)
        line(T, [(x, yy - 18) for x, yy in pts], 5, 5, bank=.1)


def cat(T, s):
    """a round head, a round body and a fat tail"""
    tail = [(552, 1200), (462, 1228), (398, 1190), (394, 1118), (442, 1084)]
    wipe(T, stroke(tail, 44, 34), .05, 7); pile(T, stroke(tail, 31, 24), 1.02, 10, 1.2, var=.18, seed=30)
    body = spline([(592, 936), (668, 1008), (704, 1124), (686, 1228), (596, 1246), (500, 1228), (478, 1130), (522, 1014)])
    wipe(T, move(body, 0, 0, 0, (590, 1100), 1.08, 1.05), .05, 9, bank=.2)
    pile(T, body, 1.02, 10, 1.1, var=.2, seed=31)
    pile(T, ell(608, 1062, 40, 78), .30, 30, 1.6)
    px, py = s['px'], s['py']; mx, my = (640 + px) / 2, (1050 + py) / 2 + 24
    arm = [(624, 1018), (650, 1068), (mx + 4, my + 4), (px - 8, py + 2)]
    wipe(T, stroke(arm[1:], 37, 30), .06, 7); wipe(T, ell(px, py, 44, 37), .05, 7)
    pile(T, stroke(arm, 40, 23), 1.0, 9, var=.14, seed=32); pile(T, ell(px, py, 33, 27), .92, 9, bank=.15)
    pile(T, ell(626, 1228, 38, 20), .8, 9, bank=.2)
    hx, hy = 598 + 8 * s['turn'], 884; rot = 6 * s['turn'] + 1
    M = lambda p, dx=0: move(move(p, dx, 0), hx, hy, rot)
    tx = 18 * s['turn']; P = lambda l: [tuple(q) for q in M(l, tx)]
    ears = [M(spline([(sd * 128, -10), (sd * 116, -148, 1), (sd * 34, -90)])) for sd in (-1, 1)]
    head = M(ell(0, 2, 134, 108))
    for p in ears + [head]: wipe(T, move(p, 0, 0, 0, (hx, hy), 1.07, 1.07), .06, 9, bank=.12)
    for p in ears: pile(T, p, 1.0, 9, 1.0, var=.1, seed=34)
    pile(T, head, .88, 9, 1.0, var=.14, seed=33)
    for sd in (-1, 1): wipe(T, M(spline([(sd * 100, -70), (sd * 104, -118, 1), (sd * 64, -86)])), .2, 7, bank=0)
    pile(T, M(ell(0, 52, 62, 38), tx), .16, 22, 1.2)
    lid = s['lid']
    for sd in (-1, 1):
        x = sd * 54
        if lid > .93:
            wipe(T, M(stroke([(x - 32, -20), (x, -2), (x + 32, -20)], 9), tx), .02, 4, bank=.15); continue
        cut = -42 + 54 * lid
        wipe(T, M(spline([(x - 36, max(cut, -12), 1), (x - 14, cut), (x + 14, cut), (x + 36, max(cut, -12), 1), (x + 24, 12), (x, 20), (x - 24, 12)]), tx), .01, 4, bank=.14, rag=.25)
        dark(T, M(ell(x - 8, (cut + 14) / 2, 10, max(3, (12 - cut) / 2)), tx))
    dark(T, M(spline([(-18, 30), (18, 30), (0, 50, 1)]), tx))
    m = s['pleased']
    dline(T, P([(-36 - 5 * m, 70 - 14 * m), (-17, 72), (0, 54), (17, 72), (36 + 5 * m, 70 - 14 * m)]), 5, 5)


def stripes(T, s):
    for q in (((398, 1164), (440, 1176)), ((384, 1120), (428, 1126))): line(T, q, 7, 3, to=.3, bank=0)
    for q in (((486, 1112), (530, 1124), (554, 1150)), ((482, 1170), (520, 1168), (540, 1188)), ((696, 1108), (668, 1120), (656, 1144))):
        line(T, q, 10, 2, to=.16, bank=.1)
    line(T, [(522, 1232), (506, 1176), (538, 1132), (594, 1150)], 7, 3)
    line(T, [(628, 1214), (628, 1242)], 3)
    hx, hy = 598 + 8 * s['turn'], 884; rot = 6 * s['turn'] + 1
    M = lambda p: move(p, hx + 18 * s['turn'], hy, rot)
    P = lambda l: [tuple(q) for q in M(l)]
    for q in (((0, -96), (0, -60)), ((-36, -88), (-24, -62)), ((36, -88), (24, -62))): line(T, P(q), 8, 2, to=.14, bank=.06)
    for sd in (-1, 1):
        for i in range(2):
            line(T, P([(sd * 52, 50 + i * 18), (sd * 110, 40 + i * 24), (sd * 172, 48 + i * 34)]), 4, 1.5, bank=.05, rag=.1)
            dline(T, P([(sd * 136, 42 + i * 28), (sd * 178, 49 + i * 35)]), 2, 1.2, v=.65)


def cup(T, s):
    Tm = lambda p: move(p, s['cx'], s['cy'], s['cr'])
    body = Tm(spline([(-72, -82, 1), (72, -82, 1), (63, 66), (44, 86), (-44, 86), (-63, 66)]))
    ring = [(58, -42), (112, -40), (118, 6), (96, 40), (52, 44)]
    wipe(T, move(body, 0, 0, 0, (s['cx'], s['cy']), 1.16, 1.16), .03, 10, bank=.16); wipe(T, Tm(stroke(ring, 25)), .03, 8)
    pile(T, Tm(stroke(ring, 13)), 1.1); pile(T, body, 1.18, 5, .5)
    pile(T, Tm(spline([(-55, -62, 1), (55, -62, 1), (47, 55), (32, 68), (-32, 68), (-47, 55)])), .34, 10, .5, var=.1, seed=35)
    dline(T, [tuple(q) for q in Tm([(-56, -20), (0, -8), (56, -20)])], 10, 10, v=1.0)
    wipe(T, Tm(ell(0, -82, 74, 22)), .02, 3, bank=0)
    dark(T, Tm(ell(0, -81, 56, 11)))


def grains(T, x, y, n, sx, sy, seed, size=(1.2, 3.6), v=1.2):
    rng = np.random.default_rng(seed)
    for _ in range(n):
        gx = x + rng.standard_normal() * sx; gy = y + rng.standard_normal() * sy; r = rng.uniform(*size) ** 1.15
        if 30 < gx < W - 30 and 30 < gy < H - 30:
            f = F(ell(gx, gy, r, r, n=8), 2); T[f.s] += (v - T[f.s]) * f.a(1.6) * .92


def splash_at(s):
    """the thrown coffee, lifted clear of the cup so lit glass shows between them"""
    d = splash_outline(s, mouth_of_cup)
    if d is None: return None, 0, 0
    mx, my = mouth_of_cup(s); g = min(1, s['spill'] / .11)
    return move(d, -30 * g, -66 * g, 0, (mx, my), .86, .86), mx - 100 * g, my - 150 * g


def coffee(T, s):
    """dense sand in the mouth of the cup, soft grainy edge, drops as small clumps"""
    blob, out = coffee_shapes(s)
    if blob is not None:
        c = (float(blob[:, 0].mean()), float(blob[:, 1].mean()))
        wipe(T, move(blob, 0, 0, 0, c, 1.14, 1.14), .05, 12, bank=0)
        pile(T, blob, 1.3, 15, 1.9, var=.25, seed=36)
    for i, p in enumerate(out):
        x, y = float(p[:, 0].mean()), float(p[:, 1].mean())
        pile(T, p, 1.25, 12, 1.8)
        grains(T, x, y, 12, 13, 13, 50 + i, (1, 2.4))


def loose(T, t, s):
    """grains shaken off whatever moves"""
    p = state(max(0, t - .12))
    for key, xk, yk, off, seed in (('paw', 'px', 'py', 38, 61), ('cup', 'cx', 'cy', 120, 62)):
        v = math.hypot(s[xk] - p[xk], s[yk] - p[yk])
        if v > 2:
            k = min(1, v / 60)
            grains(T, (s[xk] + p[xk]) / 2 - 20, (s[yk] + p[yk]) / 2 + off, int(20 + 110 * k), 18 + v * .3, 12 + v * .2, seed, (1, 3.0))
    if t > 1.0:
        grains(T, EDGE + 2, DESK_Y + 70, int(min(1, (t - 1) / 1.4) * 60), 10, 70, 63, (1, 2.8))
    grains(T, 300, 1326, 110, 240, 12, 64, (1, 2.8)); grains(T, 520, 760, 70, 330, 260, 65, (.8, 2.2), .9)


# the making steps, in order: add a step here and test for its name in sheet() or colour()
STEPS = ['light', 'veil', 'pile', 'wipe', 'comb', 'scatter', 'melt', 'grain']
KEY = 10        # poses a second; each one melts into the next


def sheet(tq, on):
    """how thick the sand lies at one pose"""
    fields()
    T = np.zeros((H, W), np.float32); s = state(tq)
    if 'veil' in on: glass(T)
    if 'pile' not in on: return T
    wipes = 'wipe' in on
    g_wipe, g_line = globals()['wipe'], globals()['line']
    if not wipes:
        globals()['wipe'] = lambda *a, **k: None; globals()['line'] = lambda *a, **k: None
        g_dark, g_dline = globals()['dark'], globals()['dline']
        globals()['dark'] = lambda *a, **k: None; globals()['dline'] = lambda *a, **k: None
    try:
        window(T); man(T, s); desk(T); laptop(T); cat(T, s)
    finally:
        if not wipes:
            globals().update(wipe=g_wipe, line=g_line, dark=g_dark, dline=g_dline)
    if 'comb' in on: hairline(T, s); stripes(T, s)
    if 'scatter' in on: loose(T, tq, s)
    return T


def cup_live(T, t, on):
    """the cup and its coffee at the exact moment; as it falls, one faint cup a moment earlier"""
    wipes = 'wipe' in on
    keep = {n: globals()[n] for n in ('wipe', 'line', 'dark', 'dline')}
    if not wipes:
        for n in keep: globals()[n] = lambda *a, **k: None
    try:
        s = state(t)
        if t > 2.36 and 'melt' in on:
            early = T.copy(); cup(early, state(t - .1))
            T += (early - T) * .3
        cup(T, s)
        if 'scatter' in on: coffee(T, s)
    finally:
        globals().update(keep)


def melted(t, on, cache=None):
    """the pose at t: one sand picture pushed into the next, with grains left behind"""
    def pose(k):
        if cache:
            p = os.path.join(cache, f'T{k:02d}.npy')
            if os.path.exists(p): return np.load(p).astype(np.float32)
        T = sheet(k / KEY, on)
        if cache: np.save(p, T.astype(np.float16))
        return T
    k = int(math.floor(t * KEY + 1e-6)); a = max(0, t * KEY - k)
    a = a * a * (3 - 2 * a)
    T = pose(k)
    if a > .01: T = T + (pose(k + 1) - T) * a
    if 'melt' in on and k >= 1:   # where sand was a moment ago, some of it stays behind
        gone = np.clip((pose(k - 1) - T - .25) * 1.4, 0, 1)
        keep = (CRUMB > .42 + .3 * a) & (FINE > .35)
        T = np.where((gone > .15) & keep, T + gone * (1 - a * .5) * .8, T)
    return T


def render(t, step=None, cache=None):
    on = set(STEPS[:step or len(STEPS)])
    fields()
    T = melted(t, on, cache)
    if 'pile' in on: cup_live(T, t, on)
    rough = 'grain' in on
    if rough:
        g = np.clip(T * 2.2, .12, 1) * np.clip((1.45 - T) * 1.6, .1, 1)
        e = np.clip(T + ((FINE - .5) * .42 + (CRUMB - .5) * .42) * g, 0, 1.4)
        e = np.where(FINE > .985 - .05 * np.clip(T, 0, 1), np.maximum(e, e + .35), e)
    else:
        e = np.clip(T, 0, 1.4)
    stops = [0, .07, .18, .36, .56, .78, 1.0, 1.4]
    cols = np.array([(255, 236, 170), (254, 216, 128), (244, 180, 78), (206, 124, 40), (146, 74, 26), (92, 42, 17), (52, 23, 11), (28, 12, 7)], np.float32) / 255
    img = np.stack([np.interp(e, stops, cols[:, i]) for i in range(3)], -1).astype(np.float32)
    rim = np.minimum.reduce([XX, W - 1 - XX, YY, H - 1 - YY])
    if rough:   # the lamp under the glass: hot in the middle, dim to the corners
        r = np.hypot((XX - 500) / 700, (YY - 860) / 1060)
        img *= np.clip(1.12 - .55 * r ** 2.2, 0, 1.12)[..., None] ** np.array([.7, 1.0, 1.5], np.float32)
        img += (np.exp(-r ** 2 * 3) * .09 * np.clip(1 - e * 1.5, 0, 1))[..., None]
    m = np.clip(26 - rim, 0, 1)[..., None]
    wood = np.array([.16, .075, .04], np.float32) * (.8 + .4 * noise(5, 70))[..., None]
    img = img * (1 - m) + wood * m
    img += (np.exp(-((rim - 30) / 5.0) ** 2) * .16)[..., None] * np.array([1, .8, .4], np.float32)
    return np.clip(img, 0, 1)


if __name__ == '__main__':
    main(render, {7: [('a', 2.2), ('b', 2.25), ('c', 2.3)]})
