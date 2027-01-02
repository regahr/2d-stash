"""1950s flat cartoon: sharp shapes, off-register colour, hard light. python3 draw.py --t 2.3 --out still.png"""
import math, random
from lib import *
import story
from story import state, drops, splash, run, DESK_Y, EDGE, CAT_DX

story.EASE = 'snap'
TEAL, TEAL_D, MINT = '#1d6a69', '#12494d', '#9fdcc0'
CORAL, CHAR, MUST, CREAM = '#e6493f', '#21222d', '#e3a23c', '#f7eaca'
SKIN, SKIN_D, BLUE, BLUE_D = '#f0b690', '#c9735a', '#2f5d9c', '#213f70'
CAT, CAT_D, CUP, COFFEE = '#ee8326', '#b84f1f', '#44c9b9', '#3d1f22'


import sys
NAME = 'Cartoon from the 1950s'
SAY = 'Few flat shapes and sharp corners in a cool jazz mood, good for smart city stories.'
LIKE = 591
# one row per making step, in order: (key, title, line, what, why, right, second in sample.mp4)
STEPS = [
    ('shapes', 'Cut sharp shapes', 'Everything is built from angles.', 'The man, the cat, the desk and the cup are built as a few pointed shapes, all in one colour.', 'Sharp shapes give the picture its quick, clever mood.', 'Right when you can tell each thing by its outline alone.', None),
    ('colours', 'Fill flat colours', 'Teal, coral, mustard, cream and charcoal.', 'Each shape gets one flat colour from a small set, with no soft shading.', 'A small set of colours ties the whole picture together.', 'Right when the orange cat jumps out from the teal.', None),
    ('faces', 'Add pointed faces', 'Small eyes, long nose, heavy brows.', 'Eyes, brows, noses and mouths are added with as few pieces as possible, plus a few shock marks.', 'The brows and mouth carry the surprise in one glance.', 'Right when the man looks surprised. Our first brows slanted down and made him look cross.', None),
    ('lines', 'Slip the lines off', 'Thin lines sit beside the colour.', 'A thin dark line is drawn around each shape, and the colour is moved a little to one side.', 'The small gap looks like an old printed poster and feels lively.', 'Right when the gap shows on every shape in the same direction.', None),
    ('room', 'Place a simple room', 'Wall, window, lamp and floor.', 'A flat wall, a crooked window with a city, a hanging lamp and a mustard floor are placed behind, with a grain like printed paper.', 'A few big pieces say where we are without crowding the faces.', 'Right when the room is quieter than the cat.', None),
    ('pool', 'Cut a slant of light', 'One hard block of pale light.', 'A large slanted shape of pale green falls across the wall, with thin tall lines beside it.', 'The slant leads the eye from the window down to the desk.', 'Right when the edge of the light is hard and straight.', None),
    ('shadow', 'Throw a big shadow', 'The man and cat, extra large.', 'A large flat copy of the man and the cat is laid on the wall behind them.', 'The big shadow adds drama and depth without any shading.', 'Right when the shadow is bigger than the man and stays flat.', None),
    ('snap', 'Hold, then snap', 'Few poses, held, with quick changes.', 'Each pose is held still and then jumps to the next in a very short moment.', 'The stops and jumps feel like the beat of jazz.', 'Right when every pose can be read before it changes.', 2.3),
    ('stars', 'Scatter little stars', 'Sparks on the wall and cup.', 'Small pointed stars are set on the wall, the laptop and the cup.', 'They give the picture its old poster sparkle.', 'Right when there are only a few, far from the faces.', None),
]
# steps that need more than one picture: (letter, second, caption)
PICS = {'snap': [('a', 0.95, 'Held still'), ('b', 2.3, 'Snapped to surprise')]}
STEP = len(STEPS)


def on(key):
    return STEP >= 1 + [r[0] for r in STEPS].index(key)


def poly(pts, fill, extra=''):
    return path('M' + 'L'.join(f'{x:.1f} {y:.1f}' for x, y in pts) + 'Z', fill, extra=extra)


def off(d, fill, dx=9, dy=-7, w=5, col=CHAR):
    """colour printed a little off its thin ink line"""
    if not on('lines'):
        return path(d, fill)
    return path(d, fill, extra=f'transform="translate({dx} {dy})"') + path(d, 'none', col, w)


def star(x, y, r, col, w=5, n=4, a0=0):
    if not on('stars'): return ''
    o = ''
    for i in range(n * 2):
        a = a0 + i * math.pi / n
        rr = r if i % 2 == 0 else r * .45
        o += line(f'M{x} {y}L{x+math.cos(a)*rr:.0f} {y+math.sin(a)*rr:.0f}', col, w)
    return o + path(ell(x, y, w * 1.4, w * 1.4), col)


def room():
    o = [rect(0, 0, 1080, 1920, TEAL)]
    if on('pool'): o.append(poly([(660, 0), (1080, 0), (1080, 470), (430, 1520), (-40, 1520), (-40, 1240)], MINT))
    for x, y0, y1, tilt in ((58, 0, 1180, 14), (88, 0, 1240, 2), (1010, 60, 1500, -12), (1042, 0, 1300, 3)):
        if on('pool'): o.append(line(f'M{x} {y0}L{x+tilt} {y1}', MINT if x < 200 else CREAM, 5))
    # window: a crooked frame with a sharp skyline
    o.append(poly([(690, 262), (996, 226), (966, 676), (668, 650)], CHAR, 'transform="translate(16 12)" opacity=".35"'))
    o.append(poly([(690, 262), (996, 226), (966, 676), (668, 650)], CREAM))
    d = 'M712 290L968 258L944 646L694 624Z'
    city = path(d, '#f2c766') + path(ell(890, 340, 46, 46), CORAL)
    city += poly([(690, 660), (690, 510), (745, 500), (750, 660)], TEAL_D) + poly([(740, 660), (762, 420), (792, 380), (818, 425), (830, 660)], CHAR)
    city += poly([(826, 660), (830, 520), (900, 470), (905, 660)], TEAL) + poly([(895, 660), (912, 430), (960, 440), (955, 660)], CORAL)
    for i in range(14):
        city += rect(776 + (i % 2) * 20, 440 + (i // 2) * 30, 8, 14, MUST)
    o.append(clipped(d, city))
    o.append(line('M838 274L820 636M704 462L956 446', CREAM, 11))
    o.append(line('M646 664L1004 694', CHAR, 14))
    o.append(star(150, 250, 74, CREAM, 6, 4, .1) + star(248, 172, 34, MUST, 5) + star(1008, 830, 58, MUST, 6, 4, .3) + star(968, 912, 22, CREAM, 4))
    # a hanging lamp and a boomerang picture
    o.append(line('M478 0L482 196', CHAR, 5) + off('M418 292L460 196H506L548 292Z', CORAL, 10, -6) + path(ell(483, 298, 30, 14), CREAM))
    o.append(g(off('M0 70C-6 10 60 -50 150 -40C90 -6 66 20 62 100C50 70 30 66 0 70Z', MUST, 10, 8), 'translate(10 360) scale(.85)'))
    # floor
    o.append(poly([(-40, 1600), (1120, 1570), (1120, 1960), (-40, 1960)], MUST))
    o.append(path(ell(480, 1760, 520, 100), '#f6d68c'))
    for x, y in ((90, 1680), (210, 1850), (900, 1660), (1000, 1830), (760, 1880)):
        o.append(line(f'M{x} {y}h46', CHAR, 5))
    return ''.join(o)


def person(s):
    k = s['shock']; b = s['bob']
    o = []
    body = f'M236 {862+b}L420 {852+b}L560 1240H96Z'
    o.append(off(body, BLUE, -12, -6) + clipped(body, poly([(390, 830), (570, 860), (600, 1260), (470, 1260)], BLUE_D)))
    o.append(path(f'M292 {850+b}L330 {958+b}L372 {847+b}L414 {892+b}L362 {866+b}L330 {958+b}L304 {868+b}L250 {894+b}Z', CREAM))
    o.append(poly([(312, 770 + b), (356, 766 + b), (350, 880 + b), (322, 890 + b)], SKIN_D))
    h = []
    tx, ty = 22 * s['hturn'], 18 * (s['hdown'] - .55)
    # ears
    h.append(off('M-150 -28L-196 -46L-178 44L-140 48Z', SKIN, 5, -4) + off('M150 -28L188 -40L168 50L140 46Z', SKIN, 5, -4))
    head = 'M-146 -146L150 -164L156 20L62 170L-2 196L-116 118Z'
    h.append(off(head, SKIN, 11, -8, 6) + clipped(head, poly([(-180, -190), (-70, -190), (-96, 70), (-20, 230), (-180, 230)], SKIN_D, 'opacity=".5"')))
    f = []
    up = 38 * k
    px, py = s['lx'] * 17, s['ly'] * 15
    for x, w in ((-52, 47), (66, 54)):
        e = f'M{x-w} -26Q{x} {-60-22*k} {x+w} {-36}Q{x+8} {18+26*k} {x-w} -26Z'
        f.append(path(e, CREAM, CHAR, 6) + clipped(e, path(ell(x + px, -28 + py, 13 - 2 * k, 16 - 2 * k), CHAR)))
        if k < .2: f.append(line(f'M{x-w-4} -34L{x+w+4} -42', CHAR, 9))
    ap = 20 * k
    f.append(poly([(-116 - ap, -74 - up + 10 * k), (-10 - ap, -82 - up * 1.15), (-16 - ap, -64 - up * 1.15), (-108 - ap, -54 - up + 10 * k)], CHAR))
    f.append(poly([(22 + ap, -84 - up * 1.15), (130 + ap, -96 - up + 10 * k), (126 + ap, -74 - up + 10 * k), (28 + ap, -66 - up * 1.15)], CHAR))
    f.append(path('M4 -30L58 78L-2 72', 'none', CHAR, 7))
    if k < .2:
        f.append(line('M-40 128L22 134L48 116', CHAR, 8))
    else:
        a, b2 = 24 + 10 * k, 18 + 36 * k
        d = f'M{-a*.6} {132-b2*.7}L{a*.7} {132-b2*.8}L{a+6} {132}L{a*.4} {132+b2}L{-a*.7} {132+b2*.9}L{-a-4} {134}Z'
        f.append(path(d, CHAR, CHAR, 5) + clipped(d, path(ell(2, 132 + b2, a, b2 * .5), CORAL)))
    if on('faces'): h.append(g(''.join(f), f'translate({tx:.1f} {ty:.1f})'))
    hair = 'M-160 -34L-178 -196L-118 -240L208 -288L150 -206L178 -90L150 -50L134 -156L-108 -138L-142 -20Z'
    h.append(off(hair, CHAR, -9, -7, 4))
    h.append(line('M-96 -208L140 -246M-60 -172L96 -194', MINT, 7))
    o.append(g(''.join(h), f'translate({322+12*s["hturn"]:.1f} {660+b*.5-18*k:.1f}) rotate({-3+3*k+7*s["hturn"]:.2f} 0 180)'))
    return ''.join(o)


def laptop():
    lid = 'M70 986L452 962L484 1220H120Z'
    o = off(lid, '#d9d3bd', 10, -8)
    o += clipped(lid, poly([(70, 940), (210, 940), (130, 1240), (40, 1240)], '#a9b4a8'))
    o += star(272, 1090, 40, CORAL, 7, 4, .2)
    o += poly([(92, 1214), (506, 1206), (500, 1240), (100, 1240)], CHAR)
    return o


def desk():
    o = []
    for a, b in (((120, 1290), (60, 1772)), ((210, 1290), (250, 1740)), ((EDGE - 70, 1290), (EDGE - 6, 1762)), ((EDGE - 160, 1290), (EDGE - 196, 1734))):
        o.append(poly([(a[0] - 17, a[1]), (a[0] + 17, a[1]), (b[0] + 3, b[1]), (b[0] - 3, b[1])], CHAR))
        o.append(path(ell(b[0], b[1], 11, 9), CORAL))
    top = f'M-40 {DESK_Y}H{EDGE+4}L{EDGE-44} {DESK_Y+66}L-40 {DESK_Y+78}Z'
    o.append(off(top, CORAL, 0, 8, 4) + poly([(-40, DESK_Y - 4), (EDGE + 14, DESK_Y - 4), (EDGE + 2, DESK_Y + 20), (-40, DESK_Y + 22)], CREAM))
    return ''.join(o)


def cat(s):
    o = []
    tail = 'M534 1200C420 1260 380 1150 452 1096C506 1052 488 1000 430 1006'
    o.append(line(tail, CHAR, 31) + line(tail, CAT, 22) + poly([(432, 990), (374, 1012), (436, 1024)], CREAM))
    body = 'M636 950L748 1236H500C520 1150 566 1060 604 950Z'
    o.append(off(body, CAT, -10, -5) + clipped(body, poly([(616, 940), (662, 1090), (628, 1214), (582, 1090)], CREAM)
                                              + ''.join(poly([(760, y), (686, y + 26), (760, y + 40)], CAT_D) for y in (1060, 1112, 1164))
                                              + ''.join(poly([(500, y), (570, y + 30), (500, y + 38)], CAT_D) for y in (1090, 1146))))
    o.append(off('M612 1096L634 1096L622 1214L648 1236H594L604 1214Z', CAT, 7, -4))
    o.append(off('M488 1236L548 1196L572 1236Z', CAT_D, 6, -4))
    h = []
    for sd in (-1, 1):
        h.append(off(f'M{sd*128} -26L{sd*140} -226L{sd*22} -70Z', CAT, -8, -6))
        h.append(poly([(sd * 106, -66), (sd * 122, -178), (sd * 56, -76)], CORAL))
    head = 'M-52 -92L58 -96L162 14L70 44L34 92L-34 92L-70 44L-162 14Z'
    h.append(off(head, CAT, 10, -7, 6) + clipped(head, poly([(-12, -100), (0, -44), (14, -100)], CAT_D)
             + poly([(-44, -100), (-32, -58), (-22, -100)], CAT_D) + poly([(26, -100), (36, -58), (48, -100)], CAT_D)))
    h.append(poly([(-56, 40), (0, 18), (58, 40), (34, 90), (-34, 90)], CREAM))
    f = []
    lid, m = s['lid'], s['pleased']
    for sd in (-1, 1):
        x = sd * 55
        if lid > .93:
            f.append(line(f'M{x-sd*40} 2L{x} -26L{x+sd*46} -18', CHAR, 11))
        else:
            e = f'M{x-sd*42} -2Q{x-sd*6} -56 {x+sd*52} -38Q{x+sd*22} 24 {x-sd*42} -2Z'
            cut = -56 + 70 * lid
            f.append(path(e, '#fbe36a', CHAR, 6) + clipped(e, path(ell(x + 16 * s['turn'], -10, 7, 23), CHAR) + poly([(x - 70, -80), (x + 70, -80), (x + 70, cut - 6), (x - 70, cut + 4)], CAT_D))
                     + clipped(e, line(f'M{x-70} {cut+4}L{x+70} {cut-6}', CHAR, 9)))
    f.append(poly([(-18, 26), (18, 24), (2, 44)], CORAL))
    f.append(line(f'M2 44V56M{-48-10*m} {56-16*m}Q{-22} {80+8*m} 2 56Q26 {80+8*m} {52+10*m} {54-16*m}', CHAR, 7))
    f.append(line('M-52 38L-182 14M-50 54L-184 60M52 38L182 14M50 54L184 60', CHAR, 4))
    if on('faces'): h.append(g(''.join(f), f'translate({15*s["turn"]:.1f} 0)'))
    o.append(line('M614 900L622 962', CHAR, 74) + line('M614 900L622 962', CAT, 62))
    o.append(g(''.join(h), f'translate({620+8*s["turn"]:.1f} 880) rotate({7*s["turn"]+3:.2f} 0 90)'))
    o.append(poly([(596, 960), (652, 954), (640, 982), (606, 984)], CORAL))
    return ''.join(o)


def paw(s):
    px, py = s['px'], s['py']
    sx, sy = 660 + CAT_DX, 1060
    n = math.hypot(px - sx, py - sy) or 1
    ux, uy = (px - sx) / n, (py - sy) / n
    nx, ny = -uy, ux
    at = lambda bx, by, d, e=0: (bx + nx * d + ux * e, by + ny * d + uy * e)
    mx, my = (sx + px) / 2, (sy + py) / 2 + 30
    d = 'M{:.0f} {:.0f}Q{:.0f} {:.0f} {:.0f} {:.0f}L{:.0f} {:.0f}Q{:.0f} {:.0f} {:.0f} {:.0f}Z'.format(
        *at(sx, sy, -34), *at(mx, my, -12), *at(px, py, -13), *at(px, py, 13), *at(mx, my, 14), *at(sx, sy, 38))
    wedge = 'M{:.0f} {:.0f}L{:.0f} {:.0f}Q{:.0f} {:.0f} {:.0f} {:.0f}L{:.0f} {:.0f}Z'.format(
        *at(px, py, -17, -14), *at(px, py, -30, 34), *at(px, py, 0, 56), *at(px, py, 30, 26), *at(px, py, 16, -14))
    return off(d, CAT, 7, -5) + off(wedge, CREAM, 5, -4)


def cup(s):
    body = 'M-74 -86H74L46 86H-46Z'
    o = [path('M58 -50L132 -34L50 42', 'none', CHAR, 30), path('M58 -50L132 -34L50 42', 'none', CUP, 18), off(body, CUP, 11, -8, 6),
         clipped(body, poly([(-90, -90), (-30, -90), (-18, 90), (-90, 90)], TEAL_D)), star(20, 2, 34, CREAM, 6, 4, .1),
         path(ell(0, -86, 74, 17), CREAM, CHAR, 6), path(ell(0, -85, 56, 10), COFFEE)]
    return g(''.join(o), f'translate({s["cx"]:.1f} {s["cy"]:.1f}) rotate({s["cr"]:.1f})')


def coffee(s):
    """one bold shape: a single sharp ribbon thrown up out of the cup"""
    u = s['spill']
    if u is None or u > .7: return ''
    k = min(1, u / .12)
    w = max(0, u - .12)
    bx = s['cx'] - 10 if u < .12 else 905 - 60 * w
    by = s['cy'] - 70 if u < .12 else 1128 + 300 * w + 2600 * w * w
    d = 'M38 20C48 -70 -34 -116 -40 -190C-46 -262 6 -306 -2 -374C48 -332 36 -300 70 -270C122 -226 148 -160 124 -92C110 -46 82 -6 62 40Z'
    inner = line('M58 -14C96 -100 12 -140 12 -224', CORAL, 11)
    dots = ''.join(poly([(x, y - r), (x + r * .6, y), (x, y + r * 1.6), (x - r * .6, y)], COFFEE) for x, y, r in ((-66, -268, 19), (80, -340, 22), (142, -214, 14)))
    return g(off(d, COFFEE, 10, -8, 5, CREAM) + inner + dots, f'translate({bx:.1f} {by:.1f}) scale({k:.2f}) rotate({40*w:.1f})')


def marks(s):
    m = s['mark']
    if m < .05: return ''
    return g(line('M492 520L548 470M512 604L590 590M462 452L478 380', CREAM, 12), '', f'opacity="{min(1,m):.2f}"')


POSES = [0, .55, .95, 1.3, 1.75, 2.2, 2.3, 2.55, 3.0, 3.32, 3.62]


def pose(t):
    """few held drawings, each change snapped through in four pictures"""
    if not on('snap'):
        return state(t)
    i = max(k for k, p in enumerate(POSES) if p <= t + 1e-6)
    s = state(POSES[i])
    if i + 1 < len(POSES):
        gap = min(.13, POSES[i + 1] - POSES[i])
        u = (t - (POSES[i + 1] - gap)) / gap
        if u > 0:
            n = state(POSES[i + 1])
            c = u - 1
            e = 1 + 2.6 * c ** 3 + 1.6 * c ** 2          # goes a little past, settles
            s = {k: (v + (n[k] - v) * e if v is not None and n[k] is not None else v) for k, v in s.items()}
            s['lid'] = max(0, min(1, s['lid']))
    if t > 2.2:                   # the fall itself is never held
        now = state(t)
        for k in ('cx', 'cy', 'cr'): s[k] = now[k]
    s['spill'] = state(t)['spill']
    return s


def figures(s):
    return person(s) + laptop() + g(cat(s), f'translate({CAT_DX} 0)') + paw(s) + cup(s) + coffee(s) + (marks(s) if on('faces') else '')


def picture(t):
    reset()
    s = pose(t)
    figs = figures(s)
    DEFS.append('<filter id="sil" x="-20%" y="-20%" width="150%" height="150%" color-interpolation-filters="sRGB"><feColorMatrix type="matrix" values="0 0 0 0 .07  0 0 0 0 .28  0 0 0 0 .30  0 0 0 60 0"/></filter>'
                '<clipPath id="wall"><path d="M0 0H1080V1238H0ZM690 262L668 650L966 676L996 226Z" clip-rule="evenodd"/></clipPath>')
    plain = rect(0, 0, 1080, 1920, TEAL)
    if STEP == 1:
        return svg(plain + onecolour(desk() + figs, CREAM))
    if not on('lines'):
        return svg(plain + noline(desk() + figs))
    if not on('room'):
        return svg(plain + desk() + figs)
    shadow = ''
    if on('shadow'):
        shadow = f'<g clip-path="url(#wall)"><g transform="translate(330 1238) scale(1.16) translate(-205 -1238)"><g filter="url(#sil)">{person(s) + g(cat(s), f"translate({CAT_DX} 0)")}</g></g></g>'
    contact = path(ell(300, DESK_Y + 6, 240, 10), CHAR, extra='opacity=".45"') + path(ell(600, DESK_Y + 6, 150, 10), CHAR, extra='opacity=".45"')
    DEFS.append('<filter id="tex" x="0" y="0" width="100%" height="100%" color-interpolation-filters="sRGB"><feTurbulence type="fractalNoise" baseFrequency=".45" numOctaves="3" seed="5"/>'
                '<feColorMatrix type="saturate" values="0"/></filter>')
    tex = rect(0, 0, 1080, 1920, '#888', extra='filter="url(#tex)" opacity=".32" style="mix-blend-mode:soft-light"')
    return svg(room() + shadow + desk() + contact + figs + tex)


def write_steps_json():
    import json
    out = {'name': NAME, 'say': SAY, 'like': [LIKE], 'steps': []}
    for n, (key, title, line_, what, why, right, at) in enumerate(STEPS, 1):
        d = {'title': title, 'line': line_, 'what': what, 'why': why, 'right': right}
        if at is not None: d['at'] = at
        if key in PICS: d['pics'] = [{'file': f'step-{n}{x}.png', 'say': say} for x, _, say in PICS[key]]
        out['steps'].append(d)
    with open('steps.json', 'w') as f: json.dump(out, f, indent=1)


def step_pictures():
    import subprocess
    for n, row in enumerate(STEPS, 1):
        for x, t, _ in PICS.get(row[0], [('', 2.3, '')]):
            subprocess.run([sys.executable, __file__, '--step', str(n), '--t', str(t), '--out', f'step-{n}{x}.png'], check=True)


if __name__ == '__main__':
    if '--steps-json' in sys.argv:
        write_steps_json(); sys.exit()
    if '--step-pictures' in sys.argv:
        step_pictures(); sys.exit()
    if '--step' in sys.argv:          # 1 .. len(STEPS): the picture as it stands after that making step
        i = sys.argv.index('--step'); STEP = int(sys.argv[i + 1]); del sys.argv[i:i + 2]
    run(picture)
