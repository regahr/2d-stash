"""Depth and places. One camera moves through flat layers that stand at real distances, so near things slide fast and far things slowly.
  place on screen = anchor + (world - camera) * S / (D - z)
D is the distance of a layer (the squire and the post stand at 1). z is how far the camera has moved in: 0 is the wide view, .5 is twice as big,
1 is at the post, 6 is at the castle gate. Each layer is written as we see it in the wide view, in screen pixels around the anchor."""
import math
import random
from dataclasses import dataclass
from functools import lru_cache

import numpy as np
import skia as sk

import light as lt
from kit import (GOLD, H, INK, IVORY, LEAF, NIGHT, P, ULTRA, UMBER, VERD, VERM, W, Clip, G, both, c4, circle, clamp, ease, fill, form, glow, ink, limb, line, minus,
                 mix, moved, mul, oval, poly, rect, smooth, union, wash, wobble)

S = .58                         # figure units to screen pixels in the wide view
AX, AY = 540, 900               # the point the camera looks through
GROUND = 1600                   # screen height of the ground under his feet in the wide view
HOME = 800                      # screen place of his hip in the wide view
POST = 222                      # screen place of the middle of the post
POST_W = 300                    # width of the post in figure units


@dataclass(frozen=True)
class Cam:
    x: float = 0                # figure units, 0 is the wide view
    y: float = 0
    z: float = 0
    roll: float = 0
    shake: tuple = (0, 0)


def zoomed(m):
    """z for a view m times as big as the wide view."""
    return 1 - 1 / m


def look_at(sx, sy, px, py, m):
    """Camera that shows the wide-view point (px, py) of the subject plane at screen place (sx, sy), m times as big."""
    return Cam((px - AX) / S - (sx - AX) / (S * m), (py - AY) / S - (sy - AY) / (S * m), zoomed(m))


class Layer:
    """with Layer(c, cam, D): draw as seen in the wide view, in normal screen pixels."""
    def __init__(self, c, cam, D, lock_y=False):
        self.c = c
        q = max(.02, D - cam.z)
        self.k = D / q
        self.dx, self.dy = -cam.x * S / q, -cam.y * S / q
        self.near = q

    def __enter__(self):
        c = self.c
        c.save()
        c.translate(AX + self.dx, AY + self.dy)
        c.scale(self.k, self.k)
        c.translate(-AX, -AY)
        return c

    def __exit__(self, *_):
        self.c.restore()


def begin(c, cam):
    c.save()
    if cam.roll or cam.shake != (0, 0):
        c.translate(W / 2 + cam.shake[0], H / 2 + cam.shake[1])
        c.rotate(cam.roll)
        c.scale(1 + abs(cam.roll) * .02, 1 + abs(cam.roll) * .02)
        c.translate(-W / 2, -H / 2)


# ---------------------------------------------------------------- weather of each day
@dataclass(frozen=True)
class Day:
    L: lt.Light
    sky: tuple                  # colours from top to horizon
    cloud: tuple                # colours of far and near clouds
    hill: str
    castle: str
    ground: tuple               # far, near
    rain: float = 0             # 0 none, 1 storm
    wind: float = .3
    fog: float = 0
    sun: tuple = None           # (x, y, radius, colour, strength)
    flags: int = 0              # how many kingdoms have arrived
    gate: float = .25           # light in the gate
    puddle: float = .5
    clouds: tuple = (1, 2, 3, 9, 4, 5, 6, 7)
    stars: float = 0


DAYS = {
    'bolt': Day(lt.BOLT, ('#0c1536', '#2d4794', '#8397c9'), ('#141f4a', '#263c80'), '#1b2a5c', '#17244f', ('#131d42', '#0a1024'), rain=1, wind=.42, gate=.6, puddle=.8),
    'dark': Day(lt.NIGHTFALL, ('#060a1a', '#0e1738', '#1b2a5a'), ('#080d22', '#101b42'), '#0d1531', '#0a112a', ('#0a1028', '#05070f'), rain=1, wind=.42, gate=.6, puddle=.4),
    'lantern': Day(lt.LANTERN, ('#070b1d', '#101a40', '#1d2c5e'), ('#0a1027', '#131f49'), '#0f1838', '#0c1430', ('#12162c', '#07080f'), rain=.55, wind=.30, gate=.7, puddle=.5),
    'rain': Day(lt.DAY_RAIN, ('#22356f', '#47639f', '#93a8cd'), ('#2b4080', '#5672ae'), '#3a5291', '#2d4482', ('#2c3c69', '#141c38'), rain=.7, wind=.26, flags=1, gate=.4, puddle=.8),
    'sun': Day(lt.DAY_SUN, ('#3a3f78', '#b5674a', '#f4b765'), ('#6b4a66', '#d98a52'), '#7d4a3e', '#5a3440', ('#5c3628', '#2a1714'), wind=.12, sun=(250, 905, 120, '#ffe9ae', 1), flags=1, gate=.2, puddle=.4),
    'fog': Day(lt.DAY_FOG, ('#8b8c98', '#b9b3a8', '#ded5c3'), ('#a3a2a6', '#c9c2b5'), '#a5a19f', '#979499', ('#7d766f', '#3d3833'), wind=.08, fog=1, flags=2, gate=.15, puddle=.3),
    'morning': Day(lt.MORNING, ('#a8a4a8', '#dccba6', '#f8e3b2'), ('#c0b8b0', '#ead8b4'), '#c4b294', '#a89a8c', ('#978670', '#4a3f34'), wind=.10, fog=.6, sun=(300, 700, 90, '#fff3d0', .8), flags=3, gate=.2, puddle=.6, clouds=(2, 3, 9, 4)),      # the next day, the one that does not come
    'night': Day(lt.DAY_NIGHT, ('#070c22', '#16235a', '#324a90'), ('#0c1433', '#1d2d68'), '#17234f', '#111b40', ('#141d3e', '#080b18'), wind=.18, sun=(300, 300, 66, '#e8eefc', .75), flags=3, gate=.9, puddle=.5, clouds=(2, 3, 4, 9), stars=1),
    'storm': Day(lt.STORM, ('#090e22', '#1a2650', '#394e8a'), ('#0d1430', '#1c2a5a'), '#1a2650', '#141e44', ('#151d3c', '#080a16'), rain=1.15, wind=.62, flags=3, gate=.55, puddle=.9),
    'after': Day(lt.GOLDEN, ('#141c44', '#5a4a5e', '#f0b862'), ('#232c58', '#a26a52'), '#4a3440', '#2c2030', ('#40281e', '#180e0c'), rain=0, wind=.10, flags=3, gate=1.6, puddle=.9),
}


def day_mix(a, b, k):
    if k <= 0:
        return DAYS[a]
    if k >= 1:
        return DAYS[b]
    p, q = DAYS[a], DAYS[b]
    m = lambda u, v: tuple(mix(i, j, k) for i, j in zip(u, v))
    n = lambda u, v: u + (v - u) * k
    return Day(lt.blend(p.L, q.L, k), m(p.sky, q.sky), m(p.cloud, q.cloud), mix(p.hill, q.hill, k), mix(p.castle, q.castle, k), m(p.ground, q.ground), n(p.rain, q.rain),
               n(p.wind, q.wind), n(p.fog, q.fog), q.sun if k > .5 else p.sun, q.flags if k > .5 else p.flags, n(p.gate, q.gate), n(p.puddle, q.puddle),
               q.clouds if k > .5 else p.clouds, n(p.stars, q.stars))


# ---------------------------------------------------------------- sky
@lru_cache(maxsize=64)
def cloud_path(seed, x, y, k, flat=1.0):
    r = random.Random(seed)
    pts = []
    n = 9
    for i in range(n):
        pts.append((x + (i - (n - 1) / 2) * 96 * k + r.uniform(-22, 22) * k, y + r.uniform(-34, 26) * k * flat, r.uniform(78, 138) * k, r.uniform(44, 76) * k * flat))
    p = oval(*pts[0])
    for q in pts[1:]:
        p = union(p, oval(*q))
    return p


def _near_light(x, y, r, colour, a):
    """Paint that is strong near the light and dies away from it."""
    p = sk.Paint(AntiAlias=True)
    p.setShader(sk.GradientShader.MakeRadial(sk.Point(x, y), r, [c4(colour, a).toColor(), c4(colour, a * .45).toColor(), c4(colour, a * .10).toColor()], [0, .45, 1]))
    return p


def sky(c, cam, d, t=0.0, bolt=0.0, bolt_at=(330, 160), key='sky'):
    wash(c, (-200, -200, W + 400, H + 400), [(0, d.sky[0], 1), (.34, d.sky[1], 1), (.60, d.sky[2], 1), (1, d.sky[2], 1)])
    if d.stars:
        r = random.Random(8)
        with Layer(c, cam, 40):
            for _ in range(70):
                fill(c, circle(r.uniform(-60, 1140), r.uniform(0, 800), r.uniform(1.4, 3.4)), '#dfe8ff', r.uniform(.25, .85) * d.stars)
    if d.sun:
        x, y, r, col, a = d.sun
        with Layer(c, cam, 30):
            glow(c, x, y, r * 6, col, .55 * a)
            fill(c, circle(x, y, r), col, .95 * a + .05)
    lx, ly = (bolt_at[0] - 30, bolt_at[1] + 260) if bolt > .02 or not d.sun else d.sun[:2]
    low = d.sun and d.sun[1] > 700                                       # a low sun lights the clouds from below
    for D, col, sets in ((16, d.cloud[1], ((1, 240, 330, 1.25), (2, 860, 230, 1.45), (3, 620, 560, .95), (9, 60, 640, .8))),
                         (10, d.cloud[0], ((4, 930, 470, 1.35), (5, 90, 150, 1.5), (6, 520, 70, 1.6), (7, 1130, 180, 1.2)))):
        drift = (t * 26 * (1 + 2 * d.wind)) * (10 / D)
        ox = -drift % 240 - 120
        edge = d.L.rim if (d.rain > .5 or not d.sun) else mix(d.sky[2], '#ffffff', .25)
        with Layer(c, cam, D):
            for seed, x, y, k in sets:
                if seed not in d.clouds:
                    continue
                p = cloud_path(seed, x, y, k, .9)
                with G(c, ox, 0):
                    fill(c, p, col, .94)
                    with Clip(c, p):
                        up = 1 if (low or bolt > .02 or d.rain > .5) else -1
                        c.drawPath(minus(p, moved(p, 10, -34 * up)), _near_light(lx - ox, ly, 900, mix(col, edge, .55), .34 + .5 * bolt))
                        c.drawPath(minus(p, moved(p, 4, -9 * up)), _near_light(lx - ox, ly, 760, edge, .30 + .62 * bolt))
        if D == 16 and bolt > 0:
            lightning(c, cam, bolt_at[0], bolt_at[1], bolt)
    if d.fog:
        wash(c, (-200, 300, W + 400, 900), [(0, d.sky[2], 0), (.7, d.sky[2], .75), (1, d.sky[2], .9)])


@lru_cache(maxsize=16)
def bolt_paths(seed):
    r = random.Random(seed)
    def run(x, y, y2, step, sway, lean):
        pts = [(x, y)]
        while y < y2:
            y += r.uniform(.6, 1.3) * step
            x += r.uniform(-sway, sway) + lean
            pts.append((x, y))
        return pts
    main = run(0, 0, 900, 74, 58, -10)
    arms = []
    for i in (2, 4, 6, 8):
        if i < len(main):
            x, y = main[i]
            arms.append(run(x, y, y + r.uniform(180, 330), 52, 34, r.choice((-34, 34, -44))))
    return main, arms


def lightning(c, cam, x, y, a, seed=5):
    main, arms = bolt_paths(seed)
    with Layer(c, cam, 15):
        glow(c, x - 40, y + 330, 900, '#dfe7ff', .75 * a)
        with G(c, x, y):
            for pts, w in [(main, 13)] + [(p, 5) for p in arms]:
                p = poly(pts, False)
                line(c, p, '#cfdcff', w * 4.2, .30 * a, blur=9)
                line(c, p, '#fffdf4', w * (.55 + .45 * a), min(1, a * 1.3))


# ---------------------------------------------------------------- far land and the castle
def hills(c, cam, d, t=0.0):
    with Layer(c, cam, 11):
        fill(c, P('M-900 1010 C-560 900 -300 940 -80 960 C140 980 330 880 560 912 C800 946 960 890 1240 930 C1500 960 1800 930 2000 960 V2200 H-900 Z'), mix(d.hill, d.sky[2], .52 + .3 * d.fog))
    with Layer(c, cam, 8):
        p = P('M-900 1040 C-600 980 -300 1010 0 1000 C260 990 420 1010 640 984 C860 960 1100 990 1400 1010 C1600 1020 1800 1000 2000 1020 V2200 H-900 Z')
        fill(c, p, mix(d.hill, d.sky[2], .28 + .4 * d.fog))
        r = random.Random(3)
        for i in range(46):                                              # far trees
            x = -880 + i * 62 + r.randint(-18, 18)
            h = r.randint(26, 58)
            fill(c, P(f'M{x - 15} 1014 L{x} {1006 - h} L{x + 15} 1014 Z'), mix(d.hill, d.sky[2], .20 + .4 * d.fog))


GATE_X, GATE_Y, GATE_W, GATE_H = 540 + (POST - 540) / 6, 1022, 58, 92      # the gate stands exactly behind the post, six times as far


def gate_path(grow=0):
    x, y, w, h = GATE_X, GATE_Y, GATE_W / 2 + grow, GATE_H + grow
    return P(f'M{x - w:.1f} {y} V{y - h * .55:.1f} C{x - w:.1f} {y - h * .86:.1f} {x - w * .4:.1f} {y - h:.1f} {x:.1f} {y - h - 6:.1f} C{x + w * .4:.1f} {y - h:.1f} {x + w:.1f} {y - h * .86:.1f} {x + w:.1f} {y - h * .55:.1f} V{y} Z')


@lru_cache(maxsize=2)
def castle_path():
    x, y = GATE_X, GATE_Y
    out = rect(x - 262, y - 128, 524, 150)
    def tower(cx, w, h, roof=0):
        nonlocal out
        out = union(out, rect(cx - w / 2, y - h, w, h + 20))
        n = max(3, round(w / 17))
        cw = w / (2 * n - 1)
        if roof:
            out = union(out, poly([(cx - w / 2 - 7, y - h + 2), (cx, y - h - roof), (cx + w / 2 + 7, y - h + 2)]))
        else:
            out = union(out, rect(cx - w / 2 - 5, y - h - 8, w + 10, 14))
            for i in range(n):
                out = union(out, rect(cx - w / 2 + 2 * i * cw, y - h - 20, cw, 14))
    for i in range(18):
        out = union(out, rect(x - 262 + i * 30, y - 140, 16, 14))
    tower(x - 58, 44, 214)
    tower(x + 58, 44, 214)
    tower(x - 168, 62, 268)
    tower(x + 170, 58, 246, roof=92)
    tower(x - 262, 52, 190, roof=78)
    tower(x + 268, 54, 176)
    tower(x + 8, 74, 330)
    tower(x - 104, 34, 310, roof=66)
    tower(x + 112, 30, 300, roof=70)
    return out


FLAGS = (('sun', -168, -250, VERM), ('stag', 170, -196, VERD), ('tower', 8, -300, '#e9c878'))


def castle(c, cam, d, t=0.0, hole=False, glow_gate=None, close=0.0):
    g = d.gate if glow_gate is None else glow_gate
    with Layer(c, cam, 6) as _:
        far = .16 + .60 * d.fog
        body = castle_path()
        col = mix(d.castle, d.sky[2], far)
        x, y = GATE_X, GATE_Y
        if g > 0 and not hole:
            fill(c, gate_path(), mix('#2a1408', '#ffcf73', min(1, g)))
        shape = minus(body, gate_path()) if hole else body
        fill(c, shape, col)
        with Clip(c, shape):
            fill(c, minus(body, moved(body, 7, 4)), mix(col, d.L.lit('#8a90ac'), .42 * (1 - d.fog * .7)))
            wash(c, (x - 400, y - 150, 800, 180), [(0, d.sky[2], 0), (1, d.sky[2], .42 + .3 * d.fog)])
        for wx, wy in ((-168, -190), (-168, -140), (8, -246), (8, -196), (170, -172), (-58, -164), (58, -164), (-262, -132)):
            fill(c, rect(x + wx - 3, y + wy, 6, 14, 3), '#ffcf73', (.25 + .6 * min(1, d.gate)) * (1 - .7 * d.fog))
        if not hole:
            fill(c, gate_path(4), mix(col, '#05060c', .35))
            fill(c, gate_path(), mix('#1a0e08', '#ffc868', min(1, g)))
            if g > .5:
                with Clip(c, gate_path()):
                    wash(c, (x - 40, y - 110, 80, 112), [(0, '#8a4a18', .55), (.6, '#ffd98a', 0), (1, '#fff0c4', .7)])
            if g < 1.2:                                                  # bars of the gate
                with Clip(c, gate_path()):
                    for i in range(-3, 4):
                        line(c, P(f'M{x + i * 9:.1f} {y - 110} V{y}'), mix(col, '#05060c', .5), 2.4)
                    for i in range(6):
                        line(c, P(f'M{x - 40:.1f} {y - 10 - i * 16} H{x + 40:.1f}'), mix(col, '#05060c', .5), 2.4)
            glow(c, x, y - 40, 170, '#ffc868', .34 * min(1.4, g))
        for i, (name, fx, fy, fc) in enumerate(FLAGS):                    # one more kingdom arrives as the days pass
            if i < d.flags:
                sw = 5 * math.sin(t * (2.2 + 3 * d.wind) + i * 2)
                fcol = mix(d.L.lit(fc), d.sky[2], .10 + .5 * d.fog)
                X, Y = x + fx, y + fy
                fill(c, P(f'M{X - 15} {Y} H{X + 15} C{X + 15 + sw} {Y + 26} {X + 15 - sw} {Y + 52} {X + 15 + sw * .6} {Y + 82} L{X + sw * .6} {Y + 68} L{X - 15 + sw * .6} {Y + 82} C{X - 15 - sw} {Y + 52} {X - 15 + sw} {Y + 26} {X - 15} {Y} Z'), fcol)
                fill(c, circle(X + sw * .2, Y + 34, 7), mix(d.L.lit(LEAF if fc != '#e9c878' else VERM), d.sky[2], .10 + .5 * d.fog))


# ---------------------------------------------------------------- field between the castle and the post
@lru_cache(maxsize=8)
def tufts(seed, n, x0, x1, y, hmin, hmax):
    r = random.Random(seed)
    p = sk.Path()
    for _ in range(n):
        x = r.uniform(x0, x1)
        for k in range(r.randint(3, 6)):
            h, l = r.uniform(hmin, hmax), r.uniform(-.5, .2)
            w = h * .07
            q = P(f'M{x - w:.1f} {y + 6:.1f} Q{x + l * h * .3:.1f} {y - h * .6:.1f} {x + l * h:.1f} {y - h:.1f} Q{x + l * h * .4 + w:.1f} {y - h * .5:.1f} {x + w:.1f} {y + 6:.1f} Z')
            p.addPath(q)
            x += r.uniform(-10, 14)
    return p


def field(c, cam, d, t=0.0):
    """Layers that the camera has already passed are left out."""
    if cam.z > 4.0:
        return
    with Layer(c, cam, 4.2):
        fill(c, P('M-1200 1070 C-700 1010 -300 1060 60 1040 C420 1020 700 1066 1100 1040 C1500 1020 1900 1050 2300 1040 V2600 H-1200 Z'), mix(d.ground[0], d.sky[2], .30 + .34 * d.fog))
        for i, (x, h, col) in enumerate(((742, 66, VERM), (838, 50, ULTRA), (930, 72, '#e9c878'), (118, 54, VERD), (24, 64, VERM))):      # tents of the guests
            if i < d.flags * 2 - 1:
                cc = mix(d.L.lit(col), mix(d.ground[0], d.sky[2], .3), .42 + .4 * d.fog)
                fill(c, P(f'M{x - h * .7} 1052 L{x} {1048 - h} L{x + h * .7} 1052 Z'), mix(cc, '#05060c', .35))
                fill(c, P(f'M{x - h * .7} 1052 L{x} {1048 - h} L{x - h * .1} 1052 Z'), cc)
                line(c, P(f'M{x} {1048 - h} v-16'), cc, 2)
    if cam.z > 2.42:
        return
    with Layer(c, cam, 2.6):
        g = mix(d.ground[0], d.sky[2], .16 + .26 * d.fog)
        fill(c, P('M-1600 1124 C-900 1080 -400 1120 100 1104 C500 1090 800 1126 1200 1104 C1700 1080 2100 1110 2700 1104 V3000 H-1600 Z'), g)
        dk = mix(g, '#05060c', .42)
        for i in range(-9, 26):                                          # fence
            x = i * 92 + (13 if i % 3 else -9)
            line(c, P(f'M{x} 1130 L{x + (i % 4 - 1.5) * 3} {1046 + (i * 37) % 17}'), dk, 9)
        line(c, P('M-900 1076 C-300 1070 400 1084 1000 1072 C1500 1066 1900 1080 2400 1074'), dk, 7)
        line(c, P('M-900 1102 C-300 1098 400 1108 1000 1098 C1500 1094 1900 1104 2400 1100'), dk, 6)
    if cam.z > 1.52:
        return
    with Layer(c, cam, 1.7):
        g = mix(d.ground[0], d.ground[1], .30)
        fill(c, P('M-1600 1262 C-800 1216 -200 1250 300 1236 C760 1222 1100 1260 1500 1240 C2000 1216 2300 1240 2800 1240 V3000 H-1600 Z'), mix(g, d.sky[2], .10 * d.fog))
        fill(c, tufts(11, 34, -900, 2200, 1246, 14, 34), mix(g, '#05060c', .25))
        if d.puddle:
            for x, y, w in ((60, 1300, 150), (640, 1322, 210), (980, 1290, 120), (-320, 1310, 160)):
                fill(c, oval(x, y, w, w * .075), mix(g, d.sky[2], .55 * d.puddle))


def ground(c, cam, d, t=0.0, ripples=True):
    """The ground he stands on. It moves with his feet, so he never slides."""
    if cam.z > 1.10:
        return
    with Layer(c, cam, 1.25):
        g = mix(d.ground[0], d.ground[1], .55)
        fill(c, P('M-1400 1452 C-700 1410 -200 1446 260 1430 C700 1416 1000 1452 1400 1432 C1800 1416 2200 1440 2600 1436 V3600 H-1400 Z'), g)
        fill(c, tufts(12, 30, -700, 1900, 1438, 18, 44), mix(g, '#05060c', .3))
    if cam.z > .90:
        return
    with Layer(c, cam, 1.0):
        g = mix(d.ground[0], d.ground[1], .82)
        fill(c, P('M-1200 1580 C-500 1544 0 1566 420 1556 C760 1548 1100 1574 1500 1562 C1900 1550 2200 1570 2400 1566 V4000 H-1200 Z'), g)
        fill(c, P('M-1200 1580 C-500 1544 0 1566 420 1556 C760 1548 1100 1574 1500 1562 C1900 1550 2200 1570 2400 1566 V1576 C1900 1560 1500 1572 1100 1584 C760 1560 420 1566 0 1576 C-500 1556 -900 1580 -1200 1590 Z'), mix(g, d.L.rim, .34), .8)
        if d.puddle:
            for i, (x, y, w) in enumerate(((470, 1650, 190), (930, 1696, 230), (90, 1712, 170), (-260, 1660, 180), (1330, 1650, 190))):
                p = smooth([(x - w, y), (x - w * .5, y - w * .10), (x + w * .1, y - w * .085), (x + w * .7, y - w * .11), (x + w, y + 2), (x + w * .5, y + w * .10), (x - w * .3, y + w * .09)], True, .9)
                fill(c, p, mix(g, d.sky[2], .62 * d.puddle))
                with Clip(c, p):
                    fill(c, moved(p, 6, 9), mix(g, d.sky[1], .55 * d.puddle))
                    if ripples and d.rain > .2:
                        r = random.Random(i)
                        for j in range(7):
                            u = (t * 1.7 + r.random()) % 1
                            line(c, oval(x + r.uniform(-w, w) * .8, y + r.uniform(-w, w) * .05, 40 * u, 8 * u), d.L.rim, 2.4, .6 * (1 - u) * min(1, d.rain))


def front(c, cam, d, t=0.0, D=.62):
    """Dark grass and mud close to the lens. It melts away when the camera comes nearer than it stands."""
    a = clamp((D - cam.z - .26) / .22)
    if a <= 0:
        return
    with Layer(c, cam, D):
        with G(c, 0, 0, blur=5, alpha=a):
            col = mix(d.ground[1], '#05060c', .45)
            fill(c, P('M-1200 1800 C-500 1752 100 1790 560 1776 C980 1764 1500 1800 2400 1776 V4200 H-1200 Z'), col)
            fill(c, tufts(21, 20, -900, 2000, 1786, 44, 120), col)


def haze(c, d, y, a, h=260):
    """Air between two layers."""
    wash(c, (-200, y - h, W + 400, h * 2), [(0, d.L.haze, 0), (.5, d.L.haze, a), (1, d.L.haze, 0)])


# ---------------------------------------------------------------- rain, in four depths
@lru_cache(maxsize=8)
def _drops(seed, n):
    r = np.random.default_rng(seed)
    return r.random(n), r.random(n), r.random(n)


def rain(c, d, t, layer, a=1.0, still=0.0, colour=None, flash=0.0, free=None):
    """layer 0 far .. 3 near the lens. t is the clock of the rain: slow it down and the drops hang in the air.
    free: (x, y, radius), a face that no near drop may cross."""
    if d.rain * a <= .02:
        return
    n, ln, w, sp, al = ((260, 44, 1.6, 1500, .30), (150, 96, 2.6, 2300, .42), (70, 170, 4.0, 3300, .46), (16, 420, 9.0, 5200, .26))[layer]
    n = int(n * min(1.25, d.rain))
    x, y, s = _drops(50 + layer, 400)
    x, y, s = x[:n], y[:n], s[:n]
    slant = d.wind * .85 + .04
    period = H + 700
    v = sp * (.82 + .36 * s)
    Y = (y * period + t * v) % period - 350
    X = (x * (W + 1000) - 200 - (Y + 350) * slant) % (W + 500) - 250
    L = ln * (.7 + .6 * s) * (1 - .86 * still) + 6 * still
    if free and layer >= 2:
        mx, my = X - L * slant * .5 - free[0], Y + L * .5 - free[1]
        keep = (np.abs(mx + my * slant) > free[2]) | (np.abs(my) > free[2] + L * .5)
        X, Y, L = X[keep], Y[keep], L[keep]
        n = len(X)
        if not n:
            return
    seg = np.empty((n * 2, 2), np.float32)
    seg[0::2, 0], seg[0::2, 1] = X, Y
    seg[1::2, 0], seg[1::2, 1] = X - L * slant, Y + L
    p = ink(colour or d.L.rim, min(1, (al + .5 * flash) * a * min(1, d.rain)), stroke=w * (1 + .5 * still))
    if layer == 3:
        p.setMaskFilter(sk.MaskFilter.MakeBlur(sk.kNormal_BlurStyle, 4))
    c.drawPoints(sk.Canvas.kLines_PointMode, [sk.Point(float(a_), float(b_)) for a_, b_ in seg], p)


# ---------------------------------------------------------------- the post: one cut a day, seven cuts make a step
STEP = [(0, 54), (16, 54), (16, 42), (32, 42), (32, 30), (48, 30), (48, 18), (64, 18)]       # the stair on the post, in a box of 64. Put your own line here
CUT_Y = -1115                                                                               # height of the middle of the steps on the post, figure units
PK = POST_W / 64


def on_post(p):
    return (p[0] - 32) * PK, CUT_Y + (p[1] - 32) * PK


def cuts(n):
    """Places of the first n daily cuts, seven on each step, from low left to high right."""
    out = []
    for i in range(min(n, 28)):
        w, k = divmod(i, 7)
        (x0, y0), (x1, _) = STEP[w * 2], STEP[w * 2 + 1]
        x0, x1 = max(4.5, x0), min(59.5, x1)                             # the first and the last stroke stay clear of the edges
        out.append(on_post((x0 + (x1 - x0) * (k + .5) / 7, y0)))
    return out


@lru_cache(maxsize=4)
def post_path():
    w = POST_W / 2
    return P(f'M{-w} 30 L{-w - 4} -700 L{-w + 3} -1392 L{-w * .55} -1424 L{-w * .1} -1406 L{w * .35} -1430 L{w - 2} -1396 L{w + 3} -720 L{w} 30 Z')


WOOD = '#7a4a2a'


def post(c, cam, d, n=0, new=0.0, crack=0.0, open_=0.0, L=None, t=0.0, light=0.0, layer=True):
    """n finished cuts. new: the last one is still fresh. crack: the grain opens between the steps. open_: the two halves part."""
    L = L or d.L
    ctx = Layer(c, cam, 1.0) if layer else G(c)
    with ctx:
        with G(c, POST, GROUND, S):
            body = post_path()
            if open_ <= 0:
                _wood(c, L, body, n, new)
                _crack(c, L, body, crack, light)
            else:
                far = 4000
                upper = poly([on_post(p) for p in STEP] + [on_post((64 + 200, STEP[-1][1])), on_post((64 + 200, -far)), on_post((-200, -far)), on_post((-200, STEP[0][1]))])
                u = ease(open_)
                parts = ((both(body, upper), (-u * 520, -u * 300, -u * 16)), (minus(body, upper), (u * 300, u * 620, u * 7)))
                for draw in (lambda part: _wood(c, L, part, n, 0, whole=body), lambda part: _crack(c, L, body, 1, light, glow=.5 + .5 * clamp(open_ * 8), piece=part)):      # first both pieces of wood, then the light on both edges
                    for part, (dx, dy, rot) in parts:
                        with G(c, dx, dy + CUT_Y, 1, rot):
                            with G(c, 0, -CUT_Y):
                                draw(part)


def _tones(L):
    return L.lit(WOOD), L.mid(WOOD, .5), mix(L.shade(WOOD), '#05060c', .2)


def _wood(c, L, shape, n, new, whole=None):
    whole = whole or shape
    lit, mid, sh = _tones(L)
    pale = mix(L.lit('#e8c48e'), '#ffffff', .12)
    fill(c, shape, mid)
    with Clip(c, shape):
        w = POST_W / 2
        fill(c, rect(-w - 20, -1500, w * .62, 1700), lit)
        fill(c, P(f'M{w * .28} -1500 C{w * .20} -1200 {w * .40} -900 {w * .26} -560 C{w * .2} -300 {w * .36} 0 {w * .3} 100 H{w + 40} V-1500 Z'), sh)
        dk = mix(sh, '#000000', .35)
        for x, a in ((-104, .30), (-74, .5), (-38, .35), (4, .5), (38, .55), (72, .6), (100, .5)):              # grain
            line(c, P(f'M{x} -1440 C{x + 9} -1180 {x - 9} -930 {x + 5} -700 C{x + 12} -460 {x - 8} -200 {x + 4} 40'), dk, 4.5, a)
        line(c, P('M-30 -520 C-6 -560 22 -560 34 -520 C22 -486 -8 -486 -30 -520 Z M-14 -520 C-2 -540 12 -540 18 -520 C12 -504 -4 -504 -14 -520 Z'), dk, 4, .7)      # knot
        fill(c, minus(whole, moved(whole, 8, 4)), L.rim, .55)
        for y in (-1392, -1400):
            fill(c, rect(-w - 20, y, POST_W + 40, 10), L.rim, .12)
        # iron band near the ground
        fill(c, rect(-w - 20, -250, POST_W + 40, 54), mix(L.shade('#4a5060'), '#05060c', .2))
        fill(c, rect(-w - 20, -250, w * .9, 54), L.mid('#6a7286', .7))
    # the cuts
    pts = cuts(n)
    with Clip(c, shape):
        for i, (x, y) in enumerate(pts):                                 # one stroke a day, seven strokes make a step
            fresh = new if i == n - 1 else 0
            h, wd_ = 38 + 16 * fresh, 3.6 + 4.6 * fresh
            q = poly([(x + 12 - wd_, y - h), (x + 12 + wd_ + 1, y - h - 5), (x - 11 + wd_, y + h), (x - 11 - wd_, y + h + 3)])
            fill(c, moved(q, -3.4 - 2 * fresh), mix(sh, '#000000', .6))
            fill(c, q, pale if fresh or i > n - 3 else mix(pale, mid, .16))


BREAK = [None]                                                           # memory_scene.py: (how far the line has cracked, side cracks, light) while the wood gives way


@lru_cache(maxsize=2)
def side_cracks():
    """Thin cracks that run off the line, up and down the grain. Each is a list of points and the moment (0..1) when it starts."""
    r = np.random.default_rng(12)
    m = sk.PathMeasure(poly([on_post(p) for p in STEP], False), False)
    out = []
    for i in range(15):
        a = (i + .5) / 15
        q, _ = m.getPosTan(m.getLength() * (1 - a))
        x, y, way = q.x(), q.y(), 1 if i % 2 else -1
        pts = [(x, y)]
        for _ in range(int(r.integers(4, 8))):
            x += r.uniform(-15, 15)
            y += way * r.uniform(26, 62)
            pts.append((x, y))
        out.append((pts, a * .55))
    return out


def _sides(c, b, light, dark):
    for pts, a in side_cracks():
        k = clamp((b - a) / .45)
        if k <= 0:
            continue
        m = sk.PathMeasure(poly(pts, False), False)
        seg = sk.Path()
        m.getSegment(0, m.getLength() * k, seg, True)
        line(c, seg, dark, 6.5, cap='butt')
        if light > 0:
            line(c, seg, '#ffd27a', 13, .40 * light, blur=8, blend='screen')
            line(c, seg, '#fff3cf', 2.6, .9 * light, cap='butt')


def _crack(c, L, whole, crack, light, glow=1.0, piece=None):
    """The line that joins all his cuts. It opens, then light comes through it."""
    b = 1.0 if crack >= 1 else 0.0
    if BREAK[0]:
        crack, b, light = BREAK[0]
    if crack > 0:
        sh = _tones(L)[2]
        with Clip(c, whole):
            with Clip(c, piece or whole):                                # each half keeps its own side cracks
                _sides(c, b, light * glow, mix(sh, '#000000', .75))
            m = sk.PathMeasure(poly([on_post(p) for p in STEP], False), False)
            seg = sk.Path()
            m.getSegment(m.getLength() * (1 - clamp(crack)), m.getLength(), seg, True)       # it starts at the mark he just made
            line(c, seg, mix(sh, '#000000', .7), 12, cap='butt')
            if light > 0:
                line(c, seg, '#ffd27a', 26, .55 * light * glow, blur=12, blend='screen')
                line(c, seg, '#fff3cf', 8, light, cap='butt')
