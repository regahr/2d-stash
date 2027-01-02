"""Pure black and white. Shapes are ink or paper; a swinging border swaps the two. python3.11 draw.py --t 2.3 --out still.png"""
import math
import numpy as np
from engine import *
from coffee import coffee_shapes
import story
from story import state, drops, mouth_of_cup, DESK_Y, EDGE

story.EASE = 'snap'          # sharp, graphic moves
ON = set()


def ink(C, poly, v=1, gap=0):
    """v=1 the shape, v=0 a hole cut out of it; gap = a clear strip round it so it parts from what is behind"""
    if 'white' not in ON:
        if v == 0: return
        gap = 0
    f = F(poly, gap + 3); S = f.s
    if gap: C[S][f.d < gap] = 1 - v
    C[S][f.d < 0] = v


def cut(C, poly): ink(C, poly, 0)
def pts(l): return np.array(l, np.float32)


def room(C):
    # a window: four solid panes and a round sun
    for x in (688, 838):
        for y in (270, 476): ink(C, box(x, y, 132, 188))
    cut(C, ell(915, 352, 44, 44))
    ink(C, box(664, 690, 330, 24))
    # a hanging lamp, and the floor as one slab
    ink(C, box(196, -10, 8, 250))
    ink(C, pts([(160, 236), (240, 236), (330, 340), (70, 340)]))
    ink(C, ell(200, 352, 36, 36)); cut(C, box(60, 340, 290, 9))
    ink(C, pts([(-10, 1700), (W + 10, 1610), (W + 10, H + 10), (-10, H + 10)]))


def man(C, s):
    b = s['bob']; k = s['shock']
    # torso: one broad shape, sloped shoulders
    ink(C, spline([(284, 800+b), (364, 800+b), (512, 862+b, 1), (590, 1250, 1), (58, 1250, 1), (136, 862+b, 1)], 4))
    cut(C, pts([(262, 832+b), (324, 918+b), (386, 832+b), (360, 824+b), (324, 872+b), (288, 824+b)]))
    ink(C, pts([(292, 760), (356, 760), (356, 842+b), (324, 866+b), (292, 842+b)]))
    for sd in (-1, 1): cut(C, pts([(324 + sd * 172, 990+b), (324 + sd * 158, 1250), (324 + sd * 150, 1250)]))
    hx, hy = 324 + 14 * s['hturn'], 650 + b * .5 - 16 * k
    rot = 2 * k + 6 * s['hturn']; tx, ty = 24 * s['hturn'], 18 * (s['hdown'] - .55)
    M = lambda p, dx=0, dy=0: move(move(p, dx, dy), hx, hy, rot)
    F_ = lambda p: M(p, tx, ty)
    for sd in (-1, 1):
        ink(C, M(ell(sd * 156, 14, 30, 40)), gap=0)
        cut(C, M(stroke([(sd * 154, 0), (sd * 166, 16), (sd * 154, 30)], 5)))
    ink(C, M(spline([(-146, -110, 1), (146, -110, 1), (150, 30), (118, 112), (54, 168), (0, 180), (-54, 168), (-118, 112), (-150, 30)])))
    # hair: a flat slab with a sharp quiff, parted from the face by a clear strip
    ink(C, M(spline([(-160, -62, 1), (-170, -150), (-110, -222), (20, -232), (92, -262, 1), (188, -196, 1), (150, -190), (174, -110), (160, -62, 1), (134, -70, 1), (126, -108, 1), (-70, -126, 1), (-138, -96, 1), (-140, -64, 1)])), gap=10)
    lx, ly = s['lx'] * 17, s['ly'] * 15
    for sd in (-1, 1):
        x = sd * 64
        if k < .25:   # working: lids half down, eyes on the screen
            eye = spline([(x - 44, -8, 1), (x + 44, -8, 1), (x + 30, 24), (x, 34), (x - 30, 24)])
            cut(C, F_(eye))
            f = F(F_(eye)); g = F(F_(ell(x + lx, 8 + ly * .4, 17, 17)))
            m = np.zeros((H, W), bool); m[f.s] = f.d < -3
            C[g.s][(g.d < 0) & m[g.s]] = 1
        else:
            r = 34 + 16 * k
            cut(C, F_(ell(x, 2, r, r)))
            ink(C, F_(ell(x + lx, 2 + ly, 17 - 4 * k, 17 - 4 * k)))
            cut(C, F_(ell(x + lx + 5, -4 + ly, 4, 4)))
        cut(C, F_(stroke([(sd * (24 + 12 * k), -44 - 36 * k), (sd * (60 + 10 * k), -56 - 36 * k), (sd * (94 + 6 * k), -44 - 22 * k)], 8, 8)))
    cut(C, F_(pts([(-4, 12), (-30, 70), (14, 70)])))
    if k < .2:
        cut(C, F_(stroke([(-34, 118), (0, 122), (34, 114)], 7)))
    else:
        cut(C, F_(ell(0, 124, 18 + 15 * k, 8 + 34 * k)))
        ink(C, F_(spline([(-(18 + 15 * k) * .6, 124 + (8 + 34 * k) * .72), (0, 124 + (8 + 34 * k) * .3), ((18 + 15 * k) * .6, 124 + (8 + 34 * k) * .72), (0, 124 + (8 + 34 * k) * .95)])))


def laptop(C):
    ink(C, pts([(56, 956), (466, 956), (496, 1226), (92, 1226)]), gap=11)
    cut(C, ell(276, 1090, 30, 30))
    cut(C, box(86, 1224, 420, 5))


def desk(C):
    ink(C, box(-20, DESK_Y, EDGE + 20, 60), gap=7)
    ink(C, pts([(58, 1290), (118, 1290), (92, 1810), (66, 1810)]))
    ink(C, pts([(EDGE - 96, 1290), (EDGE - 36, 1290), (EDGE - 44, 1810), (EDGE - 70, 1810)]))
    cut(C, pts([(58, 1640), (118, 1640), (92, 1810), (66, 1810)]))
    cut(C, pts([(EDGE - 96, 1640), (EDGE - 36, 1640), (EDGE - 44, 1810), (EDGE - 70, 1810)]))
    cut(C, box(40, 1810, EDGE - 60, 14))


def cat(C, s):
    tail = stroke([(548, 1204), (450, 1222), (392, 1176), (396, 1104), (444, 1066), (486, 1096), (466, 1120)], 30, 9)
    ink(C, tail, gap=11)
    body = spline([(566, 930), (628, 930), (676, 1010), (718, 1150), (690, 1234, 1), (500, 1234, 1), (474, 1150), (514, 1030)])
    ink(C, body, gap=12)
    cut(C, pts([(596, 962), (650, 990), (616, 1112)]))              # bib: one sharp wedge
    for y, l in ((1078, 66), (1126, 80), (1174, 62)):
        cut(C, pts([(470, y - 10), (470 + l + 20, y + 14), (470, y + 14)]))
        cut(C, pts([(724, y - 4), (724 - l * .6, y + 18), (724, y + 20)]))
    cut(C, stroke([(610, 1128), (604, 1232)], 5)); cut(C, stroke([(652, 1128), (658, 1232)], 5))
    cut(C, stroke([(536, 1236), (522, 1182), (560, 1148), (590, 1190)], 5))
    px, py = s['px'], s['py']; mx, my = (640 + px) / 2, (1050 + py) / 2 + 24
    ink(C, stroke([(624, 1016), (648, 1068), (mx + 4, my + 4), (px - 8, py + 2)], 34, 20), gap=8)
    ink(C, ell(px, py, 34, 27), gap=5)
    for dy in (-9, 8): cut(C, stroke([(px + 8, py + dy), (px + 38, py + dy)], 3.5))
    hx, hy = 598 + 10 * s['turn'], 884; rot = 7 * s['turn'] + 1
    M = lambda p, dx=0: move(move(p, dx, 0), hx, hy, rot)
    tx = 20 * s['turn']
    head = M(pts([(-132, -22), (-130, -168), (-46, -94), (46, -94), (130, -168), (132, -22), (156, 40), (74, 96), (0, 112), (-74, 96), (-156, 40)]))
    ink(C, head, gap=12)
    for sd in (-1, 1): cut(C, M(pts([(sd * 112, -60), (sd * 112, -130), (sd * 66, -86)])))
    for x in (-28, 0, 28): cut(C, M(pts([(x - 8, -96), (x + 8, -96), (x * .7, -56)]), tx * .6))
    lid = s['lid']
    for sd in (-1, 1):
        x = sd * 56
        if lid > .93:       # the blink: two upturned arcs
            cut(C, M(stroke([(x - 36, 2), (x, -24), (x + 36, 2)], 8), tx)); continue
        top = -38 + 50 * lid
        cut(C, M(spline([(x - 44, top + sd * 5, 1), (x + 44, top - sd * 5, 1), (x + 30, 10), (x, 20), (x - 30, 10)]), tx))
        ink(C, M(ell(x - 12, (top + 16) / 2, 9, max(4, (14 - top) / 2)), tx))
    cut(C, M(pts([(-18, 34), (18, 34), (0, 54)]), tx))
    m = s['pleased']
    cut(C, M(stroke([(-46 - 6 * m, 72 - 18 * m), (-22, 78), (0, 60), (22, 78), (46 + 6 * m, 72 - 18 * m)], 6), tx))
    for sd in (-1, 1):
        for i in range(3):
            w = M(pts([(sd * 96, 36 + i * 17), (sd * 214, 20 + i * 36), (sd * 97, 45 + i * 17)]), tx)
            if 'white' in ON:      # whiskers show on the head and beside it
                f = F(w); C[f.s][f.d < 0] = 1 - C[f.s][f.d < 0]


def cup(C, s):
    Tm = lambda p: move(p, s['cx'], s['cy'], s['cr'])
    ring = [(56, -50), (118, -52), (138, 0), (116, 44), (48, 52)]
    ink(C, Tm(stroke(ring, 14)), gap=8)
    ink(C, Tm(spline([(-72, -82, 1), (72, -82, 1), (63, 66), (44, 88), (-44, 88), (-63, 66)])), gap=9)
    # the open rim: a white lip round a dark inside
    cut(C, Tm(ell(0, -78, 66, 24)))
    ink(C, Tm(ell(0, -77, 52, 14)))


def coffee(C, s):
    blob, out = coffee_shapes(s)
    if blob is not None: ink(C, blob, gap=9)
    for p in out: ink(C, p, gap=5)


def border(t, s):
    """x of the border for every row: it leans, and the spill throws it over to the other side"""
    u = s['spill'] if 'swing' in ON else None
    sway = 10 * math.sin(t * 2.2) if 'swing' in ON else 0
    a = 0.0
    if u is not None:
        a = .68 * min(1, u / .1) * math.exp(-max(0, u - .1) * 1.1) * math.cos(max(0, u - .1) * 5.2)
    return 590 + sway - .22 * (YY - 900) + a * (YY - 780)


# the making steps, in order: add a step here and test for its name in ON
STEPS = ['black', 'white', 'coffee', 'border', 'swing']


def render(t, step=None):
    ON.clear(); ON.update(STEPS[:step or len(STEPS)])
    s = state(t)
    C = np.zeros(XX.shape, np.uint8)
    room(C); man(C, s); desk(C); laptop(C); cat(C, s); cup(C, s)
    if 'coffee' in ON: coffee(C, s)
    if 'border' in ON: C ^= (XX > border(t, s)).astype(np.uint8)
    return np.stack([(1 - C).astype(np.float32)] * 3, -1)


if __name__ == '__main__':
    main(render, {5: [('a', 2.0), ('b', 2.3)]})
