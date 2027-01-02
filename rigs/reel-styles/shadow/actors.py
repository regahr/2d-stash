"""Who is where at time t (0 to 4 s), then the shapes of the person, the cat and the cup.
The timing half is the same in both samples; the shapes are each style's own. All places are on the 1080x1920 picture."""
import math

import skia as sk

from kit import clamp, ease, keys, limb, oval, poly, smooth, union

EDGE = 840                      # right end of the desk
TOP = 1236                      # where things stand on the desk
BACK, FRONT = 1192, 1266        # back and front edge of the desk top
CUP = .9                        # size of the cup
REST = (668, 1216)              # the pushing paw, standing on the desk


def lerp(a, b, k):
    return a + (b - a) * k


def lerp2(a, b, k):
    return lerp(a[0], b[0], k), lerp(a[1], b[1], k)


# ---------------------------------------------------------------- the cup
def cup_state(t):
    """(middle x, middle y, turn in degrees): two pushes, a stop between, a tip over the edge, a real fall."""
    high = 80 * CUP
    if t < 2.0:
        return keys(t, [(0, 742), (1.0, 742), (1.28, 786), (1.7, 786), (2.0, 838)]), TOP - high, 0.0
    k = clamp((t - 2.0) / .22) ** 2
    a = math.radians(28 * k)
    ox, oy = 838 - EDGE, -high
    x = EDGE + ox * math.cos(a) - oy * math.sin(a)
    y = TOP + ox * math.sin(a) + oy * math.cos(a)
    d = max(0.0, t - 2.22)
    return x + 100 * min(d, .12), y + 250 * d + 3000 * d * d, 28 * k + 430 * d


def _side(t):
    x, y, r = cup_state(t)
    a = math.radians(r)
    return x - 80 * math.cos(a), y - 80 * math.sin(a) + 8


def paw_state(t):
    if t < .8:
        return REST
    if t < 1.0:
        k = ease((t - .8) / .2)
        p = lerp2(REST, _side(1.0), k)
        return p[0] - 18 * math.sin(math.pi * k), p[1]
    if t < 1.34:
        return _side(t)
    p = _side(1.34)
    if t < 1.56:
        return p[0] - 34 * ease((t - 1.34) / .22), p[1]
    if t < 1.7:
        return lerp2((p[0] - 34, p[1]), _side(1.7), ease((t - 1.56) / .14))
    if t < 2.22:
        return _side(t)
    q = _side(2.22)
    if t < 2.6:
        k = ease((t - 2.22) / .08)
        return q[0] + 30 * k, q[1] + 16 * k
    k = ease((t - 2.6) / .5)
    return lerp(q[0] + 30, REST[0], k), lerp(q[1] + 16, REST[1], k) - 26 * math.sin(math.pi * k)


# ---------------------------------------------------------------- everyone
def state(t):
    typing = 1 - clamp((t - .72) / .18)
    beat = math.sin(t * 2 * math.pi * 3.5)
    return dict(
        t=t,
        # person: the eyes go first, the head follows
        shock=keys(t, [(0, 0), (2.08, 0), (2.3, 1), (2.9, 1), (3.5, .12), (4, 0)]),
        gx=keys(t, [(0, -.15), (2.04, -.15), (2.13, 1), (2.45, 1), (2.75, .7), (3.0, .7), (3.4, 1), (4, 1)]),
        gy=keys(t, [(0, .95), (2.04, .95), (2.13, .25), (2.3, .5), (2.75, 1), (3.0, 1), (3.4, .1), (4, .1)]),
        turn=keys(t, [(0, 0), (2.18, 0), (2.45, .8), (2.8, 1), (3.2, 1), (3.9, .6), (4, .6)]),
        nod=keys(t, [(0, .4), (2.18, .4), (2.45, 0), (2.8, 1), (3.2, 1), (3.9, 0), (4, 0)]),
        lean=keys(t, [(0, 0), (2.15, 0), (2.45, 1), (2.9, 1), (3.8, .4), (4, .4)]),
        tap_l=typing * max(0.0, beat), tap_r=typing * max(0.0, -beat),
        blink=max(0.0, 1 - abs(t - 1.45) / .09),
        # cat: 1 looks at the cup, -1 looks at the person
        hturn=keys(t, [(0, 1), (.12, 1), (.55, -1), (4, -1)]),
        lid=keys(t, [(0, .36), (.55, .36), (.76, .82), (.92, .82), (1.15, .44), (2.9, .44), (3.2, .55), (3.42, 1), (3.62, 1), (3.88, .58), (4, .58)]),
        smile=keys(t, [(0, .2), (2.4, .3), (3.0, 1), (4, 1)]),
        tail=keys(t, [(0, 0), (1.34, 0), (1.55, 1), (1.82, 0), (2.9, 0), (3.45, 1), (4, .7)]),
        paw=paw_state(t), cup=cup_state(t))


def cup_shapes():
    body = sk.Path()
    body.moveTo(-64, -74)
    body.lineTo(-56, 58)
    body.cubicTo(-54, 88, 54, 88, 56, 58)
    body.lineTo(64, -74)
    body.close()
    handle = sk.Path()
    handle.moveTo(56, -46)
    handle.cubicTo(124, -58, 124, 50, 52, 40)
    m = sk.Matrix()
    m.preScale(CUP, CUP)
    a, b = sk.Path(), sk.Path()
    body.transform(m, a)
    handle.transform(m, b)
    return a, b


def rim_point(t, dx=0.0):
    x, y, r = cup_state(t)
    a = math.radians(r)
    h = 74 * CUP
    return x + dx * math.cos(a) + h * math.sin(a), y + dx * math.sin(a) - h * math.cos(a)


def coffee(t):
    """A loose ribbon (one path, or None) and free drops [(x, y, radius, speed x, speed y)]."""
    pts = []
    for i in range(15):
        born = 2.07 + i * .017
        u = t - born
        if u <= 0:
            break
        x0, y0 = rim_point(born, -6 + 22 * math.sin(i * 2.3))
        vx = 60 - 17 * i + 34 * math.sin(i * .7)
        vy = -940 + 38 * i + 40 * math.sin(i * .9)
        r = (7 + 13 * math.sin(math.pi * (i + 1.5) / 17)) * max(0.0, 1 - u * 1.5)
        pts.append((x0 + vx * u, y0 + vy * u + 1700 * u * u, r))
    ribbon = None
    for part in (pts[0:6], pts[6:11], pts[11:]):               # two breaks: the coffee comes apart
        if len(part) < 3:
            continue
        up, down = [], []
        for k, (x, y, r) in enumerate(part):
            ax, ay = part[max(0, k - 1)][:2]
            bx, by = part[min(len(part) - 1, k + 1)][:2]
            d = math.hypot(bx - ax, by - ay) or 1
            w = r * (.35 if k in (0, len(part) - 1) else 1)
            up.append((x + (by - ay) / d * w, y - (bx - ax) / d * w))
            down.append((x - (by - ay) / d * w, y + (bx - ax) / d * w))
        if max(p[2] for p in part) < 2.5 or part[0][1] > 1990:
            continue
        seg = union(smooth(up + down[::-1], k=1.0), oval(part[-1][0], part[-1][1], part[-1][2] * .9, part[-1][2] * .9))
        ribbon = seg if ribbon is None else union(ribbon, seg)
    drops = []
    for i in range(22):
        born = 2.1 + (i % 11) * .019
        u = t - born
        if u <= 0:
            continue
        g, h = (i * .618034) % 1, (i * .414214) % 1
        x0, y0 = rim_point(born, -40 + 70 * g)
        vx, vy = -330 + 500 * g, -1150 * (.3 + .7 * h)
        x, y = x0 + vx * u, y0 + vy * u + 1700 * u * u
        if y < 1980:
            drops.append((x, y, 3.5 + 8 * ((i * .7548) % 1), vx, vy + 3400 * u))
    if t > 2.36:                                                 # by now the ribbon has come apart into drops
        ribbon = None
        for i, (x, y, r) in enumerate(pts):
            u = t - 2.07 - i * .017
            if r > 2 and y < 1980:
                vx = 60 - 17 * i + 34 * math.sin(i * .7)
                drops.append((x, y, r * .8, vx, -940 + 38 * i + 3400 * u))
    return ribbon, drops


# ---------------------------------------------------------------- the camera
def camera(t):
    """(x, y, z): one slow push in with a small glide."""
    u = clamp(t / 4)
    k = ease(u) * .6 + u * .4
    return -36 + 72 * k, 10 - 20 * k, .10 * k


class Layer:
    """with Layer(c, t, D): draw a flat layer at distance D (the desk is at 1). Near layers move and grow more."""
    def __init__(self, c, t, D):
        self.c, (x, y, z) = c, camera(t)
        q = D - z
        self.k, self.dx, self.dy = D / q, -x / q, -y / q

    def __enter__(self):
        c = self.c
        c.save()
        c.translate(540 + self.dx, 1000 + self.dy)
        c.scale(self.k, self.k)
        c.translate(-540, -1000)
        return c

    def __exit__(self, *_):
        self.c.restore()


def leg_shape(a, bend, b, wa, wb):
    """A front leg as one soft outline from inside the chest to the paw, with no round joint."""
    up, down = [], []
    n = 7
    for i in range(n + 1):
        u = i / n
        x = (1 - u) ** 2 * a[0] + 2 * u * (1 - u) * bend[0] + u * u * b[0]
        y = (1 - u) ** 2 * a[1] + 2 * u * (1 - u) * bend[1] + u * u * b[1]
        dx = 2 * (1 - u) * (bend[0] - a[0]) + 2 * u * (b[0] - bend[0])
        dy = 2 * (1 - u) * (bend[1] - a[1]) + 2 * u * (b[1] - bend[1])
        d = math.hypot(dx, dy) or 1
        w = wb + (wa - wb) * (1 - u) ** 1.6
        up.append((x + dy / d * w, y - dx / d * w))
        down.append((x - dy / d * w, y + dx / d * w))
    return smooth(up + down[::-1], k=.8)


def paw_shape(px, py, a, rx, ry):
    m = sk.Matrix()
    m.preTranslate(px - 6, py)
    m.preRotate(a)
    q = sk.Path()
    oval(0, 0, rx, ry).transform(m, q)
    return q


# ================================================================ shapes: person three-quarter, facing the cat; tall slim cat
def _turned(path, ox, oy, a):
    m = sk.Matrix()
    m.setRotate(a, ox, oy)
    q = sk.Path()
    path.transform(m, q)
    return q


def person(s):
    t_l, t_r = s['tap_l'], s['tap_r']
    sh = s['shock']
    dx, dy = s['lean'] * 16, -sh * 6
    hx, hy = 306 + dx + s['turn'] * 8, 670 + dy + 3 * (t_l + t_r)
    a = -3 + 13 * s['nod']                                   # the head tips forward and down
    pivot = (hx - 10, hy + 100)
    T, J = 10 * s['turn'], 24 * sh

    def at(pts, k):
        return _turned(smooth([(hx + x, hy + y) for x, y in pts], k=k), *pivot, a)
    face = at([(0, -150), (68, -138), (104, -92), (112, -44), (102, -20), (114 + T, 2), (144 + T, 36), (116 + T, 50), (118 + T, 66),
               (108 + T - .9 * J, 76 + .3 * J), (112 + T - .4 * J, 90 + J), (102, 114 + J), (68, 132 + J * .7), (16, 116), (-34, 92), (-104, 46),
               (-128, -30), (-110, -106), (-60, -146)], .6)
    hair = at([(118, -96), (72, -94), (40, -70), (-2, -78), (-22, -34), (-34, 34), (-70, 74), (-116, 46), (-142, -30), (-128, -114),
               (-74, -166), (6, -182), (50, -162), (88, -166), (104, -132)], .7)
    ear = _turned(oval(hx - 42, hy + 6, 20, 30), *pivot, a)
    neck = smooth([(hx - 62, hy + 50), (hx + 46, hy + 100), (hx + 30, hy + 178), (hx + 54, 880 + dy), (hx - 90, 870 + dy), (hx - 66, hy + 140)], k=.4)
    l, r = -9 * t_l, -9 * t_r
    torso = smooth([(262 + dx, 824 + dy), (340 + dx, 832 + dy), (398 + dx, 866 + dy + r), (446 + dx, 940 + r), (466, 1060), (470, 1250),
                    (130, 1250), (126, 1080), (146 + dx, 944 + l), (196 + dx, 860 + dy + l)], k=.85)
    arm = sk.Path()
    arm.moveTo(296 + dx, 920 + l)
    arm.cubicTo(326, 1000, 330, 1080, 348, 1140 + r)
    arm.cubicTo(380, 1176 + r, 420, 1178, 446, 1180)
    c, sn = math.cos(math.radians(a)), math.sin(math.radians(a))

    def spot(x, y):
        x, y = hx + x - pivot[0], hy + y - pivot[1]
        return pivot[0] + x * c - y * sn, pivot[1] + x * sn + y * c
    lid = max(keys(s['gy'], [(0, .0), (.4, 0), (.95, .34)]) * (1 - sh), s['blink'])
    h = 27 * (1 - lid) * (1 + .5 * sh)
    return dict(face=face, hair=hair, ear=ear, neck=neck, torso=torso, arm=arm, tilt=a,
                eyes=[spot(50 + T, -16) + (21 + 4 * sh, max(3, h * .62)), spot(96 + T, -14) + (10 + 2 * sh, max(3, h * .56))],
                brows=[spot(48 + T, -48 - 18 * sh), spot(96 + T, -46 - 16 * sh)],
                mouth=spot(92 + T - .7 * J, 82 + .5 * J), pupil=(s['gx'] * 7, s['gy'] * 5))


def cat(s):
    w = s['tail']
    body = smooth([(560, 930), (618, 930), (650, 990), (662, 1062), (690, 1140), (694, 1210), (668, 1238), (590, 1240), (506, 1238),
                   (478, 1196), (490, 1130), (530, 1060), (552, 988)], k=.9)
    haunch = smooth([(486, 1190), (500, 1138), (546, 1122), (590, 1164), (592, 1220), (552, 1240), (500, 1234)], k=.9)
    foot_back = oval(562, 1229, 38, 15)
    leg = union(limb([(622, 1050), (624, 1140), (626, 1222)], [28, 17, 14]), oval(632, 1225, 26, 14))
    tail = limb([(506, 1218), (446, 1230), (398, 1206), (378, 1152), (380 + 8 * w, 1096), (402 + 34 * w, 1054 - 16 * w), (430 + 46 * w, 1046 - 22 * w)],
                [23, 20, 17, 15, 14, 13, 12])
    px, py = s['paw']
    reach = clamp((px - REST[0]) / 90 + (REST[1] - py) / 70)
    sh = (622, 1016)
    bend = lerp2((662, 1100), ((sh[0] + px) / 2 - 4, (sh[1] + py) / 2 + 40), reach)
    arm = leg_shape(sh, bend, (px - 12, py), 36, 16)
    a = math.degrees(math.atan2(py - bend[1], px - bend[0])) * .3 * reach
    ht = s['hturn']
    hx, hy = 590 + 12 * ht, 868
    head = smooth([(hx - 62, hy - 42), (hx, hy - 58), (hx + 62, hy - 42), (hx + 80, hy + 6), (hx + 96, hy + 36), (hx + 62, hy + 48),
                   (hx + 26, hy + 72), (hx - 26, hy + 72), (hx - 62, hy + 48), (hx - 96, hy + 36), (hx - 80, hy + 6)], k=.8)
    e = -20 * ht
    ear_l = smooth([(hx - 70, hy - 20), (hx - 76 + e, hy - 90), (hx - 68 + e, hy - 146), (hx - 40 + e, hy - 106), (hx - 14, hy - 50)], k=.4)
    ear_r = smooth([(hx + 14, hy - 50), (hx + 40 + e, hy - 106), (hx + 68 + e, hy - 146), (hx + 76 + e, hy - 90), (hx + 70, hy - 20)], k=.4)
    return dict(body=body, haunch=haunch, foot_back=foot_back, leg=leg, tail=tail, arm=arm, paw=paw_shape(px, py, a, 34, 21),
                paw_at=(px - 6, py, a), shoulder=sh, head=head, ears=union(ear_l, ear_r), hx=hx, hy=hy, face=hx + 25 * ht)
