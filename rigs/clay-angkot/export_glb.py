"""Make the GLB files of models/angkot/ from the code.
  blender -b --factory-startup --python-exit-code 1 -P export_glb.py -- OUTDIR
Figures stand in a neutral pose as named parts in a tree, each with its origin at the joint. Skins are thinned.
Clay dents are left out (glTF cannot carry them) and colours are flat; only the batik is baked into small pictures."""
import math, os, sys
import bmesh, bpy
from mathutils import Matrix, Vector as V

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import kit as K
import heads as H
import people as P
import rooster as RO
import angkot as A
import letters as LT
import timeline as T

OUT = os.path.abspath(sys.argv[sys.argv.index('--') + 1])
CLEAN = {}
HIP_Z, TORSO = .75, .55


def fresh():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    K.MATS.clear(); LT.FONTS.clear(); LT.MESH.clear(); CLEAN.clear()


def update(): bpy.context.view_layer.update()


def tree(o): return [o] + list(o.children_recursive)


def clean(m):
    """colour, roughness, metal and glow only."""
    if m is None or m.name.startswith(('c_', 'baked_')): return m
    if m.name not in CLEAN:
        c = bpy.data.materials.new('c_' + m.name); c.use_nodes = True; b = c.node_tree.nodes['Principled BSDF']
        p = m.node_tree.nodes['Principled BSDF']
        for k in ('Base Color', 'Roughness', 'Metallic', 'Emission Color', 'Emission Strength'):
            b.inputs[k].default_value = p.inputs[k].default_value
        CLEAN[m.name] = c
    return CLEAN[m.name]


def freeze(o, target):
    """modifiers applied, thinned to about `target` faces."""
    n = len(o.data.polygons)
    if n > target:
        d = o.modifiers.new('thin', 'DECIMATE'); d.ratio = target / n
    update(); dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
    o.modifiers.clear(); o.data = me


def empty(name, at, parent=None):
    e = K.empty(name); e.location = at; update()
    if parent: hang(e, parent)
    return e


def hang(o, parent):
    """make o a child without moving it."""
    update(); m = o.matrix_world.copy(); o.parent = parent; o.matrix_parent_inverse = Matrix.Identity(4)
    o.matrix_basis = parent.matrix_world.inverted() @ m; update()


def place(o, m, joint, name, parent):
    """lay mesh o with matrix m, then move that into its points, so the node sits at the joint with no turn or stretch."""
    o.parent = None
    o.data.transform(Matrix.Translation(-V(joint)) @ m)
    if m.determinant() < 0: o.data.flip_normals()
    o.matrix_world = Matrix.Translation(joint); o.name = name
    if parent: hang(o, parent)
    return o


def export(name, root, target=2500, targets=None):
    update()
    objs = tree(root)
    for o in objs:
        o.hide_render = o.hide_viewport = False
        if o.type != 'MESH': continue
        freeze(o, (targets or {}).get(o.name.split('.')[0], target))
        mats = [clean(m) for m in o.data.materials]
        o.data.materials.clear()
        for m in mats: o.data.materials.append(m)
    bpy.ops.object.select_all(action='DESELECT')
    for o in bpy.context.view_layer.objects: o.select_set(o in set(objs))
    path = f'{OUT}/{name}.glb'
    bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', use_selection=True, export_apply=False, export_animations=False,
                              export_yup=True, export_cameras=False, export_lights=False)
    print('@@ saved', name, f'{os.path.getsize(path) / 1e6:.2f} MB', 'objects', len(objs), flush=True)


def bake(o, size):
    """the batik pattern into a small picture of its own."""
    freeze(o, 3000)
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=.01)
    bpy.ops.object.mode_set(mode='OBJECT')
    m = o.data.materials[0].copy(); o.data.materials[0] = m
    img = bpy.data.images.new('batik_' + o.name, size, size)
    n = m.node_tree.nodes.new('ShaderNodeTexImage'); n.image = img; m.node_tree.nodes.active = n
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 1
    bpy.ops.object.bake(type='DIFFUSE', pass_filter={'COLOR'}, margin=8)
    img.pack()
    c = bpy.data.materials.new('baked_' + o.name); c.use_nodes = True; b = c.node_tree.nodes['Principled BSDF']
    b.inputs['Roughness'].default_value = .85
    t = c.node_tree.nodes.new('ShaderNodeTexImage'); t.image = img
    c.node_tree.links.new(t.outputs[0], b.inputs['Base Color'])
    o.data.materials[0] = c


# ------------------------------------------------------------------ people, standing
def person(who, name):
    fresh()
    s = P.Person(who)
    if who == 'BAPAK':
        mix = s.shirt.node_tree.nodes[s.shirt['mix']]
        for i, hexc in zip((6, 7), T.BATIK[0]): mix.inputs[i].default_value = (*K.lin(hexc), 1)
        for o in [s.torso, s.yoke, s.collar] + [o for a in s.arm.values() for o in a[:3]]:
            bake(o, 512 if o is s.torso else 256)

    root = K.empty(name)
    hip = V((0, 0, HIP_Z)); neck = hip + V((0, 0, TORSO))
    x, y, z = V((-1, 0, 0)), V((0, -1, 0)), V((0, 0, 1))              # his own right, forward, up
    hips = empty('hips', hip, root); upper = empty('upper', hip, hips)
    place(s.torso, K.basis(x, y, z * TORSO, hip), hip, 'torso', upper)
    yc = neck - z * .085
    place(s.yoke, K.basis(x, y, z, yc), yc, 'yoke', upper)
    place(s.collar, K.basis(x, y, z, neck - z * .045), neck - z * .045, 'collar', upper)

    neck_joint = empty('head', neck, upper)
    state = dict(day=0, mouth='smile', eye=(0, 0), brow=(.008, .002), blink=False, cap_tip=0)
    centre = neck + V((0, -.012, .20))
    s.head.set(state, Matrix.Translation(centre) @ Matrix.Rotation(math.pi, 4, 'Z'))
    update()
    for name_, o in s.head.mouths.items():
        if name_ != state['mouth']:
            for c in tree(o)[::-1]: bpy.data.objects.remove(c)
    if who == 'MAS':
        for c in tree(s.head.flat)[::-1]: bpy.data.objects.remove(c)
    hang(s.head.root, neck_joint)

    for side, sx in (('R', 1), ('L', -1)):
        out = x * sx
        u, f, cuff, hands = s.arm[side]
        sh = yc + out * .212
        d = (-z + out * .13).normalized(); elbow = sh + d * P.UP
        d2 = (-z + out * .05 + y * .12).normalized(); wrist = elbow + d2 * P.FORE
        place(u, P.rot(sh, elbow), sh, 'uarm' + side, upper)
        place(f, P.rot(elbow, wrist), elbow, 'farm' + side, u)
        place(cuff, P.rot(elbow, wrist), elbow, 'cuff' + side, f)
        back = (out - d2 * out.dot(d2)).normalized()
        xa = d2.cross(back)
        if side == 'R': xa = -xa
        place(hands['relax'], K.basis(xa, d2, back, wrist - d2 * .004) @ Matrix.Scale(1.12, 4), wrist, 'hand' + side, f)
        for k, o in hands.items():
            if k != 'relax': bpy.data.objects.remove(o)

    for (sx, th, shin), side in zip(s.legs, ('R', 'L')):
        a = hip + x * (sx * .09); knee = a - z * .30; foot = knee - z * .40
        side = 'R' if sx > 0 else 'L'
        place(th, P.rot(a, knee), a, 'thigh' + side, hips)
        place(shin, P.rot(knee, foot), knee, 'shin' + side, th)
    if s.pack:
        for o in s.straps: bpy.data.objects.remove(o)
        for c in tree(s.pack)[::-1]: bpy.data.objects.remove(c)
    export(name, root, 1400, {'skull': 4500, 'mop': 3500, 'torso': 3000, 'sidehair': 1800, 'peci': 1500, 'glasses': 900})


def combed_hair():
    fresh(); h = H.Head('MAS')
    root = K.empty('student-hair-combed'); h.flat.rotation_euler = (0, 0, math.pi); hang(h.flat, root)
    export('student-hair-combed', root, 4500)


def open_palm():
    fresh()
    skin = K.mat(H.SPEC['BAPAK']['skin'], .7, None)
    root = K.empty('open-palm')
    o = P.hand_mesh('palm', skin)
    place(o, Matrix.Rotation(math.pi, 4, 'Y') @ Matrix.Scale(1.12, 4), (0, 0, 0), 'hand', root)
    export('open-palm', root, 5000)


# ------------------------------------------------------------------ rooster and bag
def scale_tree(o, k):
    for c in o.children:
        c.location *= k
        if c.type == 'MESH': c.data.transform(Matrix.Scale(k, 4))
        scale_tree(c, k)


def rooster():
    fresh(); r = RO.Rooster()
    for c in r.neck.children:
        if c.name == 'neck': c.name = 'neck_skin'
    root = K.empty('rooster')
    r.neck.name, r.head.name, r.tail.name = 'neck', 'head', 'tail'
    r.neck.parent = root
    r.head.parent = r.neck; r.head.location = (0, 0, RO.NECK)
    r.tail.parent = root; r.tail.location = V((.075, .045, -.015)) / RO.SC
    r.up.name, r.lo.name = 'beak_upper', 'beak_lower'
    for i, lid in enumerate(r.lids):
        lid.rotation_euler = (0, math.radians(-5), 0); lid.name = 'lid%d' % i; lid.parent.name = 'eye%d' % i
    for c in tree(r.bag)[::-1]: bpy.data.objects.remove(c)
    scale_tree(root, RO.SC)
    export('rooster', root, 900, {'ahead': 2500, 'comb': 1500, 'neck': 1200})


def bag():
    fresh(); r = RO.Rooster()
    for o in r.parts:
        for c in tree(o)[::-1]: bpy.data.objects.remove(c)
    root = K.empty('striped-bag'); r.bag.location = (0, 0, .1075); r.bag.name = 'bag'; r.bag.parent = root
    export('striped-bag', root, 1200)


def backpack():
    fresh(); s = P.Person('MAS')
    root = K.empty('backpack'); s.pack.location = (0, 0, .16); s.pack.name = 'pack'; s.pack.parent = root
    for o in s.straps: bpy.data.objects.remove(o)
    strap = K.mat('B07C16', .8, None)
    for sx, name in ((-1, 'strapL'), (1, 'strapR')):              # they hang on the back side, +y
        g = K.G(); pts = [V((sx * .08, .07, .155)), V((sx * .10, .125, .07)), V((sx * .12, .125, -.06)), V((sx * .14, .07, -.13))]
        for a, b in zip(pts, pts[1:]): g.cap(a, b, .015, seg=12, k=4)
        g.obj(name, strap, s.pack)
    export('backpack', root, 1500)


# ------------------------------------------------------------------ the cabin and its pieces
def join(objs, name, parent):
    """one mesh from several, to keep the node count small."""
    for o in objs: freeze(o, 500 if o.name.startswith(('pipe', 'sill', 'frame', 'rail', 'arm')) else 1500)
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    if len(objs) > 1: bpy.ops.object.join()
    objs[0].name = name; hang(objs[0], parent)
    return objs[0]


def middle(o):
    return sum((v.co for v in o.data.vertices), V()) / len(o.data.vertices)


def seat():
    fresh(); c = A.Cabin()
    for o in c.root.children: o.name = 'cabin_' + o.name                 # frees the plain names for this file
    cy = T.CUSHION_Y[0]
    mine = [o for o in c.root.children if o.type == 'MESH' and o.name.split('.')[0] in ('cabin_backc', 'cabin_seatc', 'cabin_pipe')
            and middle(o).x > 0 and abs(middle(o).y - cy) < .23]
    root = empty('seat', (.525, cy, 0))
    base = K.G().box((.55, cy, .18), (.34, .43, .36)).obj('base', K.mat(A.DARKT, .7, None), None, smooth=False, bevel=.02)
    plank = K.G().box((.525, cy, .385), (.40, .43, .06)).obj('plank', K.mat(A.CUSH, .6, None), None, smooth=False, bevel=.022)
    for o in (base, plank): hang(o, root)
    for kind in ('backc', 'seatc', 'pipe'):
        join([o for o in mine if o.name.split('.')[0] == 'cabin_' + kind], 'piping' if kind == 'pipe' else kind, root)
    root.location = (0, 0, 0)
    export('seat', root, 3000)


def ring():
    fresh(); c = A.Cabin()
    e = c.rings[0]; root = K.empty('hand-strap-ring')
    e.parent = root; e.location = (0, 0, .165); e.name = 'swing'
    export('hand-strap-ring', root, 1500)


def cabin():
    fresh(); c = A.Cabin()
    LT.label('DOA IBU', .034, '17625F', c.root, (0, A.WALL_BACK - .022, 1.578), cond=True).name = 'plate'
    root = K.empty('angkot-cabin')
    arms = [o for o in c.root.children if o.name.startswith('arm')]
    rings = list(c.rings)
    static = [o for o in c.root.children if o.type == 'MESH']
    groups = {}
    for o in static: groups.setdefault(o.data.materials[0].name, []).append(o)
    for i, objs in enumerate(groups.values()):
        first = objs[0].name.split('.')[0]
        join(objs, first if len(first) > 2 else 'part%d' % i, root)
    for i, e in enumerate(rings):
        e.name = 'ring%d' % (i + 1); hang(e, root)
    c.front.name = 'driver-side'
    front = K.empty('front'); hang(front, root)
    for i, o in enumerate(list(c.front.children) + list(c.pass_seat.children)): hang(o, front)
    export('angkot-cabin', root, 700)


def sign():
    fresh()
    root = K.empty('road-sign')
    K.G().box((0, 0, 2.18), (1.35, .05, .55)).obj('panel', K.mat('2456A6', .5, None), root, smooth=False, bevel=.02)
    post = K.mat('C9CCD2', .3, None, metal=.6)
    for i, px in enumerate((-.37, .51)):
        K.G().cap((px, .03, 0), (px, .03, 1.93), .028, seg=10, k=3).obj('post%d' % i, post, root)
    export('road-sign', root)


def street_tree():
    fresh()
    root = K.empty('tree')
    K.G().cap((0, 0, 0), (0, 0, 1.35), .09, .07, 10, 3).obj('trunk', K.mat('6B4A2F', .9, None), root)
    K.G().ball((0, 0, 1.90), .55, (1, 1, 1.05), 14, 9).ball((.25, .30, 1.60), .36, seg=12, ring=8).obj(
        'leaves', K.mat('5E8F4E', .9, None), root, smooth=False)
    export('tree', root)


def house():
    fresh()
    root = K.empty('house'); w, h = 4.2, 2.4
    for name, c, size, col in (('walls', (0, 0, h / 2), (2.6, w - .3, h), 'E7B58C'), ('roof', (-.15, 0, h + .05), (3.0, w - .15, .22), 'B5573A'),
                               ('door', (-1.31, 0, .55), (.05, w * .45, 1.1), '5A4A3F')):
        K.G().box(c, size).obj(name, K.mat(col, .9, None), root, smooth=False)
    export('house', root)


os.makedirs(OUT, exist_ok=True)
JOBS = {'student': lambda: person('MAS', 'student'), 'old-man': lambda: person('BAPAK', 'old-man'), 'driver': lambda: person('SOPIR', 'driver'),
        'student-hair-combed': combed_hair, 'open-palm': open_palm, 'rooster': rooster, 'striped-bag': bag, 'backpack': backpack,
        'seat': seat, 'hand-strap-ring': ring, 'angkot-cabin': cabin, 'road-sign': sign, 'tree': street_tree, 'house': house}
for name in (os.environ.get('ONLY', '').split(',') if os.environ.get('ONLY') else JOBS):
    JOBS[name]()
