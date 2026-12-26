"""Pine, ground, sky and clay surface helpers on top of scene.py."""
import bpy, sys, os, math, random, time, importlib.util
from mathutils import Vector, Matrix, noise

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
SCN = os.path.join(HERE, "scene.py")
spec = importlib.util.spec_from_file_location("scn", SCN); S = importlib.util.module_from_spec(spec); spec.loader.exec_module(S)

ACTIVE = set()
S.on = lambda w: w in ACTIVE
BASE_H, BASE_PATH_X = S.ground_h, S.path_x


# ------------------------------------------------------------------ calmer, film-strength looks
def ground_material():
    """Path weight mixes grass and soil; quiet grain only (film strength of ground-texture)."""
    m = S.mat("ground", "6FA83F", .95, spec=.15)
    t = m.node_tree; N = t.nodes; L = t.links.new; b = N["Principled BSDF"]
    att = N.new("ShaderNodeAttribute"); att.attribute_name = "path"
    edge = N.new("ShaderNodeMapRange"); edge.inputs[1].default_value = .35; edge.inputs[2].default_value = .55; L(att.outputs["Fac"], edge.inputs[0])

    def mix(fac, a, bb):
        x = N.new("ShaderNodeMix"); x.data_type = "RGBA"; L(fac, x.inputs[0]); L(a, x.inputs[6]); L(bb, x.inputs[7]); return x.outputs[2]
    grass, _ = S.noise_colour(m, [(.36, "5F9436"), (.5, "6FA83F"), (.64, "85B646")], 1.8)
    soil, tc = S.noise_colour(m, [(.38, "BD9262"), (.5, "CFA56F"), (.62, "DDBB86")], 6.0)
    L(mix(edge.outputs[0], grass, soil), b.inputs["Base Color"])
    n = N.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 15; n.inputs["Detail"].default_value = 3; L(tc.outputs["Object"], n.inputs["Vector"])
    bu = N.new("ShaderNodeBump"); bu.inputs["Strength"].default_value = .45; bu.inputs["Distance"].default_value = .045
    L(n.outputs["Fac"], bu.inputs["Height"]); L(bu.outputs["Normal"], b.inputs["Normal"])
    return m


S.ground_material = ground_material


def soft_dents():
    """Clay dents at film strength: wide, shallow finger marks, hardly any grain."""
    for m in S.CLAY:
        t = m.node_tree; N = t.nodes; L = t.links.new; b = N["Principled BSDF"]
        if b.inputs["Normal"].links: continue
        k = .5 if m.name in ("ground", "hillm") else 1.0
        tc = N.new("ShaderNodeTexCoord"); v = N.new("ShaderNodeTexVoronoi"); v.feature = "SMOOTH_F1"; v.inputs["Scale"].default_value = 7.5
        v.inputs["Smoothness"].default_value = .8; L(tc.outputs["Object"], v.inputs["Vector"])
        bu = N.new("ShaderNodeBump"); bu.inputs["Strength"].default_value = .7; bu.inputs["Distance"].default_value = .03 * k
        L(v.outputs["Distance"], bu.inputs["Height"]); L(bu.outputs["Normal"], b.inputs["Normal"])


# ------------------------------------------------------------------ the hiker, posable
def ik(a, target, l1, l2, pole, what=""):
    """Two fixed bones, one bend. pole says which way the elbow or knee points."""
    a, target = Vector(a), Vector(target)
    d = target - a; dist = d.length
    if dist > l1 + l2 + .02: print(f"@@ reach {what} short by {dist - l1 - l2:.3f}", flush=True)
    u = d.normalized(); dist = max(abs(l1 - l2) + 1e-3, min(l1 + l2 - 1e-4, dist))
    x = (l1 * l1 - l2 * l2 + dist * dist) / (2 * dist); h = math.sqrt(max(0.0, l1 * l1 - x * x))
    p = Vector(pole) - u * Vector(pole).dot(u); p.normalize()
    return a + u * x + p * h, a + u * dist


def mats():
    M = S.mat
    return dict(skin=M("skin", "E5A578", .75), jk=M("jacket", "D9452E", .85), tr=M("trousers", "2F3C58", .85), boot=M("boot", "6B452C", .85),
                sole=M("sole", "4A2F1F", .9), hair=M("hair", "3B2417", .8), hat=M("hat", "E9B93C", .85), band=M("band", "F1F2F0", .8),
                bag=M("bag", "22807A", .85), flap=M("flap", "1B625E", .85), strap=M("strap", "1D2226", .8), roll=M("roll", "C9CDBF", .9),
                buckle=M("buckle", "C9CCD2", .16, 1.0, clay=False), steel=M("steel", "B9C0C8", .14, 1.0, clay=False),
                eye=M("eye", "17110E", .25, clay=False), white=M("tooth", "F4EFE4", .5, clay=False), mouth=M("mouth", "5A1F1C", .8, clay=False))


def cup(parent, loc, rot=(0, 0, 0), k=1.15):
    K = mats(); e = S.empty("cup", loc, parent); e.rotation_euler = rot
    r, h = .078 * k, .135 * k
    prof = [(0, -h / 2), (r * .86, -h / 2), (r, -h / 2 + .015), (r, h / 2 - .004), (r + .007, h / 2 + .004), (r - .004, h / 2 + .01),
            (r - .012, h / 2 - .002), (r - .016, -h / 2 + .03), (0, -h / 2 + .03)]
    S.lathe("cup", prof, K["steel"], 40, e)
    S.torus("handle", .042 * k, .013 * k, K["steel"], e, (r + .02 * k, 0, 0), (math.pi / 2, 0, 0))
    return e


def face(head, hd, kind):
    """Small dark eyes, brows and a mouth on the clay head."""
    K = mats(); hd = Vector(hd)

    def on_head(x, z, lift=0.0):
        return hd + Vector((x, .97 * math.sqrt(max(0, .215 ** 2 - x * x - (z / .98) ** 2)) + lift, z))

    def line(pts, r, m):
        b = S.Blob()
        for a, c in zip(pts, pts[1:]): b.capsule(a, c, r, r, 10, 3)
        b.make("line", m, .004, head, 0)
    for s in (-1, 1):
        x = s * .078
        if kind == "content":       # closed, happy
            line([on_head(x - .032, .012, .004), on_head(x, .034, .006), on_head(x + .032, .012, .004)], .0095, K["eye"])
        else:
            S.Blob().ball(on_head(x, .015, -.004), .028, (1, .75, 1.2), 16, 10).make("eyeball", K["eye"], .004, head, 0)
        inner, outer = x - s * .034, x + s * .038
        zi, zo = dict(curious=(.098, .102), stubborn=(.052, .095), content=(.085, .078), joy=(.10, .092), calm=(.082, .082), grit=(.084, .091))[kind]
        line([on_head(inner, zi, .008), on_head(outer, zo, .006)], .012, K["hair"])
    if kind == "curious":
        S.torus("o", .024, .0095, K["mouth"], head, on_head(0, -.092, .0), (math.pi / 2, 0, 0))
    elif kind == "grit":
        line([on_head(-.045, -.086, .004), on_head(-.012, -.096, .006), on_head(.022, -.095, .006), on_head(.048, -.080, .004)], .0095, K["mouth"])
    elif kind == "stubborn":
        line([on_head(-.05, -.10, .004), on_head(0, -.085, .006), on_head(.05, -.10, .004)], .0095, K["mouth"])
    elif kind == "joy":                                              # a wide D-shaped laugh: flat top, round bottom
        c = on_head(0, -.066, -.012)
        o = S.Blob().ball(c, .056, (1.6, .55, 1.15), 24, 16).make("open", K["mouth"], .004, head, 0)
        for v in o.data.vertices: v.co.z = min(v.co.z, c.z)
        line([on_head(-.038, -.077, .014), on_head(0, -.078, .022), on_head(.038, -.077, .014)], .0075, K["white"])
    else:
        line([on_head(-.055, -.078, .004), on_head(-.022, -.099, .006), on_head(.022, -.099, .006), on_head(.055, -.078, .004)], .0095, K["mouth"])


class Hiker:
    """Faces +y at yaw 0. Everything above the hips tilts together (pitch forward, roll toward its right, twist).
    Feet and hands are targets in the hiker's own frame; knees and elbows are solved with fixed bone lengths."""

    def __init__(self, loc, yaw, pitch=0.0, roll=0.0, twist=0.0, pelvis=.70):
        self.yaw = yaw; self.root = S.empty("hiker", loc); self.root.rotation_euler = (0, 0, yaw)
        self.M = Matrix.Translation(loc) @ Matrix.Rotation(yaw, 4, "Z")
        self.P = Vector((0, 0, pelvis))
        self.R = (Matrix.Rotation(twist, 3, "Z") @ Matrix.Rotation(-pitch, 3, "X") @ Matrix.Rotation(roll, 3, "Y"))
        self.up = S.empty("upper", self.P, self.root); self.up.rotation_mode = "QUATERNION"; self.up.rotation_quaternion = self.R.to_quaternion()
        self.legpiv = []

    def local(self, world):
        return self.M.inverted() @ Vector(world)

    def world(self, local):
        return self.M @ Vector(local)

    def upper(self, p):
        """A point of the standing body (chest at z 1.05) after the tilt, in the hiker frame."""
        return self.P + self.R @ (Vector(p) - Vector((0, 0, .70)))

    def torso(self):
        K = mats()
        S.Blob().capsule((0, 0, 0), (0, .01, .35), .185, .215).ball((0, 0, 0), .19, (1.05, .9, .75)).capsule((-.21, 0, .38), (.21, 0, .38), .095, .095).make("torso", K["jk"], .016, self.up)

    def shoulder_straps(self):
        K = mats(); c = Vector((0, .01, .35))
        for sx in (-.14, .14):
            pts = [c + Vector(p) for p in ((sx * .95, -.18, .13), (sx * 1.05, -.03, .185), (sx * 1.08, .125, .10), (sx * 1.06, .175, -.06), (sx * .98, .10, -.13))]
            b = S.Blob()
            for p0, p1 in zip(pts, pts[1:]): b.capsule(p0, p1, .027, .027)
            b.make("shoulderstrap", K["strap"], .01, self.up, 1)

    def head(self, kind, turn=0.0, nod=0.0, tilt=0.0, hat_back=.16, hat_bend=0.0):
        K = mats()
        h = S.empty("headpiv", (0, .015, .56), self.up)
        h.rotation_euler = (nod, tilt, turn)
        hd = Vector((0, .005, .14))
        S.Blob().ball(hd, .215, (1, .97, .98)).capsule(hd + Vector((0, 0, -.22)), hd + Vector((0, 0, -.1)), .085, .085) \
            .ball(hd + Vector((-.21, .01, -.03)), .05, (.55, 1, 1.2)).ball(hd + Vector((.21, .01, -.03)), .05, (.55, 1, 1.2)).ball(hd + Vector((0, .21, -.035)), .033).make("head", K["skin"], .009, h)
        S.Blob().ball(hd + Vector((0, -.04, .01)), .222, (1, .95, .92)).ball(hd + Vector((0, -.09, -.08)), .155, (1.15, .85, .9)).make("hair", K["hair"], .012, h)
        if kind: face(h, hd, kind)
        hat = S.empty("hatpiv", hd + Vector((0, -.01, .035)), h); hat.rotation_euler = (hat_back, 0, 0)
        for o in (S.lathe("hat", [(.34, .05), (.345, .072), (.29, .095), (.235, .11), (.215, .23), (.14, .30), (0, .315)], K["hat"], 56, hat, wob=.012, seed=4),
                  S.lathe("hatunder", [(.0, .085), (.34, .05)], K["hat"], 56, hat)):
            if hat_bend:
                for v in o.data.vertices:
                    rr = math.hypot(v.co.x, v.co.y)
                    if rr > .24: v.co.z += hat_bend * ((rr - .24) / .1) * max(0.0, v.co.y / rr) ** 2
        S.torus("band", .232, .022, K["band"], hat, (0, 0, .135))
        return h

    def leg(self, s, foot, knee_dir=(0, 1, 0), foot_pitch=0.0, foot_yaw=0.0, hip=None):
        K = mats(); sx = -.13 if s == 0 else .13
        hip = Vector(hip) if hip else Vector((sx, 0, self.P.z - .04))
        knee, ankle = ik(hip, foot, .28, .27, knee_dir, f"leg{s}")
        piv = S.empty(f"leg{s}", hip, self.root); self.legpiv.append(piv)
        k, f = knee - hip, ankle - hip
        S.Blob().capsule((0, 0, 0), k, .105, .085).capsule(k, f, .085, .072).make(f"legm{s}", K["tr"], .014, piv)
        b = S.empty("bootpiv", f, piv); b.rotation_euler = (foot_pitch, 0, foot_yaw)
        S.Blob().capsule((0, -.01, -.005), (0, .14, -.05), .098, .082).capsule((0, 0, .05), (0, 0, 0), .085, .09).make(f"boot{s}", K["boot"], .012, b)
        S.rbox(f"sole{s}", (.165, .27, .048), K["sole"], .023, b, (0, .07, -.102))
        return ankle

    def arm(self, s, target, elbow_dir):
        """target = where the centre of the mitten should be."""
        K = mats(); sx = -.21 if s == 0 else .21
        sh = self.upper((sx, 0, 1.08))
        elbow, end = ik(sh, target, .25, .31, elbow_dir, f"arm{s}")     # .31 = forearm .24 plus the mitten .07
        d = (end - elbow).normalized(); wrist = elbow + d * .24
        S.Blob().capsule(sh, elbow, .09, .072).capsule(elbow, wrist, .072, .058).make(f"arm{s}", K["jk"], .012, self.root)
        S.Blob().ball(end, .074).make(f"hand{s}", K["skin"], .009, self.root, 1)
        return end

    def hang_cup(self):
        K = mats()
        hook = self.upper((.16, -.37, .74))                           # outer bottom corner of the pack
        p = hook + Vector((0, -.08, -.145))
        S.Blob().capsule(hook, p + Vector((0, .01, .12)), .013, .013).make("cuploop", K["strap"], .005, self.root, 0)
        S.torus("ring", .03, .009, K["buckle"], self.root, p + Vector((0, .01, .095)), (math.pi / 2, 0, 0))
        cup(self.root, p, (0, 0, -.5), k=1.1)

    def meshes(self):
        return [o for o in self.root.children_recursive if o.type == "MESH"]
