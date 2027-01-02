"""Style "painted": warm evening light from the window. Hard two-tone painted shapes, brush marks, soft rim light, dust."""
import math
import random
from functools import lru_cache

import numpy as np
import skia as sk

import actors as A
import light as lt
from actors import BACK, EDGE, FRONT, TOP, Layer
from kit import (H, W, Clip, G, P, c4, circle, fill, finish, form, glow, limb, line, minus, mix, moved, oval, poly, rect,
                 smooth, union, wash)

# the evening sun comes in from the upper right, so it travels down and to the left
L = lt.Light(key='#ffd28a', amb='#6a3a52', gain=1.08, fill=.50, bleach=.08, rim='#ffe9b8', to=(-.85, .52), haze='#b86a4a')
TO = L.to


# ---------------------------------------------------------------- brush and light helpers
@lru_cache(maxsize=64)
def marks(seed, x0, y0, x1, y1, n, size, angle):
    """Short brush strokes, placed once."""
    r = random.Random(seed)
    light_, dark = sk.Path(), sk.Path()
    for _ in range(n):
        x, y = r.uniform(x0, x1), r.uniform(y0, y1)
        a = math.radians(angle + r.uniform(-16, 16))
        ln = size * r.uniform(.5, 1.6)
        p = light_ if r.random() < .5 else dark
        p.moveTo(x, y)
        p.quadTo(x + math.cos(a) * ln * .5 + r.uniform(-4, 4), y + math.sin(a) * ln * .5 + r.uniform(-4, 4), x + math.cos(a) * ln, y + math.sin(a) * ln)
    return light_, dark


def brush(c, path, seed, n=140, size=26, angle=-60, w=7, a=.07):
    b = path.getBounds()
    up, down = marks(seed, b.left(), b.top(), b.right(), b.bottom(), n, size, angle)
    with Clip(c, path):
        line(c, up, '#ffe2b0', w, a)
        line(c, down, '#2a0f22', w, a * 1.25)


def solid(c, path, base, deep=24, rim=True, rim_w=6, seed=1, strokes=110, core=True):
    """A thing in the room: shade colour, a lit side toward the window, a thin bright rim, brush marks."""
    lit, shade = L.lit(base), L.shade(base)
    fill(c, path, mix(shade, lit, .22))
    with Clip(c, path):
        if core:
            fill(c, minus(path, moved(path, -TO[0] * deep * 1.5, -TO[1] * deep * 1.5)), shade, .9)
        fill(c, minus(path, moved(path, TO[0] * deep * 2.2, TO[1] * deep * 2.2)), mix(shade, lit, .62))
        fill(c, minus(path, moved(path, TO[0] * deep, TO[1] * deep)), lit)
    if strokes:
        brush(c, path, seed, strokes)
    if rim:
        edge = minus(path, moved(path, TO[0] * rim_w, TO[1] * rim_w))
        fill(c, edge, L.rim, .95)


def haloed(c, path, a=.55, r=16):
    """Soft light that spills around the edge toward the window."""
    edge = minus(moved(path, -TO[0] * 9, -TO[1] * 9), path)
    fill(c, edge, '#ffb968', a, blur=r, blend='screen')


def soft(c, path, colour, a, blur, blend=None):
    fill(c, path, colour, a, blur=blur, blend=blend)


# ---------------------------------------------------------------- the room
WIN = (652, 262, 312, 392)


def sky(c, t):
    x, y, w, h = WIN
    with Clip(c, rect(x - 60, y - 60, w + 120, h + 120)):
        wash(c, (x - 60, y - 60, w + 120, h + 120), [(0, '#6b4a86', 1), (.42, '#d9746a', 1), (.68, '#ffab5e', 1), (.86, '#ffd98e', 1), (1, '#ffca78', 1)])
        glow(c, x + 214, y + 222, 260, '#ffd070', 1.0, inner='#ffffff')
        fill(c, circle(x + 214, y + 228, 44), '#fffbe4')
        glow(c, x + 214, y + 228, 100, '#fff0b0', .9, inner='#ffffff')
        for cx, cy, rx, ry, col in [(x + 40, y + 74, 120, 22, '#f2a266'), (x + 130, y + 62, 86, 27, '#f2a266'), (x + 260, y + 130, 130, 24, '#8a5590'),
                                    (x + 200, y + 116, 70, 24, '#8a5590'), (x + 70, y + 180, 110, 17, '#ffbe76'), (x + 310, y + 40, 100, 20, '#9a62a0')]:
            d = t * 5
            fill(c, union(oval(cx + d, cy, rx, ry), oval(cx + d - rx * .2, cy - ry * .7, rx * .5, ry)), col, .93)
        roof = poly([(x - 60, y + h + 60), (x - 60, y + 322), (x + 30, y + 322), (x + 30, y + 296), (x + 74, y + 270), (x + 116, y + 296),
                     (x + 116, y + 338), (x + 170, y + 338), (x + 170, y + 306), (x + 232, y + 306), (x + 232, y + 350), (x + 270, y + 324),
                     (x + 312, y + 300), (x + 380, y + 340), (x + 380, y + h + 60)])
        fill(c, roof, '#8e4a5c')
        for wx, wy in [(46, 320), (80, 320), (188, 326), (330, 340)]:
            fill(c, rect(x + wx, y + wy, 11, 15), '#ffe29a')
        fill(c, union(circle(x + 8, y + 372, 56), circle(x + 66, y + 392, 44), circle(x + 300, y + 384, 62)), '#59304a')


def frame(c):
    x, y, w, h = WIN
    outer = rect(x - 26, y - 26, w + 52, h + 52, 8)
    wood = minus(outer, rect(x, y, w, h))
    bars = union(rect(x + w / 2 - 9, y, 18, h), rect(x, y + h / 2 - 8, w, 16))
    fr = union(wood, bars)
    soft(c, moved(outer, -22, 24), '#2a1020', .45, 20)
    solid(c, fr, '#8a5a44', deep=6, rim_w=4, seed=2, strokes=60, core=False)
    line(c, rect(x - 2, y - 2, w + 4, h + 4), '#ffd594', 5, .9)
    sill = rect(x - 44, y + h + 22, w + 88, 26, 6)
    solid(c, sill, '#9a6648', deep=9, seed=3, strokes=30)


def dabs(c):
    """Soft, wide paint strokes on the wall."""
    r = random.Random(5)
    for _ in range(230):
        x, y = r.uniform(-150, 1230), r.uniform(-150, 1550)
        a = math.radians(r.uniform(-30, 25))
        ln = r.uniform(70, 170)
        p = sk.Path()
        p.moveTo(x, y)
        p.quadTo(x + math.cos(a) * ln * .5, y + math.sin(a) * ln * .5 - r.uniform(5, 28), x + math.cos(a) * ln, y + math.sin(a) * ln)
        light_ = r.random() < .5
        line(c, p, '#ffc890' if light_ else '#2a0c20', r.uniform(34, 62), .055 if light_ else .075, blur=7)


def wall(c, t):
    wash(c, (-200, -200, 1480, 2000), [(0, '#38202e', 1), (.3, '#74393a', 1), (.55, '#a05636', 1), (.78, '#5a2e34', 1), (1, '#2e1826', 1)])
    wash(c, (-200, -200, 1480, 2000), [(0, '#1e1024', .55), (.62, '#1e1024', 0), (1, '#1e1024', 0)], horizontal=True)
    glow(c, 800, 500, 760, '#ff9f45', .74)
    for q, a in (([(640, 690), (900, 690), (330, 1500), (-80, 1500)], .2),):
        soft(c, poly(q), '#ffa050', a, 26, 'screen')
    dabs(c)


def shelf(c):
    """Books and a plant on the left, a framed picture: the room of someone's home."""
    soft(c, rect(-70, 392, 420, 30), '#1c0a18', .55, 16)
    solid(c, rect(-80, 360, 410, 30, 6), '#7a4a38', deep=10, seed=6, strokes=30)
    x = -30
    for i, (w, h, col) in enumerate([(30, 132, '#33586a'), (24, 112, '#a8492f'), (36, 148, '#c58a3e'), (22, 120, '#4f6b4a'), (30, 138, '#6a3560'), (26, 100, '#c9b48a')]):
        b = rect(x, 360 - h, w, h, 4)
        solid(c, b, col, deep=7, rim_w=3, seed=10 + i, strokes=12)
        fill(c, rect(x + 3, 360 - h + 16, w - 6, 6), '#f4d99a', .55)
        x += w + 3
    book = moved(rect(0, -118, 28, 118, 4), x + 4, 360, r=17)
    solid(c, book, '#2f4d78', deep=7, rim_w=3, seed=18, strokes=10)
    pot = poly([(232, 300), (306, 300), (294, 360), (244, 360)])
    for i, (ex, ey) in enumerate([(206, 232), (238, 196), (280, 182), (320, 214), (338, 266), (200, 286)]):
        leaf = smooth([(269, 300), ((269 + ex) / 2 - 22, (300 + ey) / 2 - 8), (ex, ey), ((269 + ex) / 2 + 22, (300 + ey) / 2 + 8)], k=1)
        solid(c, leaf, '#54703c', deep=9, rim_w=3, seed=20 + i, strokes=8)
    solid(c, pot, '#b5643c', deep=14, rim_w=4, seed=27, strokes=16)
    soft(c, rect(58, 172, 172, 26), '#1c0a18', 0, 1)
    fr = rect(72, 92, 150, 118, 6)
    soft(c, moved(fr, -16, 18), '#1c0a18', .5, 12)
    solid(c, fr, '#8a5a3a', deep=6, rim_w=4, seed=28, strokes=12, core=False)
    inner = rect(86, 106, 122, 90)
    fill(c, inner, '#7d6a70')
    with Clip(c, inner):
        fill(c, circle(176, 136, 17), '#ffcf86')
        fill(c, smooth([(70, 210), (110, 150), (150, 184), (180, 160), (230, 210)], k=.8), '#4a3a58')


def curtain(c, t):
    s = 0
    cur = smooth([(982, 200), (1150, 196), (1170, 760), (1158, 1110), (1010 + s, 1100), (1040 + s, 860), (978, 640), (1006, 420)], k=.7)
    soft(c, moved(cur, -26, 16), '#2a0e1c', .4, 22)
    solid(c, cur, '#a8503c', deep=34, rim_w=7, seed=30, strokes=130)
    with Clip(c, cur):
        for i, x in enumerate([1034, 1086, 1136]):
            f = smooth([(x, 200), (x + 14, 520), (x - 22 + s, 860), (x + s, 1110), (x + 24 + s, 1110), (x + 8, 860), (x + 34, 520), (x + 20, 200)], k=.8)
            fill(c, f, '#4a1a2a', .5, blur=7)
            fill(c, moved(f, 22, 0), '#ff9a62', .3, blur=8)
    rod = rect(600, 196, 560, 14, 7)
    solid(c, rod, '#5a3a30', deep=4, rim_w=3, seed=31, strokes=0)


def floor(c):
    fl = poly([(-200, 1560), (1280, 1560), (1280, 2100), (-200, 2100)])
    wash(c, (-200, 1560, 1480, 540), [(0, '#4a2630', 1), (.4, '#3a1c2a', 1), (1, '#1f0f1e', 1)])
    fill(c, rect(-200, 1550, 1480, 16), '#2a1220', .8)
    for i, x in enumerate(range(-200, 1400, 190)):
        line(c, poly([(x, 1566), (540 + (x - 540) * 1.55, 2100)], False), '#1c0b18', 5, .55)
    brush(c, fl, 33, 260, 60, 6, 9, .06)
    # the window's light on the floor
    for dx in (0, 190):
        patch = poly([(690 + dx, 1610), (850 + dx, 1610), (690 + dx, 1930), (490 + dx, 1930)])
        soft(c, patch, '#ff9c4e', .34, 16, 'screen')
    rug = oval(380, 1760, 520, 96)
    fill(c, rug, '#6a2c36', .92)
    line(c, oval(380, 1760, 474, 76), '#c9874a', 8, .65)
    line(c, oval(380, 1760, 430, 60), '#3a1a2c', 10, .7)
    brush(c, rug, 34, 180, 30, 3, 6, .08)


def desk(c):
    # legs and the drawer box under the top
    soft(c, poly([(-60, 1300), (880, 1300), (820, 1700), (-60, 1700)]), '#12060f', .55, 46)
    for x0, x1 in ((64, 112), (826, 874)):
        soft(c, oval((x0 + x1) / 2 - 30, 1668, 72, 14), '#0c030a', .7, 9)
        solid(c, poly([(x0, 1320), (x1, 1320), (x1 - 8, 1668), (x0 + 8, 1668)]), '#6a3a2c', deep=12, rim_w=4, seed=40, strokes=30)
    box = rect(560, 1322, 280, 168, 8)
    solid(c, box, '#7a442e', deep=14, seed=41, strokes=60)
    line(c, rect(578, 1340, 244, 132, 6), '#3a1a18', 4, .6)
    fill(c, rect(668, 1394, 70, 13, 6), '#e0a460')
    top = poly([(-200, BACK), (EDGE - 8, BACK), (EDGE + 8, FRONT), (-200, FRONT)])
    front = poly([(-200, FRONT), (EDGE + 8, FRONT), (EDGE + 6, 1326), (-200, 1326)])
    fill(c, top, L.lit('#9a5c38'))
    with Clip(c, top):
        wash(c, (-200, BACK, 1130, FRONT - BACK), [(0, '#3a1420', .65), (.55, '#3a1420', .2), (1, '#3a1420', 0)], horizontal=True)
        glow(c, 800, 1225, 300, '#ffcf80', .65, ry=60)
    r = random.Random(42)
    with Clip(c, top):
        for i in range(30):
            y = r.uniform(BACK + 4, FRONT - 4)
            x = r.uniform(-100, 860)
            line(c, P(f'M{x} {y} q{r.uniform(40,90)} {r.uniform(-4,4)} {r.uniform(120,240)} 0'), '#5a2a1c', r.uniform(1.5, 3.5), .5)
    wash(c, (-200, FRONT, 1122, 60), [(0, L.shade('#9a5c38'), 1), (1, '#2e1420', 1)]) if False else None
    fill(c, front, mix(L.shade('#9a5c38'), L.lit('#9a5c38'), .2))
    brush(c, front, 43, 90, 60, 0, 5, .09)
    line(c, poly([(-200, FRONT + 1), (EDGE + 7, FRONT + 1)], False), '#ffd9a0', 5, .9)
    line(c, poly([(EDGE - 8, BACK), (EDGE + 7, FRONT), (EDGE + 5, 1325)], False), '#ffe4b0', 6, .95)


def contact(c, x, y, rx, ry=13, a=.6):
    """The dark under a thing, and its longer shadow away from the window."""
    soft(c, oval(x - rx * .55, y + 4, rx * 1.35, ry * 1.2), '#2a0a18', a * .6, 12)
    soft(c, oval(x, y, rx, ry * .7), '#1a0410', a, 6)


def laptop(c, s):
    contact(c, 300, TOP + 2, 190, 18, .75)
    lid = poly([(88, 966), (420, 960), (462, 1224), (132, 1230)])
    base = poly([(120, 1226), (470, 1220), (486, 1238), (134, 1246)])
    haloed(c, lid, .35)
    solid(c, lid, '#8d8f9c', deep=26, rim_w=7, seed=50, strokes=50)
    solid(c, base, '#70707e', deep=5, rim_w=3, seed=51, strokes=0)
    soft(c, oval(276, 1096, 30, 30), '#ffe6c0', .28, 5, 'screen')


# ---------------------------------------------------------------- the person
def person(c, s):
    p = A.person(s)
    skin = '#e8ab86'
    dx, dy, hx, hy = p['dx'], p['dy'], p['hx'], p['hy']
    haloed(c, union(p['torso'], p['hair'], p['face'], p['neck']), .6, 22)
    solid(c, p['torso'], '#4f78b6', deep=30, rim_w=7, seed=61, strokes=200)
    with Clip(c, p['torso']):
        for x0, k, off in ((226, -1, p['l']), (430, 1, p['r'])):
            fold = P(f'M{x0+dx} {950+dy+off} Q{x0+k*34} 1050 {x0+k*22} 1120 Q{x0+k*6} 1170 {x0-k*40} 1190')
            line(c, fold, '#232452', 16, .6, blur=4)
            line(c, moved(fold, 9, -4), '#ffd9a0', 4, .4 if k > 0 else .14, blur=1)
    solid(c, p['neck'], '#d29474', deep=16, rim=False, seed=60, strokes=0)
    with Clip(c, p['neck']):
        soft(c, moved(p['face'], -8, 24), '#4a1c2c', .6, 7)
        fill(c, minus(p['neck'], moved(p['neck'], -9, 4)), L.rim, .8)
    collar = P(f"M{285+dx} {853+dy} Q{324+dx} {888+dy} {363+dx} {853+dy}")
    line(c, collar, L.shade('#3a5c94'), 14)
    line(c, moved(collar, 0, 6), '#9ab8e0', 3, .6)
    solid(c, p['ears'], '#d59470', deep=10, rim_w=4, seed=63, strokes=0)
    face = p['face']
    dark = mix(L.shade(skin), L.lit(skin), .22)
    fill(c, face, L.lit(skin))
    with Clip(c, face):
        # the window is on the right: one big soft shadow on the left half of the face
        half = smooth([(hx - 200, hy - 200), (hx - 30, hy - 120), (hx - 58, hy - 20), (hx - 36, hy + 44), (hx - 56, hy + 90),
                       (hx + 6, hy + 128), (hx - 40, hy + 190), (hx - 200, hy + 190)], k=.7)
        soft(c, half, dark, .72, 9)
        soft(c, minus(face, moved(face, 34, -20)), dark, .65, 8)
        soft(c, oval(hx + 70, hy + 40, 44, 30), '#fff0c8', .45, 14, 'screen')
        for ex, a in ((-70, .3), (72, .34)):
            soft(c, oval(hx + ex + s['turn'] * 9, hy + 46, 27, 15), '#d8503c', a, 10)
        soft(c, moved(p['hair'], -8, 14), '#5a2430', .45, 7)
    brush(c, face, 64, 36, 20, -55, 9, .03)
    fill(c, minus(face, moved(face, TO[0] * 8, TO[1] * 8)), '#fff0cc', .95)
    e = A.eyes(s, p)
    for x, y, rx, ry in e['eyes']:
        white = oval(x, y, rx, ry)
        soft(c, oval(x, y - 4, rx + 5, ry + 4), '#8a4438', .24, 6)
        fill(c, white, '#f6e6d4')
        with Clip(c, white):
            px, py = x + e['pupil'][0], y + e['pupil'][1]
            fill(c, circle(px, py, e['pr'] + 2), '#5a3020')
            fill(c, circle(px, py, e['pr'] - 4), '#1c0c14')
            fill(c, circle(px + 4, py - 5, 4), '#fff8ec')
            cut = y - ry + 2 * ry * e['lid']
            fill(c, rect(x - rx - 4, y - ry - 6, rx * 2 + 8, cut - y + ry + 6), mix(L.lit(skin), L.shade(skin), .12))
            soft(c, rect(x - rx - 4, cut, rx * 2 + 8, 7), '#8a4a48', .3, 3)
        cut = y - ry + 2 * ry * e['lid']
        half_w = rx * math.sqrt(max(.2, 1 - ((cut - y) / ry) ** 2)) + 1
        if e['lid'] < .2:
            line(c, P(f'M{x-rx-1} {y-5} C{x-rx*.8} {y-ry*1.36} {x+rx*.8} {y-ry*1.36} {x+rx+1} {y-5}'), '#57282a', 5, .8)
        else:
            line(c, P(f'M{x-half_w} {cut} Q{x} {cut - 4} {x+half_w} {cut}'), '#57282a', 5, .92)
    fx, fy, by, sh = e['fx'], e['fy'], e['brow_y'], s['shock']
    for x0, x1, lift in ((fx - 76, fx - 22, -1), (fx + 22, fx + 76, 1)):
        brow = limb([(x0, by + (7 if lift < 0 else 1) - 3 * sh), ((x0 + x1) / 2, by - 6 - 3 * sh), (x1, by + (1 if lift < 0 else 7) - 3 * sh)], [4.5, 6.5, 4.5])
        fill(c, brow, '#3a2028', .95)
    nose = smooth([(fx + 2, fy + 8), (fx - 12, fy + 40), (fx + 4, fy + 48), (fx + 14, fy + 42), (fx + 4, fy + 34)], k=.9)
    fill(c, nose, dark, .75, blur=1.5)
    soft(c, oval(fx + 10, fy + 30, 6, 13), '#fff0cc', .6, 4, 'screen')
    mx, my, mw, mh = e['mouth']
    if sh > .08:
        m = oval(mx, my + 3, mw, mh)
        fill(c, m, '#54181f')
        with Clip(c, m):
            fill(c, oval(mx, my + mh + 2, mw * .95, mh * .6), '#b85252')
        line(c, m, '#a85a4c', 4, .9)
    else:
        line(c, P(f'M{mx-20} {my-1} Q{mx} {my+9} {mx+20} {my-4}'), '#8a3a34', 6, .95)
        soft(c, oval(mx, my + 13, 14, 4), '#fff0cc', .5, 3, 'screen')
    # hair in big painted masses
    hair = p['hair']
    T = s['turn'] * 12
    fill(c, hair, '#38232c')
    with Clip(c, hair):
        def mass(pts, colour, a=1.0, blur=1.2):
            fill(c, smooth([(hx + x, hy + y) for x, y in pts], k=.9), colour, a, blur=blur)
        mass([(-150, -20), (-150, -110), (-90, -160), (-70, -120), (-106, -80), (-106, -20)], '#1f1220')
        mass([(-84, -128), (-20, -186), (60, -176), (20, -150), (-30, -120), (-70 + T, -66), (-104, -74)], '#543038')
        mass([(-6, -148), (64, -180), (122, -140), (100, -130), (52, -112), (30 + T, -70), (12 + T, -96)], '#76443a')
        mass([(70, -150), (132, -134), (158, -60), (132, 6), (124, -62), (104, -104)], '#935640')
        mass([(34, -170), (78, -182), (122, -140), (90, -146)], '#c07c50', .95)
        mass([(-52, -150), (-6, -176), (34, -172), (-2, -160), (-34, -138)], '#8a5450', .9)
    fill(c, minus(hair, moved(hair, TO[0] * 7, TO[1] * 7)), L.rim, .9)


# ---------------------------------------------------------------- the cat
ORANGE, CREAM, STRIPE = '#ee8a2e', '#ffe0b0', '#b4501c'


def fur(c, path, seed, deep=22, rim_w=6, angle=70, n=130, base=ORANGE):
    solid(c, path, base, deep=deep, rim=False, seed=seed, strokes=0)
    brush(c, path, seed, n, 17, angle, 3.5, .17)
    fill(c, minus(path, moved(path, TO[0] * rim_w, TO[1] * rim_w)), L.rim, .96)


def tufts(c, path, seed, n, colour, ln=13):
    """Short hairs that stick out of the lit edge."""
    m = sk.PathMeasure(path, True)
    total = m.getLength()
    r = random.Random(seed)
    cx, cy = path.getBounds().centerX(), path.getBounds().centerY()
    for i in range(n):
        pos, tan = m.getPosTan(total * (i + r.random()) / n)
        x, y = pos.x(), pos.y()
        nx, ny = x - cx, y - cy
        d = math.hypot(nx, ny) or 1
        if (nx * -TO[0] + ny * -TO[1]) / d < .2:
            continue
        line(c, poly([(x - nx / d * 4, y - ny / d * 4), (x + nx / d * ln * r.random() + 3, y + ny / d * ln * r.random() + 4)], False), colour, 3.5, .9)


def cat(c, s):
    k = A.cat(s)
    contact(c, 585, TOP + 2, 150, 17, .7)
    haloed(c, union(k['body'], k['head'], k['ears']), .55, 16)
    # tail
    soft(c, moved(k['tail'], -10, 9), '#3a1018', .45, 8)
    fur(c, k['tail'], 70, 13, 6, 20, 70)
    with Clip(c, k['tail']):
        for x, y, r in [(436, 1226, 15), (378, 1180, 15), (364, 1122, 14)]:
            line(c, poly([(x - 34, y - 14), (x + 34, y + 14)] if y > 1190 else [(x - 36, y + 8), (x + 36, y - 8)], False), STRIPE, r, .75)
        fill(c, circle(k['tip'][0], k['tip'][1], 34), '#ffd9a4', .85, blur=4)
    fur(c, k['body'], 71, 40, 7, 78, 320)
    chest = smooth([(557, 966), (633, 964), (655, 1044), (627, 1130), (593, 1180), (557, 1110), (533, 1030)], k=.9)
    with Clip(c, k['body']):
        soft(c, chest, L.lit(CREAM), .92, 9)
        for i, (x, y) in enumerate([(481, 1056), (473, 1100), (687, 1076), (699, 1128)]):
            d = 1 if x < 565 else -1
            fill(c, smooth([(x - 14 * d, y - 8), (x + 34 * d, y + 4), (x + 62 * d, y + 22), (x + 26 * d, y + 20), (x - 14 * d, y + 14)], k=.6), L.shade(STRIPE), .75)
        soft(c, oval(591, 978, 112, 28), '#5a1c14', .5, 11)
    brush(c, chest, 72, 70, 20, 88, 3, .2)
    fur(c, k['haunch'], 73, 24, 6, 40, 100)
    soft(c, moved(k['leg'], -9, 6), '#3a1018', .45, 7)
    fur(c, k['leg'], 74, 15, 5, 86, 60)
    fur(c, k['foot_back'], 75, 8, 4, 10, 20, base='#f9b060')
    for x in (606, 624):
        line(c, P(f'M{x} 1224 q3 8 0 16'), '#8a3a1a', 4, .8)
    # head
    fur(c, k['ears'], 76, 13, 6, -80, 50)
    for i, ear in enumerate(k['inner']):
        fill(c, ear, L.lit('#e8786a'), .95)
        brush(c, ear, 77 + i, 14, 14, -90, 3, .2)
    hx, hy = k['hx'], k['hy']
    fur(c, k['head'], 78, 30, 7, -75, 220)
    tufts(c, k['head'], 79, 90, '#ffe2a8', 15)
    tufts(c, k['body'], 80, 80, '#ffd596', 13)
    with Clip(c, k['head']):
        for dx in (-30, 0, 30):
            dx += 9 * s['hturn']
            fill(c, smooth([(hx + dx - 9, hy - 96), (hx + dx + 9, hy - 96), (hx + dx * .75 + 2, hy - 42), (hx + dx * .75 - 4, hy - 42)], k=.6), L.shade(STRIPE), .9)
        for d in (-1, 1):
            for yy in (2, 30):
                fill(c, poly([(hx + d * 138, hy + yy - 7), (hx + d * 84, hy + yy + 10), (hx + d * 138, hy + yy + 12)]), L.shade(STRIPE), .75)
    hx = k['face']
    muzzle = union(oval(hx - 30, hy + 46, 42, 33), oval(hx + 18, hy + 46, 42, 33), oval(hx - 6, hy + 66, 34, 24))
    soft(c, muzzle, L.lit(CREAM), .96, 3)
    # eyes: the lid comes down from the top
    lid = s['lid']
    for i, ex in enumerate((hx - 56, hx + 40)):
        ey = hy - 2
        eye = smooth([(ex - 34, ey + 2), (ex - 14, ey - 22), (ex + 16, ey - 22), (ex + 34, ey - 2), (ex + 12, ey + 21), (ex - 16, ey + 21)], k=.95)
        fill(c, eye, '#c8d64a')
        with Clip(c, eye):
            glow(c, ex - 6, ey + 8, 30, '#fff09a', .9, blend='over')
            fill(c, oval(ex + 15 * s['hturn'], ey + 4, 9, 20), '#1c0c10')
            fill(c, circle(ex + 2, ey - 3 + 40 * max(0, lid - .5), 5), '#ffffff')
            cut = ey - 24 + 48 * lid
            fill(c, rect(ex - 40, ey - 40, 80, cut - ey + 40), mix(L.lit(ORANGE), L.shade(ORANGE), .28))
            line(c, P(f'M{ex-36} {cut+2} Q{ex} {cut-4} {ex+36} {cut+2}'), '#4a1a10', 8)
        line(c, eye, '#5a2414', 5)
        if lid > .9:
            line(c, P(f'M{ex-30} {ey+4} q30 {22 - 6 * s["smile"]} 60 0'), '#4a1a10', 8)
    nx, ny = hx - 8, hy + 34
    fill(c, smooth([(nx - 15, ny - 5), (nx + 15, ny - 5), (nx, ny + 13)], k=.55), '#b8404a')
    fill(c, oval(nx + 4, ny - 1, 5, 3), '#ffc0b0')
    sm = s['smile']
    line(c, P(f'M{nx} {ny+12} q-2 {20} -20 {18} q-14 0 -18 {-6 - 9*sm}'), '#6a2416', 6)
    line(c, P(f'M{nx} {ny+12} q2 {20} 20 {18} q14 0 18 {-6 - 9*sm}'), '#6a2416', 6)
    for d in (-1, 1):
        for i, (dy, ey) in enumerate([(40, 20), (52, 52), (62, 82)]):
            line(c, P(f'M{nx + d*46} {hy+dy} Q{nx + d*110} {hy+dy-6} {nx + d*168} {hy+ey}'), '#fff0d0', 2.6, .85)


def cat_arm(c, s):
    k = A.cat(s)
    px, py, a = k['paw_at']
    sx, sy = k['shoulder']
    arm = union(k['arm'], k['paw'])
    # the leg comes out of the chest: it fades in from the shoulder, so there is no edge and no round joint
    c.saveLayer(None, None)
    soft(c, moved(arm, -6, 13), '#3a1018', .4, 9)
    fur(c, arm, 81, 17, 6, 40, 110)
    with Clip(c, arm):
        for u in (.55, .74):
            x, y = sx + (px - sx) * u, sy + (py - sy) * u + 12
            line(c, P(f'M{x-6} {y-40} q22 26 4 62'), L.shade(STRIPE), 11, .6)
        soft(c, k['paw'], '#f9b060', .6, 5)
    fill(c, minus(k['paw'], moved(k['paw'], TO[0] * 5, TO[1] * 5)), L.rim, .9)
    mask = sk.Paint(AntiAlias=True)
    mask.setShader(sk.GradientShader.MakeLinear([sk.Point(sx - 4, sy - 34), sk.Point(sx + 16, sy + 92)],
                                                [c4('#000000', 0).toColor(), c4('#000000', 1).toColor()], [0, 1]))
    mask.setBlendMode(sk.BlendMode.kDstIn)
    c.drawRect(sk.Rect.MakeLTRB(0, 0, W, H), mask)
    c.restore()
    with G(c, px, py, 1, a):
        for y in (-9, 9):
            line(c, P(f'M14 {y} q11 0 19 {y*.25}'), '#8a3a1a', 4, .85)


# ---------------------------------------------------------------- the cup and the coffee
def cup(c, s):
    x, y, r = s['cup']
    if s['t'] < 2.3:
        contact(c, min(x, EDGE - 30), TOP + 3, 60, 11, .8 if x < EDGE else .45)
    body, handle = A.cup_shapes()
    with G(c, x, y, 1, r):
        haloed(c, body, .5, 12)
        line(c, handle, L.shade('#2f9a96'), 26)
        line(c, moved(handle, 3, -4), L.lit('#3aa8a2'), 13)
        line(c, moved(handle, 6, -8), L.rim, 4, .9)
        solid(c, body, '#35a5a0', deep=24, rim_w=6, seed=90, strokes=45)
        fill(c, rect(29, -46, 8, 80, 4), '#eafff4', .75)
        mouth = oval(0, -67, 58, 15)
        fill(c, mouth, L.lit('#56c0b8'))
        inner = oval(0, -66, 49, 11)
        fill(c, inner, '#3a1a10')
        fill(c, oval(12, -64, 25, 5), '#9a5a30', .9)
        line(c, mouth, '#eafff0', 3, .8)
    ribbon, drops = A.coffee(s['t'])
    if ribbon:
        fill(c, ribbon, '#4a2012')
        with Clip(c, ribbon):
            fill(c, minus(ribbon, moved(ribbon, -8, 6)), '#a8622c')
        fill(c, minus(ribbon, moved(ribbon, -3, 3)), '#ffdfa8', .65)
    for dx, dy, rad, vx, vy in drops:
        ang = math.degrees(math.atan2(vy, vx))
        stretch = 1 + min(.9, math.hypot(vx, vy) / 1100)
        with G(c, dx, dy, 1, ang):
            drop = oval(0, 0, rad * stretch, rad / stretch ** .3)
            fill(c, drop, '#512414')
            fill(c, oval(rad * .3, -rad * .25, rad * .36, rad * .25), '#ffcc88', .9)
    # steam while it stands
    if s['t'] < 1.9:
        a = .28 * (1 - max(0, s['t'] - 1.4) / .5)
        for i in (0, 1):
            w = math.sin(s['t'] * 3 + i * 2) * 14
            line(c, P(f'M{x-18+i*34} {y-100} c{-18+w} -34 {26+w} -52 {w} -100'), '#ffe8c8', 9, a, blur=7)


# ---------------------------------------------------------------- air
def beam(c, t):
    """The evening light through the window: one strong band over the desk and two thin ones."""
    for quad, a, blur in (([(668, 300), (952, 300), (640, 1262), (90, 1262)], .50, 16), ([(668, 270), (760, 270), (120, 1100), (-80, 1060)], .26, 12),
                          ([(872, 270), (952, 270), (800, 1262), (660, 1262)], .30, 12)):
        p = sk.Paint(AntiAlias=True, Dither=True)
        p.setShader(sk.GradientShader.MakeLinear([sk.Point(820, 330), sk.Point(330, 1270)],
                                                 [c4('#ffd68a', a).toColor(), c4('#ffb055', a * .55).toColor(), c4('#ff9040', a * .3).toColor()], [0, .55, 1]))
        p.setBlendMode(sk.BlendMode.kScreen)
        p.setMaskFilter(sk.MaskFilter.MakeBlur(sk.kNormal_BlurStyle, blur))
        c.drawPath(poly(quad), p)
    soft(c, oval(470, 1228, 330, 36), '#ffc870', .42, 16, 'screen')


def dust(c, t, seed, n, r0, r1, a, blur):
    r = random.Random(seed)
    for i in range(n):
        u, v = r.random(), r.random()
        # inside the band of light
        x = 800 - 620 * v + (u - .5) * (200 + 240 * v)
        y = 300 + 1050 * v
        x += math.sin(t * r.uniform(.6, 1.5) + r.random() * 6) * 14 - t * r.uniform(2, 12)
        y += math.cos(t * r.uniform(.5, 1.2) + r.random() * 6) * 10 + t * r.uniform(-4, 14)
        rad = r.uniform(r0, r1)
        if ((x-505)/165)**2 + ((y-715)/190)**2 < 1 or ((x-820)/150)**2 + ((y-1090)/160)**2 < 1:      # never on her face
            r.uniform(1.5, 3.5); continue
        tw = .55 + .45 * math.sin(t * r.uniform(1.5, 3.5) + i)
        fill(c, circle(x, y, rad), '#ffe6b0', a * tw, blur=blur, blend='screen')


def near(c, t):
    """A house plant right in front of the lens: real leaves with a middle vein."""
    def leaf(x, y, ang, ln, wd_, col, seed):
        with G(c, x, y, 1, ang):
            shape = smooth([(0, 0), (ln * .22, -wd_ * .8), (ln * .58, -wd_), (ln, 0), (ln * .6, wd_ * .9), (ln * .24, wd_ * .72)], k=.9)
            fill(c, shape, col, blur=2.5)
            with Clip(c, shape):
                fill(c, poly([(0, 0), (ln, 0), (ln, wd_ * 1.4), (0, wd_ * 1.4)]), '#0c1810', .45, blur=3)
            fill(c, minus(shape, moved(shape, -3, 6)), '#e0b860', .75, blur=2.5)
            line(c, P(f'M0 0 Q{ln*.5} {-wd_*.16} {ln*.9} -2'), '#b8b466', 5, .75, blur=1.5)
            for u in (.25, .45, .65):
                line(c, P(f'M{ln*u} -4 q{ln*.1} {-wd_*.3} {ln*.2} {-wd_*.55}'), '#8a9450', 3, .55, blur=1.5)
                line(c, P(f'M{ln*u} 0 q{ln*.1} {wd_*.3} {ln*.2} {wd_*.5}'), '#5a6a38', 3, .55, blur=1.5)
    leaf(-40, 1900, -84, 290, 72, '#2c4020', 1)
    leaf(-30, 1900, -50, 340, 88, '#3a5228', 2)
    leaf(-40, 1930, -16, 320, 76, '#283a1e', 3)
    leaf(1130, 1950, -122, 270, 68, '#34482a', 4)
    leaf(1130, 1960, -154, 230, 60, '#26381e', 5)


def picture(t):
    surf = sk.Surface(W, H)
    c = surf.getCanvas()
    c.clear(c4('#2e1826'))
    s = A.state(t)
    with Layer(c, t, 7.0):
        sky(c, t)
    with Layer(c, t, 3.0):
        # the wall with a hole for the window, a little out of focus
        c.save()
        c.clipPath(rect(*WIN), sk.ClipOp.kDifference, True)
        c.saveLayer(None, sk.Paint(ImageFilter=sk.ImageFilters.Blur(2.2, 2.2)))
        wall(c, t)
        shelf(c)
        c.restore()
        c.restore()
        frame(c)
    with Layer(c, t, 2.2):
        curtain(c, t)
    with Layer(c, t, 1.6):
        floor(c)
    with Layer(c, t, 1.25):
        person(c, s)
    with Layer(c, t, 1.0):
        desk(c)
        laptop(c, s)
        cat(c, s)
        cup(c, s)
        cat_arm(c, s)
    with Layer(c, t, .96):
        beam(c, t)
        dust(c, t, 3, 90, 1.4, 3.4, .8, 1.0)
    with Layer(c, t, .55):
        dust(c, t, 9, 9, 7, 14, .25, 6)
        near(c, t)
    wash(c, (0, 0, W, H), [(0, '#ffb060', .12), (.5, '#ff9050', 0), (1, '#1a0a28', .30)])
    finish(c, 0, grain=.24, vignette=.55)
    return surf.makeImageSnapshot().toarray(colorType=sk.kRGBA_8888_ColorType).copy()
