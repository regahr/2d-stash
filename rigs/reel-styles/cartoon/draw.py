"""Flat jointed cartoon. python3 draw.py --t 2.3 --out still.png  |  python3 draw.py --all frames --from 0 --to 40"""
import math, sys
import es_teh as E
from es_teh import path, stroke, rect, capsule, ellipse, eye, silhouette
import story
from story import state, drops, splash, run, DESK_Y, EDGE, CAT_DX

story.EASE = 'snap'

INK = '#3A1424'
WALL, WALL_LINE, LOW, LOW_SH, SHADOW = '#4E9E80', '#459174', '#2F6652', '#27584A', '#2F6B57'
SKIN, SKIN_SH, CHEEK = '#F2B589', '#C9774F', '#E4572F'
HAIR, HAIR_HI = '#3A1424', '#7A2C3C'
BLUE, BLUE_SH = '#3D6FD6', '#2A4FA8'
CAT, CAT_SH, CAT_DK, CREAM = '#F59A2F', '#D8701C', '#B9530F', '#FFF0DA'
TEAL, TEAL_SH, COFFEE = '#25B5BE', '#16858F', '#4A2314'
WOOD, WOOD_SH, TOPW = '#B86A3C', '#8E4A2A', '#FFF0DA'


STEP = 4     # 1 cut shapes, 2 flat colours, 3 faces and details, 4 shadows and paper grain (the finished picture)


def det(x): return x if STEP >= 3 else ''          # faces and details
def fin(x): return x if STEP >= 4 else ''          # shadows, highlights, texture


def shape(d, fill, shades=(), soft=False): return E.shape(d, fill, shades if STEP >= 4 else (), soft)
def union(ds, fill, shades=()): return E.union(ds, fill, shades if STEP >= 4 else ())


def g(inner, tr): return f'<g transform="{tr}">{inner}</g>'


def room():
    o = [rect(0, 0, 1080, 1920, WALL)]
    o.append(fin(stroke(''.join(f'M{x} 0V1238' for x in range(60, 1080, 148)) + ''.join(f'M0 {y}H1080' for y in range(96, 1238, 148)), WALL_LINE, 5)))
    # window
    o.append(fin(rect(668, 278, 320, 392, SHADOW, 26)))
    o.append(rect(646, 256, 320, 392, CREAM, 26))
    o.append(rect(670, 280, 272, 344, '#9ED8EA', 10))
    c = E.clip('M670 280H942V624H670Z')
    o.append(f'<g clip-path="url(#{c})">' + path(ellipse(880, 345, 38, 38), '#FFD45C')
             + union([ellipse(720, 560, 70, 46), ellipse(785, 535, 62, 58), ellipse(850, 562, 66, 44), 'M660 560H920V640H660Z'], '#FFFFFF')
             + path('M660 600Q760 560 860 604T960 590V640H660Z', '#6FBF8A') + fin(path('M670 280H760L670 420Z', '#FFFFFF', 'opacity=".35"')) + '</g>')
    o.append(rect(796, 280, 20, 344, CREAM) + rect(670, 442, 272, 20, CREAM))
    o.append(rect(628, 640, 356, 30, CREAM, 10) + fin(rect(640, 668, 332, 12, SHADOW, 6)))
    # lower wall and floor
    o.append(rect(0, DESK_Y, 1080, 682, LOW) + fin(stroke('M150 1330V1770M390 1330V1770M630 1330V1770M870 1330V1770', LOW_SH, 7)))
    o.append(rect(0, 1782, 1080, 140, '#8E4A2A') + rect(0, 1782, 1080, 16, '#6E3620'))
    return ''.join(o)


def person(s):
    b = s['bob']; k = s['shock']
    o = []
    # torso: blue top, square shoulders
    body = f'M262 {832+b} C210 {842+b} 156 {852+b} 132 {888+b} C106 {930+b} 104 990 104 1060 L108 1240 H548 L548 1060 C548 990 540 {930+b} 514 {888+b} C490 {852+b} 436 {842+b} 386 {832+b}Z'
    neck = f'M270 740 H378 V{850+b} Q324 {892+b} 270 {850+b}Z'
    o.append(shape(body, BLUE, [('M60 780H196C158 900 190 1080 170 1260H60Z', BLUE_SH, 1)]))
    o.append(shape(neck, SKIN_SH, [('M260 740H390V806C350 830 300 830 260 806Z', '#7A3A22', .35)]))
    o.append(stroke(f'M262 {836+b} Q324 {914+b} 386 {836+b}', CREAM, 20))
    o.append(fin(stroke(f'M168 {950+b} Q188 1040 180 1120 M480 {950+b} Q462 1040 470 1120', BLUE_SH, 10)))
    # head, drawn around (0,0)
    h = []
    tx, ty = 20 * s['hturn'], 16 * (s['hdown'] - .55)
    for sd in (-1, 1):
        h.append(path(ellipse(sd * 158, 14, 30, 40), SKIN) + det(stroke(f'M{sd*156} -2 q{sd*18} 8 {sd*6} 32', SKIN_SH, 9)))
    face = 'M-150 -60 C-150 -168 -92 -192 0 -192 C92 -192 150 -168 150 -60 L152 52 C152 132 96 168 0 168 C-96 168 -152 132 -152 52Z'
    h.append(shape(face, SKIN, [('M-52 -200C-124 -80 -122 60 -58 180L-200 180V-200Z', SKIN_SH, .55)]))
    f0 = len(h)
    for sd in (-1, 1): h.append(path(ellipse(sd * 100, 62, 34, 20), CHEEK, 'opacity=".55"'))
    px, py = s['lx'] * 19, s['ly'] * 20
    for sd in (-1, 1):
        lid = .22 * (1 - k)
        h.append(eye(sd * 58, -4, 82, 98 + 14 * k, px, py, 19 - 3 * k, SKIN, lid=lid if lid > .04 else 0))
    up = 28 * k
    h.append(stroke(f'M{-102} {-74-up} Q{-64} {-86-up*1.5} {-24} {-74-up*.6} M{24} {-74-up*.6} Q{64} {-86-up*1.5} {102} {-74-up}', INK, 19))
    h.append(stroke('M-4 34 Q-22 68 8 70', SKIN_SH, 12))
    if k < .2:
        h.append(stroke('M-30 116 Q0 122 30 116', INK, 13))
    else:
        rx, ry = 20 + 14 * k, 10 + 32 * k
        d = ellipse(2, 118, rx, ry); c = E.clip(d)
        h.append(path(d, '#6B1F2A', f'stroke="{INK}" stroke-width="10"') + f'<g clip-path="url(#{c})">' + path(ellipse(6, 118 + ry, rx, ry * .55), '#E4705F') + '</g>')
    h[f0:] = [g(''.join(h[f0:]), f'translate({tx:.1f} {ty:.1f})')]
    hair = 'M-168 -20 C-196 -150 -130 -232 -36 -236 C-6 -266 92 -262 120 -222 C176 -198 192 -120 166 -20 L146 -28 C142 -70 130 -100 106 -118 C50 -96 -40 -104 -92 -142 C-104 -108 -126 -96 -142 -88 C-150 -70 -150 -40 -148 -28Z'
    h.append(path(hair, HAIR))
    h.append(fin(stroke('M-96 -196 C-40 -228 50 -228 96 -200 M-52 -166 C0 -190 66 -188 112 -160', HAIR_HI, 14)))
    if STEP < 3:
        h[f0:] = [x for x in h[f0:] if 'hair' in x]
        h.append(path(hair, HAIR))
    tilt = 2 * k + 5 * s['hturn'] + b * .15
    o.append(g(''.join(h), f'translate({324 + 10 * s["hturn"]:.1f} {653 + b * .5 - 14 * k:.1f}) rotate({tilt:.2f} 0 160)'))
    return ''.join(o)


def laptop():
    lid = 'M62 978 Q58 956 82 956 H436 Q460 956 462 978 L486 1224 H94Z'
    o = [shape(lid, '#C3C9D6', [('M40 940H150L190 1240H40Z', '#9AA1B4', 1), ('M330 940H390L300 1240H240Z', '#FFFFFF', .22)])]
    o.append(det(path(ellipse(272, 1090, 30, 30), '#9AA1B4')))
    o.append(rect(76, 1216, 436, 24, '#9AA1B4', 11) + rect(76, 1216, 436, 8, '#DDE2EC', 4))
    return ''.join(o)


def desk():
    o = [rect(46, 1300, 46, 490, WOOD_SH), rect(EDGE - 79, 1300, 46, 490, WOOD_SH), rect(92, 1300, 26, 490, LOW_SH), rect(EDGE - 33, 1300, 26, 490, LOW_SH)]
    o.append(rect(-40, DESK_Y, EDGE + 40, 26, TOPW, 8))
    o.append(rect(-40, DESK_Y + 22, EDGE + 34, 56, WOOD, 8) + rect(-40, DESK_Y + 62, EDGE + 34, 16, WOOD_SH, 6))
    o.append(fin(stroke('M90 1284h150M420 1290h90M640 1282h170', WOOD_SH, 7)))
    return ''.join(o)


def cat_back():
    tail = 'M520 1196 C430 1210 388 1150 420 1096 C436 1068 470 1070 478 1094'
    c = E.clip(ellipse(486, 1090, 40, 36))
    return (stroke(tail, CAT, 52) + det(stroke('M402 1152l40 -8M412 1102l32 20', CAT_DK, 16))
            + f'<g clip-path="url(#{c})">' + stroke(tail, CREAM, 52) + '</g>')


def cat(s):
    o = []
    body = 'M510 1238 C486 1130 516 996 614 988 C714 988 752 1096 746 1238Z'
    o.append(shape(body, CAT, [('M470 980H560C528 1060 540 1180 566 1250H470Z', CAT_SH, 1)]))
    c = E.clip(body)
    o.append(f'<g clip-path="url(#{c})">' + path(ellipse(640, 1130, 58, 104), CREAM)
             + det(stroke('M500 1060q44 2 62 26M496 1110q42 0 62 22M498 1162q36 0 54 18M742 1056q-36 4 -52 26', CAT_DK, 17)) + '</g>')
    # hind paw and the standing front leg
    o.append(path(ellipse(540, 1220, 48, 22), CAT_SH))
    o.append(union([capsule((628, 1120), 27, (624, 1216), 25), ellipse(626, 1220, 36, 20)], CAT))
    o.append(det(stroke('M612 1222v12M640 1222v12', CAT_DK, 5)))
    # head
    h = []
    for sd in (-1, 1):
        h.append(path(f'M{sd*118} -30 L{sd*114} -150 Q{sd*108} -168 {sd*92} -156 L{sd*28} -96Z', CAT))
        h.append(path(f'M{sd*100} -62 L{sd*98} -130 L{sd*52} -90Z', '#F5846E'))
    head = 'M0 -106 C88 -106 130 -60 130 2 C152 26 140 44 126 46 C112 90 64 106 0 106 C-64 106 -112 90 -126 46 C-140 44 -152 26 -130 2 C-130 -60 -88 -106 0 -106Z'
    h.append(shape(head, CAT, [('M-60 -130C-124 -40 -110 60 -50 130H-170V-130Z', CAT_SH, .9)]))
    h.append(det(stroke('M0 -104v34M-34 -98l8 30M34 -98l-8 30', CAT_DK, 14)))
    h.append(path(ellipse(-24, 46, 38, 30), CREAM) + path(ellipse(24, 46, 38, 30), CREAM) + path(ellipse(0, 74, 30, 20), CREAM))
    f0 = len(h)
    for sd in (-1, 1): h.append(path(ellipse(sd * 84, 40, 22, 13), CHEEK, f'opacity="{.55*s["pleased"]:.2f}"'))
    lid = s['lid']
    for sd in (-1, 1):
        x = sd * 52
        if lid > .93:
            h.append(stroke(f'M{x-30} -8 Q{x} {-30} {x+30} -8', INK, 12))
        else:
            d = ellipse(x, -10, 33, 34); c = E.clip(d)
            cut = -44 + 68 * lid
            h.append(path(d, '#FFF6C8') + f'<g clip-path="url(#{c})">' + path(ellipse(x - 13, 0, 11, 25), INK)
                     + path(ellipse(x - 17, -2, 4, 6), '#FFF') + path(f'M{x-50} -60H{x+50}V{cut+sd*0}H{x-50}Z', CAT_SH) + '</g>'
                     + stroke(f'M{x-34} {cut} H{x+34}', INK, 10))
    h.append(path('M-15 24 Q0 18 15 24 L0 42Z', '#D9485A'))
    m = s['pleased']
    h.append(stroke(f'M0 42 v10 M0 52 q{-18} {18+4*m} {-40-6*m} {4-14*m} M0 52 q18 {18+4*m} {40+6*m} {4-14*m}', INK, 9))
    h.append(stroke('M-92 34l-66 -10M-92 52l-64 10M92 34l66 -10M92 52l64 10', CREAM, 7))
    h[f0:] = [det(g(''.join(h[f0:]), f'translate({14 * s["turn"]:.1f} 0)'))]
    if STEP < 3: h.append(path(ellipse(-24, 46, 38, 30), CREAM) + path(ellipse(24, 46, 38, 30), CREAM) + path(ellipse(0, 74, 30, 20), CREAM))
    o.append(g(''.join(h), f'translate({622 + 6 * s["turn"]:.1f} 884) rotate({5 * s["turn"] + 1:.2f} 0 90)'))
    # collar shadow line under the chin
    return ''.join(o)


def paw(s):
    px, py = s['px'], s['py']
    sx, sy = 686 + CAT_DX, 1076
    mx, my = (sx + px) / 2, (sy + py) / 2 + 26
    o = [union([capsule((sx, sy), 40, (mx, my), 31), capsule((mx, my), 31, (px - 8, py), 27), ellipse(px, py, 37, 31)], CAT,
               [(capsule((sx, sy + 46), 18, (mx, my + 34), 14) + capsule((mx, my + 34), 14, (px, py + 34), 13), CAT_SH, 1)])]
    o.append(det(stroke(f'M{px+14} {py-10}l22 2M{px+14} {py+10}l22 0', CAT_DK, 6)))
    o.append(det(stroke(f'M{mx-14} {my-30}l6 26M{mx+14} {my-30}l4 24', CAT_DK, 11)))
    return ''.join(o)


def cup(s):
    body = 'M-70 -82 H70 L60 68 Q58 84 40 84 H-40 Q-58 84 -60 68Z'
    o = [stroke('M62 -40 C128 -48 128 46 56 40', TEAL_SH, 28), shape(body, TEAL, [('M-90 -100H-30C-44 -20 -36 40 -30 100H-90Z', TEAL_SH, 1), ('M28 -100H46L40 100H22Z', '#8FE3E4', 1)]),
         path(ellipse(0, -82, 70, 19), CREAM), path(ellipse(0, -82, 56, 12), COFFEE), det(path(ellipse(0, 12, 24, 24), CREAM, 'opacity=".9"'))]
    return g(''.join(o), f'translate({s["cx"]:.1f} {s["cy"]:.1f}) rotate({s["cr"]:.1f})')


def coffee(s):
    u = s['spill']
    if u is None: return ''
    o = []
    d = splash(s, loose=True)
    if d:
        c = E.clip(d)
        o.append(path(d, COFFEE) + f'<g clip-path="url(#{c})">' + fin(stroke(f'M{s["cx"]+10:.0f} {s["cy"]-112:.0f} q-80 -40 -64 -112', '#8A4A28', 14)) + '</g>')
    for x, y, sz, a in drops(s):
        o.append(g(path(f'M0 {-sz*1.5} C{sz*.6} {-sz*.6} {sz} {-sz*.1} {sz} {sz*.3} A{sz} {sz} 0 0 1 {-sz} {sz*.3} C{-sz} {-sz*.1} {-sz*.6} {-sz*.6} 0 {-sz*1.5}Z', COFFEE)
                   + fin(path(ellipse(-sz * .35, sz * .25, sz * .18, sz * .28), '#B9714A')), f'translate({x:.0f} {y:.0f}) rotate({a:.0f})'))
    return ''.join(o)


def motion(s, t):
    m = s['mark']
    if m < .05: return ''
    return g(stroke('M506 560l40 -34M524 618l48 -12M494 512l20 -46', CREAM, 15), f'translate(500 580) scale({m:.2f}) translate(-500 -580)')


def picture(t):
    E.DEFS.clear(); E._n[0] = 0
    s = state(t)
    scene = person(s) + laptop() + g(cat_back() + cat(s), f'translate({CAT_DX} 0)')
    # flat drop shadow of the figures on the wall
    shade = f'<g clip-path="url(#upper)">{silhouette(scene, SHADOW, 30, -6)}</g>'
    contact = ''.join(path(ellipse(x, DESK_Y + 4, w, 11), '#7A3A22', 'opacity=".28"') for x, w in ((290, 250), (610 + CAT_DX, 160)))
    if t <= 2.22: contact += path(ellipse(s['cx'], DESK_Y + 4, 78, 11), '#7A3A22', 'opacity=".3"')
    body = room() + fin(shade) + desk() + fin(contact) + scene + paw(s) + cup(s) + coffee(s) + det(motion(s, t))
    if STEP == 1:     # only the cut shapes, in one paper colour on the bare wall
        body = rect(0, 0, 1080, 1920, WALL) + silhouette(desk() + scene + paw(s) + cup(s) + coffee(s), CREAM, 0, 0)
    defs = ('<clipPath id="upper"><rect width="1080" height="1238"/></clipPath>'
            '<filter id="grain" x="0" y="0" width="100%" height="100%" color-interpolation-filters="sRGB"><feTurbulence type="fractalNoise" baseFrequency=".75" numOctaves="2" seed="7"/>'
            '<feColorMatrix type="matrix" values="0 0 0 0 .5  0 0 0 0 .5  0 0 0 0 .5  2.2 0 0 0 -.6"/></filter>'
            '<filter id="speck" x="0" y="0" width="100%" height="100%" color-interpolation-filters="sRGB"><feTurbulence type="fractalNoise" baseFrequency=".6" numOctaves="2" seed="3"/>'
            '<feColorMatrix type="matrix" values="0 0 0 0 .12  0 0 0 0 .04  0 0 0 0 .06  -2.6 0 0 0 1.3"/></filter>')
    grain = '<rect width="1080" height="1920" filter="url(#speck)" opacity=".32"/><rect width="1080" height="1920" filter="url(#grain)" opacity=".12"/>'
    return f'<svg width="1080" height="1920" viewBox="0 0 1080 1920" style="display:block" xmlns="http://www.w3.org/2000/svg"><defs>{defs}{"".join(E.DEFS)}</defs>{body}{fin(grain)}</svg>'


if __name__ == '__main__':
    if '--step' in sys.argv:          # 1 to 4: the picture as it stands after that making step
        i = sys.argv.index('--step'); STEP = int(sys.argv[i + 1]); del sys.argv[i:i + 2]
    run(picture)
