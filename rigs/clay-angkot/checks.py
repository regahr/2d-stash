"""Checks without drawing. blender -b --factory-startup -P checks.py      prints one line per rule: ok or the times it fails.
Darkness of the pictures is checked by `film.py post`. Not checked here: hands through bags, the neck in the bag."""
import sys, math
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE)); sys.dont_write_bytecode = True
import bpy
from mathutils import Vector as V
import camlight as C, scene as S, people, timeline as T

sc = S.Scene(); C.setup('EEVEE', 100, 1)
scene = bpy.context.scene
NT = T.NT
fails, worst = {}, {}


def bad(rule, t, value):
    fails.setdefault(rule, []).append((round(t, 2), value))


def inside(o, roots):
    while o:
        if o.name in roots: return True
        o = o.parent
    return False


def seen(rule, t, points, roots, need):
    eye = V(T.camera(t)[0]); dg = bpy.context.evaluated_depsgraph_get(); n = 0
    for p in points:
        x, y, z = T.project(t, p)
        if z <= 0 or not (0 <= x <= 1080 and 0 <= y <= 1920): continue
        d = p - eye
        hit, _, _, _, o, _ = scene.ray_cast(dg, eye, d.normalized(), distance=d.length + .3)
        n += bool(hit and inside(o, roots))
    share = n / len(points)
    worst[rule] = min(worst.get(rule, 9), share)
    if share < need: bad(rule, t, round(share, 2))


def face(p):
    h = sc.who[p].head; m = h.root.matrix_world
    return [m @ V((x, h.surf(x, z) - .004, z)) for x in (-.085, 0, .085) for z in (-.11, -.01, .06)]


def grid(o):
    b = [V(c) for c in o.bound_box]
    lo = V((min(c.x for c in b), min(c.y for c in b), min(c.z for c in b))); hi = V((max(c.x for c in b), max(c.y for c in b), max(c.z for c in b)))
    return lo, hi


label = next(c for c in sc.street.board.children if c.name.startswith('lab'))
for i in range(0, T.N, 3):
    t = i / 30; people.REACH.clear(); sc.apply(t); bpy.context.view_layer.update()
    for who, side, r in people.REACH:
        if r > .98: bad('arm reach at most .98', t, (who, side, r))
    if t < NT(4.6): seen('MAS face seen .55', t, face('MAS'), {'head_MAS'}, .55)
    if NT(4.95) <= t < NT(14.8): seen('BAPAK face seen .60', t, face('BAPAK'), {'head_BAPAK'}, .60)
    m = sc.ayam.head.matrix_world
    if t < NT(3.1):
        seen('AYAM seen .60', t, [m @ V(p) for p in ((0, 0, 0), (.02, 0, .015), (-.02, 0, .015), (0, 0, -.02), (.03, 0, -.005))], {'ayam_head', 'ayam_neck'}, .60)
    board = sc.street.board; bm = board.matrix_world
    if t < NT(1.0): seen('board seen .70', t, [bm @ V((x, -.02, z)) for x in (-.55, 0, .55) for z in (-.2, 0, .2)], {board.name}, .70)
    if t >= NT(28.5):
        lo, hi = grid(label); lm = label.matrix_world
        seen('word KAMPUS partly seen', t, [lm @ V((lo.x + (hi.x - lo.x) * a, lo.y, lo.z + (hi.z - lo.z) * b)) for a in (.05, .17, .29, .41, .53, .65, .77, .89) for b in (.15, .5, .85)], {label.name, board.name}, .60)
    if t >= NT(25.9): seen('MAS outside seen .50', t, face('MAS'), {'head_MAS', 'body_MAS'}, .50)
    if NT(21.1) <= t < NT(22.3):
        for k, e in enumerate(sc.cabin.rings):
            em = e.matrix_world
            seen('ring %d seen on Thursday' % k, t, [em @ V((.05 * math.cos(a), 0, -.097 + .05 * math.sin(a))) for a in (0, 1.57, 3.14, 4.71)], {e.name}, .75)
    # clay letters: size while he speaks, and never over an eye or a mouth
    letters = T.words3d(t)
    boxes = []
    for c, pos, em, roll in letters:
        x, y, z = T.project(t, pos); k = T.F_PX / z
        boxes.append((x - .3 * em * k, x + .3 * em * k, y - .34 * em * k, y + .34 * em * k, z))
    if letters and 1.0 <= t < 1.2:
        xh = min(.51 * T.SIZE * em * T.F_PX / T.project(t, p)[2] for c, p, em, _ in letters if c in 'kir')
        worst['kiri x-height px'] = min(worst.get('kiri x-height px', 999), xh)
        if xh < 40: bad('kiri x-height 40 px', t, round(xh))
    marks = []
    for who in ('MAS', 'BAPAK'):
        if who == 'BAPAK' and t >= T.FRONT[0][0] - .01 and False: continue
        h = sc.who[who].head; hm = h.root.matrix_world
        if h.root.hide_render: continue
        marks += [(who + ' eye', hm @ e.location) for e in h.eyes.values()]
        mz = h.c['mz']; marks.append((who + ' mouth', hm @ V((0, h.surf(0, mz), mz))))
    comb = next((c for c in sc.ayam.head.children if c.name.startswith('comb')), None)
    if comb and not comb.hide_render:
        cm = comb.matrix_world                                                # its real outline, not a box round it
        boxes += [(x - 8, x + 8, y - 8, y + 8, z) for x, y, z in (T.project(t, cm @ v.co) for v in list(comb.data.vertices)[::6])]
    for name, p in marks:
        x, y, z = T.project(t, p)
        if any(a <= x <= b and c <= y <= d and bz < z - .03 for a, b, c, d, bz in boxes): bad('no word or comb over an eye or mouth', t, name)

# the big last word is as big as planned when it touches the cap
t = T.HIT['cap']; w = T.words3d(t)
xs = [(T.project(t, p)[0], .35 * em * T.F_PX / T.project(t, p)[2]) for c, p, em, _ in w]
mid = sum(x for x, _ in xs) / len(xs)
width = (max(x + h for x, h in xs) - min(x - h for x, h in xs))
worst['W7 width px'] = width
if width < 700: bad('W7 about 780 px wide', t, round(width))
# heads do not jump, days change in the dark, the last camera is still
prev = {}
free = [(T.HIT[k] - .1, T.HIT[k] + 1.0) for k in ('brake1', 'brake2')] + [(d - .2, d + .4) for d in T.DARK]
for i in range(T.N):
    t = i / 30; skip = any(a <= t <= b for a, b in free) or abs(t - T.T_OUT) < .05
    for who, st in (('MAS', T.mas(t)), ('BAPAK', T.bapak(t))):
        x, y, _ = T.project(t, st['head'])
        if who in prev and not skip and st.get('visible', True) and prev[who][2]:
            d = math.hypot(x - prev[who][0], y - prev[who][1])
            if d > 60: bad('no head jump over 60 px a picture', t, (who, round(d)))
        prev[who] = (x, y, st.get('visible', True))
for d in T.DARK:
    if T.light(d) > .35: bad('days change in the dark', d, T.light(d))
still = {T.camera(i / 30) for i in range(int(NT(25.75) * 30) + 1, T.N)}
if len(still) > 1: bad('camera still from the last move on', NT(25.75), len(still))

print('@@ worst', {k: round(v, 2) for k, v in worst.items()})
for rule, f in fails.items(): print('@@ FAIL', rule, '|', len(f), 'times |', f[0], '...', f[-1])
print('@@ done,', len(fails), 'rules fail')
