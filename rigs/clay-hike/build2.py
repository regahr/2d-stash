"""The film: three stage worlds in film time, everything keyed in one go, then drawn.
  blender -b --factory-startup --python-exit-code 1 -P build2.py -- OUTDIR SAMPLES A,B,C
Draws into OUTDIR/A, OUTDIR/B, OUTDIR/C. env: RANGES="C:270-500" (film picture numbers; "A:15-16,60-61" also works), STEP,
FULL=1 (1080x1920, 32 samples; else 360x640), CHECK_ONLY=1 (build, key and check, draw nothing), CYCLES_DEVICE (CUDA|METAL)."""
import json, math, os, random, sys, time
import bpy
from mathutils import Vector as V, Matrix, Quaternion, noise

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import build as B1
import act2 as F
import act as A

ST, W, H, R, K, S, D, M, TS = B1.ST, B1.W, B1.H, B1.R, B1.K, B1.S, B1.D, B1.M, B1.TS
P_ = ST.P_
PI = math.pi
GONE = R.GONE
s01, pulse, win = H.s01, H.pulse, H.win
moved, lin = B1.moved, ST.lin
OFF = (0, 0, -90)
STAGE = dict(A=(0, 105), B=(105, 277), C=(262, 1062))          # job 7: B and C overlap round 9.0 for the rock wipe; the film is 35.4 s


def ex_cam(st, T):
    """Past its own end (or before its start) a stage's camera goes on as it was moving."""
    if st == 'B' and T >= H.ROCK - 1e-4: a, b, t0 = H.cam(H.ROCK - 1e-4), H.cam(H.ROCK - 1e-4 - 1 / 30), H.ROCK
    elif st == 'C' and T < H.ROCK: a, b, t0 = H.cam(H.ROCK), H.cam(H.ROCK + 1 / 30), H.ROCK
    else: return F.cam(T)
    d = (T - t0) * 30 * (1 if st == 'B' else -1)
    return H.Cam(tuple(a.p[i] + (a.p[i] - b.p[i]) * d for i in range(3)), a.yaw + (a.yaw - b.yaw) * d, a.pitch + (a.pitch - b.pitch) * d, a.fov + (a.fov - b.fov) * d)
SHOW, HIDE = (1, 1, 1), GONE
_rz = lambda a: Quaternion((0, 0, 1), a)

# ------------------------------------------------------------------ light states: (sky top and horizon, cloud dark and light, how much cloud, strength, glow colour, glow az, glow amount, exposure, suns)
SHORE = ("F4DCA8", "77A8A4", "2A2F3A", "9AA2AA", 0., .95, "FFD08A", -40, 1.2)
LIGHT = dict(
    shore=SHORE + (.05, ((-62, 22, 4.2, (1., .76, .44)), (140, 35, .9, (.75, .86, 1.)))),
    gold=("E8B864", "7E9C96", "7E8A92", "C6CCCA", 0., 1.0, "000000", 0, 0., .20, ((52, 48, 5.6, (1., .76, .42)), (-150, 30, 1.0, (.75, .85, 1.)))),
    gray=("7E8A92", "C6CCCA", "7E8A92", "C6CCCA", 1., 1.05, "000000", 0, 0., .05, ((35, 38, 2.6, (1., .92, .80)), (-160, 20, 1.4, (.95, .82, .66)))),
    storm=("2A2F3A", "9AA2AA", "2A2F3A", "9AA2AA", 1., 1.0, "000000", 0, 0., .30, ((-115, 30, 1.6, (.70, .80, 1.)), (80, 35, 4.2, (.80, .90, 1.)), (-20, 30, 1.0, (.80, .84, 1.)), (-170, 14, .7, (1., .86, .7)))),
    slide=("E0BC8C", "5E8490", "2A2F3A", "9AA2AA", 0., 1.0, "FFC873", -60, 1.2, .05, ((-60, 30, 4.0, (1., .78, .48)), (140, 35, 1.0, (.65, .82, 1.)))),
    clear=SHORE + (.05, ((-62, 22, 4.2, (1., .76, .44)), (140, 35, .9, (.75, .86, 1.)), (-30, 35, 1.2, (1., .82, .56)))),
    late=SHORE + (.05, ((-62, 22, 4.2, (1., .76, .44)), (140, 35, .9, (.75, .86, 1.)), (-30, 35, 1.0, (1., .80, .52)), (70, 14, 2.4, (1., .66, .34)))),
    dusk=("17324A", "8A5E60", "17324A", "8A5E60", 1., .95, "000000", 0, 0., .10, ((-75, 7, 3.6, (1., .56, .24)), (150, 40, .5, (.55, .72, 1.)))),
    fire=("F4A45C", "1F5A66", "17324A", "8A5E60", 0., .90, "FFAA4A", -35, 1.2, .15, ((-70, 14, 2.6, (1., .66, .32)), (-160, 34, .6, (.55, .76, .9)))))
# face light: (energy, colour, size, side, up, back)
FACE = dict(shore=(30, (1., .88, .70), 1.2, -1., 1., 2.2), gold=(34, (1., .84, .60), 1.2, -1., 1., 2.2), gray=(190, (.98, .95, .90), 2.0, -1.5, 1.5, 6.), storm=(52, (.95, .94, .92), 1.4, -.9, .2, 2.4),
            slide=(40, (1., .9, .76), 1.4, -1., 1., 2.2), clear=(32, (1., .90, .74), 1.2, -.7, .8, 1.2), late=(34, (1., .9, .70), 1.2, -1., 1., 2.2), dusk=(20, (1., .72, .48), 1.2, -1., 1., 2.2), fire=(14, (1., .66, .40), 1.0, 1., .4, 1.8))
HAZEK = dict(shore="A", gold="B", gray="B2", storm="storm", slide="slide", clear="clear", late="clear", dusk="eve", fire="eve")
KEYS = dict(A=[(0, "shore")], B=[(0, "gold"), (6.0, "gold"), (7.4, "gray")],
            C=[(0, "storm"), (11.9, "storm"), (12.9, "slide"), (14.4, "slide"), (15.6, "clear"), (20.0, "clear"), (21.2, "late"), (24.6, "late"), (25.6, "dusk"), (26.2, "dusk"), (26.85, "fire")])


def weights(st, p):
    K_ = KEYS[st]
    i = 0
    while i + 1 < len(K_) and K_[i + 1][0] <= p: i += 1
    if i + 1 >= len(K_): return {K_[i][1]: 1.}
    (a, n1), (b, n2) = K_[i], K_[i + 1]
    if n1 == n2: return {n1: 1.}
    u = s01((p - a) / (b - a)); return {n1: 1 - u, n2: u}


def mixc(w, pick): return tuple(sum(k * pick(n)[i] for n, k in w.items()) for i in range(3))


class Sky:
    """One world whose numbers are set for each picture: no switch, one smooth curve."""

    def __init__(s):
        w = bpy.data.worlds.new("film"); bpy.context.scene.world = w; w.use_nodes = True; t = w.node_tree; N = t.nodes; L = t.links.new; bg = N["Background"]
        w.cycles.sampling_method = "NONE"                            # a soft sky: nothing to bake again when its numbers change
        tc = N.new("ShaderNodeTexCoord"); sep = N.new("ShaderNodeSeparateXYZ"); L(tc.outputs["Generated"], sep.inputs[0])
        mr = N.new("ShaderNodeMapRange"); mr.inputs[1].default_value = -.02; mr.inputs[2].default_value = .45; L(sep.outputs["Z"], mr.inputs[0])
        s.grad = N.new("ShaderNodeMix"); s.grad.data_type = "RGBA"; L(mr.outputs[0], s.grad.inputs[0])
        mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1, 1, 2.6); L(tc.outputs["Generated"], mp.inputs["Vector"])
        nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 2.4; nz.inputs["Detail"].default_value = 6; nz.inputs["Roughness"].default_value = .6; L(mp.outputs[0], nz.inputs["Vector"])
        r = N.new("ShaderNodeValToRGB"); e = r.color_ramp.elements; e[0].position, e[1].position = .40, .68; L(nz.outputs["Fac"], r.inputs[0]); s.ramp = r
        s.mix = N.new("ShaderNodeMix"); s.mix.data_type = "RGBA"; L(s.grad.outputs[2], s.mix.inputs[6]); L(r.outputs[0], s.mix.inputs[7])
        s.dot = N.new("ShaderNodeVectorMath"); s.dot.operation = "DOT_PRODUCT"; L(tc.outputs["Generated"], s.dot.inputs[0])
        pw = N.new("ShaderNodeMath"); pw.operation = "POWER"; pw.use_clamp = True; L(s.dot.outputs["Value"], pw.inputs[0]); pw.inputs[1].default_value = 8
        s.glow = N.new("ShaderNodeVectorMath"); s.glow.operation = "SCALE"; L(pw.outputs[0], s.glow.inputs["Scale"])
        add = N.new("ShaderNodeVectorMath"); L(s.mix.outputs[2], add.inputs[0]); L(s.glow.outputs[0], add.inputs[1]); L(add.outputs[0], bg.inputs["Color"]); s.bg = bg

    def set(s, w, dim=1.):
        horizon = mixc(w, lambda n: lin(LIGHT[n][0])); top = mixc(w, lambda n: lin(LIGHT[n][1]))
        s.grad.inputs[6].default_value = (*horizon, 1); s.grad.inputs[7].default_value = (*top, 1)
        e = s.ramp.color_ramp.elements
        e[0].color = (*mixc(w, lambda n: lin(LIGHT[n][2])), 1); e[1].color = (*mixc(w, lambda n: lin(LIGHT[n][3])), 1)
        s.mix.inputs[0].default_value = sum(k * LIGHT[n][4] for n, k in w.items())
        s.glow.inputs[0].default_value = mixc(w, lambda n: tuple(c * LIGHT[n][8] for c in lin(LIGHT[n][6])))
        az = sum(k * LIGHT[n][7] for n, k in w.items()); s.dot.inputs[1].default_value = S.sun_dir(az, 14)
        s.bg.inputs["Strength"].default_value = dim * sum(k * LIGHT[n][5] for n, k in w.items())


def dim_at(st, p): return 1. - .35 * s01((p - 27.0) / 2.0) if st == "C" else 1.


# ------------------------------------------------------------------ mud on the slope
def shade_set():
    """A soft dark patch under each planted boot on the rock, lying along the slope."""
    m = bpy.data.materials.new("shade"); m.use_nodes = True; t = m.node_tree; N = t.nodes; L = t.links.new; N.remove(N["Principled BSDF"])
    tr = N.new("ShaderNodeBsdfTransparent"); df = N.new("ShaderNodeBsdfDiffuse"); df.inputs["Color"].default_value = (0., 0., 0., 1); mx = N.new("ShaderNodeMixShader")
    at = N.new("ShaderNodeAttribute"); at.attribute_name = "soft"; mu = N.new("ShaderNodeMath"); mu.operation = "MULTIPLY"; mu.inputs[1].default_value = .82; L(at.outputs["Fac"], mu.inputs[0])
    L(mu.outputs[0], mx.inputs[0]); L(tr.outputs[0], mx.inputs[1]); L(df.outputs[0], mx.inputs[2]); L(mx.outputs[0], N["Material Output"].inputs["Surface"])
    out = []
    for feet in F.FEET_R7.P:
        for land, lift, x, y, d, z, ang in feet:
            fx, fy = math.sin(math.radians(d)), math.cos(math.radians(d)); c, q = math.cos(ang), math.sin(ang)
            def pt(a, b):                                             # a along the sole from its middle, b across it
                along = .07 + a; return (x + fx * along * c + fy * b, y + fy * along * c - fx * b, z + .022 + along * q + .006)
            n = 28; v = [pt(0, 0)]; soft = [1.]
            for r, k in ((.62, .9), (1., 0.)):
                for i in range(n): v.append(pt(.19 * r * math.cos(2 * math.pi * i / n), .125 * r * math.sin(2 * math.pi * i / n))); soft.append(k)
            faces = [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)] + [(1 + i, 1 + n + i, 1 + n + (i + 1) % n, 1 + (i + 1) % n) for i in range(n)]
            o = S.obj("shade", v, faces, m); o.data.attributes.new("soft", "FLOAT", "POINT").data.foreach_set("value", soft); o.visible_shadow = False
            out.append((o, land, lift))
    return out


class Slide:
    def __init__(s):
        obs = bpy.context.scene.collection.objects
        s.slab = [o for o in obs if o.name.split(".")[0] in ("slab", "sliplip") and o.parent is None]
        s.gap = obs.get("gap"); s.groove = obs.get("groove")
        s.bridge = [o for o in obs if o.name.startswith("bridge_")]; s.shade = shade_set()
        plants = [(p[2], p[3]) for feet in H.FEET_W.P for p in feet] + [H.last(-.30, -.13)[:2], H.last(.42, .13)[:2], H.last(.0)[:2]]
        s.clods = []
        for o in [o for o in obs if o.name.split(".")[0] == "clod" and o.parent is None]:
            x, y = o.location.x, o.location.y; along, side = H.near(x, y)
            if along > H.S_STOP + .3 or any(math.hypot(x - a, y - b) < .34 for a, b in plants): bpy.data.objects.remove(o)      # no lump where a boot goes; the pile is made below
            else: s.clods.append((o, tuple(o.location), along))
        if s.groove:
            s.co = [v.co.copy() for v in s.groove.data.vertices]; s.row_s = [.9 + .08 * (i // 9) for i in range(len(s.co))]
        wet = B1.relief(S.mat("mudwet", "4A2C18", .55, clay=False), ("2E1A0C", "4E3018", "6A4426"), (7, 7, 7))
        wet.node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = .22
        # the pile before his boots: one pushed, wet sheet of mud, not stones
        nu, na = 44, 20
        s.uv = [(-.62 + 1.24 * i / nu, -.22 + .50 * j / na) for j in range(na + 1) for i in range(nu + 1)]
        faces = [(j * (nu + 1) + i, j * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i) for j in range(na) for i in range(nu)]
        soft = W.speckle(S.mat("softmud", "8A5C36", .55, clay=False), ("6B4228", "8A5C36", "A4764A"), 5.0)
        soft.node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = .3
        me = bpy.data.meshes.new("pile"); me.from_pydata([(0, 0, -9)] * len(s.uv), [], faces); me.materials.append(soft)
        for p in me.polygons: p.use_smooth = True
        s.pile = bpy.data.objects.new("pile", me); obs.link(s.pile)
        rg = random.Random(31)

        def lump(r, sq):
            before = set(obs)
            S.Blob().ball((0, 0, 0), r, (1.25, .9, sq), 14, 9).ball((r * .9, r * .2, -r * .1), r * .55, (1.3, .7, sq)).ball((-r * 1.1, -r * .1, 0), r * .35, (1.8, .6, sq)).make("fly", soft, r * .16, None, 2, loc=(0, 0, -9))
            return B1.top_new(before)[0]
        # ruling 5: at 15.50 the mud goes on without him
        s.fly = []
        for i in range(40):
            size = rg.uniform(.025, .06); up = rg.uniform(2.4, 3.4); fwd = rg.uniform(1.0, 1.6); side = rg.choice((-1, 1)); fan = math.radians(rg.uniform(8, 35))
            s.fly.append((lump(size, .6), size, up, fwd * math.cos(fan), side * fwd * math.sin(fan), side * rg.uniform(.30, .55), rg.uniform(.66, .86), Quaternion((0, 0, 1), rg.uniform(0, 6.3))))
        s.spray = [(lump(rg.uniform(.022, .045), .7), tb, rg.choice((-1, 1)), rg.uniform(.15, .8), rg.uniform(.5, 1.6), rg.uniform(0, .3)) for tb, k in H.BUMPS + [(H.HOP[1], 2.0)] for _ in range(8)]

    def pile_at(s, p):
        """The pile's points at plan time p."""
        if p < 13.2 or H.HOP[0] - .02 < p < H.HOP[1]: s.pile.hide_render = True; return
        s.pile.hide_render = False
        q = min(p, H.STOP); base = H.slide_at(q)[0] + .98
        amp = .05 + .07 * s01((q - 13.2) / 1.0) + .30 * s01((q - 14.9) / .6); after = s01((p - H.STOP) / .22)
        x0, y0 = H.way(base); h = math.radians(H.heading(base)); ca, sa = math.cos(h), math.sin(h)
        co = []
        for u, a in s.uv:
            across = max(0., 1 - (u / .62) ** 2); along = max(0., 1 - ((a - .02) / .24) ** 2) if a < .02 else max(0., 1 - ((a - .02) / .26) ** 2)
            n1 = noise.noise((u * 5 + q * 1.3, a * 9 - q * 4, 1.0)); n2 = noise.noise((u * 14, a * 17 - q * 7, 2.0))
            lane = s01((abs(u) - .22) / .14)                        # the middle flies off at the stop: a lane stays open for his boots
            hi = amp * across * along * (1 + .30 * n1 + .08 * n2)
            lumps = .050 * math.exp(-((abs(u) - .42) / .12) ** 2) * along * (1 + .2 * n1)            # later: two low soft lumps, one each side
            hi = hi * (1 - after) + lumps * after
            curl = .10 * s01((q - 14.9) / .6) * along * across * (1 - after)
            av = a + curl; x = x0 + u * ca + av * sa; y = y0 - u * sa + av * ca
            co.append((x, y, H.rise(base + av) + hi - .012))
        me = s.pile.data; me.vertices.foreach_set("co", [c for v in co for c in v]); me.update()

    def key(s, p, table):
        go = H.slide_at(H.GO); here = H.slide_at(min(p, 12.98)); (x0, y0), (x1, y1) = H.way(go[0]), H.way(here[0])
        for o in s.slab:
            if p < H.GO: moved(o, table, (0, 0, W.LIP_DROP - .09 * s01((p - H.SAG) / .18) - (W.LIP_DROP - .09) * s01((p - 11.86) / .12)))          # job 7: a hand's drop with him on it; the rest as it goes
            elif p < 12.98: moved(o, table, (x1 - x0, y1 - y0, here[1] - go[1]))
            else:
                u = p - 12.98; moved(o, table, (x1 - x0, y1 - y0, here[1] - go[1] - 2.0 * u), s=SHOW if u < .28 else HIDE)
        if s.gap: moved(s.gap, table, (0, 0, 0), s=SHOW if p >= H.SAG else HIDE)
        u = max(0., p - H.SAG)                                         # job 7: the rock between ridge and ledge breaks off with the crack; gone at 12.00
        for o in s.bridge: moved(o, table, (0, 0, -24. * u * u), s=SHOW if p < H.GO - 1 / 60 else HIDE)
        for o, land, lift in s.shade: moved(o, table, (0, 0, H.sag(p)), s=SHOW if land - 1 / 60 <= p < min(lift, H.GO - 1 / 60) else HIDE)
        now = H.slide_at(min(max(p, H.GO), H.STOP))[0]
        for o, at, along in s.clods: moved(o, table, at, s=SHOW if p >= H.GO and now > along + .15 else HIDE)
        for o, size, up, fx, fy, land_side, land_far, q0 in s.fly:
            u = p - H.STOP
            if u < .02: moved(o, table, (0, 0, -9), s=HIDE); continue
            tmax = 2 * up / 9.81 * .98; tfly = min(u, tmax)
            start = .66 + .2 * size * 10 * .5; far = start + fx * tfly * .9; side = land_side * (.45 + .55 * s01(tfly / .45)) + fy * tfly * .3
            x, y, _ = H.last(min(far, 1.62), side); z = H.rise(H.S_STOP + far) + (max(size * .35, .08 + up * tfly - 4.905 * tfly * tfly) if u < tmax else .004)
            if u < tmax:                                             # stretched along its flight
                vel = V((fx, fy, up - 9.81 * tfly)); d_ = H.last(1.) ; qv = V((1, 0, 0)).rotation_difference(V((vel.x * d_[0] - vel.y * d_[1], vel.x * d_[1] + vel.y * d_[0], vel.z)).normalized())
                k_ = 1 + .13 * vel.length
                moved(o, table, (x, y, z), qv, (k_, 1.0, .85))
            else:                                                    # it splats and stays
                spl = s01((u - tmax) / .08); moved(o, table, (x, y, z), q0, (1.3 + .7 * spl, 1.2 + .5 * spl, .5 - .36 * spl))                     # wet mud lands flat
        for o, tb, side, far, up, late in s.spray:
            u = p - tb - late * .12
            if u < 0 or u > .45 or H.HOP[0] <= p < H.HOP[1]: moved(o, table, (0, 0, -9), s=HIDE); continue
            at = H.slide_at(tb)[0] - .1 - 1.0 * min(u, .4) * late; x, y = H.way(at); h = math.radians(H.heading(at)); w = side * (.34 + far * s01(u / .4))
            moved(o, table, (x + w * math.cos(h), y - w * math.sin(h), H.rise(at) + up * u * (1 - u / .4)))

    def now(s, p):
        s.pile_at(p)
        if s.groove:
            head = H.slide_at(min(max(p, H.GO), H.STOP))[0]; lim = -9 if p < H.GO else head - .15 if p < H.STOP else H.S_STOP + .35
            s.groove.data.vertices.foreach_set("co", [c for v, at in zip(s.co, s.row_s) for c in (v.x, v.y, v.z - (1.5 if at > lim else 0.))]); s.groove.data.update()


# ------------------------------------------------------------------ flying leaves: places from plain formulas
def leaf_set(n, seed):
    src = D.leaf_src(); rg = random.Random(seed); out = []
    for i in range(n):
        o = bpy.data.objects.new("fleaf", src[i % len(src)].data); bpy.context.scene.collection.objects.link(o); out.append((o, [rg.random() for _ in range(8)]))
    return out


def leaves_woods(t, leaves, table, bursts):
    for i, (o, r) in enumerate(leaves):
        size = .05 + .045 * r[0]
        if i < len(bursts):                                         # three boots throw 14 leaves each, knee high
            t0, x = bursts[i]; u = t - t0
            if u < 0: moved(o, table, (0, 0, -9), s=GONE); continue
            v = min(u, .85 + .3 * r[1]); z = max(.015, (1.6 + 1.2 * r[2]) * v - 2.4 * v * v)
            moved(o, table, (x + (r[3] - .3) * 1.5 * v, (r[4] - .5) * 1.2 * v, z), Quaternion((r[5], r[6], .4), 9 * v * r[7] + r[1]).normalized(), (size,) * 3)
        else:                                                       # single leaves fall from side to side
            z = 3.2 - ((t * .5 + r[1] * 3.2) % 3.2); x = -1.5 + 6.5 * r[2] + .18 * math.sin(3 * t + 9 * r[3]); y = -1.2 + 3.4 * r[4]
            moved(o, table, (x, y, z), Quaternion((1, r[5], .2), 2.2 * t + 7 * r[6]).normalized(), (size,) * 3)


def leaves_storm(p, leaves, table, him):
    for o, r in leaves:
        if p >= 11.9: moved(o, table, (0, 0, -9), s=GONE); continue
        x = him[0] - 4 + ((8 * p + 8 * r[0]) % 8); y = him[1] - 1.5 + 3 * r[1]; z = him[2] + .2 + 2.6 * r[2] + .3 * math.sin(7 * p + 9 * r[3])
        moved(o, table, (x, y, z), Quaternion((r[4], 1, r[5]), 14 * p + 6 * r[6]).normalized(), (.035 + .03 * r[7],) * 3)


# ------------------------------------------------------------------ one stage
def record(fn, store):
    def wrapped(*a, **k):
        out = fn(*a, **k); store.append((out, a)); return out
    return wrapped


def rock_patch():
    """Round 2: a piece of the near cut face of stage C (world.py cutfrontr), lean removed, 3.0 x 6.0 m scaled by 1/6. One sheet, no hole."""
    nu, nz = 150, 280; v = []
    for k in range(nz + 1):
        z = -3. + 6. * k / nz
        for i in range(nu + 1):
            s_ = -.5 + 3.0 * i / nu; edge = .24 * noise.noise((s_ * 3.1, 7.0 if k == 0 else 2.0, 0)) if k in (0, nz) else 0.
            d = noise.voronoi((s_ * 1.4, z * 1.1, 5.0))[0]; cr = max(0., 1 - (d[1] - d[0]) / .12)
            out = min(.36, .34 * noise.noise((s_ * 1.3, z * .9, 80.0)) - .24 * cr + .14 * noise.noise((s_ * 3.6, z * 3.0, 9.0)) + .05 * noise.noise((s_ * 11, z * 9, 4.0)))
            v.append((s_ - 1.0, -out, z + edge))
    w_ = nu + 1
    faces = [(k * w_ + i, k * w_ + i + 1, (k + 1) * w_ + i + 1, (k + 1) * w_ + i) for k in range(nz) for i in range(nu)]
    m = W.speckle(S.mat("cutfrontw", "605850", .95, spec=.1), ("3E3832", "58514A", "746C62"), 1.6)
    m = m.copy(); m.name = "wetjoin"; b_ = m.node_tree.nodes["Principled BSDF"]; b_.inputs["Roughness"].default_value = .52; b_.inputs["Specular IOR Level"].default_value = .26
    o = S.obj("joinface", v, faces, m, smooth=True); o.data.set_sharp_from_angle(angle=math.radians(46))
    return o


def mud_look(mud, soft):
    for nd, _full in mud:
        for lk in nd.outputs[0].links:
            n = lk.to_node
            if n.bl_idname == "ShaderNodeMix":
                if n.data_type == "RGBA": n.inputs[7].default_value = (*lin("9A6C44" if soft else "6E4628"), 1)
                else: n.inputs[3].default_value = .62 if soft else .38
            elif n.bl_idname == "ShaderNodeBump": n.inputs["Strength"].default_value = .2 if soft else .8


def steam_set():
    """Job 7: a little steam off the mug while he drinks, gone before the logo."""
    m = bpy.data.materials.new("steam"); m.use_nodes = True; t = m.node_tree; N = t.nodes; L = t.links.new; N.remove(N["Principled BSDF"])
    tr = N.new("ShaderNodeBsdfTransparent"); em = N.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (*lin("CBBFB2"), 1); em.inputs["Strength"].default_value = .5
    mx = N.new("ShaderNodeMixShader"); lw = N.new("ShaderNodeLayerWeight"); inv = N.new("ShaderNodeMapRange"); inv.inputs[1].default_value = 0.; inv.inputs[2].default_value = .9; inv.inputs[3].default_value = .17; inv.inputs[4].default_value = 0.
    L(lw.outputs["Facing"], inv.inputs[0]); L(inv.outputs[0], mx.inputs[0]); L(tr.outputs[0], mx.inputs[1]); L(em.outputs[0], mx.inputs[2]); L(mx.outputs[0], N["Material Output"].inputs["Surface"])
    out = []
    for i in range(12):
        before = set(bpy.context.scene.collection.objects); S.Blob().ball((0, 0, 0), 1., (1, 1, 2.8), 14, 10).make("steamp", m, .09, None, 0, loc=(0, 0, -9)); o = B1.top_new(before)[0]; o.visible_shadow = False
        out.append(o)
    return out


def steam_key(steam, T7, P, table):
    amt = s01((T7 - 30.65) / .35) * s01((31.78 - T7) / .3)
    top = K.solve(P)[0]["mug"].at((0, 0, .08)) if amt > 0 else None
    for i, o in enumerate(steam):
        u = (T7 * 1.1 + i / len(steam)) % 1.
        sz = (.006 + .010 * u) * amt * min(1., u * 4.) * min(1., (1. - u) * 2.)
        if sz < .002: moved(o, table, (0, 0, -9), s=GONE); continue
        moved(o, table, (top[0] + (.004 + .022 * u) * math.sin(7. * u - 3. * T7), top[1], top[2] + .02 + .21 * u), s=(sz, sz, sz))


def dust_set():
    """A small puff where the bag lands after the first try."""
    m = bpy.data.materials.new("dust"); m.use_nodes = True; t = m.node_tree; N = t.nodes; L = t.links.new; N.remove(N["Principled BSDF"])
    tr = N.new("ShaderNodeBsdfTransparent"); df = N.new("ShaderNodeBsdfDiffuse"); df.inputs["Color"].default_value = (*lin("C9A37A"), 1); mx = N.new("ShaderNodeMixShader"); mx.inputs[0].default_value = .45
    L(tr.outputs[0], mx.inputs[1]); L(df.outputs[0], mx.inputs[2]); L(mx.outputs[0], N["Material Output"].inputs["Surface"])
    rg = random.Random(61); out = []
    for i in range(26):
        before = set(bpy.context.scene.collection.objects); S.Blob().ball((0, 0, 0), 1., (1, 1, .7), 12, 8).make("dustp", m, .09, None, 0, loc=(0, 0, -9)); o = B1.top_new(before)[0]; o.visible_shadow = False
        a = rg.uniform(-.2, PI + .2); out.append((o, a, rg.uniform(.35, .85), rg.uniform(.05, .30), rg.uniform(.035, .075)))
    return out


def dust_key(dust, T7, P, table):
    u = T7 - 20.45
    fr = K.solve(P)[0]["bag"].p if 0 <= u < .42 else (0, 0, 0)
    for o, a, far, up, size in dust:
        if not 0 <= u < .42: moved(o, table, (0, 0, -9), s=GONE); continue
        k = 1 - (1 - min(1., u / .34)) ** 2; x, y, _ = H.K.add(fr, (0, 0, 0))
        x += math.cos(a) * far * k * .75; y -= math.sin(a) * far * k * .35 - .1
        sz = size * (.5 + 1.1 * k) * (1 - s01((u - .24) / .18))
        moved(o, table, (x, y, .03 + up * k), s=(sz, sz, sz) if sz > .004 else GONE)


def under_log():
    """Job 7: the mountain goes on down behind the gap into a misty valley; a dark ridge with pines stands behind the small pines."""
    obs = bpy.context.scene.collection.objects
    goal = obs.get("goal"); cx, cy, base, high, rad = H.MOUNT["B"]
    for v in goal.data.vertices:                                   # the foot of the slope runs on down, unevenly, instead of ending on a level ring
        q = math.hypot(v.co.x - cx, v.co.y - cy) / rad
        if q > .62:
            k = s01((q - .62) / .38); v.co.z -= k * (13. + 5. * noise.noise((v.co.x * .09, v.co.y * .09, 2.0))) + k * 1.6 * noise.noise((v.co.x * .35, v.co.y * .35, 5.0))
    goal.data.update()

    def drop(x, y):
        q = math.hypot(x - cx, y - cy) / rad
        if q <= .62 or q > 1.1: return 0.                          # only the slope itself: the floor, its grass and the near path stay
        k = s01((q - .62) / .38); return k * (13. + 5. * noise.noise((x * .09, y * .09, 2.0))) + k * 1.6 * noise.noise((x * .35, y * .35, 5.0))
    ledge = obs.get("ledge")
    for v in (ledge.data.vertices if ledge else []): v.co.z -= drop(v.co.x, v.co.y)          # the path, its stones and its lanterns go down with the slope
    if ledge: ledge.data.update()
    for o in [o for o in obs if o.parent is None and o.name.split(".")[0] in ("farlantern", "lpeb", "lrock") or (o.parent is None and o.data and o.type == "MESH" and o.data.name.startswith(("tuft", "lpeb")) and o.location.z > -40)]:
        o.location.z -= drop(o.location.x, o.location.y)
    W.LAMPS[:] = [((p[0], p[1], p[2] - drop(p[0], p[1])), size) for p, size in W.LAMPS]
    bpy.context.view_layer.update()
    gone = [o for o in obs if o.type == "MESH" and o.parent is None and not o.name.startswith(("lpeb", "ledge", "goal", "ridge", "wall")) and math.hypot(o.location.x - cx, o.location.y - cy) / rad < 1.05 and o.location.y > 40. and max(o.dimensions) < rad * .07]          # specks of growth that only read as dots in the air
    for o in gone: bpy.data.objects.remove(o)                       # nothing hangs in the air where the ground has moved away
    src = [o for o in obs if o.name.startswith("pinesrc") and o.parent is None]
    rg = random.Random(77)
    def ridge(name, y, x0, x1, top, amp, col, n=60):
        v = []
        for i in range(n + 1):
            x = x0 + (x1 - x0) * i / n; z = top + amp * noise.noise((x * .28, y, 1.0)) + amp * .45 * noise.noise((x * .9, y, 3.0))
            v += [(x, y, z), (x, y - 2.5, -40.)]
        o = S.obj(name, v, [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(n)], S.mat(name, col, .98, clay=False), smooth=False)
        for k in range(int((x1 - x0) * .9)):
            x = rg.uniform(x0, x1); z = top + amp * noise.noise((x * .28, y, 1.0)) + amp * .45 * noise.noise((x * .9, y, 3.0))
            S.pine(x, y - .3, rg.uniform(.34, .68), k % 3, z=z - .45)
    floor = obs.get("floor")
    for m in (floor.data.materials if floor else []):                # seen from below through the gap its underside drew a flat pointed sliver
        t = m.node_tree; out = next(n for n in t.nodes if n.bl_idname == "ShaderNodeOutputMaterial"); src = out.inputs["Surface"].links[0].from_socket
        g = t.nodes.new("ShaderNodeNewGeometry"); tr = t.nodes.new("ShaderNodeBsdfTransparent"); mx = t.nodes.new("ShaderNodeMixShader")
        t.links.new(g.outputs["Backfacing"], mx.inputs[0]); t.links.new(src, mx.inputs[1]); t.links.new(tr.outputs[0], mx.inputs[2]); t.links.new(mx.outputs[0], out.inputs["Surface"])
    ridge("ridge_near", 16.5, -14., 26., -3.3, .9, "2E1F28")
    ridge("ridge_far", 27., -20., 36., -2.3, 1.2, "58414C")
    for i, (y, z, d, a) in enumerate(((4.0, -8.6, 9.0, .92), (10.0, -6.4, 6.0, .75), (14.5, -4.8, 3.6, .55), (22., -3.0, 3.2, .45))):          # soft mist, thickest at the bottom of the gap; the tree tips come out of it
        P_.mist("wall_soft%d" % i, z, 6.0, y, 60., d, "A9A1AB", a)


def step_check(sc, f0, n, rows, times, man):
    """Job 7: film 9.0 to 12.0, every planted sole against what is really under it (rays straight down from 12 points of each sole)."""
    def mine(o): return o.name.startswith(("shade", "steam", "dust", "drop")) or o in man or (o.parent is not None and (o.parent in man or o.parent.parent in man))
    worst_hang, worst_sink, worst_slide, both_air, last, bad = -9., 9., 0., [], {}, []
    for F_ in range(270, 361):
        f = F_ - f0
        if not 0 <= f < n: continue
        sc.frame_set(f); p = rows[f][1]; P = times[f][1]; fr = K.solve(P)[0]
        if p >= 11.87: continue                                    # from here the ledge goes
        hid = [o for o in sc.collection.objects if mine(o) and not o.hide_viewport]
        for o in hid: o.hide_viewport = True                       # rays look past him to what he stands on
        dg = bpy.context.evaluated_depsgraph_get()
        line, air = [], 0
        for i, s in enumerate("LR"):
            a, ang, d, planted = F.FEET_R7.at(i, p)
            if p >= 11.6: planted = F.FEET_R7.at(i, 11.59)[3]
            if not planted: air += 1; line.append(f"{s} in the air"); last.pop(s, None); continue
            gaps = []
            for x in (-.05, 0., .05):
                for y in (-.055, .02, .10, .19):
                    w = fr["boot" + s].at((x, y, -.126)); o_ = V((w[0], w[1], w[2] + .25)); z = None
                    ok, loc, _nor, _i, ob, _m = sc.ray_cast(dg, o_, V((0, 0, -1)), distance=60.)
                    if ok: z = loc.z
                    gaps.append(999. if z is None else (w[2] - z) * 100)
            lo, hi = min(gaps), max(gaps); hang = sum(g > 3.0 for g in gaps)
            worst_hang = max(worst_hang, lo); worst_sink = min(worst_sink, lo)
            line.append(f"{s} nearest {lo:+.1f} cm, farthest {hi:+.1f}, {hang}/12 over 3 cm")
            if lo > 1.0 or hang > 3: bad.append((F_, s, round(lo, 1), hang))
            at = fr["boot" + s].p; at = (at[0], at[1], at[2] - H.sag(p))
            if s in last and p < 11.6: worst_slide = max(worst_slide, math.dist(at, last[s]) * 100)
            last[s] = at
        if air > 1: both_air.append(F_)
        for o in hid: o.hide_viewport = False
        if F_ % 3 == 0: print("@@ step", F_, f"{F_ / 30:.2f}", "|", " | ".join(line), flush=True)
    print("@@ steps: the sole point nearest the ground, worst hover %.1f cm, deepest %.1f cm; worst slide of a planted boot %.2f cm; pictures with both boots up %s; bad %d %s" % (worst_hang, worst_sink, worst_slide, both_air[:6], len(bad), bad[:12]), flush=True)


def build(st):
    start = time.time(); B1.new_scene(); sc = bpy.context.scene
    f0, f1 = STAGE[st]; n = f1 - f0; more = 1 if st in "AB" else 0
    nears, fars = [], []
    W.LN.FINE = True
    LB, LF = W.LN.build, W.LN.far
    W.LN.build, W.LN.far = record(LB, nears), record(LF, fars)
    B1._stage = B1._stage
    if st == "A":
        c = H.cam(.6); yaw = -math.radians(c.yaw); W.stage_a(c, yaw, .6)
    elif st == "B":
        c = H.cam(7.1); yaw = -math.radians(c.yaw)
        W.GAP_CAMS = [c, H.cam(5.2)]
        clear = [(H.cam(t), H.man(t, "B")["p"]) for t in (4.6, 5.0, 5.2, 5.4, 5.7, 6.0)]

        def pine_ok(x, y, s):
            """No near fir behind him or his hat from 4.6 to 6.0 (P03: trunks, sunbeams, mountain)."""
            for cm, p in clear:
                a, b = cm.at((x, y, 1.0 * s)), cm.at((p[0], p[1], 1.0))
                if a and b and abs(a[0] - b[0]) < 420 + 260 * s: return False
            return True
        W.PINE_OK = pine_ok
        heads = [(H.cam(t), H.man(t, "B")["p"]) for t in (3.6, 4.0, 4.3, 4.6, 5.0)]

        def bough_ok(x, y, z):
            """No bough right behind his face 3.6 to 5.0: the trunks stay, the leaves part."""
            for cm, p in heads:
                a, b = cm.at((x, y, z)), cm.at((p[0], p[1], 1.25))
                if a and b and math.hypot(a[0] - b[0], a[1] - b[1]) < 330: return False
            return True
        W.BOUGH_OK = bough_ok
        W.B7 = True                                                # not W.FILM: that lights the mountain's top and turns it pink
        W.stage_b(c, yaw, 7.1)
        under_log()
        for xt, xb, y, w, k in ((2.4, 1.6, .5, .7, .20), (.6, -1.0, 2.2, .7, .18), (4.0, 2.8, 4.6, 1.0, .13)): P_.shaft(xt + .8, 6.0, xb, 0.0, y, w, k)
        floor = sc.collection.objects.get("floor")
        for v_ in floor.data.vertices:
            if v_.co.y < -2.9:
                v_.co.y += .34 * noise.noise((v_.co.x * 2.3, 1.0, 0)) + .12 * noise.noise((v_.co.x * 7.0, 2.0, 0)); v_.co.z -= .09 * max(0., noise.noise((v_.co.x * 4.0, 5.0, 0)))
        S.obj("edgefill", [(x_, y_, z_) for x_ in (-30., H.EDGE_L - .02) for y_ in (-3.36, -2.9) for z_ in (-.55, -.035)],
              [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], S.mat("edgedark", "2A180C", .98, clay=False), smooth=False)   # no sky through the ragged edge
        rr = random.Random(29); rootm = S.mat("hangroot", "3A2414", .95, clay=False); lsrc = D.leaf_src(); brown = S.mat("brk2", "5A3218", .95, clay=False)
        x = -.6
        while x < H.EDGE_L:                                          # ragged lumps break the line of the edge; roots and dead leaves hang from it
            r = rr.uniform(.05, .15); o_ = W.rock(x, -3.4 + rr.uniform(-.14, .06), -.02 - rr.uniform(0, .14), r, 700 + int(x * 50)); o_.data.materials.clear(); o_.data.materials.append(brown if rr.random() < .6 else rootm)
            x += rr.uniform(.08, .2)
        for i in range(16):
            x = rr.uniform(-.4, H.EDGE_L - .1); y = -3.52; z = -.03; bl = S.Blob(); w_ = rr.uniform(.018, .034)
            for k in range(5):
                nx, ny, nz = x + rr.uniform(-.09, .09), y - rr.uniform(0, .04), z - rr.uniform(.07, .14)
                bl.capsule((x, y, z), (nx, ny, nz), w_, w_ * .72); x, y, z, w_ = nx, ny, nz, w_ * .72
            bl.make("hroot", rootm, .008, None, 0)
        for i in range(90):
            o_ = bpy.data.objects.new("hleaf", lsrc[i % len(lsrc)].data); sc.collection.objects.link(o_)
            o_.location = (rr.uniform(-.6, H.EDGE_L), -3.5 - rr.uniform(0, .12), .04 - rr.uniform(0, 1.0) ** 2 * .8); o_.rotation_euler = (rr.uniform(1.0, 2.2), rr.uniform(-.8, .8), rr.uniform(0, 6.3)); k = rr.uniform(.05, .1); o_.scale = (k, k, k)
        rg = random.Random(17); earth = S.mat("brk", "4A2A16", .95, clay=False)
        for i in range(70):                                          # the floor ends in broken earth, not in a box
            u = rg.random(); x, y = (H.EDGE_L - rg.uniform(-.06, .5), rg.uniform(-3.5, -3.1)) if i < 45 else (H.EDGE_L - rg.uniform(-.05, .25), rg.uniform(-3.3, -.4))
            r = rg.uniform(.06, .2); o_ = W.rock(x, y, -.04 - rg.random() * .5 * (i < 45) - r * .4, r, 500 + i); o_.data.materials.clear(); o_.data.materials.append(earth)          # the helper gives every boulder one gray
    else:
        c = H.cam(15.9); yaw = -math.radians(c.yaw); W.FILM = True
        W.B7_ROCK = True
        W.stage_c(c, yaw, 15.6, "clear", lip="sag")
    W.LN.build, W.LN.far = LB, LF
    sky = Sky()
    suns = {}
    for name in {n_ for _, n_ in KEYS[st]}: suns[name] = [(S.sun(az, el, 0., col, 6), e) for az, el, e, col in LIGHT[name][10]]
    fl = bpy.data.lights.new("face", "AREA"); face_lamp = bpy.data.objects.new("face", fl); sc.collection.objects.link(face_lamp); face_lamp.rotation_mode = "QUATERNION"
    bl = bpy.data.lights.new("rim", "AREA"); rim = bpy.data.objects.new("rim", bl); sc.collection.objects.link(rim); rim.rotation_mode = "QUATERNION"
    goal = [m for m in bpy.data.materials if m.name.split(".")[0] == "goal"]
    mix_nodes = [next(nd for nd in m.node_tree.nodes if nd.bl_idname == "ShaderNodeMixShader") for m in goal]
    haze_col = [next(nd for nd in m.node_tree.nodes if nd.bl_idname == "ShaderNodeEmission") for m in goal]
    # ---- snail
    snail, snail_stop, cr = None, None, None
    obs = sc.collection.objects

    def snail_group(pid, t, cm):
        before = set(obs); ST.snails(pid, t, cm); new = B1.top_new(before)
        e = bpy.data.objects.new("snailmove", None); obs.link(e)
        for o in new:
            if not o.name.startswith("sstone"): o.parent = e
        return e, new
    extras = {}
    if st == "A": snail = snail_group("P01", .6, H.cam(.6))[0]
    if st == "C":
        cm = H.cam(23.8); e, new = snail_group("P13", 23.8, cm); extras["snail13"] = e; cr = (cm.r[0], cm.r[1], 0.)
        extras["snail15"] = snail_group("P15", 27.9, H.cam(27.9))[0]
    # ---- the lanterns of the last stage
    near1, eve, day, mount_mats, evelights = None, [], [], [], []
    if st == "C":
        for obj_, a in nears:
            x, y = a[1][0], a[1][1]
            if math.hypot(x - H.FLAG[0], y - H.FLAG[1]) < .1: near1 = obj_
            else: day.append(obj_["root"])
        for num in (2, 3, 4):
            x, y = W.EVE_FLAGS[num]; z = max(.10 * max(0., y - 5.) ** 1.15, -.035)
            made = LB(W.kit(), (x, y, z), W.ARM, s=1.0, number=str(num), glow=1.0, face=math.radians(18), light=True); eve.append(made["root"])
            if made["lamp"]: evelights.append((made["lamp"], made["lamp"].data.energy))
        for o, _ in near1["glass"]:
            m = o.data.materials[0].copy(); o.data.materials.clear(); o.data.materials.append(m)
            for nd in m.node_tree.nodes:
                if nd.bl_idname == "ShaderNodeMapRange": mount_mats += [(nd.inputs[3], nd.inputs[3].default_value), (nd.inputs[4], nd.inputs[4].default_value)]
                elif nd.bl_idname == "ShaderNodeEmission" and not nd.inputs["Strength"].links: mount_mats.append((nd.inputs["Strength"], nd.inputs["Strength"].default_value))
        S.ground_h = lambda x, y: 0.0
        before = set(obs); M.ACTIVE.add("glowing-fire"); S.fire(H.FIREPIT[0], H.FIREPIT[1], True); fire = B1.top_new(before)
        for o in [o for o in set(obs) - before if o.type == "LIGHT"]: bpy.data.objects.remove(o)          # its own lamp would burn all day
        fire = [o for o in obs if o not in before and o.parent is None]
        flames = [o for o in set(obs) - before if o.name.startswith("flame")]
        pl = bpy.data.lights.new("fireflick", "POINT"); pl.color = (1., .5, .18); pl.shadow_soft_size = .15
        flick = bpy.data.objects.new("fireflick", pl); obs.link(flick); flick.location = (H.FIREPIT[0], H.FIREPIT[1], .45)
        dark = S.mat("print", "3A2416", .35, clay=False)
        prints = []
        for side, feet in enumerate(H.FEET_W.P):
            for p in feet:
                if not 20.4 <= p[0] < 23.4: continue
                d = math.radians(p[4]); x, y = p[2] + .05 * math.sin(d), p[3] + .05 * math.cos(d)
                before = set(obs); S.Blob().ball((0, 0, 0), .10, (.85, 1.45, .10), 18, 8).make("print", dark, .008, None, 0, loc=(x, y, .012))
                o = B1.top_new(before)[0]; o.rotation_euler = (0, 0, -d); prints.append((o, (x, y, .012), p[1] + .05 if p[1] < 90 else p[0] + .5))
        slide = Slide()
        storm_leaves = leaf_set(24, 41)
    else:
        slide = None
    if st == "B":
        woods_leaves = leaf_set(72, 29)
        bursts = [(t0, x) for t0, x in ((5.32, 2.66), (5.51, 3.14), (5.70, 3.60)) for _ in range(14)]
    dust = dust_set() if st == "C" else []
    steam = steam_set() if st == "C" else []
    # ---- the man
    R.W.clear(); R.MOV.clear(); R.hiker_parts()
    part, straps, mug, hands = R.W["part"], R.W["straps"], R.W["mug"], R.W["hands"]
    mud = []
    if st == "C": ST.muddy(list(hands.values()), 1.0, "6E4628"); mud = B1.muddy_nodes()
    cam = bpy.data.cameras.new("c"); co = bpy.data.objects.new("c", cam); obs.link(co); sc.camera = co
    cam.sensor_fit = "VERTICAL"; cam.sensor_height = 36; cam.clip_end = 2000; co.rotation_mode = "QUATERNION"
    join = None
    if st in "AB":                                                   # the trunk, the same place before the lens in both
        cj = H.cam(H.TREE - 1e-6 if st == "A" else H.TREE); p = V(cj.p) + V(cj.f) * .54
        bark = B1.relief(S.mat("joinbark", "6A4424", .9, clay=False), ("241206", "5A3418", "9A6A38"), (38, 38, 5))
        S.lathe("jointrunk", [(.18, -3.0), (.18, 4.0)], bark, 28, None, loc=(p.x, p.y, p.z), wob=.06, seed=3)
        S.lamp("AREA", tuple(V(cj.p) - V(cj.r) * .5 + V(cj.u) * .3), 2.5, (1.0, .80, .52), .4, tuple(p))
    if False:                                                       # job 7: the rock is laid over the finished pictures
        join = rock_patch()
        sl = bpy.data.lights.new("rockside", "AREA"); sl.size = .12; sl.color = (1., .86, .68); side_lamp = bpy.data.objects.new("rockside", sl); obs_ = sc.collection.objects; obs_.link(side_lamp); side_lamp.rotation_mode = "QUATERNION"
    # ---- every picture's numbers
    table, lens, rows, meta, times = {}, [], [], {}, []
    energies = {}
    for f in range(n + more):
        T7 = (f0 + f) / 30
        if st == "A": T = inside = min(T7, f1 / 30 - 1e-4); c = F.cam(T); P, kind = F.pose_for(T)
        elif st == "B": T = T7; inside = min(T7, H.ROCK - 1e-4); c = ex_cam(st, T7); P, kind = F.pose_for(inside)
        else:
            T = F.old_time(T7); inside = max(T, H.ROCK); c = ex_cam(st, T)
            if 19.2 <= T7 < 21.25: P, kind = F._clear_boots(F.getup7(T7), 19.19), {}
            else: P, kind = F.pose_for(inside)
        p = F.plan(inside); fr = K.solve(P)[0]
        times.append((T7, P, c))
        if p >= H.SWAP: P, kind, fr = camp(T, P)
        over = P["hat_free"] is None and P["hat_back"] < 0
        for name, o in part.items():
            g = fr[name]
            if over and name in ("eyes", "browL", "browR"): moved(o, table, OFF, R.quat(g.R), GONE)
            else: moved(o, table, g.p, R.quat(g.R), g.s)
        up = fr["upper"]; moved(straps, table, up.p, R.quat(up.R), GONE if P.get("bag_world") else SHOW)
        mg = fr["mug"]; moved(mug, table, mg.p, R.quat(mg.R), mg.s if "mug_R" in P else GONE)
        for side in "LR":
            k_, g = kind.get(side, fr["kind" + side]), fr["hand" + side]; q = R.quat(g.R)
            for name, o in hands.items():
                if name.endswith(side): moved(o, table, g.p, q, SHOW if name == k_ else GONE)
        moved(co, table, c.p, B1.cam_q(c)); lens.append(18 / math.tan(math.radians(c.fov / 2)))
        w = weights(st, p)
        fp = V(fr["head"].at(K.HD)); e = colr = None
        E = sum(k * FACE[n_][0] for n_, k in w.items()); col = mixc(w, lambda n_: FACE[n_][1]); size = sum(k * FACE[n_][2] for n_, k in w.items())
        side_, up_, back = (sum(k * FACE[n_][i] for n_, k in w.items()) for i in (3, 4, 5))
        lp = fp - V(c.f) * back + V(c.r) * side_ + V((0, 0, up_))
        moved(face_lamp, table, lp, (fp - lp).to_track_quat("-Z", "Y"))
        rp = fp + V(c.f) * .6 + V(c.r) * 1.6 + V((0, 0, .8)); moved(rim, table, rp, (fp - rp).to_track_quat("-Z", "Y"))
        energies.setdefault(face_lamp, []).append(E); energies.setdefault(rim, []).append(40 * w.get("storm", 0.))
        for name, lst in suns.items():
            for o, full in lst: energies.setdefault(o, []).append(full * w.get(name, 0.))
        if join is not None:
            u = 6.0 * (H.ROCK - T)
            if abs(u) < 2.0:
                jp = V(c.p) + V(c.f) * .60 + V(c.u) * u
                moved(join, table, jp, Matrix(((c.r[0], c.f[0], c.u[0]), (c.r[1], c.f[1], c.u[1]), (c.r[2], c.f[2], c.u[2]))).to_quaternion(), (1 / 6,) * 3)
            else: moved(join, table, OFF, _rz(0), (1 / 6,) * 3)
            jp_ = V(c.p) + V(c.f) * .60; lq = V(c.p) + V(c.f) * .34 - V(c.r) * .55 + V(c.u) * .12
            moved(side_lamp, table, lq, (jp_ - lq).to_track_quat("-Z", "Y")); energies.setdefault(side_lamp, []).append(2.2 if 8.86 <= T <= 9.11 else 0.)
        if st == "A" and snail: v_ = .008 * T; moved(snail, table, (v_ * math.cos(.6), v_ * math.sin(.6), 0))
        if st == "B":
            leaves_woods(inside, woods_leaves, table, bursts)
        if st == "C":
            slide.key(p, table)
            leaves_storm(p, storm_leaves, table, P["root_p"])
            # ruling 3: it comes in from the right edge after the laugh, and stops as his hand closes
            u = .45 - .18 * max(0., min(2.5, T - 22.0))
            moved(extras["snail13"], table, (cr[0] * u, cr[1] * u, 0), s=SHOW if 22.0 <= T and p < H.SWAP + .2 else GONE)
            moved(extras["snail15"], table, (0, 0, 0), s=SHOW if p >= H.SWAP + .2 else GONE)
            for o in day: moved(o, table, o.location, s=SHOW if p < H.PEAK else GONE)
            for o in eve: moved(o, table, o.location, s=SHOW if p >= H.PEAK else GONE)
            sw = near1["swing"]; base = near1.setdefault("z0", sw.location.z)
            u_ = T - 24.5; ang = .012 * math.sin(2.1 * T) + (.11 * math.exp(-u_ / .9) * math.sin(2 * PI * 1.0 * u_) if u_ > 0 else 0.)          # it swings when his hand takes the post
            moved(sw, table, (sw.location.x, sw.location.y, base + (.13 if p >= H.PEAK else 0)), Quaternion((0, 1, 0), ang))
            lit = p >= H.SWAP - .05
            for o in fire: moved(o, table, o.location, s=SHOW if lit else GONE)
            fl_ = 1 + .14 * math.sin(T * 23.0) + .09 * math.sin(T * 41.0 + 2)
            for i, o in enumerate(flames): moved(o, table, o.location, s=(1, 1, 1 + .16 * math.sin(T * 19 + i * 2.1) + .08 * math.sin(T * 31 + i)))
            for li, full in evelights: energies.setdefault(li, []).append(full if p >= H.PEAK else 0.)
            energies.setdefault(flick, []).append(30 * fl_ * s01((p - 25.6) / 1.2) if lit else 0.)
            for o, at, when in prints: moved(o, table, at, s=SHOW if p >= when else GONE)
        rows.append((T, p, w))
        if st == "C": dust_key(dust, T7, P, table); steam_key(steam, T7, P, table)
    ex = [(cam, cam, "lens", lens)] + [(o.data, o.data, "energy", v) for o, v in energies.items()]
    fl.size, bl.size = 1.2, .8
    B1.key_all(table, ex, n + more)
    for o, v in energies.items():
        o.data.color = (1., 1., 1.) if o.type != "LIGHT" else o.data.color
    bl.color = (.55, .70, 1.0)
    print("@@ keyed", st, len(table), "things", n, "pictures", round(time.time() - start, 1), flush=True)

    face_cols = {n_: FACE[n_][1] for _, n_ in KEYS[st]}

    had = {}

    def fresh(key, value):
        if had.get(key) == value: return False
        had[key] = value; return True

    def before_frame(scene, *_):
        T, p, w = rows[min(scene.frame_current, len(rows) - 1)]
        light = (tuple((k, round(v, 3)) for k, v in w.items()), round(dim_at(st, p), 3))
        if fresh("light", light): sky.set(w, dim_at(st, p)); fl.color = mixc(w, lambda n_: face_cols[n_])
        if st == "B" and fresh("softmist", light[0]):
            c_ = mixc(w, lambda n_: lin("C4A88C" if n_ == "gold" else "A9A4AE"))
            for m in bpy.data.materials:
                if m.name.startswith("wall_soft"):
                    for nd in m.node_tree.nodes:
                        if nd.bl_idname == "ShaderNodeEmission": nd.inputs["Color"].default_value = (*c_, 1)
        fade = sum(k * W.HAZE[HAZEK[n_]][1] for n_, k in w.items()); hc = mixc(w, lambda n_: lin(W.HAZE[HAZEK[n_]][0]))
        if fresh("haze", light[0]):
            for nd, em in zip(mix_nodes, haze_col): nd.inputs[0].default_value = fade; em.inputs["Color"].default_value = (*hc, 1)
        sc.view_settings.exposure = sum(k * LIGHT[n_][9] for n_, k in w.items())
        if st == "C":
            if fresh("mud", round(min(max(p, 11.9), H.STOP + .5), 3)): slide.now(p)
            d_ = round(s01((p - 16.2) / 2.5), 3)
            if fresh("drymud", d_):
                for m in bpy.data.materials:
                    if m.name.split(".")[0] == "softmud" or m.name.startswith(("groovem", "clod", "slabm")):
                        b_ = m.node_tree.nodes.get("Principled BSDF")
                        if b_:
                            base = had.setdefault("m:" + m.name, (b_.inputs["Roughness"].default_value, b_.inputs["Specular IOR Level"].default_value))
                            b_.inputs["Roughness"].default_value = base[0] + (.94 - base[0]) * d_; b_.inputs["Specular IOR Level"].default_value = base[1] * (1 - .9 * d_)
            sunset = round(w.get("dusk", 0.), 3)
            for m in (goal if fresh("sunset", sunset) else []):
                for nd in m.node_tree.nodes:
                    if nd.bl_idname == "ShaderNodeMath" and nd.operation == "MULTIPLY" and not nd.inputs[1].links and abs(nd.inputs[1].default_value - 1) > 1e-6: nd.inputs[1].default_value = max(1e-5, .46 * sunset)
            a = .0 if p < H.GO else .45 * s01((p - 12.98) / .25) + .55 * s01((p - 13.5) / 1.6)
            a *= 1 - .55 * s01((p - H.SWAP) / .1)
            for nd, full in (mud if fresh("wet", round(a, 3)) else []):
                thr = .65 - (.65 - full) * a; soft_ = .06 if p < H.SWAP else .18; nd.inputs[1].default_value = thr - (soft_ - .06) * .5; nd.inputs[2].default_value = thr - (soft_ - .06) * .5 + soft_
            if st == "C" and fresh("mudfire", p >= H.SWAP): mud_look(mud, p >= H.SWAP)          # at the fire: soft brown like the puddle, no black spots
            k_ = round(s01((p - 26.0) / .8), 3)
            if fresh("dusky", k_): set_dusky(k_)
            g = 1 + 1.8 * s01((p - H.HAND) / .2)                       # lantern 1 burns brighter when his hand is on the post
            for sock, full in (mount_mats if fresh("glow1", round(g, 3)) else []): sock.default_value = full * g
    # at the fire the path and the far lamps go dark: a calm wall behind the last words (P15)
    dusky = []

    def rgb(h): return (*lin(h), 1)
    if st == "C":
        for m in bpy.data.materials:
            nm = m.name.split(".")[0]
            if not m.node_tree: continue
            b_ = m.node_tree.nodes.get("Principled BSDF")
            if nm == "ledge":
                for nd in m.node_tree.nodes:                           # the path keeps the haze it was built with: turn that to the dark wall's colour too
                    if nd.bl_idname == "ShaderNodeEmission": dusky.append((nd.inputs["Color"], tuple(nd.inputs["Color"].default_value), rgb("1A1218")))
                    if nd.bl_idname == "ShaderNodeMixShader": dusky.append((nd.inputs[0], nd.inputs[0].default_value, .62))
                mx = next((nd for nd in m.node_tree.nodes if nd.bl_idname == "ShaderNodeMix" and not nd.inputs[6].links and nd.inputs[0].links and nd.inputs[0].links[0].from_node.bl_idname == "ShaderNodeAttribute" and nd.inputs[0].links[0].from_node.attribute_name == "top"), None)
                if mx: dusky += [(mx.inputs[6], tuple(mx.inputs[6].default_value), rgb("23191F")), (mx.inputs[7], tuple(mx.inputs[7].default_value), rgb("271C22"))]
                for lk in list(b_.inputs["Emission Strength"].links):          # its own light, turned down at the fire through one factor
                    mu = m.node_tree.nodes.new("ShaderNodeMath"); mu.operation = "MULTIPLY"; m.node_tree.links.new(lk.from_socket, mu.inputs[0]); mu.inputs[1].default_value = 1.
                    m.node_tree.links.remove(lk); m.node_tree.links.new(mu.outputs[0], b_.inputs["Emission Strength"]); dusky.append((mu.inputs[1], 1., 0.))
            elif nm.startswith(("ledgeface", "ledgebank", "ledgemeadow", "lstone")) and b_:
                dusky.append((b_.inputs["Base Color"], tuple(b_.inputs["Base Color"].default_value), rgb("1E161C"))); dusky.append((b_.inputs["Emission Strength"], b_.inputs["Emission Strength"].default_value, 0.))
            elif nm.startswith("lglassfar"):
                for nd in m.node_tree.nodes:
                    if nd.bl_idname == "ShaderNodeMapRange": dusky += [(nd.inputs[3], nd.inputs[3].default_value, 0.), (nd.inputs[4], nd.inputs[4].default_value, 0.)]

    farglass = [o for o in sc.collection.objects if o.type == "MESH" and o.material_slots and o.material_slots[0].material and o.material_slots[0].material.name.startswith("lglassfar")] if st == "C" else []

    def set_dusky(k):
        for o in farglass: o.pass_index = 0 if k > .4 else 1
        for sock, a_, b2 in dusky:
            sock.default_value = tuple(x + (y - x) * k for x, y in zip(a_, b2)) if isinstance(a_, tuple) else a_ + (b2 - a_) * k
    bpy.app.handlers.frame_change_pre.clear(); bpy.app.handlers.frame_change_pre.append(before_frame)

    # ---- far lamps: where each is on each picture, for the glow laid on afterwards. One view of the still world; he hides a lamp by his own outline
    sc.frame_set(0); bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
    lamps = list(W.LAMPS); seen = {}
    man_names = [o for o in (list(part.values()) + [straps, mug] + list(hands.values()))]
    for f in range(n):
        T, p, w = rows[f]; _t, P, c = times[f]; out = []
        body = []
        if p < H.SWAP:
            fr = K.solve(P)[0]
            for nm, rad in (("head", .30), ("upper", .30), ("bag", .28)):
                m = c.at(fr[nm].at((0, 0, .1)))
                if m: body.append((m[0], m[1], c.F * rad / m[2], m[2]))
        for i, (q, size) in enumerate(lamps):
            a = c.at(q)
            if not a or not (-20 < a[0] < 1100 and -20 < a[1] < 1940): continue
            if any(math.hypot(a[0] - x, a[1] - y) < r and a[2] > z for x, y, r, z in body): continue
            key_ = (i, round(c.p[0] * 2), round(c.p[1] * 2), round(c.p[2] * 2))             # asked once for each lamp and each half metre of camera
            hidden = seen.get(key_)
            if hidden is None:
                d = V(q) - V(c.p); dist = d.length; d.normalize(); o_ = V(c.p); hidden = False
                for _ in range(5):
                    hit, loc, _n, _i, ob, _m = sc.ray_cast(dg, o_, d, distance=max(0., dist - (o_ - V(c.p)).length - 1.2 * size))
                    if not hit: break
                    if ob.name.startswith(("drop", "wall", "shaft", "leaf", "fleaf", "goal", "lrock", "mpine", "mbush", "mtuft", "mmoss", "l1", "l2", "l7", "l8", "l9")) or ob.parent in man_names: o_ = loc + d * .02; continue
                    hidden = True; break
                seen[key_] = hidden
            if hidden: continue
            gain = 1.0
            if st == "A": gain += 1.6 * pulse(T, 1.55 + .075 * (len(lamps) - 1 - i), .05, .30)
            if st == "C": gain *= 1 - s01((p - 26.2) / .6)
            out.append((round(a[0] / 2, 1), round(a[1] / 2, 1), round(c.F / 2 * 1.92 * size / a[2], 1), round(gain, 2)))
        glow = dict(shore=.60, gold=.55, gray=.55, storm=.95, slide=.75, clear=.55, late=.6, dusk=.9, fire=.95)
        hd = c.at(F.K.solve(P)[0]['head'].at(K.HD))
        face = [round(hd[0]), round(hd[1]), round(c.F * .24 / hd[2])] if hd else None
        caps = None
        if st == "C" and 28.9 <= T <= 31.2:                        # the four lantern caps, for the lime light
            pts = [(H.FLAG[0], H.FLAG[1], 2.02)] + [(W.EVE_FLAGS[k][0], W.EVE_FLAGS[k][1], max(.10 * max(0., W.EVE_FLAGS[k][1] - 5.) ** 1.15, -.035) + 1.98) for k in (2, 3, 4)]
            caps = [[round(v, 1) for v in c.at(q)[:2]] for q in pts]
        meta[f0 + f] = dict(caps=caps, face=face, dots=out, glow=round(sum(k * glow[n_] for n_, k in w.items()), 3))
    if st == "C" and os.environ.get("RANGES", "").count(",") > 20: step_check(sc, f0, n, rows, times, man_names)
    return n, meta


def camp(T, P):
    """Sitting at the fire. The acting is in act2.py."""
    P = F.camp(T, P); return P, {}, K.solve(P)[0]


def draw(st, out, spp, n):
    sc = bpy.context.scene; f0 = STAGE[st][0]
    for col, mn in (("75675A", "rock_75675A"), ("8A7866", "rock_8A7866"), ("6E5F55", "rock_6E5F55")):
        if mn in S.MATS: S.MATS[mn].node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (*lin(col), 1)
    M.soft_dents()
    sc.render.engine = "CYCLES"; S.device(sc); cy = sc.cycles
    cy.samples = spp; cy.use_adaptive_sampling = True; cy.adaptive_threshold = .08; cy.use_denoising = True; cy.denoiser = "OPENIMAGEDENOISE"; cy.denoising_use_gpu = True
    cy.seed = 0; cy.max_bounces = 4; cy.transparent_max_bounces = 24; cy.sample_clamp_indirect = 4
    sc.render.resolution_x, sc.render.resolution_y = 360, 640
    sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"
    sc.render.use_persistent_data = True; sc.render.use_motion_blur = True; sc.render.motion_blur_position = "START"
    sc.render.image_settings.file_format = "JPEG"; sc.render.image_settings.quality = 93
    # the lamp glass and the metal, each as a mask
    bpy.context.view_layer.use_pass_object_index = True
    sc.use_nodes = True; t = sc.node_tree
    for nd in list(t.nodes): t.nodes.remove(nd)
    rl = t.nodes.new("CompositorNodeRLayers"); comp = t.nodes.new("CompositorNodeComposite"); t.links.new(rl.outputs["Image"], comp.inputs[0])
    for slot, idx in (("g", 1), ("k", 2)):
        idm = t.nodes.new("CompositorNodeIDMask"); idm.index = idx; idm.use_antialiasing = True; t.links.new(rl.outputs["IndexOB"], idm.inputs[0])
        fo = t.nodes.new("CompositorNodeOutputFile"); fo.base_path = out; fo.file_slots[0].path = slot; fo.format.file_format = "JPEG"; fo.format.color_mode = "BW"; fo.format.quality = 85
        fo.file_slots[0].save_as_render = False; t.links.new(idm.outputs[0], fo.inputs[0])
        fo.name = slot
    part_ = dict(p.split(":") for p in os.environ.get("RANGES", "").split(";") if p).get(st)
    spans = [tuple(map(int, x.split("-"))) for x in part_.split(",")] if part_ else [(f0, f0 + n)]
    step = int(os.environ.get("STEP", "1"))
    full = bool(os.environ.get("FULL"))
    for F_ in [x for lo, hi in spans for x in range(max(lo, f0), min(hi, f0 + n), step)]:
        f = F_ - f0; T = F_ / 30; t0 = time.time()
        sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = .50 if 11.5 <= T < 14.0 else .34
        sc.render.resolution_x, sc.render.resolution_y = (1080, 1920) if full else (360, 640)
        cy.samples = 32 if full else spp; cy.adaptive_threshold = .03 if full else .08
        sc.frame_set(f); sc.render.filepath = f"{out}/f{F_:04d}.jpg"
        bpy.ops.render.render(write_still=True)
        for slot in "gk":                                             # the file node names by the stage's own number: give it the film's
            a = f"{out}/{slot}{f:04d}.jpg"
            if os.path.exists(a): os.replace(a, f"{out}/m{slot}{F_:04d}.jpg")
        if F_ % 25 == 0: print("@@", st, F_, f"{time.time() - t0:.2f}s", flush=True)


if __name__ == "__main__":
    root, spp, stages = sys.argv[sys.argv.index("--") + 1:]
    for st in stages.split(","):
        out = os.path.join(os.path.abspath(root), st); os.makedirs(out, exist_ok=True)
        t0 = time.time(); n, meta = build(st)
        json.dump(meta, open(f"{out}/meta_{st}.json", "w"))
        if not os.environ.get("CHECK_ONLY"): draw(st, out, int(spp), n)
        print("@@ stage", st, n, f"{time.time() - t0:.1f}s", flush=True)
