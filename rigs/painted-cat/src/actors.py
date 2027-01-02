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


# ================================================================ shapes: front view, soft and round
def person(s):
    t_l, t_r = s['tap_l'], s['tap_r']
    dx, dy = s['lean'] * 10, -s['shock'] * 6
    hx, hy = 324 + dx + s['turn'] * 14, 676 + dy + s['nod'] * 9 + 2 * (t_l + t_r)
    l, r = -9 * t_l, -9 * t_r
    torso = smooth([(288 + dx, 840 + dy), (360 + dx, 840 + dy), (418 + dx, 856 + dy + r), (486 + dx, 912 + dy + r), (514, 1010 + r), (520, 1215),
                    (470, 1250), (180, 1250), (130, 1215), (136, 1010 + l), (166 + dx, 912 + dy + l), (232 + dx, 856 + dy + l)], k=.8)
    neck = smooth([(hx - 40, hy + 70), (hx + 40, hy + 70), (hx + 42, 834 + dy), (362 + dx, 856 + dy), (324 + dx, 870 + dy), (286 + dx, 856 + dy), (hx - 42, 834 + dy)], k=.45)
    face = smooth([(hx, hy - 140), (hx + 94, hy - 116), (hx + 124, hy - 34), (hx + 116, hy + 46), (hx + 76, hy + 100), (hx + 8, hy + 130),
                   (hx - 60, hy + 104), (hx - 108, hy + 48), (hx - 124, hy - 34), (hx - 96, hy - 116)], k=1.0)
    T = s['turn'] * 12
    ears = union(oval(hx - 122 + T * .6, hy + 10, 22, 32), oval(hx + 122 - T * .3, hy + 10, 22, 32))
    hair = smooth([(hx - 128, hy + 8), (hx - 146, hy - 66), (hx - 120, hy - 136), (hx - 52, hy - 180), (hx + 20, hy - 172),
                   (hx + 78, hy - 182), (hx + 134, hy - 126), (hx + 144, hy - 52), (hx + 128, hy + 10), (hx + 112, hy - 40),
                   (hx + 92 + T, hy - 80), (hx + 42 + T, hy - 56), (hx + 34 + T, hy - 88), (hx - 26 + T, hy - 62), (hx - 80 + T, hy - 60), (hx - 108, hy - 30)], k=.8)
    return dict(torso=torso, neck=neck, face=face, ears=ears, hair=hair, hx=hx, hy=hy, dx=dx, dy=dy, l=l, r=r)


def eyes(s, p):
    fx, fy = p['hx'] + s['turn'] * 13, p['hy'] + s['nod'] * 7
    sh = s['shock']
    rx, ry = 23 + 5 * sh, 22 + 9 * sh
    lid = max(keys(s['gy'], [(0, .12), (.4, .12), (.95, .44)]) * (1 - sh), s['blink'])
    return dict(eyes=[(fx - 48, fy - 2, rx, ry), (fx + 48, fy - 2, rx, ry)], pupil=(s['gx'] * 9, s['gy'] * 9), pr=13 - 2 * sh, lid=lid,
                brow_y=fy - 40 - 24 * sh, fx=fx, fy=fy, mouth=(fx + 1, fy + 76 + 4 * sh, 14 + 9 * sh, 4 + 27 * sh))


def cat(s):
    body = smooth([(549, 940), (633, 944), (681, 1020), (708, 1120), (710, 1200), (688, 1238), (610, 1240), (505, 1240),
                   (465, 1204), (465, 1130), (493, 1040), (521, 976)], k=.85)
    haunch = smooth([(465, 1180), (487, 1120), (541, 1108), (587, 1152), (585, 1216), (547, 1240), (487, 1236)], k=.9)
    foot_back = oval(555, 1228, 46, 20)
    leg = union(limb([(624, 1070), (616, 1160), (612, 1218)], [36, 25, 22]), oval(618, 1221, 37, 20))
    w = s['tail']
    tail = limb([(495, 1212), (436, 1226), (388, 1200), (364, 1146), (368 + 10 * w, 1096), (394 + 30 * w, 1062 - 12 * w)], [34, 30, 27, 25, 23, 21])
    px, py = s['paw']
    reach = clamp((px - REST[0]) / 90 + (REST[1] - py) / 70)
    sh = (636, 1040)
    bend = lerp2((682, 1110), ((sh[0] + px) / 2 - 6, (sh[1] + py) / 2 + 44), reach)
    arm = leg_shape(sh, bend, (px - 12, py), 56, 25)
    a = math.degrees(math.atan2(py - bend[1], px - bend[0])) * .3 * reach
    hx, hy = 591 + 13 * s['hturn'], 883
    head = smooth([(hx - 100, hy - 46), (hx - 46, hy - 90), (hx + 46, hy - 90), (hx + 100, hy - 46), (hx + 116, hy + 16), (hx + 134, hy + 48),
                   (hx + 94, hy + 68), (hx + 52, hy + 92), (hx, hy + 98), (hx - 52, hy + 92), (hx - 94, hy + 68), (hx - 134, hy + 48), (hx - 116, hy + 16)], k=.8)
    e = -16 * s['hturn']
    ear_l = smooth([(hx - 108, hy - 24), (hx - 112 + e, hy - 96), (hx - 100 + e, hy - 146), (hx - 62 + e, hy - 126), (hx - 24, hy - 84)], k=.45)
    ear_r = smooth([(hx + 24, hy - 84), (hx + 62 + e, hy - 126), (hx + 100 + e, hy - 146), (hx + 112 + e, hy - 96), (hx + 108, hy - 24)], k=.45)
    inner_l = poly([(hx - 92, hy - 60), (hx - 93 + e, hy - 118), (hx - 46, hy - 82)])
    inner_r = poly([(hx + 92, hy - 60), (hx + 93 + e, hy - 118), (hx + 46, hy - 82)])
    return dict(body=body, haunch=haunch, foot_back=foot_back, leg=leg, tail=tail, arm=arm, paw=paw_shape(px, py, a, 35, 27),
                paw_at=(px - 6, py, a), shoulder=sh, head=head, ears=union(ear_l, ear_r), inner=(inner_l, inner_r), hx=hx, hy=hy,
                face=hx + 22 * s['hturn'], tip=(394 + 30 * w, 1062 - 12 * w))
