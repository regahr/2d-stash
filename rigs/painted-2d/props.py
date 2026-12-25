"""Things and people around the hero: lantern, old knight, great sword, back view, banners, the hall with its round window."""
import math
import random
from functools import lru_cache

import skia as sk

import hands as hd
import light as lt
from kit import (GOLD, H, INK, IVORY, LEAF, P, ULTRA, UMBER, VERD, VERM, W, Clip, G, both, c4, circle, clamp, ease, fill, form, glow, ink,
                 limb, line, minus, mix, moved, mul, oval, poly, rect, smooth, union, wash)

# ---------------------------------------------------------------- lantern
def lantern(c, L, flame=1.0, t=0.0, halo=1.0, smoke=False):
    """(0, 0) is the middle of the glass. Iron frame, thin horn panes, one candle."""
    f = flame * (1 + .05 * math.sin(t * 17) + .04 * math.sin(t * 29.3))
    if halo:
        glow(c, 0, 0, 720, '#ffb347', .42 * f * halo)
        glow(c, 0, 0, 300, '#ffd98a', .60 * f * halo)
    iron, edge = '#17120f', mix('#17120f', '#ffd98a', .55 * min(1, f))
    line(c, P('M-34 -118 C-40 -176 40 -176 34 -118'), iron, 9)
    fill(c, P('M-62 -70 L-30 -118 H30 L62 -70 Z'), iron)
    fill(c, P('M-62 -70 L-30 -118 H-14 L-38 -70 Z'), edge, .5)
    glass = rect(-50, -70, 100, 138, 6)
    fill(c, glass, mix('#3a1f0c', '#ffcf73', min(1, f)))
    with Clip(c, glass):
        glow(c, 0, 12, 86, '#fff6da', .95 * min(1, f), blend='over')
        fill(c, P('M-13 68 V26 H13 V68 Z'), mix('#4a3a30', '#f4e3c0', min(1, f)))
        w = 5 * math.sin(t * 11)
        if f > .04:
            q = min(1, f * 1.6)
            fill(c, P(f'M0 {26 - 56 * q - 4 * f:.1f} C{14 * q + w:.1f} {26 - 30 * q:.1f} {15 * q:.1f} 18 0 26 C{-15 * q:.1f} 18 {-14 * q + w:.1f} {26 - 30 * q:.1f} 0 {26 - 56 * q - 4 * f:.1f} Z'), '#fffbe6')
    for x in (-50, -17, 17, 50):
        line(c, P(f'M{x} -72 V70'), iron, 6.5, cap='butt')
    line(c, P('M-52 0 H52'), iron, 5, cap='butt')
    fill(c, rect(-64, 66, 128, 20, 5), iron)
    fill(c, rect(-64, 66, 50, 6, 3), edge, .6)
    if smoke and f <= .06:                                               # it just went out: one thread of smoke
        a = 14 * math.sin(t * 1.7)
        line(c, P(f'M0 -176 C{18 + a:.0f} -230 {-26 + a:.0f} -290 {6 + a * 1.6:.0f} -350 C{34 + a * 2:.0f} -400 {-10 + a * 2:.0f} -450 {20 + a * 2.4:.0f} -510'), '#aab4d0', 6, .30, blur=3)


# ---------------------------------------------------------------- old knight, front view, for the knighting
def old_front(c, L, face=0.0, spread=0.0, lean=0.0, eye=.7, warm='#ffcf7a'):
    """Hooded man seen from the front. (0, 0) is between his shoulders. face 0: only an outline against the light, 1: we know him.
    spread: his arms and cloak open and close over the light behind him."""
    dark, cloth, skin = '#0b0709', '#2a1210', '#c08a62'
    rim = L.rim
    k = spread
    # cloak and arms: a wide dark shape that covers the round window
    w = 250 + 420 * k
    top = -40 - 190 * k
    body = P(f'M0 -96 C-60 -92 -128 {-70 + top * .3:.0f} {-w * .62:.0f} {top:.0f} C{-w * .95:.0f} {top + 80:.0f} {-w:.0f} {top + 330:.0f} {-w * 1.02:.0f} 760 L{w * 1.02:.0f} 760 '
             f'C{w:.0f} {top + 330:.0f} {w * .95:.0f} {top + 80:.0f} {w * .62:.0f} {top:.0f} C128 {-70 + top * .3:.0f} 60 -92 0 -96 Z')
    fill(c, body, dark)
    with Clip(c, body):
        for s in (-1, 1):
            for i in range(4):
                u = .22 + i * .2
                line(c, P(f'M{s * 40} -40 C{s * w * u:.0f} {top * .4 + 60:.0f} {s * w * (u + .1):.0f} 300 {s * w * (u + .14):.0f} 760'), mix(dark, cloth, .8), 16, .55 + .4 * face)
        if face > 0:
            fill(c, P(f'M-26 -90 L-{w * .34:.0f} 760 L{w * .10:.0f} 760 L20 -80 Z'), mix(dark, '#7d1d14', .75), .75 * face)
            fill(c, P(f'M-26 -90 L-{w * .34:.0f} 760 L-{w * .22:.0f} 760 L-14 -60 Z'), mix('#7d1d14', warm, .25), .6 * face)
    fill(c, minus(body, moved(body, 0, 9)), rim, .9 * (1 - .75 * k))
    # hood and head
    with G(c, 0, -150 + 10 * lean, 1, 0):
        hood = P('M0 -178 C-92 -176 -132 -92 -122 -6 C-114 52 -76 92 -34 104 L34 104 C76 92 114 52 122 -6 C132 -92 92 -176 0 -178 Z')
        fill(c, hood, dark)
        hole = P('M0 -118 C-58 -116 -84 -62 -78 -4 C-72 48 -40 84 0 92 C40 84 72 48 78 -4 C84 -62 58 -116 0 -118 Z')
        fill(c, hole, '#050306')
        with Clip(c, hole):
            if face > 0:
                f = face
                fc = P('M0 -100 C-50 -98 -66 -56 -62 -6 C-56 50 -30 84 0 92 C30 84 56 50 62 -6 C66 -56 50 -98 0 -100 Z')
                fill(c, fc, mix('#050306', mul(skin, '#6a3a30'), f))
                # warm side light from the low left, like his lantern; the hood keeps the forehead dark
                with Clip(c, fc):
                    fill(c, P('M-70 -110 L-10 -110 C-6 -70 -20 -46 -12 -20 C-4 0 -16 14 -14 30 L-20 100 L-70 100 Z'), mix('#050306', mul(skin, warm, 1.08), f))
                    fill(c, P('M-80 -120 H80 V-66 C50 -84 18 -90 0 -88 C-24 -90 -52 -78 -80 -52 Z'), mix('#050306', '#3a1a12', f))
                fill(c, P('M-10 -46 C-24 -10 -26 10 -18 20 C-8 26 10 26 16 18 C20 8 10 -10 8 -46 Z'), mix('#050306', mul(skin, '#b0683e'), f))
                fill(c, P('M-9 -46 C-22 -10 -25 8 -19 18 C-12 22 -8 20 -5 16 C-8 -4 -4 -26 -2 -46 Z'), mix('#050306', mul(skin, warm, 1.15), f))
                deep = mix('#050306', '#2a100c', f)
                fill(c, P('M-56 -44 C-40 -54 -22 -52 -10 -42 C-14 -26 -28 -20 -40 -22 C-50 -26 -56 -34 -56 -44 Z M56 -44 C40 -54 22 -52 10 -42 C14 -26 28 -20 40 -22 C50 -26 56 -34 56 -44 Z'), deep)
                for s in (-1, 1):
                    o = 8 * eye
                    b = P(f'M{s * 48} -34 C{s * 40} {-34 - o:.1f} {s * 26} {-35 - o:.1f} {s * 15} -33 C{s * 26} {-28 + o * .3:.1f} {s * 40} {-28 + o * .3:.1f} {s * 48} -34 Z')
                    fill(c, b, mix('#050306', '#f0d9a8' if s < 0 else '#9a7a5a', f))
                    with Clip(c, b):
                        fill(c, circle(s * 30, -31, 6.5), '#140a08')
                        fill(c, circle(s * 30 - 2, -34, 1.9), '#fff6e0', f)
                    line(c, P(f'M{s * 52} -32 C{s * 40} {-36 - o:.1f} {s * 26} {-37 - o:.1f} {s * 12} -33'), '#120806', 4, f)
                    line(c, P(f'M{s * 60} -52 C{s * 44} -68 {s * 26} -64 {s * 9} -50'), mix('#1a100c', '#cfc2ac' if s < 0 else '#6a5a4c', .85 * f), 11, f)
            # beard catches the light first
            bd = P('M-60 6 C-46 14 -30 16 -18 24 C-8 18 8 18 18 24 C30 16 46 14 60 6 C62 40 50 84 30 116 L0 170 L-30 116 C-50 84 -62 40 -60 6 Z')
            fill(c, bd, mix('#0c080a', '#6b5a48', .25 + .6 * face))
        bd = P('M-56 14 C-40 26 -28 22 -16 30 C-6 24 6 24 16 30 C28 22 40 26 56 14 C60 58 46 100 26 134 L2 196 L-24 140 C-48 100 -60 58 -56 14 Z')
        fill(c, bd, mix('#0c080a', '#5a4a3c', .2 + .6 * face))
        fill(c, P('M-56 14 C-44 24 -34 24 -24 28 C-34 60 -30 100 -10 172 L-24 140 C-48 100 -60 58 -56 14 Z'), mix('#1a1210', mul('#cfc6b6', warm, 1.0), .12 + .88 * face))
        for d in ('M-20 40 C-24 80 -14 120 0 170', 'M8 40 C10 80 8 120 2 176', 'M30 34 C32 70 24 104 12 140'):
            line(c, P(d), '#120a08', 4, .6)
        fill(c, minus(hood, moved(hood, 0, 9)), rim, .95 * (1 - .7 * k))
        for s in (-1, 1):
            line(c, P(f'M{s * 70} -96 C{s * 104} -50 {s * 100} 30 {s * 60} 80'), mix(dark, cloth, .9), 10, .8)


def great_sword(c, L, length=900, grip=230, glint=None, light=1.0, only_edge=0.0):
    """The big blade, seen from the front. (0, 0) is the middle of the grip. only_edge: in the dark we see one thin line."""
    if only_edge > 0:
        e = only_edge
        line(c, P(f'M-3 -140 L-2 {-140 - length * .92:.0f} L0 {-140 - length:.0f}'), '#fff8e6', 3.2, e)
        line(c, P(f'M-3 -140 L-2 {-140 - length * .92:.0f} L0 {-140 - length:.0f}'), '#dfe6ff', 13, .30 * e, blur=6)
        if only_edge >= 1:
            return
    with G(c, 0, 0, alpha=1 - only_edge if only_edge else None):
        hd.sword(c, L, blade=length, wide=84, grip=grip, glint=glint)


def gauntlet(c, L, side=1):
    """A closed steel glove on a grip, seen from the front. (0, 0) is the middle of the fist."""
    a, b, d = L.lit('#b9bec9'), L.mid('#8a90a0', .5), mix(L.shade('#5a6072'), '#05060c', .3)
    p = rect(-46, -42, 92, 84, 22)
    fill(c, p, d)
    with Clip(c, p):
        fill(c, minus(p, moved(p, 16, 14)), b)
        fill(c, minus(p, moved(p, 8, 8)), a)
    for i in range(4):
        f = rect(-52, -40 + i * 20, 104, 19, 9)
        fill(c, f, d)
        with Clip(c, f):
            fill(c, minus(f, moved(f, 12, 8)), b)
            fill(c, minus(f, moved(f, 5, 5)), a)
        line(c, f, '#0a0a10', 2.6, .7)
    cuff = P('M-52 44 L52 44 L76 118 L-76 118 Z')
    form(c, cuff, d, a, (18, 8), rim=L.rim, rim_w=4, mid=b, mid_to=(44, 12))


# ---------------------------------------------------------------- the squire from behind
def back_view(c, L, lift=0.0, drop=0.0, turn=0.0, cloak=VERM, hair='#4a2a1a', breath=0.0, gold=True, face=None):
    """Kneeling, seen from behind. (0, 0) is the base of the neck. lift: the head comes up. drop: the shoulders let go. Light comes from the front, so only the edges shine."""
    sh = 12 * drop - 5 * breath
    cs, cm, cl = mix(L.shade(cloak), '#05060c', .10), L.mid(cloak, .30), L.lit(cloak)
    turned = turn >= .5 and face
    if turned:
        q = (turn - .5) * 2
        sk_, l_ = mix(L.shade('#d9a077'), '#05060c', .1), L.lit('#d9a077')
        fill(c, P('M-58 -110 C-54 -50 -60 -10 -78 60 L104 60 C86 0 78 -50 86 -120 Z'), sk_)
        fill(c, P('M-58 -110 C-54 -50 -60 -10 -78 60 L-44 60 C-32 0 -30 -50 -30 -110 Z'), mix(sk_, l_, .55))
        with G(c, 34 - 12 * q, -98 - 60 * lift, .82, 9 * q, kx=.82 * (.72 + .28 * q)):
            face(c)
    body = P(f'M-64 {6 + sh:.0f} C-150 {14 + sh:.0f} -232 {48 + sh:.0f} -262 {132 + sh:.0f} C-300 300 -372 620 -430 990 C-360 1050 -250 1012 -150 1046 C-60 1070 40 1024 140 1050 C240 1070 350 1020 430 990 C372 620 300 300 262 {132 + sh:.0f} C232 {48 + sh:.0f} 150 {14 + sh:.0f} 64 {6 + sh:.0f} Z')
    fill(c, oval(0, 1030, 560, 60), '#020102', .7, blur=16)               # he kneels on the floor, he does not float
    fill(c, body, cs)
    with Clip(c, body):
        fill(c, P(f'M-262 {132 + sh:.0f} C-200 260 -210 620 -250 1080 L-460 1080 Z M262 {132 + sh:.0f} C214 260 226 620 262 1080 L460 1080 Z'), cm)
        for x0, x1 in ((-150, -262), (-86, -130), (-20, -10), (54, 104), (128, 226)):
            line(c, P(f'M{x0} {80 + sh:.0f} C{x0 * 1.1:.0f} 320 {x1} 620 {x1 * 1.12:.0f} 1010'), mix(cs, '#000000', .45), 15, .75)
            line(c, P(f'M{x0 + 13} {90 + sh:.0f} C{x0 * 1.1 + 15:.0f} 320 {x1 + 17} 620 {x1 * 1.12 + 17:.0f} 1010'), cm, 8, .8)
        fill(c, minus(body, moved(body, 0, 15)), cl, .95)
        fill(c, minus(body, moved(body, 0, 6)), L.rim)
        fill(c, both(minus(body, moved(body, 11, 0)), P('M-430 120 H-150 V1010 H-430 Z')), L.rim, .55)
        fill(c, both(minus(body, moved(body, -11, 0)), P('M150 120 H430 V1010 H150 Z')), L.rim, .55)
    # neck
    y = -20 * lift
    neck = P('M-70 30 L70 30 L60 34 L-60 34 Z') if turned else P(f'M-58 {-96 + y:.0f} C-54 -40 -66 -4 -92 {24 + sh:.0f} L92 {24 + sh:.0f} C66 -4 54 -40 58 {-96 + y:.0f} Z')
    skin = '#d9a077'
    fill(c, neck, mix(L.shade(skin), '#05060c', .1))
    with Clip(c, neck):
        fill(c, minus(neck, moved(neck, 12, 0)), L.mid(skin, .8))
        fill(c, minus(neck, moved(neck, -12, 0)), L.mid(skin, .8))
        line(c, P(f'M0 {-90 + y:.0f} V20'), mix(L.shade(skin), '#000000', .5), 7, .6)
    # collar of gold, as in the approved picture
    g1, g2 = L.gold()
    if gold:
        col = P(f'M-104 {4 + sh:.0f} C-60 {40 + sh:.0f} 60 {40 + sh:.0f} 104 {4 + sh:.0f} L120 {44 + sh:.0f} C64 {88 + sh:.0f} -64 {88 + sh:.0f} -120 {44 + sh:.0f} Z')
        fill(c, col, g2)
        with Clip(c, col):
            fill(c, minus(col, moved(col, 0, 13)), g1)
            for i in range(-3, 4):
                fill(c, circle(i * 32, 50 + sh - abs(i) * 6, 6.5), mix(g2, '#05060c', .5))
        fill(c, minus(col, moved(col, 0, 4)), L.rim, .8)
    # head: bowed low at first, then it comes up, then he turns it into the light (turn 0..1)
    hy = -150 - 74 * lift
    if turned:
        return
    with G(c, -16 * turn, hy, 1, 0, kx=1 - .34 * turn):
        hs = mix(L.shade(hair), '#06060d', .25)
        r = 1 + .10 * lift
        head = P(f'M0 {-104 * r:.0f} C-76 {-104 * r:.0f} -122 -52 -126 8 C-130 50 -124 {84 + 18 * lift:.0f} -106 {104 + 22 * lift:.0f} C-60 {118 + 26 * lift:.0f} 60 {118 + 26 * lift:.0f} 106 {104 + 22 * lift:.0f} C124 {84 + 18 * lift:.0f} 130 50 126 8 C122 -52 76 {-104 * r:.0f} 0 {-104 * r:.0f} Z')
        fill(c, head, hs)
        with Clip(c, head):
            hm = L.mid(hair, .55)
            for x in (-92, -62, -30, 2, 34, 66, 94):
                line(c, P(f'M{x * .25:.0f} {-96 * r:.0f} C{x * .8:.0f} -60 {x * 1.12:.0f} 0 {x * 1.02:.0f} {116 + 24 * lift:.0f}'), hm if x in (-62, 2, 66) else mix(hs, '#000000', .5), 7 if x in (-62, 2, 66) else 5, .5)
            fill(c, minus(head, moved(head, 0, 24)), L.mid(hair, .75))
            fill(c, minus(head, moved(head, 0, 9)), L.rim)
            fill(c, minus(head, moved(head, 8, 0)), L.rim, .6)
            fill(c, minus(head, moved(head, -8, 0)), L.rim, .6)


# ---------------------------------------------------------------- banners
def sun_sign(c, col, k=1.0):
    for i in range(8):                                                   # straight rays and burning rays take turns, as on old flags
        fill(c, moved(poly([(-12, -68), (0, -132), (12, -68)]), r=i * 45), col)
        fill(c, moved(P('M-12 -68 C-12 -88 10 -98 -6 -142 C22 -118 26 -90 12 -68 Z'), r=i * 45 + 22.5), col)
    fill(c, circle(0, 0, 58), col)


def tower_sign(c, col, bg):
    fill(c, rect(-62, -58, 124, 176), col)
    for i in range(3):
        fill(c, rect(-74 + i * 55, -112, 38, 42), col)
    fill(c, rect(-74, -76, 148, 22), col)
    fill(c, P('M-24 118 V52 Q0 14 24 52 V118 Z'), bg)
    fill(c, rect(-10, -36, 20, 44, 8), bg)
    fill(c, rect(-84, 118, 168, 16), col)


def stag_sign(c, col, bg):
    fill(c, P('M0 128 C-30 108 -46 60 -36 6 C-22 -10 22 -10 36 6 C46 60 30 108 0 128 Z'), col)
    for s in (1, -1):
        for d, w in (('M20 0 C36 -46 86 -52 84 -122', 13), ('M46 -42 C74 -38 106 -52 112 -88', 10), ('M34 -26 C26 -70 42 -92 34 -126', 10), ('M74 -66 C92 -76 100 -96 96 -118', 8)):
            line(c, moved(P(d), kx=s), col, w)
        fill(c, moved(P('M34 14 L86 -6 L48 40 Z'), kx=s), col)
        fill(c, circle(17 * s, 48, 5.5), bg)
    fill(c, P('M-11 104 H11 L0 116 Z'), bg)


def cloth(w, h, sway=0.0, tail=90, wave=0.0):
    """Outline of a hanging banner with two points at the bottom."""
    a, b = sway, wave
    return P(f'M0 0 H{w} C{w + a:.1f} {h * .3:.0f} {w - a + b:.1f} {h * .66:.0f} {w + a * .4 + b:.1f} {h:.0f} L{w / 2 + a * .3 + b:.1f} {h - tail:.0f} L{a * .4 + b:.1f} {h:.0f} C{-a + b:.1f} {h * .66:.0f} {a:.1f} {h * .3:.0f} 0 0 Z')


def banner(c, L, kind, w=420, h=1100, sway=0.0, wave=0.0, weave=1.0, pole=True, size=None, sy=None, inset=22):
    """One kingdom's banner, top left corner at (0, 0)."""
    cols = {'sun': (VERM, GOLD), 'tower': ('#e2bb62', '#8f2417'), 'stag': (VERD, LEAF)}
    base, trim = cols[kind]
    p = cloth(w, h, sway, tail=h * .09, wave=wave)
    lit, mid, sh = L.lit(base), L.mid(base, .55), mix(L.shade(base), '#05060c', .15)
    fill(c, p, mid)
    with Clip(c, p):
        fill(c, minus(p, moved(p, w * .46, 0)), lit)
        fill(c, P(f'M{w * .80} 0 C{w * .74 + sway:.0f} {h * .3:.0f} {w * .86 - sway:.0f} {h * .66:.0f} {w * .78:.0f} {h} H{w * 1.4:.0f} V0 Z'), sh)
        for u, a in ((.18, .30), (.40, .45), (.60, .40)):                 # folds
            x = w * u
            fill(c, P(f'M{x} 0 C{x + 16 + sway:.0f} {h * .3:.0f} {x - 14 - sway:.0f} {h * .66:.0f} {x + 10:.0f} {h} H{x + 34:.0f} C{x + 16 - sway:.0f} {h * .66:.0f} {x + 40 + sway:.0f} {h * .3:.0f} {x + 22} 0 Z'), sh, a * .6)
        if weave > .3:                                                    # woven threads
            for i in range(int(h // 9)):
                line(c, P(f'M-20 {i * 9} H{w + 20}'), sh, 1.4, .20 * weave)
    tl = L.lit(trim)
    i = inset
    inner = moved(cloth(w - 2 * i, h - 40 - i, sway, tail=(h - 62) * .09, wave=wave), i, 24)
    line(c, inner, tl, 8 if w > 300 else 6, .95)
    if weave > .3:
        line(c, moved(cloth(w - 2 * i - 32, h - 82 - i, sway, tail=(h - 100) * .09, wave=wave), i + 16, 40), tl, 2.6, .7)
    k = (size or w * .00235)
    with G(c, w / 2 + wave * .4, sy or h * .40, k):
        if kind == 'sun':
            sun_sign(c, tl)
        elif kind == 'tower':
            tower_sign(c, L.lit(trim), mid)
        elif kind == 'stag':
            stag_sign(c, tl, mid)
    if pole:
        g1, g2 = L.gold()
        fill(c, rect(-34, -24, w + 68, 30, 8), mix(L.shade(UMBER), '#05060c', .1))
        fill(c, rect(-34, -24, w + 68, 10, 5), L.lit(UMBER))
        for x in (-38, w + 38):
            fill(c, circle(x, -9, 23), g2)
            fill(c, minus(circle(x, -9, 23), circle(x + 6, -3, 23)), g1)
    return p


# ---------------------------------------------------------------- hall
def window_disc(c, x, y, r, a=1.0, t=0.0, eclipse=0.0):
    """Round window of gold light, with the ring and the marks of the approved picture."""
    glow(c, x, y, r * 3.0, '#ffb84a', .55 * a)
    fill(c, circle(x, y, r), mix('#2a1408', '#e9b04c', a))
    with Clip(c, circle(x, y, r)):
        glow(c, x, y, r * 1.05, '#fff0bd', .85 * a, blend='over')
        d = mix('#1a0c06', '#a86a1e', a)
        for i in range(12):
            an = math.radians(i * 30)
            line(c, P(f'M{x + math.cos(an) * r * .24:.1f} {y + math.sin(an) * r * .24:.1f} L{x + math.cos(an) * r * .84:.1f} {y + math.sin(an) * r * .84:.1f}'), d, r * .018, .8)
        for q in (.24, .55, .84):
            line(c, circle(x, y, r * q), d, r * .018, .8)
        for i in range(48):
            an = math.radians(i * 7.5)
            line(c, P(f'M{x + math.cos(an) * r * .88:.1f} {y + math.sin(an) * r * .88:.1f} L{x + math.cos(an) * r * .96:.1f} {y + math.sin(an) * r * .96:.1f}'), d, r * .022, .9)
    line(c, circle(x, y, r), mix('#3a1c0a', LEAF, a), r * .045)


def hall_back(c, a=1.0):
    """Dark brown vault behind everything."""
    wash(c, (-400, -400, W + 800, H + 800), [(0, mix('#050304', '#120a07', a), 1), (.35, mix('#050304', '#2a1509', a), 1), (.62, mix('#050304', '#4a2a10', a), 1), (1, mix('#050304', '#1a0d07', a), 1)])


def arch(c, x, y, w, h, col, thick=70, edge=None, a=1.0):
    """One rib of the vault, seen from the front."""
    o = P(f'M{x - w} {y + 9000} V{y} C{x - w} {y - h * .62:.0f} {x - w * .42:.0f} {y - h:.0f} {x} {y - h * 1.12:.0f} C{x + w * .42:.0f} {y - h:.0f} {x + w} {y - h * .62:.0f} {x + w} {y} V{y + 9000} Z')
    i = P(f'M{x - w + thick} {y + 9002} V{y} C{x - w + thick} {y - h * .56:.0f} {x - w * .38:.0f} {y - h + thick * .9:.0f} {x} {y - h * 1.12 + thick:.0f} C{x + w * .38:.0f} {y - h + thick * .9:.0f} {x + w - thick} {y - h * .56:.0f} {x + w - thick} {y} V{y + 9002} Z')
    big = rect(x - 9000, y - 9000, 18000, 18000)
    fill(c, minus(big, i), col, a)
    if edge:
        line(c, i, edge, max(4, thick * .10), .75 * a)


def crowd(c, y, seed, n, x0, x1, col, tip, k=1.0, flags=(), t=0.0):
    """Heads and spears as dark shapes at both sides. flags: colours of the kingdoms on the spears."""
    r = random.Random(seed)
    for _ in range(n):
        x, h = r.uniform(x0, x1), r.uniform(170, 330) * k
        line(c, P(f'M{x:.0f} {y + 40 * k:.0f} V{y - h:.0f}'), col, 8 * k)
        fill(c, P(f'M{x - 11 * k:.1f} {y - h:.0f} L{x:.1f} {y - h - 46 * k:.0f} L{x + 11 * k:.1f} {y - h:.0f} Z'), tip if r.random() < .5 else mix(col, tip, .4))
        if flags and r.random() < .55:
            f, sw = r.choice(flags), 7 * k * math.sin(t * 6 + x)
            fill(c, P(f'M{x:.0f} {y - h + 6:.0f} C{x + 30 * k:.0f} {y - h + 2 + sw:.0f} {x + 52 * k:.0f} {y - h + 20 * k - sw:.0f} {x + 86 * k:.0f} {y - h + 26 * k:.0f} C{x + 54 * k:.0f} {y - h + 40 * k - sw:.0f} {x + 30 * k:.0f} {y - h + 46 * k + sw:.0f} {x:.0f} {y - h + 54 * k:.0f} Z'), f)
    for _ in range(int(n * 1.3)):
        x, q = r.uniform(x0, x1), r.uniform(30, 40) * k
        fill(c, union(circle(x, y - q * 1.25, q), P(f'M{x - q * 1.9:.1f} {y + 70 * k:.1f} V{y + q * .9:.1f} C{x - q * 1.8:.1f} {y - q * .1:.1f} {x - q * .8:.1f} {y - q * .4:.1f} {x:.1f} {y - q * .4:.1f} C{x + q * .8:.1f} {y - q * .4:.1f} {x + q * 1.8:.1f} {y - q * .1:.1f} {x + q * 1.9:.1f} {y + q * .9:.1f} V{y + 70 * k:.1f} Z')), col)
