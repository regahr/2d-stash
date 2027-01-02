"""Round white-ball heads with tiny faces and simple bodies in a richly painted old room, warm film colour.
python3 draw.py --t 2.3 --out still.png   (--step 1..4)"""
import math, random
import story
from kit import *

STEP = step_arg()     # 1 ink sketch, 2 paint blocked in, 3 brushwork and shadow, 4 warm film light
INK = '#1B0E0A'
_n = [0]; DEFS = []
PARCH = '#E9DCC0'


def clip(d, inner):
    _n[0] += 1; i = f'c{_n[0]}'
    DEFS.append(f'<clipPath id="{i}"><path d="{d}"/></clipPath>')
    return f'<g clip-path="url(#{i})">{inner}</g>'


def P(d, fill, w=5, ink=INK, extra=''):
    if STEP == 1: return f'<path d="{d}" fill="{PARCH}" stroke="{INK}" stroke-width="{max(3, w*.7):.1f}" stroke-linejoin="round" {extra}/>'
    st = f'stroke="{ink}" stroke-width="{w}" stroke-linejoin="round" stroke-linecap="round"' if w else ''
    return f'<path d="{d}" fill="{fill}" {st} {extra}/>'


def F(d, fill, extra=''):
    if STEP == 1 and fill != INK: return ''
    return f'<path d="{d}" fill="{fill}" {extra}/>'


def L(d, col, w, extra=''):
    col = INK if STEP == 1 else col
    w = min(w, 6) if STEP == 1 else w
    return f'<path d="{d}" fill="none" stroke="{col}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round" {extra}/>'


def G(inner, tr): return f'<g transform="{tr}">{inner}</g>'


def sh(d, col, op=.5, blur=True):
    """painted shadow or light"""
    if STEP < 3: return ''
    return F(d, col, f'opacity="{op}"' + (' filter="url(#soft)"' if blur else ''))


def rect(x, y, w, h): return f'M{x} {y}h{w}v{h}h{-w}z'


def room():
    r = random.Random(8)
    o = [f'<path d="{rect(-100, -100, 1280, 1200)}" fill="{"#355246" if STEP > 1 else PARCH}"/>']
    # damask wallpaper
    if STEP > 1:
        motif = 'M0 -34 C10 -18 28 -16 22 2 C16 18 6 8 4 22 L14 34 H-14 L-4 22 C-6 8 -16 18 -22 2 C-28 -16 -10 -18 0 -34Z'
        for j, y in enumerate(range(70, 1060, 112)):
            for x in range(20 + (j % 2) * 62, 1130, 124):
                o.append(G(F(motif, '#48695A'), f'translate({x} {y})'))
    # bookshelf, top left
    o.append(P(rect(-30, 90, 320, 380), '#4A2416', 8))
    cols = ('#9C3B2B', '#C2862F', '#2F5A63', '#6E2F3E', '#D9B66A', '#3F6B3A', '#7A4A23', '#B5562F')
    for base in (250, 445):
        x = -14
        while x < 250:
            w, h = r.randint(22, 40), r.randint(96, 140)
            if x + w > 270: break
            col = r.choice(cols)
            o.append(P(rect(x, base - h, w, h), col, 4) + L(f'M{x+5} {base-h+20}h{w-10}M{x+5} {base-24}h{w-10}', '#E8C877', 4))
            x += w + (2 if r.random() < .85 else 18)
        o.append(P(rect(-30, base, 320, 20), '#6B3920', 6))
    # gilt picture: a little sea
    o.append(P(rect(396, 150, 186, 236), '#C9963C', 8) + P(rect(418, 172, 142, 192), '#8FB8B4', 4)
             + F(rect(420, 290, 138, 72), '#2F6470') + F(ell(520, 224, 22), '#F4D58A') + F('M444 296 L484 214 L492 296Z', '#F1E7D0') + F('M432 300h82l-14 20h-54z', '#6B2F22'))
    # tall arched window, right: golden evening over old roofs
    win = 'M668 690 V350 C668 250 736 196 820 196 C904 196 972 250 972 350 V690Z'
    o.append(P('M640 712 V344 C640 226 724 164 820 164 C916 164 1000 226 1000 344 V712Z', '#7B4526', 8))
    o.append(P(win, 'url(#dusk)', 6))
    town = ('M660 700 V590 L700 552 L740 590 V566 H762 V520 L786 492 L810 520 V600 L850 556 L902 602 V540 H920 V510 H938 V540 H956 V598 L980 580 V700Z')
    o.append(clip(win, F(ell(890, 420, 46), '#FFF0B8') + F(town, '#8A4A38') + F(''.join(rect(x, y, 14, 20) for x, y in ((690, 612), (722, 640), (778, 548), (778, 590), (864, 626), (930, 570), (944, 630))), '#FFD46B')))
    o.append(L('M820 196 V690 M668 350 H972 M668 520 H972', '#6A3A20', 16) + P(rect(622, 696, 400, 34), '#8E5430', 7))
    # heavy red drape, gathered
    drape = 'M958 150 H1140 V1000 C1080 1012 1030 990 976 1004 C964 900 1010 800 1010 690 C956 640 936 520 946 360 C952 280 966 220 958 150Z'
    o.append(P(drape, '#8E2420', 7))
    o.append(clip(drape, ''.join(sh(f'M{x} 120 C{x-30} 400 {x+40} 620 {x-20} 1040 L{x+8} 1040 C{x+66} 620 {x} 400 {x+30} 120Z', '#3C0A0C', .75) for x in (990, 1050, 1096))
                  + sh('M968 150 C954 320 952 520 1012 660 L1026 660 C980 500 978 320 996 150Z', '#E5684A', .7)))
    o.append(P('M940 668 q56 -26 110 6 l-6 30 q-52 -26 -108 -4z', '#D9A646', 6) + L('M596 138 H1120', '#B58530', 18) + P(ell(592, 138, 20), '#D9A646', 5))
    # wall sconce with candle
    o.append(P('M598 470 q-4 44 30 46 v-20 q-14 -2 -12 -28z', '#B58530', 5) + P(rect(586, 424, 26, 50), '#F1E2C0', 4) + P('M599 382 C616 404 612 420 599 420 C586 420 582 404 599 382Z', '#FFC24B', 3))
    # wood panelling
    o.append(P(rect(-100, 990, 1280, 740), '#6E3B22', 7) + P(rect(-100, 968, 1280, 42), '#8F5330', 6))
    for x in (-60, 250, 560, 870):
        o.append(P(rect(x, 1050, 260, 600), '#7C4527', 5) + P(rect(x + 30, 1084, 200, 532), '#693720', 4) + L(f'M{x+30} 1616 V1084 H{x+230}', '#A8693C', 5))
    # floor boards and rug
    o.append(P(rect(-100, 1680, 1280, 340), '#8A5530', 7))
    o.append(''.join(L(f'M{540+(x-540)*.8:.0f} 1682 L{540+(x-540)*1.35:.0f} 1940', '#4A2814', 5) for x in range(-200, 1400, 170)))
    o.append(P('M80 1724 H1000 L1070 1880 H10Z', '#8E2A26', 7) + L('M112 1744 H968 L1022 1858 H58Z', '#D9A646', 12) + L('M160 1766 H918 L956 1834 H122Z', '#22495A', 16)
             + F('M540 1772 L640 1800 L540 1830 L440 1800Z', '#E3B45A') + F('M540 1786 L590 1800 L540 1816 L490 1800Z', '#22495A'))
    if STEP > 2:
        o.append('<rect x="-100" y="-100" width="1280" height="2120" filter="url(#brush)" opacity=".5" style="mix-blend-mode:soft-light"/>')
        o.append(sh(rect(-100, 1010, 1280, 60), '#1E0A06', .6) + sh(ell(440, 1540, 560, 240), '#1E0A06', .5) + sh(ell(420, 700, 250, 270), '#122019', .45))
    return ''.join(o)


def eye(ex, ey, rx, ry, px, py, cut, lw=7, iris=None, glint=True, pr=12):
    """a small eye: white, pupil, and a lid cut straight across at cut (0 open .. 1 shut)"""
    d = ell(ex, ey, rx, ry)
    cy = ey - ry + 2 * ry * cut
    inner = (F(ell(px, py, pr, pr * 1.15), INK) + (F(ell(px - 4, py - 5, 3.5), '#fff') if glint else ''))
    lid = F(rect(ex - rx - 9, ey - ry - 12, 2 * rx + 18, max(0, cy - (ey - ry - 12))), iris or '#EFE7DC') if cut > .02 else ''
    dx = rx * math.sqrt(max(.05, 1 - ((cy - ey) / ry) ** 2))
    return (F(d, '#FFFDF4') + clip(d, inner + lid) + L(d, INK, lw * .75) + (L(f'M{ex-dx-2:.0f} {cy:.0f} H{ex+dx+2:.0f}', INK, lw + 2) if cut > .02 else ''))


def person(s):
    b, flat = s['bob'], s['flat']
    k = s['shock'] * (1 - flat)
    o = []
    # stick legs of a chair back
    o.append(P('M176 850 Q324 812 472 850 L462 1240 H186Z', '#4E2414', 7) + P('M204 874 Q324 846 444 874 L436 1210 H212Z', '#7A3320', 5))
    o.append(L(f'M324 {790+b} V{880+b}', INK, 26))
    body = f'M270 {852+b} Q324 {826+b} 378 {852+b} C420 {920+b} 440 1040 452 1240 H196 C208 1040 228 {920+b} 270 {852+b}Z'
    o.append(L(f'M268 {894+b} Q178 990 190 1110 Q198 1160 250 1170 M380 {894+b} Q470 990 458 1110 Q450 1160 398 1170', INK, 22))
    o.append(P(body, '#2F62B8', 8) + clip(body, sh(f'M170 800 H262 C240 940 226 1080 232 1260 H170Z', '#0C1E4A', .7) + sh(ell(380, 920, 40, 90), '#8FB8F0', .6)))
    o.append(P(f'M270 {852+b} Q324 {922+b} 378 {852+b} Q324 {872+b} 270 {852+b}Z', '#F1E2C0', 5) + L(f'M226 1190 Q324 1210 424 1190', '#17376E', 8))
    h = []
    head = ell(0, 0, 164, 158)
    h.append(P(head, '#FBF6EC', 9) + clip(head, sh(ell(-168, 40, 90, 170), '#8C6A74', .55) + sh(ell(0, 176, 150, 44), '#8C6A74', .5) + sh(ell(130, -40, 40, 90), '#FFE9B0', .9)))
    # short dark hair: a cap and a flick
    h.append(P('M-166 -18 C-188 -140 -82 -190 10 -178 C10 -206 40 -228 78 -222 C58 -208 52 -194 60 -176 C142 -156 182 -90 164 -14 '
               'C146 -46 142 -70 122 -88 C84 -82 30 -92 2 -122 C-24 -92 -86 -80 -124 -90 C-144 -68 -152 -46 -166 -18Z', '#2A1810', 7)
             + L('M-112 -126 C-80 -156 -40 -166 -10 -164', '#7A4A30', 9))
    f = []
    for sd in (-1, 1):
        ex, ey = sd * 58, 14
        rx, ry = 31 + 5 * k, 27 + 16 * k
        px = ex + s['lx'] * (rx - 14); py = ey + s['ly'] * (ry - 15) + 6 * flat
        f.append(eye(ex, ey, rx, ry, px, py, .5 * flat, 8, None, True, 12 - 3 * k))
    up = 34 * k
    f.append(L(f'M-100 {-36-up*.6+10*flat:.0f} Q-62 {-52-up*1.3+16*flat:.0f} -24 {-38-up+20*flat:.0f} M24 {-38-up-4*flat:.0f} Q62 {-52-up*1.3-18*flat:.0f} 100 {-36-up*.6-20*flat:.0f}', INK, 14))
    if flat > .5: f.append(L('M-30 88 Q2 82 34 86', INK, 9))
    elif k < .2: f.append(L('M-18 82 Q2 94 22 82', INK, 8))
    else:
        d = ell(2, 90, 13 + 8 * k, 8 + 22 * k)
        f.append(F(d, '#5A1416') + clip(d, F(ell(4, 96 + 22 * k, 17, 12), '#D9605A')) + L(d, INK, 7))
    for sd in (-1, 1): f.append(F(ell(sd * 100, 60, 24, 13), '#F08A72', 'opacity=".5"'))
    h.append(G(''.join(f), f'translate({26*s["hturn"]:.1f} {26*(s["hdown"]-.25):.1f})'))
    o.append(G(''.join(h), f'translate({324+10*s["hturn"]:.1f} {648+b*.6-24*k:.1f}) rotate({10*s["hturn"]-3*k:.2f} 0 160)'))
    return ''.join(o)


def laptop():
    lid = 'M78 990 Q74 966 100 966 L424 966 Q450 966 454 990 L476 1222 L108 1230Z'
    return (P(lid, '#5C5F66', 8) + clip(lid, sh('M300 940 H380 L320 1240 H240Z', '#C9D0DC', .5) + sh(rect(60, 1180, 440, 60), '#1A1A22', .6))
            + P(ell(274, 1092, 24), '#C9963C', 5) + P('M84 1218 L502 1210 L508 1240 L90 1246Z', '#8B8E94', 7))


def desk():
    wood, lt = '#6A2E18', '#A85A30'
    o = []
    for x in (70, EDGE - 66):
        leg_d = (f'M{x-26} 1330 H{x+26} L{x+16} 1400 C{x+44} 1450 {x+36} 1500 {x+12} 1530 L{x+20} 1700 C{x+34} 1716 {x+30} 1744 {x+22} 1752 H{x-22} '
                 f'C{x-30} 1744 {x-34} 1716 {x-20} 1700 L{x-12} 1530 C{x-36} 1500 {x-44} 1450 {x-16} 1400Z')
        o.append(P(leg_d, wood, 7) + L(f'M{x+6} 1420 q18 46 -4 90', lt, 7))
    front = rect(-40, 1270, EDGE + 26, 124)
    o.append(P(front, wood, 8) + P(rect(120, 1292, 290, 80), '#7C3A1E', 5) + P(rect(470, 1292, 290, 80), '#7C3A1E', 5)
             + L('M120 1372 V1292 H410 M470 1372 V1292 H760', lt, 5) + P(ell(265, 1332, 15), '#D9A646', 4) + P(ell(615, 1332, 15), '#D9A646', 4))
    top = f'M-40 1238 L{EDGE} 1234 L{EDGE+10} 1282 L-40 1292Z'
    o.append(P(top, '#8E4524', 8) + L(f'M-30 1248 H{EDGE-4}', '#E5A060', 6) + clip(front, sh(rect(-40, 1280, EDGE + 40, 26), '#1C0804', .7)))
    return ''.join(o)


def cat(s):
    fur, dk = '#EF8A2B', '#B9561A'
    o = []
    tail = 'M560 1210 C470 1240 390 1220 398 1140 C406 1086 462 1090 456 1130'
    o.append(L(tail, INK, 42) + L(tail, fur, 30) + L('M398 1150l24 6M420 1210l12 -24', dk, 9))
    body = 'M598 960 C548 996 510 1090 512 1160 C512 1214 540 1240 580 1240 H668 C716 1240 732 1208 728 1158 C722 1080 690 996 650 960Z'
    o.append(P(body, fur, 8) + clip(body, F('M588 990 Q622 970 662 994 C688 1070 668 1160 622 1166 C576 1158 566 1064 588 990Z', '#FFF0D2')
                                   + L('M506 1090q34 2 48 20M508 1140q30 0 48 18M736 1096q-30 4 -44 22M738 1146q-28 -2 -46 16', dk, 12) + sh(ell(512, 1160, 50, 120), '#4A1604', .6) + sh(ell(626, 964, 90, 30), '#4A1604', .6)))
    o.append(P(ell(540, 1224, 44, 22), fur, 7))
    for x in (596, 646):
        o.append(L(f'M{x} 1132 L{x-2} 1222', INK, 34) + L(f'M{x} 1132 L{x-2} 1222', fur, 22) + P(ell(x - 2, 1226, 25, 16), '#FFF0D2', 6))
    return ''.join(o)


def cat_head(s):
    t, smug, lid = s['turn'], s['smug'], s['lid']
    fur, dk = '#EF8A2B', '#B9561A'
    h = []
    for sd in (-1, 1):
        h.append(P(f'M{sd*116} -34 Q{sd*134} -130 {sd*108} -156 Q{sd*68} -146 {sd*30} -96Z', fur, 8) + F(f'M{sd*98} -66 Q{sd*112} -116 {sd*100} -128 Q{sd*78} -120 {sd*56} -96Z', '#F4826A'))
    head = ell(0, 0, 130, 112)
    h.append(P(head, fur, 8) + clip(head, L('M0 -114v34M-36 -108l10 30M36 -108l-10 30', dk, 12) + F(ell(0, 62, 62, 40), '#FFF0D2')
                                   + sh(ell(-130, 30, 66, 120), '#4A1604', .55) + sh(ell(108, -40, 30, 66), '#FFE08A', .85)))
    f = []
    for sd in (-1, 1):
        x = sd * 48
        f.append(F(ell(sd * 90, 36, 23, 13), '#F4503C', f'opacity="{.65*smug:.2f}"'))
        if lid > .93: f.append(L(f'M{x-30} -4 Q{x} -38 {x+30} -4', INK, 11))
        else: f.append(eye(x, -12, 32, 34, x - 12, -4, lid * .9, 8, '#D8741F', True, 14))
    f.append(F('M-12 28 Q0 20 12 28 L0 42Z', '#A8303C'))
    f.append(L(f'M0 42 v7 M0 49 q-15 {16+6*smug:.0f} -{34+8*smug:.0f} {2-15*smug:.0f} M0 49 q15 {16+6*smug:.0f} {34+8*smug:.0f} {2-15*smug:.0f}', INK, 7))
    f.append(L('M-74 40l-84 -14M-74 56l-80 10M74 40l84 -14M74 56l80 10', '#FFF6E4', 4))
    h.append(G(''.join(f), f'translate({24*t:.1f} {-8*smug:.1f})'))
    return G(''.join(h), f'translate({626+12*t:.1f} {880-22*smug:.1f}) rotate({9*t-4*smug:.2f} 0 100)')


def front_leg(s):
    d, a, b = leg(s, 76, 34)
    px, py = s['px'], s['py']
    return (P(d, '#EF8A2B', 0) + L(a, INK, 8) + L(b, INK, 8) + P(ell(px, py, 33, 27), '#FFF0D2', 7) + L(f'M{px+14} {py-9}l18 2M{px+14} {py+8}l18 1', INK, 5))


def cup(s):
    handle = 'M58 -46 C136 -56 136 54 50 42'
    body = 'M-72 -82 H72 L62 60 Q58 86 32 86 H-32 Q-58 86 -62 60Z'
    o = [L(handle, INK, 36), L(handle, '#1F9E94', 22),
         P(body, '#22A89C', 8) + clip(body, sh(rect(24, -100, 70, 200), '#06403C', .7) + sh(rect(-50, -90, 20, 190), '#B8FFF0', .8) + F(rect(-90, -30, 180, 18), '#F1E2C0') + L('M-90 -2H90', '#D9A646', 7)),
         P(ell(0, -82, 72, 21), '#F1E2C0', 7), F(ell(0, -80, 55, 12), '#3A1A0C')]
    return G(''.join(o), f'translate({s["cx"]:.1f} {s["cy"]:.1f}) rotate({s["cr"]:.1f})')


def puddle(s):
    if not s['floor']: return ''
    return P('M790 1780 C760 1760 840 1750 872 1762 C910 1742 1010 1756 992 1782 C1032 1800 946 1822 896 1808 C840 1822 748 1804 790 1780Z', '#5A2A14', 6)


def coffee(s):
    if s['spill'] is None: return ''
    o = []
    d = splash(s)
    if d: o.append(P(d, '#6E3418', 7) + L(d, '#D99A5C', 7, 'transform="translate(10 9)" stroke-dasharray="40 70"'))
    for x, y, sz, a in drops(s):
        o.append(G(P(drop_path(sz), '#6E3418', 6) + F(ell(-sz * .35, sz * .2, sz * .2, sz * .34), '#F2C28A'), f'translate({x:.0f} {y:.0f}) rotate({a:.0f})'))
    return ''.join(o)


def shock_marks(s):
    m = s['mark']
    if m < .05: return ''
    d = 'M504 552 q24 -14 42 -34M520 622 q30 -2 52 -14M478 500 q10 -22 10 -48'
    return G(L(d, INK, 22) + L(d, '#FFF3D0', 11), f'translate(500 570) scale({m:.2f}) translate(-500 -570)')


def picture(t):
    DEFS.clear(); _n[0] = 0
    s = state(t)
    defs = ('<linearGradient id="dusk" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#5E8FA0"/><stop offset=".55" stop-color="#F2B46A"/><stop offset="1" stop-color="#E0744A"/></linearGradient>'
            '<filter id="soft" x="-60%" y="-60%" width="220%" height="220%" color-interpolation-filters="sRGB"><feGaussianBlur stdDeviation="14"/></filter>'
            '<filter id="brush" x="0" y="0" width="100%" height="100%" color-interpolation-filters="sRGB"><feTurbulence type="fractalNoise" baseFrequency=".022 .011" numOctaves="4" seed="7"/>'
            '<feColorMatrix type="matrix" values="1.8 0 0 0 -.4  1.8 0 0 0 -.4  1.8 0 0 0 -.4  0 0 0 0 1"/></filter>'
            f'<filter id="grain" x="0" y="0" width="100%" height="100%" color-interpolation-filters="sRGB"><feTurbulence type="fractalNoise" baseFrequency=".7" numOctaves="2" seed="{int(t*10+1e-6) % 4}"/>'
            '<feColorMatrix type="saturate" values="0"/></filter>'
            '<radialGradient id="glow"><stop offset="0" stop-color="#FFC25A" stop-opacity=".55"/><stop offset="1" stop-color="#FF9A30" stop-opacity="0"/></radialGradient>'
            '<radialGradient id="vig" cx="520" cy="860" r="1180" gradientUnits="userSpaceOnUse"><stop offset=".42" stop-color="#1A0600" stop-opacity="0"/><stop offset=".74" stop-color="#1A0600" stop-opacity=".34"/><stop offset="1" stop-color="#120300" stop-opacity=".78"/></radialGradient>'
            '<linearGradient id="beam" x1="1" y1="0" x2="0" y2=".8"><stop offset="0" stop-color="#FFD27A" stop-opacity=".42"/><stop offset="1" stop-color="#FFB04A" stop-opacity=".02"/></linearGradient>')
    contact = ''.join(sh(ell(x, DESK_Y + 4, w, 14), '#140400', .75) for x, w in ((290, 240), (600, 150))) + sh(ell(470, 1752, 480, 22), '#140400', .7)
    if t <= 2.22: contact += sh(ell(s['cx'], DESK_Y + 4, 84, 13), '#140400', .75)
    cupc = (puddle(s) + coffee(s) + cup(s)) if s['floor'] else (cup(s) + coffee(s))
    art = (room() + person(s) + laptop() + desk() + contact + G(cat(s) + cat_head(s), f'translate({CAT_DX} 0)') + front_leg(s) + ('' if s['floor'] else cupc) + shock_marks(s))
    low = cupc if s['floor'] else ''
    top = ''
    if STEP > 3:
        fl = 1 + .05 * math.sin(t * math.pi * 5) * math.sin(t * math.pi * 1.5)
        top = (f'<g style="mix-blend-mode:screen"><ellipse cx="599" cy="404" rx="{170*fl:.0f}" ry="{190*fl:.0f}" fill="url(#glow)"/>'
               '<path d="M690 260 L970 330 L520 1760 L-60 1560Z" fill="url(#beam)" filter="url(#soft)"/></g>')
        rr = random.Random(5)
        top += ''.join(F(ell(rr.uniform(300, 900) + 14 * math.sin(t * math.pi / 2 + i), rr.uniform(300, 1200) + 14 * math.cos(t * math.pi / 2 + i), rr.uniform(2, 5)), '#FFE9B8', f'opacity="{rr.uniform(.3,.7):.2f}"') for i in range(26))
        top += ('<rect width="1080" height="1920" fill="#FF9428" opacity=".16" style="mix-blend-mode:soft-light"/>'
                '<rect width="1080" height="1920" fill="url(#vig)"/>'
                '<rect width="1080" height="1920" filter="url(#grain)" opacity=".2" style="mix-blend-mode:soft-light"/>')
    return (f'<svg width="1080" height="1920" viewBox="0 0 1080 1920" style="display:block" xmlns="http://www.w3.org/2000/svg"><defs>{defs}{"".join(DEFS)}</defs>{art}{top}{low}</svg>')


if __name__ == '__main__':
    story.run(picture)
