"""Old Japanese woodblock print: brush keyline of changing width, flat indigo and vermilion, bokashi, wood grain, paper.
python3.11 draw.py --t 2.3 --out still.png"""
import math
import numpy as np
from PIL import Image
from base import *
from story import state, DESK_Y, EDGE

SUMI, INDIGO, INDIGO_D, BLUE_L, VERM, VERM_D = '#1C1A22', '#27496F', '#152C4C', '#9DB9BE', '#C94F30', '#963322'
PAPER, SKIN, OCHRE, OCHRE_D, TEAL, BROWN, WHITE = '#EADBBB', '#EFCFA4', '#C8964F', '#8E5F33', '#4F8C86', '#5A3322', '#F3EBD6'
MODE = 'colour'          # 'colour' blocks, or the 'key' block (black lines on white)
FADES, PATTERNS = True, True          # making steps switch these off
CL = Clips()


def lw(poly, w, closed, seed=0):
    """brush ribbon along a line: swells and thins; open lines taper to a point at both ends"""
    m = len(poly)
    if m < 2: return ''
    L, R = [], []
    acc = 0
    for i, (x, y) in enumerate(poly):
        a = poly[(i - 1) % m] if (closed or i > 0) else (x, y)
        b = poly[(i + 1) % m] if (closed or i < m - 1) else (x, y)
        dx, dy = b[0] - a[0], b[1] - a[1]
        d = math.hypot(dx, dy) or 1
        nx, ny = -dy / d, dx / d
        acc += math.hypot(x - poly[i - 1][0], y - poly[i - 1][1]) if i else 0
        # heavier on the shadow side (left and below), like a loaded brush
        shade = .5 + .5 * max(0, (dx / d) * -.7 + (-dy / d) * .7) + .35 * math.sin(acc / 83 + seed)
        k = w * (.55 + .75 * max(0, shade)) / 2
        if not closed:
            u = i / (m - 1)
            k *= min(1, .12 + 3.2 * min(u, 1 - u))
        L.append((x + nx * k, y + ny * k)); R.append((x - nx * k, y - ny * k))
    if closed:
        return D(L) + ' ' + D(R[::-1])
    return D(L + R[::-1])


def form(poly, fill, inner='', w=8, edge=True, seed=0):
    """one carved shape: flat colour on the colour block, keyline on the key block"""
    d = D(poly)
    if MODE == 'key':
        o = path(d, '#fff') + (CL(d, inner) if inner else '')
    else:
        o = path(d, fill) + (CL(d, inner) if inner else '')
    if MODE == 'key' and edge:
        o += path(lw(poly, w, True, seed), SUMI, 'fill-rule="evenodd"')
    return o


def key(pts, w, closed=False, col=SUMI):
    """a line that exists only on the key block"""
    return path(lw(curve(pts, closed, 16), w, closed), col) if MODE == 'key' else ''


def col(x): return x if MODE == 'colour' else ''
def keyo(x): return x if MODE == 'key' else ''


def grad(i, stops, x1=0, y1=0, x2=0, y2=1):
    s = ''.join(f'<stop offset="{o}" stop-color="{c}"/>' for o, c in stops)
    return f'<linearGradient id="{i}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}">{s}</linearGradient>'


GRADS = (grad('sky', [(0, INDIGO_D), (.07, INDIGO), (.24, '#8FAEB4'), (.42, PAPER), (1, PAPER)])
         + grad('win', [(0, INDIGO_D), (.34, '#5D83A0'), (.62, '#E9DDBE'), (.82, '#E8A07A'), (1, VERM)])
         + grad('floor', [(0, '#B9A676'), (.4, '#A38F5E'), (1, INDIGO_D)])
         + grad('top', [(0, VERM), (1, VERM_D)]))


def cloud(x, y, w, h):
    """long banded mist (suyari gasumi)"""
    r = h / 2
    d = (f'M{x + r} {y}H{x + w - r}a{r} {r} 0 0 1 0 {h}H{x + w * .62}a{r} {r} 0 0 0 0 {h}H{x + w * .22}a{r} {r} 0 0 1 0 {-h}H{x + r}a{r} {r} 0 0 1 0 {-h}Z')
    return col(path(d, '#F1E6CC', 'opacity=".92"'))


def room():
    o = [col(path('M0 0H1080V1238H0Z', 'url(#sky)')), cloud(-90, 250, 520, 54), cloud(60, 760, 300, 40), cloud(860, 790, 320, 46), cloud(700, 120, 520, 40)]
    # window with shoji-like frame; outside a red evening and a far blue hill
    o.append(form([(636, 244), (976, 244), (976, 660), (636, 660)], OCHRE_D, w=10))
    view = [(668, 276), (944, 276), (944, 628), (668, 628)]
    hills = (col(path(D(curve([(650, 560), (720, 500), (772, 470), (820, 515), (880, 545), (960, 520), (960, 650), (650, 650)])), INDIGO))
             + col(path(D(curve([(650, 610), (760, 585), (860, 600), (960, 580), (960, 650), (650, 650)])), INDIGO_D))
             + col(path(D(oval(876, 360, 38, 38)), VERM))
             + key([(652, 566), (720, 502), (772, 471), (820, 515), (880, 545), (958, 522)], 6))
    o.append(form(view, 'url(#win)', hills, w=8))
    for bar in ([(798, 276), (814, 276), (814, 628), (798, 628)], [(668, 444), (944, 444), (944, 460), (668, 460)]):
        o.append(form(bar, OCHRE, w=5))
    o.append(form([(616, 652), (996, 652), (996, 690), (616, 690)], OCHRE, w=8))
    # floor: woven mats in straight perspective
    o.append(form([(-20, DESK_Y + 150), (1100, DESK_Y + 150), (1100, 1940), (-20, 1940)], 'url(#floor)', w=9))
    for x in range(-2, 9):
        o.append(key([(150 * x + 30, DESK_Y + 150), (150 * x + 30 + (150 * x - 510) * .75, 1930)], 7))
    for y in (1500, 1700):
        o.append(key([(-10, y), (1090, y)], 6))
    # low wall panel behind the desk
    o.append(form([(-20, DESK_Y - 10), (1100, DESK_Y - 10), (1100, DESK_Y + 150), (-20, DESK_Y + 150)], INDIGO, waves(-20, DESK_Y + 10, 1100, DESK_Y + 150, 46), w=9))
    return ''.join(o)


def waves(x0, y0, x1, y1, r):
    """seigaiha: rows of nested half rings"""
    o = ''
    row, y = 0, y0 + r * .5
    while y < y1 + r:
        x = x0 + (row % 2) * r
        while x < x1 + r:
            o += path(D(oval(x, y, r, r)), INDIGO) if MODE == 'colour' else ''
            for k in (.82, .56, .3):
                o += col(line(f'M{x - r * k} {y}A{r * k} {r * k} 0 0 1 {x + r * k} {y}', BLUE_L, 5))
            x += 2 * r
        y += r * .52; row += 1
    return col(o) if PATTERNS else ''


def man(s):
    b, k = s['bob'], s['shock']
    body = curve([(70, 1260, 1), (82, 1030), (128, 890 + b), (236, 832 + b), (324, 852 + b), (412, 832 + b), (520, 890 + b), (568, 1030), (580, 1260, 1)])
    crest = ''.join(col(path(D(oval(x, y, 26, 26)), BLUE_L) + ''.join(path(D(oval(x + 13 * math.cos(a), y + 13 * math.sin(a), 8, 8)), INDIGO) for a in (i * math.tau / 5 for i in range(5))))
                    for x, y in ((150, 950 + b), (500, 950 + b), (236, 890 + b), (420, 900 + b), (114, 1080), (540, 1080)))
    if not PATTERNS: crest = ''
    o = [form([(272, 750), (376, 750), (386, 872 + b), (262, 872 + b)], SKIN, col(path('M262 760H390V815Q330 850 262 815Z', '#D39E78')), w=8)]
    o.append(form(body, INDIGO, crest, w=12))
    o.append(key([(170, 930 + b), (158, 1040), (180, 1150)], 9)); o.append(key([(478, 930 + b), (492, 1040), (470, 1150)], 9))
    # crossed collar
    for c in ([(254, 826 + b), (290, 830 + b), (376, 972 + b), (338, 990 + b)], [(396, 826 + b), (360, 830 + b), (282, 960 + b), (316, 986 + b)]):
        o.append(form(c, VERM, w=8))
    h = []
    tx, ty = 22 * s['hturn'], 16 * (s['hdown'] - .55)
    for sd in (-1, 1):
        h.append(form(curve(oval(sd * 124, 12, 20, 40, 0, 10)), '#F3DDBA', w=5))
        h.append(key([(sd * 130, -12), (sd * 136, 8), (sd * 126, 30)], 4))
    # long face, narrow chin
    face = curve([(0, -198), (86, -180), (122, -92), (120, 22), (98, 106), (56, 172), (22, 198), (0, 202), (-22, 198), (-56, 172), (-98, 106), (-120, 22), (-122, -92), (-86, -180)])
    h.append(form(face, '#F3DDBA', col(path('M-140 70Q-100 160 0 202L-140 210Z', '#E8C39A')), w=6))
    f = []
    px, py = s['lx'] * (13 + 6 * k), s['ly'] * (7 + 9 * k)
    up = 26 * k
    for sd in (-1, 1):
        x = sd * 56
        op = 10 + 17 * k
        eye = curve([(x - sd * 38, 3, 1), (x - sd * 16, -op * .85), (x + sd * 14, -op), (x + sd * 42, -5, 1), (x + sd * 14, op * .7), (x - sd * 16, op * .65)])
        f.append(path(D(eye), WHITE if MODE == 'colour' else '#fff') + CL(D(eye), keyo(path(D(oval(x + px, -2 + py, 11, 12)), SUMI) + path(D(oval(x + px - 3, -6 + py, 2.5, 2.5)), '#fff'))))
        f.append(key([(x - sd * 44, 4), (x - sd * 16, -op * .9 - 2), (x + sd * 14, -op - 3), (x + sd * 50, -10)], 9))
        f.append(key([(x - sd * 20, op * .75), (x + sd * 22, op * .6)], 3.5))
        f.append(key([(x - sd * 34, -30 - op), (x + sd * 20, -36 - op)], 2.5))
        f.append(key([(sd * (18 + 8 * k), -54 - up * 1.5), (sd * (56 + 4 * k), -76 - up * 1.45), (sd * (102 + 6 * k), -62 - up)], 8))
    f.append(key([(8, -34), (6, 4), (10, 34), (13, 50), (2, 58), (-10, 52)], 4.5))
    f.append(key([(-14, 78), (-4, 84)], 3.5))
    if k < .2:
        f.append(key([(-17, 116), (-4, 113), (17, 115)], 6) + key([(-8, 128), (8, 128)], 3))
    else:
        mo = oval(2, 122, 8 + 9 * k, 5 + 19 * k)
        f.append(form(mo, VERM_D, col(path(D(oval(2, 132 + 20 * k, 16, 12)), VERM)), w=6))
        f.append(keyo(path(D(oval(2, 120, 4 + 6 * k, 2 + 11 * k)), SUMI)))
    h.append(g(''.join(f), f'translate({tx:.1f} {ty:.1f})'))
    # hair: short, swept, with a notched front and fine comb lines
    hair = curve([(-132, 14, 1), (-154, -96), (-134, -188), (-66, -238), (30, -252), (108, -224), (150, -152), (152, -62), (134, 12, 1), (122, -60), (112, -136, 1),
                  (88, -126, 1), (70, -156, 1), (34, -134, 1), (0, -166, 1), (-48, -142, 1), (-62, -166, 1), (-108, -130), (-118, -50)])
    h.append(form(hair, '#232A3E', w=8))
    if MODE == 'key':
        h.append(path(D(hair), SUMI))
        for i in range(9):
            x = -130 + i * 30
            h.append(CL(D(hair), path(lw(curve([(x * .45 + 20, -232 + abs(i - 4) * 5), (x * .86, -188 + abs(i - 4) * 6), (x * 1.08 - 8, -122 + abs(i - 4) * 5)], False, 16), 4.5, False), '#8E8A92')))
    tilt = 2 * k + 5 * s['hturn'] + b * .15
    o.append(g(''.join(h), f'translate({324 + 10 * s["hturn"]:.1f} {655 + b * .5 - 14 * k:.1f}) rotate({tilt:.2f} 0 160)'))
    return ''.join(o)


def laptop():
    # drawn as a lacquer writing screen with gold clouds
    lid = curve([(66, 984), (82, 962, 1), (438, 962), (458, 982, 1), (486, 1224, 1), (94, 1224, 1)], n=8)
    deco = col(path('M110 1150q40 -46 92 -22q30 -48 88 -20q56 -6 60 34q46 0 60 30H110Z', VERM) + path(D(oval(356, 1040, 42, 42)), OCHRE))
    deco += key([(110, 1150), (150, 1112), (202, 1128), (242, 1092), (290, 1108), (350, 1120), (352, 1142), (410, 1172)], 7)
    return form(lid, '#2D2A36', deco, w=11) + form([(76, 1220), (514, 1220), (508, 1250), (82, 1250)], OCHRE, w=8)


def desk():
    o = []
    for x in (52, EDGE - 90):
        o.append(form([(x, 1300), (x + 54, 1300), (x + 58, 1800), (x - 4, 1800)], VERM_D, w=11))
    o.append(form([(-40, DESK_Y), (EDGE, DESK_Y), (EDGE, DESK_Y + 30), (-40, DESK_Y + 30)], OCHRE, w=9))
    o.append(form([(-40, DESK_Y + 30), (EDGE - 8, DESK_Y + 30), (EDGE - 20, DESK_Y + 92), (-40, DESK_Y + 92)], 'url(#top)', w=11))
    for a, y, b in ((80, 1288, 250), (380, 1312, 520), (600, 1286, 790)):
        o.append(key([(a, y), ((a + b) / 2, y - 5), (b, y + 2)], 6))
    return ''.join(o)


def cat(s):
    o = []
    tail = curve([(540, 1210), (470, 1226), (404, 1190), (388, 1118), (408, 1062), (450, 1048), (470, 1072), (446, 1094), (434, 1132), (466, 1168), (540, 1170)])
    bands = lambda pts: ''.join(col(path(D(curve(p)), BROWN)) for p in pts)
    o.append(form(tail, VERM, bands([[(380, 1120), (420, 1110), (440, 1126), (384, 1144)], [(394, 1180), (440, 1156), (460, 1170), (420, 1214)], [(404, 1050), (436, 1044), (440, 1088), (412, 1078)]]), w=9))
    body = curve([(478, 1240, 1), (466, 1170), (486, 1070), (540, 1002), (610, 972), (682, 996), (726, 1084), (742, 1180), (726, 1240, 1)])
    stripes = bands([[(460, 1078), (540, 1092), (576, 1118), (520, 1112), (462, 1108)], [(460, 1142), (522, 1150), (556, 1172), (500, 1170), (458, 1168)],
                     [(740, 1070), (690, 1086), (660, 1112), (710, 1108), (744, 1100)], [(750, 1140), (702, 1150), (676, 1174), (720, 1172), (752, 1168)]])
    chest = col(path(D(curve([(572, 1030), (640, 1036), (668, 1120), (646, 1250), (560, 1250), (548, 1130)])), WHITE))
    fur = ''.join(key([(x, y), (x + 5, y + 22), (x + 2, y + 40)], 5) for x, y in ((578, 1058), (606, 1070), (634, 1056), (592, 1106), (622, 1112)))
    o.append(form(body, VERM, stripes + chest, w=12, seed=2))
    o.append(fur)
    for x in (566, 636):
        o.append(form(curve([(x - 30, 1240, 1), (x - 30, 1214), (x, 1198), (x + 30, 1214), (x + 30, 1240, 1)]), WHITE, w=8))
        o.append(key([(x - 9, 1238), (x - 10, 1220)], 6)); o.append(key([(x + 9, 1238), (x + 10, 1220)], 6))
    h = []
    for sd in (-1, 1):
        h.append(form(curve([(sd * 128, -20, 1), (sd * 134, -138, 1), (sd * 44, -86, 1)], n=8), VERM, col(path(D(curve([(sd * 112, -50, 1), (sd * 118, -110, 1), (sd * 70, -78, 1)], n=5)), '#E9A38A')), w=9))
    # wide flat head with tufted cheeks
    head = curve([(0, -98), (82, -90), (132, -44), (142, 14), (172, 40, 1), (134, 46), (148, 68, 1), (100, 78), (58, 100), (0, 108), (-58, 100), (-100, 78), (-148, 68, 1), (-134, 46), (-172, 40, 1), (-142, 14), (-132, -44), (-82, -90)])
    marks = col(''.join(path(D(curve(p)), BROWN) for p in ([(-12, -102), (12, -102), (0, -48)], [(-56, -94), (-34, -100), (-30, -54)], [(56, -94), (34, -100), (30, -54)],
                                                             [(-150, -16), (-96, -4), (-150, 6)], [(150, -16), (96, -4), (150, 6)])))
    muzzle = col(path(D(curve([(-6, 10), (6, 10), (34, 30), (90, 62), (60, 104), (0, 116), (-60, 104), (-90, 62), (-34, 30)])), WHITE))
    h.append(form(head, VERM, marks + muzzle, w=10, seed=4))
    f = []
    lid = s['lid']
    for sd in (-1, 1):
        x = sd * 60
        if lid > .93:
            f.append(key([(x - 40, -4), (x, -28), (x + 40, -4)], 14))
        else:
            eye = curve([(x - sd * 38, -2, 1), (x - sd * 14, -34), (x + sd * 24, -40), (x + sd * 48, -30, 1), (x + sd * 24, 14), (x - sd * 12, 18)])
            cut = -46 + 62 * lid
            inner = keyo(path(D(oval(x + sd * 2 - 11, -6, 10, 26)), SUMI) + path(f'M{x - 60} -60H{x + 60}V{cut}H{x - 60}Z', '#fff') + line(f'M{x - 50} {cut}H{x + 50}', SUMI, 11))
            inner += col(path(f'M{x - 60} -60H{x + 60}V{cut}H{x - 60}Z', VERM_D))
            f.append(form(eye, '#E7C45C', inner, w=10))
    f.append(form(curve([(-18, 24, 1), (0, 18), (18, 24, 1), (0, 44)]), VERM_D, w=6))
    m = s['pleased']
    f.append(key([(0, 42), (0, 56), (-18, 74 + 3 * m), (-44 - 6 * m, 66 - 12 * m)], 9)); f.append(key([(0, 56), (18, 74 + 3 * m), (44 + 6 * m, 66 - 12 * m)], 9))
    for sd in (-1, 1):
        for dy, ey in ((42, 22), (56, 54), (70, 88)):
            f.append(key([(sd * 60, dy), (sd * 128, dy - 12), (sd * 196, ey)], 5))
    h.append(g(''.join(f), f'translate({14 * s["turn"]:.1f} 0)'))
    o.append(g(''.join(h), f'translate({594 + 6 * s["turn"]:.1f} 884) rotate({5 * s["turn"] + 1:.2f} 0 90)'))
    return ''.join(o)


def paw(s):
    px, py = s['px'], s['py']
    sx, sy = 662, 1078
    mx, my = (sx + px) / 2, (sy + py) / 2 + 24
    arm = curve([(sx - 12, sy - 36), (mx, my - 34), (px - 10, py - 30), (px + 28, py - 20), (px + 36, py + 10), (px + 8, py + 32), (mx, my + 32), (sx, sy + 48), (sx - 34, sy + 12)], n=10)
    stripe = col(''.join(path(D(curve([(mx + d - 12, my - 44), (mx + d + 8, my - 40), (mx + d + 2, my + 14)])), BROWN) for d in (-24, 12, 46)) + path(D(oval(px + 10, py, 36, 40)), WHITE))
    return form(arm, VERM, stripe, w=10, seed=1) + key([(px + 14, py - 10), (px + 36, py - 8)], 7) + key([(px + 12, py + 10), (px + 36, py + 9)], 7)


def cup(s):
    body = curve([(-72, -84, 1), (72, -84, 1), (66, 30), (50, 78), (36, 86, 1), (-36, 86, 1), (-50, 78), (-66, 30)])
    handle = curve([(60, -46), (114, -42), (118, 20), (58, 44), (60, 20), (90, 4), (90, -20), (62, -22)])
    deco = waves(-80, 0, 90, 84, 30) if MODE == 'colour' else ''
    deco += col(path('M-80 -50H80V-34H-80Z', WHITE))
    o = [form(handle, TEAL, w=8), form(body, TEAL, deco, w=10), key([(-64, 0), (0, 5), (64, 0)], 6), form(oval(0, -84, 72, 19), WHITE, w=7), form(oval(0, -82, 56, 11), BROWN, w=5)]
    return g(''.join(o), f'translate({s["cx"]:.1f} {s["cy"]:.1f}) rotate({s["cr"]:.1f})')


def coffee(s):
    """the spilt coffee rears up and breaks in curling fingers"""
    u = s['spill']
    if u is None or u > .72: return ''
    k = min(1, .5 + u * 4.4)
    unrolled = 1 - min(1, max(0, (u - .02) / .1))
    more = min(1, max(0, (u - .12) / .2))
    x, y = s['cx'] + 24, s['cy'] - 74
    fall = max(0, u - .3)
    def P(dx, dy):
        a = math.radians(unrolled * 55 - more * 16) * min(1, math.hypot(dx, dy) / 360)      # the far tip turns the most
        dx, dy = dx * math.cos(a) - dy * math.sin(a), dx * math.sin(a) + dy * math.cos(a)
        return (min(1026, x + dx * k * (.86 if dx < 0 else .55)), y + dy * k + 2600 * fall * fall)
    def T(*a): return P(*a) + (1,)
    crest = curve([T(-22, 24), P(-2, -56), P(20, -128), P(-2, -190), P(-56, -214), P(-108, -188), P(-122, -140), P(-100, -108), T(-92, -96),
                   P(-150, -104), P(-194, -158), P(-196, -232), P(-154, -302), P(-72, -348), P(24, -350), P(108, -306), P(152, -226), P(150, -132), P(112, -62), P(104, -6), T(58, 30)], n=12)
    inner = ''
    flows = ([(20, 14), (62, -90), (66, -190), (14, -262), (-70, -276), (-140, -236), (-162, -174), (-136, -128)],
             [(46, 16), (100, -96), (106, -206), (46, -296), (-56, -314), (-144, -270), (-180, -192), (-154, -130)],
             [(2, 2), (30, -80), (40, -160), (2, -232), (-64, -244), (-120, -210), (-142, -166)])
    for i, pts in enumerate(flows):
        c = curve([P(*p) for p in pts], False, 14)
        inner += col(path(lw(c, (20, 30, 12)[i] * k, False, i), ('#9A6038', '#8A5230', '#B98456')[i])) + col(path(lw(c, 6 * k, False, i), PAPER))
    o = [form(crest, BROWN, inner, w=12, seed=3)]
    # foam breaks off the outer edge in small hooked claws
    for bx, by, ang, sc in ((100, -306, -48, .72), (30, -346, -82, .95), (-58, -350, -112, 1.05), (-136, -316, -142, 1.1), (-184, -250, -170, 1.0), (-196, -178, -195, .82)):
        claw = curve([(-34, 14), (-24, -12), (2, -28), (30, -34), (52, -18), (54, 6, 1), (42, -6), (26, -8), (20, 6), (34, 20, 1), (16, 14), (4, 22), (-6, 32, 1), (-14, 20)], n=8)
        cx, cy = P(bx, by)
        a = math.radians(ang + 90)
        pts = [(min(1040, cx + (x * math.cos(a) - y * math.sin(a)) * sc * k), cy + (x * math.sin(a) + y * math.cos(a)) * sc * k) for x, y in claw]
        o.append(form(pts, WHITE, w=7, seed=bx))
    o.append(key([P(-122, -140), P(-100, -182), P(-52, -196), P(-22, -168), P(-34, -140), P(-56, -144)], 10))
    for dx, dy, r in ((-262, -268, 15), (-228, -344, 10), (-140, -396, 13), (-30, -420, 9), (-250, -130, 9), (82, -394, 11), (148, -350, 8)):
        o.append(form(oval(*P(dx, dy), r * k, r * k, 0, 20), WHITE if r > 10 else BROWN, w=6))
    return ''.join(o)


def scene(s):
    return room() + man(s) + desk() + laptop() + cat(s) + paw(s) + cup(s) + coffee(s)


def block(s, mode, only=None):
    global MODE
    MODE = mode
    CL.defs.clear(); CL.n = 0
    body = scene(s) if only is None else only()
    if mode == 'key': body = path('M0 0H1080V1920H0Z', '#fff') + body
    grads = GRADS
    if not FADES:
        grads = (grad('sky', [(0, '#8FAEB4'), (1, '#8FAEB4')]) + grad('win', [(0, '#5D83A0'), (1, '#5D83A0')])
                 + grad('floor', [(0, '#B9A676'), (1, '#B9A676')]) + grad('top', [(0, VERM), (1, VERM)]))
    return np.asarray(shoot(body, grads + ''.join(CL.defs)), np.float32) / 255


def sky():
    return path('M0 0H1080V1238H0Z', 'url(#sky)') + cloud(-90, 250, 520, 54) + cloud(60, 760, 300, 40) + cloud(860, 790, 320, 46) + cloud(700, 120, 520, 40)


TEXTURE = None


def texture():
    """paper, wood grain of the colour block, and uneven ink"""
    global TEXTURE
    if TEXTURE is None:
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        warp = noise(420, 90, 11) * 130 + noise(110, 34, 12) * 22 + noise(36, 12, 13) * 7
        ring = np.abs(np.sin((yy + warp) / 17.0 + noise(700, 300, 21) * 9))
        grain = np.clip(1 - ring * 2.2, 0, 1) * np.clip(noise(260, 40, 14) * 1.9 - .35, 0, 1)
        fibre = (noise(3, 14, 15) - .5) * .07 + (noise(14, 3, 16) - .5) * .06 + (noise(2, 2, 17) - .5) * .08
        mott = (noise(34, 34, 18) - .5) * .11 + (noise(7, 7, 19) - .5) * .07
        keyink = noise(4, 4, 20)
        TEXTURE = grain, fibre, mott, keyink
    return TEXTURE


POSES = [0, 6, 12, 18, 24, 27, 30, 33, 36, 39, 42, 48, 54, 57, 60, 63, 66, 69, 72, 75, 78, 81, 84, 87, 90, 93, 96, 99, 102, 105, 108, 111, 115]


def pose(i): return max(p for p in POSES if p <= i)          # held poses


# making steps. colour: colour blocks printed; fades, patterns; key: black lines printed on top; paper: paper and wood grain
def st(n, **kw): return dict(dict(colour=n >= 2, fades=n >= 3, patterns=n >= 4, key=n == 1 or n >= 5, paper=n >= 7), **kw)


STEPS = {'1': st(1), '2': st(2), '3': st(3), '4': st(4), '5': st(5), '6a': st(6, t=2.2), '6b': st(6, t=2.43), '7': st(7)}
SKY = None


def render(t, step=None):
    global FADES, PATTERNS, SKY
    step = step or st(7)
    FADES, PATTERNS = step['fades'], step['patterns']
    s = state(t)
    c = block(s, 'colour') if step['colour'] else np.ones((H, W, 3), np.float32)
    if step['paper']:
        if SKY is None:
            SKY = block(s, 'colour', sky)
        grain, fibre, mott, keyink = texture()
        paper = np.array([234, 219, 187], np.float32) / 255
        open_sky = ((np.abs(c - SKY).max(2) < .02) & (np.arange(H)[:, None] < 1228)).astype(np.float32)
        dark = np.clip(1 - c.mean(2) / .82, 0, 1)
        c = c + (paper - c) * (grain * open_sky * (.12 + dark * .3) + mott * dark)[..., None]
        c = c * (.955 + mott * .35)[..., None] * (paper / paper.max()) ** .25
    if step['key']:
        k = block(s, 'key').mean(2)
        k = np.roll(np.roll(k, 2, 0), -2, 1)          # key block printed last, a hair off register
        ink = (1 - k) * .93
        if step['paper']: ink = np.clip((1 - k) * (.93 + (keyink - .5) * .22), 0, 1)
        c = c * (1 - ink[..., None]) + np.array([30, 27, 36], np.float32) / 255 * ink[..., None]
    if step['paper']:
        c = c * (1 + fibre)[..., None]
    return Image.fromarray(np.clip(c * 255, 0, 255).astype(np.uint8))


if __name__ == '__main__':
    run(render, STEPS, pose)
