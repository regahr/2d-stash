"""The small clay library everything uses: materials, soft blobs, lathes, lamps, sky, trees."""
import bpy, bmesh, sys, os, math, random, time
import numpy as np
from mathutils import Vector, Matrix, noise

ON = None          # the one word that is switched on in this picture (or None)
MODE_ID = None     # which word's pair we are drawing (decides the camera and set)


def on(w):
    return ON == w


def lin(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c)


def smooth01(t):
    t = min(1, max(0, t))
    return t * t * (3 - 2 * t)


# ------------------------------------------------------------------ materials
MATS = {}
CLAY = []          # materials that take finger dents


def mat(name, hexcol, rough=.85, metal=0.0, spec=.3, clay=True):
    if name in MATS: return MATS[name]
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*lin(hexcol), 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    b.inputs["Specular IOR Level"].default_value = spec
    MATS[name] = m
    if clay: CLAY.append(m)
    return m


# ------------------------------------------------------------------ mesh helpers
def obj(name, verts, faces, m=None, smooth=True, parent=None, loc=None):
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces); me.update()
    if m: me.materials.append(m)
    if smooth: me.shade_smooth()
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    if parent: o.parent = parent
    if loc: o.location = loc
    return o


def inst(src, loc, rot=(0, 0, 0), scale=(1, 1, 1), parent=None):
    o = bpy.data.objects.new(src.name + "i", src.data); bpy.context.scene.collection.objects.link(o)
    o.location = loc; o.rotation_euler = rot; o.scale = scale
    if parent: o.parent = parent
    return o


def empty(name, loc=(0, 0, 0), parent=None):
    o = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(o); o.location = loc
    if parent: o.parent = parent
    return o


class Blob:
    """Collect round shapes, then melt them into one skin with a voxel Remesh: the clay join."""
    def __init__(self): self.v = []; self.f = []

    def push(self, v, f):
        n = len(self.v); self.v += v; self.f += [tuple(i + n for i in q) for q in f]; return self

    def capsule(self, a, b, r0, r1, seg=20, k=6):
        a, b = Vector(a), Vector(b); d = b - a; L = d.length
        ax = d.normalized() if L > 1e-6 else Vector((0, 0, 1)); u = ax.orthogonal().normalized(); w = ax.cross(u)
        pr = [(-r0 * math.cos(math.pi / 2 * i / k), r0 * math.sin(math.pi / 2 * i / k)) for i in range(k + 1)]
        pr += [(L + r1 * math.sin(math.pi / 2 * i / k), r1 * math.cos(math.pi / 2 * i / k)) for i in range(k + 1)]
        v = [tuple(a + ax * z + (u * math.cos(2 * math.pi * i / seg) + w * math.sin(2 * math.pi * i / seg)) * max(r, 1e-3)) for z, r in pr for i in range(seg)]
        f = [(j * seg + i, j * seg + (i + 1) % seg, (j + 1) * seg + (i + 1) % seg, (j + 1) * seg + i) for j in range(len(pr) - 1) for i in range(seg)]
        f.append(tuple(range(seg))[::-1]); f.append(tuple(range((len(pr) - 1) * seg, len(pr) * seg)))
        return self.push(v, f)

    def ball(self, c, r, s=(1, 1, 1), seg=32, ring=16):
        bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=ring, radius=r)
        v = [(c[0] + p.co.x * s[0], c[1] + p.co.y * s[1], c[2] + p.co.z * s[2]) for p in bm.verts]
        bm.verts.index_update(); f = [tuple(q.index for q in fc.verts) for fc in bm.faces]; bm.free()
        return self.push(v, f)

    def make(self, name, m, voxel=.016, parent=None, smooth_it=2, loc=None):
        o = obj(name, self.v, self.f, m, parent=parent, loc=loc)
        r = o.modifiers.new("melt", "REMESH"); r.mode = "VOXEL"; r.voxel_size = voxel; r.use_smooth_shade = True
        if smooth_it:
            s = o.modifiers.new("s", "SMOOTH"); s.iterations = smooth_it; s.factor = .6
        return o


def rbox(name, size, m, bevel=.04, parent=None, loc=(0, 0, 0), rot=(0, 0, 0)):
    sx, sy, sz = (s / 2 for s in size)
    v = [(x, y, z) for x in (-sx, sx) for y in (-sy, sy) for z in (-sz, sz)]
    f = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    o = obj(name, v, f, m, parent=parent, loc=loc); o.rotation_euler = rot
    if bevel:
        b = o.modifiers.new("b", "BEVEL"); b.width = bevel; b.segments = 5
    return o


def lathe(name, prof, m, seg=40, parent=None, loc=(0, 0, 0), smooth=True, wob=0.0, seed=1):
    rng = random.Random(seed); ph = [rng.random() * 6.28 for _ in range(3)]
    def rr(r, i):
        a = 2 * math.pi * i / seg
        return r * (1 + wob * (math.sin(3 * a + ph[0]) + .6 * math.sin(7 * a + ph[1])))
    v = [(rr(r, i) * math.cos(2 * math.pi * i / seg), rr(r, i) * math.sin(2 * math.pi * i / seg), z) for r, z in prof for i in range(seg)]
    f = [(j * seg + i, j * seg + (i + 1) % seg, (j + 1) * seg + (i + 1) % seg, (j + 1) * seg + i) for j in range(len(prof) - 1) for i in range(seg)]
    return obj(name, v, f, m, smooth=smooth, parent=parent, loc=loc)


def torus(name, R, r, m, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), seg=40, ring=12):
    v = [((R + r * math.cos(2 * math.pi * j / ring)) * math.cos(2 * math.pi * i / seg), (R + r * math.cos(2 * math.pi * j / ring)) * math.sin(2 * math.pi * i / seg),
          r * math.sin(2 * math.pi * j / ring)) for i in range(seg) for j in range(ring)]
    f = [(i * ring + j, ((i + 1) % seg) * ring + j, ((i + 1) % seg) * ring + (j + 1) % ring, i * ring + (j + 1) % ring) for i in range(seg) for j in range(ring)]
    o = obj(name, v, f, m, parent=parent, loc=loc); o.rotation_euler = rot; return o


# ------------------------------------------------------------------ the place
def path_x(y):
    return .75 * math.sin(y * .3) - 9.0 * smooth01((y - 7.5) / 6.0)


def ground_h(x, y):
    h = .05 * noise.noise((x * .35, y * .35, .3))
    h += .22 * max(0, abs(x - 0) - 7) ** 1.1 * smooth01((abs(x) - 7) / 4) * .5
    d = math.hypot((x - 1.0) / 8.5, (y - 17.0) / 6.3)
    h -= .8 * smooth01((1.12 - d) / .3)
    return h


def noise_colour(m, stops, scale, mapping=None):
    t = m.node_tree; N = t.nodes; L = t.links.new
    tc = N.new("ShaderNodeTexCoord"); n = N.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = scale; n.inputs["Detail"].default_value = 5
    n.inputs["Roughness"].default_value = .65; L(tc.outputs["Object"], n.inputs["Vector"])
    r = N.new("ShaderNodeValToRGB"); e = r.color_ramp.elements
    e[0].position, e[0].color = stops[0][0], (*lin(stops[0][1]), 1); e[1].position, e[1].color = stops[-1][0], (*lin(stops[-1][1]), 1)
    for pos, col in stops[1:-1]: r.color_ramp.elements.new(pos).color = (*lin(col), 1)
    L(n.outputs["Fac"], r.inputs["Fac"]); return r.outputs["Color"], tc


def ground_material():
    """Flat grass colour and flat path colour, chosen by the stored "path" weight. SWITCH ground-texture adds grain, worn middle, bump."""
    m = mat("ground", "6FA83F", .95, spec=.15)
    t = m.node_tree; N = t.nodes; L = t.links.new; b = N["Principled BSDF"]
    att = N.new("ShaderNodeAttribute"); att.attribute_name = "path"
    edge = N.new("ShaderNodeMapRange"); edge.inputs[1].default_value = .35; edge.inputs[2].default_value = .55
    L(att.outputs["Fac"], edge.inputs[0])

    def mix(fac, a, bb):
        x = N.new("ShaderNodeMix"); x.data_type = "RGBA"; L(fac, x.inputs[0])
        for i, c in ((6, a), (7, bb)):
            if isinstance(c, str): x.inputs[i].default_value = (*lin(c), 1)
            else: L(c, x.inputs[i])
        return x.outputs[2]
    if on("ground-texture"):
        grass, _ = noise_colour(m, [(.34, "3F7A2C"), (.5, "6FA83F"), (.66, "B2C452")], 2.3)
        soil, tc = noise_colour(m, [(.36, "8A5F38"), (.5, "C99E66"), (.64, "EAD29C")], 7.0)
        worn = N.new("ShaderNodeMapRange"); worn.inputs[1].default_value = .78; worn.inputs[2].default_value = 1.0; L(att.outputs["Fac"], worn.inputs[0])
        soil = mix(worn.outputs[0], soil, "8C6440")
        col = mix(edge.outputs[0], grass, soil)
        n = N.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 17; n.inputs["Detail"].default_value = 4; L(tc.outputs["Object"], n.inputs["Vector"])
        bu = N.new("ShaderNodeBump"); bu.inputs["Strength"].default_value = .9; bu.inputs["Distance"].default_value = .07
        L(n.outputs["Fac"], bu.inputs["Height"]); L(bu.outputs["Normal"], b.inputs["Normal"])
    else:
        col = mix(edge.outputs[0], "6FA83F", "D2A96F")
    L(col, b.inputs["Base Color"])
    return m


PINES = {}


def pine_src(k):
    if k in PINES: return PINES[k]
    trunk = mat("trunk", "7A4E30", .9)
    leaf = mat(f"pine{k}", ("2E6B45", "39794A", "275C43")[k], .9)
    root = empty(f"pinesrc{k}", (0, 0, -50))
    kids = [lathe("tr", [(0, 0), (.13, 0), (.11, .5), (.09, .9), (0, .9)], trunk, 16, root, smooth=True)]
    z = .5
    for i, (r, h) in enumerate(((.72, .78), (.58, .70), (.44, .64), (.29, .55))):
        prof = [(0.02, z + .10), (r * .55, z + .02), (r * .92, z - .02), (r, z + .04), (r * .80, z + .17), (r * .46, z + h * .55), (.05, z + h), (0, z + h + .02)]
        kids.append(lathe("tier", prof, leaf, 40, root, wob=.045, seed=k * 10 + i)); z += h * .56
    PINES[k] = kids
    return kids


def pine(x, y, s=1.0, k=0, z=None, rot=0.0):
    kids = pine_src(k)
    z = ground_h(x, y) - .05 if z is None else z
    e = empty("pine", (x, y, z)); e.scale = (s, s, s); e.rotation_euler = (0, 0, rot)
    for o in kids:
        i = inst(o, (0, 0, 0), parent=e)
    return e


def boulder(x, y, r, seed, sq=(1.0, .85, .72), subdiv=6, sink=.22, col="9A958C", cracks=False, z=None, name="boulder"):
    """One mesh. SWITCH rock-cracks (cracks=True): Voronoi-edge grooves and flat chip planes cut into the vertices."""
    rng = random.Random(seed)
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=subdiv, radius=1.0)
    off = Vector((rng.random() * 40, rng.random() * 40, rng.random() * 40))
    planes = []
    for _ in range(16):
        n = Vector((rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(0, 1))).normalized()
        planes.append((n, rng.uniform(.72, .90)))
    for p in bm.verts:
        u = p.co.normalized()
        d = 1.0 + .16 * noise.noise(u * 1.3 + off) + .05 * noise.noise(u * 3.1 + off)
        q = u * d
        if cracks:
            for n, k in planes:
                t = q.dot(n) - k
                if t > 0: q -= n * t * .92
            warp = Vector((noise.noise(u * 2 + off), noise.noise(u * 2 - off), noise.noise(u * 2.3 + off * 2))) * .16 \
                + Vector((noise.noise(u * 9 + off), noise.noise(u * 9 - off), noise.noise(u * 9.5 + off))) * .045
            dist = noise.voronoi((u + warp) * 1.2 + off)[0]
            groove = max(0.0, 1.0 - (dist[1] - dist[0]) / .085)
            q *= 1.0 - .17 * groove ** 1.6
            q *= 1.0 + .018 * noise.noise(u * 7 + off)
        p.co = (q.x * r * sq[0], q.y * r * sq[1], q.z * r * sq[2])
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    me.materials.append(mat("rock_" + col, col, .92, spec=.2))
    me.shade_smooth()
    if cracks: me.set_sharp_from_angle(angle=math.radians(32))
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    o.location = (x, y, (ground_h(x, y) if z is None else z) + r * sq[2] - r * sink)
    o.rotation_euler = (0, 0, rng.random() * 6.28)
    return o


def fire(x, y, lit):
    z = ground_h(x, y)
    e = empty("fire", (x, y, z))
    for i in range(9):
        a = i / 9 * 6.283
        boulder(x + .42 * math.cos(a), y + .42 * math.sin(a), .12 + .02 * (i % 3), 300 + i, subdiv=3, col="8D877F")
    wood = mat("wood", "6B4126", .9)
    for i in range(4):
        a = i / 4 * 6.283 + .4
        Blob().capsule((.32 * math.cos(a), .32 * math.sin(a), .05), (-.04 * math.cos(a), -.04 * math.sin(a), .22), .06, .055).make(f"log{i}", wood, .014, e, 1)
    flames = (("flameR", "F04A0A", .19, .62, 0, 0, .9), ("flameO", "FF7A00", .12, .46, .09, -.09, 1.1), ("flameY", "FFC200", .085, .34, -.07, -.14, 2.4),
              ("flameS", "F25A05", .08, .36, .17, .03, 1.0), ("flameS2", "F25A05", .07, .30, -.19, .01, 1.0))
    for n, col, r, h, dx, dy, strength in flames:
        m = mat(n, col, .7, clay=False)
        if lit:     # SWITCH glowing-fire, part 1: the flames emit
            b = m.node_tree.nodes["Principled BSDF"]
            b.inputs["Base Color"].default_value = (0, 0, 0, 1)
            b.inputs["Specular IOR Level"].default_value = 0
            b.inputs["Emission Color"].default_value = (*lin(col), 1)
            b.inputs["Emission Strength"].default_value = strength
        prof = [(0, .08), (r * .7, .12), (r, .08 + h * .24), (r * .78, .08 + h * .48), (r * .38, .08 + h * .74), (0, .08 + h)]
        o = lathe(n, prof, m, 24, e, loc=(dx, dy, 0), wob=.09, seed=len(n))
        o.visible_shadow = False
    if lit:         # part 2: a real lamp inside the fire
        lamp("POINT", (x, y - .05, z + .55), 62, (1.0, .40, .10), .2, name="firelamp")


# ------------------------------------------------------------------ light, sky, camera
def lamp(kind, loc, energy, col, size, to=(0, 0, 0), name="l"):
    l = bpy.data.lights.new(name, kind); l.energy = energy; l.color = col
    if kind == "AREA": l.size = size
    if kind == "POINT": l.shadow_soft_size = size
    o = bpy.data.objects.new(name, l); bpy.context.scene.collection.objects.link(o); o.location = loc
    if kind != "POINT":
        o.rotation_mode = "QUATERNION"; o.rotation_quaternion = (Vector(to) - Vector(loc)).to_track_quat("-Z", "Y")
    return o


def sun_dir(az, el):
    """Direction TOWARD the sun. az: 0 = straight ahead (+y), 90 = right (+x), 180 = behind the camera."""
    a, e = math.radians(az), math.radians(el)
    return Vector((math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), math.sin(e)))


def sun(az, el, energy, col=(1.0, .95, .86), angle=2.0, name="sun"):
    l = bpy.data.lights.new(name, "SUN"); l.energy = energy; l.color = col; l.angle = math.radians(angle)
    o = bpy.data.objects.new(name, l); bpy.context.scene.collection.objects.link(o)
    o.rotation_mode = "QUATERNION"; o.rotation_quaternion = (-sun_dir(az, el)).to_track_quat("-Z", "Y")
    return o


def sky(horizon="CFE4F2", top="5C9DD8", strength=.75, glow=None, glow_col="FFE7B0", glow_amp=6.0, glow_pow=90):
    w = bpy.data.worlds.new("sky"); bpy.context.scene.world = w; w.use_nodes = True
    t = w.node_tree; N = t.nodes; L = t.links.new; bg = N["Background"]
    tc = N.new("ShaderNodeTexCoord"); sep = N.new("ShaderNodeSeparateXYZ"); L(tc.outputs["Generated"], sep.inputs[0])
    mr = N.new("ShaderNodeMapRange"); mr.inputs[1].default_value = -.02; mr.inputs[2].default_value = .45; L(sep.outputs["Z"], mr.inputs[0])
    mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"; L(mr.outputs[0], mx.inputs[0])
    mx.inputs[6].default_value = (*lin(horizon), 1); mx.inputs[7].default_value = (*lin(top), 1)
    col = mx.outputs[2]
    if glow is not None:
        dot = N.new("ShaderNodeVectorMath"); dot.operation = "DOT_PRODUCT"; L(tc.outputs["Generated"], dot.inputs[0]); dot.inputs[1].default_value = glow
        pw = N.new("ShaderNodeMath"); pw.operation = "POWER"; pw.use_clamp = True; L(dot.outputs["Value"], pw.inputs[0]); pw.inputs[1].default_value = glow_pow
        sc = N.new("ShaderNodeVectorMath"); sc.operation = "SCALE"; sc.inputs[0].default_value = tuple(c * glow_amp for c in lin(glow_col)); L(pw.outputs[0], sc.inputs["Scale"])
        add = N.new("ShaderNodeVectorMath"); L(col, add.inputs[0]); L(sc.outputs[0], add.inputs[1]); col = add.outputs[0]
    L(col, bg.inputs["Color"]); bg.inputs["Strength"].default_value = strength


# ------------------------------------------------------------------ plants
def tuft_src(k, seed):
    rng = random.Random(seed)
    col = ("4F9A33", "7DBA3C", "A7C948")[k]
    v = []; f = []
    for i in range(9):
        a = rng.random() * 6.283; rad = rng.random() * .05; lean = .06 + rng.random() * .11; h = .16 + rng.random() * .14; wd = .018
        bx, by = rad * math.cos(a), rad * math.sin(a); tx, ty = bx + lean * math.cos(a), by + lean * math.sin(a)
        px, py = -math.sin(a) * wd, math.cos(a) * wd
        n = len(v)
        v += [(bx + px, by + py, -.01), (bx - px, by - py, -.01), ((bx + tx) / 2 - px * .7, (by + ty) / 2 - py * .7, h * .68), ((bx + tx) / 2 + px * .7, (by + ty) / 2 + py * .7, h * .68), (tx, ty, h)]
        f += [(n, n + 1, n + 2, n + 3), (n + 3, n + 2, n + 4)]
    return obj(f"tuft{k}", v, f, mat(f"tuftm{k}", col, .9, spec=.1, clay=False), smooth=False, loc=(0, 0, -30))


# ------------------------------------------------------------------ one picture
def device(sc):
    k = os.environ.get("CYCLES_DEVICE", "NONE")
    if k in ("CUDA", "METAL"):
        pr = bpy.context.preferences.addons["cycles"].preferences; pr.compute_device_type = k; pr.get_devices()
        for d in pr.devices: d.use = d.type == k
        if not any(d.use for d in pr.devices): raise RuntimeError("NO GPU for " + k)
        sc.cycles.device = "GPU"; sc.cycles.denoising_use_gpu = True
