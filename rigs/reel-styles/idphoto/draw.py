"""Glossy studio ID photo: airbrushed faces, flat blue wall, flash shadow, white print border; the flash at the tip
turns it into a photo booth strip.  python3 draw.py --t 2.3 --out still.png   (--step 1..4)"""
import math
import story
from kit import *

STEP = step_arg()     # 1 flat cut shapes, 2 airbrushed volume, 3 studio light and shadow, 4 flash print
_n = [0]; DEFS = []
NAVY, HAIR = '#22418F', '#1B1620'


def uid(p):
    _n[0] += 1; return f'{p}{_n[0]}'


def clip(d, inner):
    i = uid('c'); DEFS.append(f'<clipPath id="{i}"><path d="{d}"/></clipPath>')
    return f'<g clip-path="url(#{i})">{inner}</g>'


def F(d, fill, extra=''): return f'<path d="{d}" fill="{fill}" {extra}/>'


def L(d, col, w, extra=''):
    return f'<path d="{d}" fill="none" stroke="{col}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round" {extra}/>'


def G(inner, tr): return f'<g transform="{tr}">{inner}</g>'


def soft(d, col, blur=2, op=1):
    """a sprayed patch"""
    if STEP < 2: return ''
    return F(d, col, f'filter="url(#b{blur})" opacity="{op}"')


def vol(d, flat, light, dark, cx=.38, cy=.3, r=.75, edge=None, inner=''):
    """one smooth shape: flat colour, then a round airbrush from light to dark, then a fine darker edge"""
    if STEP == 1: fill = flat
    else:
        i = uid('g')
        DEFS.append(f'<radialGradient id="{i}" cx="{cx}" cy="{cy}" r="{r}"><stop offset="0" stop-color="{light}"/><stop offset=".55" stop-color="{flat}"/><stop offset="1" stop-color="{dark}"/></radialGradient>')
        fill = f'url(#{i})'
    return F(d, fill) + (clip(d, inner) if inner else '') + L(d, edge or dark, 3.5)


def glint(x, y, s=1):
    """the square light of a studio softbox in an eye"""
    return f'<rect x="{x-6*s:.1f}" y="{y-7*s:.1f}" width="{11*s:.1f}" height="{13*s:.1f}" rx="{2.5*s:.1f}" fill="#fff"/>' if STEP > 2 else ''


def room():
    o = [F('M-100 -100H1180V2020H-100Z', 'url(#wall)' if STEP > 2 else '#3590E4')]
    # window: white studio-printed frame, calm sky, cream curtain
    win = 'M654 250 H966 Q984 250 984 268 V678 Q984 696 966 696 H654 Q636 696 636 678 V268 Q636 250 654 250Z'
    o.append(F(win, '#FBFAF4', 'filter="url(#cast)"' if STEP > 2 else ''))
    glass = 'M668 284 H952 V664 H668Z'
    o.append(F(glass, 'url(#sky)' if STEP > 1 else '#BFE3FF'))
    o.append(clip(glass, soft(ell(760, 640, 130, 80), '#7DBB7A', 2) + soft(ell(900, 660, 120, 90), '#5FA56B', 2) + soft(ell(780, 380, 90, 34), '#fff', 9, .9)))
    o.append(L('M810 284 V664 M668 466 H952', '#FBFAF4', 20) + L('M624 706 H996', '#E6E2D6', 26))
    curtain = 'M936 214 C1010 208 1110 214 1130 220 L1130 800 C1080 812 1040 790 1006 806 C960 780 944 700 952 600 C962 460 936 330 936 214Z'
    o.append(F(curtain, '#FFD98A', 'filter="url(#cast)"' if STEP > 2 else ''))
    if STEP > 1:
        o.append(clip(curtain, ''.join(soft(f'M{x} 200 C{x+26} 420 {x-20} 600 {x+10} 820 L{x+34} 820 C{x+6} 600 {x+52} 420 {x+26} 200Z', '#E9AE4E', 9) for x in (952, 1010, 1070))))
    o.append(L('M610 222 H1140', '#C9C4B8', 16))
    # polished floor
    floor = 'M-100 1668 H1180 V2020 H-100Z'
    o.append(F(floor, 'url(#floor)' if STEP > 1 else '#1F5C9C') + L('M-100 1668 H1180', '#174A80', 6))
    return ''.join(o)


def person(s):
    b, flat = s['bob'], s['flat']
    k = s['shock'] * (1 - flat)
    o = []
    torso = f'M262 {822+b} C186 {836+b} 130 {884+b} 110 {966+b} C90 1060 88 1150 88 1262 H560 C560 1150 556 1060 536 {966+b} C514 {884+b} 462 {836+b} 386 {822+b} Q324 {860+b} 262 {822+b}Z'
    neck = f'M272 {740+b} C276 {800+b} 270 {826+b} 250 {836+b} Q324 {916+b} 398 {836+b} C378 {826+b} 372 {800+b} 376 {740+b}Z'
    o.append(vol(neck, '#E3A074', '#F4C099', '#B8704C', inner=soft(ell(324, 790+b, 90, 30), '#A85F40', 9, .8)))
    o.append(vol(torso, NAVY, '#4468C4', '#122359', .35, .15, .9, inner=soft(f'M150 {990+b} Q170 1090 140 1200', 'none', 9)
                 + soft(ell(150, 1140, 34, 170), '#0E1C4A', 9, .7) + soft(ell(498, 1130, 34, 180), '#0E1C4A', 9, .8) + L('M178 1000 Q196 1090 174 1180 M470 992 Q450 1090 478 1178', '#142A66', 5) + L(f'M324 {882+b} V1100', '#17306F', 5)))
    for sd in (-1, 1):
        x = 324 + sd * 16
        o.append(vol(f'M{324+sd*52} {818+b} Q{324+sd*24} {858+b} 324 {880+b} L{324+sd*46} {934+b} L{324+sd*104} {850+b}Z', '#F4F6FB', '#FFFFFF', '#C3CDE4'))
    o.append(F(ell(324, 956+b, 8), '#DCE3F5') + F(ell(324, 1030+b, 8), '#DCE3F5'))
    h = []
    # hair behind, ears
    h.append(vol('M-168 20 C-196 -140 -96 -214 10 -210 C130 -212 196 -120 166 30 C160 50 140 60 130 50 L-132 52 C-150 62 -166 44 -168 20Z', HAIR, '#453A52', '#0C0910'))
    for sd in (-1, 1):
        h.append(vol(ell(sd * 148, 24, 27, 44), '#EAA97C', '#F8C8A0', '#B8704C') + soft(ell(sd * 150, 26, 10, 22), '#C07450', 2, .9))
    face = 'M0 -166 C96 -166 146 -100 146 -4 C146 58 132 104 96 138 C66 168 36 182 0 182 C-36 182 -66 168 -96 138 C-132 104 -146 58 -146 -4 C-146 -100 -96 -166 0 -166Z'
    h.append(vol(face, '#EDB186', '#FFDCC0', '#C57E56', .4, .34, .7, inner=
                 soft(ell(-90, 62, 40, 26), '#F2736A', 9, .5) + soft(ell(90, 62, 40, 26), '#F2736A', 9, .5) + soft(ell(-30, -92, 62, 26), '#FFF0DF', 9, .75)
                 + soft(ell(0, -138, 150, 24), '#9A5636', 9, .6) + soft(ell(140, 40, 24, 100), '#A9603F', 9, .55)))
    top = ('M-154 -4 C-176 -130 -90 -208 14 -204 C118 -204 176 -126 154 -2 C146 -44 138 -68 128 -86 C86 -74 20 -84 -28 -132 '
           'C-52 -98 -92 -78 -128 -76 C-140 -56 -146 -34 -154 -4Z')
    h.append(vol(top, HAIR, '#4C4058', '#0C0910', .34, .2, .7, inner=soft('M-124 -126 C-86 -180 -18 -190 6 -174 C-40 -168 -80 -146 -108 -108Z', '#8E82A8', 2, .9)
                 + soft('M38 -184 C88 -176 122 -148 134 -112 C104 -138 74 -156 34 -164Z', '#7D7098', 2, .8)) + L('M-28 -132 Q-6 -176 30 -198', '#0C0910', 5))
    f = []
    for sd in (-1, 1):
        ex, ey = sd * 62, 2
        hh = 25 + 17 * k - 9 * flat                       # how open
        eye = f'M{ex-40} {ey+2} Q{ex} {ey-hh*1.65:.1f} {ex+40} {ey-2} Q{ex} {ey+hh*1.25:.1f} {ex-40} {ey+2}Z'
        px, py = ex + s['lx'] * 17, ey + s['ly'] * (hh * .42) + 2 * flat
        iris = F(ell(px, py, 20 - 3 * k), '#4A2A18') + F(ell(px, py, 9), '#120B08') + glint(px - 6, py - 7, .9)
        f.append(soft(ell(ex, ey - 8, 46, 30), '#C98560', 9, .55))
        f.append(F(eye, '#FFFBF7') + clip(eye, iris + soft(f'M{ex-44} {ey-hh*1.2:.0f}h88v16h-88z', '#7A4A36', 2, .45)))
        f.append(L(f'M{ex-42} {ey+2} Q{ex} {ey-hh*1.65:.1f} {ex+42} {ey-3}', '#2A1712', 9 + 2 * flat) + L(f'M{ex-32} {ey+hh*.62:.1f} Q{ex} {ey+hh*1.3:.1f} {ex+32} {ey+hh*.55:.1f}', '#B5714F', 3))
    up = 26 * k
    f.append(F(f'M-112 {-46-up*.5+flat*8} Q-72 {-72-up*1.3+flat*16} -24 {-56-up+flat*14} L-26 {-45-up+flat*14} Q-72 {-55-up*1.3+flat*16} -112 {-46-up*.5+flat*8}Z', '#22161A'))
    f.append(F(f'M112 {-46-up*.5-flat*14} Q72 {-72-up*1.3-flat*8} 24 {-56-up+flat*2} L26 {-45-up+flat*2} Q72 {-55-up*1.3-flat*8} 112 {-46-up*.5-flat*14}Z', '#22161A'))
    f.append(soft('M-4 4 Q14 44 22 58 Q4 68 -10 62 Q8 40 -4 4Z', '#B66E4A', 2, .85) + L('M-20 62 Q-8 74 2 68 Q12 74 24 60', '#9A5536', 4.5) + soft(ell(-4, 46, 9, 20), '#FFE6D2', 2, .9))
    if flat > .5: f.append(F('M-44 120 Q0 110 46 116 Q0 126 -44 120Z', '#A84A48') + L('M-48 120 Q0 116 50 115', '#6E2A30', 5))
    elif k < .2: f.append(F('M-40 114 Q-14 104 0 112 Q14 104 40 114 Q20 136 0 136 Q-20 136 -40 114Z', '#C25A58') + L('M-42 114 Q0 122 42 113', '#7C3036', 4.5) + soft(ell(-6, 127, 14, 4), '#FFC0B8', 2))
    else:
        d = ell(2, 124, 22 + 9 * k, 10 + 27 * k)
        f.append(F(d, '#4A1018') + clip(d, F(f'M-40 {124-10-27*k:.0f}h90v{10+8*k:.0f}h-90z', '#FFF6EE') + soft(ell(4, 132 + 27 * k, 26, 18), '#E06868', 2)) + L(d, '#B54A4C', 8))
    h.append(G(''.join(f), f'translate({18*s["hturn"]:.1f} {16*(s["hdown"]-.25):.1f})'))
    o.append(G(''.join(h), f'translate({324+8*s["hturn"]:.1f} {648+b*.5-18*k:.1f}) rotate({9*s["hturn"]-3*k:.2f} 0 160)'))
    return ''.join(o)


def laptop():
    lid = 'M62 978 Q58 952 86 952 L434 952 Q462 952 466 978 L488 1222 L98 1230Z'
    return (vol(lid, '#C9CFDA', '#F4F7FD', '#7F8798', .3, .1, 1.0, inner=soft('M120 940 L220 940 L150 1240 L70 1240Z', '#fff', 9, .65))
            + vol(ell(274, 1088, 28), '#F4F6FA', '#FFFFFF', '#B9C0CE') + vol('M74 1216 L512 1208 L518 1242 L80 1248Z', '#AEB5C4', '#E6EAF2', '#6C7485'))


def desk():
    wood = lambda d: vol(d, '#C98A50', '#EDBB7E', '#8A5428', .3, .1, 1.0)
    top = f'M-40 1238 L{EDGE} 1232 Q{EDGE+16} 1234 {EDGE+14} 1256 L{EDGE+6} 1320 L-40 1328Z'
    return (wood('M48 1316 L104 1316 L96 1766 L62 1766Z') + wood(f'M{EDGE-92} 1316 L{EDGE-34} 1316 L{EDGE-44} 1766 L{EDGE-80} 1766Z')
            + vol(top, '#CE9055', '#F0C28A', '#8E572A', .35, 0, 1.1, inner=soft('M-40 1244 H880 V1258 H-40Z', '#FFE3BC', 2, .95)
                  + L(f'M-40 1284 Q300 1274 {EDGE+10} 1282 M60 1302 Q400 1312 700 1298', '#B0743F', 3, 'opacity=".7"')))


def cat(s):
    fur, li, dk = '#F0932F', '#FFC670', '#B45914'
    tail = 'M560 1214 C470 1246 366 1236 368 1140 C370 1086 420 1070 446 1090'
    o = [L(tail, dk, 60), L(tail, fur, 52), soft(ell(398, 1184, 22, 40), li, 9, .8) + L('M382 1150l36 6M404 1212l14 -34M446 1228l2 -34', '#C4641A', 12)]
    body = ('M558 944 C514 968 494 1040 494 1100 C468 1134 466 1210 506 1234 C526 1246 570 1244 600 1242 L690 1240 '
            'C740 1232 750 1180 736 1120 C724 1040 700 970 652 944Z')
    stripes = L('M488 1096q48 4 66 28M480 1152q44 0 68 24M752 1092q-42 6 -60 30M750 1154q-38 0 -58 22', '#C4641A', 17, 'filter="url(#b2)"')
    o.append(vol(body, fur, li, dk, .36, .3, .72, inner=stripes + soft(ell(606, 1088, 56, 96), '#FFF3DF', 9) + soft(ell(606, 1064, 40, 60), '#FFF8EA', 2)
                 + soft(ell(620, 952, 100, 36), '#8E3F0C', 9, .55)))
    o.append(vol(ell(522, 1220, 52, 29), fur, li, dk))
    for x in (588, 640):
        o.append(vol(f'M{x-20} 1110 C{x-26} 1170 {x-32} 1214 {x-22} 1236 Q{x} 1250 {x+22} 1236 C{x+30} 1214 {x+20} 1170 {x+18} 1110Z', fur, li, dk, inner=soft(ell(x, 1232, 34, 26), '#FFF3DF', 2))
                 + L(f'M{x-8} 1232v12M{x+8} 1232v12', '#C4844A', 3.5))
    return ''.join(o)


def cat_head(s):
    t, smug, lid = s['turn'], s['smug'], s['lid']
    fur, li, dk = '#F0932F', '#FFC670', '#AC5212'
    h = []
    for sd in (-1, 1):
        h.append(vol(f'M{sd*120} -30 C{sd*136} -96 {sd*134} -140 {sd*120} -158 C{sd*86} -154 {sd*50} -128 {sd*24} -96Z', fur, li, dk))
        h.append(vol(f'M{sd*106} -58 C{sd*116} -100 {sd*116} -124 {sd*110} -134 C{sd*88} -128 {sd*66} -110 {sd*52} -90Z', '#F59A8C', '#FFC6B8', '#C8604C'))
    head = ('M0 -114 C84 -114 130 -70 136 -4 L152 26 L138 32 L148 56 L120 60 C98 100 52 114 0 114 C-52 114 -98 100 -120 60 '
            'L-148 56 L-138 32 L-152 26 L-136 -4 C-130 -70 -84 -114 0 -114Z')
    h.append(vol(head, fur, li, dk, .4, .28, .7, inner=L('M0 -122v46M-40 -116l10 38M40 -116l-10 38M-150 8l46 8M150 8l-46 8', '#C4641A', 15, 'filter="url(#b2)"')
                 + soft(ell(0, 66, 70, 46), '#FFF5E4', 2) + soft(ell(0, -10, 24, 50), '#FFB451', 9, .8)))
    f = []
    for sd in (-1, 1):
        x = sd * 52
        f.append(soft(ell(sd * 92, 40, 30, 17), '#FF5A48', 9, .8 * smug))
        if lid > .93:
            f.append(L(f'M{x-34} -2 Q{x} -38 {x+34} -2', '#3A1606', 12) + L(f'M{x-28} 4 Q{x} -22 {x+28} 4', '#FFD9A0', 4))
        else:
            d = ell(x, -12, 36, 37); cut = -50 + 74 * lid; i = uid('g')
            DEFS.append(f'<radialGradient id="{i}" cx=".5" cy=".7" r=".7"><stop offset="0" stop-color="#FFF27A"/><stop offset=".7" stop-color="#C9D63A"/><stop offset="1" stop-color="#6E8A14"/></radialGradient>')
            f.append(F(d, f'url(#{i})') + clip(d, F(ell(x - 15, -2, 13, 27), '#140A04') + glint(x - 20, -4, .9)
                     + F(f'M{x-60} -70H{x+60}V{cut:.0f}H{x-60}Z', '#E28526')) + L(d, '#5A2606', 6) + L(f'M{x-37} {cut:.0f} Q{x} {cut+8:.0f} {x+37} {cut:.0f}', '#3A1606', 11))
    f.append(vol('M-16 30 Q0 20 16 30 Q8 46 0 48 Q-8 46 -16 30Z', '#D9606A', '#FF9CA0', '#9C303C'))
    f.append(L(f'M0 48 v8 M0 56 q-18 {18+6*smug:.0f} -{40+8*smug:.0f} {2-16*smug:.0f} M0 56 q18 {18+6*smug:.0f} {40+8*smug:.0f} {2-16*smug:.0f}', '#5A2606', 7))
    f.append(L('M-70 42 Q-130 30 -184 34M-70 58 Q-128 60 -170 74M70 42 Q130 30 184 34M70 58 Q128 60 170 74', '#FFFDF6', 4.5))
    h.append(G(''.join(f), f'translate({24*t:.1f} {-9*smug:.1f})'))
    return G(''.join(h), f'translate({626+12*t:.1f} {884-22*smug:.1f}) rotate({9*t-4*smug:.2f} 0 100)')


def front_leg(s):
    d, a, b = leg(s)
    px, py = s['px'], s['py']
    fill = '#F0932F'
    if STEP > 1:
        i = uid('g'); fill = f'url(#{i})'
        DEFS.append(f'<linearGradient id="{i}" x1="{650}" y1="1072" x2="{px:.0f}" y2="{py:.0f}" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="#F6A040" stop-opacity="0"/><stop offset=".17" stop-color="#F7A445"/><stop offset="1" stop-color="#FFB654"/></linearGradient>')
    return (F(d, fill) + clip(d, soft(ell(px, py, 62, 40), '#FFF3DF', 9)) + L(a, '#AC5212', 3.5) + L(b, '#AC5212', 3.5)
            + vol(ell(px, py, 40, 32), '#FBC98C', '#FFF3DF', '#D98838') + L(f'M{px+18} {py-12}l18 3M{px+18} {py+9}l18 1', '#AC6A2A', 4))


def cup(s):
    teal, li, dk = '#16AFA6', '#7CEBDD', '#08655F'
    handle = 'M58 -46 C138 -56 138 54 50 42'
    o = [L(handle, dk, 34), L(handle, teal, 26), L('M70 -40 C112 -40 118 -8 104 14', li, 7) if STEP > 2 else '',
         vol('M-72 -82 H72 L62 60 Q58 86 32 86 H-32 Q-58 86 -62 60Z', teal, li, dk, .25, .25, .85, inner=soft('M-50 -70 L-32 -70 L-28 80 L-42 80Z', '#E8FFFB', 2, .95) if STEP > 2 else ''),
         vol(ell(0, -82, 72, 21), '#E9FBF8', '#FFFFFF', '#8FCBC4'), F(ell(0, -80, 57, 13), '#4A2112'), soft(ell(-18, -83, 20, 5), '#B0764A', 2)]
    return G(''.join(o), f'translate({s["cx"]:.1f} {s["cy"]:.1f}) rotate({s["cr"]:.1f})')


def coffee(s):
    o = []
    brown, li, dk = '#6B3216', '#B06A34', '#36160A'
    if s['floor']:
        o.append(vol('M790 1780 C760 1760 840 1750 872 1762 C910 1742 1010 1756 992 1782 C1032 1800 946 1822 896 1808 C840 1822 748 1804 790 1780Z', brown, li, dk))
    if s['spill'] is None: return ''.join(o)
    d = splash(s)
    if d: o.append(vol(d, brown, li, dk, inner=L(d, '#D99A5C', 14, 'transform="translate(14 12)" filter="url(#b2)"') if STEP > 2 else ''))
    for x, y, sz, a in drops(s):
        o.append(G(vol(drop_path(sz), brown, li, dk) + F(ell(-sz * .35, sz * .2, sz * .18, sz * .34), '#F2CDA0'), f'translate({x:.0f} {y:.0f}) rotate({a:.0f})'))
    return ''.join(o)


def shock_marks(s, t):
    m = s['mark']
    if m < .05: return ''
    d = 'M498 550 L546 510 M510 624 L570 612 M462 494 L482 432'
    return G(L(d, '#fff', 15), f'translate(500 570) scale({m:.2f}) translate(-500 -570)')


def scene(t):
    s = state(t)
    flash = keys(t, (2.16, 0), (2.21, 1), (2.45, 0))
    figs = person(s) + laptop() + G(cat(s) + cat_head(s), f'translate({CAT_DX} 0)') + front_leg(s)
    if STEP > 2:      # the hard shadow a flash throws on the wall, bigger while it fires
        fig_shadow = (f'<g transform="translate({40+50*flash:.0f} {24+30*flash:.0f})" opacity="{.42+.2*flash:.2f}" filter="url(#sil)">'
                      + person(s) + G(cat(s) + cat_head(s), f'translate({CAT_DX} 0)') + '</g>')
    else: fig_shadow = ''
    contact = ''
    if STEP > 2:
        contact = ''.join(soft(ell(x, DESK_Y + 2, w, 14), '#5A2E10', 9, .7) for x, w in ((290, 250), (600, 160)))
        if t <= 2.22: contact += soft(ell(s['cx'], DESK_Y + 2, 82, 13), '#5A2E10', 9, .7)
        contact += soft(ell(440, 1772, 420, 16), '#0E355E', 9, .8)
    order = (room() + fig_shadow + person(s) + laptop() + desk() + contact + G(cat(s) + cat_head(s), f'translate({CAT_DX} 0)') + front_leg(s)
             + (coffee(s) + cup(s) if s['floor'] else cup(s) + coffee(s)) + shock_marks(s, t))
    return order, s, flash


def picture(t):
    DEFS.clear(); _n[0] = 0
    lg = lambda i, stops: f'<linearGradient id="{i}" x1="0" y1="0" x2="0" y2="1">' + ''.join(f'<stop offset="{o}" stop-color="{c}"/>' for o, c in stops) + '</linearGradient>'
    defs = (lg('sky', ((0, '#8CCBFF'), (1, '#E8F7FF'))) + lg('floor', ((0, '#2A74BE'), (1, '#123C6C')))
            + '<radialGradient id="wall" cx="540" cy="760" r="1250" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="#57ADF4"/><stop offset=".55" stop-color="#2E8BE6"/><stop offset="1" stop-color="#1A62B4"/></radialGradient>'
            + '<linearGradient id="legfur" x1="612" y1="0" x2="760" y2="0" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="#F39B38" stop-opacity="0"/><stop offset=".45" stop-color="#F6A040"/><stop offset="1" stop-color="#FFB654"/></linearGradient>'
            + ''.join(f'<filter id="b{n}" x="-60%" y="-60%" width="220%" height="220%" color-interpolation-filters="sRGB"><feGaussianBlur stdDeviation="{n if n == 2 else 12}"/></filter>' for n in (2, 9))
            + '<filter id="sil" filterUnits="userSpaceOnUse" x="-100" y="-100" width="1280" height="2120" color-interpolation-filters="sRGB"><feColorMatrix type="matrix" values="0 0 0 0 .05  0 0 0 0 .24  0 0 0 0 .46  0 0 0 1 0"/><feGaussianBlur stdDeviation="3"/></filter>'
            + '<filter id="cast" x="-30%" y="-30%" width="170%" height="170%"><feDropShadow dx="34" dy="22" stdDeviation="3" flood-color="#0D3D75" flood-opacity=".42"/></filter>'
            + '<radialGradient id="flash" cx="560" cy="900" r="1100" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="#fff" stop-opacity="1"/><stop offset=".45" stop-color="#F4FAFF" stop-opacity=".7"/><stop offset="1" stop-color="#CFE6FF" stop-opacity=".25"/></radialGradient>'
            + '<linearGradient id="shine" x1="0" y1="0" x2="1" y2=".55"><stop offset=".12" stop-color="#fff" stop-opacity="0"/><stop offset=".22" stop-color="#fff" stop-opacity=".2"/><stop offset=".3" stop-color="#fff" stop-opacity="0"/>'
              '<stop offset=".62" stop-color="#fff" stop-opacity="0"/><stop offset=".65" stop-color="#fff" stop-opacity=".16"/><stop offset=".68" stop-color="#fff" stop-opacity="0"/></linearGradient>')
    art, s, flash = scene(t)
    k = keys(t, (2.2, 0), (2.32, 1)) if STEP > 3 else 0        # the print pulls back into a strip
    if STEP > 3: art += f'<rect x="-100" y="-100" width="1280" height="2120" fill="url(#flash)" opacity="{flash*(.95 if t < 2.27 else .42):.2f}"/>'
    sc = 1 - .14 * k
    x, y = 540 - 540 * sc, 126 * k
    main = f'M{x:.0f} {y:.0f}H{x+1080*sc:.0f}V{y+1920*sc:.0f}H{x:.0f}Z'
    body = clip(main, G(art, f'translate({x:.1f} {y:.1f}) scale({sc:.4f})'))
    if STEP > 3 and k > 0:
        # slices of the pictures before and after on the strip
        before, _, _ = scene(1.45)
        nxt, _, _ = scene(3.4)
        h = 1920 * sc
        for art2, oy in ((before, y - h - 30), (nxt, y + h + 30)):
            d = f'M{x:.0f} {oy:.0f}H{x+1080*sc:.0f}V{oy+h:.0f}H{x:.0f}Z'
            # show the telling part of each: the table above, the heads below
            body += clip(d, G(art2, f'translate({x:.1f} {oy - (520 if oy > 0 else -620) * sc:.1f}) scale({sc:.4f})'))
    paper = '#FBF9F3'
    out = f'<rect width="1080" height="1920" fill="{paper}"/>' + body
    if STEP > 3:
        if k < 1:
            out += L(f'M0 0H1080V1920H0Z', paper, 56 * (1 - k))
        out += L(main, '#D9D5C8', 3)
        sh = keys(t, (0, -160), (2.2, -60), (4, 120))
        out += f'<g style="mix-blend-mode:screen"><rect x="{sh-300:.0f}" y="0" width="1700" height="1920" fill="url(#shine)"/></g>'
    return (f'<svg width="1080" height="1920" viewBox="0 0 1080 1920" style="display:block" xmlns="http://www.w3.org/2000/svg"><defs>{defs}{"".join(DEFS)}</defs>{out}</svg>')


if __name__ == '__main__':
    story.run(picture)
