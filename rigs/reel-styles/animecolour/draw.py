"""Modern anime film in colour: coloured thin lines, two-step shade, big glossy eyes, bright sky, bloom. python3 draw.py --t 2.3 --out still.png"""
import math, random
from lib import *
import story
from story import state, drops, splash, run, DESK_Y, EDGE, CAT_DX

story.EASE = 'smooth'
SKIN, SKIN_S, SKIN_L = '#ffe0cc', '#e9a594', '#a4534c'
HAIR, HAIR_S, HAIR_H, HAIR_L = '#2b3566', '#1a2046', '#7f9be8', '#10142f'
BLUE, BLUE_S, BLUE_L = '#3f86d9', '#2a5aa8', '#1c3a74'
CAT, CAT_S, CAT_L, CREAM, CREAM_S = '#ffa84a', '#e0702e', '#9c4420', '#fff6e8', '#eed2bc'
TEAL, TEAL_S, TEAL_L = '#3cc4c4', '#1f8893', '#135862'


import sys
NAME = 'Anime film in colour'
SAY = 'Big clear eyes, a bright sky and soft light, good for feelings and growing up.'
LIKE = 489
# one row per making step, in order: (key, title, line, what, why, right, second in sample.mp4)
STEPS = [
    ('lines', 'Draw thin clean lines', 'Fine coloured outlines, not black.', 'The man, the cat, the desk and the cup are drawn with thin lines in warm tints.', 'Thin tinted lines let the colour and light do the work.', 'Right when the lines are fine and even.', None),
    ('flat', 'Lay flat colours', 'One clear colour for each part.', "Hair, skin, shirt, fur and wood each get their own flat colour, with the cat's stripes and white patches.", 'Clear colours keep each part easy to tell apart.', 'Right when the man and the cat stand out from each other.', None),
    ('shade', 'Add one hard shadow', 'A darker shape on one side.', 'A darker shape with a sharp edge is added where the light does not reach, with pink cheeks and small shines.', 'Two tones make flat drawings feel round.', 'Right when all the shadows fall to the same side.', None),
    ('eyes', 'Fill the big eyes', 'Colour rings and white lights.', 'Each eye gets a dark top, a bright lower half and several small white lights.', 'The lights in the eyes make feelings show.', 'Right when both eyes have their lights in the same place.', None),
    ('room', 'Paint sky and room', 'Big clouds, a window, a warm wall.', 'A tall window with a bright sky and heaped clouds is painted, with a shelf, a bag and a plant.', 'The wide sky gives the small joke a big, open feeling.', 'Right when the sky is the brightest thing behind them. Our first wall under the desk was bare and looked unfinished.', None),
    ('move', 'Let hair and light move', 'Hair, curtain and clouds drift.', 'The hair and the curtain sway gently and the clouds slide along.', 'Soft movement makes a still moment feel alive.', 'Right when you feel a light breeze.', 1.4),
    ('sun', 'Pour in the sunlight', 'Glow, sun rays and dimmer edges.', 'A glow spreads from the window, rays cross the room and the corners are made a little darker.', 'The glow joins the figures and the room into one warm moment.', 'Right when the faces stay clear inside the glow.', None),
    ('dust', 'Float dust and glints', 'Small specks shine in the air.', 'Tiny bright specks drift upward, and the cup and the coffee drops get glints.', 'The specks make the light look real and the spill look precious.', 'Right when the specks are small and few.', None),
]
# steps that need more than one picture: (letter, second, caption)
PICS = {'move': [('a', 0.75, 'Hair drifts one way'), ('b', 1.4, 'Then back the other')]}
STEP = len(STEPS)


def on(key):
    return STEP >= 1 + [r[0] for r in STEPS].index(key)


def cel(d, base, shade, edge, lw=4.5, extra='', marks=''):
    """flat colour, one hard shadow shape, thin line in a darker tint"""
    o = path(d, base)
    inside = (shade if on('shade') else '') + marks
    if inside: o += clipped(d, inside)
    return o + path(d, 'none', edge, lw, extra)


def sparkle(x, y, r, col='#fff', op=1):
    d = f'M{x} {y-r}Q{x+r*.12} {y-r*.12} {x+r} {y}Q{x+r*.12} {y+r*.12} {x} {y+r}Q{x-r*.12} {y+r*.12} {x-r} {y}Q{x-r*.12} {y-r*.12} {x} {y-r}Z'
    return path(d, col, extra=f'opacity="{op}"')


def cloud(cx, cy, k, seed):
    r = random.Random(seed)
    blobs = [(cx + dx * k, cy + dy * k, rr * k) for dx, dy, rr in ((-150, 30, 66), (-80, -14, 92), (10, -70, 112), (96, -22, 88), (168, 34, 62), (0, 20, 110))]
    o = ''.join(path(ell(x, y, q, q), '#b9cdf6') for x, y, q in blobs)
    o += ''.join(path(ell(x + q * .08, y - q * .16, q * .88, q * .86), '#e9effd') for x, y, q in blobs)
    o += ''.join(path(ell(x + q * .2, y - q * .34, q * .56, q * .52), '#ffffff') for x, y, q in blobs[1:4])
    return o


def room(t):
    o = [rect(0, 0, 1080, 1920, grad([(0, '#d99b90', 1), (.45, '#f6cfae', 1), (.66, '#c98e86', 1), (1, '#6d5478', 1)]))]
    # a big window with a painted summer sky
    wx, wy, ww, wh = 520, 130, 530, 760
    sky = rect(wx, wy, ww, wh, grad([(0, '#1f63d6', 1), (.5, '#58a8f4', 1), (1, '#d5f2ff', 1)]))
    sky += cloud(860 + t * 6, 520, 1.25, 1) + cloud(640 + t * 4, 760, .9, 2) + cloud(640 + t * 3, 260, .35, 3)
    sky += path('M520 800L600 770L600 742L668 742L668 790L760 762L800 790L870 720L920 720L920 790L1060 760V900H520Z', '#6c8fd0')
    sky += path('M520 850Q640 800 720 838Q830 790 900 842Q990 800 1060 826V900H520Z', '#3f9a8a')
    for i in range(3):
        x = 690 + i * 60
        sky += line(f'M{x} {190+i*26}q14 -12 26 0q12 -12 26 0', '#1c3f8a', 4)
    o.append(clipped(f'M{wx} {wy}H{wx+ww}V{wy+wh}H{wx}Z', sky))
    frame = '#fbeee0'
    o.append(line(f'M{wx} {wy}H{wx+ww}V{wy+wh}H{wx}Z', frame, 30) + line(f'M{wx+ww/2} {wy}V{wy+wh}M{wx} {wy+250}H{wx+ww}', frame, 16))
    o.append(line(f'M{wx+17} {wy+17}H{wx+ww-17}M{wx+17} {wy+17}V{wy+wh-17}', '#c7907f', 5))
    o.append(rect(wx - 34, wy + wh + 10, ww + 70, 34, '#fff4e4', 6) + rect(wx - 20, wy + wh + 44, ww + 40, 20, '#b77f7c'))
    # curtain
    cur = 'M455 90H600Q560 320 585 520Q520 720 560 900Q500 920 452 895Q490 500 455 90Z'
    o.append(g(cel(cur, '#fff1e6', path('M490 90Q520 400 478 900H520Q550 600 530 500Q560 300 545 90Z', '#eac3bd'), '#c98e86', 3, 'opacity=".9"'),
               f'translate(0 90) skewX({(4*math.sin(t*math.pi*1.5-1.6) if on("move") else 0):.2f}) translate(0 -90)'))
    # shelf with books and a plant
    o.append(rect(40, 318, 340, 20, '#a76c63') + rect(40, 338, 340, 12, '#8c5660', extra='opacity=".6"'))
    for x, w, h, c in ((70, 34, 130, '#5a6fb5'), (106, 28, 110, '#e8776a'), (136, 40, 142, '#f3d083'), (178, 26, 104, '#5f9d92')):
        o.append(cel(f'M{x} {318-h}h{w}v{h}h{-w}Z', c, rect(x + w * .62, 318 - h, w, h, '#000', extra='opacity=".18"'), '#6b3c4c', 3))
    o.append(cel('M272 262H340L330 318H282Z', '#e4a07f', rect(318, 260, 30, 60, '#b96d5f'), '#7c3f42', 3))
    for a in range(-3, 4):
        x, y = 306 + a * 30, 200 + abs(a) * 16
        o.append(cel(f'M306 262Q{306+a*8} {y} {x} {y-14}Q{x+4} {y+34} 306 262Z', '#5fb37e', path(f'M306 262L{x} {y-14}L{x+40} {y+40}Z', '#3c8668'), '#275c4e', 3))
    # light falling across the wall
    o.append(path('M520 150L520 890L60 1260L-60 1000Z', '#fff3cf', extra='opacity=".28" ' + blur(14)))
    # floor
    o.append(rect(0, 1650, 1080, 270, grad([(0, '#8a5a66', 1), (1, '#4c3556', 1)])))
    o.append(path('M120 1660L640 1660L520 1920L-160 1920Z', '#ffd9a0', extra='opacity=".28" ' + blur(8)))
    o.append(line('M0 1650H1080', '#fbe0c4', 6))
    # under the desk: a cable to the wall, a school bag, a plant, all quiet colours
    o.append(line('M110 1236C70 1330 190 1420 120 1500C90 1535 74 1540 66 1548', '#6f4a5e', 7))
    o.append(cel('M34 1522h56v70h-56Z', '#e8cdc0', '', '#8f6070', 3) + line('M52 1548v18M72 1548v18', '#6f4a5e', 6))
    o.append(path(ell(290, 1716, 150, 16), '#4c3050', extra='opacity=".35"') + line('M232 1500C230 1436 330 1436 332 1500', '#5a5078', 16))
    o.append(cel('M188 1700C176 1560 200 1484 282 1484C366 1484 392 1560 378 1700Q282 1726 188 1700Z', '#7d76a8', path('M320 1480C362 1540 368 1640 350 1730H400V1480Z', '#5f5888'), '#433a66', 4))
    o.append(cel('M212 1598Q282 1578 352 1598L346 1694Q282 1712 218 1694Z', '#948cbc', '', '#433a66', 3.5) + line('M224 1620Q282 1604 340 1620', '#433a66', 4))
    for a, lx, ly in ((-1, 590, 1570), (0, 652, 1520), (1, 716, 1572), (2, 612, 1522), (3, 694, 1524)):
        o.append(cel(f'M652 1662Q{lx-34} {ly+40} {lx} {ly}Q{lx+34} {ly+44} 652 1662Z', '#6a9a80', path(f'M652 1662L{lx} {ly}L{lx+46} {ly+50}Z', '#4d7a66'), '#33594c', 3))
    o.append(cel('M606 1650H698L684 1728H620Z', '#c98a72', rect(664, 1640, 40, 100, '#a6685a'), '#7c3f42', 3.5))
    return ''.join(o)


def bigeye(x, y, w, h, look, lid, iris, k=0.0, sd=1):
    """tall glossy iris with layered colour and three highlights"""
    top = y - h / 2
    e = f'M{x-w/2} {y-h*.18}C{x-w*.4} {top-6} {x+w*.4} {top-6} {x+w/2} {y-h*.18}C{x+w*.46} {y+h*.36} {x+w*.24} {y+h/2} {x} {y+h/2}C{x-w*.24} {y+h/2} {x-w*.46} {y+h*.36} {x-w/2} {y-h*.18}Z'
    px, py = x + look[0] * w * .17, y + look[1] * h * .14 + 3
    rx, ry = w * (.36 - .04 * k), h * (.44 - .05 * k)
    inner = rect(x - w, y - h, 2 * w, 2 * h, '#fffdfb') + rect(x - w, top - 8, 2 * w, h * .24, '#c9c3e6')
    inner += path(ell(px, py, rx, ry), grad(iris), iris[0][1], 5)
    inner += path(ell(px, py - ry * .12, rx * .46, ry * .46), '#120c24')
    inner += line(f'M{px-rx*.66} {py+ry*.42}Q{px} {py+ry*.92} {px+rx*.66} {py+ry*.42}', '#ffffff', 5, 'opacity=".55"')
    inner += path(ell(px - rx * .36, py - ry * .42, rx * .34, ry * .24), '#fff')
    inner += path(ell(px + rx * .42, py + ry * .3, rx * .17, ry * .13), '#fff') + sparkle(px + rx * .3, py - ry * .5, rx * .26)
    cut = top - 10 + lid * h * .95
    if lid > 0:
        inner += path(f'M{x-w} {y-h}H{x+w}V{cut}Q{x} {cut+12} {x-w} {cut}Z', SKIN)
    o = clipped(e, inner)
    if not on('eyes'):
        inner = rect(x - w, y - h, 2 * w, 2 * h, '#fffdfb') + path(ell(px, py, rx, ry), iris[1][1])
        if lid > 0: inner += path(f'M{x-w} {y-h}H{x+w}V{cut}Q{x} {cut+12} {x-w} {cut}Z', SKIN)
        o = clipped(e, inner) if on('flat') else path(e, '#fff', SKIN_L, 4)
    if lid > .02:
        o += line(f'M{x-w/2-3} {cut}Q{x} {cut+10} {x+w/2+3} {cut-2}', HAIR_L, 10)
    else:
        o += path(f'M{x-w/2-6} {y-h*.12}C{x-w*.42} {top-16} {x+w*.4} {top-18} {x+w/2+8} {y-h*.2}L{x+w/2+2} {y-h*.08}C{x+w*.36} {top+5} {x-w*.36} {top+7} {x-w/2} {y-h*.1}Z', HAIR_L)
        o += line(f'M{x+sd*w*.5} {y-h*.22}l{sd*14} -12', HAIR_L, 5)
    o += line(f'M{x-w*.26} {y+h/2+3}Q{x} {y+h/2+9} {x+w*.26} {y+h/2+3}', SKIN_L, 4)
    return o


def person(s):
    k = s['shock']; b = s['bob']
    o = []
    back = 'M-188 -40C-230 -190 -130 -278 10 -272C150 -272 226 -170 190 -20L214 70L170 42L168 138L134 60L-130 70L-172 146L-170 56L-216 82Z'
    body = f'M272 {840+b}C190 {866+b} 134 {884+b} 120 {940+b}C100 1010 98 1140 96 1240H548C544 1120 540 1010 520 {940+b}C500 {884+b} 450 {866+b} 376 {840+b}Z'
    shade = (path(f'M90 880H190C150 990 190 1120 170 1260H90Z', BLUE_S) + path(f'M270 {890+b}Q322 {930+b} 380 {890+b}L392 {920+b}Q322 {978+b} 256 {920+b}Z', BLUE_S)
             + line(f'M196 {960+b}q26 90 6 190M462 {970+b}q-20 80 2 170', BLUE_S, 12))
    o.append(cel(body, BLUE, shade, BLUE_L))
    neck = f'M288 756H360L366 {860+b}Q324 {884+b} 282 {860+b}Z'
    o.append(cel(neck, SKIN, path('M270 750H380V830Q330 850 270 810Z', SKIN_S), SKIN_L, 3.5))
    # shirt collar
    for sd in (-1, 1):
        o.append(cel(f'M{324+sd*48} {836+b}L{324+sd*6} {892+b}L{324+sd*46} {914+b}L{324+sd*78} {850+b}Z', '#fff8f2', '', BLUE_L, 3.5))
    sway = s.get('sway', 0)
    h = [g(cel(back, HAIR, path('M-230 20H230V160H-230Z', HAIR_S), HAIR_L), f'translate(0 -250) skewX({sway*3.4:.2f}) translate(0 250)')]
    tx, ty = 20 * s['hturn'], 16 * (s['hdown'] - .55)
    for sd in (-1, 1):
        h.append(cel(f'M{sd*142} -20C{sd*190} -34 {sd*186} 46 {sd*138} 56Z', SKIN, path(ell(sd * 156, 16, 12, 24), SKIN_S), SKIN_L, 3.5))
    face = 'M-148 -80C-140 -180 140 -180 148 -80C154 -10 146 50 120 96C90 140 34 180 0 184C-34 180 -90 140 -120 96C-146 50 -154 -10 -148 -80Z'
    h.append(cel(face, SKIN, path('M-170 -190H170V-82L110 -58L60 -96L10 -46L-30 -90L-90 -52L-170 -76Z', SKIN_S) + path('M-170 -60C-100 40 -110 110 -40 200H-180Z', SKIN_S), SKIN_L, 3.5))
    f = []
    up = 24 * k
    iris = [(0, '#17245a', 1), (.5, '#2f66c8', 1), (1, '#8ce4ff', 1)]
    for sd in (-1, 1):
        x = sd * 66
        if on('shade'): f.append(path(ell(sd * 98, 74, 38, 17), '#ff7f86', extra='opacity=".45" ' + blur(5)))
        if on('shade'): f.append(line(f'M{sd*84} 68l{-12} 18M{sd*104} 68l{-12} 18M{sd*124} 68l{-12} 18', '#d9636d', 3.5))
        f.append(bigeye(x, 10, 88 + 4 * k, 104 + 12 * k, (s['lx'], s['ly']), .12 * (1 - k), iris, k, sd))
        f.append(line(f'M{sd*112} {-66-up}Q{sd*70} {-88-up*1.6} {sd*26} {-68-up*.5}', HAIR_S, 9))
    f.append(line('M-2 66l-7 16l10 2', SKIN_L, 4))
    if k < .2:
        f.append(line('M-22 124Q0 132 22 124', SKIN_L, 5))
    else:
        rx, ry = 14 + 10 * k, 8 + 26 * k
        d = ell(0, 128, rx, ry)
        f.append(path(d, '#7c2438') + clipped(d, path(ell(2, 128 + ry, rx, ry * .6), '#ee7b80')) + path(d, 'none', SKIN_L, 4))
    h.append(g(''.join(f), f'translate({tx:.1f} {ty:.1f})'))
    fr = ('M-180 20C-214 -150 -140 -262 0 -258C150 -264 212 -140 176 20L150 -30L146 40L118 -70L100 -20L84 -104L48 -40L48 -108L0 -52L-8 -116'
          'L-52 -46L-50 -108L-96 -30L-104 -92L-132 -16L-150 -56L-156 40Z')
    i0 = len(h)
    h.append(cel(fr, HAIR, path('M-230 -20L-100 -80L0 -96L100 -70L230 -10V60H-230Z', HAIR_S), HAIR_L))
    if on('shade'): h.append(path('M-134 -158L-96 -186L-92 -164L-52 -204L-40 -176L10 -214L18 -182L70 -204L74 -178L124 -176L140 -146L108 -156L90 -140L62 -164L34 -140L6 -170L-26 -138L-44 -164L-78 -130L-86 -156Z', HAIR_H))
    h.append(line('M-4 -256Q-20 -312 34 -318M10 -254Q40 -290 76 -280', HAIR, 10))
    if on('sun'): h.append(line('M-178 20C-214 -150 -140 -262 0 -258', '#ffd9b0', 5, 'opacity=".9"'))
    h[i0:] = [g(''.join(h[i0:]), f'translate(0 -250) skewX({sway*2.4:.2f}) translate(0 250)')]
    o.append(g(''.join(h), f'translate({324+10*s["hturn"]:.1f} {658+b*.5-16*k:.1f}) rotate({2*k+5*s["hturn"]:.2f} 0 170) scale(.98)'))
    return ''.join(o)


def laptop():
    lid = 'M70 988Q68 966 90 966H434Q456 966 458 988L482 1224H98Z'
    o = cel(lid, grad([(0, '#eef2ff', 1), (1, '#9ba3c8', 1)]), path('M330 950H400L300 1240H230Z', '#fff', extra='opacity=".45"'), '#565c86', 4)
    o += path(ell(274, 1092, 24, 24), '#fff') + (line('M88 972H438', '#fff', 5) if on('shade') else '')
    o += cel('M80 1218H512L506 1240H88Z', '#8088b0', '', '#454a70', 3.5)
    return o


def desk():
    o = []
    for x in (70, EDGE - 100):
        o.append(cel(f'M{x} 1310h40l-6 470h-28Z', '#9c5e4e', rect(x + 22, 1300, 30, 500, '#6f3c45'), '#4f2838', 3.5))
    top = f'M-40 {DESK_Y}H{EDGE}V{DESK_Y+34}H-40Z'
    o.append(cel(top, '#f0b184', rect(-40, DESK_Y + 20, 940, 20, '#dd9570'), '#7c3f3e', 3.5))
    front = f'M-40 {DESK_Y+34}H{EDGE-14}V{DESK_Y+96}H-40Z'
    o.append(cel(front, '#bd7457', rect(-40, DESK_Y + 34, 940, 16, '#8f4f4c'), '#6a323c', 3.5))
    if on('shade'): o.append(line(f'M-40 {DESK_Y+3}H{EDGE-3}', '#fff0d6', 5))
    o.append(line('M60 1254q90 8 190 0M640 1258h150M380 1306q70 8 160 -2', '#a8604e', 3))
    return ''.join(o)


def cat(s):
    o = []
    tail = 'M524 1200C420 1250 356 1170 398 1110C426 1070 480 1080 470 1040'
    o.append(line(tail, CAT_L, 56) + line(tail, CAT, 48) + line('M404 1150l36 -8M408 1106l30 26', CAT_S, 14) + line('M440 1098l44 -8M450 1066l38 8', CAT_S, 13))
    body = 'M504 1238C470 1180 500 1060 560 1000L540 990L586 984C640 968 700 990 716 1040L740 1048L724 1062C756 1120 760 1190 744 1238Z'
    shade = path('M490 980H556C522 1060 540 1180 566 1250H480Z', CAT_S)
    marks = (path('M580 990Q640 1040 700 990V1010Q660 1080 680 1140L660 1124L654 1180L636 1136L610 1176L608 1112L586 1130Q600 1060 580 1010Z', CREAM)
             + line('M738 1090l-40 14M750 1132l-44 8M750 1176l-40 0', CAT_S, 13))
    o.append(cel(body, CAT, shade, CAT_L, marks=marks))
    o.append(cel(ell(540, 1220, 50, 22), CAT_S, '', CAT_L, 3.5))
    leg = 'M596 1100Q590 1180 600 1216C584 1224 588 1240 624 1240C660 1240 662 1222 648 1216L658 1100Z'
    o.append(cel(leg, CAT, rect(590, 1200, 80, 50, CREAM), CAT_L, 4) + line('M612 1226v12M636 1226v12', CAT_L, 3.5))
    h = []
    for sd in (-1, 1):
        h.append(cel(f'M{sd*126} -34Q{sd*138} -120 {sd*126} -178Q{sd*70} -148 {sd*30} -92Z', CAT, '', CAT_L))
        h.append(path(f'M{sd*110} -66Q{sd*118} -112 {sd*114} -148Q{sd*82} -128 {sd*58} -96Z', '#ff9a9a'))
        h.append(line(f'M{sd*96} -84q{sd*-4} -22 {sd*14} -40M{sd*84} -82q{sd*-2} -18 {sd*6} -28', CREAM, 6))
    head = 'M0 -108C78 -112 126 -66 130 -6L160 20L138 24L152 50L124 50C104 92 58 106 0 106C-58 106 -104 92 -124 50L-152 50L-138 24L-160 20L-130 -6C-126 -66 -78 -112 0 -108Z'
    shade = path('M-60 -130C-130 -40 -110 60 -50 130H-190V-130Z', CAT_S)
    marks = (line('M0 -106v40M-36 -100l8 34M36 -100l-8 34', CAT_S, 14)
             + path('M-96 40C-60 20 -30 30 0 10C30 30 60 20 96 40C80 90 40 112 0 112C-40 112 -80 90 -96 40Z', CREAM))
    h.append(cel(head, CAT, shade, CAT_L, marks=marks))
    if on('shade'): h.append(line('M-70 -92Q-20 -114 40 -104', '#ffe2a8', 7))
    f = []
    lid, m = s['lid'], s['pleased']
    iris = [(0, '#7a3a06', 1), (.5, '#f3a312', 1), (1, '#fff08a', 1)]
    for sd in (-1, 1):
        x = sd * 55
        if on('shade'): f.append(path(ell(sd * 90, 40, 24 + 10 * s.get('joy', 0), 12 + 4 * s.get('joy', 0)), '#ff6f7c', extra=f'opacity="{min(1, .25+.5*m+.3*s.get("joy", 0)):.2f}" ' + blur(4)))
        if lid > .93:
            f.append(line(f'M{x-38} -4Q{x} {-56} {x+38} -4', HAIR_L, 13))
            continue
        e = ell(x, -12, 35, 37)
        cut = -50 + 70 * lid
        px = x + 8 * s['turn']
        inner = path(e, grad(iris)) + path(ell(px, -8, 13, 26), '#241022') + path(ell(px - 12, -22, 10, 10), '#fff') + path(ell(px + 11, 6, 5, 5), '#fff') + sparkle(px + 14, -24, 10)
        if not on('eyes'): inner = path(e, '#ffd766') + path(ell(px, -8, 13, 26), '#241022')
        inner += path(f'M{x-50} -70H{x+50}V{cut}Q{x} {cut+10} {x-50} {cut}Z', CAT)
        f.append(clipped(e, inner) + path(e, 'none', CAT_L, 4) + line(f'M{x-36} {cut+1}Q{x} {cut+11} {x+36} {cut+1}', HAIR_L, 8))
    f.append(path('M-12 26Q0 20 12 26L0 40Z', '#f06a7d'))
    f.append(line(f'M0 40v10M{-30-8*m} {56-12*m}Q{-18} {72+6*m} 0 50Q18 {72+6*m} {30+8*m} {56-12*m}', CAT_L, 4.5))
    f.append(line('M-92 32q-40 -12 -84 -8M-92 48q-40 2 -80 20M92 32q40 -12 84 -8M92 48q40 2 80 20', '#fffaf0', 3.5))
    if s.get('joy', 0) > .5:
        f.append(path(f'M-20 54Q0 60 20 54Q14 82 0 82Q-14 82 -20 54Z', '#b0455c', CAT_L, 4))
    h.append(g(''.join(f), f'translate({14*s["turn"]:.1f} 0)'))
    o.append(g(''.join(h), f'translate({622+6*s["turn"]:.1f} {884-14*s.get("nod", 0):.1f}) rotate({5*s["turn"]+1-11*s.get("tilt", 0):.2f} 0 90)'))
    return ''.join(o)


def paw(s):
    px, py = s['px'], s['py']
    sx, sy = 676 + CAT_DX, 1070
    mx, my = (sx + px) / 2, (sy + py) / 2 + 30
    d = f'M{sx} {sy}Q{mx:.0f} {my:.0f} {px-6:.0f} {py:.0f}'
    o = line(d, CAT_L, 66) + path(ell(px, py, 40, 33), CAT, CAT_L, 4) + line(d, CAT, 58) + line(f'M{sx} {sy+18}Q{mx:.0f} {my+18:.0f} {px-24:.0f} {py+18:.0f}', CAT_S, 16)
    o += path(ell(px + 8, py + 2, 30, 27), CREAM) + line(f'M{px+18} {py-10}l20 2M{px+18} {py+10}l20 0', CAT_L, 4)
    return o


def cup(s):
    body = 'M-70 -82H70L60 66Q54 86 0 88Q-54 86 -60 66Z'
    o = [line('M62 -42C134 -52 132 50 54 40', TEAL_L, 32) + line('M62 -42C134 -52 132 50 54 40', TEAL, 23),
         cel(body, TEAL, path('M-90 -100H-26C-46 -20 -36 40 -28 100H-90Z', TEAL_S) + path('M30 -100H46L40 100H24Z', '#c8fffa'), TEAL_L),
         cel(ell(0, -82, 70, 19), '#e6fbf7', '', TEAL_L), path(ell(0, -81, 56, 12), '#5a2d1c'), sparkle(40, -60, 30) if on('dust') else '']
    return g(''.join(o), f'translate({s["cx"]:.1f} {s["cy"]:.1f}) rotate({s["cr"]:.1f})')


def coffee(s):
    u = s['spill']
    if u is None: return ''
    o = []
    d = splash(s, loose=True)
    amber = grad([(0, '#e79a48', 1), (.5, '#8a4320', 1), (1, '#4a1f16', 1)])
    if d:
        o.append(path(d, amber) + (clipped(d, line(f'M{s["cx"]+10:.0f} {s["cy"]-112:.0f}q-80 -40 -64 -112', '#ffd08a', 14)) if on('shade') else '') + path(d, 'none', '#3c1712', 3.5))
    for i, (x, y, sz, a) in enumerate(drops(s)):
        r = sz * 1.1
        o.append(g(path(f'M0 {-r*1.7}C{r*.6} {-r*.6} {r} {-r*.1} {r} {r*.3}A{r} {r} 0 0 1 {-r} {r*.3}C{-r} {-r*.1} {-r*.6} {-r*.6} 0 {-r*1.7}Z', amber, '#3c1712', 3)
                   + (path(ell(-r * .35, r * .25, r * .22, r * .34), '#fff2d0') if on('shade') else ''), f'translate({x:.0f} {y:.0f}) rotate({a:.0f})'))
        if i % 2 == 0 and on('dust'): o.append(sparkle(x + sz * 1.7, y - sz * 1.3, sz * 1.7, '#fffdf0'))
    return ''.join(o)


def light(t, s):
    """bloom, sun rays and dust in the light"""
    o = []
    if on('sun'): o += [path(ell(900, 180, 330, 330), radial([(0, '#fffbe8', .95), (.25, '#ffe9b0', .5), (1, '#ffd890', 0)]), extra='style="mix-blend-mode:screen"')]
    rays = 'M880 170L300 1500L420 1540Z M900 180L620 1600L700 1610Z M870 160L40 1150L90 1240Z'
    if on('sun'): o.append(path(rays, '#fff0c0', extra='opacity=".13" style="mix-blend-mode:screen" ' + blur(16)))
    if on('sun'): o.append(g(path('M505 140H1065V900H505Z', 'none', '#fff6dc', 34), '', 'opacity=".5" style="mix-blend-mode:screen" ' + blur(22)))
    for x, y, r, col in ((790, 330, 46, '#9fd8ff'), (700, 460, 22, '#ffd0a0'), (620, 590, 70, '#c8a8ff')):
        if on('sun'): o.append(path(ell(x, y, r, r), col, extra='opacity=".18" style="mix-blend-mode:screen"'))
    if on('dust'):
        r = random.Random(4)
        for i in range(34):
            x = r.uniform(40, 1040); y = r.uniform(120, 1500); k = r.uniform(3, 9)
            x += 14 * math.sin(t * 1.3 + i); y -= t * r.uniform(8, 26)
            o.append(path(ell(x, y, k, k), '#fff6d8', extra=f'opacity="{r.uniform(.35,.9):.2f}" ' + (blur(3) if i % 3 == 0 else '')))
    if on('sun'):
        o.append(sparkle(952, 196, 74 + 8 * math.sin(t * 4), '#fff', .9))
        o.append(rect(0, 0, 1080, 1920, radial([(0, '#2a1650', 0), (.62, '#2a1650', 0), (1, '#2a1650', .42)], r=.75)))
    a = story.keys(t, (3.15, 0), (3.35, 1), (3.75, 1), (3.97, .4))
    if a > 0:
        o.append(sparkle(790, 800, 52 * a, '#fffbe0') + sparkle(452, 822, 30 * a, '#fffbe0'))
    return ''.join(o)


def pose(t):
    s = state(t)
    s['sway'] = math.sin(t * math.pi * 1.5 - 1.2) + .35 * math.sin(t * math.pi * 4)
    s['sway'] += 1.4 * math.sin(max(0, t - 2.2) * 14) * math.exp(-max(0, t - 2.2) * 3)
    if not on('move'): s['sway'] = 0
    s['joy'] = s['nod'] = s['tilt'] = 0
    if t > 3.0:                   # one slow blink into a long happy face, head up and tipped
        s['lid'] = story.keys(t, (3.0, .48), (3.14, 1), (3.62, 1), (3.76, .5))
        s['joy'] = story.keys(t, (3.08, 0), (3.22, 1))
        s['tilt'] = story.keys(t, (3.05, 0), (3.35, 1))
        s['nod'] = story.keys(t, (3.05, 0), (3.3, 1), (3.7, .5))
    return s


def figures(s):
    return person(s) + laptop() + g(cat(s), f'translate({CAT_DX} 0)') + paw(s) + cup(s) + coffee(s)


def picture(t):
    reset()
    s = pose(t)
    figs = figures(s)
    paper = rect(0, 0, 1080, 1920, '#f3e6e0')
    if STEP == 1:
        return svg(paper + outline(desk() + figs, '#fffaf5', '#a8607a', 5, keep=True))
    back = room(t if on('move') else 0) if on('room') else paper
    contact = ''
    if on('shade'):
        contact = path(ell(300, DESK_Y + 6, 250, 11), '#7a3a4a', extra='opacity=".4"') + path(ell(600, DESK_Y + 6, 165, 11), '#7a3a4a', extra='opacity=".4"')
    return svg(back + desk() + contact + figs + light(t, s))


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
