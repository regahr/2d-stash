"""Bold ink cartoon: even black lines, saturated flat colour with one shadow tone, a busy patterned room, fine grain.
python3 draw.py --t 2.3 --out still.png [--step 1..4]  |  python3 draw.py --all frames --from 0 --to 40"""
import math, random, sys
from kit import *
import story
from story import state, drops, DESK_Y, EDGE, CAT_DX

story.EASE = 'snap'
STEP = 4        # 1 ink lines, 2 flat colour, 3 room patterns and details, 4 shadow tones and grain
INK = '#16110F'
W = 9
SKIN, SKIN_SH, HAIR, HAIR_HI = '#F4BC85', '#D98E57', '#231C22', '#5B4A5A'
BLUE, BLUE_SH = '#1E9BE0', '#1272AE'
CAT, CAT_SH, CAT_DK, CREAM = '#FF9A26', '#E2700F', '#B24E06', '#FFF2DA'
TEAL, TEAL_SH, COFFEE = '#22C1B4', '#148A84', '#5A2A14'
WOOD, WOOD_SH = '#B9692F', '#8A4A20'
PAPER = '#FBF7EC'


def c(col): return PAPER if STEP == 1 else col
def P(d, fill, w=W): return path(d, c(fill), w, INK)
def F(d, fill, extra=''): return '' if STEP == 1 and fill != INK else path(d, fill, extra=extra)
def L(d, w=6, col=INK, extra=''): return '' if STEP == 1 and col != INK else path(d, 'none', w, col, extra)
def det(x): return x if STEP >= 3 else ''
def R(x, y, w, h, fill, sw=W, r=8): return P(f'M{x+r} {y}H{x+w-r}Q{x+w} {y} {x+w} {y+r}V{y+h-r}Q{x+w} {y+h} {x+w-r} {y+h}H{x+r}Q{x} {y+h} {x} {y+h-r}V{y+r}Q{x} {y} {x+r} {y}Z', fill, sw)


def cel(d, base, sh, dx=-30, dy=-8, w=W):
    """colour plus one shadow tone on the side away from the window (the left)"""
    if STEP < 4: return P(d, base, w)
    return path(d, sh) + inside(d, path(d, base, extra=f'transform="translate({-dx} {dy})"')) + path(d, 'none', w, INK)


def room():
    o = [F('M0 0H1080V1920H0Z', '#FFC93C')]
    # tiled wall
    o.append(R(-20, 462, 1120, 800, '#FFF1C4', 0, 0))
    o.append(det(''.join(F(f'M{x} {y}h150v150h-150z', '#FFE39A') for i, x in enumerate(range(-20, 1100, 150)) for j, y in enumerate(range(462, 1240, 150)) if (i + j) % 2)))
    o.append(L(''.join(f'M{x} 462V1240' for x in range(130, 1080, 150)) + ''.join(f'M-20 {y}H1100' for y in range(612, 1240, 150)), 5))
    # patterned border
    o.append(R(-20, 392, 1120, 72, '#2F86C9', W, 0))
    o.append(det(''.join(P(f'M{x} 402l26 26l-26 26l-26 -26z', CREAM, 5) + F(ell(x, 428, 8), '#E5261F') + F(ell(x + 45, 428, 7), '#FFC93C') for x in range(20, 1100, 90))))
    # shelf with jars and bottles
    def jar(x, w, h, body, lid):
        y = 262 - h
        return (R(x, y, w, h, '#D8F0F2', 7, 14) + F(f'M{x+5} {y+h*.4}h{w-10}v{h*.6-6}h{-(w-10)}z', body) + R(x + 6, y - 20, w - 12, 24, lid, 7, 6)
                + det(L(f'M{x+14} {y+14}v{h-32}', 7, '#FFFFFF')))
    def bottle(x, h, body, cap):
        y = 262 - h
        return (P(f'M{x} 262V{y+50}Q{x} {y+30} {x+18} {y+22}V{y}H{x+38}V{y+22}Q{x+56} {y+30} {x+56} {y+50}V262Z', body, 7)
                + R(x + 14, y - 14, 28, 18, cap, 6, 4) + det(R(x + 8, y + 62, 40, 36, CREAM, 5, 4) + F(ell(x + 28, y + 80, 9), cap)))
    o.append(det(jar(48, 80, 100, '#D9402C', '#2F86C9')) + det(jar(144, 66, 74, '#F4EFE2', '#E5261F')) + det(bottle(228, 130, '#7A3517', '#E5261F'))
             + det(bottle(300, 108, '#4CC36A', '#FFC93C')) + det(jar(374, 70, 62, '#E7A52C', '#4CC36A')))
    o.append(R(24, 262, 452, 30, WOOD, W, 6) + L('M70 292l18 44M430 292l-18 44', 9))
    # hanging pan and ladle on a rail
    o.append(det(G(R(496, 40, 190, 18, WOOD_SH, 7, 8) + L('M530 58v62M646 58v40', 8)
                 + R(516, 112, 28, 104, '#4A3A34', 7, 12) + P(ell(530, 282, 70), '#6D747D') + F(ell(530, 282, 46), '#565C66') + L('M496 262q10 -20 34 -26', 7, '#C9D1D9')
                 + L('M646 98v120', 13) + P('M610 218h72a36 36 0 0 1 -72 0z', '#BDB6B4', 7), 'translate(-26 0)')))
    # wall clock
    o.append(det(P(ell(992, 560, 66), '#E5261F') + P(ell(992, 560, 49), CREAM, 6) + L('M992 560V528M992 560l23 13', 8)))
    # window with curtain, roofs outside
    o.append(R(668, 118, 330, 236, '#B5713A', W, 10) + R(690, 140, 286, 192, '#BDEBFF', 7, 4))
    o.append(det(inside('M690 140H976V332H690Z', P('M690 300L752 244L816 300Z', '#D9633A', 6) + P('M792 312L880 228L976 312Z', '#A8432A', 6)
                                                  + R(690, 298, 290, 50, '#FFF1C4', 6, 0) + F(ell(734, 190, 28), '#FFE46B') + F(ell(900, 178, 44, 18) + ell(930, 168, 30, 20), '#FFFFFF'))))
    o.append(L('M833 140V332M690 232H976', 13) + L('M833 140V332M690 232H976', 5, '#B5713A'))
    o.append(R(650, 100, 366, 26, '#8A4A20', 7, 10))
    o.append(det(P('M958 112H1060Q1038 230 1062 372Q1010 396 962 362Q990 300 948 226Z', '#2FA29A') + L('M990 140q-10 90 16 210M1030 138q-16 100 0 220', 6)
                 + ''.join(F(ell(x, y, 9), CREAM) for x, y in ((986, 170), (1024, 222), (996, 290), (1032, 330), (1026, 150)))))
    # calendar without words
    o.append(det(R(716, 500, 176, 180, CREAM, 7, 10) + R(716, 500, 176, 46, '#E5261F', 7, 10) + L('M752 486v32M856 486v32', 11)
                 + ''.join(F(f'M{736+i*38} {566+j*34}h24v20h-24z', '#2F86C9' if (i, j) == (2, 1) else '#D8C79C') for i in range(4) for j in range(3))))
    # framed picture of a fish
    o.append(det(G(R(516, 476, 150, 116, '#C9813F', 7, 8) + R(532, 492, 118, 84, '#BDEBFF', 5, 4) + P('M552 534q32 -36 66 0q-34 36 -66 0zM618 534l22 -20v40z', '#FF7A1F', 5) + F(ell(566, 528, 5), INK), 'translate(372 256)')))
    # under the desk: warm wall, floor tiles, things left lying
    o.append(R(-20, DESK_Y, 1120, 720, '#E8825A', W, 0))
    o.append(det(''.join(P(f'M{x} {y}q16 -20 32 0q-16 20 -32 0z', '#F6A278', 4) for i, x in enumerate(range(10, 1100, 130)) for y in range(1330 + 60 * (i % 2), 1700, 120))))
    o.append(R(-20, 1716, 1120, 220, '#F4E3BC', W, 0))
    o.append(det(''.join(F(f'M{x} 1716h96l-26 96h-96z', '#3F8E7C') for x in range(0, 1200, 192)) + ''.join(F(f'M{x} 1812h96l-30 120h-96z', '#3F8E7C') for x in range(70, 1200, 192))))
    o.append(L('M-20 1812H1100', 6))
    # basket with a ball of yarn, slippers, books
    o.append(det(P(ell(226, 1608, 56), '#FF4F8B', 8) + L('M186 1590q40 -26 82 20M178 1622q50 -30 96 4M202 1566q10 50 58 62', 5)
                 + P('M140 1620H318L296 1752H162Z', '#C9813F') + L('M150 1660H308M157 1702H301M190 1624l8 126M232 1624v126M272 1624l-8 126', 5)))
    o.append(det(P(ell(490, 1762, 66, 28), '#8E44D0', 8) + P(ell(512, 1748, 36, 22), CREAM, 7) + P(ell(612, 1786, 66, 28), '#8E44D0', 8) + P(ell(634, 1772, 36, 22), CREAM, 7)))
    o.append(det(R(360, 1700, 150, 34, '#2F86C9', 7, 4) + R(372, 1668, 130, 34, '#FFC93C', 7, 4) + R(366, 1638, 142, 32, '#4CC36A', 7, 4)))
    return ''.join(o)


def person(s):
    b, k = s['bob'], s['shock']
    o = []
    o.append(cel(f'M270 {740+b} L272 {850+b} Q324 {900+b} 378 {850+b} L378 {740+b}Z', SKIN, SKIN_SH))
    torso = f'M272 {826+b} C214 {840+b} 148 {846+b} 126 {906+b} C106 {962+b} 106 1060 110 1250 H548 C550 1060 546 {962+b} 524 {906+b} C500 {846+b} 436 {840+b} 376 {826+b} Q324 {884+b} 272 {826+b}Z'
    o.append(cel(torso, BLUE, BLUE_SH, -44, 0))
    o.append(L(f'M272 {826+b} Q324 {886+b} 376 {826+b}', 24) + L(f'M272 {826+b} Q324 {886+b} 376 {826+b}', 10, '#BDE6FA'))
    o.append(det(L(f'M170 {950+b} q-12 80 10 160 M480 {946+b} q14 80 -6 170 M208 {884+b} q28 10 52 4')))
    tx, ty = 30 * s['hturn'], 24 * (s['hdown'] - .55)
    ears = ''
    for sd in (-1, 1):
        x = sd * 148 - 8 * s['hturn']
        ears += cel(f'M{x-sd*14} -18C{x+sd*38} -46 {x+sd*46} 34 {x+sd*12} 54C{x} 62 {x-sd*12} 50 {x-sd*14} 34Z', SKIN, SKIN_SH, -10, 0) + det(L(f'M{x+sd*6} -4q{sd*22} 6 {sd*4} 34', 5))
    head = 'M-148 -62C-150 -210 150 -210 148 -62L144 34C140 104 100 150 50 172Q0 190 -50 172C-100 150 -140 104 -144 34Z'
    f = []
    for sd in (-1, 1): f.append(det(F(ell(sd * 100, 62, 32, 18), '#EE6B4C', 'opacity=".55"')))
    for sd in (-1, 1):
        x, y = sd * 60, 2
        rx, ry = 38 + 8 * k, 34 + 20 * k
        d = ell(x, y, rx, ry)
        f.append(P(d, '#FFFFFF', 8))
        px, py = x + s['lx'] * (rx - 18), y + s['ly'] * (ry - 17)
        lid = y - ry + (1 - k) * ry * .62
        f.append(inside(d, F(ell(px, py, 16 - 4 * k), INK) + F(ell(px + 6, py - 6, 5), '#FFFFFF')
                        + (path(f'M{x-70} {y-90}H{x+70}V{lid:.0f}H{x-70}Z', c(SKIN)) if k < .9 else '')))
        if k < .9: f.append(L(f'M{x-rx-3} {lid:.0f}H{x+rx+3}', 10))
    up = 40 * k
    f.append(P(f'M-112 {-52-up*.7}Q-66 {-82-up*1.3} -20 {-58-up}L-22 {-42-up}Q-66 {-60-up*1.2} -108 {-36-up*.7}Z', HAIR, 4)
             + P(f'M112 {-52-up*.7}Q66 {-82-up*1.3} 20 {-58-up}L22 {-42-up}Q66 {-60-up*1.2} 108 {-36-up*.7}Z', HAIR, 4))
    f.append(L('M6 20L20 68Q10 84 -12 76', 7))
    if k < .2: f.append(L('M-32 118Q4 108 34 120', 9) + det(L('M-12 140q14 6 28 0', 5, SKIN_SH)))
    else:
        d = ell(2, 126, 22 + 14 * k, 6 + 32 * k)
        f.append(path(d, c('#6E1414')) + det(inside(d, F(ell(6, 126 + 6 + 32 * k, 30, 22), '#F0707A') + F(f'M-50 60H60V{126-6-32*k+19:.0f}H-50Z', '#FFFFFF'))) + path(d, 'none', W, INK))
    hair = ('M-156 4C-190 -90 -168 -190 -96 -220C-52 -262 40 -258 84 -232C150 -226 182 -150 170 -84Q166 -36 152 4C146 -40 140 -70 126 -92'
            'C76 -104 36 -122 8 -150Q-6 -104 -74 -96Q-112 -90 -132 -70Q-146 -46 -156 4Z')
    top = cel(hair, HAIR, '#0F0B10', -24, 0) + det(L('M-108 -188Q-54 -232 14 -224M36 -224Q96 -220 134 -176M-132 -150q10 -20 26 -32', 9, HAIR_HI) + L('M8 -150Q28 -188 72 -200', 6, HAIR_HI))
    h = ears + cel(head, SKIN, SKIN_SH, -26, -6) + G(''.join(f), f'translate({tx:.1f} {ty:.1f})') + top
    o.append(G(h, f'translate({324 + 14 * s["hturn"]:.1f} {652 + b * .5 - 16 * k:.1f}) rotate({2 * k + 7 * s["hturn"] + b * .15:.2f} 0 160) scale(1.04)'))
    if s['mark'] > .05:
        o.append(G(L('M500 500l30 -40M522 560l52 -22M478 462l6 -46', 15) + L('M500 500l30 -40M522 560l52 -22M478 462l6 -46', 5, CREAM), f'translate(490 520) scale({s["mark"]:.2f}) translate(-490 -520)'))
    return ''.join(o)


def laptop():
    lid = 'M64 978Q60 954 86 954H436Q462 954 464 978L488 1222H92Z'
    o = [cel(lid, '#C8CFDA', '#98A1B2', -60, 0), R(72, 1214, 440, 28, '#AEB6C6', W, 12)]
    o.append(det(P(ell(276, 1086, 34), '#FFC93C', 6) + P('M262 1078q14 -22 30 0q-4 26 -30 0z', '#4CC36A', 5)
                 + P('M128 1012l56 -10l10 50l-56 10z', '#FF4F8B', 6) + F(ell(161, 1032, 13), '#FFF2DA')
                 + P(ell(388, 1160, 30, 24), '#2F86C9', 6) + L('M374 1160h28', 7, '#FFFFFF')
                 + L('M330 978l74 0M118 1190l40 0', 5, '#FFFFFF')))
    return ''.join(o)


def desk():
    o = [cel(f'M50 1310H100L96 1790H56Z', WOOD_SH, '#6B3614', -14, 0), cel(f'M{EDGE-86} 1310H{EDGE-36}L{EDGE-44} 1790H{EDGE-80}Z', WOOD_SH, '#6B3614', -14, 0)]
    o.append(R(108, 1320, 340, 118, WOOD, W, 8) + det(R(132, 1340, 292, 78, '#C9813F', 6, 6) + P(ell(278, 1378, 17), '#FFC93C', 6)))
    o.append(cel(f'M-30 {DESK_Y}H{EDGE}V{DESK_Y+44}H-30Z', '#E39A52', '#C17A34', 0, -16))
    o.append(R(-30, DESK_Y + 44, EDGE + 18, 40, WOOD, W, 6))
    o.append(det(L('M80 1262h170M330 1270h110M600 1258h180M140 1304h90M520 1306h220', 5)))
    return ''.join(o)


def cat(s):
    o = []
    tail = 'M560 1200C452 1250 372 1184 414 1104C426 1074 466 1062 478 1092'
    o.append(L(tail, 66) + path(tail, 'none', 48, c(CAT), 'stroke-linecap="round"') + det(L('M392 1166l46 -12M398 1128l44 6M438 1204l18 -34', 14, CAT_DK)))
    body = 'M614 978C540 984 512 1070 498 1140C480 1216 520 1244 566 1242H704C752 1240 762 1200 756 1140C744 1040 700 974 614 978Z'
    o.append(cel(body, CAT, CAT_SH, -46, 0))
    o.append(det(inside(body, F('M606 1000Q560 1060 588 1112L608 1090L624 1118L642 1088L662 1108Q700 1056 670 1000Z', CREAM) + L('M496 1092q40 0 66 22M488 1140q40 -2 68 20M498 1190q34 -4 56 14M760 1100q-40 2 -58 26M762 1150q-34 0 -50 20', 18, CAT_DK)) + L(body, W)))
    o.append(P(ell(546, 1224, 54, 24), CAT) + det(L('M524 1232v14M550 1234v14', 5)))
    far = 'M589 1122C590 1150 588 1190 584 1210C570 1246 646 1250 640 1214C638 1180 638 1150 642 1122'
    o.append(path(far, c(CAT)) + path(far, 'none', W, INK) + det(L('M600 1230v12M620 1231v12', 5)))
    h = []
    turn = s['turn']
    for sd in (-1, 1):
        ear = f'M{sd*126} -26Q{sd*140} -110 {sd*118} -160Q{sd*66} -144 {sd*28} -96Z'
        h.append(cel(ear, CAT, CAT_SH, -14, 0) + F(f'M{sd*104} -60Q{sd*116} -106 {sd*108} -132Q{sd*78} -118 {sd*54} -92Z', '#FF8A7A'))
    head = 'M0 -108C84 -108 134 -60 134 0L156 26L130 32L148 56L114 56C92 96 52 110 0 110C-52 110 -92 96 -114 56L-148 56L-130 32L-156 26L-134 0C-134 -60 -84 -108 0 -108Z'
    h.append(cel(head, CAT, CAT_SH, -36, -6))
    f = [det(L('M0 -102v34M-36 -98l10 30M36 -98l-10 30M-128 0l36 6M128 0l-36 6', 13, CAT_DK))]
    f.append(F(ell(-24, 52, 40, 30) + ' ' + ell(24, 52, 40, 30) + ' ' + ell(0, 74, 30, 22), CREAM))
    for sd in (-1, 1): f.append(F(ell(sd * 92, 36, 22, 13), '#FF4F5E', f'opacity="{.7*s["pleased"]:.2f}"'))
    lid = s['lid']
    for sd in (-1, 1):
        x = sd * 55
        if lid > .93:
            f.append(L(f'M{x-36} 0Q{x} {-34} {x+36} 0', 14))
        else:
            d = ell(x, -16, 39, 40); cut = -58 + 80 * lid
            f.append(path(d, c('#FFF27A')) + inside(d, F(ell(x + 15 * turn, -6, 13, 28), INK) + F(ell(x + 15 * turn - 5, -10, 5), '#FFFFFF')
                                                  + F(f'M{x-60} -80H{x+60}V{cut}H{x-60}Z', CAT_SH)) + path(d, 'none', 8, INK) + L(f'M{x-41} {cut}H{x+41}', 12))
    f.append(P('M-16 24Q0 17 16 24L0 43Z', '#E5484F', 6))
    m = s['pleased']
    f.append(L(f'M0 43v10M0 54q-18 {17+7*m:.0f} {-40-10*m:.0f} {3-18*m:.0f}M0 54q18 {17+7*m:.0f} {40+10*m:.0f} {3-18*m:.0f}', 8))
    f.append(L('M-86 40l-92 -12M-86 58l-86 14M86 40l92 -12M86 58l86 14', 5))
    h.append(G(''.join(f), f'translate({26 * turn:.1f} 0)'))
    collar = det(P('M548 958Q622 1012 700 956L704 978Q622 1038 544 980Z', '#E5261F', 7) + P(ell(622 + 10 * turn, 1022, 20), '#FFD23C', 7) + L(f'M{612+10*turn:.0f} 1024h20', 5))
    o.append(G(''.join(h), f'translate({624 + 14 * turn:.1f} 882) rotate({9 * turn:.2f} 0 90)'))
    o.append(collar)
    return ''.join(o)


def paw(s):
    px, py = s['px'], s['py']
    fill, line, th = leg((652 + CAT_DX + 20, 1072), (px - 6, py), 50, 36, 22)
    o = path(fill, c(CAT)) + path(line, 'none', W, INK)
    o += det(G(L('M10 -12h22M10 11h22', 6), f'translate({px-6:.0f} {py:.0f}) rotate({math.degrees(th):.0f})'))
    return o


def cup(s):
    body = 'M-70 -82H70L62 62Q60 86 34 86H-34Q-60 86 -62 62Z'
    o = [L('M60 -44C140 -56 140 56 52 42', 40), L('M60 -44C140 -56 140 56 52 42', 22, '#22C1B4') if STEP > 1 else path('M60 -44C140 -56 140 56 52 42', 'none', 22, PAPER),
         cel(body, TEAL, TEAL_SH, -36, 0),
         det(inside(body, F('M-80 24H80V48H-80Z', CREAM) + ''.join(F(f'M{x} -28l14 14l-14 14l-14 -14z', '#FFD23C') for x in (-36, 8, 52))) + path(body, 'none', W, INK)),
         P(ell(0, -82, 70, 20), CREAM, 8), F(ell(0, -82, 55, 12), COFFEE)]
    return G(''.join(o), f'translate({s["cx"]:.1f} {s["cy"]:.1f}) rotate({s["cr"]:.1f})')


def coffee(s):
    if s['spill'] is None: return ''
    o = []
    d, end = stream(s)
    if d:
        o.append(P(d, '#7A3A18', 8) + det(inside(d, L(f'M{s["cx"]+68:.0f} {s["cy"]-70:.0f}q40 -70 -30 -120', 9, '#C97A3E'))))
        o.append(P(ell(end[0], end[1], end[2]), '#7A3A18', 8))
    for x, y, sz, a in drops(s):
        o.append(G(P(drop_d(x, y, sz), '#7A3A18', 7) + det(F(ell(-sz * .35, sz * .3, sz * .2, sz * .3), '#E39A52')), f'translate({x:.0f} {y:.0f}) rotate({a:.0f})'))
    return ''.join(o)


def picture(t):
    reset()
    s = state(t)
    shade = ''
    if STEP >= 4:
        shade = F(''.join(ell(x, DESK_Y + 8, w, 13) for x, w in ((290, 240), (610, 160))) + (ell(s['cx'], DESK_Y + 8, 82, 12) if t <= 2.22 else ''), INK, 'opacity=".24"')
    who, pet = person(s), G(cat(s), f'translate({CAT_DX} 0)')
    drop = ''
    if STEP >= 4:           # the hard shadow the figures throw on the tiles
        drop = f'<g clip-path="url(#{clip(f"M0 0H1080V{DESK_Y}H0Z")})" opacity=".34"><g transform="translate(44 -10)"><g filter="url(#flat)">{who}{laptop()}{pet}</g></g></g>'
    art = room() + drop + who + desk() + shade + laptop() + pet + paw(s) + cup(s) + coffee(s)
    defs = ('<filter id="flat" color-interpolation-filters="sRGB"><feColorMatrix type="matrix" values="0 0 0 0 .55  0 0 0 0 .24  0 0 0 0 .05  0 0 0 1 0"/></filter>'
            '<filter id="grain" x="0" y="0" width="100%" height="100%" color-interpolation-filters="sRGB"><feTurbulence type="fractalNoise" baseFrequency=".65" numOctaves="2" seed="7"/>'
            '<feColorMatrix type="matrix" values="1.6 0 0 0 -.3  1.6 0 0 0 -.3  1.6 0 0 0 -.3  0 0 0 0 1"/></filter>')
    grain = '<rect width="1080" height="1920" filter="url(#grain)" opacity=".26" style="mix-blend-mode:soft-light"/>' if STEP >= 4 else ''
    return svg(art + grain, defs)


if __name__ == '__main__':
    main(sys.modules[__name__], picture)
