"""Chibi: tiny cute people, huge head, candy pastel, plum outline. python3 draw.py --t 2.3 --out still.png"""
import math, random, re
from lib import *
import story
from story import state, drops, splash, run, DESK_Y, EDGE, CAT_DX

story.EASE = 'loose'
P = '#5b2861'
SKIN, SKIN_S, BLUSH = '#ffe2d0', '#ffc2b4', '#ff7fa3'
HAIR, HAIR_H = '#4a3358', '#8d6aa8'
BLUE, BLUE_S = '#6fb4ff', '#4e8fe8'
CAT, CAT_S, CREAM = '#ffb25c', '#f58a45', '#fff7ea'
MINT, MINT_S, COCOA = '#5fdccb', '#36b9ae', '#a5633f'
PINK, LILAC, LEMON = '#ffc9dc', '#c9b3f5', '#ffe58a'


import sys
NAME = 'Tiny cute people'
SAY = 'Very big head, tiny body and candy colours, good for light everyday jokes.'
LIKE = 592
# one row per making step, in order: (key, title, line, what, why, right, second in sample.mp4)
STEPS = [
    ('shapes', 'Stack big round shapes', 'A huge head on a tiny body.', 'The man and the cat are built from circles and soft shapes, with heads far bigger than the bodies.', 'Big heads read like babies and feel cute at once.', 'Right when the head is about as tall as the body and legs together.', None),
    ('colours', 'Pour candy colours', 'Soft pink, mint, lilac and lemon.', 'Every shape gets a soft sweet colour.', 'Gentle colours keep even a spill feeling friendly.', 'Right when nothing looks dark or harsh.', None),
    ('line', 'Draw a plum line', 'One thick soft purple outline.', 'A thick, even purple line goes around every shape.', 'It keeps pale shapes clear and is softer than black.', 'Right when the line is the same weight everywhere.', None),
    ('eyes', 'Give huge shiny eyes', 'Giant eyes with stars inside.', 'Very large eyes with white lights and tiny stars are added, with brows, noses and mouths.', 'The eyes tell the whole feeling even on a tiny screen.', 'Right when the eyes sit low on the face and the brows show. At first the hair hid the brows, so the surprise was lost.', None),
    ('blush', 'Add blush and shine', 'Pink cheeks and glossy hair.', 'Pink cheeks, soft shadows and white shine marks are added.', 'These little touches make flat shapes look soft and sweet.', 'Right when the cheeks fade out at the edges.', None),
    ('room', 'Decorate the room', 'Hearts, flags, a round window.', 'A pink wall with hearts, a round window, paper flags and a rug are drawn.', 'A sweet room matches the sweet figures.', 'Right when the room is paler than the figures.', None),
    ('squash', 'Make it springy', 'They squash and stretch like jelly.', 'Heads and bodies squash down and spring back at each push and surprise.', 'The spring makes every small event feel funny.', 'Right when a shape gets wider as it gets shorter.', 2.35),
    ('charms', 'Sprinkle little charms', 'Twinkles, hearts and a sweat drop.', 'Twinkles and hearts are added around them, with a sweat drop and shock marks at the spill.', 'Charms say what someone feels without any words.', 'Right when each charm sits by the one it belongs to, and no drop covers the paw. Our first coffee balls hid it.', None),
]
# steps that need more than one picture: (letter, second, caption)
PICS = {'squash': [('a', 2.25, 'Squashed flat'), ('b', 2.4, 'Sprung up tall')]}
STEP = len(STEPS)


def on(key):
    return STEP >= 1 + [r[0] for r in STEPS].index(key)


def blob(d, fill, shade='', w=11):
    o = path(d, fill)
    if shade and on('blush'): o += clipped(d, shade)
    return o + path(d, 'none', P, w)


def heart(x, y, r, fill, w=0):
    d = f'M{x} {y+r}C{x-r*1.7} {y-r*.1} {x-r*.9} {y-r*1.35} {x} {y-r*.45}C{x+r*.9} {y-r*1.35} {x+r*1.7} {y-r*.1} {x} {y+r}Z'
    return path(d, fill, P if w else None, w)


def star(x, y, r, fill, w=0):
    pts = [(x + math.cos(-math.pi / 2 + i * math.pi / 5) * (r if i % 2 == 0 else r * .5), y + math.sin(-math.pi / 2 + i * math.pi / 5) * (r if i % 2 == 0 else r * .5)) for i in range(10)]
    return path('M' + 'L'.join(f'{a:.0f} {b:.0f}' for a, b in pts) + 'Z', fill, P if w else None, w)


def twinkle(x, y, r, col='#fff'):
    return path(f'M{x} {y-r}Q{x} {y} {x+r} {y}Q{x} {y} {x} {y+r}Q{x} {y} {x-r} {y}Q{x} {y} {x} {y-r}Z', col, col, 3)


def room(t):
    o = [rect(0, 0, 1080, 1920, '#ffd9e8')]
    for row in range(12):
        for col in range(8):
            x, y = col * 160 + (row % 2) * 80 - 20, row * 140 + 40
            if y < 1500:
                o.append(heart(x, y, 17, '#ffc0d8') if (row + col) % 3 == 0 else path(ell(x, y, 13, 13), '#ffeaf2'))
    # round candy window
    wd = ell(830, 440, 200, 200)
    sky = rect(600, 200, 460, 480, '#b5ecff')
    for cx, cy in ((750, 520), (930, 380)):
        sky += ''.join(path(ell(cx + dx, cy + dy, r, r), '#fff') for dx, dy, r in ((-46, 8, 34), (0, -12, 50), (48, 8, 34), (0, 20, 40)))
    sky += path('M600 600Q720 500 850 590Q960 520 1060 590V660H600Z', '#a8eeb8')
    sky += star(880, 520, 22, LEMON)
    o.append(clipped(wd, sky) + line(wd, '#fff', 46) + line(ell(830, 440, 224, 224), P, 10) + line(ell(830, 440, 177, 177), P, 10))
    o.append(line('M830 264V616M654 440H1006', '#fff', 22))
    # bunting
    o.append(line('M-20 90Q270 220 560 110Q820 220 1100 90', P, 7))
    for i, x in enumerate(range(40, 1080, 130)):
        u = (x + 20) / 580 if x < 560 else (x - 560) / 540
        y = (90 + (110 - 90) * u + 4 * u * (1 - u) * 110) if x < 560 else (110 - 20 * u + 4 * u * (1 - u) * 110)
        o.append(blob(f'M{x-42} {y-8}L{x+42} {y-8}L{x} {y+78}Z', (LILAC, LEMON, '#a8eeda')[i % 3], '', 8))
    # floor and rug
    o.append(blob('M-20 1580H1100V1940H-20Z', '#e6d4ff', ''.join(rect(x, 1580, 80, 360, '#dcc4fb') for x in range(-20, 1100, 160)), 10))
    o.append(blob(ell(450, 1730, 480, 100), '#fff1a8', '', 10) + line(ell(450, 1730, 420, 76), '#ffb7cf', 16, 'stroke-dasharray="2 46"'))
    return ''.join(o)


def legs(t):
    o = []
    # little stool and dangling legs
    o.append(blob('M190 1420H450V1470H190Z', '#ffa9c4') + line('M220 1470L196 1700M420 1470L444 1700', P, 44) + line('M220 1470L196 1700M420 1470L444 1700', '#ffa9c4', 24))
    for sd, x in ((-1, 262), (1, 382)):
        sw = 12 * math.sin(t * math.pi * 1.5 + sd)
        d = f'M{x} 1370Q{x+sd*8} 1460 {x+sw:.0f} 1540'
        o.append(line(d, P, 72) + line(d, '#8f86d8', 50))
        o.append(blob(ell(x + sw + sd * 14, 1566, 58, 38), '#ff8fb1', path(ell(x + sw + sd * 14, 1592, 66, 22), '#fff')))
        if on('blush'): o.append(path(ell(x + sw + sd * 14 - 18, 1550, 12, 8), '#fff'))
    return ''.join(o)


def eye(x, y, rx, ry, look, k, lid=0, sd=1):
    if not on('eyes'): return ''
    e = ell(x, y, rx, ry)
    px, py = x + look[0] * rx * .22, y + look[1] * ry * .18
    irx, iry = rx * (.86 - .1 * k), ry * (.88 - .1 * k)
    inner = path(e, '#fff') + path(ell(px, py, irx, iry), grad([(0, '#2b1440', 1), (.55, '#4a2f8f', 1), (1, '#7fd6ff', 1)]))
    inner += path(ell(px, py - 4, irx * .5, iry * .5), '#25102f')
    inner += path(ell(px - irx * .36, py - iry * .42, irx * .38, iry * .3), '#fff') + path(ell(px + irx * .4, py + iry * .28, irx * .19, iry * .15), '#fff')
    inner += twinkle(px + irx * .34, py - iry * .42, irx * .24) + twinkle(px - irx * .3, py + iry * .46, irx * .17)
    o = clipped(e, inner) + path(e, 'none', P, 9)
    # round upper lid: high at the nose side, peak a little outward, never dropping toward the nose
    o += line(f'M{x-sd*(rx+3)} {y-ry*.6}C{x-sd*rx*.55} {y-ry*1.13} {x+sd*rx*.65} {y-ry*1.17} {x+sd*(rx+8)} {y-ry*.38}', P, 14)
    return o


def person(s, t):
    k = s['shock']; b = s['bob'] * 1.6
    o = [legs(t)]
    body = f'M250 {906+b}C180 {920+b} 166 1060 176 1392Q320 1424 466 1392C476 1060 462 {920+b} 392 {906+b}Z'
    o.append(blob(body, BLUE, path('M400 900H500V1440H420Z', BLUE_S) + rect(150, 1350, 360, 80, '#8f86d8') + line('M150 1350H500', P, 9)))
    for x, y in ((420, 1060), (212, 1090)): o.append(heart(x, y, 20, LEMON, 7))
    o.append(blob(f'M252 {908+b}Q284 {962+b} 322 {920+b}Q360 {962+b} 392 {908+b}Q322 {886+b} 252 {908+b}Z', '#fff', '', 9))
    h = []
    for sd in (-1, 1):
        h.append(blob(ell(sd * 228, 52, 42, 50), SKIN, path(ell(sd * 232, 54, 17, 24), SKIN_S)))
    face = 'M-232 -60C-232 -290 232 -290 232 -60C250 20 258 110 206 172C150 240 60 254 0 254C-60 254 -150 240 -206 172C-258 110 -250 20 -232 -60Z'
    h.append(blob(face, SKIN, path(ell(0, -130, 250, 78), SKIN_S), 12))
    tx, ty = 24 * s['hturn'], 20 * (s['hdown'] - .55)
    f = []
    up = 34 * k
    brows = []
    for sd in (-1, 1):
        x = sd * 108
        if on('blush'): f.append(path(ell(sd * 166, 150, 52, 30), radial([(0, BLUSH, .95), (1, BLUSH, 0)])))
        if on('blush'): f.append(line(f'M{sd*148} 142l{-10} 20M{sd*172} 142l{-10} 20', '#e8517f', 5))
        f.append(eye(x, 50, 74 + 5 * k, 88 + 10 * k, (s['lx'], s['ly']), k, sd=sd))
        y = -74 - 24 * k                      # one thin short brow, raised and apart at the shock
        brows.append(line(f'M{sd*(70+18*k)} {y}Q{sd*(104+18*k)} {y-14-4*k} {sd*(138+18*k)} {y}', P, 10))
    if k < .2:
        f.append(line('M-30 174Q-15 192 0 176Q15 192 30 174', P, 9))
    else:
        rx, ry = 20 + 14 * k, 10 + 30 * k
        d = ell(0, 186, rx, ry)
        f.append(path(d, '#8f2f55') + clipped(d, path(ell(0, 186 + ry, rx, ry * .65), '#ff9db0')) + path(d, 'none', P, 9))
    if on('eyes'): h.append(g(''.join(f), f'translate({tx:.1f} {ty:.1f})'))
    hair = ('M-246 60C-300 -130 -216 -304 0 -306C216 -304 300 -130 246 60Q226 40 214 -10Q206 -96 192 -128Q170 -120 128 -124Q134 -146 122 -164'
            'Q84 -128 24 -126Q44 -146 40 -170Q-18 -128 -102 -132Q-76 -148 -74 -168Q-130 -134 -188 -130Q-214 -90 -216 0Q-224 50 -246 60Z')
    h.append(blob(hair, HAIR, path('M-210 -150L-150 -196L-132 -156L-76 -212L-54 -168L6 -220L30 -172L92 -208L110 -160L170 -182L206 -136L150 -148L108 -118L84 -160L28 -126L4 -170L-52 -122L-78 -160L-128 -112L-150 -150Z', HAIR_H), 12))
    if on('blush'): h.append(line('M-168 -198Q-130 -248 -62 -262M-30 -268l14 -2', '#fff', 17, 'opacity=".75"'))
    h.append(blob('M-14 -300C-40 -372 10 -404 66 -382C28 -380 6 -350 22 -302Z', HAIR, '', 10))
    if on('eyes'): h.append(g(''.join(brows), f'translate({tx:.1f} {ty:.1f})'))
    o.append(g(''.join(h), f'translate({324+8*s["hturn"]:.1f} {660+b*.6-24*k:.1f}) rotate({3*k+6*s["hturn"]:.2f} 0 220) scale(.97)'))
    return ''.join(o)


def laptop():
    lid = 'M116 1064Q116 1036 144 1036H418Q446 1036 446 1064L456 1220H106Z'
    o = blob(lid, '#fff', path('M330 1030H470V1240H290Z', '#e4ddff'))
    o += heart(281, 1130, 34, '#ff8fb1', 8) + line('M140 1058h66', '#c9b3f5', 9)
    o += blob('M96 1214H466Q474 1240 450 1240H112Q88 1240 96 1214Z', '#c9b3f5', '', 9)
    return o


def desk():
    o = []
    for x in (66, EDGE - 78):
        o.append(line(f'M{x} 1290V1712', P, 60) + line(f'M{x} 1290V1712', '#b79cf2', 38) + blob(ell(x, 1722, 38, 30), '#ff8fb1', '', 10))
    top = f'M-40 {DESK_Y}H{EDGE-10}Q{EDGE+26} {DESK_Y} {EDGE+22} {DESK_Y+36}Q{EDGE+20} {DESK_Y+78} {EDGE-16} {DESK_Y+78}H-40Z'
    o.append(blob(top, '#c9b3f5', rect(-50, DESK_Y, 950, 24, '#e6d9ff') + ''.join(path(ell(x, DESK_Y + 52, 9, 9), '#fff') for x in range(30, 880, 90)), 12))
    return ''.join(o)


def cat(s, t):
    o = []
    wag = 10 * math.sin(t * math.pi * 2)
    tail = f'M530 1196C430 1230 372 1160 {420+wag:.0f} 1100'
    o.append(line(tail, P, 80) + line(tail, CAT, 58) + path(ell(420 + wag, 1100, 24, 24), CREAM))
    body = 'M546 1236C520 1150 560 1040 628 1040C700 1040 740 1150 712 1236Q630 1254 546 1236Z'
    o.append(blob(body, CAT, path(ell(628, 1180, 50, 70), CREAM) + line('M706 1110l-34 10M718 1150l-36 4', CAT_S, 15)))
    for x in (566, 692): o.append(blob(ell(x, 1226, 44, 25), CREAM, '', 10) + line(f'M{x-12} 1236v8M{x+12} 1236v8', P, 5))
    h = []
    for sd in (-1, 1):
        h.append(blob(f'M{sd*160} -30Q{sd*184} -168 {sd*142} -180Q{sd*96} -178 {sd*50} -118Z', CAT, '', 11))
        h.append(path(f'M{sd*140} -76Q{sd*154} -148 {sd*134} -152Q{sd*108} -142 {sd*90} -112Z', '#ff9fba'))
    head = 'M0 -134C116 -134 180 -66 184 10C196 88 112 132 0 132C-112 132 -196 88 -184 10C-180 -66 -116 -134 0 -134Z'
    shade = (line('M0 -136v40M-44 -130l8 34M44 -130l-8 34', CAT_S, 19) + path(ell(0, 92, 108, 62), CREAM)
             + line('M-190 30l44 4M-188 58l40 -4M190 30l-44 4M188 58l-40 -4', CAT_S, 15))
    h.append(blob(head, CAT, shade, 12))
    f = []
    lid, m = s['lid'], s['pleased']
    for sd in (-1, 1):
        x = sd * 80
        if on('blush'): f.append(path(ell(sd * 130, 58, 40, 24), radial([(0, BLUSH, .6 + .4 * m), (1, BLUSH, 0)])))
        if lid > .93:
            f.append(line(f'M{x-42} 14Q{x} {-36} {x+42} 14', P, 15))
            continue
        e = ell(x, 0, 47, 52)
        cut = -62 + 100 * lid
        px = x + 10 * s['turn']
        inner = path(e, '#fff') + path(ell(px, 4, 38, 45), '#3a1c46') + path(ell(px - 14, -6, 15, 15), '#fff') + path(ell(px + 15, 24, 7, 7), '#fff') + twinkle(px + 16, -14, 13) + path(ell(px, 36, 22, 10), '#ffb84d')
        inner += path(f'M{x-60} -80H{x+60}V{cut}Q{x} {cut+12} {x-60} {cut}Z', CAT)
        f.append(clipped(e, inner) + path(e, 'none', P, 9) + line(f'M{x-50} {cut+2}Q{x} {cut+14} {x+50} {cut+2}', P, 15))
    f.append(blob(ell(0, 52, 16, 10), '#ff6f95', '', 6))
    f.append(line(f'M{-40-8*m} {72-8*m}Q{-22} {96+6*m} 0 74Q22 {96+6*m} {40+8*m} {72-8*m}', P, 9))
    f.append(line('M-150 40l-70 -12M-148 66l-66 12M150 40l70 -12M148 66l66 12', P, 6))
    if on('eyes'): h.append(g(''.join(f), f'translate({18*s["turn"]:.1f} 0)'))
    o.append(g(''.join(h), f'translate({624+6*s["turn"]:.1f} 934) rotate({6*s["turn"]+2:.2f} 0 100)'))
    o.append(blob(ell(630, 1070, 19, 19), LEMON, '', 7))
    return ''.join(o)


def paw(s):
    px, py = s['px'], s['py']
    sx, sy = 670 + CAT_DX, 1118
    mx, my = (sx + px) / 2, max(sy, py) + 26
    d = f'M{sx} {sy}Q{mx:.0f} {my:.0f} {px-8:.0f} {py:.0f}'
    return (line(d, P, 68) + blob(ell(px, py, 44, 38), CREAM, '', 11) + line(d, CAT, 46, 'opacity="1"') + blob(ell(px + 6, py, 40, 35), CREAM, '', 11)
            + path(ell(px + 14, py + 6, 13, 11), '#ff9fba') + ''.join(path(ell(px + a, py + b, 5.5, 5.5), '#ff9fba') for a, b in ((0, -16), (22, -14), (34, 2))))


def cup(s):
    body = 'M-76 -76H76Q84 40 50 78Q0 100 -50 78Q-84 40 -76 -76Z'
    o = [line('M68 -38C142 -46 136 58 56 40', P, 44) + line('M68 -38C142 -46 136 58 56 40', MINT, 23),
         blob(body, MINT, path('M30 -100H100V110H10Q60 40 30 -100Z', MINT_S), 12), blob(ell(0, -76, 76, 21), '#fff', path(ell(0, -74, 60, 13), COCOA), 10)]
    # the cup has its own little face
    if on('eyes'): o.append(path(ell(-26, 2, 9, 13), P) + path(ell(26, 2, 9, 13), P) + path(ell(-46, 26, 15, 9), BLUSH) + path(ell(46, 26, 15, 9), BLUSH) + path(ell(0, 30, 11, 14), P))
    return g(''.join(o), f'translate({s["cx"]:.1f} {s["cy"]:.1f}) rotate({s["cr"]:.1f})')


def coffee(s):
    """round cute drops"""
    u = s['spill']
    if u is None: return ''
    o = []
    def ball(x, y, r, face=False):
        dx, dy = x - (s['px'] + 12), y - s['py']
        d, need = math.hypot(dx, dy) or 1, r + 66
        if d < need:              # never over the pushing paw: moved out, up and to the right
            ux, uy = max(dx / d, .5), dy / d - .35
            n = math.hypot(ux, uy)
            x, y = s['px'] + 12 + ux / n * need, s['py'] + uy / n * need
        b = blob(ell(x, y, r, r * .96), COCOA, '', 9)
        if on('blush'): b += path(ell(x - r * .34, y - r * .36, r * .24, r * .2), '#fff') + path(ell(x + r * .36, y + r * .34, r * .11, r * .1), '#ffd9b8')
        if face and on('eyes'):
            b += line(f'M{x-r*.45} {y}q{r*.16} {-r*.24} {r*.32} 0M{x+r*.13} {y}q{r*.16} {-r*.24} {r*.32} 0M{x-r*.15} {y+r*.25}q{r*.15} {r*.2} {r*.3} 0', P, 5)
        return b
    if u <= .3:
        k = min(1, u / .11)
        x, y = story.mouth_of_cup(s)
        for dx, dy, r in ((-8, -6, 27), (4, -56, 34), (-26, -112, 44), (-92, -142, 27)):
            o.append(ball(x + dx * k, y + dy * k, r * (.4 + .6 * k), r == 45 and k > .9))
    for i, (x, y, sz, a) in enumerate(drops(s)):
        o.append(ball(x, y, sz * 1.35, i == 2))
    return ''.join(o)


def extras(s, t):
    o = [twinkle(548, 300, 34, '#fff'), twinkle(110, 380, 24, '#fff'), heart(84, 880, 26, '#ff8fb1', 8), star(1000, 760, 30, LEMON, 8)]
    m = s['mark']
    if m > .05:
        q = (blob('M566 440Q608 380 622 438Q618 478 592 478Q560 478 566 440Z', '#a8e6ff', '', 9) + line('M64 520l46 22M58 612l50 -2M150 434l28 40', P, 14))
        o.append(g(q, '', f'opacity="{min(1,m):.2f}"'))
    if t > 3.0:
        for i in range(3):
            a = min(1, (t - 3.0 - i * .2) * 3)
            if a > 0: o.append(g(heart(760 + i * 56, 860 - i * 60 - (t - 3) * 50, 20 + i * 5, '#ff7fa3', 8), '', f'opacity="{a:.2f}"'))
    return ''.join(o)


def spring(t):
    """a damped wobble after each push, the shock and the blink"""
    k = .012 * math.sin(t * math.pi * 3)
    for t0, a in ((.85, .05), (1.65, .055), (2.18, .15), (3.2, .09)):
        u = t - t0
        if u > 0: k -= a * math.exp(-u * 6) * math.sin(u * 21)
    return k


def squash(inner, k, x, y):
    if not on('squash'): return inner
    return g(inner, f'translate({x} {y}) scale({1 - k * .8:.4f} {1 + k:.4f}) translate({-x} {-y})')


def figures(t, s):
    man = squash(person(s, t), spring(t), 320, 1420)
    puss = squash(g(cat(s, t), f'translate({CAT_DX} 0)') + paw(s), spring(t - .05) * .8, 600, DESK_Y + 10)
    return man + desk() + laptop() + puss + cup(s) + coffee(s)


def picture(t):
    reset()
    s = state(t)
    figs = figures(t, s)
    paper = rect(0, 0, 1080, 1920, '#fff6ee')
    if STEP == 1:
        return svg(paper + onecolour(figs, '#c9b3f5'))
    if not on('line'):
        return svg(paper + noline(re.sub(r'<path[^>]*fill="none" stroke="%s"[^>]*/>' % P, '', figs)))
    contact = ''
    if on('blush'):
        contact = path(ell(290, DESK_Y + 6, 220, 12), P, extra='opacity=".22"') + path(ell(600, DESK_Y + 6, 150, 12), P, extra='opacity=".22"')
    rug = path(ell(450, 1730, 340, 34), P, extra='opacity=".12"') if on('room') else ''
    back = room(t) if on('room') else paper
    return svg(back + contact + rug + figs + (extras(s, t) if on('charms') else ''))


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
