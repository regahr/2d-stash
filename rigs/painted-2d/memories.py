"""Three memories before the last strike: the family, the empty bowl, the lost battle. In all three the same sword or the same half.
Each one is drawn in depth: u runs 0 to 1 while the camera glides in, t moves cloth, snow and smoke.
  python3 memories.py OUT_FOLDER       three full-size pictures"""
import math
import sys
from dataclasses import replace
from pathlib import Path

import numpy as np
import skia as sk

import figure as fg
import hands as hd
import light as lt
import props as pr
from figure import Dress, Pose
from kit import *

FATHER = Dress(tunic='#7a2a1c', cloak='#2a3350', sleeve='#8f3a26', cuff='#5a3a20', hose='#2e2430', hair='#3a2418')
MOTHER = Dress(tired=.4, tunic='#3d6b58', cloak='#3d6b58', sleeve='#4c7f69', cuff='#e6d9b8', hose='#2c4c40', hair='#6b3d20')
BOY = Dress(tunic='#2a4f9e', cloak='#b5301f', sleeve='#3b63b5', cuff='#6b4426', tired=0)
HEARTH = lt.Light(key='#ffcf7a', amb='#3c1c1c', gain=1.10, fill=.42, bleach=.08, rim='#ffe9b0', face='front', to=(.93, .30), haze='#6a3a18')
FROST = lt.Light(key='#aebfe0', amb='#1a2448', gain=.78, fill=.42, bleach=.12, rim='#d6e2fa', face='front', to=(.90, .34), haze='#2a3a68')
EMBER = lt.Light(key='#ff9a5a', amb='#2a0f18', gain=.98, fill=.34, bleach=.10, rim='#ffc890', face='front', to=(.92, -.20), haze='#7a2418')
flip = lambda L: replace(L, to=(-L.to[0], L.to[1]))                      # light for a figure that is drawn mirrored, so it still comes from the same side


def near(c, u, depth, cx=540, cy=760, drift=0):
    """A layer at a depth: near things grow faster while the camera glides in."""
    k = 1 + .16 * u / depth
    return G(c, cx - cx * k + drift * u / depth, cy - cy * k, k)


def skirt(c, L, col, p, w=1.0):
    """A long dress over the legs."""
    s = P(f'M{p.x - 120} {p.y - 90} C{p.x - 170 * w} {p.y + 260} {p.x - 250 * w} -200 {p.x - 270 * w} 0 L{p.x + 290 * w} 0 C{p.x + 260 * w} -240 {p.x + 180 * w} {p.y + 240} {p.x + 130} {p.y - 90} Z')
    form(c, s, mix(L.shade(col), '#05060c', .16), L.lit(col), (L.to[0] * 70, L.to[1] * 30), rim=L.rim, rim_w=6, mid=L.mid(col, .45), mid_to=(L.to[0] * 160, 60))
    for k in (-.5, .1, .6):
        line(c, P(f'M{p.x + 70 * k:.0f} {p.y - 40} C{p.x + 110 * k:.0f} {p.y + 260} {p.x + 190 * k:.0f} -260 {p.x + 230 * k:.0f} -20'), mix(L.shade(col), '#000000', .35), 8, .5)
    belt = P(f'M{p.x - 124} {p.y - 100} C{p.x - 50} {p.y - 84} {p.x + 50} {p.y - 84} {p.x + 132} {p.y - 98} L{p.x + 130} {p.y - 70} C{p.x + 50} {p.y - 56} {p.x - 50} {p.y - 56} {p.x - 126} {p.y - 72} Z')
    fill(c, belt, L.mid('#e6d9b8', .5))


def family(c, u, t):
    """A golden evening. The father kneels and gives his small son the sword to hold. It is far too big. The mother holds the boy."""
    L = HEARTH
    wash(c, (0, 0, W, H), [(0, '#1c0e10', 1), (.45, '#5a2c16', 1), (.64, '#3a1c12', 1), (1, '#0c0608', 1)])
    with near(c, u, 5):                                                  # the open door, the evening behind it
        door = P('M330 1190 L330 560 C330 380 430 290 560 290 C690 290 790 380 790 560 L790 1190 Z')
        fill(c, moved(door, 0, 0), '#2a120c')
        inner = P('M362 1190 L362 566 C362 408 450 326 560 326 C670 326 758 408 758 566 L758 1190 Z')
        with Clip(c, inner):
            wash(c, (362, 320, 400, 880), [(0, '#f0a040', 1), (.55, '#ffd98a', 1), (.80, '#f3b65a', 1), (1, '#a85a22', 1)])
            fill(c, circle(560, 850, 118), '#fff3cf')
            fill(c, P('M340 1010 C430 940 500 990 580 960 C660 930 720 980 790 950 L790 1200 L340 1200 Z'), '#b5682a')
            fill(c, P('M340 1080 C440 1040 540 1080 640 1050 C710 1034 760 1056 790 1040 L790 1200 L340 1200 Z'), '#7a3e1a')
        line(c, inner, '#ffe9b0', 5, .8)
    glow(c, 560, 830, 760, '#ffb347', .55)
    with near(c, u, 3):                                                  # beams, a shelf with bread and jugs: this house has enough
        for x in (70, 1010):
            fill(c, rect(x - 46, 0, 92, 1220), '#160a08')
            fill(c, rect(x - 46 if x > 540 else x + 34, 0, 12, 1220), '#8a4a20')
        fill(c, P('M-40 210 L1120 150 L1120 236 L-40 296 Z'), '#160a08')
        line(c, P('M-40 296 L1120 236'), '#8a4a20', 7, .8)
        fill(c, rect(812, 560, 190, 18), '#2a140c')
        for x, h, col in ((846, 84, '#8f3a26'), (906, 64, '#d9a441'), (962, 96, '#4c7f69')):
            j = P(f'M{x - 26} 560 C{x - 40} {560 - h * .6} {x - 20} {560 - h * .8} {x - 14} {560 - h} L{x + 14} {560 - h} C{x + 20} {560 - h * .8} {x + 40} {560 - h * .6} {x + 26} 560 Z')
            form(c, j, L.shade(col), L.lit(col), (9, 3), rim=L.rim, rim_w=2)
    with near(c, u, 1.5):
        wash(c, (-80, 1186, W + 160, 760), [(0, '#6a3518', 1), (.25, '#3a1c10', 1), (1, '#0a0506', 1)])
        fill(c, P('M420 1190 L720 1190 L900 1500 L260 1500 Z'), '#ffb95a', .25, blur=26)
    with near(c, u, 1.0):
        s = .47
        with G(c, 850, 1262, s):                                         # the mother stands behind him, one hand on his shoulder
            m = Pose(x=0, y=-820, lean=-7, bow=-10, neck=-6, head=-22, hold=(0, 0), near=(-268, -742), far=(-300, -720), elbow=(-1, -1), nfoot=(-60, 0, 0), ffoot=(120, 0, 0), eye=.62, look=(-3, 3), brow=(-4, 6), jaw=.05, breath=0)
            fg.draw(c, L, replace(m, bow=m.bow + .8 * math.sin(t * 1.7)), d=MOTHER, cloak=False, armed=False, legs=True)
            skirt(c, L, MOTHER.tunic, m)
            veil(c, L, m)
        with G(c, 300, 1270, s, kx=-s):                                  # the father on one knee, his face as high as the face of the boy
            f = Pose(x=0, y=-455, lean=-9, bow=-10, neck=0, head=2, hold=(0, 0), near=(-498 + 70 * ease((u - .30) / .5), -640 + 96 * ease((u - .30) / .5)), far=(-470 + 60 * ease((u - .36) / .5), -560 + 60 * ease((u - .36) / .5)), elbow=(-1, -1), nfoot=(-190, 0, 0), ffoot=(330, -20, 50), eye=.72, look=(-4, 0), brow=(-3, 5), jaw=.14, cloak=(260, -360, .1))
            fg.draw(c, flip(L), f, d=FATHER, armed=False, wind=0, t=t)
            beard(c, flip(L), f)
        b = .30
        with G(c, 690, 1266, b):                                         # the boy
            p = Pose(x=0, y=-800, lean=8, bow=4, neck=-6, head=10, sword=(-330 - 14 * ease((u - .42) / .4), -1010 + 60 * ease((u - .42) / .4), 5 - 17 * ease((u - .42) / .4) + 1.2 * math.sin(t * 9) * clamp((u - .4) * 3)), elbow=(-1, -1), nfoot=(-150, 0, 0), ffoot=(190, 0, 0), eye=1.12, look=(-3, -5), brow=(-12, 2), jaw=.35, cloak=(200, -420, 0))
            fg.draw(c, L, p, d=BOY, blade=1420, glint=clamp((t * .9) % 1.6), cloak=False)
    glow(c, 470, 700, 420, '#ffcf7a', .22)


def veil(c, L, p, col='#e6d9b8'):
    """A linen cloth over her hair, down to the back."""
    j = fg.solve(p)
    sx, sy = j['skull']
    with G(c, sx, sy, 1, j['turn']):
        v = P('M-104 -96 C-96 -196 0 -226 86 -190 C168 -150 178 -40 168 60 C176 170 214 262 226 360 C160 392 96 372 58 330 C74 240 60 150 30 92 C22 20 10 -40 -30 -78 C-58 -98 -86 -104 -104 -96 Z')
        form(c, v, mix(L.shade(col), '#05060c', .10), L.lit(col), (L.to[0] * 46, L.to[1] * 46 + 10), rim=L.rim, rim_w=6, mid=L.mid(col, .5), mid_to=(L.to[0] * 104, 40))
        for q in ('M20 -196 C90 -120 104 20 116 200', 'M70 -184 C140 -100 146 60 170 300'):
            line(c, P(q), mix(L.shade(col), '#05060c', .3), 6, .5)


def beard(c, L, p):
    j = fg.solve(p)
    with G(c, j['skull'][0], j['skull'][1], 1, j['turn']):
        b = P('M-150 78 C-166 108 -160 150 -120 164 C-70 172 -22 140 -4 84 C-30 104 -60 110 -84 96 C-100 88 -126 92 -150 78 Z')
        form(c, b, L.shade('#3a2418'), L.mid('#4a2c1a', .55), (12, 10))


def bread(c, L, side=1):
    """Half a loaf, broken in the middle."""
    b = P('M0 -46 L14 -28 L-2 -12 L12 8 L0 30 C-60 40 -118 26 -124 -4 C-126 -36 -66 -58 0 -46 Z')
    with G(c, kx=side):
        form(c, b, L.shade('#a8713a'), L.lit('#c98a4a'), (8 * side, 14), rim=L.rim, rim_w=3)
        fill(c, P('M0 -46 L14 -28 L-2 -12 L12 8 L0 30 L-16 26 L-8 6 L-20 -12 L-8 -28 L-18 -44 Z'), L.lit('#f0dcb0'))


def poverty(c, u, t):
    """Winter. A hole in the roof, snow on the table, an empty bowl. The mother breaks the last bread in two and gives him his half."""
    L = FROST
    wash(c, (0, 0, W, H), [(0, '#070b1c', 1), (.5, '#16204a', 1), (.62, '#10183a', 1), (1, '#04060f', 1)])
    with near(c, u, 5):                                                  # the broken roof and the night behind it
        hole = P('M250 -20 L330 180 L300 250 L430 330 L520 300 L600 372 L716 300 L700 210 L800 120 L780 -20 Z')
        fill(c, hole, '#3a4f92')
        with Clip(c, hole):
            wash(c, (200, 0, 640, 380), [(0, '#223474', 1), (1, '#6f86c4', 1)])
            fill(c, circle(560, 120, 52), '#e6ecfa')
        line(c, hole, '#9fb4e6', 5, .7)
        for q in ('M330 180 L240 -10', 'M430 330 L470 -10', 'M600 372 L640 -10', 'M700 210 L850 40'):
            line(c, P(q), '#0a0f24', 26)
    ray = P('M330 200 L760 200 L960 1180 L170 1180 Z')
    wash_p = sk.Paint(AntiAlias=True)
    fill(c, ray, '#8ea6de', .13, blur=30)
    with near(c, u, 3):
        for x in (40, 1040):
            fill(c, rect(x - 50, 0, 100, 1300), '#070a18')
        for i, x in enumerate((130, 240, 900)):                           # bare hooks and an empty shelf
            line(c, P(f'M{x} 520 L{x} {560 + 12 * i}'), '#2c3a6a', 6)
        fill(c, rect(800, 640, 200, 16), '#0a0f22')
        line(c, P('M800 640 L1000 640'), '#4a5f9c', 4)
    snow(c, t, 0, 46)
    with near(c, u, 1.15):
        s = .55
        with G(c, 300, 1492, s, kx=-s):                                  # the mother, thin, her face down to him
            m = Pose(x=0, y=-560, lean=-13, bow=-14, neck=2, head=-6, hold=(0, 0), near=(-352 - 62 * ease((u - .15) / .6), -762), far=(-250, -640), elbow=(-1, -1), eye=.66, look=(-4, 2), brow=(-11, 8), jaw=.08)
            fg.draw(c, flip(L), replace(m, bow=m.bow + .7 * math.sin(t * 1.5)), d=replace(MOTHER, tunic='#33493f', sleeve='#3e5a4d', cloak='#3a3a44'), cloak=False, armed=False, legs=False)
            veil(c, flip(L), m, '#8f94a8')
        with G(c, 850, 1424, .43):                                       # the boy with his hands on the table
            p = Pose(x=0, y=-560, lean=-9, bow=-14, neck=0, head=18, hold=(0, 0), near=(-300, -560), far=(-350, -575), elbow=(-1, -1), eye=1.0, look=(-3, -4), brow=(-12, 6), jaw=.2)
            fg.draw(c, L, p, d=replace(BOY, tunic='#27407c', sleeve='#33508f', cloak='#4a3a3a'), cloak=False, armed=False, legs=False)
        with G(c, 498 + 34 * ease((u - .15) / .6), 1048, .92, -8):
            bread(c, HEARTH)
        with G(c, 700, 1118, .74, 6):
            bread(c, HEARTH, -1)
    with near(c, u, 1.0):                                                # the table, the bowl with nothing in it, the end of a candle
        top = P('M90 1168 L990 1168 L1080 1262 L0 1262 Z')
        form(c, top, '#141a34', '#55659a', (10, 60), rim=L.rim, rim_w=4)
        fill(c, P('M0 1262 L1080 1262 L1080 1312 L0 1312 Z'), '#0a0e20')
        for x in (150, 900):
            fill(c, rect(x, 1312, 60, 700), '#070a18')
        for x, y, w in ((250, 1196, 110), (830, 1218, 150), (420, 1240, 90)):
            fill(c, oval(x, y, w, 9), '#dfe8fa', .55)
        fill(c, oval(566, 1222, 150, 20), '#05070f', .6, blur=8)
        bowl = P('M430 1150 C436 1206 490 1230 566 1230 C642 1230 696 1206 702 1150 Z')
        form(c, bowl, L.shade('#6b4426'), L.lit('#8a5a34'), (26, 10), rim=L.rim, rim_w=4)
        fill(c, oval(566, 1150, 136, 24), '#070a16')
        line(c, oval(566, 1150, 136, 24), L.lit('#a8713a'), 6)
        fill(c, P('M906 1186 L906 1140 C916 1132 936 1132 946 1140 L946 1186 Z'), L.lit('#d8cfb8'))
        fl = 1 + .12 * math.sin(t * 13) + .08 * math.sin(t * 21)
        fill(c, P(f'M926 1136 C908 1112 922 {1096 - 14 * fl:.0f} 926 {1082 - 16 * fl:.0f} C932 {1098 - 14 * fl:.0f} 944 1112 926 1136 Z'), '#ffd98a')
        glow(c, 926, 1110, 250 * fl, '#ffb347', .45)
    snow(c, t, 1, 22)


def snow(c, t, layer, n):
    r = np.random.default_rng(40 + layer)
    for x, y, s, v in zip(r.uniform(150, 930, n), r.uniform(0, 1200, n), r.uniform(3, 7, n) * (1 + layer * 1.3), r.uniform(60, 120, n) * (1 + layer)):
        yy = (y + v * t) % 1240
        fill(c, circle(x + 16 * math.sin(t * 1.4 + y), yy, s), '#e6ecfa', (.75 - .25 * layer) * clamp((1240 - yy) / 120), blur=layer * 2.5)


def battle(c, u, t):
    """The evening after the lost battle. The sword stands in the ground with his father's helmet on it. The boy holds on to it."""
    L = EMBER
    wash(c, (0, 0, W, H), [(0, '#1a0a18', 1), (.30, '#6a1c1c', 1), (.56, '#e0602e', 1), (.62, '#ffb060', 1), (.625, '#2a0f14', 1), (1, '#080408', 1)])
    with near(c, u, 9):
        glow(c, 610, 960, 620, '#ff8a3a', .7)
        fill(c, circle(610, 940, 250), '#ffcf7a')
        for i, (y, w, x) in enumerate(((800, 560, 480), (900, 700, 760), (1010, 520, 420), (700, 420, 800))):      # smoke in front of the sun
            fill(c, oval(x + 14 * t * (1 + i * .3), y, w * .6, 22 + 5 * i), '#4a1418', .75, blur=9)
    with near(c, u, 5):                                                  # what is left of the army, walking away
        fill(c, P('M-60 1190 C180 1150 380 1176 560 1160 C760 1142 960 1176 1140 1150 L1140 1400 L-60 1400 Z'), '#4a1518')
        for i in range(9):
            x = 60 + i * 52 + (i % 3) * 9
            y = 1160 + (i % 2) * 6
            fill(c, union(circle(x, y - 62, 10), P(f'M{x - 15} {y + 4} L{x - 9} {y - 24} L{x - 17} {y - 40} C{x - 10} {y - 54} {x + 10} {y - 54} {x + 17} {y - 38} L{x + 9} {y - 22} L{x + 16} {y + 4} L{x + 6} {y + 4} L{x} {y - 16} L{x - 6} {y + 4} Z')), '#2a0c12')
            if i % 2 == 0:
                line(c, P(f'M{x + 12} {y - 8} L{x + 34} {y - 128}'), '#2a0c12', 5)
    with near(c, u, 2.4):                                                # broken spears and the torn flag of the sun
        g = P('M-80 1250 C200 1206 420 1240 640 1222 C840 1206 1000 1240 1160 1214 L1160 1960 L-80 1960 Z')
        fill(c, g, '#1c090f')
        line(c, P('M-80 1250 C200 1206 420 1240 640 1222 C840 1206 1000 1240 1160 1214'), '#c0502a', 6, .8)
        for x0, x1, y1 in ((90, 40, 860), (170, 236, 980), (1010, 1060, 900), (330, 300, 1090)):
            line(c, P(f'M{x0} 1260 L{x1} {y1}'), '#14060c', 13)
            line(c, P(f'M{x0 - 5} 1260 L{x1 - 5} {y1}'), '#c0502a', 3, .8)
        line(c, P('M930 1270 L850 640'), '#14060c', 18)
        line(c, P('M923 1270 L843 640'), '#e0702e', 4, .9)
        w = 10 * math.sin(t * 2.1)
        flag = P(f'M850 650 C900 {640 + w:.0f} 960 {676 - w:.0f} 1040 {650 + w:.0f} L{1020 + w:.0f} 742 L1046 800 L992 836 L1012 906 L940 {872 + w:.0f} L884 {930 - w:.0f} Z')
        form(c, flag, '#3a0c10', '#b5301f', (26, 16), rim='#ffb070', rim_w=4)
        with Clip(c, flag):
            with G(c, 948, 768, .40):
                pr.sun_sign(c, '#d9a441')
    with near(c, u, 1.0):
        fill(c, P('M-80 1330 C240 1290 520 1322 760 1304 C920 1292 1040 1316 1160 1300 L1160 1960 L-80 1960 Z'), '#0c0409')
        line(c, P('M-80 1330 C240 1290 520 1322 760 1304 C920 1292 1040 1316 1160 1300'), '#a8401f', 5, .8)
        with G(c, 424, 1330, .60, 184):                                  # the same sword, the point in the ground
            with G(c, 0, 800):
                hd.sword(c, flip(L), blade=780, side=-1)
        with G(c, 432, 770, 1.0, 5):                                       # his helmet on top of it
            helm = P('M-92 40 C-100 -60 -60 -124 0 -128 C62 -124 100 -60 92 40 L66 48 L60 6 L10 14 L6 62 L-12 62 L-14 14 L-62 6 L-68 48 Z')
            form(c, helm, '#2a1c26', '#b9a48e', (40, -8), rim=L.rim, rim_w=6, mid='#6a4c48', mid_to=(84, -14))
            line(c, P('M0 -128 C-6 -60 -4 -20 -2 12'), '#1a0c14', 7, .8)
            line(c, P('M40 -96 L18 -52 L36 -30'), '#0c0409', 7)               # the blow that broke it
        with G(c, 716, 1336, .44):                                       # the boy on his knees, one hand on the grip, he does not cry
            p = Pose(x=0, y=-430, lean=-14, bow=-22 + 6 * ease((u - .3) / .5), neck=4, head=6 + 16 * ease((u - .35) / .5), hold=(0, 0), near=(-556, -800), far=(-590, -900), elbow=(-1, -1), nfoot=(280, -34, 62), ffoot=(360, -30, 62), eye=1.0, look=(-2, -4), brow=(-13, 6), jaw=.12, cloak=(230, -330, 0))
            fg.draw(c, L, p, d=BOY, armed=False, wind=.8, t=t)
    for i in range(16):                                                  # sparks
        a = (t * .35 + i * .137) % 1
        fill(c, circle(120 + (i * 211) % 860 + 30 * math.sin(t * 2 + i), 1290 - 900 * a, 3 + i % 3), '#ffb060', .8 * (1 - a))


SCENES = [family, poverty, battle]


def picture(i, u=.5, t=.7, k=1.0):
    s = surface(k)
    c = s.getCanvas()
    c.clear(0xFF000000)
    SCENES[i](c, u, t)
    finish(c, 3, grain=.22, vignette=.75)
    return pixels(s)


if __name__ == '__main__':
    import cv2
    d = Path(sys.argv[1]); d.mkdir(parents=True, exist_ok=True)
    for i, f in enumerate(SCENES):
        cv2.imwrite(str(d / f'{i + 1}-{f.__name__}.png'), picture(i)[:, :, ::-1])
