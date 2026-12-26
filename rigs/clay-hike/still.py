"""Light, camera, mud on clothes, bloom helpers and the snail: the set-up for one moment of a stage."""
import bpy, math, os, random, sys, time, json
from mathutils import Vector as V, Matrix, Quaternion, noise

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import world as W
P_, H, R, K, D, C, M, S, TS = W.P, W.H, W.R, W.K, W.D, W.C, W.M, W.S, W.TS
import hands2
hands2.add()
lin, mat, rock, scatter = W.lin, W.mat, W.rock, W.scatter


# ------------------------------------------------------------------ mud that follows the body: a mask in each part's own space, not patches in the air
BIAS = dict(bootL=.28, bootR=.28, shinL=.19, shinR=.19, thighL=.12, thighR=.12, hips=.09, upper=.03, uarmL=.04, uarmR=.04, farmL=.09, farmR=.09, bag=.10, straps=.0, head=-.03, hand=.05, cup=.05)


def muddy(shown, amount, colour="6E4628"):
    bpy.context.view_layer.update()
    done = {}

    def paint(o, bias, seed):
        if o.type != "MESH" or not o.data.materials: return
        o.data = o.data.copy()
        for i, m0 in enumerate(o.data.materials):
            key = (m0.name, seed)
            if key not in done:
                m = m0.copy(); t = m.node_tree; N = t.nodes; L = t.links.new; b = next(n for n in N if n.bl_idname == "ShaderNodeBsdfPrincipled")
                tc = N.new("ShaderNodeTexCoord"); mp = N.new("ShaderNodeMapping"); mp.inputs["Location"].default_value = (seed * 1.7, seed * .9, seed * 2.3); L(tc.outputs["Object"], mp.inputs["Vector"])
                nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 4.6; nz.inputs["Detail"].default_value = 2.2; nz.inputs["Roughness"].default_value = .55; L(mp.outputs[0], nz.inputs["Vector"])
                fac = N.new("ShaderNodeMapRange"); thr = .65 - bias * amount; fac.inputs[1].default_value = thr; fac.inputs[2].default_value = thr + .06; L(nz.outputs["Fac"], fac.inputs[0])
                for name, val in (("Base Color", (*lin(colour), 1)), ("Roughness", .38)):
                    inp = b.inputs[name]; mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA" if name == "Base Color" else "FLOAT"
                    a_, b_ = (6, 7) if name == "Base Color" else (2, 3)
                    if inp.links: L(inp.links[0].from_socket, mx.inputs[a_])
                    else: mx.inputs[a_].default_value = inp.default_value
                    mx.inputs[b_].default_value = val; L(fac.outputs[0], mx.inputs[0]); L(mx.outputs[2 if name == "Base Color" else 0], inp)
                bu = N.new("ShaderNodeBump"); bu.inputs["Distance"].default_value = .012; bu.inputs["Strength"].default_value = .8; L(fac.outputs[0], bu.inputs["Height"])
                if b.inputs["Normal"].links: L(b.inputs["Normal"].links[0].from_socket, bu.inputs["Normal"])
                L(bu.outputs[0], b.inputs["Normal"])
                done[key] = m
            o.data.materials[i] = done[key]
    seed = 0
    for name, root in list(R.W["part"].items()) + [("straps", R.W["straps"])]:
        if name not in BIAS: continue
        seed += 1
        for o in root.children_recursive: paint(o, BIAS[name], seed)
    for i, root in enumerate(shown):
        for o in root.children_recursive: paint(o, BIAS["hand"], 40 + i)


def unproject(c, X, Y, z):
    """The point at height z that lies on picture position X, Y (1080 x 1920)."""
    d = V(c.f) + V(c.r) * ((X - 540) / c.F) + V(c.u) * ((960 - Y) / c.F)
    return V(c.p) + d * ((z - c.p[2]) / d.z)


def snails(pid, t, c):
    if pid in ("P01", "P02"):                                            # on a flat stone in the grass, looking to the mountain
        q = unproject(H.cam(.6), 890, 1640, .26)
        S.Blob().ball((0, 0, 0), .25, (1.35, 1.0, .55), 26, 16).make("sstone", S.mat("sstone", "8C7A68", .9), .016, None, 1, loc=(q.x, q.y, .12))
        sq = c.at((q.x, q.y, .3)); gone = []
        for o in bpy.context.scene.collection.objects:                  # no grass over the snail
            if not (o.data and o.type == "MESH" and o.data.name.startswith("tuft")) or o.location.z < -5: continue
            a_ = c.at(tuple(o.location))
            if a_ and abs(a_[0] - sq[0]) < 170 and -170 < a_[1] - sq[1] < 230 and a_[2] < sq[2] + .5: gone.append(o)
        for o in gone: bpy.data.objects.remove(o)
        W.snail((q.x, q.y, .255), -math.radians(c.yaw) + .12, s=1.55)
    elif pid == "P13":                                                   # arriving at the foot of lantern 1
        q = V((H.FLAG[0], H.FLAG[1], 0.0)); to = V((c.p[0] - q.x, c.p[1] - q.y, 0)).normalized()
        p = q + to * .50 + V(c.r) * .42
        W.snail((p.x, p.y, 0.0), math.atan2(q.y - p.y, q.x - p.x) - .2, s=1.3)
    elif pid in ("P15", "P16"):                                          # asleep near the warm stones
        q = V((H.FIREPIT[0], H.FIREPIT[1], 0.0)); to = V((c.p[0] - q.x, c.p[1] - q.y, 0)).normalized()
        p = q + to * .95 - V(c.r) * .30
        W.snail((p.x, p.y, 0.0), math.radians(10), asleep=True, s=1.2)
