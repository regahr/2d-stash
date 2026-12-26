"""The trail lantern. Lantern model by Rega (checkpoint_lantern.glb, never changed here). For the film and the game.
  kit = load(S)                      once per scene. S = the film's scene library (mat, Blob, obj).
  L = build(kit, (x, y, z), yaw, s=1, number=2, glow=1)     a full lantern. yaw = where the arm points (radians, 0 = +x).
  far(kit, (x, y, z), yaw, s, number=None, glow=1)          the light version for the mountain.
  set_glow(L, g)                      one dial: glass, flame, real light.
  L['swing']                          the lamp hangs from this empty; turn it about y to swing.
Origin: the middle of the post at ground level. Height at s=1: 1.92 m. Post half width 0.109 m. The model's dirt island is dropped."""
import bpy, bmesh, math, os, random
from mathutils import Vector as V, Matrix, noise

HERE = os.path.dirname(os.path.abspath(__file__))
GLB = os.path.join(HERE, "checkpoint_lantern.glb")
SCALE, BASE, POST_X = .95, .20, -.185                              # model units to metres; the island's top; the post's axis in the model
POST_HALF = .115 * SCALE
PIVOT = (.52, 0.0, 1.89)                                           # the hook, model space
ARM_REACH = (PIVOT[0] - POST_X) * SCALE                            # how far the lamp hangs from the post
LAMP_Z = (1.46 - BASE) * SCALE                                     # middle of the flame
WOOD, METAL, SWING = (7, 8, 9, 10), (11, 12, 13, 14), (15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25)
GLASS, FLAME = 19, 20
FINE = False                                                       # the film turns on the close model
LIME = "C6F53C"
DIGIT = {"1": [[(.36, .66), (.53, .85), (.53, .15)]],
         "2": [[(.32, .70), (.40, .82), (.53, .85), (.64, .77), (.63, .64), (.34, .17), (.68, .17)]],
         "3": [[(.35, .80), (.52, .86), (.65, .76), (.60, .59), (.45, .52), (.62, .45), (.66, .27), (.52, .15), (.34, .21)]],
         "4": [[(.58, .15), (.58, .85), (.30, .38), (.72, .38)]]}


# ------------------------------------------------------------------ the one winding way to the top (for the film too)
# (share of the mountain's radius: 1 = its foot, 0 = the top; side angle in radians). The same places on every stage.
WAY = ((2, .93, .12), (3, .78, -.22), (4, .66, .24), (5, .55, -.24), (6, .44, .24), (7, .33, -.20), (8, .22, .18), (9, .11, -.10), (10, 0.0, 0.0))
WAY_BASE = {"A": 3.3, "B": 2.2, "C": 1.05}                                 # scale at u = 0.9 on each stage's placing of the mountain


def way_size(stage, u):
    """The one falloff: a lantern's scale on the mountain. Each one up the way is about a third smaller or more; the top is a point of light."""
    return WAY_BASE[stage] * math.exp(3.9 * (u - .9))


def _spline(P, n):
    """Catmull-Rom through the points (tuples of the same length), n steps per piece."""
    out = []
    for i in range(len(P) - 1):
        a, b, c, d = P[max(0, i - 1)], P[i], P[i + 1], P[min(len(P) - 1, i + 2)]
        for k in range(n):
            t = k / n; t2, t3 = t * t, t * t * t
            out.append(tuple(.5 * (2 * b[j] + (c[j] - a[j]) * t + (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * t2 + (3 * b[j] - a[j] - 3 * c[j] + d[j]) * t3) for j in range(len(b))))
    return out + [tuple(P[-1])]


def trail_uv(turn=.20):
    """The one path up the mountain, (share of the radius, side angle), foot first: a straight diagonal from each lantern of WAY to the next
    and a rounded turn at the lantern (lanterns and path share their points, so nothing can drift). It ends at lantern 8: above it, only lights."""
    pts = [(1.02, .30)] + [(u, s) for n, u, s in WAY if n <= 8]
    out = [pts[0]]
    for i in range(1, len(pts) - 1):
        a, b, c = pts[i - 1], pts[i], pts[i + 1]
        p = (b[0] + (a[0] - b[0]) * turn, b[1] + (a[1] - b[1]) * turn); q = (b[0] + (c[0] - b[0]) * turn, b[1] + (c[1] - b[1]) * turn)
        for k in range(9):
            t = k / 8; out.append(tuple((1 - t) ** 2 * p[j] + 2 * t * (1 - t) * b[j] + t * t * q[j] for j in range(2)))
    out.append(pts[-1])
    return out


def trail_width(stage, u, radius):
    """Half width of the path: wide at the foot, thinner with height by the same falloff as the lanterns."""
    return max(radius * .009, .19 * way_size(stage, u))


def _lin(h):
    def f(c): return c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4
    return tuple(f(int(h[i:i + 2], 16) / 255) for i in (0, 2, 4))


def _bevel(me, width):
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    edges = [e for e in bm.edges if len(e.link_faces) == 2 and e.calc_face_angle(0) > math.radians(38)]
    if edges: bmesh.ops.bevel(bm, geom=edges, offset=width, segments=2, affect="EDGES", clamp_overlap=True)
    for f in bm.faces: f.smooth = True
    bm.to_mesh(me); bm.free(); me.set_sharp_from_angle(angle=math.radians(50))


def load(S):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=GLB)
    bpy.context.view_layer.update()
    new = [o for o in bpy.data.objects if o not in before]
    meshes = {}
    for o in new:
        if o.type != "MESH" or not o.name.startswith("Mesh_"): continue
        n = int(o.name.split("_")[1].split(".")[0])
        if n not in WOOD + METAL + SWING: continue
        me = o.data.copy(); me.transform(o.matrix_world); me.transform(Matrix.Translation((-POST_X, 0, -BASE))); me.transform(Matrix.Scale(SCALE, 4)); me.name = f"lant{n}"
        if n not in (GLASS, FLAME): _bevel(me, .010 if n in WOOD else .005)
        meshes[n] = me
    for o in new: bpy.data.objects.remove(o)
    wood = S.mat("lwood", "5E3A22", .88, spec=.15); dark = S.mat("lwood2", "3E2616", .9, spec=.1)
    metal = S.mat("lmetal", "24201E", .32, .7, clay=False); ring = S.mat("lring", "6A5A48", .26, .9, clay=False)
    plate = S.mat("lplate", "E8CE96", .8); ink = S.mat("lnum", "17100C", .7, clay=False)
    for n, me in meshes.items():
        me.materials.clear()
        me.materials.append(dark if n == 8 else wood if n in WOOD else ring if n in (14, 16) else metal)
    return dict(S=S, me=meshes, wood=wood, dark=dark, metal=metal, ring=ring, plate=plate, ink=ink, glass={}, halo={}, far={})


def _link(o): bpy.context.scene.collection.objects.link(o); return o


def _empty(name, parent=None, loc=(0, 0, 0)):
    o = _link(bpy.data.objects.new(name, None)); o.parent = parent; o.location = loc; return o


def _obj(kit, name, me, parent, loc=(0, 0, 0)):
    o = _link(bpy.data.objects.new(name, me)); o.parent = parent; o.location = loc; return o


def _glass(kit, key, strength, halo=False):
    """Glowing lime glass (a material for each glow level, shared by all lanterns at that level)."""
    bag = kit["halo" if halo else "glass"]
    if (key, strength) in bag: return bag[(key, strength)]
    m = bpy.data.materials.new(("lhalo" if halo else "lglass") + key); m.use_nodes = True; t = m.node_tree; N = t.nodes; L = t.links.new
    N.remove(N["Principled BSDF"]); em = N.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (*_lin(LIME), 1)
    lw = N.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = .5
    if halo:
        inv = N.new("ShaderNodeMath"); inv.operation = "SUBTRACT"; inv.inputs[0].default_value = 1.0; L(lw.outputs["Facing"], inv.inputs[1])
        pw = N.new("ShaderNodeMath"); pw.operation = "POWER"; pw.inputs[1].default_value = 3.0; L(inv.outputs[0], pw.inputs[0])       # soft: bright at the middle, nothing at the rim
        mu = N.new("ShaderNodeMath"); mu.operation = "MULTIPLY"; mu.inputs[1].default_value = strength; L(pw.outputs[0], mu.inputs[0]); L(mu.outputs[0], em.inputs["Strength"])
        tr = N.new("ShaderNodeBsdfTransparent"); ad = N.new("ShaderNodeAddShader"); L(tr.outputs[0], ad.inputs[0]); L(em.outputs[0], ad.inputs[1]); L(ad.outputs[0], N["Material Output"].inputs["Surface"])
    else:
        fall = N.new("ShaderNodeMapRange"); fall.inputs[1].default_value = .1; fall.inputs[2].default_value = 1.0; fall.inputs[3].default_value = strength; fall.inputs[4].default_value = strength * .35
        L(lw.outputs["Facing"], fall.inputs[0]); L(fall.outputs[0], em.inputs["Strength"]); L(em.outputs[0], N["Material Output"].inputs["Surface"])
    bag[(key, strength)] = m
    return m


def _stroke_mesh(kit, number, w, h, r, wrap=0.0, depth=.012):
    """The numeral as round clay strokes, flat (wrap=0) or round a cylinder of radius `wrap`. Front = -y."""
    S = kit["S"]; bl = S.Blob()

    def p(u, v):
        x, z = (u - .51) * w, (v - .5) * h
        if wrap: a = x / wrap; return (wrap * math.sin(a), -wrap * math.cos(a), z)
        return (x, -depth, z)
    for stroke in DIGIT[number]:
        for (au, av), (bu, bv) in zip(stroke, stroke[1:]):
            k = 6 if wrap else 1
            for i in range(k):
                a, b = i / k, (i + 1) / k
                bl.capsule(p(au + (bu - au) * a, av + (bv - av) * a), p(au + (bu - au) * b, av + (bv - av) * b), r, r)
    return bl


def _number(kit, root, number, style, face, s_plate=1.0, z=1.28):
    S = kit["S"]
    if style == "glass":
        e = _empty("lnum", None)
        o = _stroke_mesh(kit, number, .30, .25, .017, wrap=.128 * SCALE).make("numeral", kit["ink"], .006, None, 0)
        o.parent = root["swing"]; o.matrix_parent_inverse.identity(); o.location = V((0, 0, LAMP_Z + .005 - root["swing"].location.z)); o.rotation_euler = (0, 0, face - root["yaw"])
        bpy.data.objects.remove(e); return
    holder = _empty("lplate", root["root"], (0, 0, z)); holder.rotation_euler = (0, 0, face - root["yaw"])
    w, h = .36 * s_plate, .34 * s_plate; y = -(POST_HALF + .025)
    S.rbox("plate", (w, .05, h), kit["plate"], .035, loc=(0, y, 0), parent=holder)
    o = _stroke_mesh(kit, number, w * 1.05, h * 1.0, .030 * s_plate, depth=0).make("numeral", kit["ink"], .008, holder, 0); o.location = (0, y - .027, 0)
    if FINE: nails(kit, holder, w, h, y)


def build(kit, loc, yaw=0.0, s=1.0, number=None, glow=1.0, style="plate", face=0.0, light=True):
    root = _empty("lantern", None, loc); root.rotation_euler = (0, 0, yaw); root.scale = (s, s, s)
    pivot = V(((PIVOT[0] - POST_X) * SCALE, 0, (PIVOT[2] - BASE) * SCALE))
    swing = _empty("lswing", root, pivot)
    L = dict(root=root, swing=swing, yaw=yaw, glass=[], lamp=None, s=s, kit=kit)
    for n, me in kit["me"].items():
        if n in SWING:
            o = _obj(kit, f"l{n}", me, swing, -pivot)
            if n in (GLASS, FLAME):
                me2 = me.copy(); o.data = me2; o.pass_index = 1; o.visible_shadow = False; L["glass"].append((o, n))
        else:
            _obj(kit, f"l{n}", me, root)
    for o in list(root.children) + list(swing.children):
        n = int(o.name.split(".")[0][1:]) if o.type == "MESH" else 0
        if n in METAL or (n in SWING and n not in (GLASS, FLAME)): o.pass_index = 2          # metal: the bloom leaves it its own colour
    if light:
        li = bpy.data.lights.new("llight", "POINT"); li.color = (.78, 1.0, .28); li.shadow_soft_size = .12
        lo = _obj(kit, "llight", li, swing, V((pivot.x, 0, LAMP_Z - .34)) - pivot); L["lamp"] = lo
    set_glow(L, glow)
    if number: _number(kit, L, number, style, face)
    if FINE: refine(kit, L)
    return L


def _rough(me, cuts, amp, freq, chip=0.0, seed=1):
    """A copy with more points: small unevenness everywhere, a few chips bitten out."""
    me = me.copy(); bm = bmesh.new(); bm.from_mesh(me)
    bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=cuts, use_grid_fill=True); bm.normal_update()
    off = V((seed * 7.3, seed * 1.9, seed))
    for v_ in bm.verts:
        d = amp * noise.noise(v_.co * freq + off)
        if chip: d -= chip * max(0.0, noise.noise(v_.co * freq * 2.3 + off) - .38) * 2.4
        v_.co += v_.normal * d
    bm.to_mesh(me); bm.free(); return me


def _grain(S):
    m = bpy.data.materials.new("lgrain"); m.use_nodes = True; t = m.node_tree; N = t.nodes; L = t.links.new; b = N["Principled BSDF"]
    tc = N.new("ShaderNodeTexCoord"); mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (34, 34, 2.6); L(tc.outputs["Object"], mp.inputs["Vector"])
    nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 1.0; nz.inputs["Detail"].default_value = 3; nz.inputs["Distortion"].default_value = .6; L(mp.outputs[0], nz.inputs["Vector"])
    r = N.new("ShaderNodeValToRGB"); e = r.color_ramp.elements; e[0].position, e[0].color = .36, (*_lin("482C19"), 1); e[1].position, e[1].color = .66, (*_lin("68432A"), 1); e.new(.50).color = (*_lin("5A3721"), 1)
    L(nz.outputs["Fac"], r.inputs[0]); L(r.outputs[0], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = .82; b.inputs["Specular IOR Level"].default_value = .2
    bu = N.new("ShaderNodeBump"); bu.inputs["Distance"].default_value = .006; bu.inputs["Strength"].default_value = .9; L(nz.outputs["Fac"], bu.inputs["Height"]); L(bu.outputs[0], b.inputs["Normal"])
    return m


def _clear_glass(strength):
    """Lime glass that shows its light core: thin tinted light, a see-through middle and a bright rim of reflection."""
    m = bpy.data.materials.new("lglass_clear"); m.use_nodes = True; t = m.node_tree; N = t.nodes; L = t.links.new
    b = N["Principled BSDF"]; N.remove(b)
    tr = N.new("ShaderNodeBsdfTransparent"); tr.inputs["Color"].default_value = (*_lin("D8F890"), 1)
    em = N.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (*_lin(LIME), 1); em.inputs["Strength"].default_value = strength
    ad = N.new("ShaderNodeAddShader"); L(tr.outputs[0], ad.inputs[0]); L(em.outputs[0], ad.inputs[1])
    gl = N.new("ShaderNodeBsdfGlossy"); gl.inputs["Roughness"].default_value = .06
    lw = N.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = .25
    mx = N.new("ShaderNodeMixShader"); L(lw.outputs["Fresnel"], mx.inputs[0]); L(ad.outputs[0], mx.inputs[1]); L(gl.outputs[0], mx.inputs[2]); L(mx.outputs[0], N["Material Output"].inputs["Surface"])
    return m


def refine(kit, L, plate_holder=None):
    """The final close model on top of the same shapes: nothing changes its outline."""
    S = kit["S"]
    if "fine" not in kit:
        fine = {}
        for n, me in kit["me"].items():
            if n in WOOD: fine[n] = _rough(me, 3, .0035, 24.0, chip=.011, seed=n)
            elif n not in (GLASS, FLAME): fine[n] = _rough(me, 2, .0026, 38.0, chip=.004, seed=n)
        grain = _grain(S)
        for n in WOOD:
            fine[n].materials.clear(); fine[n].materials.append(grain)
        kit["fine"] = fine
        worn = S.mat("lmetalw", "2A2624", .26, .85, clay=False); kit["worn"] = worn; kit["clear"] = {}
    for o in list(L["root"].children) + list(L["swing"].children):
        if o.type != "MESH" or not o.data.name.startswith("lant"): continue
        n = int(o.data.name[4:].split(".")[0])
        if n in kit["fine"]:
            o.data = kit["fine"][n]
    for o, n in L["glass"]:
        o.data.materials.clear()
        if n == GLASS:
            o.data.materials.append(_clear_glass(.42))
        else:
            o.data.materials.append(_glass(kit, "core_fine", 2.6))
    piv = V(((PIVOT[0] - POST_X) * SCALE, 0, (PIVOT[2] - BASE) * SCALE))
    core = S.Blob().ball((0, 0, 0), .035, (1, 1, 1.5), 16, 10).make("lcore", _glass(kit, "corew_fine", 4.0), .006, L["swing"], 1, loc=(0, 0, LAMP_Z - piv.z)); core.pass_index = 1; core.visible_shadow = False
    iron = kit["worn"]
    S.torus("lhookarm", .034, .0085, iron, L["root"], (piv.x, 0, piv.z + .018), (math.pi / 2, 0, 0))          # the eye under the arm
    S.torus("lring", .030, .0075, iron, L["swing"], (0, 0, -.022), (0, math.pi / 2, 0))                      # the lamp's ring, through the eye
    S.torus("lcaprim", .020, .006, iron, L["swing"], (0, 0, -.058), (math.pi / 2, 0, 0))


def nails(kit, holder, w, h, y):
    S = kit["S"]; iron = S.mat("lnail", "3A3230", .25, .9, clay=False)
    for x in (-w * .38, w * .38):
        S.Blob().ball((0, 0, 0), .0125, (1, .55, 1), 12, 8).make("lnail", iron, .003, holder, 0, loc=(x, y - .029, h * .37))


def set_glow(L, g):
    for o, n in L["glass"]:
        m = _glass(L["kit"], f"{n}_{g:.2f}", (.85 if n == GLASS else 1.9) * (.55 + .45 * g))
        o.data.materials.clear(); o.data.materials.append(m)
    if L["lamp"]:
        L["lamp"].data.energy = 9.0 * g * L["s"] ** 2
        pass


def far(kit, loc, yaw=0.0, s=1.0, number=None, glow=1.0, face=0.0, tilt=None):
    """For the mountain: the same model, seen from far. Post thinner, arm longer, lamp larger, so that the lamp hangs free with sky or rock
    between lamp and post. yaw: turn the arm across the view. tilt: a 3x3 rotation put on top (only to keep a post upright in a picture)."""
    S = kit["S"]; root = _empty("farlantern", None, loc); root.scale = (s, s, s)
    M_ = Matrix.Rotation(yaw, 3, "Z")
    if tilt is not None: M_ = tilt @ M_
    root.rotation_mode = "QUATERNION"; root.rotation_quaternion = M_.to_quaternion()
    if "farwood" not in kit:
        w = S.mat("lfarwood", "70492A", .9, spec=.1); b = w.node_tree.nodes["Principled BSDF"]; b.inputs["Emission Color"].default_value = (*_lin("70492A"), 1); b.inputs["Emission Strength"].default_value = .25
        kit["farwood"] = w; kit["farme"] = {}
        for n in WOOD:
            me = kit["me"][n].copy(); me.materials.clear(); me.materials.append(w); kit["farme"][n] = me
    stretch, big = 1.55, 1.45
    for n in WOOD + METAL:
        o = _obj(kit, f"l{n}", kit["farme"].get(n, kit["me"][n]), root)
        if n in (7, 8): o.scale = (.70, .70, 1.0)
        else: o.scale = (stretch, 1.0, 1.0)
        if n in METAL: o.pass_index = 2
    pivot = V(((PIVOT[0] - POST_X) * SCALE, 0, (PIVOT[2] - BASE) * SCALE)); new = V((pivot.x * stretch, 0, pivot.z + .02))
    key = f"far{glow:.2f}"
    for n in SWING:
        me = kit["me"][n]
        if n in (GLASS, FLAME):
            if (key, n) not in kit["far"]:
                m2 = me.copy(); m2.materials.clear(); m2.materials.append(_glass(kit, f"{key}{n}", (.95 if n == GLASS else 1.6))); kit["far"][(key, n)] = m2
            me = kit["far"][(key, n)]
        o = _obj(kit, f"l{n}", me, root, new - pivot * big); o.scale = (big, big, big)
        o.pass_index = 1 if n in (GLASS, FLAME) else 2
        if n in (GLASS, FLAME): o.visible_shadow = False
    for i, (dx, dy, r) in enumerate(((-.16, -.10, .15), (.14, -.12, .11), (.02, .14, .13))):     # its foot sits in stones
        S.Blob().ball((0, 0, 0), r, (1.2, 1, .75), 14, 9).make("lrock", S.mat("lrock", "55453A", .95), r * .15, None, 1, loc=(0, 0, 0)).parent = root
        o = bpy.context.scene.collection.objects[-1]; o.location = (dx, dy, .06)
    if number:
        if "farplate" not in kit:
            bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); bmesh.ops.scale(bm, vec=(.66, .07, .62), verts=bm.verts)
            bmesh.ops.bevel(bm, geom=bm.edges[:], offset=.025, segments=2, affect="EDGES")
            me = bpy.data.meshes.new("farplate"); bm.to_mesh(me); bm.free(); me.materials.append(kit["plate"]); kit["farplate"] = me
        holder = _empty("fn", root, (0, 0, .80)); holder.rotation_euler = (0, 0, face - yaw)
        _obj(kit, "fpl", kit["farplate"], holder, (0, -.14, 0))
        nk = ("num", number)
        if nk not in kit["far"]:
            o = _stroke_mesh(kit, number, .70, .62, .058, depth=0).make("fnum", kit["ink"], .015, None, 0); kit["far"][nk] = o.data; bpy.data.objects.remove(o)
        _obj(kit, "fnm", kit["far"][nk], holder, (0, -.185, 0))
    return root
