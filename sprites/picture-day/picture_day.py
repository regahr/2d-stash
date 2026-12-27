"""A dad with a beard, his daughter and her hair, a dog with a braid, drawn with numbers and written as SVG paths.
Coordinates are the film's: a 1080 x 1920 upright picture. Heads are drawn from the middle of the face.
The basic shapes, hands, arms and eyes come from the ice tea sprites (../es-teh/es_teh.py)."""
import math, os, random, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'es-teh'))
import es_teh as E
from es_teh import HOT, SHADE, N, clip, path, stroke, rect, shape, ellipse, arm, hand, fist, eye

INK, CREAM, GOLD, LIME, LIME_D = '#33141F', '#FFF0DA', '#FFC64A', '#D4FF3F', '#93B81E'
FONT_WORDS, FONT_TALK = E.FONT_WORDS, E.FONT_TALK      # the film used DIN Condensed Bold and Arial Rounded Bold (not included)

_HAIR = dict(hair='#5A1F1C', hair_hi='#A2452F')
RED = dict(HOT, skin='#F3BC92', sh='#C06A45', cheek='#E4482C', soft=False, **_HAIR)           # days 1 to 3
BLUE = dict(SHADE, skin='#EFB78F', sh='#B9775A', cheek='#E8604A', soft=True, **_HAIR)         # the school photo

FILTERS = ('<filter id="soft" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="9"/></filter>'
           '<filter id="ramp" filterUnits="userSpaceOnUse" x="-600" y="-200" width="3400" height="2320"><feGaussianBlur stdDeviation="30"/></filter>')


def g(inner, tr='', extra=''):
    return f'<g transform="{tr}" {extra}>{inner}</g>' if tr or extra else inner


def at(x, y, k, inner):
    return f'<g transform="translate({x} {y}) scale({k})">{inner}</g>'


def text(x, y, size, s, fill, font=FONT_WORDS):
    return f'<text x="{x}" y="{y}" font-family="{font}" font-weight="700" font-size="{size}" text-anchor="middle" fill="{fill}">{s}</text>'


# ---------------------------------------------------------------- faces
# brows: left (x0 y0 cx cy x1 y1), then right
BROWS = dict(focus=(-140, -84, -92, -100, -40, -66, 40, -66, 92, -100, 140, -84),
             fear=(-142, -92, -100, -112, -44, -142, 44, -142, 100, -112, 142, -92),
             proud=(-142, -118, -92, -156, -42, -126, 42, -126, 92, -156, 142, -118),
             flat=(-122, -84, -78, -84, -34, -84, 34, -84, 78, -84, 122, -84),
             one=(-122, -80, -78, -80, -34, -80, 34, -100, 80, -140, 124, -106))


def brows(name, w):
    return stroke('M{} {} Q{} {} {} {} M{} {} Q{} {} {} {}'.format(*BROWS[name]), INK, w)


def mouth(kind, y=150, k=1):
    if kind == 'flat': return stroke(f'M{-34 * k} {y} H{34 * k}', INK, 13)
    if kind == 'frown': return stroke(f'M{-34 * k} {y + 8} Q0 {y - 14} {34 * k} {y + 8}', INK, 13)
    if kind == 'smirk': return stroke(f'M{-34 * k} {y + 4} Q{10 * k} {y + 16} {40 * k} {y - 12}', INK, 13)
    if kind == 'tongue':
        return stroke(f'M{-40 * k} {y + 4} Q0 {y - 12} {40 * k} {y}', INK, 13) + path(
            f'M{10 * k} {y - 4} C{8 * k} {y + 40} {44 * k} {y + 44} {44 * k} {y - 2}Z', '#F0776A', f'stroke="{INK}" stroke-width="9" stroke-linejoin="round"')
    if kind == 'grit':
        d = f'M{-58 * k} {y - 18} Q0 {y - 30} {58 * k} {y - 18} Q{66 * k} {y + 8} {54 * k} {y + 26} Q0 {y + 36} {-54 * k} {y + 26} Q{-66 * k} {y + 8} {-58 * k} {y - 18}Z'
        return path(d, '#fff', f'stroke="{INK}" stroke-width="11" stroke-linejoin="round"') + stroke(
            f'M{-56 * k} {y + 3} H{56 * k} M{-28 * k} {y - 22} V{y + 28} M0 {y - 24} V{y + 30} M{28 * k} {y - 22} V{y + 28}', INK, 6)
    # 'laugh', or 'gap' with a missing tooth
    d = f'M{-66 * k} {y - 22} Q0 {y - 6} {66 * k} {y - 22} C{62 * k} {y + 44} {30 * k} {y + 62} 0 {y + 62} C{-30 * k} {y + 62} {-62 * k} {y + 44} {-66 * k} {y - 22}Z'
    c = clip(d)
    teeth = path(f'M{-70 * k} {y - 30} H{70 * k} V{y + 4} Q0 {y + 18} {-70 * k} {y + 4}Z', '#fff') + (rect(2 * k, y - 26, 24 * k, 44, '#6B1F2A') if kind == 'gap' else '')
    return path(d, '#6B1F2A') + f'<g clip-path="url(#{c})">{teeth}<ellipse cx="4" cy="{y + 58}" rx="{40 * k}" ry="22" fill="#F0776A"/></g>' + stroke(d, INK, 10)


def eyes(dx, w, h, look, pr, skin, lid=0, happy=False):
    if happy: return ''.join(stroke(f'M{s * dx - w / 2} 14 Q{s * dx} -34 {s * dx + w / 2} 14', INK, 14) for s in (-1, 1))
    return ''.join(eye(s * dx, 0, w, h, look[0], look[1], pr, skin, lid=lid) for s in (-1, 1))


# ---------------------------------------------------------------- bows, braids
def bow(x, y, k=1, c=LIME, d=LIME_D):
    return at(x, y, k, path('M0 0 C-30 -52 -92 -58 -96 -14 C-98 34 -40 36 0 0Z', c) + path('M0 0 C30 -52 92 -58 96 -14 C98 34 40 36 0 0Z', c)
              + stroke('M-20 -6 Q-50 -26 -72 -16 M20 -6 Q50 -26 72 -16', d, 9) + path('M-8 6 L-44 78 L-18 70 L-2 90 L4 10Z', c)
              + path('M8 6 L44 78 L18 70 L2 90 L-4 10Z', c) + rect(-20, -20, 40, 38, d, 14))


def rope(pts, w, hr, hi):
    """a braid along points: two leaning lumps per piece, thinner toward the end"""
    o = []
    for i, ((x, y), (x2, y2)) in enumerate(zip(pts, pts[1:])):
        a = math.degrees(math.atan2(y2 - y, x2 - x)) - 90; q = w * (1 - .045 * i)
        for s in (-1, 1):
            o.append(f'<g transform="translate({x:.0f} {y:.0f}) rotate({a:.0f}) translate({s * q * .36:.0f} 0) rotate({s * -34})">'
                     + path(ellipse(0, 0, q * .52, q * .60), hr) + stroke(f'M{-q * .22:.0f} {-q * .2:.0f} q{q * .22:.0f} {-q * .16:.0f} {q * .44:.0f} 0', hi, 8) + '</g>')
    return ''.join(o)


# point lists for the right side, in the girl's head coordinates
STRAIGHT = [(178, 118), (186, 195), (184, 272), (176, 349), (168, 421)]                      # a good braid
STICKING_OUT = [(188, -10), (224, 20), (248, 62), (287, 89), (311, 132), (345, 163)]         # day 2
CROOKED = [(222, 14), (288, -12), (356, -18), (418, 0), (454, 50), (460, 118), (452, 180), (446, 222)]  # drawn, not in the final cut


def braid(p, pts, side=1, swing=0.0, tie=True, stray=False, bowk=.8):
    """side -1 mirrors. swing: degrees around the root. stray: loose hairs sticking out"""
    pts = [(side * x, y) for x, y in pts]
    o = []
    if stray:
        r = random.Random(9)
        for x, y in pts:
            for _ in range(2):
                a = r.uniform(0, 6.28); L = r.uniform(58, 92)
                o.append(stroke(f'M{x} {y} q{L * .6 * math.cos(a + .6):.0f} {L * .6 * math.sin(a + .6):.0f} {L * math.cos(a):.0f} {L * math.sin(a):.0f}', p['hair'], 16))
    o.append(rope(pts, 82 if stray else 92, p['hair'], p['hair_hi']))
    if tie: o.append(bow(pts[-1][0], pts[-1][1] + (-30 if stray else 5), bowk))
    return g(''.join(o), f'rotate({swing:.2f} {pts[0][0]} {pts[0][1]})')


def beard_braid(p, grow=1.0):
    """five pieces and a bow under the beard. grow squashes it up toward the chin (1 = full)"""
    hr, hi = p['hair'], p['hair_hi']; b = []
    for i in range(5):
        y = 376 + i * 62; w = 88 - i * 9
        for s in (-1, 1):
            b.append(f'<g transform="translate({s * w * .42:.0f} {y}) rotate({s * -32})">' + path(ellipse(0, 0, w * .58, 42), hr)
                     + stroke(f'M{-w * .3:.0f} -8 q{w * .3:.0f} -10 {w * .6:.0f} 0', hi, 7) + '</g>')
    b.append(bow(0, 376 + 5 * 62 - 14, 1.15))
    return g(''.join(b), f'translate(0 340) scale(1 {grow}) translate(0 -340)')


# ---------------------------------------------------------------- Dad
def dad_head(p, look=(0, 20), lid=0, brow='flat', mo='flat', pr=18, eh=100, cheek=.55, happy=False, braided=False):
    hr, hi = p['hair'], p['hair_hi']; face_o, beard_o = [], []
    for s in (-1, 1): face_o.append(path(ellipse(s * 206, 8, 30, 48), p['skin']) + stroke(f'M{s * 202} -12 q{s * 20} 6 {s * 8} 38', p['sh'], 9))
    face = 'M-196 -70 C-196 -220 -120 -262 0 -262 C120 -262 196 -220 196 -70 L200 70 C200 190 130 262 0 262 C-130 262 -200 190 -200 70Z'
    face_o.append(shape(face, p['skin'], [('M-60 -280 C-150 -110 -160 90 -80 280 L-260 280 L-260 -280Z', p['sh'], .6)], p['soft']))
    face_o.append(''.join(path(ellipse(s * 132, 78, 44, 26), p['cheek'], f'opacity="{cheek}"') for s in (-1, 1)))
    B = 'M-206 30 C-196 70 -176 92 -140 96 C-96 98 -70 78 -40 76 C-16 74 16 74 40 76 C70 78 96 98 140 96 C176 92 196 70 206 30 C226 140 214 250 150 318 C110 356 60 366 0 366 C-60 366 -110 356 -150 318 C-214 250 -226 140 -206 30Z'
    beard_o.append(shape(B, hr, [('M-60 60 C-150 140 -130 280 -60 380 L-260 380 V20Z', '#000', .16)]))
    beard_o.append(stroke('M-150 236 q22 42 58 56 M150 236 q-22 42 -58 56 M-40 306 q40 18 80 0 M-172 150 q4 40 20 62 M172 150 q-4 40 -20 62', hi, 12))
    beard_o.append(path('M-74 128 C-60 104 60 104 74 128 C82 176 50 212 0 212 C-50 212 -82 176 -74 128Z', p['skin']))
    beard_o.append(path('M-100 122 C-96 84 -50 74 0 92 C50 74 96 84 100 122 C70 136 40 122 0 122 C-40 122 -70 136 -100 122Z', hr))
    nose = shape('M-26 20 C-60 52 -48 100 0 100 C48 100 60 52 26 20Z', p['skin'], [('M-60 10 C-20 40 -20 90 0 110 L-70 110Z', p['sh'], .55)], p['soft']) + stroke('M-40 78 q40 34 80 0', p['sh'], 9)
    hair = (path('M-214 -66 C-236 -190 -190 -300 -70 -318 C-20 -350 130 -350 186 -278 C236 -230 232 -140 212 -66 C196 -110 190 -150 168 -176 C90 -160 -20 -166 -96 -214 C-120 -180 -190 -160 -214 -66Z', hr)
            + stroke('M-60 -270 C0 -312 100 -308 150 -262 M-96 -236 C-30 -200 60 -196 140 -208 M-150 -250 q20 -28 50 -34', hi, 14))
    o = (N('face', ''.join(face_o)) + N('beard', ''.join(beard_o)) + N('eyes', eyes(86, 92, eh, look, pr, p['skin'], lid, happy))
         + N('nose', nose) + N('brows', brows(brow, 25)) + N('mouth', mouth(mo, 160, .9)) + N('hair', hair))
    return o + (N('beard_braid', beard_braid(p)) if braided else '')


def body(p, w, sy, col, shade, h, neckw):
    """torso and neck. w = half width, sy = shoulder line, h = how far down it runs"""
    b = (f'M{-neckw} {sy - 6} C{-w * .5} {sy + 14} {-w * .82} {sy + 10} {-w} {sy + 50} C{-w * 1.12} {sy + 90} {-w * 1.05} {sy + 300} {-w * .95} {sy + h} H{w * .95} '
         f'C{w * 1.05} {sy + 300} {w * 1.12} {sy + 90} {w} {sy + 50} C{w * .82} {sy + 10} {w * .5} {sy + 14} {neckw} {sy - 6} Q0 {sy + 56} {-neckw} {sy - 6}Z')
    return path(f'M{-neckw} 150 V{sy} Q0 {sy + 70} {neckw} {sy} V150Z', p['sh']) + shape(
        b, col, [(f'M{-w * 1.3} {sy - 40} H{-w * .55} C{-w * .75} {sy + 120} {-w * .55} {sy + 300} {-w * .62} {sy + h} H{-w * 1.3}Z', shade, 1)], p['soft'])


def mirror(q):
    return (1080 - q[0], q[1])


def dad(p, shirt, arms='grip', h=640, **face):
    """the whole man where he stands in the film: face at (540, 690), drawn at 0.92.
    arms: 'grip' (in her hair), 'open' (look what I made), 'hips' (cool), 'rest'"""
    col, shade = shirt
    pose = dict(grip=((250, 985), (262, 1160), -120), open=((160, 1211), (140, 1012), 180),
                hips=((95, 1172), (262, 1282), -57), rest=(None, (262, 1160), -120))[arms]
    el, hd, ang = pose
    a = []
    for flip, name in ((False, 'arm_left'), (True, 'arm_right')):
        sh = (830, 985) if flip else (250, 985)
        if arms in ('grip', 'rest'):   # elbows out, worked out from the hand
            elbow = (960, 1190) if flip else (120, 1190)
        else:
            elbow = mirror(el) if flip else el
        a.append(N(name, arm(p, sh, elbow, mirror(hd) if flip else hd, flip, col, shade, 1.0, ang=ang)))
    torso = at(540, 690, .92, N('torso', body(p, 372, 262, col, shade, h, 84)) + N('head', dad_head(p, **face)))
    return torso + ''.join(a) if arms in ('grip', 'rest') else ''.join(a) + torso


# ---------------------------------------------------------------- Daughter
FRINGE = 'M-196 -40 C-206 -170 -120 -238 0 -238 C120 -238 206 -170 196 -40 C170 -90 150 -120 120 -136 C96 -100 60 -104 44 -146 C10 -104 -40 -100 -60 -142 C-90 -110 -120 -110 -140 -120 C-170 -100 -184 -80 -196 -40Z'
PARTED = 'M-198 -10 C-206 -170 -120 -244 0 -244 C120 -244 206 -170 198 -10 C188 -100 120 -150 0 -196 C-120 -150 -188 -100 -198 -10Z'


def hair_back(p, state):
    """behind the head. 'wild' (day 1) and 'half' (day 2) are loose strands, 'tied' is smooth"""
    hr, hi = p['hair'], p['hair_hi']
    if state == 'tied':
        return path('M-206 20 C-236 -190 -140 -262 0 -262 C140 -262 236 -190 206 20Z', hr)
    n, (lo, up), (ex, ey, rx, ry) = (46, (330, 470), (0, -110, 290, 235)) if state == 'wild' else (26, (190, 270), (0, -60, 236, 205))
    r = random.Random(4); o = []
    for i in range(n):
        a = math.radians(-205 + i * 230 / (n - 1) + r.uniform(-4, 4)); L = r.uniform(lo, up)
        b = a + r.uniform(-.35, .35); e = a + r.uniform(-.14, .14); e2 = a + r.uniform(-.14, .14)
        w = r.choice((34, 42, 54, 60))
        if abs(math.degrees(a) + 90) < 42: L = min(L, 315)          # in front of her dad's mouth: kept low
        x0, y0 = 130 * math.cos(a), -70 + 130 * math.sin(a)
        o.append(stroke(f'M{x0:.0f} {y0:.0f} Q{L * .7 * math.cos(b):.0f} {-90 + L * .7 * math.sin(b):.0f} {L * 1.08 * math.cos(e):.0f} {-90 + L * math.sin(e2):.0f}', hr if i % 5 else hi, w))
    o.append(path(ellipse(ex, ey, rx, ry), hr))
    for i in range(11):
        a = math.radians(-200 + i * 22)
        o.append(stroke(f'M{190 * math.cos(a):.0f} {-90 + 190 * math.sin(a):.0f} q{70 * math.cos(a + 1):.0f} {70 * math.sin(a + 1):.0f} {110 * math.cos(a):.0f} {110 * math.sin(a):.0f}', hi, 13))
    return ''.join(o)


def girl_head(p, parted=False, look=(0, -20), lid=.36, brow='flat', mo='flat', pr=19, cheek=.6):
    hr, hi = p['hair'], p['hair_hi']; face_o = []
    for s in (-1, 1): face_o.append(path(ellipse(s * 184, 24, 24, 38), p['skin']))
    face = 'M0 -206 C112 -206 176 -140 184 -30 C192 60 206 96 176 146 C140 200 70 218 0 218 C-70 218 -140 200 -176 146 C-206 96 -192 60 -184 -30 C-176 -140 -112 -206 0 -206Z'
    face_o.append(shape(face, p['skin'], [('M-50 -220 C-130 -90 -150 90 -70 240 L-240 240 L-240 -220Z', p['sh'], .5)], p['soft']))
    face_o.append(''.join(path(ellipse(s * 124, 92, 46, 28), p['cheek'], f'opacity="{cheek}"')
                          + ''.join(f'<circle cx="{s * (104 + q * 20)}" cy="{70 + (q % 2) * 18}" r="6" fill="{p["sh"]}"/>' for q in range(3)) for s in (-1, 1)))
    if parted: front = path(PARTED, hr) + stroke('M0 -240 V-198 M-30 -206 C-90 -186 -146 -140 -168 -86 M30 -206 C90 -186 146 -140 168 -86', hi, 11)
    else: front = path(FRINGE, hr) + stroke('M-120 -190 q60 -36 116 -14 M40 -200 q60 0 96 36', hi, 13)
    return (N('face', ''.join(face_o)) + N('eyes', eyes(82, 98, 108, look, pr, p['skin'], lid)) + N('brows', brows(brow, 16))
            + N('nose', stroke('M-12 72 q12 14 26 0', p['sh'], 12)) + N('mouth', mouth(mo, 136, .85)) + N('fringe', front))


def girl(p, hair='wild', h=470, lean=0, **face):
    """the girl from the middle of her face. hair: wild | half | sticking | one | two.
    lean: day 2, she tips her head (28) so the braid hangs straight"""
    parted = hair in ('one', 'two')
    br = ''
    if hair == 'sticking': br = N('braid', rope(STICKING_OUT, 92, p['hair'], p['hair_hi']) + bow(347, 166, .7))
    elif hair == 'one': br = N('braid', braid(p, STRAIGHT))
    elif hair == 'two': br = N('braid_left', braid(p, STRAIGHT, -1)) + N('braid_right', braid(p, STRAIGHT))
    back = N('hair_back', hair_back(p, 'tied' if parted else ('wild' if hair == 'wild' else 'half')))
    tip = f'rotate({lean} 0 200)' if lean else ''
    return g(back, tip) + N('torso', body(p, 232, 214, '#FFD45E', '#E89A2E', h, 52)) + g(N('head', girl_head(p, parted, **face)) + br, tip)


def strings_fist(p, x=942, y=1215, length=340):
    """her small fist with three lime strings (stage coordinates of the film)"""
    st = []
    for i in range(3):
        x0, x1 = x - 56 + i * 34, x - 160 + i * 100
        d = f'M{x0:.0f} {y + 6:.0f} C{x0 - 6:.0f} {y + length * .4:.0f} {x1:.0f} {y + length * .65:.0f} {x1:.0f} {y + length:.0f}'
        st.append(N(f'string_{i + 1}', stroke(d, INK, 45) + stroke(d, LIME, 29)))
    sh, el = (735, 1610), (915, 1470)
    a = arm(p, sh, el, (x, y), True, '#FFD45E', '#E89A2E', .72, ang=180, no_hand=True)
    return N('arm', a) + ''.join(st) + N('fist', g(fist(p, x, y, .72), f'rotate(90 {x} {y})'))


def strings(length=340):
    return ''.join(N(f'string_{i + 1}', stroke(f'M{i * 70} 0 C{i * 70 - 24} {length * .35} {i * 70 + 26} {length * .65} {i * 70} {length}', INK, 45)
                     + stroke(f'M{i * 70} 0 C{i * 70 - 24} {length * .35} {i * 70 + 26} {length * .65} {i * 70} {length}', LIME, 29)) for i in range(3))


# ---------------------------------------------------------------- the dog
def dog(look=(14, -4), shut=False, braided=True):
    """from the middle of its face"""
    fur, dk, creamy, ds = '#D99A58', '#8A5430', '#FBEBD0', '#B97A40'
    chest = shape('M-130 90 C-175 200 -190 400 -185 560 H185 C190 400 175 200 130 90Z', fur, [('M-240 60 H-100 C-135 250 -130 450 -130 720 H-240Z', ds, 1)])
    chest += path('M-70 190 C-90 300 -60 420 0 470 C60 420 90 300 70 190Z', creamy)
    head = 'M0 -165 C105 -165 160 -100 160 0 C160 105 95 160 0 160 C-95 160 -160 105 -160 0 C-160 -100 -105 -165 0 -165Z'
    ear = lambda s: g(path('M0 0 C55 -20 100 20 108 90 C118 170 100 215 62 210 C28 205 20 150 8 100 C0 60 -12 24 0 0Z', dk), f'translate({s * 108} -128) scale({s} 1)')
    ey = []
    for s in (-1, 1):
        ey.append(stroke(f'M{s * 62 - 32} -22 q32 16 64 0', INK, 11) if shut else eye(s * 62, -28, 70, 76, look[0], look[1], 15, fur, lid=.46))
        ey.append(stroke(f'M{s * 32} -86 H{s * 96}', INK, 12))
    nose = path('M-36 32 C-20 20 20 20 36 32 C30 60 10 70 0 70 C-10 70 -30 60 -36 32Z', INK) + stroke('M0 68 V96 M-30 104 H30', INK, 10)
    paws = ''.join(path(ellipse(s * 118, 335, 62, 46), creamy) + stroke(f'M{s * 118 - 20} 342 v26 M{s * 118 + 20} 342 v26', ds, 9) for s in (-1, 1))
    o = (N('chest', chest) + N('head', shape(head, fur, [('M-40 -180 C-110 -60 -120 70 -50 180 L-200 180 L-200 -180Z', ds, .8)])))
    o += N('ears', ear(-1) + ear(1)) + N('muzzle', path(ellipse(0, 72, 86, 66), creamy)) + N('eyes', ''.join(ey)) + N('nose', nose)
    if braided: o += N('braid', rope([(172, 58), (182, 120), (182, 180), (178, 238)], 64, dk, ds) + bow(178, 242, .6))
    return o + N('paws', paws)


# ---------------------------------------------------------------- things
def comb(c=GOLD):
    return rect(-120, -26, 240, 34, c, 14) + ''.join(rect(-112 + i * 21, 0, 12, 62, c, 5) for i in range(11))


def spoon():
    return rect(-14, -150, 28, 190, '#C9D6DC', 14) + path(ellipse(0, -170, 44, 58), '#E4EEF2')


def hairbrush():
    return rect(318, 1822, 96, 30, '#C98A4B', 15) + rect(404, 1814, 118, 46, '#C98A4B', 22) + stroke(' '.join(f'M{x} 1812 v-16' for x in range(424, 510, 18)), INK, 8)


def toothbrush_cup():
    o = g(rect(-9, -100, 18, 112, '#3FA39A', 9) + rect(-15, -118, 30, 34, CREAM, 8), 'translate(962 1752) rotate(-16)')
    o += g(rect(-9, -100, 18, 112, '#F0776A', 9) + rect(-15, -118, 30, 34, CREAM, 8), 'translate(1004 1752) rotate(14)')
    return o + path('M934 1742 H1032 L1022 1852 H944Z', '#5E9BD4') + rect(930, 1736, 106, 18, '#86BCE4', 9)


def hair_tie_jar():
    ties = ((1092, 1826, '#F0623C'), (1132, 1828, '#8E5BC0'), (1112, 1800, GOLD), (1096, 1778, '#3FA39A'), (1136, 1784, '#E8604A'))
    return (rect(1064, 1752, 100, 100, '#DDEFF2', 22) + ''.join(f'<circle cx="{x}" cy="{y}" r="15" fill="none" stroke="{c}" stroke-width="10"/>' for x, y, c in ties)
            + rect(1070, 1736, 88, 24, '#C9452B', 8))


PHOTO_WINDOW = 'M70 330 H1010 V1610 H70Z'


def photo_print(inner='', title='PICTURE DAY'):
    """the white school-photo print. inner is clipped to its window; with no inner the window is left empty"""
    if inner:
        frame = (rect(52, 322, 1000, 1480, INK, 10, 'opacity=".18"') + rect(30, 290, 1020, 1500, '#FFFDF5', 12)
                 + f'<g clip-path="url(#{clip(PHOTO_WINDOW)})">{inner}</g>')
    else:    # the shadow has the same hole, so nothing shows through the window
        frame = path('M52 322 H1052 V1802 H52Z ' + PHOTO_WINDOW, INK, 'opacity=".18" fill-rule="evenodd"')
        frame += path('M42 290 H1038 Q1050 290 1050 302 V1778 Q1050 1790 1038 1790 H42 Q30 1790 30 1778 V302 Q30 290 42 290Z ' + PHOTO_WINDOW,
                      '#FFFDF5', 'fill-rule="evenodd"')
    return N('paper', frame) + N('title', text(540, 1730, 92, title, INK))


def bubble(box, tail, lines, size=64):
    """a speech bubble: box (x1, y1, x2, y2), the tail points at the mouth"""
    x1, y1, x2, y2 = box
    a = max(x1 + 60, min(x2 - 130, tail[0] - 30)); up = tail[1] < y1
    t = f'M{a} {y1 + 4} L{tail[0]} {tail[1]} L{a + 80} {y1 + 4}Z' if up else f'M{a} {y2 - 4} L{tail[0]} {tail[1]} L{a + 80} {y2 - 4}Z'
    h = (y2 - y1) / len(lines); r = min(58, (y2 - y1) / 2)
    return (f'<g transform="translate(9 13)" opacity=".18">{rect(x1, y1, x2 - x1, y2 - y1, INK, r)}{path(t, INK)}</g>'
            + rect(x1, y1, x2 - x1, y2 - y1, '#FAF3E3', r) + path(t, '#FAF3E3')
            + ''.join(text((x1 + x2) / 2, y1 + h * (i + .5) + size * .35, size, s, '#2B1D19', FONT_TALK) for i, s in enumerate(lines)))


def day_plate(a, b):
    return rect(90, 250, 900, 206, INK, 26) + text(540, 338, 86, a, GOLD) + text(540, 422, 76, b, CREAM)


def day_tag(a):
    return rect(65, 275, 240, 120, INK, 26) + text(185, 366, 84, a, GOLD)
