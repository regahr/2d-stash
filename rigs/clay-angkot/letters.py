"""Clay letters: a cream face on a dark back, one mesh per letter, made once. Fonts are yours to bring (see pick)."""
import math, os, bpy
from pathlib import Path
from mathutils import Matrix, Vector as V
import kit as K
import timeline as T

HERE = Path(__file__).resolve().parent
FONTS, MESH = {}, {}


def pick(name, env):
    """the font file from the environment, else fonts/<name>, else None = Blender's built-in free font."""
    p = os.environ.get(env) or str(HERE / 'fonts' / name)
    return p if Path(p).is_file() else None


TITAN = pick('TitanOne-Regular.ttf', 'ANGKOT_FONT')                    # Titan One, SIL OFL: the film's words
COND = pick('Condensed-Bold.ttf', 'ANGKOT_FONT_COND')                  # any narrow bold face: the signs


def use(titan=None, cond=None):
    """set the fonts from code, before Words() or label() is called."""
    global TITAN, COND
    TITAN, COND = titan or TITAN, cond or COND
    MESH.clear()


def font(path):
    if path not in FONTS: FONTS[path] = bpy.data.fonts.load(path)
    return FONTS[path]


def text_mesh(body, path, depth, offset=0., bevel=0.):
    c = bpy.data.curves.new('t', 'FONT'); c.body = body; c.size = 1
    if path: c.font = font(path)
    c.align_x = 'CENTER'; c.extrude = depth; c.offset = offset; c.bevel_depth = bevel; c.bevel_resolution = 2
    o = K.link(bpy.data.objects.new('t', c))
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(o)
    me.transform(Matrix.Rotation(math.radians(90), 4, 'X'))             # stand it up, facing -y
    return me


def label(word, size, hexc, parent, at, cond=False, fit=None, emit=0.):
    me = text_mesh(word, COND if cond else TITAN, .02)
    me.materials.append(K.mat(hexc, .6, None, emit=emit))
    xs = [v.co.x for v in me.vertices]; zs = [v.co.z for v in me.vertices]
    if fit: size = fit / (max(xs) - min(xs))
    o = K.link(bpy.data.objects.new('lab', me), parent)
    o.scale = (size, size, size); o.location = (at[0], at[1], at[2] - size * (max(zs) + min(zs)) / 2)
    return o


def flat_dark():
    """the dark back gives its own colour only: lamps and shine cannot grey it."""
    if 'flatdark' not in K.MATS:
        m = K.mat('2B1D19', 1., None, name='flatdark'); b = m.node_tree.nodes['Principled BSDF']
        b.inputs['Base Color'].default_value = (0, 0, 0, 1); b.inputs['Specular IOR Level'].default_value = 0
        b.inputs['Emission Color'].default_value = (*K.lin('2B1D19'), 1); b.inputs['Emission Strength'].default_value = 1
    return K.MATS['flatdark']


def thicken(me, r, n=12):
    """the outline as n copies pushed round in the letter's own plane: solid, where a large font offset leaves holes."""
    vs = [v.co.copy() for v in me.vertices]; fs = [list(p.vertices) for p in me.polygons]
    verts, faces = [], []
    for k in range(n):
        d = V((r * math.cos(2 * math.pi * k / n), .0004 * k, r * math.sin(2 * math.pi * k / n)))
        faces += [[i + len(verts) for i in f] for f in fs]; verts += [v + d for v in vs]
    out = bpy.data.meshes.new('t'); out.from_pydata(verts, [], faces)
    return out


def glyph(c):
    if c not in MESH:
        face = text_mesh(c, TITAN, .060, -.008, .014); face.materials.append(K.mat('FFF3DC', .55, (.003, 7), emit=.3))
        back = thicken(text_mesh(c, TITAN, .030, .034, .012), .046); back.materials.append(flat_dark())
        back.transform(Matrix.Translation((0, .058, 0)))
        MESH[c] = (face, back)
    return MESH[c]


class Words:
    """a pool of letter objects, grown when needed, reused every picture."""
    def __init__(s): s.pool, s.used = {}, {}

    def _get(s, c):
        n = s.used.get(c, 0); s.used[c] = n + 1
        lst = s.pool.setdefault(c, [])
        if n == len(lst):
            face, back = glyph(c)
            o = K.link(bpy.data.objects.new('L' + c, face)); K.link(bpy.data.objects.new('B' + c, back), o)
            for x in (o, o.children[0]): x.visible_shadow = x.visible_glossy = x.visible_diffuse = False
            lst.append(o)
        return lst[n]

    def set(s, t):
        s.used = {}
        p, q, _ = T.camera(t)
        flat = (V(p) - V(q)).to_track_quat('-Y', 'Z').to_matrix().to_4x4()     # whole letters flat to the camera
        items = list(T.words3d(t))
        cr = T.crumb(t)
        if cr: items.append(('.', cr[0], cr[1] * 2.2, 0.))
        if T.HIT['leave'] <= t < T.HIT['cap'] + .5 and items:           # the big one: a little bigger still
            mid = sum(p[0] for _, p, _, _ in items) / len(items); k = 1.14
            u = min(1., (t - T.HIT['leave']) / (T.HIT['cap'] - T.HIT['leave'])); push = .060 * u
            items = [(c, (mid + (p[0] - mid) * k + push, p[1], p[2]), em * k, r) for c, p, em, r in items]
        for c, pos, em, roll in items:
            o = s._get(c); K.show(o, True)
            o.matrix_world = Matrix.Translation(pos) @ flat @ Matrix.Rotation(math.radians(roll), 4, 'Y') @ Matrix.Scale(em * T.SIZE, 4) @ Matrix.Translation((0, 0, -.30))
        for c, lst in s.pool.items():
            for o in lst[s.used.get(c, 0):]: K.show(o, False)
