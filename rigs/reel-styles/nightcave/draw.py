"""A very dim home office at night: moon in a big arch window, one candle by the cat, people and cat as warm small shapes.
python3 draw.py --t 2.3 --out still.png   (--step 1..4)"""
import math, random
import story
from kit import *

STEP = step_arg()     # 1 dark shapes, 2 moonlight, 3 candle light, 4 rim glows, soft air and grain
_n = [0]; DEFS = []
CANDLE = (384, 1116)
CX = CANDLE[0]


def clip(d, inner):
    _n[0] += 1; i = f'c{_n[0]}'
    DEFS.append(f'<clipPath id="{i}"><path d="{d}"/></clipPath>')
    return f'<g clip-path="url(#{i})">{inner}</g>'


def F(d, fill, extra=''): return f'<path d="{d}" fill="{fill}" {extra}/>'


def L(d, col, w, extra=''):
    return f'<path d="{d}" fill="none" stroke="{col}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round" {extra}/>'


def G(inner, tr): return f'<g transform="{tr}">{inner}</g>'


def glow(x, y, rx, ry, col, op, mode='screen'):
    i = f'g{col[1:]}'
    return f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" fill="url(#{i})" opacity="{op:.2f}" style="mix-blend-mode:{mode}"/>'


def S(d, fill, warm=(0, 0), cool=(0, 0), inner='', wc='#FFB25A', cc='#9CC4F4'):
    """one soft flat shape: no outline; a warm edge toward the candle, a cool edge toward the moon"""
    o = F(d, fill) + (clip(d, inner) if inner else '')
    r = ''
    if STEP >= 3 and warm != (0, 0): r += L(d, wc, 18, f'transform="translate({-warm[0]} {-warm[1]})" opacity=".62" filter="url(#b3)"')
    if STEP >= 4 and cool != (0, 0): r += L(d, cc, 12, f'transform="translate({-cool[0]*.7:.0f} {-cool[1]*.7:.0f})" opacity=".34" filter="url(#b3)"')
    return o + (clip(d, r) if r else '')


def rect(x, y, w, h): return f'M{x} {y}h{w}v{h}h{-w}z'


def room(t):
    r = random.Random(3)
    moon = STEP >= 2
    o = [F(rect(-100, -100, 1280, 2120), 'url(#wall)')]
    # big arch window with a thick rounded frame
    arch = 'M556 1096 V540 C556 330 660 204 802 204 C944 204 1048 330 1048 540 V1096Z'
    o.append(F('M520 1120 V540 C520 300 642 162 802 162 C962 162 1084 300 1084 540 V1120Z', '#3A4766' if moon else '#2A3350'))
    o.append(F(arch, 'url(#sky)' if moon else '#1B2440'))
    inside = ''
    if moon:
        inside += ''.join(F(ell(r.uniform(560, 1040), r.uniform(230, 660), r.uniform(1.8, 3.8)), '#DDEBFF', f'opacity="{.45+.4*abs(math.sin(i+t*math.pi/2)):.2f}"') for i in range(40))
        inside += glow(872, 420, 250, 250, '#BFD8FF', .75) + F(ell(872, 420, 82), '#F6F4E4') + F(ell(848, 398, 17, 14) + ell(898, 440, 24, 20) + ell(884, 388, 9), '#DCDEDA')
        inside += F('M540 830 C620 776 690 788 752 826 C830 758 920 750 1070 826 V1100 H540Z', '#304A74')
        inside += F('M540 930 C660 880 760 902 836 938 C920 888 990 884 1070 918 V1100 H540Z', '#22365A')
        inside += F(''.join(rect(x, y, 9, 12) for x, y in ((602, 962), (650, 988), (936, 936), (988, 960))), '#FFC766')
    inside += L('M802 204 V1096 M556 704 H1048', '#3A4766' if moon else '#2A3350', 20)
    o.append(clip(arch, inside))
    o.append(F('M506 1090 Q802 1074 1098 1090 L1094 1132 Q802 1118 510 1132Z', '#4A587A' if moon else '#323C5A'))
    # left wall: shelf, books, a hanging plant, a small frame; all barely there
    o.append(F(rect(56, 366, 270, 18), '#3B3450'))
    for x, w, h, c in ((74, 30, 112, '#4A3A58'), (108, 24, 134, '#2F4A62'), (136, 36, 96, '#5A3C46'), (176, 26, 122, '#40425F')):
        o.append(F(rect(x, 366 - h, w, h), c))
    o.append(F('M250 366 q-6 -54 34 -54 q40 0 32 54z', '#5A3C46') + F('M278 314 q-46 -20 -52 -66 q40 4 52 46 q-2 -58 24 -82 q22 34 -10 84 q22 -34 56 -34 q-8 46 -58 56z', '#274A4A'))
    o.append(F(rect(372, 236, 110, 140), '#3B3450') + F(rect(384, 248, 86, 116), '#22304C') + F('M384 340 l30 -36 l20 22 l16 -16 l20 26 v28 h-86z', '#34486A'))
    # floor and a round rug
    o.append(F(rect(-100, 1700, 1280, 340), '#141B2E') + L('M-100 1700 H1180', '#3A486A', 5) + F(ell(470, 1812, 470, 62), '#2A2844') + L(ell(470, 1812, 380, 42), '#46406A', 8))
    return ''.join(o)


def candle(t):
    fl = 1 + .09 * math.sin(t * math.pi * 7) * math.cos(t * math.pi * 2.5)
    o = F(ell(CX, 1234, 52, 12), '#B98548') + F(f'M{CX-20} 1160 Q{CX} 1152 {CX+20} 1160 V1230 Q{CX} 1238 {CX-20} 1230Z', '#F2DDB4')
    o += F(f'M{CX-20} 1160 q4 30 14 22 q6 -6 4 -20z', '#FFF0CE') + L(f'M{CX} 1156 V1140', '#3A1E10', 5)
    if STEP >= 3:
        lean = 5 * math.sin(t * math.pi * 3.5)
        o += F(f'M{CX+lean:.0f} {1140-66*fl:.0f} C{CX+24+lean:.0f} {1096} {CX+20} 1142 {CX} 1144 C{CX-20} 1142 {CX-24+lean:.0f} 1096 {CX+lean:.0f} {1140-66*fl:.0f}Z', '#FFC14E')
        o += F(ell(CX, 1126, 8, 15), '#FFF6D0')
    return o


def person(s):
    b, flat = s['bob'], s['flat']
    k = s['shock'] * (1 - flat)
    o = []
    # a small round bundle in a blue sweater
    body = f'M324 {752+b} C236 {752+b} 176 {834+b} 158 {954+b} C142 1060 140 1160 146 1248 H502 C508 1160 506 1060 490 {954+b} C472 {834+b} 412 {752+b} 324 {752+b}Z'
    o.append(S(body, '#38548C' if STEP >= 3 else '#2B406C', (24, 4), (14, -12)))
    o.append(S(f'M250 {774+b} Q324 {838+b} 398 {774+b} Q384 {748+b} 324 {750+b} Q264 {748+b} 250 {774+b}Z', '#4B69A4', (6, -8)))
    o.append(L(f'M206 {980+b} Q190 1070 206 1150 M444 {980+b} Q462 1070 444 1150', '#263C68', 8))
    skin = '#C98A66' if STEP >= 3 else '#6E5A68'
    h = []
    head = ell(0, 0, 122, 126)
    h.append(S(ell(-116, 20, 24, 32), skin, (4, 0)) + S(ell(116, 20, 24, 32), skin, (12, 0)))
    h.append(S(head, skin, (20, 0), (12, -14), inner=glow(30, 60, 140, 130, '#FFB25A', .5) if STEP >= 3 else ''))
    hair = 'M-128 16 C-148 -92 -78 -156 6 -150 C16 -172 40 -182 66 -176 C52 -166 48 -156 52 -146 C112 -128 144 -70 128 14 C112 -20 108 -44 92 -60 C58 -50 8 -62 -16 -88 C-40 -62 -80 -52 -100 -56 C-114 -40 -120 -14 -128 16Z'
    h.append(S(hair, '#2A1C2A', (14, 0), (10, -14), wc='#D9803C'))
    f = []
    for sd in (-1, 1):
        ex, ey = sd * 46, 6
        rx, ry = 25 + 6 * k, 24 + 14 * k
        d = ell(ex, ey, rx, ry)
        px = ex + s['lx'] * (rx - 11); py = ey + s['ly'] * (ry - 12) + 5 * flat
        inner = F(ell(px, py, 11.5 - 2 * k), '#140A12') + F(ell(px - 3, py - 4, 3), '#FFF')
        if flat > .02: inner += F(rect(ex - rx - 2, ey - ry - 4, 2 * rx + 4, ry * 1.05 * flat + 4), skin)
        f.append(F(d, '#FFF2E0') + clip(d, inner))
        if flat > .5: f.append(L(f'M{ex-rx+2} {ey-ry+ry*1.05*flat:.0f} H{ex+rx-2}', '#3A1E22', 8))
    up = 28 * k
    f.append(L(f'M-76 {-32-up*.6+8*flat:.0f} Q-48 {-46-up*1.3+14*flat:.0f} -20 {-34-up+18*flat:.0f} M20 {-34-up-2*flat:.0f} Q48 {-46-up*1.3-14*flat:.0f} 76 {-32-up*.6-16*flat:.0f}', '#35202A', 11))
    if flat > .5: f.append(L('M-22 66 H26', '#4A2026', 8))
    elif k < .2: f.append(L('M-16 62 Q2 74 20 62', '#5A2830', 7))
    else: f.append(F(ell(2, 70, 11 + 7 * k, 6 + 19 * k), '#2A0A12'))
    for sd in (-1, 1): f.append(F(ell(sd * 80, 44, 22, 12), '#E0705A', 'opacity=".35" filter="url(#b3)"'))
    h.append(G(''.join(f), f'translate({22*s["hturn"]:.1f} {22*(s["hdown"]-.25):.1f})'))
    o.append(G(''.join(h), f'translate({324+10*s["hturn"]:.1f} {648+b*.6-20*k:.1f}) rotate({10*s["hturn"]-3*k:.2f} 0 130)'))
    return ''.join(o)


def laptop():
    lid = 'M72 990 Q68 966 92 966 L428 966 Q452 966 456 990 L478 1222 L102 1230Z'
    return (S(lid, '#2C3858', (20, 0), (8, -12), inner=glow(470, 1180, 260, 300, '#FFB25A', .5) if STEP >= 3 else '')
            + F(ell(272, 1094, 22), '#BFD4FF', 'opacity=".9"') + S('M78 1216 L504 1208 L510 1240 L86 1246Z', '#48547A', (10, -8)))


def desk():
    wood = '#4A2C2C' if STEP >= 3 else '#2E2434'
    top = f'M-40 1236 L{EDGE} 1232 Q{EDGE+20} 1236 {EDGE+14} 1262 L{EDGE+2} 1310 L-40 1316Z'
    o = F('M58 1304 H104 L94 1760 H68Z', '#2C1C26') + F(f'M{EDGE-80} 1304 H{EDGE-32} L{EDGE-42} 1760 H{EDGE-68}Z', '#2C1C26')
    o += S(top, wood, (0, -10), (14, -8), inner=glow(440, 1240, 440, 130, '#FFB25A', .9) if STEP >= 3 else '')
    if STEP >= 3: o += L(f'M140 1240 H{EDGE}', '#E59A58', 5, 'opacity=".75" filter="url(#b3)"')
    return o


def cat(s):
    fur, dk = '#C76A2C' if STEP >= 3 else '#63404A', '#8E421C'
    tail = 'M580 1210 C530 1262 420 1266 424 1200 C428 1160 470 1176 458 1198'
    o = [L(tail, fur, 40)]
    body = 'M614 946 C566 960 530 1070 520 1150 C516 1206 540 1242 580 1242 H664 C712 1242 732 1206 726 1150 C716 1064 684 960 636 946Z'
    o.append(S(body, fur, (-18, 0), (14, -10), inner=(glow(520, 1150, 120, 180, '#FFB25A', .75) if STEP >= 3 else '')
                 + F('M598 990 C640 990 660 1070 640 1140 C620 1170 580 1160 570 1130 C560 1066 570 1010 598 990Z', '#F2C58E', 'opacity=".8"')
                 + L('M722 1090 q-30 4 -44 22 M726 1146 q-30 -2 -46 14', dk, 12)))
    for x in (592, 642):
        o.append(S(f'M{x-17} 1130 C{x-22} 1180 {x-26} 1222 {x-18} 1236 Q{x} 1248 {x+18} 1236 C{x+26} 1222 {x+16} 1180 {x+15} 1130Z', fur, (-12, 0), (8, -8)))
    return ''.join(o)


def cat_head(s):
    t, smug, lid = s['turn'], s['smug'], s['lid']
    fur, dk = '#D4762F' if STEP >= 3 else '#6E4650', '#8E421C'
    h = []
    for sd in (-1, 1):
        h.append(S(f'M{sd*104} -26 Q{sd*122} -122 {sd*98} -144 Q{sd*62} -132 {sd*24} -84Z', fur, (-10, 0), (10, -10)))
        h.append(F(f'M{sd*88} -56 Q{sd*100} -108 {sd*90} -118 Q{sd*68} -108 {sd*48} -82Z', '#C9605A', 'opacity=".85"'))
    head = 'M0 -100 C72 -100 118 -58 120 0 L136 30 L112 38 C92 82 50 100 0 100 C-50 100 -92 82 -112 38 L-136 30 L-120 0 C-118 -58 -72 -100 0 -100Z'
    h.append(S(head, fur, (-20, 0), (12, -14), inner=(glow(-90, 70, 150, 130, '#FFB25A', .7) if STEP >= 3 else '')
               + L('M0 -104v30 M-32 -98l9 26 M32 -98l-9 26', dk, 11) + F(ell(0, 56, 54, 36), '#F2CB98', 'opacity=".85"')))
    f = []
    for sd in (-1, 1):
        x = sd * 45
        if smug > .2: f.append(F(ell(sd * 82, 34, 24, 13), '#FF5A48', f'opacity="{.55*smug:.2f}" filter="url(#b3)"'))
        if lid > .93:
            f.append(L(f'M{x-29} -4 Q{x} -36 {x+29} -4', '#FFE08A', 11))
        else:
            d = ell(x, -12, 31, 32); cy = -44 + 64 * lid
            if STEP >= 4: f.append(glow(x, -6, 62, 56, '#FFD25A', .5))
            f.append(F(d, '#FFDF5E') + clip(d, F(ell(x - 12, -2, 10, 24), '#1A0C08') + F(ell(x - 15, -6, 4), '#fff') + F(rect(x - 40, -60, 80, cy + 60), '#A9561F'))
                     + L(f'M{x-32} {cy:.0f} Q{x} {cy+7:.0f} {x+32} {cy:.0f}', '#2A1008', 10))
    f.append(F('M-12 26 Q0 18 12 26 L0 40Z', '#8E2430'))
    f.append(L(f'M0 40 v6 M0 46 q-15 {15+6*smug:.0f} -{33+8*smug:.0f} {2-15*smug:.0f} M0 46 q15 {15+6*smug:.0f} {33+8*smug:.0f} {2-15*smug:.0f}', '#2A1008', 8))
    f.append(L('M-62 38 l-86 -12 M-62 52 l-80 12 M62 38 l86 -12 M62 52 l80 12', '#FFE6C4', 3.5, 'opacity=".8"'))
    h.append(G(''.join(f), f'translate({24*t:.1f} {-8*smug:.1f})'))
    return G(''.join(h), f'translate({624+12*t:.1f} {884-22*smug:.1f}) rotate({9*t-4*smug:.2f} 0 90)')


def front_leg(s):
    d, a, b = leg(s, 78, 40)
    px, py = s['px'], s['py']
    fur = '#D4762F' if STEP >= 3 else '#6E4650'
    _n[0] += 1; i = f'lg{_n[0]}'
    DEFS.append(f'<linearGradient id="{i}" x1="650" y1="1072" x2="{px:.0f}" y2="{py:.0f}" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="{fur}" stop-opacity="0"/><stop offset=".17" stop-color="{fur}"/></linearGradient>')
    o = F(d, f'url(#{i})')
    if STEP >= 4: o += L(a, '#9CC4F4', 6, 'opacity=".8"') + L(b, '#8E421C', 6)
    return o + S(ell(px, py, 34, 28), '#F0C28C', (-8, 0), (8, -10))


def cup(s):
    handle = 'M58 -46 C136 -56 136 54 50 42'
    body = 'M-72 -82 H72 L62 60 Q58 86 32 86 H-32 Q-58 86 -62 60Z'
    teal = '#2A8E92' if STEP >= 3 else '#24516A'
    o = [L(handle, teal, 28), L(handle, '#A8E4F0', 6, 'transform="translate(9 -4)" opacity=".75"') if STEP >= 4 else '',
         S(body, teal, (-20, 0), (18, -6), inner=glow(-70, 30, 100, 130, '#FFB25A', .8) if STEP >= 3 else ''),
         F(ell(0, -82, 72, 21), '#BFE6E4'), F(ell(0, -80, 57, 13), '#2E140C')]
    return G(''.join(o), f'translate({s["cx"]:.1f} {s["cy"]:.1f}) rotate({s["cr"]:.1f})')


def coffee(s):
    o = []
    if s['floor']:
        d = 'M790 1780 C760 1760 840 1750 872 1762 C910 1742 1010 1756 992 1782 C1032 1800 946 1822 896 1808 C840 1822 748 1804 790 1780Z'
        o.append(S(d, '#4A2418', (-8, 0), (6, -10), cc='#BFD8FF'))
    if s['spill'] is None: return ''.join(o)
    d = splash(s)
    if d: o.append(S(d, '#8A4A26', (-16, 0), (12, -12), wc='#FFC070', cc='#D4E6FF'))
    for x, y, sz, a in drops(s):
        o.append(G(F(drop_path(sz), '#A45C30') + F(ell(-sz * .3, sz * .2, sz * .24, sz * .4), '#FFD6A0'), f'translate({x:.0f} {y:.0f}) rotate({a:.0f})'))
    return ''.join(o)


def shock_marks(s):
    m = s['mark']
    if m < .05: return ''
    d = 'M466 572 q22 -12 36 -30 M478 634 q28 -2 48 -12 M442 530 q10 -20 10 -44'
    return G(L(d, '#FFE2A8', 11), f'translate(480 590) scale({m:.2f}) translate(-480 -590)')


def picture(t):
    DEFS.clear(); _n[0] = 0
    s = state(t)
    rg = lambda c: f'<radialGradient id="g{c[1:]}"><stop offset="0" stop-color="{c}" stop-opacity=".85"/><stop offset=".45" stop-color="{c}" stop-opacity=".32"/><stop offset="1" stop-color="{c}" stop-opacity="0"/></radialGradient>'
    defs = ('<linearGradient id="wall" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#18203A"/><stop offset=".55" stop-color="#2A3454"/><stop offset="1" stop-color="#161C30"/></linearGradient>'
            '<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#2E4A80"/><stop offset="1" stop-color="#6C90C0"/></linearGradient>'
            + rg('#FFB25A') + rg('#BFD8FF') + rg('#FFD25A')
            + '<filter id="haze" filterUnits="userSpaceOnUse" x="-300" y="0" width="1700" height="2000" color-interpolation-filters="sRGB"><feGaussianBlur stdDeviation="46"/></filter>'
            '<filter id="b3" x="-40%" y="-40%" width="180%" height="180%" color-interpolation-filters="sRGB"><feGaussianBlur stdDeviation="3"/></filter>'
            f'<filter id="grain" x="0" y="0" width="100%" height="100%" color-interpolation-filters="sRGB"><feTurbulence type="fractalNoise" baseFrequency=".55" numOctaves="2" seed="{int(t*15+1e-6) % 5}"/>'
            '<feColorMatrix type="saturate" values="0"/></filter>'
            '<radialGradient id="vig" cx="560" cy="900" r="1180" gradientUnits="userSpaceOnUse"><stop offset=".5" stop-color="#05070F" stop-opacity="0"/><stop offset="1" stop-color="#05070F" stop-opacity=".6"/></radialGradient>')
    fl = 1 + .06 * math.sin(t * math.pi * 7) * math.cos(t * math.pi * 2.5)
    light = glow(CANDLE[0], CANDLE[1], 520 * fl, 500 * fl, '#FFB25A', .5) if STEP >= 3 else ''
    contact = ''.join(F(ell(x, DESK_Y + 4, w, 11), '#120810', 'opacity=".6" filter="url(#b3)"') for x, w in ((290, 230), (620, 110)))
    if t <= 2.22: contact += F(ell(s['cx'], DESK_Y + 4, 80, 10), '#120810', 'opacity=".6" filter="url(#b3)"')
    cupc = coffee(s) + cup(s) if s['floor'] else cup(s) + coffee(s)
    art = (room(t) + light + person(s) + laptop() + desk() + contact + G(cat(s) + cat_head(s), f'translate({CAT_DX} 0)') + candle(t)
           + front_leg(s) + cupc + shock_marks(s))
    top = ''
    if STEP >= 3:
        top += glow(CANDLE[0], 1110, 150 * fl, 150 * fl, '#FFB25A', .8)
    if STEP >= 4:
        rr = random.Random(5)
        # low drifting haze, as in the cave film
        top += '<g filter="url(#haze)">' + ''.join(F(ell(x + 30 * math.sin(t * math.pi / 2 + i), y, rx, ry), '#8FA0C4', f'opacity="{o}"')
                for i, (x, y, rx, ry, o) in enumerate(((180, 1500, 380, 70, .13), (860, 1330, 300, 60, .10), (520, 1690, 560, 80, .15), (260, 560, 300, 60, .07)))) + '</g>'
        top += glow(830, 520, 420, 520, '#BFD8FF', .14) + glow(880, 1760, 250, 120, '#BFD8FF', .35)
        top += ''.join(F(ell(rr.uniform(120, 1000) + 12 * math.sin(t * math.pi / 2 + i), rr.uniform(500, 1300) + 12 * math.cos(t * math.pi / 2 + i), rr.uniform(1.5, 4)), '#FFD9A0', f'opacity="{rr.uniform(.2,.6):.2f}"') for i in range(22))
        top += ('<rect width="1080" height="1920" fill="url(#vig)"/>'
                '<rect width="1080" height="1920" filter="url(#grain)" opacity=".22" style="mix-blend-mode:soft-light"/>')
    return (f'<svg width="1080" height="1920" viewBox="0 0 1080 1920" style="display:block" xmlns="http://www.w3.org/2000/svg"><defs>{defs}{"".join(DEFS)}</defs>{art}{top}</svg>')


if __name__ == '__main__':
    story.run(picture)
