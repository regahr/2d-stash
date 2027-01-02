"""Pixel art, drawn at 180x320 with a fixed palette and enlarged 6 times with hard pixels, 12 pictures a second.
python3 draw.py --t 2.3 --out still.png [--step 1..4]  |  python3 draw.py --video sample.mp4"""
import argparse, math, subprocess
from story import state, drops, mouth_of_cup

W, H = 180, 320
PAL = dict(ink='241a2e', wall='6fa8a0', wall2='5b918f', wall3='86bdb0', under='3f6670', under2='345562', floor='8a5440', floor2='6d4035',
           cream='fff1d0', sky1='8fd3f0', sky2='b8e8f4', sky3='e4f6ee', leaf='4f9a58', leaf2='2f6b48', pot='c96a44',
           wood='c98a4b', wood2='a4683a', wood3='7a4730', skin='f4bd8c', skin2='d8916a', blush='ea7a66', hair='3a2440', hair2='5f3a5e',
           blue='4774d0', blue2='324f9e', blue3='6e9be8', cat='f39a34', cat2='cf6f20', cat3='ffbe5c', belly='ffe9c4', eye='d8ee6a',
           pink='e9607a', metal='b9bfd2', metal2='8b90ac', metal3='dde2ee', teal='2fbdb4', teal2='1f8288', teal3='7fe0cf',
           coffee='5a2f1e', coffee2='8a4a2a', white='ffffff', paper='efe6d4', grid='d8ccb4', grey='8d8794')
NAMES = list(PAL); RGB = [bytes.fromhex(PAL[n]) for n in NAMES]; I = {n: i for i, n in enumerate(NAMES)}
STEP = 4


class Canvas:
    def __init__(s, c): s.b = bytearray([I[c]]) * (W * H)
    def put(s, x, y, c):
        if 0 <= x < W and 0 <= y < H: s.b[y * W + x] = I[c]
    def paint(s, pts, c, outline=None):
        if outline:
            for x, y in pts:
                for q in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                    if q not in pts: s.put(*q, outline)
        for x, y in pts: s.put(x, y, c)
    def dots(s, pts, c, every=2):
        for x, y in pts:
            if (x + y) % 2 == 0 and (every == 2 or x % 2 == 0): s.put(x, y, c)


def rect(x, y, w, h): return {(i, j) for i in range(x, x + w) for j in range(y, y + h)}
def ell(cx, cy, rx, ry):
    return {(x, y) for x in range(int(cx - rx) - 1, int(cx + rx) + 2) for y in range(int(cy - ry) - 1, int(cy + ry) + 2)
            if ((x + .5 - cx) / rx) ** 2 + ((y + .5 - cy) / ry) ** 2 <= 1}
def poly(*p):
    out = set(); ys = [q[1] for q in p]
    for y in range(int(min(ys)), int(max(ys)) + 1):
        xs = []
        for (ax, ay), (bx, by) in zip(p, p[1:] + p[:1]):
            if (ay <= y + .5 < by) or (by <= y + .5 < ay): xs.append(ax + (y + .5 - ay) / (by - ay) * (bx - ax))
        xs.sort()
        for a, b in zip(xs[::2], xs[1::2]):
            out.update((x, y) for x in range(math.floor(a + .5), math.floor(b + .5)))
    return out
def curve(pts, r0, r1, n=60):
    """a soft limb: discs along a quadratic curve"""
    out = set(); (ax, ay), (bx, by), (cx, cy) = pts
    for i in range(n + 1):
        u = i / n; v = 1 - u; r = r0 + (r1 - r0) * u
        out |= ell(v * v * ax + 2 * v * u * bx + u * u * cx, v * v * ay + 2 * v * u * by + u * u * cy, r, r)
    return out
def shift(pts, dx, dy): return {(x + dx, y + dy) for x, y in pts}


def room(c):
    if STEP == 1:
        for y in range(H):
            for x in range(W):
                if x % 10 == 0 or y % 10 == 0: c.put(x, y, 'grid')
        return
    light = STEP >= 3
    if STEP >= 3:
        c.dots(rect(0, 0, W, 20), 'wall2'); c.paint(rect(0, 0, W, 9), 'wall2'); c.dots(rect(0, 180, W, 26), 'wall2')
        for x in range(6, W, 24): c.paint(rect(x, 24, 1, 150), 'wall2')
    if light:                                                   # daylight falling from the window
        beam = poly((110, 108), (162, 108), (112, 206), (34, 206))
        c.dots(beam, 'wall3'); c.dots(poly((116, 112), (150, 112), (98, 204), (62, 204)), 'wall3')
    # window
    c.paint(rect(106, 40, 58, 74), 'cream', 'ink')
    c.paint(rect(110, 44, 50, 66), 'sky1')
    if STEP >= 3:
        c.paint(rect(110, 70, 50, 20), 'sky2'); c.dots(rect(110, 64, 50, 8), 'sky2'); c.paint(rect(110, 90, 50, 20), 'sky3'); c.dots(rect(110, 84, 50, 8), 'sky3')
        c.paint((ell(122, 60, 8, 5) | ell(130, 57, 7, 6) | ell(138, 61, 9, 4)) & rect(110, 44, 50, 66), 'white')
        c.paint(rect(150, 50, 6, 6) - {(150, 50), (155, 50), (150, 55), (155, 55)}, 'cat3')
        c.paint((ell(118, 112, 24, 15) | ell(154, 114, 22, 20)) & rect(110, 44, 50, 66), 'leaf')
        c.dots((ell(154, 116, 20, 16)) & rect(110, 44, 50, 66), 'leaf2')
    c.paint(rect(134, 44, 2, 66), 'cream'); c.paint(rect(110, 76, 50, 2), 'cream')
    c.paint(rect(102, 114, 66, 4), 'cream', 'ink'); c.dots(rect(104, 119, 66, 3), 'ink')
    # shelf with a plant and books
    c.paint(rect(8, 62, 42, 3), 'wood2', 'ink')
    c.paint(poly((13, 52), (25, 52), (23, 62), (15, 62)), 'pot', 'ink')
    for lx, ly, rx, ry in ((15, 46, 4, 6), (23, 44, 4, 7), (19, 40, 3, 7), (27, 50, 5, 3), (11, 50, 4, 3)):
        c.paint(ell(lx, ly, rx, ry), 'leaf', 'leaf2')
    for x, h, col in ((32, 17, 'blue2'), (36, 21, 'pink'), (40, 15, 'cat3'), (44, 18, 'teal2')):
        c.paint(rect(x, 62 - h, 3, h), col, 'ink')
    # under the desk and floor
    c.paint(rect(0, 206, W, 92), 'under')
    if STEP >= 3:
        c.paint(rect(0, 219, W, 6), 'under2'); c.dots(rect(0, 225, W, 10), 'under2'); c.dots(rect(0, 276, W, 16), 'under2')
    c.paint(rect(0, 292, W, 3), 'wood3', 'ink')
    c.paint(rect(0, 296, W, 24), 'floor')
    if STEP >= 3:
        for y, o in ((302, 20), (311, 60)):
            c.paint(rect(0, y, W, 1), 'floor2')
            for x in range(o, W, 72): c.paint(rect(x, y - 6, 1, 6), 'floor2')
        c.dots(rect(0, 296, W, 5), 'floor2')
    if light: c.dots(poly((20, 296), (96, 296), (80, 320), (0, 320)), 'wood', 4)


def person(c, s, t):
    b = int(round(s['bob'] / 4)) if t < 2.1 else 0
    k = s['shock']; end = t > 3.25
    torso = poly((40, 128 + b), (68, 128 + b), (80, 136 + b), (84, 152), (85, 207), (23, 207), (24, 152), (28, 136 + b))
    c.paint(torso, 'blue', 'ink')
    if STEP >= 3:
        c.paint(torso & poly((20, 120), (38, 120), (34, 207), (20, 207)), 'blue2'); c.dots(torso & rect(38, 140, 5, 66), 'blue2')
        c.dots(torso & rect(72, 134, 14, 24), 'blue3')
    c.paint(rect(49, 120 + b, 11, 10), 'skin2', 'ink')
    c.paint(ell(54, 130 + b, 12, 5) & rect(30, 128 + b, 50, 12), 'blue3', 'ink')          # collar of the knit
    hx = int(round(4 * s['hturn'])); hy = int(round(5 * (s['hdown'] - .55))) + b - int(round(3 * k))
    head = shift(poly((38, 88), (46, 83), (64, 83), (72, 88), (74, 100), (73, 114), (67, 123), (60, 127), (49, 127), (42, 123), (36, 114), (35, 100)), hx, hy)
    for ex in (34, 75): c.paint(ell(ex + hx, 108 + hy, 4, 5), 'skin', 'ink')
    c.paint(head, 'skin', 'ink')
    if STEP >= 3: c.paint(head & shift(rect(30, 80, 11, 50), hx, hy), 'skin2'); c.dots(head & shift(rect(41, 80, 3, 50), hx, hy), 'skin2')
    hair = shift(poly((33, 106), (30, 92), (34, 82), (42, 76), (50, 77), (56, 72), (60, 76), (70, 75), (77, 83), (79, 94), (76, 106), (72, 103), (71, 93), (66, 90), (60, 94),
                      (58, 89), (50, 95), (49, 90), (42, 94), (38, 93), (36, 104)), hx, hy)
    c.paint(hair, 'hair', 'ink')
    if STEP >= 3:
        for x, y in ((40, 82), (41, 81), (42, 80), (43, 80), (44, 80), (57, 77), (58, 78), (62, 79), (63, 79), (64, 79), (65, 80), (66, 81)): c.put(x + hx, y + hy, 'hair2')
    if STEP < 4: return
    fx, fy = hx + int(round(2 * s['hturn'])), hy + int(round(2 * (s['hdown'] - .55)))
    ux, uy = int(round(2.6 * s['lx'])), int(round(2.6 * s['ly']))
    for ex in (45, 63):
        x0, y0 = ex - 5 + fx, 100 + fy - int(round(k))
        h = 9 + int(round(2 * k))
        eye = rect(x0, y0, 10, h) - {(x0, y0), (x0 + 9, y0), (x0, y0 + h - 1), (x0 + 9, y0 + h - 1)}
        c.paint(eye, 'white', 'ink')
        pw = 4 if k < .5 or end else 3
        pup = rect(x0 + 5 - pw // 2 + ux, y0 + h // 2 - 2 + uy, pw, 4 if pw == 4 else 3)
        c.paint(pup & eye, 'ink')
        c.put(x0 + 5 - pw // 2 + ux + 1, y0 + h // 2 - 2 + uy, 'white')
        if end:                                       # flat, unimpressed lids
            c.paint(eye & rect(x0, y0, 10, 4), 'skin2'); c.paint(rect(x0, y0 + 4, 10, 1), 'ink')
        elif t < 2.15:
            c.paint(eye & rect(x0, y0, 10, 2), 'skin2'); c.paint(rect(x0, y0 + 2, 10, 1), 'ink')
    up = 0 if end else int(round(4 * k))
    for x0, d in ((40, -1), (58, 1)):
        y = 96 + fy - up
        if end: c.paint(rect(x0 + fx, y + 1, 11, 2), 'ink')
        else:
            tilt = 1 if up else 0
            c.paint(rect(x0 + fx, y + (tilt if d < 0 else 0), 6, 2) | rect(x0 + 5 + fx, y + (tilt if d > 0 else 0), 6, 2), 'ink')
    for p in ((54, 111), (54, 112), (53, 113), (52, 113)): c.put(p[0] + fx, p[1] + fy, 'skin2')
    for x in (39, 68): c.dots(rect(x + fx, 111 + fy, 6, 3), 'blush')
    mx, my = 54 + fx, 119 + fy
    if end: c.paint(rect(mx - 5, my, 8, 2) | rect(mx + 3, my - 1, 2, 2), 'ink')
    elif k > .2:
        m = ell(mx, my + 1, 2.5 + 1.5 * k, 1 + 4 * k)
        c.paint(m, 'coffee', 'ink')
        if k > .6: c.paint(m & rect(mx - 4, my + 3, 8, 6), 'pink')
    else: c.paint(rect(mx - 3, my, 6, 1), 'ink')


def laptop(c):
    lid = poly((12, 160), (73, 160), (77, 204), (16, 204))
    c.paint(lid, 'metal', 'ink')
    if STEP >= 3:
        c.paint(lid & rect(0, 160, W, 2), 'metal3'); c.paint(lid & poly((12, 160), (26, 160), (30, 204), (16, 204)), 'metal2')
        c.dots(lid & poly((44, 160), (62, 160), (44, 204), (28, 204)), 'metal3', 4)
        c.paint(ell(45, 181, 4, 4), 'metal3', 'metal2')
    c.paint(rect(14, 204, 68, 3), 'metal3', 'ink')


def desk(c):
    for x in (10, 130):
        c.paint(rect(x, 218, 7, 78), 'wood2', 'ink')
        if STEP >= 3: c.paint(rect(x + 5, 219, 2, 77), 'wood3')
    c.paint(rect(0, 207, 146, 5), 'wood', 'ink'); c.paint(rect(0, 212, 146, 8), 'wood2', 'ink')
    if STEP >= 3:
        c.paint(rect(0, 207, 146, 1), 'cream')
        for x, y, w in ((6, 214, 18), (40, 217, 10), (88, 215, 24), (124, 217, 12)): c.paint(rect(x, y, w, 1), 'wood3')
    if STEP >= 3: c.dots(rect(14, 207, 62, 2), 'wood3'); c.dots(rect(78, 207, 36, 3), 'wood3')


def cat_body(c, s):
    tail = curve([(90, 201), (68, 207), (76, 184)], 4.5, 3)
    c.paint(tail, 'cat', 'ink')
    if STEP >= 3:
        c.paint(tail & ell(74, 177, 6, 6), 'cat2'); c.paint(tail & (rect(70, 188, 14, 3) | rect(70, 196, 14, 3)), 'cat2')
    body = ell(99, 190, 18, 17) | ell(99, 176, 13, 17)
    body &= rect(0, 0, W, 207)
    c.paint(body, 'cat', 'ink')
    if STEP >= 3:
        c.paint(body & ell(98, 185, 9, 18), 'belly')
        c.paint(body & (rect(80, 182, 9, 2) | rect(80, 189, 10, 2) | rect(81, 196, 8, 2) | rect(111, 190, 9, 2) | rect(110, 196, 9, 2)), 'cat2')
        c.dots(body & rect(111, 158, 10, 48), 'cat2'); c.dots(body & ell(91, 170, 6, 8), 'cat3')
    for fx in (92, 105):
        if fx == 105 and s['px'] > 678: continue
        foot = ell(fx, 203, 5.5, 4) & rect(0, 0, W, 207)
        if fx == 105: c.paint(curve([(108, 180), (106, 192), (105, 202)], 4.5, 4), 'cat', 'ink')
        c.paint(foot, 'belly', 'ink'); c.paint(rect(fx - 1, 204, 1, 3) | rect(fx + 2, 204, 1, 3), 'ink')
    if s['px'] <= 678: return
    c.paint(ell(105, 203, 5, 3.5) & rect(0, 0, W, 207), 'cat2', 'ink')


def paw(c, s):
    px, py = s['px'] / 6, s['py'] / 6 + 1
    if s['px'] <= 678: return
    sh = (107, 177)
    mid = ((sh[0] + px) / 2 + 1, (sh[1] + py) / 2 + 4)
    leg = curve([sh, mid, (px - 3, py)], 6, 4.2)
    paw_ = ell(px, py, 5.5, 4.6)
    c.paint(leg | paw_, 'cat', 'ink')
    c.paint(ell(107, 179, 5, 6), 'cat')                       # the leg grows out of the shoulder
    if STEP >= 3:
        for u in (.55, .75):
            x = (1 - u) ** 2 * sh[0] + 2 * (1 - u) * u * mid[0] + u * u * (px - 3); y = (1 - u) ** 2 * sh[1] + 2 * (1 - u) * u * mid[1] + u * u * py
            c.paint(rect(int(x), int(y) - 4, 2, 4) & leg, 'cat2')
        c.paint(paw_ & rect(int(px), 0, 20, H), 'belly')
        for dy in (-2, 1): c.paint(rect(int(px) + 3, int(py) + dy, 3, 1), 'ink')


def cat_head(c, s, t):
    tu = s['turn']
    cx, cy = 99 + int(round(2.6 * tu)), 147 + (1 if tu < -.6 else 0)
    ears = []
    for sd in (-1, 1):
        e = poly((cx + sd * 18, cy - 2), (cx + sd * 16, cy - 22), (cx + sd * 3, cy - 12))
        ears.append(e); c.paint(e, 'cat', 'ink')
        if STEP >= 3: c.paint(poly((cx + sd * 15, cy - 7), (cx + sd * 14, cy - 17), (cx + sd * 7, cy - 11)), 'pink')
    head = ell(cx, cy, 18, 14.5) | ell(cx, cy + 4, 21, 10)
    c.paint(head, 'cat', 'ink')
    if STEP < 4: return
    c.paint(head & (rect(cx - 1, cy - 16, 2, 8) | rect(cx - 7, cy - 15, 2, 6) | rect(cx + 5, cy - 15, 2, 6)
                    | rect(cx - 22, cy + 2, 6, 2) | rect(cx + 16, cy + 2, 6, 2) | rect(cx - 21, cy + 6, 5, 2) | rect(cx + 16, cy + 6, 5, 2)), 'cat2')
    c.dots(head & ell(cx + 16, cy + 5, 8, 12), 'cat2'); c.dots(head & ell(cx - 8, cy - 8, 7, 4), 'cat3')
    f = int(round(4.4 * tu))
    c.paint(ell(cx + f, cy + 8, 9.5, 6) & head, 'belly')
    lid = s['lid']
    for sd in (-1, 1):
        ex = cx + f + sd * 8
        x0, y0 = ex - 4, cy - 6
        if lid > .9:                                    # happy closed eyes
            for i, dy in enumerate((4, 3, 2, 1, 1, 2, 3, 4)): c.put(x0 + i, y0 + dy, 'ink'); c.put(x0 + i, y0 + dy + 1, 'ink')
            continue
        eye = rect(x0, y0, 8, 9) - {(x0, y0), (x0 + 7, y0), (x0, y0 + 8), (x0 + 7, y0 + 8)}
        c.paint(eye, 'eye', 'ink')
        ux = int(round(2.2 * tu))
        c.paint(rect(ex - 2 + ux, y0 + 2, 3, 6) & eye, 'ink'); c.put(ex - 2 + ux, y0 + 3, 'white')
        cut = int(round(9 * min(.75, lid)))
        if cut: c.paint(eye & rect(x0, y0, 8, cut), 'cat2'); c.paint(rect(x0 - 1, y0 + cut, 10, 1), 'ink')
    n = cx + f
    c.paint(rect(n - 1, cy + 4, 3, 1) | rect(n, cy + 5, 1, 1), 'pink')
    m = s['pleased']
    pts = [(0, 6), (0, 7), (-1, 8), (-2, 8), (-3, 8), (-4, 7), (1, 8), (2, 8), (3, 8), (4, 7)]
    if m > .6: pts += [(-5, 6), (5, 6)]
    for dx, dy in pts: c.put(n + dx, cy + dy, 'ink')
    if m > .5:
        for sd in (-1, 1): c.paint(rect(n + sd * 13 - 2, cy + 5, 4, 2), 'blush')
    for sd in (-1, 1):
        for x in range(14, 27):
            c.put(cx + sd * x + f // 2, cy + 6 - (x - 14) // 6, 'cream'); c.put(cx + sd * x + f // 2, cy + 9 + (x - 14) // 5, 'cream')


def cup(c, s):
    cx, cy = s['cx'] / 6, s['cy'] / 6 + 2.5
    a = math.radians(s['cr']); ca, sa = math.cos(a), math.sin(a)
    def test(fn):
        return {(x, y) for x in range(int(cx) - 22, int(cx) + 23) for y in range(int(cy) - 22, int(cy) + 23)
                for dx, dy in [(x + .5 - cx, y + .5 - cy)] if fn(dx * ca + dy * sa, -dx * sa + dy * ca)}
    handle = test(lambda u, v: u > 7 and 9 < (u - 8) ** 2 + (v - 0) ** 2 <= 49)
    body = test(lambda u, v: abs(u) <= 9 and -11 <= v <= 11 and not (v > 7 and abs(u) > 9 - (v - 7) * .8))
    c.paint(handle, 'teal', 'ink'); c.paint(body, 'teal', 'ink')
    if STEP >= 3:
        c.paint(test(lambda u, v: 4 < u <= 9 and -11 <= v <= 9 and not (v > 7 and u > 9 - (v - 7) * .8)), 'teal2')
        c.paint(test(lambda u, v: -7 <= u < -5 and -8 <= v <= 7), 'teal3')
        c.paint(test(lambda u, v: u * u + (v - 1) ** 2 <= 10), 'cream')
    rim = test(lambda u, v: (u / 9.3) ** 2 + ((v + 11) / 3.3) ** 2 <= 1)
    c.paint(rim, 'cream', 'ink')
    c.paint(test(lambda u, v: (u / 7) ** 2 + ((v + 11) / 1.8) ** 2 <= 1), 'coffee')


def coffee(c, s):
    u = s['spill']
    if u is None: return
    if u <= .3:
        mx, my = mouth_of_cup(s); mx /= 6; my = my / 6 + 2.5
        k = min(1, u / .1); q = max(.35, 1 - 3 * max(0, u - .14))
        st = curve([(mx, my), (mx - 2 * k, my - 24 * k * q), (mx - 17 * k * q, my - 26 * k * q)], 4.2, 1.6, 40)
        st |= ell(mx - 17 * k * q, my - 25 * k * q, 3.5 * q, 3 * q) | curve([(mx, my), (mx + 7 * k, my - 9 * k * q), (mx + 11 * k * q, my - 6 * k * q)], 3, 1.2, 25)
        c.paint(st, 'coffee', 'ink')
        if STEP >= 3: c.paint({p for p in st if (p[0] - 1, p[1] - 1) not in st}, 'coffee2')
    for x, y, sz, ang in drops(s):
        r = max(1.3, sz / 7)
        d = ell(x / 6, y / 6 + 2, r, r * 1.25)
        c.paint(d, 'coffee', 'ink')
        c.put(int(x / 6 - r / 2), int(y / 6 + 2), 'coffee2')


def picture(t):
    t = math.floor(t * 12 + 1e-6) / 12                 # 12 pictures a second
    s = state(t)
    c = Canvas('paper' if STEP == 1 else 'wall')
    room(c); person(c, s, t); laptop(c); desk(c); cat_body(c, s); cat_head(c, s, t); paw(c, s); cup(c, s); coffee(c, s)
    if STEP >= 4 and s['mark'] > .3:
        for x0, y0, x1, y1 in ((82, 84, 87, 79), (84, 93, 91, 91), (78, 77, 80, 71)):
            c.paint(curve([(x0, y0), ((x0 + x1) / 2, (y0 + y1) / 2), (x1, y1)], 1.3, .8, 12), 'cream', 'ink')
        d = poly((24, 85), (27, 93), (24, 96), (21, 93)) | ell(24, 93, 3, 3)
        c.paint(d, 'sky2', 'ink')
    if STEP == 1:                                      # the bare shapes: only the outlines and one tone
        ink, gr, pa = I['ink'], I['grid'], I['paper']
        c.b = bytearray(v if v in (ink, gr, pa) else I['grey'] for v in c.b)
    return c


def rgb(c): return b''.join(RGB[v] for v in c.b)


def encode(frames, args):
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '30', '-i', '-',
                          '-vf', 'scale=1080:1920:flags=neighbor'] + args, stdin=subprocess.PIPE)
    for f in frames: p.stdin.write(f)
    p.stdin.close(); assert p.wait() == 0


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--t', type=float, default=2.3); ap.add_argument('--out', default='still.png')
    ap.add_argument('--step', type=int, default=4); ap.add_argument('--video')
    a = ap.parse_args(); STEP = a.step
    if a.video:
        encode((rgb(picture(i / 30)) for i in range(120)), ['-c:v', 'libx264', '-crf', '17', '-preset', 'slow', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', a.video])
    else:
        encode([rgb(picture(a.t))], ['-frames:v', '1', a.out])
