"""Heads in profile, like early Renaissance portraits. One drawing plays the squire, the knight he becomes and the person of today.
Local space: the head turns around (0, 0), under the ear. Crown about y -232, chin about y 92. It looks to the left."""
import math

import skia as sk

from kit import (P, Clip, G, both, circle, clamp, fill, form, glow, ink, line, minus, mix, moved, oval, poly, smooth, union)

HAIR, HAIR_NOW = '#4a2a1a', '#6a4a40'
SKIN = '#d9a077'


def _turn(pts, a, ox, oy):
    ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
    return [((x - ox) * ca - (y - oy) * sa + ox, (x - ox) * sa + (y - oy) * ca + oy) for x, y in pts]


def face_path(jaw=0.0):
    """Outline of the face, from the hair down the front to the chin and the neck. jaw 0 shut, 1 wide open."""
    up = [(-40, -170), (-100, -176), (-119, -156), (-125, -130), (-127, -116), (-124, -106), (-117, -97),
          (-123, -78), (-142, -52), (-161, -31), (-166, -24), (-162, -13), (-150, -12), (-142, -11), (-133, -10), (-127, -5),
          (-129, 2), (-139, 6), (-140, 13), (-139, 19), (-131, 21), (-120, 22)]
    lo = [(-120, 22), (-130, 23), (-137, 28), (-135, 36), (-133, 42), (-123, 43), (-119, 49),
          (-122, 57), (-131, 63), (-129, 74), (-126, 88), (-107, 96), (-88, 94), (-58, 90), (-24, 78), (4, 46)]
    lo = _turn(lo, -13 * jaw, 6, 4)
    p = sk.Path()
    p.moveTo(*up[0])
    for i in range(1, len(up), 3):
        p.cubicTo(*up[i], *up[i + 1], *up[i + 2])
    p.lineTo(*lo[0])
    for i in range(1, len(lo), 3):
        p.cubicTo(*lo[i], *lo[i + 1], *lo[i + 2])
    p.lineTo(60, 40)
    p.lineTo(60, -190)
    p.close()
    return p, up, lo


NECK = 'M-66 40 C-58 96 -46 130 -58 214 L112 214 C104 150 104 90 110 30 Z'
HAIR_FULL = ('M-131 -128 C-140 -176 -112 -218 -58 -232 C-10 -246 46 -246 88 -222 C138 -192 160 -128 156 -62 C154 -10 158 34 140 74 C118 92 74 92 40 80 '
             'C44 52 34 28 22 -2 C10 -34 -14 -58 -30 -96 C-36 -118 -48 -138 -70 -146 C-92 -150 -114 -144 -131 -128 Z')
LOCKS = ['M-118 -150 C-126 -128 -124 -116 -128 -102 C-114 -112 -106 -128 -104 -148 Z',
         'M-84 -152 C-86 -132 -80 -118 -82 -102 C-68 -116 -64 -132 -62 -148 Z',
         'M-36 -100 C-30 -74 -34 -52 -42 -30 C-20 -44 -12 -62 -12 -84 Z']


def neck_path(base):
    """The neck, from the jaw to the collar. base: front and back point on the body and the way up, all seen from the head."""
    (fx, fy), (bx, by), (ux, uy) = base
    return P(f'M-66 40 C-62 84 {fx + ux * 60:.1f} {fy + uy * 60:.1f} {fx:.1f} {fy:.1f} L{bx:.1f} {by:.1f} C{bx + ux * 60:.1f} {by + uy * 60:.1f} 106 90 110 30 Z')


def profile(c, L, jaw=0.0, clench=0.0, eye=.72, look=(-2, 0), brow=(0, 0), wet=0.0, hair=HAIR, skin=SKIN, tired=1.0, rim=True, breath=0.0, sway=0.0, base=None):
    """sway: the hair swings below the crown. jaw: mouth open. clench: teeth together. eye: how far the eye is open. look: pupil. brow: (front, back) height."""
    face, up, lo = face_path(jaw)
    lit, mid, shade = L.lit(skin), L.mid(skin, .52), L.shade(skin)
    deep = mix(shade, '#05060c', .45)
    ln = mix(deep, L.shade(hair), .5)
    neck = neck_path(base) if base else P(NECK)
    # neck, always a little darker than the face
    fill(c, neck, shade)
    with Clip(c, neck):
        if L.face == 'front':
            fill(c, minus(neck, moved(neck, 46, 0)), mix(shade, lit, .55))
        elif L.face == 'below':
            fill(c, minus(neck, moved(neck, 76, 0)), mix(shade, lit, .85))
        fill(c, P('M-70 60 C-40 104 10 100 60 60 L112 20 L112 -20 L-70 -20 Z'), deep, .55 if L.face != 'below' else .12)
    # head
    fill(c, face, shade)
    with Clip(c, face):
        if L.face == 'front':
            fill(c, P('M-190 -230 L-52 -230 C-46 -176 -62 -140 -58 -104 C-50 -78 -38 -52 -46 -26 C-56 2 -82 10 -84 34 C-84 58 -74 76 -80 110 L-190 110 Z'), lit)
            fill(c, P('M-58 -104 C-50 -78 -38 -52 -46 -26 C-56 2 -82 10 -84 34 C-84 58 -74 76 -80 110 L-46 110 C-44 80 -52 58 -46 38 C-34 10 -8 -14 -12 -44 C-16 -76 -40 -88 -58 -104 Z'), mid)
            fill(c, P('M-124 -100 C-104 -106 -78 -106 -58 -96 C-58 -82 -66 -66 -84 -58 C-100 -56 -112 -66 -118 -80 Z'), mid, .75)
            fill(c, P('M-168 -14 L-124 -14 C-116 -22 -118 -32 -124 -38 C-134 -30 -150 -20 -168 -14 Z'), mid)
        elif L.face == 'below':
            fill(c, P('M-190 -92 C-150 -96 -122 -92 -100 -86 C-78 -78 -64 -62 -40 -58 C-18 -52 -8 -34 -14 -8 C-20 24 -34 50 -40 110 L-190 110 Z'), lit)
            fill(c, P('M-134 -132 C-112 -124 -90 -122 -64 -112 C-60 -100 -70 -90 -86 -92 C-104 -96 -120 -100 -132 -100 Z'), mid)
            fill(c, P('M-166 -30 C-148 -50 -134 -66 -122 -84 C-112 -74 -104 -56 -112 -40 C-124 -32 -144 -28 -166 -22 Z'), mid)
            fill(c, P('M-130 8 C-118 2 -96 6 -90 20 L-122 22 Z'), mid, .28)
        elif L.face == 'top':
            fill(c, P('M-190 -230 L-20 -230 C-30 -180 -60 -150 -80 -132 C-100 -120 -116 -114 -134 -108 L-190 -60 L-176 -22 C-150 -40 -130 -62 -116 -78 C-104 -60 -84 -50 -56 -52 C-70 -36 -100 -24 -118 -16 L-150 -4 L-190 -8 Z'), lit)
            fill(c, P('M-144 26 C-128 24 -112 34 -110 44 L-138 42 Z M-134 62 C-116 60 -100 70 -94 84 L-134 84 Z'), mid)
        elif L.face == 'back':
            fill(c, P('M-60 90 C-30 84 10 60 24 20 L60 60 L-20 120 Z'), mid, .5)
        if rim:
            edge = minus(face, moved(face, 5.5, 2 if L.face != 'below' else -3))
            fill(c, both(edge, P('M-200 -240 L-90 -240 L-90 110 L-200 110 Z')), L.rim, .95 if L.face != 'back' else 1)
    # ear side goes under the hair; mouth
    mx, my = lo[0]
    if jaw > .04:
        a, b = lo[2], lo[1]
        hole = sk.Path()
        hole.moveTo(-138, 17)
        hole.cubicTo(-126, 20, -110, 19, -97, 26 + 4 * jaw)
        hole.cubicTo(-104, 30 + 14 * jaw, b[0] + 14, b[1] + 1, b[0] - 5, b[1] + 1)
        hole.lineTo(a[0] - 4, a[1] - 8)
        hole.close()
        fill(c, hole, mix(deep, '#1a0508', .5))
        with Clip(c, hole):
            fill(c, P('M-140 14 L-100 18 L-104 27 C-112 27 -124 27 -136 25 Z'), L.lit('#efe4cf'), .92)
            fill(c, oval(b[0] + 24, b[1] + 3, 20, 7), L.mid('#9a4a40', .4), .8)
        line(c, P('M-138 17 C-126 20 -110 19 -97 27'), ln, 3)
        line(c, P('M-118 -8 C-102 0 -88 14 -86 34'), ln, 3.2, .55 * jaw)
    elif clench > .02:                                                   # teeth together, the corner pulled back and down
        fill(c, P('M-138 14 C-124 10 -104 15 -92 30 C-106 36 -124 35 -136 31 Z'), mix(deep, '#1a0508', .5))
        fill(c, P('M-135 17 C-124 14 -108 18 -98 29 C-108 32.5 -124 31.5 -133.5 28.5 Z'), L.lit('#f1e6d2'))
        line(c, P('M-135 23 C-124 22 -112 23.5 -101 28'), ln, 1.8, .8)
        line(c, P('M-126 16 V30 M-117 16.5 V31 M-108 20 V31'), ln, 1.4, .55)
        line(c, P('M-118 -8 C-104 0 -90 12 -84 30'), ln, 3.4, .60)
        line(c, P('M-92 30 C-88 34 -87 38 -88 43'), ln, 3.2, .8)
    else:
        line(c, P('M-134 21 C-124 20 -112 22 -102 27'), ln, 4.2)
    line(c, P('M-128 47 C-120 45 -113 47 -108 51'), ln, 3, .55)
    # nose wing and nostril
    line(c, P('M-131 -36 C-121 -33 -118 -20 -126 -12'), ln, 3.4, .75)
    fill(c, P('M-146 -15 C-142 -20 -134 -20 -131 -14 C-136 -12 -142 -12 -146 -15 Z'), deep)
    # eye, seen from the side: short, round in front, open towards the nose
    ey = -76
    o = clamp(eye, 0, 1.15)
    top, low = ey - 17 * o + 3, ey + 7 + 3 * o
    ball = P(f'M-117 {ey + 1:.1f} C-114 {top:.1f} -98 {top - 3:.1f} -76 {ey + 3:.1f} C-88 {low + 1:.1f} -106 {low + 1:.1f} -117 {ey + 1:.1f} Z')
    if o > .08:
        fill(c, ball, L.lit('#efe5d2') if L.face != 'back' else mix(L.shade('#eadfca'), L.rim, .25))
        with Clip(c, ball):
            fill(c, oval(-104 + look[0], ey - 1 + look[1], 8.8, 11.8), '#2a170e')
            fill(c, oval(-105 + look[0], ey - 1 + look[1], 4.6, 6.6), '#050304')
            fill(c, circle(-107.5 + look[0], ey - 5 + look[1], 2.7), '#fffaf0', .95)
            fill(c, P(f'M-124 {top - 16:.1f} L-60 {top - 16:.1f} L-60 {top + 7:.1f} C-84 {top + 2:.1f} -104 {top + 2:.1f} -124 {top + 8:.1f} Z'), deep, .50)
    line(c, P(f'M-120 {ey + 2 + 2 * (1 - o):.1f} C-116 {top - 2:.1f} -98 {top - 5:.1f} -73 {ey + 4:.1f}'), mix(ln, '#140a08', .6), 6.4)
    line(c, P(f'M-113 {ey + 5:.1f} C-104 {low + 2:.1f} -90 {low + 2:.1f} -78 {ey + 5:.1f}'), ln, 2.6, .75)
    if tired:
        line(c, P('M-112 -58 C-103 -51 -92 -50 -82 -54'), ln, 3.0, .50 * tired)
        line(c, P('M-66 -80 L-55 -85 M-66 -73 L-54 -73'), ln, 2.2, .34 * tired)
    # brow: front end near the nose, back end at the temple
    f, b = brow
    fill(c, P(f'M-129 {-111 + f:.1f} C-112 {-125 + f * .6:.1f} -86 {-126 + b * .7:.1f} -58 {-110 + b:.1f} C-86 {-115 + b * .7:.1f} -108 {-112 + f * .6:.1f} -125 {-101 + f:.1f} Z'), mix(L.shade(hair), '#120a08', .55))
    if f > 5:                                                         # frown between the brows
        line(c, P('M-121 -104 C-115 -99 -114 -94 -117 -88 M-112 -100 C-108 -96 -107 -92 -108 -88'), ln, 2.8, .7)
    if f < -5:                                                        # worry: a fold on the forehead
        line(c, P('M-116 -134 C-104 -139 -90 -139 -78 -134'), ln, 2.6, .5)
    # hair, it hangs from the crown and may lag behind the head
    c.save()
    c.translate(0, -226)
    c.skew(sway, 0)
    c.translate(0, 226)
    top_h = P(HAIR_FULL)
    if wet:
        top_h = union(top_h, *[P(d) for d in LOCKS])
    hl, hm, hs = L.lit(hair), L.mid(hair, .5), L.shade(hair)
    hs = mix(hs, '#06060d', .25)
    fill(c, top_h, hs)
    with Clip(c, top_h):
        if L.face in ('front', 'top'):
            fill(c, P('M-150 -110 C-146 -186 -104 -228 -44 -238 C8 -248 52 -240 84 -220 C24 -218 -28 -200 -54 -162 C-80 -160 -108 -152 -131 -126 Z'), hm)
            fill(c, P('M-150 -110 C-146 -186 -104 -224 -48 -232 C-78 -212 -92 -184 -96 -156 C-110 -152 -122 -144 -132 -126 Z'), hl)
            line(c, P('M-44 -176 C-6 -164 24 -120 34 -60 M-20 -190 C30 -176 62 -130 70 -60 M20 -206 C70 -186 98 -130 100 -40'), hm, 5, .8)
            for q, w_ in (('M-128 -146 C-112 -190 -70 -216 -14 -222', 5), ('M-122 -136 C-100 -170 -66 -190 -20 -196', 6), ('M-112 -178 C-86 -210 -40 -230 20 -232', 4), ('M-96 -148 C-84 -164 -66 -174 -44 -178', 4)):
                line(c, P(q), hs, w_, .75)
        elif L.face == 'below':
            line(c, P('M-118 -140 C-96 -170 -60 -190 -14 -196 M-124 -160 C-100 -196 -50 -220 10 -224 M-60 -146 C-20 -140 20 -96 40 -30'), hm, 5, .55)
            line(c, P('M-40 -98 C-20 -60 14 -34 26 6 C34 30 46 52 42 78'), hm, 9)
            line(c, P('M-16 -110 C10 -76 40 -40 52 10 C58 34 64 58 62 80'), hm, 5, .6)
        if rim:
            d = (-6, 5) if L.face == 'back' else (6, 5)
            fill(c, minus(top_h, moved(top_h, *d)), L.rim, .9 if L.face == 'back' else .55)
        line(c, P('M60 -190 C104 -150 118 -80 108 60 M20 -204 C76 -178 92 -100 84 70'), mix(hs, '#000000', .4), 4, .6)
    if wet:
        for d in LOCKS:
            line(c, P(d.split('C')[0] + 'C' + d.split('C')[1]), L.rim, 2.4, .6 * wet)
    c.restore()
    if breath > 0:                                                     # cold breath from the mouth
        for i in range(4):
            glow(c, -170 - 44 * i * (.6 + breath), 16 - 12 * i * breath, (22 + 17 * i) * (.6 + .6 * breath), L.rim, .24 * (1 - breath) * (1 - i * .16))


# ---------------------------------------------------------------- the old knight, drawn looking left, mirrored in the film
def old_knight(c, L, eye=.6, look=(-2, 0), brow=(0, 0), jaw=0.0, breath=0.0, rim=True, hood='#33405f'):
    """Hood, broken nose, heavy brow, grey beard. A tired teacher."""
    skin, beard = '#c08a62', '#b9b4a8'
    lit, mid, shade = L.lit(skin), L.mid(skin, .5), L.shade(skin)
    deep = mix(shade, '#05060c', .5)
    ln = mix(deep, '#1a100c', .5)
    face = P('M-30 -176 C-92 -182 -120 -168 -128 -132 C-132 -118 -133 -110 -128 -101 C-138 -86 -150 -70 -152 -60 C-160 -48 -176 -34 -180 -22 '
             'C-181 -10 -166 -6 -152 -6 C-140 -6 -134 -2 -132 4 L-120 30 L-40 60 L0 40 C10 -40 4 -110 -30 -176 Z')
    bl, bm, bs = L.lit(beard), L.mid(beard, .45), L.shade(beard)
    # hood behind and neck cloth
    hl, hm, hs = L.lit(hood), L.mid(hood, .45), mix(L.shade(hood), '#05060c', .2)
    back = P('M-96 -196 C-60 -262 60 -276 130 -206 C196 -140 196 0 214 92 C226 160 262 230 322 296 C236 384 70 404 -44 336 C-60 180 -36 120 -20 70 Z')
    fill(c, back, hs)
    line(c, P('M322 296 C236 384 70 404 -44 336'), mix(hs, hm, .55), 7, .9)      # short cape over the shoulders
    fill(c, face, shade)
    with Clip(c, face):
        if L.face == 'below':
            fill(c, P('M-200 -92 C-150 -100 -120 -86 -96 -84 C-74 -76 -58 -60 -34 -52 C-14 -44 -10 -20 -20 10 L-60 80 L-200 80 Z'), lit)
            fill(c, P('M-138 -134 C-112 -128 -88 -124 -60 -114 C-58 -102 -72 -92 -88 -94 C-108 -98 -122 -102 -138 -102 Z'), mid)
            fill(c, P('M-184 -30 C-160 -52 -146 -72 -132 -90 C-120 -78 -112 -56 -120 -38 C-134 -28 -160 -24 -184 -22 Z'), mid)
        elif L.face == 'front':
            fill(c, P('M-200 -230 L-60 -230 C-52 -170 -66 -130 -60 -100 C-52 -74 -40 -50 -48 -22 L-60 60 L-200 60 Z'), lit)
            fill(c, P('M-60 -100 C-52 -74 -40 -50 -48 -22 L-60 60 L-26 60 L-14 -36 C-20 -70 -40 -84 -60 -100 Z'), mid)
            fill(c, P('M-134 -100 C-112 -108 -84 -106 -60 -96 C-60 -80 -72 -64 -90 -58 C-108 -56 -122 -68 -130 -84 Z'), mid, .85)
        if rim:
            fill(c, both(minus(face, moved(face, 6, -2 if L.face == 'below' else 2)), P('M-200 -240 L-96 -240 L-96 30 L-200 30 Z')), L.rim, .9)
    # wrinkles: brow, crow's feet, cheek
    for d, w, a in (('M-124 -146 C-108 -152 -88 -152 -70 -146', 3, .45), ('M-120 -160 C-104 -166 -86 -166 -68 -160', 3, .35),
                    ('M-56 -78 L-34 -88 M-54 -70 L-30 -72 M-56 -62 L-34 -56', 3, .6), ('M-118 -44 C-106 -30 -102 -14 -106 2', 4, .6), ('M-100 -48 C-86 -40 -76 -28 -74 -12', 3, .4)):
        line(c, P(d), ln, w, a)
    line(c, P('M-140 -34 C-128 -30 -126 -16 -134 -8'), ln, 4, .8)
    fill(c, P('M-160 -10 C-154 -18 -144 -18 -140 -10 C-146 -7 -154 -7 -160 -10 Z'), deep)
    # eye, deep under the brow
    ex, ey = -96, -78
    o = clamp(eye, 0, 1.1)
    top, low = ey - 12 * o + 3, ey + 6 + 2 * o
    ball = P(f'M-114 {ey + 2:.1f} C-106 {top:.1f} -90 {top - 1:.1f} -70 {ey + 5:.1f} C-84 {low + 1:.1f} -102 {low:.1f} -114 {ey + 2:.1f} Z')
    if o > .08:
        fill(c, ball, L.lit('#e6dac4'))
        with Clip(c, ball):
            fill(c, oval(-102 + look[0], ey + look[1], 8, 10), '#1c2436')
            fill(c, circle(-105 + look[0], ey - 4 + look[1], 2.4), '#fffaf0', .95)
    line(c, P(f'M-118 {ey + 2 + 2 * (1 - o):.1f} C-108 {top - 1:.1f} -90 {top - 2:.1f} -64 {ey + 7:.1f}'), mix(ln, '#0c0604', .6), 6.4)
    line(c, P(f'M-110 {ey + 6:.1f} C-100 {low + 3:.1f} -86 {low + 3:.1f} -70 {ey + 8:.1f}'), ln, 3, .8)
    line(c, P('M-110 -58 C-98 -48 -82 -48 -68 -56 M-104 -50 C-94 -42 -82 -42 -72 -48'), ln, 3, .5)
    f, b = brow
    fill(c, P(f'M-140 {-110 + f:.1f} C-122 {-130 + f * .6:.1f} -88 {-130 + b * .7:.1f} -52 {-104 + b:.1f} C-66 {-108 + b:.1f} -78 {-108 + b * .7:.1f} -92 {-108 + b * .6:.1f} C-108 {-106 + f * .6:.1f} -124 {-100 + f:.1f} -138 {-94 + f:.1f} Z'), bm if L.face != 'back' else bs)
    line(c, P(f'M-138 {-108 + f:.1f} C-120 {-122 + f * .6:.1f} -96 {-122 + b * .7:.1f} -66 {-110 + b:.1f}'), bl, 3, .7)
    # beard and moustache
    dj = 12 * jaw
    beard_p = smooth([(-150, 0), (-162, 22 + dj * .4), (-158, 52 + dj), (-172, 92 + dj), (-160, 136 + dj), (-128, 172 + dj), (-104, 214 + dj * .8), (-84, 176 + dj * .5),
                      (-46, 150), (-14, 104), (4, 50), (8, -6), (0, -56), (-22, -44), (-34, -14), (-62, 2), (-96, -2), (-124, -6)], True, .55)
    fill(c, beard_p, bs)
    with Clip(c, beard_p):
        if L.face == 'below':
            fill(c, P('M-190 -10 C-150 6 -120 4 -96 14 C-60 30 -52 70 -70 120 L-90 220 L-190 220 Z'), bm)
            fill(c, P('M-190 -10 L-150 -4 C-128 20 -124 60 -132 100 C-138 130 -126 160 -108 214 L-190 220 Z'), bl)
        else:
            fill(c, P('M-190 -10 L-110 -6 C-96 30 -90 80 -104 120 L-100 220 L-190 220 Z'), bm)
            fill(c, P('M-190 -10 L-140 -4 C-126 24 -124 60 -136 100 L-120 200 L-190 220 Z'), bl)
        for d in ('M-120 14 C-100 60 -104 110 -112 170', 'M-88 14 C-66 60 -74 110 -92 160', 'M-52 10 C-34 50 -44 90 -64 130', 'M-22 -10 C-10 30 -18 62 -34 96', 'M-146 36 C-138 70 -142 108 -138 140'):
            line(c, P(d), bs, 4.5, .8)
        if rim:
            fill(c, both(minus(beard_p, moved(beard_p, 6, -3)), P('M-200 -20 L-90 -20 L-90 230 L-200 230 Z')), L.rim, .7)
    fill(c, P(f'M-158 -4 C-140 -10 -118 -6 -98 6 C-88 14 -78 28 -70 40 C-92 38 -112 30 -126 22 C-140 26 -152 30 -166 32 C-164 20 -164 8 -158 -4 Z'), bm)
    line(c, P('M-156 0 C-138 -4 -116 2 -92 18 M-160 14 C-144 10 -128 12 -112 20'), bl, 4, .85)
    if jaw > .05:
        fill(c, P(f'M-150 {24 + dj * .2:.1f} C-136 {24:.1f} -124 {24:.1f} -112 {28:.1f} C-122 {30 + dj:.1f} -138 {32 + dj:.1f} -150 {30 + dj:.1f} Z'), deep)
    # hood, front edge folds over the brow
    front = P('M-104 -190 C-130 -176 -140 -160 -138 -148 C-110 -170 -70 -170 -40 -150 C-6 -126 14 -84 16 -40 C18 10 4 70 -30 120 C-44 150 -60 190 -70 236 L30 236 '
              'C40 170 66 120 74 60 C84 -20 70 -110 20 -164 C-20 -204 -70 -214 -104 -190 Z')
    fill(c, front, hs)
    with Clip(c, front):
        with Clip(c, P('M-300 -300 H300 V190 H-300 Z')):
            fill(c, minus(front, moved(front, 26, 10 if L.face != 'below' else -14)), hm)
            fill(c, minus(front, moved(front, 12, 6 if L.face != 'below' else -8)), hl)
        line(c, P('M-20 -140 C40 -96 50 0 24 90 C10 140 -10 190 -14 236'), hs, 7, .7)
    line(c, P('M96 -150 C150 -60 130 60 170 200 M60 -200 C140 -150 150 -60 160 40'), mix(hs, '#000000', .5), 6, .6)
    if L.face == 'back' and rim:
        fill(c, minus(back, moved(back, -7, 6)), L.rim, .8)
    if breath > 0:
        for i in range(4):
            glow(c, -196 - 52 * i * (.6 + breath), 6 - 16 * i * breath, (26 + 20 * i) * (.6 + .6 * breath), L.rim, .28 * (1 - breath) * (1 - i * .16))
