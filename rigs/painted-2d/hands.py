"""Hands and swords. Units are the same as the heads: a head is 324 high, a fist about 100.
Grip space: (0, 0) is the middle of the fist, the blade goes up (minus y), the wrist is on the right."""
import math

import skia as sk

from kit import (GOLD, IVORY, LEAF, P, Clip, G, both, circle, clamp, fill, form, ink, limb, line, minus, mix, moved, oval, poly, rect, smooth, union)

SKIN = '#d9a077'
STEEL, STEEL_DARK = '#e9e6dc', '#7f8fae'


def tones(L, skin):
    lit, shade = L.lit(skin), L.shade(skin)
    return lit, mix(shade, lit, .45), mix(shade, '#05060c', .12), mix(shade, '#05060c', .62)


# ---------------------------------------------------------------- sword
def sword(c, L, blade=800, wide=60, tip=1.0, grip=190, glint=None, edge=1.0, side=1):
    """side 1: the bright half of the blade is on the left."""
    lit, dark = L.lit(STEEL), mix(L.shade(STEEL_DARK), L.lit(STEEL_DARK), .35)
    w = wide / 2
    b = P(f'M{-w} -96 L{-w * .72} {-96 - blade * .86:.1f} L0 {-96 - blade:.1f} L{w * .72} {-96 - blade * .86:.1f} L{w} -96 Z')
    fill(c, b, dark)
    half = P(f'M{-w * side} -96 L{-w * .72 * side} {-96 - blade * .86:.1f} L0 {-96 - blade:.1f} L0 -96 Z')
    fill(c, half, lit, edge)
    line(c, P(f'M0 -110 L0 {-96 - blade * .62:.1f}'), mix(dark, '#05060c', .35), 5, .7, cap='butt')
    if glint is not None:                                               # a light that runs along the blade, place 0..1
        with Clip(c, b):
            y = -96 - blade * glint
            fill(c, P(f'M{-w * 1.4} {y + 70} L{w * 1.4} {y + 10} L{w * 1.4} {y - 70} L{-w * 1.4} {y - 10} Z'), '#fffdf4', .95)
    g1, g2 = L.gold()
    guard = P('M-126 -104 C-90 -112 -50 -108 0 -108 C50 -108 90 -112 126 -104 C132 -96 132 -84 124 -78 C88 -84 50 -80 0 -80 C-50 -80 -88 -84 -124 -78 C-132 -84 -132 -96 -126 -104 Z')
    fill(c, guard, g2)
    fill(c, minus(guard, moved(guard, 3, 12)), g1)
    g = rect(-17, -82, 34, grip + 22, 8)
    leather = '#5a3420'
    fill(c, g, mix(L.shade(leather), '#05060c', .2))
    with Clip(c, g):
        for i in range(12):
            line(c, P(f'M-22 {-70 + i * 20} L22 {-82 + i * 20}'), L.mid(leather, .6), 6, .8)
    y = grip - 82 + 44
    fill(c, circle(0, y, 32), g2)
    fill(c, minus(circle(0, y, 32), circle(8, y + 9, 32)), g1)
    fill(c, circle(0, y, 10), mix(g2, '#05060c', .4))


def blade_path(blade=800, wide=60):
    w = wide / 2
    return P(f'M{-w} -96 L{-w * .72} {-96 - blade * .86:.1f} L0 {-96 - blade:.1f} L{w * .72} {-96 - blade * .86:.1f} L{w} -96 Z')


# ---------------------------------------------------------------- fists on a grip
def fist_back(c, L, skin=SKIN, pale=0.0, glove=None):
    """The near hand: we see its back. Knuckles in front (left), wrist at the right."""
    s = glove or mix(skin, '#f1e6d6', pale)
    lit, mid, sh, ln = tones(L, s)
    p = P('M44 -46 C20 -58 -10 -60 -30 -54 C-46 -50 -52 -40 -50 -30 C-58 -26 -60 -12 -54 -6 C-61 0 -61 14 -54 20 C-59 26 -57 40 -48 44 C-44 54 -26 58 -8 54 C14 54 36 50 48 40 C58 20 58 -24 44 -46 Z')
    fill(c, p, sh)
    with Clip(c, p):
        fill(c, minus(p, moved(p, L.to[0] * 44, L.to[1] * 44)), mid)
        fill(c, minus(p, moved(p, L.to[0] * 26, L.to[1] * 26)), lit)
        for y, x in ((-29, -8), (-5, -14), (21, -10)):
            line(c, P(f'M-60 {y} C-44 {y - 3} -30 {y - 2} {x} {y + 1}'), ln, 5, .8)
        line(c, P('M-26 -52 C-20 -44 -18 -38 -20 -32 M-26 -22 C-20 -16 -20 -10 -22 -4 M-26 4 C-20 8 -20 16 -22 22'), ln, 3, .45)
        line(c, P('M14 -40 C22 -20 22 16 14 38'), mid, 5, .5)
    fill(c, both(minus(p, moved(p, 5, 3)), P('M-70 -70 L10 -70 L-10 70 L-70 70 Z')), L.rim, .7)


def fist_front(c, L, open_=(0, 0, 0, 0), skin=SKIN, pale=0.0, thumb=1.0, glove=None):
    """The far hand: we see the ends of the fingers around the grip. open_ 0 closed, 1 let go, top finger first."""
    s = glove or mix(skin, '#f1e6d6', pale)
    lit, mid, sh, ln = tones(L, s)
    palm = P('M8 -52 C30 -58 52 -46 58 -26 C64 0 62 26 50 44 C36 56 14 56 4 48 Z')
    fill(c, palm, sh)
    with Clip(c, palm):
        fill(c, minus(palm, moved(palm, 14, 12)), mid)
    for i, o in enumerate(open_):
        y = -38 + i * 25
        ln_ = [62, 66, 63, 54][i]
        o = clamp(o)
        if o < .06:
            f = rect(-31, y - 13, ln_, 25, 12)
            fill(c, f, sh)
            with Clip(c, f):
                fill(c, minus(f, moved(f, 6 + 10 * abs(L.to[0]), 9)), lit)
            fill(c, oval(ln_ - 40, y - 1, 8, 7), mix(lit, '#fff4e6', .35), .55)
            line(c, f, ln, 3.2, .8)
        else:                                                            # the finger opens away from the grip, to the left
            a = -10 - 34 * o + i * 9
            k1, k2 = 44 + 4 * o, 40 * (.55 + .45 * o)
            x0, y0 = 14, y
            x1, y1 = x0 - k1, y0 + 6 * (1 - o)
            x2, y2 = x1 - k2 * math.cos(math.radians(a)) * o + (1 - o) * 30, y1 + k2 * math.sin(math.radians(a)) * .9 + (1 - o) * 4
            f = limb([(x0, y0), (x1, y1), (x2, y2)], [13, 12.5, 9.5])
            fill(c, f, sh)
            with Clip(c, f):
                fill(c, minus(f, moved(f, 5, 9)), lit)
            line(c, f, ln, 3, .7)
    if thumb > 0:
        t = limb([(40, -30), (12, -56), (-16, -58 + 4 * thumb)], [17, 14, 11])
        fill(c, t, sh)
        with Clip(c, t):
            fill(c, minus(t, moved(t, 6, 9)), lit)
        line(c, t, ln, 3, .7)


# ---------------------------------------------------------------- free hands
def one_finger(c, L, skin='#c08a62', down=0.0, cuff='#33405f'):
    """The old knight's raised finger. (0, 0) is the middle of the fist, the finger goes up, the wrist is below. Back of a right hand, thumb to the left."""
    lit, mid, sh, ln = tones(L, skin)
    arm = P('M-46 78 C-52 130 -60 180 -66 250 L70 250 C62 180 54 130 50 78 Z')
    fill(c, arm, sh)
    with Clip(c, arm):
        fill(c, minus(arm, moved(arm, L.to[0] * 52, 0)), mid)
        fill(c, minus(arm, moved(arm, L.to[0] * 30, 0)), lit)
    palm = P('M-52 -30 C-58 6 -56 48 -46 84 L50 84 C60 52 62 14 56 -22 C40 -40 -34 -44 -52 -30 Z')
    # the finger is a little crooked, with two joints
    f = smooth([(-40, -22), (-45, -80), (-43, -118), (-47, -160), (-44, -206), (-34, -226), (-20, -224), (-12, -204), (-10, -160), (-6, -120), (-8, -80), (-2, -24)], True, .7)
    fill(c, union(palm, f), sh)
    whole = union(palm, f)
    with Clip(c, whole):
        fill(c, minus(whole, moved(whole, L.to[0] * 36, L.to[1] * 16)), mid)
        fill(c, minus(whole, moved(whole, L.to[0] * 19, L.to[1] * 10)), lit)
        line(c, P('M-42 -84 C-32 -80 -20 -80 -10 -84 M-41 -94 C-32 -90 -20 -90 -10 -94 M-45 -154 C-36 -150 -22 -150 -12 -154 M-44 -163 C-36 -160 -22 -160 -12 -163'), ln, 3, .65)
        fill(c, P('M-38 -214 C-36 -224 -22 -224 -20 -212 L-21 -190 C-26 -186 -33 -186 -37 -190 Z'), mix(lit, '#fff2dc', .45), .8)
    # three folded fingers
    for i, (x, y, w) in enumerate(((2, -34, 27), (28, -26, 26), (51, -12, 22))):
        q = P(f'M{x - w / 2 - 1} {y + 60} C{x - w / 2 - 5} {y + 20} {x - w / 2 - 3} {y - 14} {x} {y - 18} C{x + w / 2 + 3} {y - 14} {x + w / 2 + 5} {y + 20} {x + w / 2 + 1} {y + 60} Z')
        fill(c, q, sh)
        with Clip(c, q):
            fill(c, minus(q, moved(q, L.to[0] * 16, 7)), mid)
            fill(c, minus(q, moved(q, L.to[0] * 9, 5)), lit)
        line(c, P(f'M{x - w / 2 - 1} {y + 56} C{x - w / 2 - 5} {y + 20} {x - w / 2 - 3} {y - 14} {x} {y - 18} C{x + w / 2 + 3} {y - 14} {x + w / 2 + 5} {y + 20} {x + w / 2 + 1} {y + 56}'), ln, 3.4, .85)
        line(c, P(f'M{x - w * .35} {y + 6} C{x - 3} {y + 10} {x + 4} {y + 10} {x + w * .35} {y + 6}'), ln, 2.6, .5)
    # thumb across the folded fingers
    th = limb([(-46, 58), (-24, 36), (18, 28), (38, 30)], [22, 19, 15, 12])
    fill(c, th, sh)
    with Clip(c, th):
        fill(c, minus(th, moved(th, L.to[0] * 14, 12)), lit)
    line(c, th, ln, 3.4, .8)
    line(c, P('M-30 62 C-16 70 4 70 20 66 M-34 80 C-10 88 20 88 42 78'), ln, 3, .4)
    # sleeve: wide at the wrist, down to the elbow, up to the shoulder. The shoulder end is hidden by the cape
    sl = union(P('M-84 176 C-40 164 44 164 88 176 C112 250 104 340 60 420 L-120 520 L-150 400 C-120 340 -100 260 -84 176 Z'), limb([(-34, 400), (-176, 560), (-330, 250)], [104, 108, 112]))
    form(c, sl, mix(L.shade(cuff), '#05060c', .2), L.lit(cuff), (L.to[0] * 44, -20), rim=L.rim, rim_w=5, mid=L.mid(cuff, .45), mid_to=(L.to[0] * 88, -40))
    for q in ('M-150 470 C-110 440 -70 420 -20 420', 'M-176 440 C-140 400 -96 376 -44 370'):
        line(c, P(q), mix(L.shade(cuff), '#000000', .55), 11, .8)
    fill(c, P('M-84 176 C-40 164 44 164 88 176 C44 192 -40 192 -84 176 Z'), mix(L.shade(cuff), '#000000', .5))


def pointing(c, L, skin='#c08a62', cuff='#33405f'):
    """The same hand, pointing left and down. (0, 0) is the fist, the finger goes to the left, the sleeve comes from the right."""
    lit, mid, sh, ln = tones(L, skin)
    arm = limb([(30, 0), (190, -10)], [40, 50])
    palm = P('M-44 -40 C-10 -56 40 -52 62 -34 C70 0 66 34 52 48 C20 60 -24 56 -42 46 C-54 20 -54 -20 -44 -40 Z')
    f = smooth([(-30, -44), (-86, -46), (-130, -42), (-172, -44), (-206, -38), (-216, -26), (-206, -14), (-170, -10), (-130, -8), (-86, -6), (-34, -4)], True, .7)
    whole = union(arm, palm, f)
    fill(c, whole, sh)
    with Clip(c, whole):
        fill(c, minus(whole, moved(whole, L.to[0] * 10, L.to[1] * 60)), mid)
        fill(c, minus(whole, moved(whole, L.to[0] * 8, L.to[1] * 32)), lit)
        line(c, P('M-88 -44 C-84 -32 -84 -18 -88 -8 M-98 -44 C-94 -32 -94 -18 -98 -8 M-160 -43 C-156 -32 -156 -20 -160 -11'), ln, 3, .6)
    for i, (x, y, w) in enumerate(((-34, 6, 26), (-22, 30, 25), (-6, 50, 21))):
        q = limb([(40, y - 4), (x, y)], [w / 2 + 3, w / 2])
        fill(c, q, sh)
        with Clip(c, q):
            fill(c, minus(q, moved(q, 3, L.to[1] * 18)), lit)
        line(c, q, ln, 3, .7)
    th = limb([(30, -36), (-20, -20), (-54, -8)], [17, 14, 11])
    fill(c, th, sh)
    with Clip(c, th):
        fill(c, minus(th, moved(th, 5, L.to[1] * 16)), lit)
    line(c, th, ln, 3, .75)
    sl = P('M140 -84 C128 -40 128 30 140 72 L330 96 L330 -110 Z')
    form(c, sl, mix(L.shade(cuff), '#05060c', .2), L.lit(cuff), (6, L.to[1] * 40), rim=L.rim, rim_w=5, mid=L.mid(cuff, .45), mid_to=(10, L.to[1] * 84))


def palm_down(c, L, skin=SKIN, dig=0.0, pale=0.0):
    """A hand flat on the ground or the desk, seen from the side. (0, 0) is the wrist, the fingers go left, the ground is at y 30."""
    s = mix(skin, '#f1e6d6', pale)
    lit, mid, sh, ln = tones(L, s)
    for i in (3, 2, 1, 0):                                               # far finger first
        d = 12 * min(1, max(0, dig * 1.9 - i * .3))                      # they dig in one after another
        x = -70 - i * 3
        tipx, y = -150 + i * 13, 12 - i * 5
        f = limb([(x + 20, y - 14), (x - 28, y - 16 - d * 1.6), (tipx, y + 9 + d * .5)], [14, 12.5, 9.5])
        k = .16 * i
        fill(c, f, mix(sh, '#05060c', k))
        with Clip(c, f):
            fill(c, minus(f, moved(f, L.to[0] * 6, 10)), mix(lit, sh, k))
        line(c, f, ln, 2.8, .6)
    back = P('M18 -30 C-10 -42 -52 -40 -78 -24 C-88 -14 -88 6 -78 18 C-50 32 -8 32 18 26 Z')
    fill(c, back, sh)
    with Clip(c, back):
        fill(c, minus(back, moved(back, L.to[0] * 16, 16)), mid)
        fill(c, minus(back, moved(back, L.to[0] * 9, 10)), lit)
        line(c, P('M-60 -28 C-40 -22 -20 -20 0 -20 M-66 -16 C-44 -10 -24 -8 -4 -8'), ln, 2.4, .3)
    th = limb([(-26, 12), (-62, 26), (-86, 26)], [13, 11, 8.5])
    fill(c, th, sh)
    with Clip(c, th):
        fill(c, minus(th, moved(th, 3, 9)), lit)
    line(c, th, ln, 2.6, .6)
