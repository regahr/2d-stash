"""The lake shore, the far way, mist, rain, rocks and the woods pieces that the stages are built from."""
import bpy, sys, os, math, random, time
from mathutils import Vector as V, Matrix, Quaternion, noise

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import real as R
K, D, C, M, S, TS, H = R.K, R.D, R.C, R.M, R.S, R.TS, R.H


def lin(h): return S.lin(h)


def mat(name, col, rough=.9, **k):
    return S.mat("p_" + name, col, rough, clay=k.pop("clay", True), **k)


# ------------------------------------------------------------------ pieces of places
def grid(name, x0, x1, y0, y1, step, hf, m):
    nx = int((x1 - x0) / step) + 1; ny = int((y1 - y0) / step) + 1
    v = [(x0 + i * step, y0 + j * step, hf(x0 + i * step, y0 + j * step)) for j in range(ny) for i in range(nx)]
    f = [(j * nx + i, j * nx + i + 1, (j + 1) * nx + i + 1, (j + 1) * nx + i) for j in range(ny - 1) for i in range(nx - 1)]
    return S.obj(name, v, f, m)


def speckle(m, cols, scale):
    col, _ = S.noise_colour(m, [(.38, cols[0]), (.5, cols[1]), (.62, cols[2])], scale)
    m.node_tree.links.new(col, m.node_tree.nodes["Principled BSDF"].inputs["Base Color"])
    return m


def scatter(srcs, n, place, size, seed=3, tilt=.0):
    rng = random.Random(seed)
    for _ in range(n):
        p = place(rng)
        if p is None: continue
        s = rng.uniform(*size)
        S.inst(srcs[rng.randrange(len(srcs))], p, (rng.uniform(-tilt, tilt), rng.uniform(-tilt, tilt), rng.random() * 6.28), (s, s, s))


def tufts(): return [S.tuft_src(k, 5 + k) for k in range(3)]


def bough_src(k, col, chunky=True):
    """One branch with its needles: a drooping stem and some 500 flat needles, one mesh, copied many times."""
    rng = random.Random(40 + k)
    m = mat(f"needle{k}", col, .8, clay=False, spec=.15)
    v = []; f = []
    def stem(u): return V((u, 0, -.22 * u * u))
    if chunky:
        cm = mat(f"needlec{k}", col, .85, spec=.15)
        for i in range(8):
            u = .12 + .86 * i / 8
            for side in (-1, 1):
                ln = .36 * (1 - u * .7) * rng.uniform(.85, 1.1)
                a = stem(u); d = V((.55, side, -.18)).normalized()
                for j in range(4):
                    p = a + d * (ln * (j + .4) / 4)
                    for s2 in (-1, 1):
                        nd = (d * .6 + V((-d.y, d.x, 0)) * s2 * .8 + V((0, 0, rng.uniform(-.3, .1)))).normalized()
                        tip = p + nd * rng.uniform(.10, .135); w = V((-nd.y, nd.x, 0)).normalized() * .030; up = V((0, 0, .022))
                        mid = p.lerp(tip, .4)
                        n = len(v); v += [tuple(p), tuple(mid + w), tuple(mid + up), tuple(mid - w), tuple(mid - up), tuple(tip)]
                        f += [(n, n + 1 + q, n + 1 + (q + 1) % 4) for q in range(4)] + [(n + 5, n + 1 + (q + 1) % 4, n + 1 + q) for q in range(4)]
        n = len(v); v += [(0, -.02, 0), (0, .02, 0), (1.0, 0, -.22)]; f.append((n, n + 1, n + 2))
        return S.obj(f"boughc{k}", v, f, cm, smooth=False, loc=(0, 0, -90))
    for i in range(12):
        u = .10 + .9 * i / 12
        for side in (-1, 1):
            ln = .34 * (1 - u * .75) * rng.uniform(.8, 1.15)
            a = stem(u); d = V((.55, side, -.18)).normalized()
            for j in range(11):
                t = (j + .5) / 11; p = a + d * (ln * t)
                for s2 in (-1, 1):
                    nd = (d * .5 + V((-d.y, d.x, 0)) * s2 * .8 + V((0, 0, rng.uniform(-.3, .15)))).normalized()
                    tip = p + nd * rng.uniform(.055, .085); w = V((-nd.y, nd.x, 0)).normalized() * .010
                    n = len(v); v += [tuple(p - w), tuple(p + w), tuple(tip)]; f.append((n, n + 1, n + 2))
    n = len(v); v += [(0, -.012, 0), (0, .012, 0), (1.0, 0, -.22)]; f.append((n, n + 1, n + 2))
    return S.obj(f"bough{k}", v, f, m, smooth=False, loc=(0, 0, -90))


def rock(x, y, z, r, seed, col="7E6A58", sq=(1, .9, .8), sub=5):
    return S.boulder(x, y, r, seed, sq=sq, subdiv=sub, sink=0, col=col, cracks=True, z=z - r * sq[2])


def mist(name, z, x, y, w, d, col, alpha):
    """A soft flat veil (wall* = upright): transparent mixed with its own colour, faded and broken at the edges."""
    m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; N = t.nodes; L = t.links.new
    N.remove(N["Principled BSDF"])
    tr = N.new("ShaderNodeBsdfTransparent"); em = N.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (*lin(col), 1); em.inputs["Strength"].default_value = 1
    tc = N.new("ShaderNodeTexCoord"); sub = N.new("ShaderNodeVectorMath"); sub.operation = "SUBTRACT"; sub.inputs[1].default_value = (.5, .5, .5); L(tc.outputs["Generated"], sub.inputs[0])
    sep = N.new("ShaderNodeSeparateXYZ"); L(sub.outputs[0], sep.inputs[0])
    nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 5; nz.inputs["Detail"].default_value = 3; L(tc.outputs["Generated"], nz.inputs["Vector"])
    fac = N.new("ShaderNodeMapRange"); fac.inputs[1].default_value = .3; fac.inputs[2].default_value = .7; fac.inputs[3].default_value = alpha * .55; fac.inputs[4].default_value = alpha; L(nz.outputs["Fac"], fac.inputs[0])
    acc = fac.outputs[0]
    for ax in ("X", "Z" if name.startswith("wall") else "Y"):
        a = N.new("ShaderNodeMath"); a.operation = "ABSOLUTE"; L(sep.outputs[ax], a.inputs[0])
        mr = N.new("ShaderNodeMapRange"); mr.interpolation_type = "SMOOTHSTEP"; mr.inputs[1].default_value = .5; mr.inputs[2].default_value = .18; L(a.outputs[0], mr.inputs[0])
        mu = N.new("ShaderNodeMath"); mu.operation = "MULTIPLY"; L(acc, mu.inputs[0]); L(mr.outputs[0], mu.inputs[1]); acc = mu.outputs[0]
    mx = N.new("ShaderNodeMixShader"); L(acc, mx.inputs[0]); L(tr.outputs[0], mx.inputs[1]); L(em.outputs[0], mx.inputs[2]); L(mx.outputs[0], N["Material Output"].inputs["Surface"])
    if name.startswith("wall"): v = [(x - w / 2, y, z - d / 2), (x + w / 2, y, z - d / 2), (x + w / 2, y, z + d / 2), (x - w / 2, y, z + d / 2)]
    else: v = [(x - w / 2, y - d / 2, z), (x + w / 2, y - d / 2, z), (x + w / 2, y + d / 2, z), (x - w / 2, y + d / 2, z)]
    o = S.obj(name, v, [(0, 1, 2, 3)], m, smooth=False); o.visible_shadow = False
    return o


def shaft(x_top, z_top, x_bot, z_bot, y, w, strength=.16, col="FFD890"):
    m = bpy.data.materials.new("shaft"); m.use_nodes = True; t = m.node_tree; N = t.nodes; L = t.links.new
    N.remove(N["Principled BSDF"])
    tr = N.new("ShaderNodeBsdfTransparent"); em = N.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (*lin(col), 1)
    uv = N.new("ShaderNodeAttribute"); uv.attribute_name = "edge"
    mu = N.new("ShaderNodeMath"); mu.operation = "MULTIPLY"; mu.inputs[1].default_value = strength; L(uv.outputs["Fac"], mu.inputs[0]); L(mu.outputs[0], em.inputs["Strength"])
    ad = N.new("ShaderNodeAddShader"); L(tr.outputs[0], ad.inputs[0]); L(em.outputs[0], ad.inputs[1]); L(ad.outputs[0], N["Material Output"].inputs["Surface"])
    v = []; e = []
    for x, z, k in ((x_top, z_top, .7), (x_bot, z_bot, 1.3)):
        for u, a in ((-.5, 0), (0, 1), (.5, 0)): v.append((x + u * w * k, y, z)); e.append(a)
    o = S.obj("shaft", v, [(0, 1, 4, 3), (1, 2, 5, 4)], m, smooth=False); o.visible_shadow = False
    o.data.attributes.new("edge", "FLOAT", "POINT").data.foreach_set("value", e)


# ------------------------------------------------------------------ the near shore of the lake (g1, e1b, e2b)
LAKE_Z = -.18


def shore_h(x, y):
    edge = 3.2 + .7 * noise.noise((x * .35, 1.0, 0))
    return .04 * noise.noise((x * .8, y * .8, .2)) - .7 * S.smooth01((y - edge) / 1.2)


def lake(y_far=60.0):
    grass = speckle(mat("shore", "B07E28", .95, clay=False), ("8A5A1E", "B9852A", "D2A43E"), 2.6)
    grid("shoreg", -16, 16, -7, 6, .2, shore_h, grass)
    water = mat("water", "B9C9C6", .03, metal=1.0, clay=False)
    t = water.node_tree; N = t.nodes; L = t.links.new; b = N["Principled BSDF"]
    tc = N.new("ShaderNodeTexCoord"); mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (.4, 1.6, 1); L(tc.outputs["Object"], mp.inputs["Vector"])
    nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 1.4; L(mp.outputs[0], nz.inputs["Vector"])
    bu = N.new("ShaderNodeBump"); bu.inputs["Strength"].default_value = .12; bu.inputs["Distance"].default_value = .08; L(nz.outputs["Fac"], bu.inputs["Height"]); L(bu.outputs["Normal"], b.inputs["Normal"])
    S.obj("lake", [(-300, 3.0, LAKE_Z), (300, 3.0, LAKE_Z), (300, y_far + 1, LAKE_Z), (-300, y_far + 1, LAKE_Z)], [(0, 1, 2, 3)], water, smooth=False)
    far = mat("farland", "8A5A2E", 1.0, clay=False)
    xs = [-260 + i * 4 for i in range(131)]
    v = [(x, y_far, LAKE_Z - .1) for x in xs] + [(x, y_far + 5, LAKE_Z + .6 + .9 * abs(noise.noise((x * .09, 3, 0)))) for x in xs] + [(x, y_far + 60, -.3) for x in xs]
    n = len(xs)
    S.obj("farshore", v, [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(2) for i in range(n - 1)], far)
    rng = random.Random(12)
    for i in range(90):
        x = rng.uniform(-48, 48)
        S.pine(x, y_far + rng.uniform(2, 14), rng.uniform(.9, 1.9), i % 3, z=.4)
