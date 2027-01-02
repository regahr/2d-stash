"""The people and things of the ice tea film, drawn with numbers and written as SVG paths.
Coordinates are the film's: a 1080 x 1920 upright picture. Heads are drawn from the middle of the face."""
import math
import re


def N(name, inner):
    """a named group: one moving part"""
    return f'<g id="{name}">{inner}</g>'


def shards_clip(inner):
    return inner

FONT_WORDS = "'DIN Condensed','Oswald','Arial Narrow',sans-serif"      # the film used DIN Condensed Bold (not included)
FONT_TALK = "'Arial Rounded MT Bold','Nunito',sans-serif"              # the film used Arial Rounded Bold (not included)


HOT = dict(wall='#EE5F38', low='#D24527', skin='#EFB081', sh='#B85A36', cheek='#E4482C', cheek_op=.6,
           hair='#3A1424', hair_hi='#7A2C2C', shirt='#FFF0DA', shirt_sh='#EFA27A', bub='#FFF0DA', ink='#3A1424', bsh='#8E2A1E', soft=False)


BURN = dict(HOT, wall='#FFD9AE', low='#FFD9AE', skin='#E4482C', sh='#AE2A1C', cheek_op=0, hair_hi='#3A1424',
            shirt='#FFF6E8', shirt_sh='#F5B98E')


SHADE = dict(wall='#5E9B7A', low='#35705A', skin='#DDA075', sh='#A86B48', cheek='#E8765A', cheek_op=.4,
             hair='#2E1A26', hair_hi='#5A3044', shirt='#F3F1DE', shirt_sh='#B9CFBC', bub='#F3F1DE', ink='#2E1A26', bsh='#2F5E4B', soft=True)


EYE, PUP, FEAT, MOUTH, TONGUE = '#FFFFFF', '#1E0B14', '#3A1424', '#6B1F2A', '#E4705F'


BOARD, BOARD_INK, GOLD, CREAM = '#8E2A1E', '#FFF0DA', '#FFC64A', '#FFF0DA'


_n = [0]


DEFS = []


def uid(pre='i'):
    _n[0] += 1
    return f'{pre}{_n[0]}'


def clip(d):
    i = uid('c')
    DEFS.append(f'<clipPath id="{i}"><path d="{d}"/></clipPath>')
    return i


def path(d, fill, extra=''):
    return f'<path d="{d}" fill="{fill}" {extra}/>'


def stroke(d, col, w, extra=''):
    return f'<path d="{d}" fill="none" stroke="{col}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round" {extra}/>'


def rect(x, y, w, h, fill, r=0, extra=''):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" {extra}/>'


def shape(d, fill, shades=(), soft=False):
    o = [path(d, fill)]
    if shades:
        c = clip(d)
        f = 'filter="url(#soft)"' if soft else ''
        o.append(f'<g clip-path="url(#{c})">' + ''.join(f'<path d="{sd}" fill="{col}" opacity="{op}" {f}/>' for sd, col, op in shades) + '</g>')
    return ''.join(o)


def union(ds, fill, shades=()):
    o = [path(d, fill) for d in ds]
    if shades:
        i = uid('c')
        DEFS.append(f'<clipPath id="{i}">' + ''.join(f'<path d="{d}"/>' for d in ds) + '</clipPath>')
        o.append(f'<g clip-path="url(#{i})">' + ''.join(f'<path d="{sd}" fill="{c}" opacity="{op}"/>' for sd, c, op in shades) + '</g>')
    return ''.join(o)


def capsule(a, ra, b, rb):
    (x1, y1), (x2, y2) = a, b
    d = max(math.hypot(x2 - x1, y2 - y1), abs(ra - rb) + .1)
    t = math.atan2(y2 - y1, x2 - x1)
    u = math.acos(max(-1, min(1, (ra - rb) / d)))
    pt = lambda x, y, r, an: f'{x + r * math.cos(an):.1f} {y + r * math.sin(an):.1f}'
    return (f'M{pt(x1, y1, ra, t + u)} A{ra} {ra} 0 {1 if 2 * math.pi - 2 * u > math.pi else 0} 1 {pt(x1, y1, ra, t - u)} '
            f'L{pt(x2, y2, rb, t - u)} A{rb} {rb} 0 {1 if 2 * u > math.pi else 0} 1 {pt(x2, y2, rb, t + u)}Z')


def ellipse(cx, cy, rx, ry):
    return f'M{cx - rx} {cy} a{rx} {ry} 0 1 0 {2 * rx} 0 a{rx} {ry} 0 1 0 {-2 * rx} 0Z'


def hand(p, x, y, ang, flip, k=1.0):
    """flat hand: fingers point down the local y axis, thumb on the +x side"""
    palm = 'M-40 -64 C-10 -74 22 -72 38 -62 C58 -40 62 -8 56 14 C40 34 -40 34 -58 14 C-64 -14 -56 -44 -40 -64Z'
    fingers = [capsule((-42, 4), 17, (-52, 58), 13.5), capsule((-13, 8), 17, (-15, 76), 14),
               capsule((17, 8), 17, (19, 72), 14), capsule((44, 2), 15.5, (52, 48), 13)]
    thumb = [capsule((34, -40), 23, (72, -4), 17), capsule((72, -4), 17, (82, 30), 13)]
    body = union([palm, *fingers, *thumb], p['skin'], [('M-90 -90 L-30 -90 C-48 -30 -46 20 -30 90 L-90 90Z', p['sh'], .8)])
    creases = stroke('M-29 58 C-27 38 -28 22 -27 14 M2 66 C3 44 2 26 2 16 M32 56 C30 38 31 24 30 14 M32 -26 C46 -14 54 0 56 12', p['sh'], 7)
    sx = -k if flip else k
    return f'<g transform="translate({x} {y}) scale({sx} {k}) rotate({ang})">{body}{creases}</g>'


def fist(p, x, y, k=1.0):
    """knocking fist, knuckles to our left, wrist to our right"""
    back = 'M-34 -58 C10 -68 46 -56 62 -34 L62 34 C40 58 0 62 -34 56Z'
    o = [union([back] + [capsule((-44, -42 + i * 31), 17, (2, -42 + i * 31), 18) for i in range(4)], p['skin'])]
    o.append(stroke('M-50 -26 H-6 M-50 5 H-6 M-50 36 H-6', p['sh'], 7))
    o.append(union([capsule((34, -40), 23, (-10, -52), 17)], p['skin']))
    o.append(stroke('M-6 -34 C14 -26 36 -20 52 -22', p['sh'], 7))
    return f'<g transform="translate({x} {y}) scale({k})">{"".join(o)}</g>'


def arm(p, shoulder, elbow, hxy, flip, sleeve, sleeve_sh, k=1.0, ang=-42, fist_hand=False, no_hand=False):
    hx, hy = hxy
    a = math.radians(ang)
    dirx, diry = -math.sin(a) * (-1 if flip else 1), math.cos(a)
    wrist = (hx - dirx * 56 * k, hy - diry * 56 * k)
    if fist_hand: wrist = (hx + 46 * k, hy + 4)
    lerp = lambda f: (shoulder[0] + (elbow[0] - shoulder[0]) * f, shoulder[1] + (elbow[1] - shoulder[1]) * f)
    skin = [capsule(lerp(.35), 46 * k, elbow, 42 * k), capsule(elbow, 42 * k, wrist, 31 * k)]
    shade = [(capsule((elbow[0] - 6 * k, elbow[1] + 40 * k), 17 * k, (wrist[0] - 8 * k, wrist[1] + 38 * k), 15 * k), p['sh'], .75)]
    o = [union(skin, p['skin'], shade)]
    side = 1 if flip else -1
    mx, my = lerp(.58)
    ux, uy = elbow[0] - shoulder[0], elbow[1] - shoulder[1]
    n = math.hypot(ux, uy)
    nx, ny = uy / n, -ux / n
    if nx * side < 0: nx, ny = -nx, -ny
    ox, oy = mx + nx * 58 * k, my + ny * 58 * k
    ix, iy = mx - nx * 52 * k, my - ny * 52 * k
    sx, sy = shoulder
    at = lambda dx, dy: f'{sx + side * dx * k:.0f} {sy + dy * k:.0f}'
    edge = (f'M{at(-62, -78)} C{at(6, -68)} {at(48, -40)} {at(64, 8)} L{ox:.0f} {oy:.0f} '
            f'Q{mx - ux / n * -10 * k:.0f} {my + 16 * k:.0f} {ix:.0f} {iy:.0f} L{at(-32, 62)}')
    sl = edge + f' C{at(-46, 20)} {at(-60, -30)} {at(-62, -78)}Z'
    band = f'M{ox:.0f} {oy - 20 * k:.0f} L{ix:.0f} {iy - 20 * k:.0f} L{ix:.0f} {iy + 40:.0f} L{ox:.0f} {oy + 40:.0f}Z'
    if uy < 0:
        ex, ey = lerp(.6)
        o.append(path(f'M{sx - 70 * k} {sy - 40 * k} Q{sx + 10 * k} {sy - 80 * k} {ex - 26 * k} {ey - 44 * k} L{ex + 40 * k} {ey + 30 * k} Q{sx + 30 * k} {sy + 70 * k} {sx - 50 * k} {sy + 96 * k}Z', sleeve))
        o.append(stroke(f'M{ex - 26 * k} {ey - 44 * k} L{ex + 40 * k} {ey + 30 * k} Q{sx + 30 * k} {sy + 70 * k} {sx - 50 * k} {sy + 96 * k}', sleeve_sh, 8))
    else:
        o.append(shape(sl, sleeve, [(band, sleeve_sh, 1)]))
        o.append(stroke(edge, sleeve_sh, 6))
        o.append(stroke(f'M{ix:.0f} {iy:.0f} L{at(-32, 62)}', sleeve_sh, 8))
    if fist_hand: o.append(fist(p, hx, hy, k))
    elif not no_hand: o.append(hand(p, hx, hy, ang, flip, k))
    return ''.join(o)


def drop(x, y, w=28, h=40, rot=0):
    d = f'M0 {-h * .62} C{w * .34} {-h * .2} {w * .5} {h * .02} {w * .5} {h * .14} A{w * .5} {w * .5} 0 0 1 {-w * .5} {h * .14} C{-w * .5} {h * .02} {-w * .34} {-h * .2} 0 {-h * .62}Z'
    return f'<g transform="translate({x} {y}) rotate({rot})">{path(d, "#FFFFFF")}</g>'


def eye(cx, cy, w, h, px, py, pr, face, lid=0):
    d = ellipse(cx, cy, w / 2, h / 2)
    o = [path(d, EYE)]
    c = clip(d)
    o.append(f'<g clip-path="url(#{c})"><circle cx="{cx + px}" cy="{cy + py}" r="{pr}" fill="{PUP}"/>'
             f'<circle cx="{cx + px + pr * .36}" cy="{cy + py - pr * .38}" r="{max(5, pr * .3)}" fill="#fff"/>')
    if lid:
        ly = cy - h / 2 + h * lid
        o.append(path(f'M{cx - w} {cy - h} H{cx + w} V{ly - 6} Q{cx} {ly + 10} {cx - w} {ly - 6}Z', face)
                 + stroke(f'M{cx - w / 2 - 4} {ly - 2} Q{cx} {ly + 8} {cx + w / 2 + 4} {ly - 2}', FEAT, 9))
    o.append('</g>')
    return ''.join(o)


CURLS = [(-164, -150, 48), (-168, -212, 50), (-124, -258, 56), (-62, -276, 58), (6, -278, 60), (76, -276, 57),
         (134, -252, 55), (170, -204, 48), (166, -148, 46)]


def student_hair_back(p, kind):
    o = []
    if kind == 'curly':
        o.append(union([ellipse(x, y, r, r) for x, y, r in CURLS] + [ellipse(0, -200, 170, 75), ellipse(0, -245, 120, 55)], p['hair']))
    elif kind == 'combed':
        o.append(path('M-200 -90 C-232 -190 -190 -285 -90 -300 C-30 -345 110 -340 170 -280 C225 -240 225 -160 198 -90 L150 -160 L-150 -160Z', p['hair']))
    return ''.join(o)


def student_hair_front(p, kind):
    o = []
    # short at the sides
    for s in (-1, 1):
        top = -212 if kind == 'flat' else -168
        o.append(path(f'M{s * 100} {top} C{s * 160} {top} {s * 192} -140 {s * 192} -84 L{s * 188} -44 C{s * 172} -56 {s * 170} -110 {s * 150} -136 C{s * 136} -158 {s * 120} -170 {s * 100} {top}Z', p['hair']))
    if kind == 'curly':
        o.append(union([ellipse(x, y, r, r) for x, y, r in ((-128, -178, 42), (-72, -190, 40), (-14, -184, 44), (46, -192, 40), (104, -182, 43), (150, -164, 32))], p['hair']))
        o.append(stroke('M-108 -282 q30 -34 66 -12 M14 -302 q36 -16 58 18 M96 -262 q32 -10 44 22 M-166 -222 q8 -30 38 -32 M-30 -238 q26 -22 48 2 M-96 -186 q18 -20 40 -4', p['hair_hi'], 14))
    elif kind == 'combed':
        o.append(path('M-188 -110 C-200 -200 -130 -262 -40 -262 L-58 -244 C30 -280 150 -250 188 -110 C140 -170 70 -196 -10 -188 C-90 -180 -150 -160 -188 -110Z', p['hair']))
        o.append(stroke('M-60 -268 C10 -312 110 -300 160 -240 M-40 -228 C30 -262 110 -244 152 -196', p['hair_hi'], 14))
        o.append(stroke('M-70 -258 C-84 -232 -108 -212 -132 -200', p['hair_hi'], 8))
    else:   # pressed flat
        flat = ('M-270 -232 C-268 -270 -220 -300 -130 -311 C-50 -320 70 -318 150 -308 C232 -298 272 -268 270 -232 '
                'C262 -214 240 -212 224 -226 C206 -190 170 -188 152 -214 C130 -180 90 -176 66 -208 C44 -176 0 -174 -22 -206 '
                'C-48 -174 -90 -178 -110 -210 C-132 -184 -170 -186 -188 -214 C-206 -196 -234 -196 -246 -222 C-260 -214 -272 -218 -270 -232Z')
        o.append(path(flat, p['hair']))
        o.append(stroke('M-190 -270 q40 -22 92 -24 M-40 -288 q50 -10 96 2 M110 -276 q44 4 76 24', p['hair_hi'], 13))
    return ''.join(o)


def student_torso(p, sy, jacket=False):
    """sy = shoulder line, from the middle of the face"""
    o = []
    neck = f'M-70 150 L-70 {sy - 30} Q0 {sy + 90} 70 {sy - 30} L70 150Z'
    body = (f'M-70 {sy - 10} C-120 {sy + 18} -220 {sy + 6} -264 {sy + 30} C-296 {sy + 52} -308 {sy + 100} -296 {sy + 160} '
            f'L-258 {sy + 800} L258 {sy + 800} L296 {sy + 160} C308 {sy + 100} 296 {sy + 52} 264 {sy + 30} C220 {sy + 6} 120 {sy + 18} 70 {sy - 10} L0 {sy + 76}Z')
    o.append(shape(body, p['shirt'], [(f'M-340 {sy - 40} H-166 C-208 {sy + 100} -166 {sy + 260} -188 {sy + 820} H-340Z', p['shirt_sh'], 1)], p['soft']))
    o.append(shape(neck, p['sh'], [(f'M-70 150 H70 V240 C40 262 -40 262 -70 240Z', '#7A452E', .35)]))
    o.append(path(f'M-70 {sy - 16} L4 {sy + 78} L-46 {sy + 112} C-68 {sy + 80} -90 {sy + 44} -102 {sy + 8}Z', p['shirt']))
    o.append(path(f'M70 {sy - 16} L-4 {sy + 78} L46 {sy + 112} C68 {sy + 80} 90 {sy + 44} 102 {sy + 8}Z', p['shirt']))
    o.append(stroke(f'M-4 {sy + 78} L-46 {sy + 112} C-68 {sy + 80} -90 {sy + 44} -102 {sy + 8} M4 {sy + 78} L46 {sy + 112} C68 {sy + 80} 90 {sy + 44} 102 {sy + 8}', p['shirt_sh'], 8))
    o.append(stroke(f'M0 {sy + 100} V{sy + 400}', p['shirt_sh'], 9))
    if jacket:
        j = (f'M-74 {sy - 6} C-130 {sy + 20} -228 {sy + 6} -272 {sy + 32} C-306 {sy + 54} -318 {sy + 104} -306 {sy + 164} L-266 {sy + 800} H266 L306 {sy + 164} '
             f'C318 {sy + 104} 306 {sy + 54} 272 {sy + 32} C228 {sy + 6} 130 {sy + 20} 74 {sy - 6} L0 {sy + 270}Z')
        o.append(shape(j, '#35705A', [(f'M-340 {sy - 40} H-176 C-218 {sy + 100} -176 {sy + 260} -198 {sy + 820} H-340Z', '#285643', 1)]))
        o.append(path(f'M-16 {sy + 82} L16 {sy + 82} L11 {sy + 106} L26 {sy + 236} L0 {sy + 268} L-26 {sy + 236} L-11 {sy + 106}Z', '#3A1424'))
        o.append(stroke(f'M-74 {sy - 6} L-132 {sy + 96} L-96 {sy + 116} L0 {sy + 270} L96 {sy + 116} L132 {sy + 96} L74 {sy - 6}', '#22493A', 14))
        o.append(stroke(f'M0 {sy + 272} V{sy + 700}', '#22493A', 12))
    return ''.join(o)


def at(cx, cy, k, inner, extra=''):
    return f'<g transform="translate({cx} {cy}) scale({k}) {extra}">{inner}</g>'


def ibu_body(p, look=(0, 0), brows='soft', mouth='soft', lid=.0, eyes_wide=False, shoulder_up=0):
    o = []
    sc, scs, top, tops = '#FFC64A', '#DE9A2E', '#FFF0DA', '#E3D2B4'
    u = shoulder_up
    body = f'M-120 {240 - u} C-190 {262 - u} -212 {300 - u} -206 {380 - u} L-190 760 H190 L206 {380 - u} C212 {300 - u} 190 {262 - u} 120 {240 - u}Z'
    o.append('<g id="torso">')
    o.append(shape(body, top, [(f'M-240 {200 - u} H-130 C-160 340 -130 520 -150 780 H-240Z', tops, 1)], True))
    o.append('</g><g id="head">')
    drape = ('M0 -228 C118 -228 202 -138 202 -6 C202 86 180 152 140 192 C178 230 196 300 200 392 C204 462 196 500 180 522 '
             'C116 500 66 532 0 532 C-66 532 -116 500 -180 522 C-196 500 -204 462 -200 392 C-196 300 -178 230 -140 192 '
             'C-180 152 -202 86 -202 -6 C-202 -138 -118 -228 0 -228Z')
    o.append(shape(drape, sc, [('M-90 -240 C-190 -90 -100 90 -96 190 C-170 260 -170 380 -150 560 L-260 560 L-260 -240Z', scs, 1)], True))
    face = ('M0 -172 C92 -172 145 -106 145 -17 C148 82 105 134 63 161 C40 174 21 178 0 178 C-21 178 -40 174 -63 161 C-105 134 -148 82 -145 -17 '
            'C-145 -106 -92 -172 0 -172Z')
    o.append(path(ellipse(0, 0, 158, 190), scs))
    o.append(shape(face, p['skin'], [('M84 -180 C66 -44 110 100 6 188 L180 188 L180 -180Z', p['sh'], .5)], True))
    o.append(path('M-130 -70 C-116 -144 -64 -172 0 -172 C64 -172 116 -144 130 -70 C96 -122 48 -136 0 -136 C-46 -136 -96 -122 -130 -70Z', scs))
    o.append(stroke('M-108 204 C-58 262 62 264 112 200', scs, 14) + stroke('M-166 336 C-70 430 70 436 170 350', scs, 14))
    for s in (-1, 1):
        o.append(path(ellipse(s * 80, 70, 33, 19), p['cheek'], f'opacity="{p["cheek_op"]}"'))
    for s in (-1, 1):
        h = 98 if eyes_wide else 84
        o.append(eye(s * 64, -5, 80, h, look[0], look[1], 16 if not eyes_wide else 14, p['skin'], lid=lid))
        o.append(stroke(f'M{s * 36} 48 q{s * 26} 12 {s * 50} -2', p['sh'], 5))     # under-eye line: about 50
    b = {'soft': 'M-102 -72 Q-70 -92 -30 -80 M30 -80 Q70 -92 102 -72',
         'puzzle': 'M-104 -66 Q-72 -76 -30 -102 M30 -102 Q72 -76 104 -66',
         'flat': 'M-102 -72 H-30 M30 -72 H102',
         'up': 'M-102 -88 Q-68 -116 -28 -94 M28 -94 Q68 -116 102 -88'}[brows]
    o.append(stroke(b, FEAT, 13))
    o.append(stroke('M-2 32 C-8 46 -18 58 -10 66 C-4 72 6 70 14 66', p['sh'], 10))
    for s in (-1, 1):
        o.append(stroke(f'M{s * 54} 84 C{s * 70} 102 {s * 70} 120 {s * 60} 138', p['sh'], 5, 'opacity=".75"'))   # lines beside the mouth
    if mouth == 'soft': o.append(stroke('M-34 110 Q0 126 34 108', FEAT, 12))
    elif mouth == 'open': o.append(path('M-22 108 Q0 100 22 108 Q18 132 0 132 Q-18 132 -22 108Z', MOUTH, f'stroke="{FEAT}" stroke-width="8" stroke-linejoin="round"'))
    elif mouth == 'flat': o.append(stroke('M-30 114 Q0 118 30 114', FEAT, 12))
    elif mouth == 'o': o.append(path(ellipse(0, 114, 15, 17), MOUTH, f'stroke="{FEAT}" stroke-width="9"'))
    o.append('</g>')
    # small white towel over one shoulder
    towel = f'M-190 {236 - u} C-160 {214 - u} -128 {220 - u} -112 {236 - u} C-108 {320 - u} -104 {400 - u} -96 {474 - u} L-178 {486 - u} C-184 {400 - u} -192 {320 - u} -190 {236 - u}Z'
    o.append(path(towel, '#FFFFFF') + stroke(f'M-182 {424 - u} L-102 {416 - u} M-181 {448 - u} L-99 {440 - u}', '#E4705F', 9)
             + stroke(f'M-150 {240 - u} C-150 {300 - u} -144 {360 - u} -142 {400 - u}', '#D5DED0', 7))
    o.append(''.join(stroke(f'M{x} {484 - u - (x + 178) * .14:.0f} l2 22', '#FFFFFF', 8) for x in range(-170, -100, 17)))
    return ''.join(o)


def silhouette(inner, col, dx, dy):
    i = uid('f')
    DEFS.append(f'<filter id="{i}" filterUnits="userSpaceOnUse" x="-200" y="-200" width="1500" height="2400" color-interpolation-filters="sRGB"><feFlood flood-color="{col}"/><feComposite in2="SourceAlpha" operator="in"/></filter>')
    return f'<g transform="translate({dx} {dy})"><g filter="url(#{i})">{inner}</g></g>'


def text(x, y, size, s, fill, maxw, group=None, anchor='middle', extra=''):
    g = group or uid('t')
    return (f'<text x="{x}" y="{y}" font-family="{FONT_WORDS}" font-weight="900" font-size="{size}" text-anchor="{anchor}" fill="{fill}" '
            f'stroke="{fill}" stroke-width="{size * .022:.1f}" stroke-linejoin="round" data-maxw="{maxw}" data-g="{g}" {extra}>{s}</text>')


WORDS = ['ANALISIS', 'FAKTOR-FAKTOR', 'YANG MEMENGARUHI', 'VOLUME PENJUALAN', 'MINUMAN DINGIN', 'PEDAGANG KAKI LIMA']


def wall(p):
    return rect(0, 0, 1080, 1920, p['wall']) + rect(0, 1330, 1080, 600, p['low'])


DOTS = ((130, 400, 52), (300, 395, 34), (480, 415, 44), (520, 800, 28), (545, 930, 46), (505, 1060, 32), (75, 860, 40), (62, 1120, 50))


def sun_dots():
    return ''.join(f'<ellipse cx="{x}" cy="{y}" rx="{w / 2}" ry="{w * .42}" fill="#FFD772" filter="url(#spot)"/>' for x, y, w in DOTS)


FLAPS = [GOLD, CREAM, GOLD, CREAM, GOLD]


def flap(i, x):
    col = FLAPS[i]
    d = f'M{x} 235 H{x + 216} V306 Q{x + 108} 364 {x} 306Z'
    return path(d, col) + stroke(f'M{x} 238 H{x + 216}', '#DE9A2E', 8)


def umbrella(tilt=0, es=True):
    o = []
    apex = (540, 34)
    for i, col in enumerate(FLAPS):
        a, b = i * 216, (i + 1) * 216
        ctrl = lambda x: (apex[0] + (x - apex[0]) * .62, 58 + abs(x - apex[0]) * .03)
        (ax, ay), (bx, by) = ctrl(a), ctrl(b)
        o.append(path(f'M{apex[0]} {apex[1]} Q{ax} {ay} {a} 236 L{b} 236 Q{bx} {by} {apex[0]} {apex[1]}Z', col))
    for i in range(6):
        x = i * 216
        o.append(stroke(f'M{apex[0]} {apex[1]} Q{apex[0] + (x - apex[0]) * .62} {58 + abs(x - apex[0]) * .03} {x} 236', '#DE9A2E', 7))
    o += [flap(i, i * 216) for i in range(5)]
    for i in range(1, 5): o.append(stroke(f'M{i * 216} 238 V304', '#DE9A2E', 6))
    o.append(path(ellipse(540, 32, 18, 16), '#6B4632'))
    for x, y in ((300, 150), (460, 110), (790, 178), (196, 204)): o.append(path(ellipse(x, y, 6, 5), '#FFF9D8'))
    if es: o.append(text(756, 310, 70, 'ES', '#3A1424', 190))
    return f'<g transform="rotate({tilt} 540 236)">{"".join(o)}</g>'


def pole():
    return rect(1012, 240, 24, 1200, '#6B4632', 8)


def thesis_flat(y1=1395, x1=80, x2=545):
    h = 1465 - y1
    o = [rect(x1, y1, x2 - x1, h, '#3A1424', 12), rect(x1 + 30, y1 - 9, x2 - x1 - 42, 14, CREAM, 5),
         stroke(f'M{x1 + 44} {y1 - 2} H{x2 - 24}', '#E0A07A', 3),
         (rect(x1 + 30, y1 + 10, x2 - x1 - 36, h - 76, CREAM, 4) + stroke(''.join(f'M{x1 + 40} {y} H{x2 - 16}' for y in range(y1 + 22, 1397, 13)), '#E0A07A', 4)) if h > 90 else '',
         text(x1 + 30, 1446, 46, 'SKRIPSI', CREAM, 250, anchor='start')]
    return ''.join(o)


def note(x, y, day, sid=38, big=56, w=200, h=110, ang=-3):
    cx = x + w / 2
    return (f'<g transform="rotate({ang} {cx} {y + h / 2})">{rect(x + 6, y + 7, w, h, "#00000033", 6)}{rect(x, y, w, h, GOLD, 6)}'
            + text(cx, y + sid + 4, sid, 'SIDANG', '#3A1424', w - 14) + text(cx, y + h - 12, big, day, '#3A1424', w - 14) + '</g>')


def cup(x, y1, h=130, w=75, tea=True, ice=False):
    d = f'M{x} {y1} H{x + w} L{x + w - 9} {y1 + h} H{x + 9}Z'
    o = [path(d, '#FFFFFF', 'opacity=".38"')]
    if tea:
        c = clip(d)
        o.append(f'<g clip-path="url(#{c})">{rect(x, y1 + h * .42, w, h, "#C98F4E")}</g>')
    if ice:
        o.append(f'<g transform="rotate(12 {x + w / 2} {y1 + h * .48})">{rect(x + 12, y1 + h * .26, 52, 50, "#F3F1DE", 7)}{rect(x + 12, y1 + h * .26, 14, 50, "#B9CFBC", 6)}</g>')
    o.append(stroke(d, '#FFFFFF', 6) + stroke(f'M{x + 17} {y1 + 18} L{x + 22} {y1 + h - 20}', '#FFFFFF', 7, 'opacity=".8"'))
    return ''.join(o)


def cups_stack(n):
    return ''.join(cup(942 - 0, 1465 - 130 - i * 30, w=64, tea=False) for i in range(n))


def ice(x, y, w, h, crack=True, wet=True):
    """a clear block: front face, lit top, shaded left side, glints and a drip"""
    t = min(30, h * .2)
    o = [path(f'M{x} {y + t} L{x + t} {y} H{x + w - 6} Q{x + w} {y} {x + w} {y + 6} V{y + h - t} L{x + w - t} {y + h} H{x + 8} Q{x} {y + h} {x} {y + h - 8}Z', '#B9CFBC'),
         rect(x + w * .14, y + t, w * .86 - t * .5, h - t - 6, '#F3F1DE', 10),
         path(f'M{x + 6} {y + t} L{x + t + 4} {y + 4} H{x + w - 8} L{x + w - t} {y + t}Z', '#FFFFFF')]
    o.append(stroke(f'M{x + w * .28} {y + h * .68} L{x + w * .52} {y + h * .34} M{x + w * .42} {y + h * .76} L{x + w * .56} {y + h * .56}', '#FFFFFF', 12))
    if crack: o.append(stroke(f'M{x + w * .76} {y + t + 6} l-14 34 l16 20 l-8 26', '#FFFFFF', 6))
    if wet: o.append(drop(x + w * .2, y + h + 14, 18, 30) + drop(x + w * .86, y + h + 4, 14, 22))
    return ''.join(o)


def fingers(p, x, y, side, k=1.0):
    """three fingertips that come round the edge of a thing; side -1 = her hand on our left"""
    o = [union([capsule((x, y + i * 29 * k), 14 * k, (x - side * 40 * k, y + i * 29 * k - 4), 13 * k) for i in range(3)], p['skin'])]
    o.append(stroke(''.join(f'M{x - side * 4} {y + (i + .5) * 29 * k} h{-side * 30 * k}' for i in range(2)), p['sh'], 6))
    return ''.join(o)


def palm(p, x, y, k=1.0):
    return path(ellipse(x, y, 44 * k, 54 * k), p['skin'])


def cold(x, y):
    return ''.join(stroke(f'M{x + dx} {y + dy} q-18 -16 0 -32 t0 -32', '#FFFFFF', 7, 'opacity=".75"') for dx, dy in ((-18, 0), (96, 6)))


def pole_grip(p, x, y):
    o = [union([capsule((x - 24, y - 45 + i * 30), 16, (x + 22, y - 50 + i * 30), 17) for i in range(4)], p['skin'])]
    o.append(stroke(''.join(f'M{x - 22} {y - 31 + i * 30} l40 -4' for i in range(3)), p['sh'], 7))
    o.append(union([capsule((x + 30, y + 58), 24, (x - 8, y - 30), 15)], p['skin'], [(f'M{x - 40} {y + 10} h50 v90 h-50Z', p['sh'], .35)]))
    return ''.join(o)


# ---------------------------------------------------------------- moving faces, boards, cart
GOLD = GOLD


NAVY, GLASS, OFF, WASH = '#2D3B5E', '#3B2621', '#FAF3E3', '#D9462F'


SHIRT_H = '#F2E6D0'


cl = lambda u, a=0, b=1: min(b, max(a, u))


EASE = dict(lin=lambda u: u, io=lambda u: u * u * (3 - 2 * u), i=lambda u: u * u, o=lambda u: 1 - (1 - u) ** 2,
            back=lambda u: 1 + 2.7 * (u - 1) ** 3 + 1.7 * (u - 1) ** 2)


lerp = lambda a, b, u: a + (b - a) * u


ph = lambda t, a, b, e='io': EASE[e](cl((t - a) / (b - a)))


def kf(x, keys, e='io'):
    """keys: [(time, value)], value a number or a tuple"""
    if x <= keys[0][0]: return keys[0][1]
    for (a, p), (b, q) in zip(keys, keys[1:]):
        if x <= b:
            u = EASE[e]((x - a) / (b - a))
            return tuple(lerp(i, j, u) for i, j in zip(p, q)) if isinstance(p, tuple) else lerp(p, q, u)
    return keys[-1][1]


def mix(a, b, u):
    u = cl(u)
    return '#' + ''.join(f'{round(int(a[i:i+2], 16) * (1 - u) + int(b[i:i+2], 16) * u):02x}' for i in (1, 3, 5))


def g(inner, tr='', extra=''):
    return f'<g transform="{tr}" {extra}>{inner}</g>' if tr or extra else inner


def scl(inner, k, cx, cy, ky=None):
    ky = k if ky is None else ky
    return g(inner, f'translate({cx:.1f} {cy:.1f}) scale({k:.4f} {ky:.4f}) translate({-cx:.1f} {-cy:.1f})')


BROW = dict(worry=(48, -132, 102, -104, 142, -96), sad=(48, -130, 100, -100, 140, -92), up=(46, -122, 94, -146, 140, -112),
            flat=(46, -96, 93, -96, 140, -96), happy=(46, -110, 96, -130, 140, -104), high=(48, -150, 100, -150, 142, -122),
            knit=(46, -102, 96, -122, 142, -112), fight=(44, -90, 94, -112, 142, -122), brace=(44, -100, 96, -112, 142, -116))


POSE0 = dict(look=(0, 0), pr=18, brow=BROW['worry'], mo=0.0, mw=.5, curve=-.2, wavy=0, lid=.0, blink=0.0, eh=112, ms=1.0)


def mouth_svg(p, o, w, curve, wavy=0, y=150):
    if o > .09:
        hw = 30 + 30 * w
        top, bot = y - 8 - 14 * o, y + 6 + 66 * o
        d = (f'M{-hw:.1f} {y} C{-hw:.1f} {top - 4:.1f} {-hw*.45:.1f} {top:.1f} 0 {top:.1f} C{hw*.45:.1f} {top:.1f} {hw:.1f} {top - 4:.1f} {hw:.1f} {y} '
             f'C{hw:.1f} {lerp(y, bot, .72):.1f} {hw*.55:.1f} {bot:.1f} 0 {bot:.1f} C{-hw*.55:.1f} {bot:.1f} {-hw:.1f} {lerp(y, bot, .72):.1f} {-hw:.1f} {y}Z')
        c = clip(d)
        return (path(d, MOUTH) + f'<g clip-path="url(#{c})">{rect(-70, top - 6, 140, 20, EYE)}<ellipse cx="4" cy="{bot:.1f}" rx="{hw*.72:.1f}" ry="{10+22*o:.1f}" fill="{TONGUE}"/></g>'
                + stroke(d, FEAT, 11))
    if wavy: return stroke('M-45 152 q11 -18 22.5 0 t22.5 0 t22.5 0 t22.5 0', FEAT, 13)
    return stroke(f'M-38 {y - curve * 10:.1f} Q0 {y + curve * 24:.1f} 38 {y - curve * 10:.1f}', FEAT, 14)


def eyes(cx, cy, w, h, look, pr, face, lid, blink, lash_w=9):
    if blink > .65:
        return stroke(f'M{cx - w/2} {cy + 4} Q{cx} {cy + 24} {cx + w/2} {cy + 4}', FEAT, lash_w + 2)
    return eye(cx, cy, w, h, look[0], look[1], pr, face, lid=cl(lid + blink * .9))


def head(p, P, hair='curly', wash=0.0, gdy=0, puff=0.0, hair_sq=1.0):
    """P: pose dict. wash: see-through red over the whole face, 0..1 (never a hard edge)"""
    H = student_hair_back(p, hair)
    o = [N('hair_back', scl(H, 1 + (1 - hair_sq) * .38, 0, -190, hair_sq) if hair_sq != 1 else H), '<g id="face">']
    ears = []
    for sd in (-1, 1):
        ears.append(ellipse(sd * 196, 0, 23, 40))
        o.append(path(ears[-1], p['skin']) + stroke(f'M{sd * 190} -16 q{sd * 18} 4 {sd * 8} 30', p['sh'], 8))
    k = puff
    face = (f'M0 -225 C115 -225 188 -158 190 -45 C{194} {lerp(50, 20, k):.0f} {lerp(186, 220, k):.0f} {lerp(112, 60, k):.0f} {lerp(142, 220, k):.0f} {lerp(160, 105, k):.0f} '
            f'C{lerp(104, 220, k):.0f} {lerp(202, 170, k):.0f} {lerp(52, 120, k):.0f} 225 0 225 C{-lerp(52, 120, k):.0f} 225 {-lerp(104, 220, k):.0f} {lerp(202, 170, k):.0f} {-lerp(142, 220, k):.0f} {lerp(160, 105, k):.0f} '
            f'C{-lerp(186, 220, k):.0f} {lerp(112, 60, k):.0f} -194 {lerp(50, 20, k):.0f} -190 -45 C-188 -158 -115 -225 0 -225Z')
    side = 'M-40 -240 C-130 -90 -150 90 -60 240 L-240 240 L-240 -240Z'
    o.append(shape(face, p['skin'], [(side, p['sh'], .55 if p['soft'] else .8)], p['soft']))
    if wash > .01:
        o.append(''.join(path(d, WASH, f'opacity="{wash:.3f}"') for d in [face] + ears))
    facecol = mix(p['skin'], WASH, cl(wash))
    if p['cheek_op']:
        for sd in (-1, 1):
            o.append(path(ellipse(sd * (122 + 14 * k), 95, 48 + 16 * k, 27 + 12 * k), p['cheek'], f'opacity="{p["cheek_op"]}"'))
    o.append('</g><g id="eyes">')
    for sd in (-1, 1):
        o.append(eyes(sd * 92, 0, 100, P['eh'], P['look'], P['pr'], facecol, P['lid'], P['blink']))
    o.append('</g><g id="glasses">')
    for sd in (-1, 1):
        o.append(f'<circle cx="{sd * 92}" cy="{gdy:.1f}" r="68" fill="none" stroke="{GLASS}" stroke-width="10"/>')
    o.append(stroke(f'M-26 {gdy - 10:.0f} Q0 {gdy - 24:.0f} 26 {gdy - 10:.0f} M-160 {gdy - 8:.0f} L-192 {gdy - 18:.0f} M160 {gdy - 8:.0f} L192 {gdy - 18:.0f}', GLASS, 10))
    o.append('</g><g id="brows">')
    x0, y0, cx, cy, x1, y1 = P['brow']
    o.append(stroke(f'M{-x1:.0f} {y1:.0f} Q{-cx:.0f} {cy:.0f} {-x0:.0f} {y0:.0f} M{x0:.0f} {y0:.0f} Q{cx:.0f} {cy:.0f} {x1:.0f} {y1:.0f}', FEAT, 18))
    o.append('</g>')
    o.append(stroke('M6 48 C14 62 24 78 16 86 C8 94 -6 92 -14 86', p['sh'] if wash < .5 else '#8A2A1C', 14))
    m = mouth_svg(p, P['mo'], P['mw'], P['curve'], P['wavy'])
    o.append(N('mouth', scl(m, 1, 0, 140, P['ms']) if P['ms'] != 1 else m))
    F = student_hair_front(p, hair)
    o.append(N('hair_front', scl(F, 1 + (1 - hair_sq) * .38, 0, -190, hair_sq) if hair_sq != 1 else F))
    return ''.join(o)


def torso(p, sy, jacket=False):
    """draw.student_torso, plus the campus lanyard (shirt) or the charcoal tie (jacket)"""
    o = student_torso(p, sy, jacket)
    if jacket:
        a = o.index(f'M-16 {sy + 82}')
        return o[:a] + o[a:].replace('fill="#3A1424"', 'fill="#262426"', 1)
    return o + stroke(f'M-66 {sy - 6:.0f} L-6 {sy + 186:.0f} M66 {sy - 6:.0f} L6 {sy + 186:.0f}', NAVY, 15) + rect(-17, sy + 178, 34, 24, NAVY, 7)


BROWS = dict(calm='M-102 -74 Q-66 -84 -30 -76 M30 -76 Q66 -84 102 -74',
             dry='M-102 -73 Q-66 -76 -30 -73 M30 -78 Q66 -95 102 -81',
             mild='M-102 -82 Q-66 -100 -30 -85 M30 -85 Q66 -100 102 -82')


ICE_IN = lambda o: o.replace('#B9CFBC', '#8FC5DB').replace('#F3F1DE', '#D8EEF5')


def bare(svg):
    return re.sub(r' id="(torso|head|mouth)"', '', svg)


def her(p, lean=0, look=(-20, 2), brows='calm', mo=0.0, mw=.5, mouth='soft', blink=0.0, lid=.18, up=0, dy=0.0):
    body = ibu_body(p, look=look, brows='flat', mouth='none', lid=lid, shoulder_up=up)
    body = body[:body.index('<path d="M-190 ')].replace('#FFF0DA', SHIRT_H).replace('M-102 -72 H-30 M30 -72 H102', BROWS[brows])
    # apron over the scarf
    body += (stroke(f'M-126 {268 - up} L-94 470 M126 {268 - up} L94 470', '#694B38', 24) + rect(-118, 440, 236, 330, '#694B38', 30)
             + stroke('M-86 478 H86', '#8A664C', 10))
    if blink > .5:
        for sd in (-1, 1):
            body += path(ellipse(sd * 64, -5, 43, 45), p['skin']) + stroke(f'M{sd*64-38} -6 Q{sd*64} 18 {sd*64+38} -6', FEAT, 10)
    if mo > .09:
        hw = 17 + 17 * mw; top, bot = 110 - 6 - 6 * mo, 112 + 6 + 32 * mo
        m = path(f'M{-hw:.0f} 112 Q0 {top:.0f} {hw:.0f} 112 Q{hw*.8:.0f} {bot:.0f} 0 {bot:.0f} Q{-hw*.8:.0f} {bot:.0f} {-hw:.0f} 112Z', MOUTH, f'stroke="{FEAT}" stroke-width="8" stroke-linejoin="round"')
    else:
        m = dict(soft=stroke('M-34 110 Q0 124 34 108', FEAT, 12), flat=stroke('M-30 114 Q0 117 30 114', FEAT, 12),
                 smirk=stroke('M-30 114 Q6 122 34 103', FEAT, 12))[mouth]
    gg = at(790, 880 + dy, 1, body + N('mouth', m))
    gg = f'<g transform="rotate({lean:.2f} 790 1400)">{gg}</g>'
    i = uid('m')
    DEFS.append(f'<mask id="{i}" maskUnits="userSpaceOnUse" x="540" y="560" width="540" height="1100">{silhouette(bare(gg), "#FFFFFF", 0, 0)}{silhouette(bare(gg), "#000000", -14, 3)}'
                  '<rect x="0" y="0" width="815" height="1920" fill="#000"/></mask>')
    return gg + rect(540, 560, 540, 1100, '#FFF0B8', extra=f'mask="url(#{i})"')


def mboard(x1, x2, y1, y2, word, fill=BOARD, ink=BOARD_INK, size=None):
    """slightly see-through, thin cream dashed rim, no shadow on anything"""
    h = y2 - y1
    size = size or min(h * .98, 130)
    ins = min(6, h * .1)
    return (f'<g opacity=".9">{rect(x1, y1, x2 - x1, h, fill, 8)}'
            f'<rect x="{x1 + ins:.1f}" y="{y1 + ins:.1f}" width="{max(1, x2 - x1 - 2 * ins):.1f}" height="{max(1, h - 2 * ins):.1f}" rx="5" fill="none" stroke="{OFF}" stroke-width="3.5" stroke-dasharray="13 9"/>'
            + text((x1 + x2) / 2, round(y1 + h / 2 + size * .34, 1), round(size, 1), word, ink, x2 - x1 - 34) + '</g>')


def split_board(x1, x2, y1, y2, word, u, size, fill=BOARD):
    """broken on a jagged line: the left half spins away off the left, the right half fades"""
    mid = (x1 + x2) / 2
    j = [(mid + (16 if i % 2 else -16), y1 - 4 + (y2 - y1 + 8) * i / 3) for i in range(4)]
    o = []
    for side in (-1, 1):
        edge = ' '.join(f'L{x:.0f} {y:.0f}' for x, y in j)
        x_ = x1 - 4 if side < 0 else x2 + 4
        c = clip(f'M{x_} {y1 - 4} {edge} L{x_} {y2 + 4}Z')
        piece = f'<g clip-path="url(#{c})">{mboard(x1, x2, y1, y2, word, fill=fill, size=size)}</g>'
        cx, cy = (x1 + mid) / 2 if side < 0 else (mid + x2) / 2, (y1 + y2) / 2
        if side < 0:
            o.append(g(piece, f'translate({-520 * u:.0f} {-90 * math.sin(math.pi * min(1, u)) + 520 * u * u:.0f}) rotate({-200 * u:.0f} {cx:.0f} {cy:.0f})'))
        else:
            a = cl(1 - u * 1.8)
            if a > 0:
                o.append(g(piece, f'translate({26 * u:.0f} {150 * u * u:.0f}) rotate({38 * u:.0f} {cx:.0f} {cy:.0f})', f'opacity="{a:.2f}"'))
    return shards_clip(''.join(o))


def street(far, roofc, wire, road, curb):
    """low shop-houses with tiled roofs far away, two power lines, asphalt and kerb"""
    o = []
    for x, w, h, roof in ((-20, 190, 150, 1), (170, 150, 108, 0), (320, 210, 188, 1), (530, 160, 126, 0), (690, 200, 168, 1), (890, 220, 116, 1)):
        top = 1150 - h
        o.append(rect(x, top, w - 8, h + 190, far))
        if roof:
            o.append(path(f'M{x - 16} {top + 4} L{x + 22} {top - 42} H{x + w - 30} L{x + w + 8} {top + 4}Z', roofc))
            o.append(stroke(''.join(f'M{a} {top - 34} L{a - 9} {top - 6}' for a in range(x + 40, x + w - 24, 26)), far, 6))   # tiles
            o.append(rect(x - 16, top, w + 24, 10, roofc, 4))
        else: o.append(rect(x - 6, top - 14, w + 4, 18, roofc, 4))
    o.append(stroke('M-20 118 Q540 178 1100 104', wire, 5) + stroke('M-20 214 Q540 268 1100 196', wire, 4))
    o.append(rect(-20, 1750, 1120, 30, curb) + rect(-20, 1778, 1120, 170, road))
    return ''.join(o)


def sign():
    return rect(668, 268, 236, 66, '#4A2B1B', 14) + text(786, 320, 62, 'ES TEH 3RB', OFF, 204)


CART_BOTTOM, WHEEL_Y = 1750, 1752                                     # the kerb starts at 1750; wheels stand on the road


def counter():
    o = (rect(50, 1400, 1090, 160, '#6B4632', 16) + rect(68, 1556, 1050, CART_BOTTOM - 1556, '#DE9A2E') + rect(50, 1544, 1090, 22, '#4F3324')
         + rect(130, 1640, 860, 72, '#FFC64A', 24) + stroke('M170 1664 H470 M550 1692 H930', '#DE9A2E', 16))
    o += stroke('M68 1613 H1100', '#B85A36', 9)                                            # plank line
    o += rect(1010, 1462, 92, 26, '#8A9094', 13) + rect(1006, 1452, 22, 46, '#6F7478', 8)     # push handle
    return o


def serbet():
    """the cloth that was a stiff white bar on her shoulder now hangs over the cart rim"""
    d = 'M590 1397 H668 L674 1508 Q652 1500 634 1512 Q610 1500 586 1510Z'
    return path(d, '#EFE5D3') + stroke('M589 1466 H671 M588 1486 H672', '#D96852', 9) + stroke('M592 1401 H666', '#D5CCB8', 6)


def sirup():
    return (rect(548, 1292, 44, 108, '#C9473A', 12) + rect(560, 1250, 20, 50, '#C9473A', 6) + rect(557, 1238, 26, 18, '#7B4E2D', 5)
            + rect(550, 1324, 40, 36, OFF, 4) + stroke('M556 1304 V1318', '#FFFFFF', 6, 'opacity=".6"'))


def baskom():
    """blue plastic tub: its front wall covers the foot of the ice"""
    return (path('M652 1420 H940 L920 1466 H672Z', '#7BB3CC') + rect(645, 1410, 302, 18, '#9CCBE0', 9)
            + stroke('M684 1446 H908', '#5E98B3', 7))


def pick(x, y, a):
    """metal ice pick: point downwards at x,y; wooden grip toward her hand"""
    o = (stroke('M150 -4 L52 -2', '#7B4E2D', 34) + stroke('M60 -2 L-6 0', '#A8B7C2', 20) + path('M-26 -24 H4 L-2 26 L-14 62 L-24 26Z', '#A8B7C2')
         + stroke('M-16 -16 L-14 40', '#E4EDF2', 6) + stroke('M66 -18 V14', '#A8B7C2', 10))
    return g(o, f'translate({x:.0f} {y:.0f}) rotate({a:.0f})')


def wheels(x, turn):
    o = []
    for cx in (x + 240, x + 900):
        o.append(f'<circle cx="{cx:.1f}" cy="{WHEEL_Y}" r="92" fill="#3A1424"/><circle cx="{cx:.1f}" cy="{WHEEL_Y}" r="34" fill="#B9CFBC"/>'
                 f'<circle cx="{cx + 20*math.cos(turn):.1f}" cy="{WHEEL_Y + 20*math.sin(turn):.1f}" r="9" fill="#3A1424"/>')
    return ''.join(o)


def book_front(top, jig):
    """the thesis in his arms, its cover always readable (face coordinates)"""
    bk = [rect(176, top + 20, 66, 500, CREAM, 8), stroke(f'M196 {top+34:.0f} v470 M214 {top+34:.0f} v470 M230 {top+34:.0f} v470', '#E0A07A', 5),
          rect(-220, top, 400, 520, '#3A1424', 18), rect(-194, top, 10, 520, '#5A3044'),
          text(-20, round(top + 96, 1), 100, 'SKRIPSI', CREAM, 350),
          g(note(15, round(top + 122, 1), 'H-3', sid=36, big=62, w=156, h=122, ang=5), f'rotate({jig:.2f} 93 {top + 183:.0f})')]
    return ''.join(bk)
