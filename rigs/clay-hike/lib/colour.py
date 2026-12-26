"""The film's colour set (golden) on top of mood.py."""
import bpy, sys, os, math, time, importlib.util
from mathutils import Vector

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
P = os.path.join(HERE, "mood.py")
spec = importlib.util.spec_from_file_location("mood", P); M = importlib.util.module_from_spec(spec); spec.loader.exec_module(M)
S = M.S
OPT, SHOT = "natural", "1"
LIME = "D4FF3F"

# material name (or name prefix) -> colour. Anything not listed keeps the natural colour.
COL = {
    "golden": dict(
        hillm="A8481F", farground="B4792A", ridge0="9C4426", ridge1="C28328", ridge2="9C4426", ridge3="C28328", ridge4="9C4426",
        pine0="8A2F17", pine1="B0561A", pine2="80601A", trunk="4E2A1A", rock_="A08C76", peb="E6D3AE",
        tuftm0="B98022", tuftm1="DDAC36", tuftm2="A9581F", petal0="F6E8C6", petal1="D4471A", petal2="7E2A26", stem="8A6A1E",
        jacket="F4E7C6", trousers="23343A", bag="0E6E73", flap="0A5459", strap="3A231C", hat="0E6E73", band="F4E7C6",
        roll="C0551F", boot="4A2717", sole="2E1A12", wood="6B341C", tent="C2501F"),
    "candy": dict(
        hillm="6CC3BC", farground="9ADBB9", ridge0="79C6BE", ridge1="A6DCCB", ridge2="79C6BE", ridge3="A6DCCB", ridge4="79C6BE",
        pine0="3FA79E", pine1="5CBBAA", pine2="8BD0B6", trunk="C98F93", rock_="B9A2E0", peb="E7C9EC",
        tuftm0="63C49A", tuftm1="9BE0B8", tuftm2="BCE9A8", petal0="FFF4EC", petal1="FFC46B", petal2="F58BB0", stem="63C49A",
        jacket="F2557A", trousers="6663A8", bag="9C83D6", flap="7F68BC", strap="5A4A82", hat="FFCF70", band="FFF4E8",
        roll="FFF0DC", boot="C9735E", sole="8E5560", hair="5E3A52", wood="C5877A"),
    "ink": dict(
        hillm="2A2D32", farground="24272B", ridge0="17191D", ridge1="2E3136", ridge2="17191D", ridge3="2E3136", ridge4="17191D",
        pine0="121317", pine1="1E2024", pine2="0B0C0E", trunk="0B0C0E", rock_="5A5E64", peb="C9CBC7",
        tuftm0="33373D", tuftm1="50555C", tuftm2="24272C", petal0="F1F2F0", petal1="A9ABA8", petal2="73767A", stem="3A3E44",
        jacket="F1F2F0", trousers="55595F", bag="3C4046", flap="2A2D32", strap="0B0C0E", hat="B9BBB8", band=LIME,
        roll="DCDDD9", boot="33363B", sole="0B0C0E", hair="0B0C0E", skin="D9D3CB", wood="3B332C"),
}
GRASS = {"golden": ("A86F20", "C08A2C", "D6A73C"), "candy": ("7FCFA6", "96DCB2", "B6E8C0"), "ink": ("1C1F23", "272B30", "363A40")}
SOIL = {"golden": ("E3CD9E", "EFDDB4", "F7EBCB"), "candy": ("F2DCC0", "FBEAD0", "FFF4E0"), "ink": ("7F827F", "9C9F9B", "BCBEBA")}
# sky: horizon, top, glow colour, strength factor
SKY = {
    "golden": {"1": ("F6DFAE", "6FA3A0", "FFC873", 1.0), "2": ("9BA39B", "3E5A60", None, 1.0), "3": ("F4A45C", "1F5A66", "FFAA4A", 1.0)},
    "candy": {"1": ("FFDCCB", "F6A9C4", "FFE3C4", 1.15), "2": ("BBA6D4", "73609E", None, 1.3), "3": ("F7A99C", "5F4E9E", "FFC09A", .85)},
    "ink": {"1": ("F1F2F0", "B9BBB8", "FFFFFF", 1.25), "2": ("6C7076", "24272C", None, 1.3), "3": ("43464C", "0B0C0E", "6A625A", .8)},
}

_mat, _sky, _sun, _lamp, _ground, _arm = S.mat, S.sky, S.sun, S.lamp, M.ground_material, M.Hiker.arm


def lookup(name):
    t = COL.get(OPT)
    if not t: return None
    if name in t: return t[name]
    for p in ("rock_", "peb", "tent"):
        if name.startswith(p) and p in t and not (p == "tent" and name == "tentdark"): return t[p]
    return None


def mat(name, hexcol, *a, **k):
    new = name not in S.MATS
    if OPT != "natural" and name in ("flagcloth", "knob"): hexcol = LIME
    m = _mat(name, lookup(name) or hexcol, *a, **k)
    if new and OPT != "natural" and (name in ("flagcloth", "knob") or (OPT == "ink" and name == "band")):
        b = m.node_tree.nodes["Principled BSDF"]                      # a little own light, so lime stays lime in any weather
        b.inputs["Emission Color"].default_value = (.55, 1.0, .0, 1); b.inputs["Emission Strength"].default_value = dict(golden=.34, candy=.46, ink=.44)[OPT] if name != "band" else .5
        if name != "band": b.inputs["Specular IOR Level"].default_value = 0
    return m


def ground_material():
    if OPT == "natural": return _ground()
    m = S.mat("ground", GRASS[OPT][1], .95, spec=.15)
    t = m.node_tree; N = t.nodes; L = t.links.new; b = N["Principled BSDF"]
    att = N.new("ShaderNodeAttribute"); att.attribute_name = "path"
    edge = N.new("ShaderNodeMapRange"); edge.inputs[1].default_value = .35; edge.inputs[2].default_value = .55; L(att.outputs["Fac"], edge.inputs[0])
    grass, _ = S.noise_colour(m, list(zip((.36, .5, .64), GRASS[OPT])), 1.8)
    soil, tc = S.noise_colour(m, list(zip((.38, .5, .62), SOIL[OPT])), 6.0)
    x = N.new("ShaderNodeMix"); x.data_type = "RGBA"; L(edge.outputs[0], x.inputs[0]); L(grass, x.inputs[6]); L(soil, x.inputs[7]); L(x.outputs[2], b.inputs["Base Color"])
    n = N.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 15; n.inputs["Detail"].default_value = 3; L(tc.outputs["Object"], n.inputs["Vector"])
    bu = N.new("ShaderNodeBump"); bu.inputs["Strength"].default_value = .45; bu.inputs["Distance"].default_value = .045
    L(n.outputs["Fac"], bu.inputs["Height"]); L(bu.outputs["Normal"], b.inputs["Normal"])
    return m


def light_col(col, name):
    """Light colour per option. The fire lamp stays warm everywhere."""
    if OPT == "natural" or name == "firelamp": return col
    r, g, b = col; lum = .2126 * r + .7152 * g + .0722 * b
    if OPT == "ink": return (lum / max(lum, .6),) * 3 if lum < 1 else (1, 1, 1)
    if OPT == "golden":
        return (1.0, .70, .34) if r > b else (.55, .90, .92)      # warm key, teal fill
    return (1.0, .86, .80) if r > b else (.86, .80, 1.0)           # candy: pink key, lilac fill


def sun(az, el, energy, col=(1.0, .95, .86), angle=2.0, name="sun"):
    if OPT == "candy" and SHOT == "2": energy *= 1.8
    if OPT == "candy" and SHOT == "3": energy *= .7
    if OPT == "ink" and SHOT == "2": energy *= 2.4
    return _sun(az, el, energy, light_col(col, name), angle, name)


def lamp(kind, loc, energy, col, size, to=(0, 0, 0), name="l"):
    if OPT == "ink" and name == "rim": energy *= (2.4, 4.0, 1.6)[int(SHOT) - 1]
    if OPT == "ink" and name == "firelamp": energy *= 1.5
    if OPT == "candy" and name == "firelamp": energy *= 1.7
    return _lamp(kind, loc, energy, light_col(col, name), size, to, name)


def sky(horizon="CFE4F2", top="5C9DD8", strength=.75, glow=None, glow_col="FFE7B0", glow_amp=6.0, glow_pow=90):
    if OPT != "natural":
        h, t, g, f = SKY[OPT][SHOT]
        horizon, top, glow_col, strength = h, t, g or glow_col, strength * f
        if g is None: glow = None
    return _sky(horizon, top, strength, glow, glow_col, glow_amp, glow_pow)


def straps(self):
    """One loop each side: pack top, over the shoulder, down the chest, round under the arm, back into the pack. No loose end."""
    K = M.mats()
    for sx in (-1, 1):
        pts = [Vector((sx * x, y, z)) for x, y, z in ((.13, -.17, .47), (.14, -.02, .545), (.145, .125, .45), (.148, .163, .31), (.158, .138, .20),
                                                      (.186, .058, .13), (.192, -.04, .10), (.165, -.125, .09), (.12, -.19, .085))]
        b = S.Blob()
        for p0, p1 in zip(pts, pts[1:]): b.capsule(p0, p1, .019, .019)
        b.make("shoulderstrap", K["strap"], .009, self.up, 1)


def arm(self, s, target, elbow_dir):
    """curious-a only: the far hand rests on the rock with a bent elbow instead of pushing at arm's length."""
    if SHOT == "1" and s == 1:
        bpy.context.view_layer.update()
        rock = max((o for o in bpy.context.scene.collection.objects if o.name.startswith("rock")), key=lambda o: o.dimensions.x)
        sh = self.world(self.upper((.21, 0, 1.08))); mw = rock.matrix_world; n3 = mw.to_3x3()
        best = None; near = 9.0
        for v in rock.data.vertices:
            w = mw @ v.co; d = (w - sh).length; near = min(near, d)
            if d < .50 and -.08 < w.z - sh.z < .24:
                score = -abs(d - .43) * 2 + (w.z - sh.z) * .5 - w.y * .25      # bent elbow first, then high and camera side
                if best is None or score > best[0]: best = (score, w, (n3 @ v.normal).normalized(), d)
        if best:
            _, w, n, d = best
            target = self.local(w + n * .055); elbow_dir = (.15, -.25, -1)
            print(f"@@ hand rests {(w + n * .055 - sh).length:.2f} m from the shoulder, rock nearest {near:.2f}, at {tuple(round(c, 2) for c in w)}", flush=True)
        else:
            print(f"@@ hand: nearest rock {near:.2f} m, kept as it was", flush=True)
    return _arm(self, s, target, elbow_dir)


S.mat, S.sky, S.sun, S.lamp, S.ground_material = mat, sky, sun, lamp, ground_material
M.Hiker.arm, M.Hiker.shoulder_straps = arm, straps
