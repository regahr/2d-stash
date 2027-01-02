"""Marker lines, warm lamp light, soft shading, round heads.
python3 draw.py --t 2.3 --out still.png  |  python3 draw.py --all frames --from 0 --to 40"""
import math, random, re, sys
import story
from story import state, drops, splash, run, DESK_Y, EDGE, CAT_DX

story.EASE = 'loose'

INK = '#120A14'
SHADE = '#3B1754'       # every shadow is this purple, laid over the colour
GOLD = '#FFD27A'
SKIN, BLUE, HAIR = '#F4B585', '#3F6FD0', '#241626'
CAT, CAT_DK, CREAM = '#F79A33', '#C45A1C', '#FFF1D6'
TEAL, COFFEE = '#2FB5B0', '#5A2A18'

DEFS, _n = [], [0]
STEP = 4     # 1 pen lines, 2 flat colour, 3 shading, 4 lamp light (the finished picture)
PAPER = '#F6EFE0'
FLAT = {'url(#wall)': '#8D7BB4', 'url(#under)': '#55406E', 'url(#dusk)': '#8FA6E0', 'url(#cone)': 'none'}


def clip(d):
    _n[0] += 1; i = f'c{_n[0]}'
    DEFS.append(f'<clipPath id="{i}"><path d="{d}"/></clipPath>')
    return i


def ell(cx, cy, rx, ry=None):
    ry = ry or rx
    return f'M{cx-rx:.1f} {cy:.1f}a{rx} {ry} 0 1 0 {2*rx} 0a{rx} {ry} 0 1 0 {-2*rx} 0Z'


def P(d, fill, w=10, extra=''):
    fill = PAPER if STEP == 1 else FLAT.get(fill, fill) if STEP == 2 else fill
    return f'<path d="{d}" fill="{fill}" stroke="{INK}" stroke-width="{w}" stroke-linejoin="round" stroke-linecap="round" {extra}/>'


def F(d, fill, extra=''):
    if STEP == 1 and fill != INK: return ''                        # pen only: nothing filled but the pupils
    if STEP == 1 and 'opacity' in extra: return ''
    return f'<path d="{d}" fill="{fill}" {extra}/>'


def L(d, col, w, extra=''):
    if STEP == 1 and col != INK:                                   # limbs, handle and window bars stay hollow
        if col not in (CAT, TEAL, '#C9806A', '#7D5C8E'): return ''
        col = PAPER
    if STEP == 2 and (col == GOLD or col == SHADE): return ''
    return f'<path d="{d}" fill="none" stroke="{col}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round" {extra}/>'


def G(inner, tr): return f'<g transform="{tr}">{inner}</g>'


def lit(d, fill, sdx=46, sdy=14, shade=.5, rim=.95, rw=13, w=10, inner=''):
    """one painted shape: colour, soft purple shadow on the side away from the lamp, gold rim toward it, marker outline"""
    c = clip(d)
    if STEP == 1: return P(d, fill, w)
    if STEP == 2: return F(d, fill) + f'<g clip-path="url(#{c})">{inner}</g>' + L(d, INK, w)
    return (F(d, fill) + f'<g clip-path="url(#{c})">{inner}'
            + f'<path d="M-600 -600H2000V2400H-600Z {d}" transform="translate({-sdx} {-sdy})" fill="{SHADE}" fill-rule="evenodd" opacity="{shade}" filter="url(#soft)"/>'
            + L(d, GOLD, rw * 2, f'transform="translate({rw} {rw*.8:.0f})" opacity="{rim}"') + '</g>'
            + L(d, INK, w))


def tube(pts, width, fill, rim=True, w=10):
    """a soft limb along a curve: thick dark line, colour line inside, gold line on the lit side"""
    d = f'M{pts[0][0]:.0f} {pts[0][1]:.0f} Q{pts[1][0]:.0f} {pts[1][1]:.0f} {pts[2][0]:.0f} {pts[2][1]:.0f}'
    o = L(d, INK, width + w * 1.6) + L(d, fill, width) + L(d, SHADE, width * .34, f'transform="translate(0 {width*.3:.0f})" opacity=".38"')
    if rim: o += L(d, GOLD, 9, f'transform="translate(-2 {-width*.32:.0f})"')
    return o


def room():
    o = [f'<rect x="-80" y="-80" width="1240" height="2080" fill="{PAPER if STEP == 1 else FLAT["url(#wall)"] if STEP == 2 else "url(#wall)"}"/>']
    # window: evening blue with slats, on the right
    win = 'M652 262 L968 254 L976 668 L646 674Z'
    c = clip(win)
    o.append(P(win, 'url(#dusk)', 14))
    o.append(f'<g clip-path="url(#{c})">' + F(ell(892, 366, 44), '#FFE7A8') + F('M640 570 L700 540 L730 558 L790 512 L850 556 L900 530 L990 570 V690 H640Z', '#2B2350')
             + F(''.join(f'M{x} {y}h18v18h-18z' for x, y in ((690, 590), (770, 566), (806, 604), (916, 578))), '#FFC24B') + '</g>')
    o.append(L('M812 258 L812 671 M649 466 L972 460', INK, 30) + L('M812 258 L812 671 M649 466 L972 460', '#7D5C8E', 14))
    o.append(P('M626 668 L996 662 L998 700 L628 708Z', '#7D5C8E', 10))
    # shelf with books, top left
    for x, y, h, col in ((70, 250, 130, '#8A6E8A'), (112, 222, 158, '#6F5F9A'), (158, 270, 110, '#E0A94A'), (196, 236, 144, '#A4596B')):
        o.append(P(f'M{x} {y}h36v{h}h-36z', col, 8))
    o.append(P('M46 380 L276 376 L278 404 L48 408Z', '#6B4660', 9))
    # desk side / floor
    if STEP > 1: o.append(f'<rect x="-80" y="{DESK_Y}" width="1240" height="{2000-DESK_Y}" fill="{FLAT["url(#under)"] if STEP == 2 else "url(#under)"}"/>')
    o.append(P('M-80 1760 Q540 1748 1160 1764 L1160 2000 L-80 2000Z', '#2A1630', 10) + F(ell(500, 1830, 470, 56), '#5A2F55') + L(ell(500, 1830, 470, 56), INK, 9)
             + L(ell(500, 1830, 390, 38), '#E0A94A', 9, 'opacity=".55"') + L('M70 1852h90M930 1790h80', INK, 6))
    return ''.join(o)


def lamp():
    cone = 'M300 140 L392 140 L900 1238 L-90 1238Z'
    shine = STEP >= 4
    return (L('M346 0 L346 74', INK, 12) + P('M282 148 C282 86 318 66 346 66 C374 66 410 86 410 148Z', '#E0A94A', 11)
            + (F(ell(346, 150, 40, 14), '#FFF3C4') + F(cone, 'url(#cone)', 'filter="url(#soft)"') if shine else ''))


def person(s):
    b, k = s['bob'], s['shock']
    o = []
    torso = f'M300 {806+b} C230 {812+b} 160 {840+b} 130 {920+b} C104 1000 96 1120 96 1260 H556 C556 1120 548 1000 520 {920+b} C490 {840+b} 420 {812+b} 348 {806+b}Z'
    o.append(tube([(324, 740), (324, 790), (324, 828 + b)], 84, '#C9806A', False))
    o.append(lit(torso, BLUE, 80, 0))
    o.append(P(f'M268 {806+b} L324 {868+b} L268 {900+b} L232 {826+b}Z', '#5B8AE6', 9) + P(f'M380 {806+b} L324 {868+b} L380 {900+b} L416 {826+b}Z', '#5B8AE6', 9))
    o.append(L(f'M166 {986+b} Q146 1060 154 1140 M486 {986+b} Q506 1060 498 1140', INK, 9))
    h = []
    tx, ty = 20 * s['hturn'], 16 * (s['hdown'] - .55)
    for sd in (-1, 1):
        h.append(lit(ell(sd * 164, 22, 34, 44), SKIN, 14, 4, rw=8) + L(f'M{sd*158} 6q{sd*22} 8 {sd*6} 34', INK, 7))
    head = 'M0 -170 C104 -170 168 -96 168 6 C168 108 98 172 0 172 C-98 172 -168 108 -168 6 C-168 -96 -104 -170 0 -170Z'
    h.append(lit(head, SKIN, 56, 6, .42))
    hair = ('M-176 14 C-196 -130 -110 -204 -6 -200 C2 -232 24 -252 58 -256 C42 -236 42 -214 52 -196 C140 -178 196 -100 176 14 '
            'C162 -10 150 -40 144 -70 C130 -52 108 -52 96 -70 C78 -50 50 -52 36 -72 C16 -52 -14 -54 -28 -76 C-48 -58 -76 -60 -90 -78 C-112 -66 -130 -58 -148 -40 C-154 -20 -164 0 -176 14Z')
    h.append(lit(hair, HAIR, 30, 10, .35, rim=0))
    h.append(L('M-142 -88 C-120 -150 -68 -176 -8 -178', GOLD, 11))
    f0 = len(h)
    for sd in (-1, 1):
        h.append(F(ell(sd * 106, 68, 40, 23), '#F4604A', 'opacity=".6"'))
        ex, ey = sd * 62, 8
        rx, ry = 40 + 6 * k, 45 + 9 * k
        h.append(P(ell(ex, ey, rx, ry), '#FFFDF6', 9))
        px, py = ex + s['lx'] * (rx - 21), ey + s['ly'] * (ry - 24)
        h.append(F(ell(px, py, 18 - 3 * k), INK) + F(ell(px + 6, py - 7, 5.5), '#fff'))
    up = 30 * k
    h.append(L(f'M-112 {-48-up*.6} Q-74 {-70-up*1.4} -30 {-54-up} M30 {-54-up} Q74 {-70-up*1.4} 112 {-48-up*.6}', INK, 17))
    h.append(L('M2 38 q20 34 -10 40', INK, 9))
    if k < .2: h.append(L('M-24 122 q24 8 48 0', INK, 11))
    else:
        d = ell(2, 122, 18 + 12 * k, 8 + 30 * k)
        c = clip(d)
        h.append(F(d, '#4A1220') + f'<g clip-path="url(#{c})">' + F(ell(6, 122 + 8 + 30 * k, 28, 20), '#E4605A') + '</g>' + L(d, INK, 10))
    face_parts = h[f0:]
    h[f0:] = [G(''.join(face_parts), f'translate({tx:.1f} {ty:.1f})')]
    o.append(G(''.join(h), f'translate({324 + 10 * s["hturn"]:.1f} {650 + b * .5 - 14 * k:.1f}) rotate({2 * k + 5 * s["hturn"] + b * .15:.2f} 0 160)'))
    return ''.join(o)


def laptop():
    lid = 'M66 978 Q62 954 88 954 L432 954 Q458 954 460 978 L482 1220 L96 1228Z'
    return (lit(lid, '#8C8FB4', 70, 0) + F(ell(272, 1088, 28), GOLD, 'opacity=".9"') + L(ell(272, 1088, 28), INK, 7)
            + P('M76 1214 L506 1208 L512 1238 L82 1244Z', '#B9BAD8', 9))


def desk():
    o = [P(f'M52 1310 L94 1310 L90 1800 L58 1800Z', '#3A2040', 10), P(f'M{EDGE-81} 1310 L{EDGE-37} 1310 L{EDGE-43} 1800 L{EDGE-75} 1800Z', '#3A2040', 10)]
    top = f'M-30 1238 L{EDGE} 1234 L{EDGE+4} 1316 L-30 1324Z'
    o.append(lit(top, '#A45A45', 10, 30, .45, inner=L('M-30 1262 L950 1258', INK, 7) + L('M90 1292h130M380 1300h80M620 1288h160', INK, 6)))
    return ''.join(o)


def cat_tail():
    return (tube([(560, 1200), (388, 1240), (432, 1086)], 50, CAT) + L('M430 1164l44 18M424 1122l46 8', CAT_DK, 14))


def cat(s):
    o = []
    body = 'M620 990 C540 990 500 1080 494 1160 C488 1220 516 1242 560 1242 H696 C744 1242 766 1212 758 1150 C746 1060 706 990 620 990Z'
    o.append(lit(body, CAT, 60, 6, inner=F(ell(628, 1150, 62, 96), CREAM) + L('M490 1100q46 -2 70 24M486 1160q42 0 66 20M766 1100q-42 0 -62 28', CAT_DK, 18)))
    o.append(P(ell(544, 1226, 50, 26), CAT, 10))
    o.append(tube([(630, 1122), (622, 1170), (622, 1212)], 46, CAT, False) + P(ell(624, 1222, 36, 21), CREAM, 9) + L('M612 1224v14M636 1224v14', INK, 5))
    h = []
    for sd in (-1, 1):
        ear = f'M{sd*120} -32 Q{sd*138} -130 {sd*110} -152 Q{sd*70} -144 {sd*26} -96Z'
        h.append(lit(ear, CAT, 18, 0, rw=7) + F(f'M{sd*102} -62 Q{sd*116} -112 {sd*102} -126 Q{sd*78} -118 {sd*52} -92Z', '#F0705E'))
    head = ell(0, 0, 130, 112)
    h.append(lit(head, CAT, 42, 8, inner=L('M0 -116v36M-36 -108l8 30M36 -108l-8 30M-134 -4l40 8M134 -4l-40 8', CAT_DK, 15) + F(ell(0, 62, 66, 42), CREAM)))
    f0 = len(h)
    for sd in (-1, 1): h.append(F(ell(sd * 86, 40, 24, 14), '#F4503C', f'opacity="{.6*s["pleased"]:.2f}"'))
    lid = s['lid']
    for sd in (-1, 1):
        x = sd * 50
        if lid > .93:
            h.append(L(f'M{x-32} -6 Q{x} -32 {x+32} -6', INK, 12))
        else:
            d = ell(x, -12, 36, 38); c = clip(d); cut = -50 + 76 * lid
            h.append(F(d, '#FFF4A8') + f'<g clip-path="url(#{c})">' + F(ell(x - 14, -2, 13, 26), INK) + F(ell(x - 9, -2, 4.5), '#fff')
                     + F(f'M{x-60} -70H{x+60}V{cut}H{x-60}Z', '#D9771F') + '</g>' + L(d, INK, 8) + L(f'M{x-38} {cut} Q{x} {cut+7} {x+38} {cut}', INK, 11))
    h.append(P('M-15 30 Q0 22 15 30 L0 46Z', '#C9364A', 6))
    m = s['pleased']
    h.append(L(f'M0 46 v8 M0 54 q-18 {18+5*m:.0f} -{40+6*m:.0f} {2-14*m:.0f} M0 54 q18 {18+5*m:.0f} {40+6*m:.0f} {2-14*m:.0f}', INK, 9))
    h.append(L('M-80 46l-84 -8M-80 62l-78 14M80 46l84 -8M80 62l78 14', INK, 6))
    h[f0:] = [G(''.join(h[f0:]), f'translate({14 * s["turn"]:.1f} 0)')]
    o.append(G(''.join(h), f'translate({622 + 6 * s["turn"]:.1f} 884) rotate({5 * s["turn"]:.2f} 0 90)'))
    return ''.join(o)


def paw(s):
    px, py = s['px'], s['py']
    sx = 684 + CAT_DX
    mid = ((sx + 6 + px) / 2, (1076 + py) / 2 + 34)
    o = tube([(sx, 1076), mid, (px - 8, py)], 56, CAT)
    o += P(ell(px, py, 40, 33), CAT, 10) + L(f'M{px+12} {py-11}l24 2M{px+12} {py+10}l24 1', INK, 7)
    mx, my = .25 * sx + .5 * mid[0] + .25 * px, .25 * 1076 + .5 * mid[1] + .25 * py
    o += L(f'M{mx-12:.0f} {my-20:.0f}l8 30M{mx+20:.0f} {my-24:.0f}l6 28', CAT_DK, 12)
    return o


def cup(s):
    o = [L('M60 -44 C136 -54 136 54 52 42', INK, 42), L('M60 -44 C136 -54 136 54 52 42', TEAL, 22),
         lit('M-70 -82 H70 L62 62 Q60 86 34 86 H-34 Q-60 86 -62 62Z', TEAL, 40, 0), P(ell(0, -82, 70, 20), CREAM, 9), F(ell(0, -82, 55, 12), COFFEE),
         F(ell(-4, 8, 25), '#FFD27A') + L(ell(-4, 8, 25), INK, 6)]
    return G(''.join(o), f'translate({s["cx"]:.1f} {s["cy"]:.1f}) rotate({s["cr"]:.1f})')


def coffee(s):
    if s['spill'] is None: return ''
    o = []
    d = splash(s)
    if d: o.append(lit(d, '#7A3A1E', 22, 8, .5, rw=9, w=9))
    for x, y, sz, a in drops(s):
        o.append(G(P(f'M0 {-sz*1.6} C{sz*.6} {-sz*.6} {sz} {-sz*.1} {sz} {sz*.3} A{sz} {sz} 0 0 1 {-sz} {sz*.3} C{-sz} {-sz*.1} {-sz*.6} {-sz*.6} 0 {-sz*1.6}Z', '#7A3A1E', 7)
                   + F(ell(-sz * .3, sz * .3, sz * .2, sz * .3), GOLD), f'translate({x:.0f} {y:.0f}) rotate({a:.0f})'))
    return ''.join(o)


def marks(s, t):
    m = s['mark']
    if m < .05: return ''
    d = 'M508 556q20 -12 34 -30M524 620q26 -2 46 -14M488 506q8 -20 10 -42'
    return (G(L(d, INK, 24) + L(d, CREAM, 11), f'translate(500 580) scale({m:.2f}) translate(-500 -580)')
            + G(P('M112 512 q-30 48 0 58 q30 -10 0 -58Z', '#9FD4F5', 8), f'translate(112 {545 + 40 * max(0, t - 2.3):.1f}) scale({m:.2f}) translate(-112 -545)'))


def motes(t):
    r = random.Random(11); o = []
    for i in range(34):
        x, y = r.uniform(120, 640), r.uniform(200, 1100)
        x += 8 * math.sin(t * math.pi / 2 + i); y += 10 * math.cos(t * math.pi / 2 + i * 2)
        if abs(x - 324) < 190 and 480 < y < 830: continue
        o.append(F(ell(x, y, r.uniform(2.5, 7)), '#FFE7B0', f'opacity="{r.uniform(.35,.85):.2f}"'))
    return ''.join(o)


def picture(t):
    DEFS.clear(); _n[0] = 0
    s = state(t)
    contact = ''.join(F(ell(x, DESK_Y + 2, w, 15), INK, 'opacity=".45" filter="url(#soft)"') for x, w in ((290, 250), (622 + CAT_DX, 170)))
    if t <= 2.22: contact += F(ell(s['cx'], DESK_Y + 2, 86, 14), INK, 'opacity=".45"')
    glow = f'<ellipse cx="420" cy="760" rx="640" ry="760" fill="url(#warm)" style="mix-blend-mode:screen"/>'
    cast = '' if STEP < 3 else f'<g opacity=".34" filter="url(#soft)">' + F(ell(410, 700, 185, 190) + ' M230 1238 C230 900 300 850 420 850 C560 850 600 1000 600 1238Z', INK) + '</g>'
    if STEP < 3: contact = ''
    art = (room() + lamp() + cast + person(s) + laptop() + desk() + contact + G(cat_tail() + cat(s), f'translate({CAT_DX} 0)') + paw(s) + cup(s) + coffee(s) + marks(s, t))
    lg = lambda i, a, b, x2=0, y2=1: f'<linearGradient id="{i}" x1="0" y1="0" x2="{x2}" y2="{y2}"><stop offset="0" stop-color="{a}"/><stop offset="1" stop-color="{b}"/></linearGradient>'
    rg = lambda i, stops: f'<radialGradient id="{i}">' + ''.join(f'<stop offset="{o}" stop-color="{c}" stop-opacity="{a}"/>' for o, c, a in stops) + '</radialGradient>'
    defs = (lg('wall', '#3A2B58', '#5A3A62') + lg('dusk', '#4A5FA8', '#E8906E') + lg('under', '#2A1838', '#0F0A1A')
            + '<linearGradient id="cone" x1="0" y1="140" x2="0" y2="1238" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="#FFE3A0" stop-opacity=".55"/><stop offset="1" stop-color="#FFB45E" stop-opacity=".16"/></linearGradient>'
            + rg('warm', ((0, '#FFC070', .2), (.55, '#FF9A50', .09), (1, '#FF9A50', 0)))
            + rg('vig', ((.45, '#0A0614', 0), (.78, '#0A0614', .28), (1, '#0A0614', .72)))
            + '<filter id="soft" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="9"/></filter>'
            # the marker's shaky hand: the same shake in every frame
            + f'<filter id="wob" filterUnits="userSpaceOnUse" x="-60" y="-60" width="1200" height="2040" color-interpolation-filters="sRGB"><feTurbulence type="fractalNoise" baseFrequency=".022" numOctaves="2" seed="{5 + int(t * 8 + 1e-6) % 3}" result="n"/>'
              '<feDisplacementMap in="SourceGraphic" in2="n" scale="11" xChannelSelector="R" yChannelSelector="G"/></filter>'
            + '<filter id="speck" x="0" y="0" width="100%" height="100%" color-interpolation-filters="sRGB"><feTurbulence type="fractalNoise" baseFrequency=".55" numOctaves="3" seed="3"/>'
              '<feColorMatrix type="saturate" values="0"/></filter>')
    top = (motes(t) + glow + '<rect x="-220" y="-100" width="1520" height="2120" fill="url(#vig)"/>'
           + '<rect width="1080" height="1920" filter="url(#speck)" opacity=".22" style="mix-blend-mode:soft-light"/>')
    if STEP < 4: top = ''
    return (f'<svg width="1080" height="1920" viewBox="0 0 1080 1920" style="display:block" xmlns="http://www.w3.org/2000/svg"><defs>{defs}{"".join(DEFS)}</defs>'
            f'<g filter="url(#wob)">{art}</g>{top}</svg>')


if __name__ == '__main__':
    if '--step' in sys.argv:          # 1 to 4: the picture as it stands after that making step
        i = sys.argv.index('--step'); STEP = int(sys.argv[i + 1]); del sys.argv[i:i + 2]
    run(picture)
