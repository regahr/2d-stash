"""Clean manga line cartoon: thin neat lines, long natural bodies, small faces, white skin, sharp hair, light tone, a floor in perspective.
python3 draw.py --t 2.3 --out still.png [--step 1..4]  |  python3 draw.py --all frames --from 0 --to 40"""
import math, random, sys
from kit import *
import story
from story import state, drops, DESK_Y, EDGE, CAT_DX

story.EASE = 'smooth'
STEP = 4        # 1 perspective guides and pencil, 2 ink lines, 3 white skin, black hair and flat colour, 4 floor, tone and manga effects
INK = '#1C1B22'
W = 3.6
SKIN, HAIR, BLUE, BLUE_SH = '#FFFFFF', '#2B2A3A', '#566A9E', '#3F5080'
CAT, CAT_DK, TEAL, TEAL_SH, COFFEE = '#F6B36A', '#D9853C', '#6FB7B4', '#4C9391', '#6E4636'
TONE, PENCIL = '#D8DAE0', '#8FA9D6'


def P(d, fill, w=W):
    if STEP == 1: return path(d, 'none', 2.4, PENCIL)
    if STEP == 2: return path(d, '#FFFFFF', w, INK)
    return path(d, fill, w, INK)


def F(d, fill, extra=''):
    if STEP == 1: return ''
    if STEP == 2 and fill != INK: return ''
    return path(d, fill, extra=extra)


def L(d, w=W, col=INK, extra=''):
    if STEP == 1: return path(d, 'none', 2, PENCIL)
    if STEP == 2 and col != INK: return ''
    return path(d, 'none', w, col, extra)


def room():
    o = [path('M0 0H1080V1920H0Z', '#FFFFFF')]
    vx, vy = 540, 640
    hz = 1330
    floor = ''.join(f'M{vx + (x - vx) * (hz - vy) / (1920 - vy):.0f} {hz}L{x} 1920' for x in range(-900, 2000, 170))
    y, gap = hz, 26
    while y < 1920:
        floor += f'M0 {y:.0f}H1080'; y += gap; gap *= 1.3
    if STEP == 1:
        return o[0] + path(floor + ''.join(f'M{vx} {vy}L{x} 1920' for x in (0, 270, 810, 1080)) + 'M0 640H1080M540 0V1920', 'none', 1.8, PENCIL)
    if STEP >= 4:
        o.append(path(f'M0 {hz}H1080V1920H0Z', '#E9E6E4') + path(floor, 'none', 2.6, '#8C8790') + path(f'M0 {hz-4}H1080V{hz+190}H0Z', 'url(#fade)'))
        o.append(path('M0 0H1080V560H0Z', 'url(#wash)'))
    # window: thin lines, slim blind
    o.append(P('M668 250H986V668H668Z', '#FFFFFF') + P('M688 270H966V648H688Z', '#E3EEF6'))
    o.append(L('M827 270V648M688 452H966', W) + L('M656 668H1000V686H656Z', W))
    o.append(L('M688 300H966M688 324H966M688 348H966', 2) + L('M930 348V520', 2) + L(ell(930, 530, 7), 2))
    o.append(F('M700 640L790 470H816L726 640Z', '#FFFFFF', 'opacity=".75"'))
    # shelf and a trailing plant
    o.append(P('M40 318H330V334H40Z', '#FFFFFF') + P('M70 318V232H98V318ZM102 318V246H124V318ZM128 318L150 236L172 242L152 318Z', TONE))
    o.append(P('M240 318L232 270H296L288 318Z', TONE))
    o.append(''.join(P(f'M{x} {y}q{-20*s} -6 {-28*s} 14q{18*s} 12 {28*s} -14z', '#C9D6C6', 2.6) for x, y, s in ((250, 290, 1), (282, 268, -1), (262, 350, 1), (300, 372, -1), (270, 410, 1))))
    o.append(L('M264 270q-20 60 6 150', 2.4))
    return ''.join(o)


def person(s):
    b, k = s['bob'], s['shock']
    o = []
    # long neck, narrow sloping shoulders, long torso
    o.append(P(f'M300 {730+b}L298 {816+b}Q324 {846+b} 354 {816+b}L352 {730+b}Z', SKIN))
    if STEP >= 4: o.append(path(f'M300 {752+b}Q326 {786+b} 352 {762+b}L353 {796+b}Q326 {816+b} 299 {796+b}Z', TONE))
    torso = (f'M298 {806+b}C262 {826+b} 206 {826+b} 182 {862+b}C158 {904+b} 156 980 162 1060L150 1250H512L492 1060C498 980 496 {904+b} 472 {862+b}'
             f'C448 {826+b} 390 {826+b} 354 {806+b}Q326 {842+b} 298 {806+b}Z')
    o.append(P(torso, BLUE))
    if STEP >= 4: o.append(inside(torso, path('M140 780H214Q190 900 222 1000Q196 1120 204 1260H120Z', BLUE_SH)))
    o.append(P(f'M298 {806+b}L326 {846+b}L292 {868+b}L270 {820+b}Z', '#FFFFFF') + P(f'M354 {806+b}L326 {846+b}L362 {868+b}L384 {820+b}Z', '#FFFFFF'))
    o.append(L(f'M326 {846+b}V1000M200 {884+b}Q214 940 196 1010M452 {884+b}Q438 948 458 1014M214 {950+b}q14 18 34 20M436 {944+b}q-12 20 -30 22', 2.8))
    tx, ty = 14 * s['hturn'], 14 * (s['hdown'] - .5)
    ears = ''
    for sd in (-1, 1):
        x = sd * 90 - 6 * s['hturn']
        ears += P(f'M{x-sd*8} -6Q{x+sd*24} -20 {x+sd*18} 18Q{x+sd*10} 42 {x-sd*8} 32Z', SKIN) + L(f'M{x+sd*2} 0q{sd*12} 4 {sd*2} 24', 2)
    face = 'M-90 -40C-90 -130 90 -130 90 -40L86 24C78 70 44 98 14 118Q0 126 -14 118C-44 98 -78 70 -86 24Z'
    f = []
    ey = 6
    for sd in (-1, 1):
        x = sd * 40
        if k < .2:
            px, py = x + s['lx'] * 11, ey + 5 + s['ly'] * 4
            f.append(F(ell(px, py, 8, 11), INK) + F(ell(px + 3, py - 4, 2.6), '#FFFFFF'))
            f.append(L(f'M{x-23} {ey-2}Q{x} {ey-11} {x+23} {ey-4}', 8) + L(f'M{x-12} {ey+22}H{x+12}', 2))
        else:
            rx, ry = 22 + 11 * k, 14 + 27 * k
            d = ell(x + sd * 4 * k, ey + 4, rx, ry)
            f.append(F(d, '#FFFFFF') + L(d, 3) + F(ell(x + sd * 4 * k + s['lx'] * (rx - 11), ey + 4 + s['ly'] * (ry - 13), 11 - 3 * k, 15 - 6 * k), INK))
            f.append(F(ell(x + sd * 4 * k + s['lx'] * (rx - 11) + 3, ey + s['ly'] * (ry - 13), 2.5), '#FFFFFF'))
            f.append(L(f'M{x+sd*4*k-rx-3} {ey-ry*.55:.0f}Q{x+sd*4*k} {ey+4-ry-12:.0f} {x+sd*4*k+rx+3} {ey-ry*.55:.0f}', 8))
    up = 34 * k
    f.append(L(f'M-66 {-32-up*.7}L-20 {-30-up}M20 {-30-up}L66 {-32-up*.7}', 5))
    f.append(L('M6 34L12 52L2 55', 2.8))
    if k < .2: f.append(L('M-13 84H13', 3.4))
    else:
        d = f'M{-8-10*k} {82}Q0 {74} {8+10*k} 82Q{14+8*k} {92+34*k} 0 {94+32*k}Q{-14-8*k} {92+34*k} {-8-10*k} 82Z'
        f.append(F(d, '#4C1F2C') + L(d, 3))
    if STEP >= 4:
        f.append(''.join(L(f'M{x} 46l-9 17', 1.8) for x in (-60, -48, -36, 40, 52, 64)))
        if k > .5: f.append(''.join(L(f'M{x} -70V{-70+h}', 2, '#55546A') for x, h in ((-62, 22), (-50, 30), (-38, 18), (-26, 26))))
    # sharp hair: long pointed locks
    hair = ('M-104 38L-98 -2L-122 14C-126 -60 -116 -108 -92 -132L-128 -128C-92 -172 -48 -184 -14 -174L-6 -208L18 -176C52 -192 92 -176 106 -144'
            'L134 -150L112 -112C128 -80 126 -30 110 4L126 30L96 20L100 52L80 -4L72 -52L52 -18L48 -78L14 -36L10 -84L-30 -30L-32 -78L-62 -38L-66 -70L-84 -30Z')
    top = P(hair, HAIR, 3)
    if STEP >= 3: top += path('M-78 -132L-50 -152L-44 -136L-18 -160L-8 -142L22 -158L28 -142L60 -152L56 -138L84 -132L52 -130L24 -124L18 -138L-10 -122L-20 -138L-46 -120L-52 -134Z', '#A9ADC8')
    h = ears + P(face, SKIN) + G(''.join(f), f'translate({tx:.1f} {ty:.1f})') + top
    o.append(G(h, f'translate({326 + 14 * s["hturn"]:.1f} {648 + b * .5 - 18 * k:.1f}) rotate({2 * k + 10 * s["hturn"] + b * .15:.2f} 0 130) scale(1.14)'))
    return ''.join(o)


def laptop():
    lid = 'M96 1002H430L456 1222H122Z'
    o = [P(lid, '#E4E6EC'), P('M110 1220H476L470 1236H116Z', '#FFFFFF'), F(ell(276, 1110, 20), '#FFFFFF'), L(ell(276, 1110, 20), 2.4)]
    if STEP >= 4: o.append(path('M128 1020H200L150 1200H146Z', '#FFFFFF', extra='opacity=".8"'))
    return ''.join(o)


def desk():
    o = []
    for x, y in ((74, 1790), (130, 1690), (EDGE - 34, 1790), (EDGE - 100, 1690)):
        o.append(P(f'M{x-9} {DESK_Y+44}H{x+9}L{x+5} {y}H{x-5}Z', TONE))
    o.append(P(f'M-20 {DESK_Y}H{EDGE}V{DESK_Y+20}H-20Z', '#FFFFFF') + P(f'M-20 {DESK_Y+20}H{EDGE}L{EDGE-10} {DESK_Y+46}H-20Z', '#C7CAD4'))
    return ''.join(o)


def cat(s):
    o = []
    tail = 'M588 1210C520 1236 452 1232 430 1188C404 1136 452 1096 424 1052C412 1036 392 1040 386 1052'
    if STEP >= 3: o.append(path(tail, 'none', 26, INK) + path(tail, 'none', 19, CAT) + path('M392 1048C404 1040 416 1042 424 1052', 'none', 19, '#FFFFFF'))
    else: o.append(L(tail, 3))
    # long slim body: long neck, deep chest, narrow waist, a folded haunch
    body = 'M600 920C596 980 566 1020 548 1072C520 1130 510 1196 548 1228Q566 1240 600 1238H662C686 1200 700 1150 700 1100C702 1040 668 990 660 920Z'
    o.append(P(body, CAT))
    o.append(F('M612 940C610 990 586 1036 602 1084L618 1064L626 1096L640 1060L652 1078C678 1030 652 990 648 940Z', '#FFFFFF'))
    o.append(L('M536 1160C560 1112 616 1120 624 1168Q628 1204 596 1232', 2.8))
    o.append(P('M570 1224Q600 1214 624 1228Q628 1242 610 1242H574Q560 1236 570 1224Z', '#FFFFFF') + L('M590 1230v12M606 1230v12', 2))
    o.append(P('M630 1096C634 1140 630 1190 628 1222Q620 1244 644 1242Q668 1242 660 1224C660 1190 668 1140 684 1088', CAT)
             + F('M629 1216Q621 1243 644 1241Q667 1241 660 1220Q644 1208 629 1216Z', '#FFFFFF') + L('M638 1230v10M650 1230v10', 2))
    o.append(L('M548 1090l30 8M536 1120l34 6M690 1060l-28 10', 6, CAT_DK))
    turn = s['turn']
    ears = ''
    for sd in (-1, 1):
        ex = sd * (60 - sd * turn * 7)
        ears += P(f'M{ex-32} -44L{ex+sd*32} -148L{ex+32} -44Z', CAT) + F(f'M{ex-12} -58L{ex+sd*22} -118L{ex+16} -56Z', '#FFFFFF') + L(f'M{ex+sd*32} -148l{sd*6} -18M{ex+sd*30} -144l{sd*16} -8', 2.4)
    head = 'M0 -80C52 -80 86 -46 88 -4L118 16L94 20L112 40L84 42C62 70 30 86 0 86C-30 86 -62 70 -84 42L-112 40L-94 20L-118 16L-88 -4C-86 -46 -52 -80 0 -80Z'
    f = [F('M-20 -76L-10 -44L-4 -76ZM6 -76L12 -40L20 -76Z', CAT_DK), F('M0 8Q-10 34 -44 48Q-30 80 0 82Q30 80 44 48Q10 34 0 8Z', '#FFFFFF')]
    lid = s['lid']
    for sd in (-1, 1):
        x = sd * 40
        if lid > .93:
            f.append(L(f'M{x-32} 0Q{x} {-30} {x+32} 0', 8))
        else:
            d = f'M{x-33} {-6+sd*3}Q{x} {-48} {x+33} {-6-sd*3}Q{x} {32} {x-33} {-6+sd*3}Z'
            cut = -32 + 50 * lid
            f.append(F(d, '#FFF3A8') + ('' if STEP < 3 else inside(d, path(ell(x + 15 * turn, -4, 8, 22), INK) + path(ell(x + 15 * turn + 4, -10, 4), '#FFFFFF')
                                                                    + path(f'M{x-50} -60H{x+50}V{cut}H{x-50}Z', CAT))) + L(d, 2.6) + L(f'M{x-36} {cut}H{x+36}', 7))
    m = s['pleased']
    f.append(F('M-7 28H7L0 36Z', INK))
    f.append(L(f'M0 36v8M0 44q-10 {9+5*m:.0f} {-22-10*m:.0f} {1-13*m:.0f}M0 44q10 {9+5*m:.0f} {22+10*m:.0f} {1-13*m:.0f}', 3))
    f.append(L('M-58 34L-150 20M-58 46L-146 56M58 34L150 20M58 46L146 56', 1.8))
    if STEP >= 4: f.append(''.join(L(f'M{x} 26l-6 12', 2.4, '#E5586A', f'opacity="{m:.2f}"') for x in (-70, -59, -48, 54, 65, 76)))
    o.append(G(ears + P(head, CAT) + G(''.join(f), f'translate({26 * turn:.1f} 0)'), f'translate({626 + 18 * turn:.1f} 882) rotate({13 * turn:.2f} 0 60) scale(1.08)'))
    return ''.join(o)


def paw(s):
    px, py = s['px'], s['py']
    fill, line, th = leg((652, 1062), (px - 6, py), 34, 24, 26, thin=.62)
    if STEP == 1: return path(line, 'none', 2.4, PENCIL)
    o = path(fill, CAT if STEP >= 3 else '#FFFFFF') + path(line, 'none', W, INK)
    o += G((F('M-6 -23Q28 -22 26 0Q28 22 -6 23Z', '#FFFFFF') if STEP >= 3 else '') + path('M6 -8h19M6 8h19', 'none', 2.2, INK), f'translate({px-6:.0f} {py:.0f}) rotate({math.degrees(th):.0f})')
    return o


def cup(s):
    body = 'M-70 -82H70L56 70Q54 84 38 84H-38Q-54 84 -56 70Z'
    handle = 'M62 -48C132 -58 130 42 52 40'
    o = [(path(handle, 'none', 24, INK) + path(handle, 'none', 17, TEAL if STEP >= 3 else '#FFFFFF')) if STEP > 1 else L(handle),
         P(body, TEAL)]
    if STEP >= 4: o.append(inside(body, path('M-80 -90H-34L-30 90H-80Z', TEAL_SH) + path('M28 -60H40L32 60H24Z', '#FFFFFF')) + path(body, 'none', W, INK))
    o.append(P(ell(0, -82, 70, 17), '#FFFFFF') + F(ell(0, -82, 57, 11), COFFEE))
    return G(''.join(o), f'translate({s["cx"]:.1f} {s["cy"]:.1f}) rotate({s["cr"]:.1f})')


def coffee(s):
    if s['spill'] is None: return ''
    o = []
    d, end = stream(s, jag=6, wide=21)
    if d:
        o.append(P(d, COFFEE, 3) + P(ell(end[0], end[1], end[2] * .8), COFFEE, 3))
        o.append(L(f'M{s["cx"]+58:.0f} {s["cy"]-66:.0f}q34 -62 -22 -112', 4, '#FFFFFF'))
    for x, y, sz, a in drops(s):
        o.append(G(P(drop_d(x, y, sz * .9), COFFEE, 2.6) + F(ell(-sz * .3, sz * .2, sz * .14, sz * .35), '#FFFFFF') + L(f'M0 {-sz*2.3}V{-sz*4.6}', 2),
                   f'translate({x:.0f} {y:.0f}) rotate({a:.0f})'))
    return ''.join(o)


def effects(s, t):
    """the surprise: speed lines from the edges towards the cup, and short lines off the head"""
    if STEP < 4: return ''
    m = s['mark'] if t < 2.7 else max(0, 1 - (t - 2.7) / .2)
    if t < 2.19 or m <= 0: return ''
    r = random.Random(int(t * 15)); cx, cy = 560, 900; o = []
    for i in range(96):
        a = i / 96 * 2 * math.pi + r.uniform(-.025, .025)
        r0 = r.uniform(410, 620) + (1 - m) * 300; w = r.uniform(.005, .016)
        o.append(f'M{cx + r0*math.cos(a):.0f} {cy + r0*1.35*math.sin(a):.0f}L{cx + 1500*math.cos(a-w):.0f} {cy + 2000*math.sin(a-w):.0f}L{cx + 1500*math.cos(a+w):.0f} {cy + 2000*math.sin(a+w):.0f}Z')
    return path(''.join(o), INK, extra='opacity=".82"') + G(path('M496 520l30 -34M516 580l48 -16M468 484l10 -44', 'none', 6, INK), f'translate(490 530) scale({m:.2f}) translate(-490 -530)')


def picture(t):
    reset()
    s = state(t)
    shade = ''
    if STEP >= 4:
        shade = path(ell(285, DESK_Y + 7, 200, 8) + ell(590, DESK_Y + 7, 110, 8) + (ell(s['cx'], DESK_Y + 6, 76, 7) if t <= 2.22 else ''), '#AAAFBE')
    floor_sh = path(ell(380, 1760, 440, 40), '#C9C5C8', extra='opacity=".6"') if STEP >= 4 else ''
    who, tone = person(s), ''
    if STEP >= 4:           # printed dot tone as the shadow on the wall
        tone = (f'<mask id="who" maskUnits="userSpaceOnUse" x="0" y="0" width="1080" height="1920"><g transform="translate(52 -14)"><g filter="url(#white)">{who}{G(cat(s), f"translate({CAT_DX} 0)")}</g></g></mask>'
                f'<path d="M0 0H1080V{DESK_Y}H0Z" fill="url(#dots)" mask="url(#who)"/>')
    art = room() + floor_sh + tone + who + desk() + shade + laptop() + G(cat(s), f'translate({CAT_DX} 0)') + paw(s) + cup(s) + coffee(s) + effects(s, t)
    defs = ('<linearGradient id="fade" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity="1"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>'
            '<linearGradient id="wash" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#DCE0EA"/><stop offset="1" stop-color="#DCE0EA" stop-opacity="0"/></linearGradient>')
    defs += ('<filter id="white" color-interpolation-filters="sRGB"><feColorMatrix type="matrix" values="0 0 0 0 1  0 0 0 0 1  0 0 0 0 1  0 0 0 1 0"/></filter>'
             '<pattern id="dots" width="14" height="14" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><circle cx="7" cy="7" r="4" fill="#7C7F92"/></pattern>')
    return svg(art, defs)


if __name__ == '__main__':
    main(sys.modules[__name__], picture)
