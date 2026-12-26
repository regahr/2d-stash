"""Helpers for keying one world in Blender in one go (moved, key_all), the camera turn, rough surfaces, and what every stage adds."""
import math, os, random, sys, time
import bpy
import numpy as np
from mathutils import Vector as V, Matrix, Quaternion

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import still as ST
import act as A

W, H, R, K, S, D, M, TS = ST.W, ST.H, ST.R, ST.K, ST.S, ST.D, ST.M, ST.TS
_stage = dict(A=W.stage_a, B=W.stage_b, C=W.stage_c)


def relief(m, cols, scale):
    """Dark cracks and light ridges with their own depth: a surface 0.5 m from the lens must show what it is."""
    t = m.node_tree; N = t.nodes; L = t.links.new; b = next(n for n in N if n.bl_idname == "ShaderNodeBsdfPrincipled")
    tc = N.new("ShaderNodeTexCoord"); mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = scale; L(tc.outputs["Object"], mp.inputs["Vector"])
    vo = N.new("ShaderNodeTexVoronoi"); vo.feature = "DISTANCE_TO_EDGE"; vo.inputs["Scale"].default_value = 1.0; L(mp.outputs[0], vo.inputs["Vector"])
    ramp = N.new("ShaderNodeValToRGB"); e = ramp.color_ramp.elements; e[0].position, e[1].position = .02, .45
    e[0].color = (*ST.lin(cols[0]), 1); e[1].color = (*ST.lin(cols[2]), 1); mid = e.new(.14); mid.color = (*ST.lin(cols[1]), 1)
    L(vo.outputs["Distance"], ramp.inputs[0]); L(ramp.outputs[0], b.inputs["Base Color"])
    bu = N.new("ShaderNodeBump"); bu.inputs["Distance"].default_value = .03; L(vo.outputs["Distance"], bu.inputs["Height"]); L(bu.outputs[0], b.inputs["Normal"])
    return m


def new_scene():
    ST.C.OPT, ST.C.SHOT = "golden", "0"; M.ACTIVE.clear(); W.KIT.clear(); W.LAMPS.clear(); W.PATHS.clear(); W.SRC.clear()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    S.MATS.clear(); S.CLAY.clear(); S.PINES.clear(); S.ground_h = M.BASE_H; S.path_x = M.BASE_PATH_X; S.MODE_ID = None


def cam_q(c): return Matrix(((c.r[0], c.u[0], -c.f[0]), (c.r[1], c.u[1], -c.f[1]), (c.r[2], c.u[2], -c.f[2]))).to_quaternion()


def moved(o, table, p, q=None, s=(1, 1, 1)):
    """One object's place for one picture."""
    if o.rotation_mode != "QUATERNION":
        q0 = o.rotation_euler.to_quaternion(); o.rotation_mode = "QUATERNION"; o.rotation_quaternion = q0
    table.setdefault(o, []).append(tuple(p) + tuple(q if q is not None else o.rotation_quaternion) + tuple(s))


def key_all(table, extra, n):
    """Every curve of the stage written in one go. A thing that appears, goes or leaps is stepped, so no blur smears it."""
    frames = np.arange(n, dtype="f4")
    for o, rows in table.items():
        v = np.array(rows, "f4"); assert len(v) == n, (o.name, len(v), n)
        q = v[:, 3:7]; sign = np.sign(np.concatenate([[1.0], np.einsum("ij,ij->i", q[1:], q[:-1])])); sign[sign == 0] = 1; q *= np.cumprod(sign)[:, None]
        interp = np.ones(n, "i4")
        if n > 1:
            leap = np.linalg.norm(np.diff(v[:, :3], axis=0), axis=1) > 1.0
            small = v[:, 7:10].max(axis=1) < .01
            interp[:-1][leap | (small[1:] != small[:-1])] = 0
        _curves(o, o, (("location", 0, 3), ("rotation_quaternion", 3, 4), ("scale", 7, 3)), v, frames, interp)
    for idb, struct, prop, vals in extra:
        _curves(idb, struct, ((prop, 0, 1),), np.array(vals, "f4")[:, None], frames, np.ones(n, "i4"))


def _curves(idb, struct, props, v, frames, interp):
    ad = idb.animation_data_create()
    if not ad.action: ad.action = bpy.data.actions.new("k")
    n = len(frames)
    for prop, at, size in props:
        path = struct.path_from_id(prop)
        for i in range(size):
            fc = ad.action.fcurves.new(path, index=i if size > 1 else 0); kp = fc.keyframe_points; kp.add(n)
            co = np.empty(n * 2, "f4"); co[0::2] = frames; co[1::2] = v[:, at + i]
            kp.foreach_set("co", co); kp.foreach_set("interpolation", interp); fc.update()


def top_new(before): return [o for o in bpy.context.scene.collection.objects if o not in before and o.parent is None]


def muddy_nodes():
    """The threshold nodes that still.muddy made: (node, its value when the mud is full)."""
    out = []
    for m in bpy.data.materials:
        if not m.node_tree: continue
        for nd in m.node_tree.nodes:
            if nd.bl_idname == "ShaderNodeMapRange" and abs(nd.inputs[2].default_value - nd.inputs[1].default_value - .06) < 1e-4 and nd.inputs[0].links and nd.inputs[0].links[0].from_node.bl_idname == "ShaderNodeTexNoise":
                out.append((nd, nd.inputs[1].default_value))
    return out
