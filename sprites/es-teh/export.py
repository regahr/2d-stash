"""Writes every sprite as SVG: python3 export.py svg    Then tight crops and PNG previews: node crop.mjs svg png"""
import math, os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import es_teh as E
from es_teh import *

OUT = sys.argv[1] if len(sys.argv) > 1 else 'svg'
os.makedirs(OUT, exist_ok=True)
FILTERS = ('<filter id="soft" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="9"/></filter>')
HIM_HOT = dict(HOT, shirt='#F2E6D0')
HIM = dict(SHADE, shirt='#F2E6D0', shirt_sh='#C9BFA6')          # him and her under the umbrella
HER_SHIRT = '#F2E6D0'


def save(name, title, fn):
    E.DEFS.clear(); E._n[0] = 0
    body = fn()
    open(f'{OUT}/{name}.svg', 'w').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-200 -200 1600 2200"><title>{title}</title>'
                                         f'<defs>{FILTERS}{"".join(E.DEFS)}</defs>{body}</svg>\n')


def pose(**k):
    return {**POSE0, **k}


# ---------------------------------------------------------------- Mas
def mas_hot(P, hair, wash):
    """in the sun, holding the thesis"""
    p, sy = HIM_HOT, 380
    top = sy + 92
    o = N('torso', torso(p, sy)) + N('head', g(head(p, P, hair=hair, wash=wash), 'translate(0 225) translate(0 -225)')) + N('book', book_front(top, 0))
    for sd, name in ((-1, 'arm_left'), (1, 'arm_right')):
        o += N(name, arm(p, (sd * 240, sy + 48), (sd * 355, top + 215), (sd * 214, top + 330), sd > 0, p['shirt'], p['shirt_sh'], ang=-74))
    return o


def mas_shade(P, hair, jacket=False, cy=880, sh_y=1184, wash=0.0, fist_up=False):
    """under the umbrella, at the cart. Body in the film's picture coordinates"""
    p, cx, k = HIM, 310, .8
    jp = ('#35705A', '#285643') if jacket else (p['shirt'], p['shirt_sh'])
    o = N('torso', at(cx, cy, k, torso(p, (sh_y - cy) / k, jacket)))
    o += N('head', at(cx, cy, k, head(p, P, hair=hair, wash=wash)))
    if not fist_up:
        o += N('arm_left', arm(p, (118, sh_y + 40), (62, sh_y + 219), (140, sh_y + 250), False, *jp, k=.8, no_hand=True))
    o += N('arm_right', arm(p, (502, sh_y + 40), (558, sh_y + 219), (480, sh_y + 250), True, *jp, k=.8, no_hand=True))
    if fist_up:
        o += N('arm_left', fist_arm(p, (130, sh_y + 8), (48, sh_y - 96), (76, 868), (1.15, 1.15)))
    return o


def fist_arm(p, sh, el, fi, scale):
    """the knocking arm: shoulder, elbow, fist. Move the three points to make it knock"""
    fx, fy = scale
    ux, uy = el[0] - sh[0], el[1] - sh[1]; n = math.hypot(ux, uy) or 1
    wx, wy = fi[0] - el[0], fi[1] - el[1]; m = math.hypot(wx, wy) or 1
    wrist = (fi[0] - wx / m * 30, fi[1] - wy / m * 30)
    skin = union([capsule(sh, 38, el, 34), capsule(el, 34, wrist, 26)], p['skin'])
    ang, ln = math.degrees(math.atan2(uy, ux)), min(104, n * .72)
    sleeve = g(path(f'M-14 -54 L{ln:.0f} -43 Q{ln + 9:.0f} 0 {ln:.0f} 43 L-14 54 Q-44 0 -14 -54Z', p['shirt'])
               + stroke(f'M{ln - 9:.0f} -41 Q{ln:.0f} 0 {ln - 9:.0f} 41', p['shirt_sh'], 9), f'translate({sh[0]:.1f} {sh[1]:.1f}) rotate({ang:.1f})')
    fist_ = rect(-46, -41, 92, 82, p['skin'], 30) + stroke('M-20 -22 q10 14 0 30 M6 -24 q10 14 0 30', p['sh'], 7)
    return skin + sleeve + g(fist_, f'translate({fi[0]:.1f} {fi[1]:.1f}) scale({fx:.3f} {fy:.3f})')


def sparks(cx, cy):
    o = []
    for sd in (-1, 1):
        for ang in (-38, -8, 22):
            a = math.radians(ang)
            o.append(stroke(f'M{cx + sd * 205 * math.cos(a):.0f} {cy - 20 + 205 * math.sin(a):.0f} L{cx + sd * 273 * math.cos(a):.0f} {cy - 20 + 273 * math.sin(a):.0f}', '#FFE27A', 15))
    return N('spark', ''.join(o))


save('mas-worried', 'Mas, worried, holding his thesis', lambda: mas_hot(pose(look=(14, -2), pr=16, curve=-.3, eh=118), 'curly', 0))
save('mas-all-red', 'Mas, all red, hair pressed flat', lambda: mas_hot(pose(look=(0, -30), pr=12, brow=BROW['sad'], curve=-.3, eh=112, mo=.45), 'flat', .8))
save('mas-tired', 'Mas, tired', lambda: mas_shade(pose(look=(30, 26), brow=BROW['sad'], curve=-.25, lid=.3), 'flat', cy=1000, sh_y=1265))
save('mas-angry-fist', 'Mas, angry, fist up to knock', lambda: mas_shade(pose(look=(-14, 34), pr=18, brow=BROW['fight'], curve=-.08, eh=108, lid=.14), 'curly', fist_up=True))
save('mas-bright', 'Mas, bright: an idea', lambda: mas_shade(pose(look=(0, -36), pr=21, brow=BROW['high'], curve=.55, eh=130), 'flat', cy=1000, sh_y=1265) + sparks(310, 1000))
save('mas-ready-jacket', 'Mas, ready in his campus jacket', lambda: mas_shade(pose(look=(30, 2), pr=16, brow=BROW['up'], curve=.25, eh=112), 'combed', jacket=True, cy=870, sh_y=1170))
for hair, file in (('curly', 'curly'), ('flat', 'flattened'), ('combed', 'neat')):
    save('hair-' + file, f'Mas, head with {file} hair', lambda hair=hair: N('head', head(HIM, pose(curve=.2), hair=hair)))


# ---------------------------------------------------------------- Ibu
def a6(v, right):
    """one arm of hers. v = (elbow x, y, hand x, y, hand angle)"""
    return arm(HIM, (930 if right else 650, 1180), (v[0], v[1]), (v[2], v[3]), right, HER_SHIRT, '#D9CDB4', k=.74, ang=v[4])


def a6x(v, right, **kw):
    return arm(HIM, (930 if right else 650, 1180), (v[0], v[1]), (v[2], v[3]), right, HER_SHIRT, '#D9CDB4', k=.74, ang=v[4], **kw)


REST_L, REST_R = (590, 1350, 660, 1420, -90), (990, 1350, 920, 1420, -90)


def ibu(brows='calm', mouth='soft', lid=.18, look=(-20, 2), mo=0.0, left=None, right=None):
    o = her(HIM, look=look, brows=brows, mouth=mouth, lid=lid, mo=mo)
    o += left if left is not None else N('arm_left', a6x(REST_L, False, no_hand=True))
    o += right if right is not None else N('arm_right', a6x(REST_R, True, no_hand=True))
    return o


save('ibu-calm', 'Ibu, calm, arms resting', lambda: ibu())
save('ibu-teasing', 'Ibu, a small teasing smile', lambda: ibu('dry', 'smirk', .25))
save('ibu-flat', 'Ibu, not impressed', lambda: ibu('calm', 'flat', .3))
save('ibu-asking', 'Ibu, asking, brows up', lambda: ibu('mild', 'soft', .1, mo=.8))


def holds_ice():
    iy = 1130
    return (N('arm_left', a6x((580, 1330, 668, iy + 114, -135), False, no_hand=True)) + N('arm_right', a6x((1000, 1330, 912, iy + 114, -135), True, no_hand=True))
            + N('ice', palm(HIM, 672, iy + 102, .8) + palm(HIM, 908, iy + 102, .8) + ICE_IN(ice(675, iy, 230, 150)))
            + N('fingers', fingers(HIM, 672, iy + 64, -1) + fingers(HIM, 908, iy + 64, 1)))


E.DEFS.clear()
save('ibu-holds-ice', 'Ibu, holding the ice block in both hands', lambda: her(HIM, brows='calm', mouth='flat', look=(-7, 18), lid=.2) + holds_ice())
save('ibu-pick-raised', 'Ibu, ice pick raised', lambda: ibu('calm', 'flat', right=N('pick', pick(930, 1098, 40)) + N('arm_right', a6x((1040, 1240, 960, 1120, -118), True, fist_hand=True))))
save('ibu-hand-on-pole', 'Ibu, one hand on the umbrella pole', lambda: ibu('dry', 'smirk', right=N('pole', pole()) + N('arm_right', a6x((1062, 1085, 1024, 935, -172), True, no_hand=True) + pole_grip(HIM, 1024, 925))))


def holds_glass():
    x, y = 672, 1175
    return N('arm_left', a6x((588, 1345, 684, 1262, -135), False, no_hand=True)) + N('glass', palm(HIM, x + 10, y + 77, .7) + cup(x, y, h=120, w=70) + fingers(HIM, x + 6, y + 53, -1, .9))


save('ibu-holds-glass', 'Ibu, holding a glass of tea', lambda: ibu('calm', 'flat', .12, left=holds_glass()))
save('ibu-palms-up', 'Ibu, palms up: well, obviously', lambda: ibu('dry', 'smirk', .24, left=N('arm_left', a6((668, 1334, 590, 1250, 122), False)), right=N('arm_right', a6((912, 1334, 990, 1250, 122), True))))


# ---------------------------------------------------------------- things
WORDS6 = WORDS[:5] + ['PADA PEDAGANG KAKI LIMA']
save('thesis-held', 'the thesis, held in front, with the day note', lambda: N('book', book_front(0, 0)))
save('thesis-flat', 'the thesis, lying on the counter', lambda: N('book', thesis_flat()))
for d, file in (('H-3', 'h-3'), ('H-2', 'h-2'), ('H-1', 'h-1'), ('HARI H', 'hari-h')):
    save('note-' + file, f'day note {d}', lambda d=d: N('note', note(0, 0, d, big=46 if d == 'HARI H' else 56)))
save('board-blank', 'a blank title board', lambda: N('board', mboard(0, 410, 0, 62, '', size=1)))
save('board-title', 'a title board with a word', lambda: N('board', mboard(0, 640, 0, 70, 'ANALISIS', size=59)))
save('board-gold', 'a gold board: a word that is his own', lambda: N('board', mboard(0, 270, 0, 60, 'KENAPA', fill=GOLD, ink='#3A1424', size=54)))


def stack(gold=False):
    o, y = [], 0
    hs = (69, 48, 41, 41, 46, 38)
    rows = [(f'board_{i + 1}', WORDS6[i], hs[i], None) for i in range(6)]
    if gold:
        rows = [('gold_1', 'KENAPA', 60, 270), ('gold_2', 'LAKU', 60, 190), ('gold_3', 'ES', 60, 120), rows[5]]
    for name, word, h, w in rows:
        if w:
            o.append(N(name, mboard(205 - w / 2, 205 + w / 2, y, y + h, word, fill=GOLD, ink='#3A1424', size=54)))
        else:
            o.append(N(name, mboard(0, 410, y, y + h, word, size=min(48, h * .92))))
        y += h
    return ''.join(o)


save('stack', 'the whole title, stacked', stack)
save('stack-gold', 'what is left: his own three words', lambda: stack(True))
save('board-broken', 'a board broken in two, the halves falling', lambda: N('halves', split_board(0, 410, 0, 60, 'ANALISIS', .12, 48)))
save('ice-block', 'the ice block', lambda: N('ice', ICE_IN(ice(0, 0, 230, 150))))
save('ice-cubes', 'what is left after half, and half again, and one small cube', lambda: N('cube_1', ICE_IN(ice(0, 0, 105, 150, False, False))) + N('cube_2', ICE_IN(ice(130, 82, 105, 68, False, False))) + N('cube_3', ICE_IN(ice(260, 100, 52, 50, False, False))))
save('ice-pick', 'the ice pick', lambda: N('pick', pick(0, 0, 0)))
save('glass-empty', 'an empty glass', lambda: N('glass', cup(0, 0, tea=False)))
save('glass-tea', 'a glass of tea', lambda: N('glass', cup(0, 0)))
save('glass-ice', 'a glass of tea with a cube, cold', lambda: N('glass', cup(0, 0, ice=True)) + N('cold', cold(5, -18)))
save('glass-stack', 'glasses stacked', lambda: N('glasses', cups_stack(4)))
save('tray', 'the blue plastic tray under the ice', lambda: N('tray', baskom()))
save('syrup-bottle', 'the syrup bottle', lambda: N('bottle', sirup()))


def speech(lines, size, bases):
    w, h = 460, 230
    tail = f'M300 {h - 4} L335 {h + 60} L376 {h - 4}Z'
    o = f'<g transform="translate(8 11)" opacity=".12">{rect(0, 0, w, h, "#4A2B1B", 58)}{path(tail, "#4A2B1B")}</g>' + rect(0, 0, w, h, '#FAF3E3', 58) + path(tail, '#FAF3E3')
    for s, y in zip(lines, bases):
        o += f'<text x="{w / 2}" y="{y}" font-family="{FONT_TALK}" font-size="{size}" text-anchor="middle" fill="#2B1D19" data-maxw="{w - 44}" data-g="s">{s}</text>'
    return N('bubble', o)


save('bubble-blank', 'an empty speech bubble', lambda: speech([], 58, []))
save('bubble-talk', 'a speech bubble with a line', lambda: speech(['Bahasa', 'gampangnya', 'apa, Mas?'], 58, [71, 137, 203]))
print(len([f for f in os.listdir(OUT) if f.endswith('.svg')]), 'sprites')
