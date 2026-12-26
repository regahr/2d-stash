"""Make the GLB files of models/hiking/ and worlds/autumn-mountain/ from the code.
  blender -b --factory-startup --python-exit-code 1 -P export_glb.py -- MODELDIR WORLDDIR
Skins are thinned. Clay dents, haze and noise textures are left out (glTF cannot carry them): colours are flat,
only the mountain keeps painted vertex colours."""
import math, os, sys
import bmesh, bpy
from mathutils import Matrix, Vector as V

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import build2 as B2

B1, F = B2.B1, B2.F
W, R, K, S, H = B1.W, B1.R, B1.K, B1.S, B1.H
OUT, WORLD = map(os.path.abspath, sys.argv[sys.argv.index("--") + 1:][:2])
CLEAN = {}


def colours_upstream(sock):
    """Every fixed colour that feeds a socket."""
    out, todo, seen = [], [sock], set()
    while todo:
        s = todo.pop()
        for link in s.links:
            node = link.from_node
            if node.name in seen: continue
            seen.add(node.name)
            if node.bl_idname == "ShaderNodeValToRGB": out += [tuple(e.color) for e in node.color_ramp.elements]
            elif node.bl_idname == "ShaderNodeRGB": out.append(tuple(node.outputs[0].default_value))
            else:
                for i in node.inputs:
                    if i.links: todo.append(i)
                    elif i.type == "RGBA" and i.enabled: out.append(tuple(i.default_value))
    return out


def clean(m):
    if m is None: return None
    if m.name in CLEAN: return CLEAN[m.name]
    c = bpy.data.materials.new("c_" + m.name); c.use_nodes = True; b = c.node_tree.nodes["Principled BSDF"]
    nodes = m.node_tree.nodes if m.use_nodes else []
    p = next((n for n in nodes if n.bl_idname == "ShaderNodeBsdfPrincipled"), None)
    em = next((n for n in nodes if n.bl_idname == "ShaderNodeEmission"), None)
    if p:
        base = p.inputs["Base Color"]
        cols = colours_upstream(base) if base.links else []
        b.inputs["Base Color"].default_value = tuple(sum(x[i] for x in cols) / len(cols) for i in range(4)) if cols else base.default_value
        for k in ("Roughness", "Metallic"): b.inputs[k].default_value = p.inputs[k].default_value
        if not p.inputs["Emission Color"].links and not p.inputs["Emission Strength"].links:
            for k in ("Emission Color", "Emission Strength"): b.inputs[k].default_value = p.inputs[k].default_value
    elif em:
        b.inputs["Base Color"].default_value = (0, 0, 0, 1)
        b.inputs["Emission Color"].default_value = em.inputs["Color"].default_value
        s = em.inputs["Strength"]; b.inputs["Emission Strength"].default_value = 1.5 if s.links else min(3., s.default_value)
    CLEAN[m.name] = c
    return c


def freeze(o, target):
    """The finished shape of one mesh object: modifiers applied, thinned to about `target` faces, clean materials."""
    n = len(o.data.polygons)
    if n > target:
        d = o.modifiers.new("thin", "DECIMATE"); d.ratio = target / n
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
    mats = [clean(m) for m in me.materials]
    me.materials.clear()
    for m in mats: me.materials.append(m)
    o.modifiers.clear(); o.animation_data_clear(); o.data = me


def export(path, objs, target=4000, shared=False):
    """objs: the objects of one file (empties and meshes). shared: many copies of few meshes, which are thinned once."""
    bpy.context.view_layer.update()
    done = {}
    for o in objs:
        o.animation_data_clear(); o.hide_render = False; o.hide_viewport = False
        if o.type != "MESH": continue
        if shared and o.data.name in done: o.data = done[o.data.name]; continue
        was = o.data.name; freeze(o, target); done[was] = o.data
    keep = set(objs)
    for o in bpy.data.objects: o.hide_select = False
    bpy.ops.object.select_all(action="DESELECT")
    for o in bpy.context.view_layer.objects: o.select_set(o in keep)
    bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", use_selection=True, export_apply=False, export_animations=False,
                              export_yup=True, export_cameras=False, export_lights=False, export_vertex_color="MATERIAL")
    print("@@ saved", os.path.basename(path), f"{os.path.getsize(path) / 1e6:.2f} MB", "objects", len(objs), flush=True)


def fresh():
    bpy.app.handlers.frame_change_pre.clear(); CLEAN.clear(); B1.new_scene(); R.W.clear(); R.MOV.clear()


def with_children(o): return [o] + list(o.children_recursive)


def new_since(before): return [o for o in bpy.context.scene.collection.objects if o not in before]


def at_origin(o, loc=(0, 0, 0)):
    o.parent = None; o.location = loc; o.rotation_mode = "XYZ"; o.rotation_euler = (0, 0, 0)


# ------------------------------------------------------------------ the hiker, standing
# part -> the part it turns with. The origin of each part is its joint.
TREE = dict(hips=None, upper="hips", head="upper", hat="head", tuft="head", moustache="head", eyes="head", browL="head", browR="head", mouth_smile="head",
            bag="upper", straps="upper", cup="bag")
for s_ in "LR":
    TREE.update({"thigh" + s_: "hips", "shin" + s_: "thigh" + s_, "boot" + s_: "shin" + s_, "uarm" + s_: "upper", "farm" + s_: "uarm" + s_, "hand" + s_: "farm" + s_})


def standing():
    P = dict(root_R=((1, 0, 0), (0, 1, 0), (0, 0, 1)), root_p=(0, 0, 0), sway=0.0, hip_fwd=0.0, hip=.715, hip_yaw=0.0, pitch=.03, roll=0.0, twist=0.0,
             head_turn=0.0, head_nod=0.0, head_tilt=0.0, hat_back=.40, hat_free=None, hat_tall=1.0, tuft=.001, tuft_sway=(0, 0), moustache=0.0,
             eyes=1.0, mouth="smile", brows=(0, 0), knee_out=.12, bag=(0, 0, 1), cup=(0, 0), yaw=0.0)
    for s_, sx in (("L", -1), ("R", 1)):
        P["boot" + s_] = ((sx * .15, 0.0, K.ANKLE), 0.0, sx * -.12)
        P["hand" + s_] = ("w", (sx * .42, .06, .66))
        P["elbow" + s_] = (sx * .7, -1, 0); P["grip" + s_] = None
    return P


def hiker_scene():
    fresh(); R.hiker_parts()
    fr = K.solve(standing())[0]
    obj = dict(R.W["part"]); obj["straps"] = R.W["straps"]
    for s_ in "LR":
        obj["hand" + s_] = R.W["hands"][fr["kind" + s_]]
    place = {n: fr["upper" if n == "straps" else n] for n in TREE}
    for n in TREE:
        o, g = obj[n], place[n]
        o.name = n; o.rotation_mode = "QUATERNION"; o.location = g.p; o.rotation_quaternion = R.quat(g.R); o.scale = (1, 1, 1) if n == "straps" else g.s
    bpy.context.view_layer.update()
    for n, up in TREE.items():                                          # parents first: TREE is written from the hips outwards
        if not up: continue
        keep = obj[n].matrix_world.copy(); obj[n].parent = obj[up]; obj[n].matrix_world = keep; bpy.context.view_layer.update()
    return obj


def models():
    obj = hiker_scene()
    export(f"{OUT}/hiker.glb", [o for n in TREE for o in [obj[n]] + [c for c in obj[n].children if c.name.split("_")[0] == n.split("_")[0] or c.type == "MESH"]], 3500)
    obj = hiker_scene()
    at_origin(obj["hat"]); export(f"{OUT}/hat.glb", with_children(obj["hat"]), 5000)
    obj = hiker_scene()
    at_origin(obj["upper"]); group = [obj["upper"]]
    for n in ("bag", "straps", "cup"): group += with_children(obj[n])
    up = obj["upper"]; up.name = "backpack"
    for c in [c for c in up.children if c.type == "MESH"]: bpy.data.objects.remove(c)
    export(f"{OUT}/backpack.glb", list(dict.fromkeys(o for o in [up] + [x for n in ("bag", "straps") for x in with_children(obj[n])])), 5000)

    fresh(); R.hiker_parts()
    mug = R.W["mug"]; at_origin(mug, (0, 0, .085)); mug.name = "mug"; export(f"{OUT}/mug.glb", with_children(mug), 5000)

    fresh(); before = set(bpy.context.scene.collection.objects); e = W.snail((0, 0, 0), 0.0)
    export(f"{OUT}/snail.glb", with_children(e), 4000)

    fresh(); S.MODE_ID = None; before = set(bpy.context.scene.collection.objects)
    S.fire(0.0, 0.0, True)
    export(f"{OUT}/campfire.glb", [o for o in new_since(before) if o.type != "LIGHT"], 1500)

    fresh(); src = W.sources()
    for kind, name, size in (("pine", "conifer", 1), ):
        o = src[kind][1]; at_origin(o); o.name = name; export(f"{OUT}/{name}.glb", [o], 6000)
    b, t = src["bush"][1], src["tuft"][0]
    at_origin(b, (-.6, 0, 0)); at_origin(t, (.6, 0, 0)); b.name = "bush"; t.name = "grass-tuft"
    export(f"{OUT}/bush-and-grass.glb", [b, t], 6000)

    fresh(); bpy.context.scene.collection  # a wet boulder
    o = W.P.rock(0.0, 0.0, .45, .55, 7, col="605850")
    wet = S.mat("wetrock", "5E574E", .35, spec=.45, clay=False); o.data.materials.clear(); o.data.materials.append(wet)
    o.name = "wet-rock"
    export(f"{OUT}/wet-rock.glb", [o], 9000)

    fresh(); W.LN.FINE = True; L = W.LN.build(W.kit(), (0, 0, 0), 0.0, s=1.0, number="1", glow=1.0, face=0.0); W.LN.FINE = False
    L["root"].name = "lantern"; L["swing"].name = "swing"
    export(f"{OUT}/lantern.glb", [o for o in with_children(L["root"]) if o.type != "LIGHT"], 2500)


def cut_below(o, z):
    """Take away everything of a mesh under height z (in the world)."""
    bpy.context.view_layer.update(); me = o.data.copy(); o.data = me; inv = o.matrix_world.inverted()
    bm = bmesh.new(); bm.from_mesh(me)
    bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=inv @ V((0, 0, z)), plane_no=o.matrix_world.to_3x3().transposed() @ V((0, 0, 1)), clear_inner=True)
    bm.to_mesh(me); bm.free()


def centred(objs, name):
    """Hang objects of a built stage under one empty at the middle of their foot."""
    bpy.context.view_layer.update()
    pts = [o.matrix_world @ V(c) for o in objs if o.type == "MESH" for c in o.bound_box]
    mid = V(((min(p.x for p in pts) + max(p.x for p in pts)) / 2, (min(p.y for p in pts) + max(p.y for p in pts)) / 2, min(p.z for p in pts)))
    top = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(top)
    for o in objs:
        m = o.matrix_world.copy(); o.animation_data_clear(); o.parent = None; o.matrix_world = Matrix.Translation(-mid) @ m; o.parent = top
    return [top] + objs


def built(stage):
    bpy.app.handlers.frame_change_pre.clear(); CLEAN.clear(); B2.build(stage); bpy.context.scene.frame_set(0); bpy.context.view_layer.update()
    return list(bpy.context.scene.collection.objects)


def from_stages():
    objs = built("B")
    log = [o for o in objs if o.type == "MESH" and o.name.split(".")[0] in ("log", "logend")]
    ends = [o.matrix_world @ V(c) for o in log for c in o.bound_box]
    x0, x1 = min(p.x for p in ends), max(p.x for p in ends)
    log += [o for o in objs if o.type == "MESH" and o.name.startswith(("mmoss", "mtuft")) and x0 < o.location.x < x1 and abs(o.location.y) < .25 and abs(o.location.z - H.LOG_TOP) < .3]
    export(f"{OUT}/log-bridge.glb", centred(log, "log-bridge"), 9000)

    objs = built("C")
    ledge = [o for o in objs if o.type == "MESH" and (o.name.split(".")[0] in ("slab", "sliplip") or o.name.startswith("bridge_"))]
    top = max((o.matrix_world @ V(c)).z for o in ledge if o.name.split(".")[0] == "slab" for c in o.bound_box)
    for o in ledge: cut_below(o, top - 1.7)
    ledge = [o for o in ledge if len(o.data.polygons)]
    export(f"{OUT}/ledge.glb", centred(ledge, "ledge"), 9000)


def paint(goal):
    """The mountain's colours come from two numbers on its points: turn them into one vertex colour."""
    me = goal.data
    top = [0.0] * len(me.vertices); crack = [0.0] * len(me.vertices)
    me.attributes["top"].data.foreach_get("value", top); me.attributes["crack"].data.foreach_get("value", crack)
    body, ocher, dark = S.lin("54302F"), S.lin("9A6A40"), S.lin("3A2220")
    cols = []
    for t, c in zip(top, crack):
        a = [body[i] + (ocher[i] - body[i]) * t for i in range(3)]
        cols += [a[i] + (dark[i] - a[i]) * c for i in range(3)] + [1.0]
    at = me.color_attributes.new("col", "FLOAT_COLOR", "POINT"); at.data.foreach_set("color", cols)
    me.color_attributes.active_color = at
    m = bpy.data.materials.new("mountain"); m.use_nodes = True; N = m.node_tree.nodes; b = N["Principled BSDF"]; b.inputs["Roughness"].default_value = .97
    q = N.new("ShaderNodeVertexColor"); q.layer_name = "col"; m.node_tree.links.new(q.outputs[0], b.inputs["Base Color"])
    me.materials.clear(); me.materials.append(m); CLEAN[m.name] = m


def mountain():
    objs = built("A")
    goal = bpy.context.scene.collection.objects["goal"]; paint(goal)
    cut_below(goal, -1.2)
    cx, cy, _base, _high, rad = H.MOUNT["A"]
    lamps = [x for o in objs if o.name.startswith("farlantern") and math.hypot(o.location.x - cx, o.location.y - cy) < rad * 1.1 for x in with_children(o)]
    pick = lamps + [o for o in objs if o.type == "MESH" and o.location.z > -40 and (o.name.startswith(("goal", "ledge", "mpine", "mbush", "mtuft", "mmoss", "lpeb")))]
    CLEAN_ = dict(CLEAN)
    goal_mesh = goal.data
    n = len(goal_mesh.polygons)
    d = goal.modifiers.new("thin", "DECIMATE"); d.ratio = min(1., 40000 / n)
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
    goal.data = bpy.data.meshes.new_from_object(goal.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg); goal.modifiers.clear()
    export(f"{WORLD}/mountain-and-trail.glb", pick, 40000, shared=True)


os.makedirs(OUT, exist_ok=True); os.makedirs(WORLD, exist_ok=True)
what = os.environ.get("ONLY", "models,stages,mountain").split(",")
if "models" in what: models()
if "stages" in what: from_stages()
if "mountain" in what: mountain()
