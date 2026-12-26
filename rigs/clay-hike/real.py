"""The bridge between the plain numbers and Blender: the hiker's parts as meshes, shared helpers, the set library in lib/."""
import math, os, random, sys, importlib.util
import bpy, bmesh
import numpy as np
from mathutils import Vector as V, Matrix, Quaternion, noise

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.dont_write_bytecode = True
import timeline as T
import hiker as K
import hands as HANDS
import mud as MD

H = T.H


def _load(name):
    p = os.path.join(HERE, 'lib', name + '.py')
    spec = importlib.util.spec_from_file_location(name + '_lib', p); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m


D = _load('draw')
C, M, S, TS = D.C, D.M, D.S, D.T
MOV, EXTRA, W = [], [], {}
GONE = (.0001, .0001, .0001)


def height(x, y):
    r = -y
    if r > 0: h = H.land(x, r)
    else:
        h = 0.0
        d = math.hypot((x - 1.0) / 15.0, (y - 14.75) / 11.6) + .05 * noise.noise((x * .3, y * .3, 4))
        h -= .6 * S.smooth01((1.08 - d) / .12)
    return h + .010 * noise.noise((x * .8, y * .8, .3))


D.height = height


def moving(o):
    if o.rotation_mode != 'QUATERNION':
        q = o.rotation_euler.to_quaternion(); o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = q
    MOV.append(o); return o


def quat(R): return Matrix(R).to_quaternion()


# ------------------------------------------------------------------ the hiker in his colours
COL = dict(jacket=('jacket', 'D9452E', .85), belt=('belt', '3A2418', .6), trousers=('trousers', '2F3C58', .85), boot=('boot', '6B452C', .85), skin=('skin', 'E5A578', .75),
           hat=('hat', 'E9B93C', .85), hair=('hair', '3B2417', .8), bag=('bag', '22807A', .85), steel=('steel', 'B9C0C8', .14), strap=('strap', '1D2226', .8), roll=('roll', 'C9CDBF', .9),
           flap=('flap', '1B625E', .85), band=('band', 'F1F2F0', .8), sole=('sole', '4A2F1F', .9))
MELT = {'head': .010, 'upper': .009, 'bootL': .009, 'bootR': .009, 'handL': .007, 'handR': .007, 'tuft': .005, 'moustache': .0035}


def hmat(n):
    if n == 'steel': return S.mat('steel', 'B9C0C8', .14, 1.0, clay=False)
    if n == 'buckle': return S.mat('buckle', 'C9CCD2', .16, 1.0, clay=False)
    if n == 'eye': return S.mat('eye', '17110E', .25, clay=False)
    if n == 'tooth': return S.mat('tooth', 'F4EFE4', .5, clay=False)
    if n == 'mouth': return S.mat('mouth', '5A1F1C', .8, clay=False)
    if n == 'zip': return S.mat('zipline', '8A6B45', .5, clay=False)
    name, hexc, rough = COL[n]
    return S.mat(name, hexc, rough)


def _mesh(name, groups, melt=None, root=None):
    """groups: material name -> (verts, faces). One object each under one empty."""
    if root is None:
        root = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(root); root.rotation_mode = 'QUATERNION'
    for g, (v, f) in groups.items():
        o = S.obj(f'{name}_{g}', v, f, hmat(g), parent=root)
        if melt and g in melt[1]:
            mod = o.modifiers.new('melt', 'REMESH'); mod.mode = 'VOXEL'; mod.voxel_size = melt[0]; mod.use_smooth_shade = True
            sm = o.modifiers.new('s', 'SMOOTH'); sm.iterations = 1; sm.factor = .6
            me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); o.modifiers.clear(); o.data = me
    return root


def _geo(groups, g, q):
    import shapes as G
    v, f = groups.setdefault(g, ([], []))
    if q[0] == 'c': G._capsule(v, f, *q[1:])
    elif q[0] == 'b': G._ball(v, f, *q[1:])
    elif q[0] == 'x': G._box(v, f, *q[1:])
    elif q[0] == 'r': G._rings(v, f, q[2])
    elif q[0] == 't': G._torus(v, f, q[1], q[2], q[3], *q[4:])
    elif q[0] == 'l':
        G._rings(v, f, [(z, max(r, .002), max(r, .002)) for r, z in q[1]])
        G._rings(v, f, [(.085, .004, .004), (.05, .34, .34)])


def part_groups(name, grey, pieces):
    groups = {}; straps = {}
    for q in pieces:
        g = grey
        if q[0] == 's': _geo(straps, 'strap', q[1]); continue
        if q[0] == 'h': g, q = 'hair', q[1]
        elif q[0] == 'o': g, q = 'roll', q[1]
        if name == 'bag' and q[0] == 'x' and q[1][1] < .16: g = 'flap' if q[1][0] > .15 else 'buckle'
        if name == 'bag' and q[0] == 'x' and q[1] == (.45, .27, .15): g = 'flap'
        if name.startswith('boot') and q[0] == 'x': g = 'sole'
        if name == 'hips' and q[0] == 'r' and q[1] == 'seat': g = 'trousers'
        if name == 'hips' and q[0] == 'x': g = 'buckle'
        _geo(groups, g, q)
    return groups, straps


def extras(name):
    """What the approved hiker has on top of the plain shapes: collar, zip, hat band, glints, mouths."""
    groups = {}
    if name == 'upper':
        v, f = groups.setdefault('jacket', ([], []))
        for sx in (-1, 1):
            n = len(v); v += [(sx * .015, .200, .47), (sx * .150, .170, .462), (sx * .085, .235, .375)]; f.append((n, n + 1, n + 2) if sx > 0 else (n, n + 2, n + 1))
        for a, b in (((0, .197, .0), (0, .196, .12)), ((0, .196, .12), (0, .214, .25)), ((0, .214, .25), (0, .222, .36))):
            _geo(groups, 'zip', ('c', a, b, .009, .009))
        _geo(groups, 'buckle', ('x', (.022, .012, .045), (0, .232, .335), .004))
    if name == 'hat': _geo(groups, 'band', ('t', (0, 0, .135), .232, .022))
    if name == 'eyes':
        for s in (-1, 1): _geo(groups, 'tooth', ('b', K._head_on(s * .078 - .011, .042, .024), .0085, (1, .6, 1)))
    if name == 'mouth_o': _geo(groups, 'mouth', ('b', K._head_on(0, -.125, -.004), .030, (1.05, .55, 1.15)))
    return groups


def hiker_parts():
    W['part'] = {}; straps = None
    for n, (grey, pieces) in list(K.PARTS.items()) + [('eyes', ('hair', K.EYES))] + [('mouth_' + m, ('hair', p)) for m, p in K.MOUTHS.items()]:
        groups, st = part_groups(n, grey, pieces)
        if n == 'eyes': groups = {'eye': groups['hair']}
        if n == 'mouth_o': groups = {}
        elif n.startswith('mouth_'): groups = {'mouth': groups['hair']}
        for g, (v, f) in extras(n).items():
            gv, gf = groups.setdefault(g, ([], [])); k = len(gv); gv += v; gf += [tuple(i + k for i in q) for q in f]
        if n.startswith('hand'): continue
        root = _mesh(n, groups, (MELT[n], {'skin'} if n == 'head' else {'jacket', 'skin', 'hair', 'boot'}) if n in MELT else None)
        W['part'][n] = moving(root)
        if st: straps = _mesh('straps', st)
    W['straps'] = moving(straps)
    mug = bpy.data.objects.new('mugroot', None); bpy.context.scene.collection.objects.link(mug); mug.rotation_mode = 'QUATERNION'
    steel = hmat('steel'); r_, h_ = .09, .155                         # a mug with a loop big enough for four fingers
    S.lathe('mugbody', [(0, -h_ / 2), (r_ * .88, -h_ / 2), (r_, -h_ / 2 + .016), (r_, h_ / 2 - .004), (r_ + .007, h_ / 2 + .004), (r_ - .005, h_ / 2 + .011), (r_ - .013, h_ / 2 - .002), (r_ - .017, -h_ / 2 + .03), (0, -h_ / 2 + .03)], steel, 40, mug)
    S.lathe('tea', [(0, h_ / 2 - .02), (r_ - .014, h_ / 2 - .02)], S.mat('tea', '6B3A16', .2, clay=False), 40, mug)
    S.torus('mughandle', .056, .013, steel, mug, (r_ + .026, 0, -.002), (math.pi / 2, 0, 0))
    W['mug'] = moving(mug)
    W['hands'] = {}
    for name, pieces in HANDS.MESHES.items():                        # one fixed mesh per grip
        g = {}
        for q in pieces: _geo(g, 'skin', q)
        W['hands'][name] = moving(_mesh('hand_' + name, g, (.0046, {'skin'})))
