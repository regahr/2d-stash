"""Blender helpers: clay materials, shapes from plain maths, melting into one skin, placing."""
import bpy, math, sys
from mathutils import Vector as V, Matrix
sys.dont_write_bytecode = True

MATS = {}
GONE = Matrix.Scale(.0001, 4)


def lin(hexc):
    f = lambda c: c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4
    return tuple(f(int(hexc[i:i + 2], 16) / 255) for i in (0, 2, 4))


def mat(hexc, rough=.75, bump=(.0022, 30), metal=0., sss=0., name=None, emit=0.):
    """One material per (colour, roughness, dents). bump = (depth, noise scale) is the pressed-clay look."""
    key = name or (hexc, rough, bump, metal, sss, emit)
    if key in MATS: return MATS[key]
    m = bpy.data.materials.new(str(key)); m.use_nodes = True
    N, L = m.node_tree.nodes, m.node_tree.links.new
    b = N['Principled BSDF']
    b.inputs['Base Color'].default_value = (*lin(hexc), 1)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    if sss:
        b.inputs['Subsurface Weight'].default_value = 1.0
        b.inputs['Subsurface Scale'].default_value = sss * .08
    if emit:
        b.inputs['Emission Color'].default_value = (*lin(hexc), 1)
        b.inputs['Emission Strength'].default_value = emit
    if bump:
        depth, scale = bump
        tc = N.new('ShaderNodeTexCoord'); h = None
        for sc, st, ds in ((scale, .55, depth * 3), (scale * 6, .3, depth)):
            n = N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = sc; n.inputs['Detail'].default_value = 3
            L(tc.outputs['Object'], n.inputs['Vector'])
            u = N.new('ShaderNodeBump'); u.inputs['Strength'].default_value = st; u.inputs['Distance'].default_value = ds
            L(n.outputs[0], u.inputs['Height'])
            if h: L(h.outputs[0], u.inputs['Normal'])
            h = u
        L(h.outputs[0], b.inputs['Normal'])
    MATS[key] = m
    return m


def colour(m, hexc):
    m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (*lin(hexc), 1)


def link(o, parent=None):
    bpy.context.scene.collection.objects.link(o)
    if parent: o.parent = parent
    return o


def empty(name, parent=None): return link(bpy.data.objects.new(name, None), parent)


class G:
    """A bag of verts and faces that becomes one object."""
    def __init__(s): s.v, s.f = [], []

    def rings(s, rows, seg=20, cap=True):
        n = len(s.v)
        for row in rows: s.v += [tuple(p) for p in row]
        for j in range(len(rows) - 1):
            for i in range(seg):
                a, b = n + j * seg + i, n + j * seg + (i + 1) % seg
                s.f.append((a, b, b + seg, a + seg))
        if cap:
            s.f.append(tuple(n + i for i in reversed(range(seg))))
            s.f.append(tuple(n + (len(rows) - 1) * seg + i for i in range(seg)))
        return s

    def cap(s, a, b, r0, r1=None, seg=20, k=6):
        a, b = V(a), V(b); r1 = r0 if r1 is None else r1
        ax = (b - a).normalized(); u = ax.orthogonal().normalized(); w = ax.cross(u); L = (b - a).length
        pr = [(-r0 * math.cos(math.pi / 2 * i / k), r0 * math.sin(math.pi / 2 * i / k)) for i in range(k + 1)]
        pr += [(L + r1 * math.sin(math.pi / 2 * i / k), r1 * math.cos(math.pi / 2 * i / k)) for i in range(k + 1)]
        ang = [2 * math.pi * i / seg for i in range(seg)]
        return s.rings([[a + ax * z + (u * math.cos(t) + w * math.sin(t)) * max(r, 1e-4) for t in ang] for z, r in pr], seg)

    def ball(s, c, r, sc=(1, 1, 1), seg=28, ring=16):
        c = V(c); ang = [2 * math.pi * i / seg for i in range(seg)]
        rows = []
        for j in range(ring + 1):
            p = math.pi * (j / ring) - math.pi / 2; q = max(math.cos(p), 1e-3)
            rows.append([c + V((r * sc[0] * q * math.cos(t), r * sc[1] * q * math.sin(t), r * sc[2] * math.sin(p))) for t in ang])
        return s.rings(rows, seg)

    def lathe(s, prof, seg=32, at=(0, 0, 0)):
        """prof: (z, rx, ry) rings."""
        at = V(at); ang = [2 * math.pi * i / seg for i in range(seg)]
        return s.rings([[at + V((rx * math.cos(t), ry * math.sin(t), z)) for t in ang] for z, rx, ry in prof], seg)

    def box(s, c, size):
        c = V(c); h = V(size) / 2; n = len(s.v)
        for i in (-1, 1):
            for j in (-1, 1):
                for k in (-1, 1): s.v.append(tuple(c + V((i * h.x, j * h.y, k * h.z))))
        for q in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)):
            s.f.append(tuple(n + i for i in q))
        return s

    def torus(s, c, R, r, axis='y', seg=40, sm=12):
        c = V(c); rows = []
        for i in range(seg + 1):
            a = 2 * math.pi * i / seg; row = []
            for j in range(sm):
                b = 2 * math.pi * j / sm; q = R + r * math.cos(b)
                p = (q * math.cos(a), r * math.sin(b), q * math.sin(a))       # ring in XZ (faces -y)
                if axis == 'z': p = (p[0], p[2], p[1])
                if axis == 'x': p = (p[1], p[0], p[2])
                row.append(c + V(p))
            rows.append(row)
        return s.rings(rows, sm, cap=False)

    def obj(s, name, material, parent=None, smooth=True, melt=0., soft=2, bevel=0.):
        me = bpy.data.meshes.new(name); me.from_pydata(s.v, [], s.f); me.update()
        o = link(bpy.data.objects.new(name, me), parent)
        if material: me.materials.append(material)
        if melt:
            m = o.modifiers.new('melt', 'REMESH'); m.mode = 'VOXEL'; m.voxel_size = melt; m.use_smooth_shade = True
            sm = o.modifiers.new('s', 'SMOOTH'); sm.iterations = soft; sm.factor = .6
            me2 = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
            o.modifiers.clear(); o.data = me2
        elif bevel:
            m = o.modifiers.new('b', 'BEVEL'); m.width = bevel; m.segments = 3
            for p in me.polygons: p.use_smooth = True
        if smooth and not bevel: o.data.shade_smooth()
        return o


def basis(x, y, z, p=(0, 0, 0)):
    return Matrix(((x[0], y[0], z[0], p[0]), (x[1], y[1], z[1], p[1]), (x[2], y[2], z[2], p[2]), (0, 0, 0, 1)))


def along(a, b, up=(0, 0, 1)):
    """Matrix that lays a piece built along +z (unit length) from a to b."""
    a, b = V(a), V(b); d = b - a; L = d.length; z = d / L
    y = V(up) - z * V(up).dot(z)
    if y.length < 1e-4: y = z.orthogonal()
    y.normalize(); x = y.cross(z)
    return basis(x, y, z * L, a)


def ik(a, target, l1, l2, pole):
    d = target - a; dist = d.length; u = d.normalized(); ratio = dist / (l1 + l2)
    dist = max(abs(l1 - l2) + 1e-3, min(l1 + l2 - 1e-4, dist))
    x = (l1 * l1 - l2 * l2 + dist * dist) / (2 * dist); h = math.sqrt(max(0., l1 * l1 - x * x))
    p = (pole - u * pole.dot(u)).normalized()
    return a + u * x + p * h, a + u * dist, ratio


def show(o, on):
    o.hide_render = o.hide_viewport = not on
    for c in o.children_recursive: c.hide_render = c.hide_viewport = not on
