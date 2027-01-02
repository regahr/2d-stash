"""Big-head web comic: a huge simple head on a tiny body, thin black lines, flat colour, a soft grey blurred backdrop.
python3 draw.py --t 2.3 --out still.png [--step 1..4]  |  python3 draw.py --all frames --from 0 --to 40"""
import math, sys
from kit import *
import story
from story import state, drops, DESK_Y, EDGE, CAT_DX

story.EASE = 'snap'
STEP = 4        # 1 big rough shapes, 2 flat colour, 3 thin lines and faces, 4 blurred backdrop and soft shadows
INK = '#141414'
W = 5.5
SKIN, HAIR, BLUE = '#FFD3B0', '#1D1B1C', '#3E86D8'
CAT, CAT_DK, WHITE = '#FFA73C', '#E07C14', '#FFFFFF'
TEAL, COFFEE, DESK = '#2FBCB4', '#6B3A22', '#B98E69'
GREY = '#C4C6C8'


def P(d, fill, w=W):
    if STEP == 1: return path(d, '#8C8E90' if fill in (HAIR, INK) else '#DADBDC')
    if STEP == 2: return path(d, fill)
    return path(d, fill, w, INK)


def F(d, fill, extra=''): return '' if STEP < 3 else path(d, fill, extra=extra)
def L(d, w=W, col=INK): return '' if STEP < 3 else path(d, 'none', w, col)


def backdrop():
    if STEP < 4: return path('M0 0H1080V1920H0Z', '#C3C5C7')
    soft = (path('M-80 -80H1160V2000H-80Z', 'url(#sky)')
            + '<g filter="url(#blur)">'
            + path('M640 230H1000V700H640Z', '#E9EEF0') + path('M670 262H970V668H670Z', '#FAFDFF') + path('M808 250H832V680H808ZM660 450H980V474H660Z', '#C9CED1')
            + path('M-40 300H300V336H-40Z', '#9DA0A3') + path('M30 190H92V300H30ZM120 214H190V300H120Z', '#A9A5A6') + path(ell(236, 262, 42, 40), '#A2AAA2')
            + path('M-80 1500H1160V2000H-80Z', '#8F9395') + path('M820 1330H1040V1620H820Z', '#A8ACAF') + '</g>')
    return soft


def person(s):
    b, k = s['bob'], s['shock']
    o = [P(f'M276 {862+b}C236 {872+b} 214 {906+b} 208 1000L204 1244H440L436 1000C430 {906+b} 408 {872+b} 364 {862+b}Z', BLUE),
         L(f'M244 {930+b}Q232 960 236 990M398 {930+b}Q410 960 406 990', W)]
    tx, ty = 46 * s['hturn'], 34 * (s['hdown'] - .55)
    ears = ''
    for sd in (-1, 1):
        x = sd * 244 - 14 * s['hturn']
        ears += P(ell(x, 74, 38, 46), SKIN) + L(f'M{x-sd*4} 54q{sd*24} 12 0 40')
    head = 'M0 -225C170 -225 250 -140 250 -10C250 60 268 100 244 148C204 218 110 232 0 232C-110 232 -204 218 -244 148C-268 100 -250 60 -250 -10C-250 -140 -170 -225 0 -225Z'
    # short dark hair: one round cap with a tuft, high forehead
    hair = ('M-254 24C-276 -160 -160 -252 -18 -250C-6 -296 40 -318 78 -300C52 -290 44 -272 46 -246C180 -224 270 -130 254 24'
            'L224 30C222 -30 206 -74 186 -92L160 -64L148 -102C80 -92 -60 -96 -150 -120C-196 -84 -220 -40 -224 30Z')
    f = []
    ex, ey = 90, 52
    for sd in (-1, 1): f.append(F(ell(sd * 152, 122, 34, 17), '#FF9D8A', 'opacity=".7"'))
    if k < .25:
        for sd in (-1, 1):
            x, y = sd * ex + s['lx'] * 26, ey + s['ly'] * 16
            f.append(F(ell(x, y, 16, 19), INK) + F(ell(x + 5, y - 7, 5), WHITE))
            f.append(L(f'M{sd*ex-36} {ey-30}H{sd*ex+36}', 8))           # heavy bored lid
        f.append(L(f'M{-128} {-22}q36 -12 72 -2M{56} {-24}q36 -10 72 2', 7))
        f.append(L('M-20 158h44', 7))
    else:
        r = 36 + 26 * k
        for sd in (-1, 1):
            x = sd * ex
            f.append(F(ell(x, ey, r, r + 6), WHITE) + L(ell(x, ey, r, r + 6), W)
                     + F(ell(x + s['lx'] * (r - 17), ey + s['ly'] * (r - 13), 14 - 4 * k), INK))
        up = 44 * k
        f.append(L(f'M-132 {-12-up}q38 {-26*k} 76 {4*k}M56 {-8-up+4*k}q38 {-30*k} 76 {-4*k}', 9))
        rx, ry = 16 + 20 * k, 8 + 34 * k
        d = ell(4, 170, rx, ry)
        f.append(F(d, '#5B1620') + ('' if STEP < 3 else inside(d, path(ell(8, 170 + ry, rx, ry * .5), '#F2706A'))) + L(d, 6))
    if STEP < 3: f = []
    h = ears + P(head, SKIN) + G(''.join(f), f'translate({tx:.1f} {ty:.1f})') + P(hair, HAIR) + L('M-150 -196q60 -34 128 -30', 8, '#6A6468')
    tilt = 2 * k + 9 * s['hturn'] + b * .2
    o.append(G(h, f'translate({292 + 18 * s["hturn"]:.1f} {650 + b - 20 * k:.1f}) rotate({tilt:.2f} 0 200)'))
    if s['mark'] > .05:
        o.append(G(L('M540 420l24 -46M580 452l44 -28M498 402l2 -50', 9), f'translate(520 450) scale({s["mark"]:.2f}) translate(-520 -450)'))
    return ''.join(o)


def laptop():
    lid = 'M118 1004Q116 990 132 990H418Q434 990 436 1004L456 1222H134Z'
    return P(lid, '#D9DCE0') + F(ell(286, 1106, 22), '#AEB3BA') + P('M112 1220H484V1240H112Z', '#AEB3BA')


def desk():
    return (P('M66 1270H96V1810H66Z', '#9B7352') + P(f'M{EDGE-70} 1270H{EDGE-40}V1810H{EDGE-70}Z', '#9B7352')
            + P(f'M-20 {DESK_Y}H{EDGE}V1286H-20Z', DESK))


def cat_tail():
    d = 'M560 1204C480 1240 420 1220 424 1160C426 1120 470 1112 476 1140'
    if STEP == 1: return path(d, 'none', 44, '#DADBDC')
    if STEP == 2: return path(d, 'none', 34, CAT)
    return path(d, 'none', 45, INK) + path(d, 'none', 34, CAT)


def cat(s):
    o = []
    body = 'M598 1010C556 1040 536 1140 534 1200Q532 1238 578 1238H684Q722 1238 718 1196C716 1130 694 1042 656 1010Z'
    o.append(P(body, CAT))
    o.append(F('M592 1024Q552 1076 556 1150Q596 1132 602 1040Z', WHITE))
    o.append(P(ell(562, 1228, 32, 17), CAT))
    o.append(P('M606 1096L604 1216Q604 1238 628 1238Q652 1238 650 1216L648 1096', CAT) + L('M620 1224v12M636 1224v12', 4))
    turn = s['turn']
    ears = ''
    for sd in (-1, 1):
        ex = sd * (100 - sd * turn * 8)
        ears += P(f'M{ex-44} -84L{ex+sd*24} -184L{ex+44} -84Z', CAT) + F(f'M{ex-20} -100L{ex+sd*14} -150L{ex+20} -100Z', '#FF8F86')
    head = 'M0 -124C96 -124 156 -70 156 6C172 40 160 66 140 82C110 118 60 128 0 128C-60 128 -110 118 -140 82C-160 66 -172 40 -156 6C-156 -70 -96 -124 0 -124Z'
    f = [F('M-30 -120q4 40 18 46q10 -22 6 -46zM14 -121q-2 34 10 40q14 -12 16 -38z', CAT_DK), F(ell(0, 74, 70, 42), WHITE)]
    for sd in (-1, 1): f.append(F(ell(sd * 106, 56, 26, 14), '#FF7A72', f'opacity="{.8*s["pleased"]:.2f}"'))
    lid = s['lid']
    for sd in (-1, 1):
        x = sd * 64
        if lid > .93:
            f.append(L(f'M{x-44} -2Q{x} {-46} {x+44} -2', 11))
        else:
            d = ell(x, -10, 48, 46); cut = -56 + 92 * lid
            f.append(F(d, WHITE) + ('' if STEP < 3 else inside(d, path(ell(x + 24 * turn, 0, 16, 20), INK) + path(ell(x + 24 * turn + 5, -7, 5), WHITE)
                                                              + path(f'M{x-60} -80H{x+60}V{cut}H{x-60}Z', '#F39322'))) + L(d) + L(f'M{x-49} {cut}H{x+49}', 9))
    m = s['pleased']
    f.append(F('M-12 44Q0 37 12 44L0 56Z', INK))
    f.append(L(f'M0 56v8M0 66q-16 {14+10*m:.0f} {-38-16*m:.0f} {0-20*m:.0f}M0 66q16 {14+10*m:.0f} {38+16*m:.0f} {0-20*m:.0f}', 6))
    f.append(L('M-118 50l-78 -6M-116 72l-72 16M118 50l78 -6M116 72l72 16', 4))
    if STEP < 3: f = []
    o.append(G(ears + P(head, CAT) + G(''.join(f), f'translate({34 * turn:.1f} 0)'), f'translate({624 + 22 * turn:.1f} 894) rotate({12 * turn:.2f} 0 100)'))
    return ''.join(o)


def paw(s):
    px, py = s['px'], s['py']
    fill, line, th = leg((644, 1092), (px - 6, py), 34, 33, 14, thin=.68)
    if STEP == 1: return path(fill, '#DADBDC')
    if STEP == 2: return path(fill, CAT)
    return path(fill, CAT) + path(line, 'none', W, INK) + G(L('M10 -10h20M10 10h20', 4), f'translate({px-6:.0f} {py:.0f}) rotate({math.degrees(th):.0f})')


def cup(s):
    body = 'M-70 -82H70L64 66Q62 84 44 84H-44Q-62 84 -64 66Z'
    handle = 'M62 -42C130 -52 130 48 56 38'
    o = [path(handle, 'none', 30, '#DADBDC' if STEP == 1 else INK if STEP > 2 else TEAL), path(handle, 'none', 20, TEAL) if STEP > 1 else '',
         P(body, TEAL), P(ell(0, -82, 70, 19), WHITE), F(ell(0, -82, 56, 12), COFFEE)]
    return G(''.join(o), f'translate({s["cx"]:.1f} {s["cy"]:.1f}) rotate({s["cr"]:.1f})')


def coffee(s):
    if s['spill'] is None: return ''
    o = []
    d, end = stream(s, jag=4, wide=34)
    if d: o.append(P(d, COFFEE) + P(ell(end[0], end[1], end[2] * 1.25), COFFEE))
    for x, y, sz, a in drops(s):
        o.append(G(P(drop_d(x, y, sz * 1.05), COFFEE, 4.5), f'translate({x:.0f} {y:.0f}) rotate({a:.0f})'))
    return ''.join(o)


def picture(t):
    reset()
    s = state(t)
    shade = ''
    if STEP >= 4:
        shade = '<g filter="url(#blur2)" opacity=".3">' + path(ell(280, DESK_Y + 10, 210, 18) + ell(610, DESK_Y + 10, 130, 18)
                                                                  + (ell(s['cx'], DESK_Y + 10, 88, 16) if t <= 2.22 else ''), INK) + '</g>'
    art = backdrop() + person(s) + desk() + shade + laptop() + G(cat_tail() + cat(s), f'translate({CAT_DX} 0)') + paw(s) + cup(s) + coffee(s)
    defs = ('<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#B9BCBF"/><stop offset=".6" stop-color="#D6D8D9"/><stop offset="1" stop-color="#A4A8AA"/></linearGradient>'
            '<filter id="blur" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="20"/></filter>'
            '<filter id="blur2" x="-20%" y="-200%" width="140%" height="500%"><feGaussianBlur stdDeviation="8"/></filter>')
    return svg(art, defs)


if __name__ == '__main__':
    main(sys.modules[__name__], picture)
