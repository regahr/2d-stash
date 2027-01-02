"""Rough black and white photocopy, coarse dots; at the surprise one yellow highlighter stroke arrives on the cup.
python3 draw.py --t 2.3 --out still.png   (--step 1..4 for the making steps)"""
import math, random
import story
from kit import *

STEP = step_arg()     # 1 pen lines, 2 solid blacks and dots, 3 copier dirt, 4 highlighter
INK, PAPER, WHITE, HI = '#141318', '#E6E3DA', '#FAF9F4', '#FFE11F'
_n = [0]; DEFS = []


def tone(name):
    """white / black / dots, as far as this step allows"""
    if name in ('w', 'paper'): return WHITE if name == 'w' else PAPER
    if STEP == 1: return WHITE
    return INK if name == 'k' else f'url(#{name})'


def P(d, t='w', w=14, extra=''):
    st = f'stroke="{INK}" stroke-width="{w}" stroke-linejoin="round" stroke-linecap="round"' if w else ''
    return f'<path d="{d}" fill="{tone(t)}" {st} {extra}/>'


def F(d, fill, extra=''): return f'<path d="{d}" fill="{fill}" {extra}/>'


def L(d, w, col=INK, extra=''):
    return f'<path d="{d}" fill="none" stroke="{col}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round" {extra}/>'


def G(inner, tr): return f'<g transform="{tr}">{inner}</g>'


def clip(d, inner):
    _n[0] += 1; i = f'c{_n[0]}'
    DEFS.append(f'<clipPath id="{i}"><path d="{d}"/></clipPath>')
    return f'<g clip-path="url(#{i})">{inner}</g>'


def shaded(d, base, side, shade, w=14):
    """a shape with a dot shadow laid on one side"""
    if STEP == 1: return P(d, 'w', w)
    return P(d, base, 0) + clip(d, F(side, f'url(#{shade})')) + L(d, w)


def room():
    o = [F('M-100 -100H1180V2020H-100Z', PAPER)]
    if STEP > 1:
        o.append(F('M-100 520 L1180 496 V1262 H-100Z', 'url(#wall)'))
    # window: four panes, plain paper with slanting glare
    o.append(P('M662 244 L996 236 L1004 690 L668 700Z', 'w', 24))
    if STEP > 1: o.append(F('M690 560 L760 500 L800 540 L866 452 L984 560 L986 670 L692 678Z', 'url(#mid)'))
    o.append(L('M832 244 L836 696 M664 466 L1000 458', 18) + L('M700 408 L780 292 M734 420 L768 372', 8) + L('M630 716 L1040 704', 30))
    # pinned notes, no words
    o.append(G(P('M0 0h150v170H0Z', 'w', 9) + L('M26 44h96M26 74h80M26 104h98M26 134h50', 8) + P('M52 -24h56v40H52Z', 'mid', 6), 'translate(72 170) rotate(-7)'))
    o.append(G(P('M0 0h118v112H0Z', 'w', 9) + L('M24 30l70 52M94 30l-70 52', 7), 'translate(262 232) rotate(6)'))
    # floor: solid toner
    o.append(P('M-100 1700 L1180 1676 V2020 H-100Z', 'k', 10))
    if STEP > 1:
        o.append(F('M-100 1262 H1180 V1688 L-100 1712Z', 'url(#low)'))
    return ''.join(o)


def person(s):
    b, k, flat = s['bob'], s['shock'], s['flat']
    k = k * (1 - flat)
    o = []
    neck = f'M278 {770+b} L278 {840+b} Q324 {872+b} 372 {840+b} L372 {770+b}Z'
    o.append(shaded(neck, 'w', f'M270 {760+b}h112v56h-112Z', 'mid'))
    torso = f'M268 {826+b} C196 {836+b} 142 {882+b} 122 {952+b} L92 1262 H548 L522 {952+b} C500 {882+b} 450 {838+b} 382 {826+b} Q324 {878+b} 268 {826+b}Z'
    o.append(shaded(torso, 'shirt', 'M80 800 H250 L214 1270 H80Z', 'dark'))
    o.append(P(f'M268 {824+b} L324 {884+b} L254 {916+b} L228 {838+b}Z', 'w', 11) + P(f'M382 {824+b} L324 {884+b} L396 {916+b} L422 {838+b}Z', 'w', 11))
    o.append(L(f'M180 {1020+b} L164 1150 M462 {1010+b} L478 1140 M324 {896+b} V1000', 10))
    h = []
    for sd in (-1, 1):
        h.append(P(ell(sd * 152, 22, 30, 42), 'w', 13) + L(f'M{sd*148} 6 q{sd*20} 10 {sd*2} 34', 8))
    face = 'M0 -168 C110 -168 156 -88 154 6 C152 92 108 150 56 174 Q0 196 -56 174 C-108 150 -152 92 -154 6 C-156 -88 -110 -168 0 -168Z'
    h.append(shaded(face, 'w', 'M-200 -200 H-112 C-128 20 -100 120 -20 210 H-200Z', 'mid', 15))
    # short spiky hair, solid toner, white scratches
    hair = ('M-162 30 C-196 -70 -172 -150 -116 -178 L-132 -214 L-74 -196 L-52 -250 L-12 -204 L34 -256 L48 -198 L112 -228 L104 -180 '
            'C176 -150 194 -70 162 30 L136 -20 L128 -84 L92 -66 L84 -112 L34 -78 L14 -120 L-38 -76 L-60 -112 L-96 -70 L-128 -92 L-136 -20Z')
    h.append(P(hair, 'k', 12) + (L('M-126 -132 Q-86 -176 -36 -180 M58 -172 Q108 -160 132 -120 M-10 -156 l14 -34', 7, WHITE) if STEP > 1 else ''))
    f = []
    for sd in (-1, 1):
        ex, ey = sd * 62, 12
        rx, ry = 38 + 8 * k, 40 + 14 * k
        eye = ell(ex, ey, rx, ry)
        f.append(P(eye, 'w', 10))
        px, py = ex + s['lx'] * (rx - 19), ey + s['ly'] * (ry - 20)
        f.append(F(ell(px, py, 17 - 4 * k), INK) + F(ell(px - 5, py - 6, 4.5), WHITE))
        if flat > .02:                                                    # heavy lid: the flat stare
            cut = ey - ry + ry * 1.0 * flat
            f.append(clip(eye, F(f'M{ex-60} {ey-70}H{ex+60}V{cut:.0f}H{ex-60}Z', WHITE)) + L(f'M{ex-rx+3} {cut:.0f} H{ex+rx-3}', 13))
        f.append(F(''.join(ell(ex - 26 + i * 17, 76 + (i % 2) * 12, 4.5) for i in range(4)), INK))
    up, fl = 34 * k, flat
    f.append(L(f'M-112 {-48-up*.5+fl*16} Q-74 {-70-up*1.3+fl*22} -28 {-52-up+fl*20} M28 {-52-up+fl*4} Q74 {-70-up*1.3-fl*4} 112 {-48-up*.5-fl*16}', 19))
    f.append(L('M4 34 L18 66 L-4 74', 10))
    if flat > .5: f.append(L('M-36 126 L40 120', 13))
    elif k < .2: f.append(L('M-26 120 q28 10 54 -2', 12))
    else:
        d = ell(2, 126, 20 + 12 * k, 8 + 32 * k)
        f.append(F(d, INK) + clip(d, F(ell(4, 126 + 8 + 32 * k, 26, 20), 'url(#mid)')) + L(d, 9))
    if k > .25:
        f.append(P('M-142 -46 q-30 48 0 58 q30 -10 0 -58Z', 'w', 8))
    h.append(G(''.join(f), f'translate({22*s["hturn"]:.1f} {18*(s["hdown"]-.25):.1f})'))
    o.append(G(''.join(h), f'translate({324+8*s["hturn"]:.1f} {648+b*.6-20*k:.1f}) rotate({9*s["hturn"] - 3*k:.2f} 0 160)'))
    return ''.join(o)


def laptop():
    lid = 'M64 976 Q60 952 86 952 L436 952 Q462 952 464 976 L486 1222 L96 1230Z'
    return (P(lid, 'k', 14) + (L('M96 980 L430 980 M96 980 L118 1190', 9, WHITE) if STEP > 1 else '')
            + P(ell(274, 1088, 30), 'w', 8) + P('M74 1216 L510 1210 L516 1240 L80 1246Z', 'w', 12))


def desk():
    top = f'M-40 1238 L{EDGE} 1232 L{EDGE+6} 1320 L-40 1328Z'
    return (P('M46 1316 L104 1316 L96 1800 L62 1800Z', 'k', 8) + P(f'M{EDGE-92} 1316 L{EDGE-34} 1316 L{EDGE-44} 1800 L{EDGE-80} 1800Z', 'k', 8)
            + shaded(top, 'w', f'M-60 1276 H{EDGE+40} V1340 H-60Z', 'mid', 15) + L('M40 1262h190M330 1258h60M660 1264h130', 7))


def cat(s):
    t = s['turn']
    o = [L('M556 1206 C460 1240 360 1224 372 1130 C380 1076 436 1070 446 1102', 62), L('M556 1206 C460 1240 360 1224 372 1130 C380 1076 436 1070 446 1102', 36, tone('fur'))]
    if STEP > 1: o.append(L('M378 1150 l30 6 M384 1108 l26 18 M420 1220 l12 -32', 16))
    # sitting body: a pear shape with a shaggy chest
    body = ('M556 940 C500 978 486 1064 490 1122 C466 1150 462 1224 520 1240 L668 1242 C722 1240 746 1200 732 1128 '
            'C722 1040 700 972 650 940Z')
    o.append(P(body, 'fur', 0) + clip(body, L('M470 1070 l74 22 M462 1128 l66 6 M760 1040 l-76 26 M770 1100 l-66 14 M766 1160 l-58 4', 22)
              + F('M560 990 L582 1032 L596 1012 L610 1056 L624 1016 L642 1036 L660 992 C690 1060 668 1150 612 1166 C554 1150 530 1060 560 990Z', WHITE)) + L(body, 15))
    o.append(P(ell(526, 1222, 50, 27), 'w', 13) + L('M504 1226v16M526 1230v14', 8))
    o.append(L('M586 1130 L580 1208 M642 1136 L640 1208', 13) + P(ell(606, 1224, 46, 23), 'w', 13) + L('M590 1228v14M620 1228v14', 8))
    return ''.join(o)


def cat_head(s):
    t, m, smug, lid = s['turn'], s['pleased'], s['smug'], s['lid']
    h = []
    for sd in (-1, 1):
        ear = f'M{sd*124} -30 L{sd*126} -164 L{sd*30} -100Z'
        h.append(P(ear, 'fur', 14) + F(f'M{sd*106} -62 L{sd*108} -128 L{sd*56} -94Z', INK if STEP > 1 else WHITE))
    head = ('M0 -112 C80 -112 132 -70 134 -6 L164 34 L128 38 L144 70 L104 72 C80 104 40 116 0 116 C-40 116 -80 104 -104 72 '
            'L-144 70 L-128 38 L-164 34 L-134 -6 C-132 -70 -80 -112 0 -112Z')
    h.append(P(head, 'fur', 0) + clip(head, F('M-30 -130 L-18 -60 L-6 -130Z M6 -130 L20 -52 L32 -130Z M-62 -124 L-52 -74 L-36 -124Z M40 -124 L54 -74 L68 -124Z', INK) + F(ell(0, 66, 74, 52), WHITE)) + L(head, 15))
    f = []
    for sd in (-1, 1):
        x = sd * 52
        if lid > .93:
            f.append(P(ell(x, -10, 42, 30), 'w', 0) + L(f'M{x-34} 0 Q{x} -38 {x+34} 0', 15))
        else:
            d = ell(x, -12, 39, 39); cut = -52 + 78 * lid
            f.append(F(d, WHITE) + clip(d, F(ell(x - 16, 0, 13, 27), INK) + F(ell(x - 20, -6, 4.5), WHITE) + F(f'M{x-60} -70H{x+60}V{cut:.0f}H{x-60}Z', WHITE))
                     + L(d, 10) + L(f'M{x-42} {cut:.0f} Q{x} {cut+8:.0f} {x+42} {cut:.0f}', 15))
    f.append(F('M-17 30 Q0 22 17 30 L0 48Z', INK))
    f.append(L(f'M0 48 v8 M0 56 q-20 {18+8*smug:.0f} -{42+10*smug:.0f} {2-18*smug:.0f} M0 56 q20 {18+8*smug:.0f} {42+10*smug:.0f} {2-18*smug:.0f}', 11))
    f.append(L('M-84 44l-92 -12M-84 64l-86 14M84 44l92 -12M84 64l86 14', 7))
    if smug > .5: f.append(L('M-116 22l-16 24M-98 24l-16 24M112 22l-16 24M130 24l-16 24', 7))
    h.append(G(''.join(f), f'translate({24*t:.1f} {-8*smug:.1f})'))
    return G(''.join(h), f'translate({626+12*t:.1f} {884-22*smug:.1f}) rotate({9*t - 4*smug:.2f} 0 100)')


def front_leg(s):
    d, a, b = leg(s)
    px, py = s['px'], s['py']
    return (P(d, 'fur', 0) + L(a, 14) + L(b, 14) + P(ell(px, py, 42, 33), 'w', 13) + L(f'M{px+16} {py-12}l24 3M{px+16} {py+9}l24 1', 8))


def cup(s):
    o = [L('M58 -46 C140 -58 140 56 50 42', 48), L('M58 -46 C140 -58 140 56 50 42', 20, WHITE),
         shaded('M-72 -82 H72 L62 60 Q58 86 32 86 H-32 Q-58 86 -62 60Z', 'w', 'M26 -90 H90 V90 H12Z', 'mid', 15),
         P(ell(0, -82, 72, 21), 'w', 12), F(ell(0, -81, 55, 12), INK)]
    g = G(''.join(o), f'translate({s["cx"]:.1f} {s["cy"]:.1f}) rotate({s["cr"]:.1f})')
    return g


def highlighter(s, t):
    """one marker stroke that swipes on at the surprise and then stays on the cup"""
    k = keys(t, (2.16, 0), (2.3, 1))
    if STEP < 4 or k <= 0: return ''
    d = 'M-92 -28 L84 -52 L-78 18 L86 -4 L-70 64 L92 40'
    m = L(d, 34, HI, f'pathLength="100" stroke-dasharray="{100*k:.1f} 200" style="stroke-linecap:butt"')
    return G(m, "translate(%.1f %.1f) rotate(%.1f)" % (s["cx"]+6, s["cy"]+4, s["cr"]))


def coffee(s):
    o = []
    if s['floor']:
        o.append('<g transform="translate(0 -30)">' + F('M780 1806 C760 1786 842 1782 868 1790 C900 1772 1010 1786 1000 1810 C1040 1822 960 1846 900 1836 C840 1852 750 1832 780 1806Z', WHITE if STEP > 1 else WHITE, f'stroke="{INK}" stroke-width="11"')
                 + F(ell(872, 1814, 70, 12), 'url(#dark)' if STEP > 1 else WHITE) + '</g>')
    if s['spill'] is None: return ''.join(o)
    d = splash(s)
    if d: o.append(L(d, 26, WHITE) + P(d, 'k', 9) + (L(d, 5, WHITE, 'transform="translate(10 8)" stroke-dasharray="26 60"') if STEP > 1 else ''))
    for x, y, sz, a in drops(s):
        o.append(G(L(drop_path(sz), 17, WHITE) + P(drop_path(sz), 'k', 6), f'translate({x:.0f} {y:.0f}) rotate({a:.0f})'))
    return ''.join(o)


def shock_marks(s, t):
    m = s['mark']
    if m < .05: return ''
    d = 'M496 552 L548 508 M510 626 L574 614 M458 494 L478 428'
    return G(L(d, 34, WHITE) + L(d, 17), f'translate(500 570) scale({m:.2f}) translate(-500 -570)')


def dirt():
    r = random.Random(4); o = []
    for i in range(170):
        x, y = r.uniform(0, 1080), r.uniform(0, 1920)
        o.append(F(ell(x, y, r.choice((1.5, 2, 2.5, 3, 5))), INK, f'opacity="{r.uniform(.4,1):.2f}"'))
    return ''.join(o)


def picture(t):
    DEFS.clear(); _n[0] = 0
    s = state(t)
    dots = lambda i, r, step, col=INK, bg='none': (f'<pattern id="{i}" width="{step}" height="{step}" patternUnits="userSpaceOnUse" patternTransform="rotate(24)">'
                                                   f'<rect width="{step}" height="{step}" fill="{bg}"/><circle cx="{step/2}" cy="{step/2}" r="{r}" fill="{col}"/></pattern>')
    defs = (dots('wall', 3.9, 22) + dots('low', 3, 24) + dots('mid', 6, 19) + dots('dark', 9, 19) + dots('shirt', 7.6, 19, INK, WHITE) + dots('fur', 4.6, 17, INK, WHITE)
            + '<filter id="rough" filterUnits="userSpaceOnUse" x="-100" y="-100" width="1280" height="2120" color-interpolation-filters="sRGB">'
              f'<feTurbulence type="fractalNoise" baseFrequency=".08" numOctaves="3" seed="{3 + int(t*7.5+1e-6) % 3}" result="n"/>'
              '<feDisplacementMap in="SourceGraphic" in2="n" scale="8" xChannelSelector="R" yChannelSelector="G"/></filter>'
            # toner that did not stick (white flecks) and toner where it should not be (grey clouds)
            + '<filter id="halo" filterUnits="userSpaceOnUse" x="-100" y="-100" width="1280" height="2120"><feMorphology in="SourceAlpha" operator="dilate" radius="11" result="d"/>'
              f'<feFlood flood-color="{WHITE}"/><feComposite in2="d" operator="in" result="h"/><feMerge><feMergeNode in="h"/><feMergeNode in="SourceGraphic"/></feMerge></filter>'
            + '<filter id="patchy" x="0" y="0" width="100%" height="100%" color-interpolation-filters="sRGB"><feTurbulence type="fractalNoise" baseFrequency=".16 .11" numOctaves="3" seed="9"/>'
              '<feColorMatrix type="matrix" values="0 0 0 0 .92  0 0 0 0 .91  0 0 0 0 .87  9 0 0 0 -5.2"/></filter>'
            + '<filter id="cloud" x="0" y="0" width="100%" height="100%" color-interpolation-filters="sRGB"><feTurbulence type="fractalNoise" baseFrequency=".004 .012" numOctaves="3" seed="21"/>'
              '<feColorMatrix type="matrix" values="0 0 0 0 .08  0 0 0 0 .07  0 0 0 0 .09  2.6 0 0 0 -1.25"/></filter>')
    halo = (lambda x: f'<g filter="url(#halo)">{x}</g>') if STEP > 1 else (lambda x: x)
    art = (room() + halo(person(s) + laptop()) + desk() + halo(G(cat(s) + cat_head(s), f'translate({CAT_DX} 0)') + front_leg(s))
           + (coffee(s) + halo(cup(s)) if s['floor'] else halo(cup(s)) + coffee(s)) + shock_marks(s, t))
    finish = ''
    if STEP >= 3:
        streak = F('M896 -20h9v1960h-9z M930 -20h3v1960h-3z', INK, 'opacity=".28"')
        finish = ('<rect width="1080" height="1920" filter="url(#cloud)" opacity=".3"/>'
                  '<rect width="1080" height="1920" filter="url(#patchy)" opacity=".5"/>'
                  + streak + dirt()
                  # the dark copy edges: lid left open on the left, sheet crooked at top and bottom
                  + F('M-10 -10 H44 L62 1930 H-10Z', INK) + F('M44 -10 H104 L122 1930 H62Z', 'url(#dark)')
                  + F('M-10 -10 H1090 V16 L-10 46Z', INK) + F('M-10 1900 L1090 1868 V1930 H-10Z', INK) + F('M1056 -10 H1090 V1930 H1070Z', INK))
    hi = highlighter(s, t)
    return (f'<svg width="1080" height="1920" viewBox="0 0 1080 1920" style="display:block;background:{PAPER}" xmlns="http://www.w3.org/2000/svg"><defs>{defs}{"".join(DEFS)}</defs>'
            f'<g filter="url(#rough)"><g transform="rotate(1.1 540 960)">{art}</g></g>{finish}<g style="mix-blend-mode:multiply"><g filter="url(#rough)"><g transform="rotate(1.1 540 960)">{hi}</g></g></g></svg>')


if __name__ == '__main__':
    story.run(picture)
