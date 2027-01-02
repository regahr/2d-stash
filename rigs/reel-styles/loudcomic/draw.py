"""Loud comic page: thick black lines, turning sun rays, dots of print, hard colour, sweat drops and a wordless comic burst.
python3 draw.py --t 2.3 --out still.png [--step 1..4]  |  python3 draw.py --all frames --from 0 --to 40"""
import math, random, sys
from kit import *
import story
from story import state, drops, DESK_Y, EDGE, CAT_DX

story.EASE = 'snap'
STEP = 4        # 1 thick lines, 2 hard colours, 3 sun rays and hard shadows, 4 print dots, burst and sweat
INK = '#0B0B0B'
W = 15
SKIN, SKIN_SH = '#FFC28A', '#F07A45'
HAIR, BLUE, BLUE_SH = '#111111', '#0A5BFF', '#0431A8'
CAT, CAT_DK, CREAM = '#FF6A00', '#B83200', '#FFFFFF'
TEAL, TEAL_SH, COFFEE = '#00D8C8', '#008F98', '#4A1D08'
RED, YELLOW, PURPLE = '#F5231B', '#FFD400', '#4B17A8'
PAPER = '#FFF9E6'


def P(d, fill, w=W): return path(d, PAPER if STEP == 1 else fill, w, INK)
def F(d, fill, extra=''): return '' if STEP == 1 and fill != INK else path(d, fill, extra=extra)
def L(d, w=9, col=INK, extra=''): return '' if STEP == 1 and col != INK else path(d, 'none', w, col, extra)
def hard(d, fill, shade_d, col, w=W):
    """flat colour with one hard-edged shadow"""
    if STEP < 3: return P(d, fill, w)
    return path(d, fill) + inside(d, path(shade_d, col)) + path(d, 'none', w, INK)


def star(cx, cy, r1, r2, n, rot=0, seed=1):
    r = random.Random(seed); pts = []
    for i in range(2 * n):
        a = rot + i * math.pi / n
        rad = (r1 * r.uniform(.86, 1.14)) if i % 2 == 0 else r2
        pts.append((cx + rad * math.cos(a), cy + rad * math.sin(a)))
    return poly(pts)


def dots(box_d, col, step, r, grad, op=1):
    return path(box_d, f'url(#{grad})', extra=f'opacity="{op}"')


def background(t, s):
    o = [path('M0 0H1080V1920H0Z', PAPER if STEP == 1 else YELLOW)]
    cx, cy = 450, 720
    if STEP >= 3:
        n, turn = 18, t * math.radians(20) / 2
        rays = ''
        for i in range(n):
            a = turn + i * 2 * math.pi / n; b = a + math.pi / n
            rays += f'M{cx} {cy}L{cx+2000*math.cos(a):.0f} {cy+2000*math.sin(a):.0f}L{cx+2000*math.cos(b):.0f} {cy+2000*math.sin(b):.0f}Z'
        o.append(path(rays, '#FF9D00'))
        o.append(path(ell(cx, cy, 430), '#FFF27A', extra='opacity=".75"'))
    if STEP >= 4:
        # print dots, small near the middle, fat at the edges
        d = ''
        row = 0
        y = 0
        while y < DESK_Y:
            x = (row % 2) * 19
            while x < 1100:
                far = math.hypot(x - cx, y - cy)
                r = min(13, max(0, (far - 380) / 36))
                if r > 1.2: d += ell(x, y, round(r, 1))
                x += 38
            y += 33; row += 1
        o.append(path(d, '#FF4A00', extra='opacity=".8"'))
    return ''.join(o)


def window():
    o = P('M672 150L996 128L1008 482L684 468Z', RED) + P('M706 186L962 169L972 444L716 434Z', '#35C8FF')
    if STEP >= 3:
        o += inside('M706 186L962 169L972 444L716 434Z', path('M700 420L760 360L800 388L862 318L920 380L990 350V460H700Z', '#00B83F', 9, INK)
                    + path(ell(772, 250, 40), YELLOW, 9, INK) + path('M880 180L940 176L780 440L730 440Z', CREAM, extra='opacity=".55"'))
    o += L('M834 178L844 440M712 310L966 302', 24) + L('M834 178L844 440M712 310L966 302', 9, RED if STEP > 1 else INK) + P('M656 468L1024 484L1022 514L658 500Z', RED, 12)
    return o


def under():
    o = [P(f'M-40 {DESK_Y}H1120V1960H-40Z', PURPLE)]
    if STEP >= 4:
        d = ''
        for j, y in enumerate(range(1310, 1920, 36)):
            r = 3 + (y - 1310) / 55
            for x in range((j % 2) * 21, 1100, 42): d += ell(x, y, round(min(13, r), 1))
        o.append(path(d, '#8A3CFF'))
    return ''.join(o)


def person(s):
    b, k = s['bob'], s['shock']
    o = []
    o.append(P(f'M262 {760+b}L266 {880+b}H388L392 {760+b}Z', SKIN_SH))
    torso = f'M270 {830+b}L96 {880+b}Q66 {900+b} 70 940L122 1250H520L582 940Q588 {900+b} 556 {880+b}L384 {830+b}L327 {892+b}Z'
    o.append(hard(torso, BLUE, f'M40 800H190L220 1260H40ZM470 940L600 900L540 1260H430Z', BLUE_SH))
    o.append(P(f'M270 {830+b}L327 {892+b}L278 {936+b}L222 {846+b}Z', CREAM, 11) + P(f'M384 {830+b}L327 {892+b}L378 {936+b}L432 {846+b}Z', CREAM, 11))
    tx, ty = 34 * s['hturn'], 26 * (s['hdown'] - .55)
    ears = ''
    for sd in (-1, 1):
        x = sd * 164 - 10 * s['hturn']
        ears += P(ell(x, 6, 40, 52), SKIN) + L(f'M{x} -16q{sd*22} 20 0 46', 8)
    # a square-jawed head
    head = 'M-166 -96Q-150 -188 0 -188Q150 -188 166 -96L156 62L108 152L40 182H-40L-108 152L-156 62Z'
    f = []
    for sd in (-1, 1):
        if STEP >= 4: f.append(''.join(L(f'M{sd*104+i*24-30} {58}l-14 26', 8, '#F5452B') for i in range(3)))
    if k < .2:
        for sd in (-1, 1):
            x = sd * 66
            d = ell(x, -2, 46, 40)
            f.append(P(d, CREAM, 10))
            f.append(inside(d, F(ell(x + s['lx'] * 25, 6 + s['ly'] * 14, 17), INK) + F(ell(x + s['lx'] * 25 + 6, s['ly'] * 14, 6), CREAM)
                            + path(f'M{x-60} -60H{x+60}V-4H{x-60}Z', PAPER if STEP == 1 else SKIN)) + L(f'M{x-48} -4H{x+48}', 13))
        f.append(P('M-116 -60L-18 -40L-20 -22L-116 -40Z', INK, 6) + P('M116 -60L18 -40L20 -22L116 -40Z', INK, 6))
        f.append(L('M4 26l18 36l-28 6', 9) + L('M-36 120L-12 108L14 122L40 110', 11))
    else:
        # eyes popping out past the face
        rr = 46 + 30 * k
        for sd in (-1, 1):
            x, y = sd * (68 + 8 * k), -6 - 6 * k
            f.append(P(ell(x, y, rr, rr * 1.12), CREAM, 12))
            px, py = x + s['lx'] * (rr - 22), y + s['ly'] * (rr - 20)
            f.append(F(ell(px, py, 20 - 6 * k), INK))
            if STEP >= 4: f.append(L(f'M{x-rr*.82:.0f} {y-rr*.45:.0f}l26 10M{x-rr*.9:.0f} {y+4:.0f}l24 0', 4, '#F5231B'))
        up = 58 * k
        f.append(P(f'M-134 {-64-up}L-22 {-92-up}L-18 {-70-up}L-128 {-40-up}Z', INK, 6) + P(f'M134 {-64-up}L22 {-92-up}L18 {-70-up}L128 {-40-up}Z', INK, 6))
        h_ = 34 + 76 * k
        jaw = f'M{-30-40*k:.0f} 90Q0 72 {30+40*k:.0f} 90L{22+44*k:.0f} {90+h_:.0f}Q0 {104+h_:.0f} {-22-44*k:.0f} {90+h_:.0f}Z'
        f.append(P(jaw, '#7A0010', 12))
        if STEP >= 3:
            f.append(inside(jaw, path(ell(6, 100 + h_, 50, 34), '#FF5A6E') + path(f'M-90 60H90V104l-20 -8l-20 14l-22 -14l-22 14l-22 -14l-20 14l-24 -10Z', CREAM)) + path(jaw, 'none', 12, INK))
    hair = ('M-176 -20L-214 -112L-164 -118L-206 -214L-112 -184L-108 -280L-36 -212L26 -300L58 -214L148 -266L136 -180L222 -186L170 -116L212 -60L170 -40'
            'L150 -104L104 -84L84 -138L28 -96L-6 -148L-52 -98L-90 -140L-120 -86L-154 -96Z')
    top = P(hair, HAIR)
    if STEP >= 3: top += path('M-96 -182L-90 -236L-52 -200ZM26 -262L44 -208L8 -206ZM120 -232L112 -192L78 -196Z', BLUE)
    h = ears + hard(head, SKIN, 'M-200 -200H-100L-116 60L-40 200H-200Z', SKIN_SH) + G(''.join(f), f'translate({tx:.1f} {ty:.1f})') + top
    o.append(G(h, f'translate({318 + 16 * s["hturn"]:.1f} {664 + b - 40 * k:.1f}) rotate({3 * k + 8 * s["hturn"] + b * .25:.2f} 0 160)'))
    return ''.join(o)


def laptop():
    lid = 'M54 986L78 954H442L466 986L492 1222H90Z'
    o = [hard(lid, '#C9D2FF', 'M40 940H170L220 1240H40ZM340 940H390L300 1240H250Z', '#8F9CE8')]
    o.append(P(star(276, 1088, 56, 28, 8), YELLOW, 8) + P(ell(276, 1088, 18), RED, 7))
    o.append(P('M66 1212H518L506 1246H78Z', '#8F9CE8'))
    return ''.join(o)


def desk():
    o = [P(f'M50 1310H112V1810H50Z', RED), P(f'M{EDGE-100} 1310H{EDGE-38}V1810H{EDGE-100}Z', RED)]
    o.append(hard(f'M-40 {DESK_Y}H{EDGE}V1324H-40Z', RED, f'M-60 1288H{EDGE+20}V1340H-60Z', '#A8100C'))
    o.append(L('M60 1264h220M330 1264h60', 11, '#FF9A8A'))
    return ''.join(o)


def cat(s):
    o = []
    tail = 'M560 1206L470 1222L404 1180L418 1122L372 1090L440 1070L438 1020L486 1076L470 1112L512 1150L566 1160Z'
    o.append(P(tail, CAT) + L('M412 1150l52 -6M440 1190l30 -34', 14, CAT_DK))
    body = 'M606 966L556 1020L520 1012L528 1076L494 1100L522 1140L498 1206L556 1244H724L762 1206L736 1140L764 1108L730 1076L736 1016L696 1020L650 966Z'
    o.append(hard(body, CAT, 'M440 940H566L548 1260H440Z', '#D94A00'))
    o.append(F('M584 1016L604 1076L622 1046L638 1098L654 1048L672 1076L690 1014Z', CREAM))
    o.append(L('M510 1140l64 12M512 1186l56 6M750 1140l-52 14M744 1190l-44 6', 18, CAT_DK))
    o.append(P('M540 1210Q588 1190 602 1228Q602 1248 570 1248H544Q522 1232 540 1210Z', CAT))
    o.append(P('M612 1100L602 1218Q592 1248 634 1248Q678 1248 662 1216L660 1100', CAT) + L('M622 1228v16M644 1228v16', 7))
    turn = s['turn']
    ears = ''
    for sd in (-1, 1):
        ex = sd * (86 - sd * turn * 10)
        ears += P(f'M{ex-44} -60L{ex+sd*46} -180L{ex+48} -52Z', CAT) + F(f'M{ex-12} -80L{ex+sd*30} -136L{ex+20} -76Z', '#FF2E7E')
    head = 'M-30 -108L0 -128L14 -106L40 -122L52 -98Q112 -76 130 -20L170 -8L138 14L176 44L128 48L140 84L96 80Q60 112 0 112Q-60 112 -96 80L-140 84L-128 48L-176 44L-138 14L-170 -8L-130 -20Q-112 -76 -60 -98Z'
    f = [F('M-36 -96L-24 -52L-12 -94ZM12 -94L24 -52L36 -96Z', CAT_DK), F(ell(-28, 54, 42, 32) + ell(28, 54, 42, 32) + ell(0, 78, 34, 22), CREAM)]
    lid = s['lid']
    for sd in (-1, 1):
        x = sd * 58
        if lid > .93:
            f.append(L(f'M{x-42} 4L{x} -30L{x+42} 4', 18))
        else:
            d = ell(x, -14, 46, 45); cut = -61 + 92 * lid
            f.append(P(d, '#FFF400', 9) + inside(d, F(ell(x + 18 * turn, -6, 12, 34), INK) + F(ell(x + 18 * turn - 6, -12, 7), CREAM)
                                              + F(f'M{x-70} -90H{x+70}V{cut}H{x-70}Z', CAT)) + L(d, 9) + L(f'M{x-50} {cut}H{x+50}', 16))
    m = s['pleased']
    f.append(P('M-18 26H18L0 46Z', '#FF2E7E', 7))
    if m > .5:          # a wide toothy grin
        g = 'M-70 54Q0 74 70 54Q52 ' + f'{96+14*m:.0f} 0 {100+14*m:.0f}Q-52 {96+14*m:.0f} -70 54Z'
        f.append(P(g, '#7A0010', 9) + inside(g, F('M-80 40H80V72L40 80L28 66L16 82H-16L-28 66L-40 80L-80 72Z', CREAM) + F(ell(0, 118, 36, 22), '#FF5A6E')) + L(g, 9))
    else:
        f.append(L('M0 46v12M0 60Q-22 80 -48 58M0 60Q22 80 48 58', 10))
    f.append(L('M-96 36L-206 14M-96 62L-200 78M96 36L206 14M96 62L200 78', 8))
    o.append(G(ears + P(head, CAT) + G(''.join(f), f'translate({28 * turn:.1f} 0)'), f'translate({626 + 16 * turn:.1f} 878) rotate({11 * turn:.2f} 0 90)'))
    return ''.join(o)


def paw(s):
    px, py = s['px'], s['py']
    fill, line, th = leg((650, 1072), (px - 8, py), 52, 44, 24, thin=.66)
    o = path(fill, PAPER if STEP == 1 else CAT) + path(line, 'none', W, INK)
    o += G(L('M10 -15h30M10 15h30', 9), f'translate({px-8:.0f} {py:.0f}) rotate({math.degrees(th):.0f})')
    return o


def cup(s):
    body = 'M-70 -82H70L62 66Q60 86 38 86H-38Q-60 86 -62 66Z'
    handle = 'M60 -46C142 -60 142 58 50 44'
    o = [path(handle, 'none', 46, INK) + path(handle, 'none', 20, PAPER if STEP == 1 else TEAL),
         hard(body, TEAL, 'M-90 -100H-28L-22 100H-90Z', TEAL_SH),
         L('M30 -56L26 56', 14, CREAM), P(ell(0, -82, 70, 21), CREAM, 11), F(ell(0, -82, 52, 11), COFFEE)]
    return G(''.join(o), f'translate({s["cx"]:.1f} {s["cy"]:.1f}) rotate({s["cr"]:.1f})')


def coffee(s):
    if s['spill'] is None: return ''
    o = []
    d, end = stream(s, jag=15, wide=32)
    if d:
        o.append(P(d, '#8A3A0C', 12) + P(star(end[0], end[1], end[2] * 2, end[2] * 1.05, 7, 0, 4), '#8A3A0C', 10))
    for x, y, sz, a in drops(s):
        o.append(G(P(drop_d(x, y, sz * 1.15), '#8A3A0C', 9) + F(ell(-sz * .3, sz * .3, sz * .24, sz * .34), CREAM), f'translate({x:.0f} {y:.0f}) rotate({a:.0f})'))
    return ''.join(o)


def burst(t):
    """the tip: a comic bang behind the cup, no word in it"""
    if STEP < 4 or t < 2.18 or t > 2.95: return ''
    u = t - 2.18
    k = min(1, u / .09) * (1 + .12 * math.sin(min(1, u / .2) * math.pi)) * (1 if u < .62 else max(0, 1 - (u - .62) / .15))
    o = P(star(0, 0, 250, 166, 13, .2, 9), RED, 16) + P(star(0, 0, 178, 120, 11, .5, 3), CREAM, 12)
    return G(o, f'translate(910 1150) scale({k:.2f})')


def sweat(s, t):
    if STEP < 4: return ''
    def bead(x, y, sc, a):
        return G(P('M0 -42C14 -16 26 -2 26 14A26 26 0 0 1 -26 14C-26 -2 -14 -16 0 -42Z', '#7FE3FF', 9) + path(ell(-8, 14, 6, 11), CREAM), f'translate({x:.0f} {y:.0f}) rotate({a}) scale({sc:.2f})')
    o = []
    k = s['shock']
    # one slow bead while typing, many flung out at the shock
    o.append(bead(150, 560 + 60 * ((t * .7) % 1), .8, 12))
    if k > .15:
        fly = min(1, max(0, t - 2.2) / .5)
        for x, y, dx, dy, a, sc in ((118, 520, -54, -40, -55, 1.15), (138, 700, -66, 10, -90, .95), (170, 410, -40, -66, -35, .9),
                                     (540, 510, 66, -50, 50, 1.1), (566, 640, 72, 6, 85, .85), (444, 340, 24, -60, 20, .8)):
            o.append(bead(x + dx * fly, y + dy * fly, sc * min(1, k * 1.4), a))
    if s['mark'] > .05:
        o.append(G(L('M500 408l34 -60M560 466l62 -32M84 418l-40 -50', 18), f'translate(320 560) scale({.9+.1*s["mark"]:.2f}) translate(-320 -560)'))
    # pleased sparkles at the end
    if t > 3.25:
        g = min(1, (t - 3.25) / .15)
        for x, y, r in ((850, 760, 58), (900, 900, 34), (790, 668, 28)):
            o.append(P(star(0, 0, r, r * .3, 4, 0, 2), CREAM, 8).join([f'<g transform="translate({x} {y}) scale({g:.2f})">', '</g>']))
    return ''.join(o)


def picture(t):
    reset()
    s = state(t)
    contact = ''
    if STEP >= 3:
        contact = path(ell(280, DESK_Y + 8, 240, 15) + ell(610 + CAT_DX, DESK_Y + 8, 160, 15) + (ell(s['cx'], DESK_Y + 8, 90, 14) if t <= 2.22 else ''), '#7A0A06')
    art = background(t, s) + window() + under() + person(s) + desk() + contact + laptop() + G(cat(s), f'translate({CAT_DX} 0)') + burst(t) + paw(s) + cup(s) + coffee(s) + sweat(s, t)
    return svg(art)


if __name__ == '__main__':
    main(sys.modules[__name__], picture)
