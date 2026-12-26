"""Set pieces (ground, cloth, sun and lamps) on top of story.py."""
import bpy, bmesh, sys, os, math, random, time, importlib.util
from mathutils import Vector, Matrix, noise

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))


def load(name):
    p = os.path.join(HERE, name + ".py")
    spec = importlib.util.spec_from_file_location(name, p); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m


T = load("story"); H = load("shots")
C, M, S, V = T.C, T.M, T.S, Vector
# own light values from the plan: use the untinted sky and lamps
S.sky, S.sun, S.lamp = C._sky, C._sun, C._lamp
C.SOIL["golden"] = ("B99362", "CBA873", "D9BC8A")           # the same cream path, a step down so it does not read as snow


# ------------------------------------------------------------------ the hiker's additions: moustache over a mouth, thumbs, tuft
def face(head, hd, kind):
    K = M.mats(); hd = V(hd)

    def on(x, z, lift=0.0):
        return hd + V((x, .97 * math.sqrt(max(.0004, .215 ** 2 - x * x - (z / .98) ** 2)) + lift, z))

    def line(pts, r, m):
        b = S.Blob()
        for a, c, ra, rc in zip(pts, pts[1:], r, r[1:]): b.capsule(a, c, ra, rc, 10, 3)
        b.make("line", m, .0035, head, 0)
    for s in (-1, 1):
        x = s * .078
        if kind == "content": line([on(x - .032, .022, .004), on(x, .044, .006), on(x + .032, .022, .004)], (.0095,) * 3, K["eye"])
        else:
            S.Blob().ball(on(x, .028, -.002), .037 if kind == "wide" else .030, (1, .75, 1.15), 16, 10).make("eyeball", K["eye"], .0035, head, 0)
            S.Blob().ball(on(x - .010, .042, .022), .0085, (1, .6, 1), 10, 7).make("glint", K["white"], .003, head, 0)
        zi, zo = dict(wide=(.118, .112), curious=(.11, .112), stubborn=(.066, .11), content=(.095, .09), joy=(.115, .105), calm=(.095, .095), sad=(.11, .08))[kind]
        line([on(x - s * .034, zi, .008), on(x + s * .038, zo, .006)], (.012, .012), K["hair"])
    for s in (-1, 1):                                                 # the moustache: two soft tapers from under the nose
        line([on(s * .006, -.064, .022), on(s * .048, -.072, .020), on(s * .090, -.088, .010), on(s * .110, -.078, .006)], (.024, .022, .012, .005), K["hair"])
    if kind in ("wide", "curious"):
        S.Blob().ball(on(0, -.125, -.006), .030, (1.05, .55, 1.15), 14, 9).make("o", K["mouth"], .0035, head, 0)
    elif kind == "joy":
        o = S.Blob().ball(on(0, -.108, -.008), .042, (1.5, .55, 1.0), 20, 12).make("open", K["mouth"], .0035, head, 0)
        c = on(0, -.108, -.008)
        for v in o.data.vertices: v.co.z = min(v.co.z, c.z)
    elif kind in ("stubborn", "sad"):
        line([on(-.038, -.128, .004), on(0, -.115, .006), on(.038, -.128, .004)], (.0085,) * 3, K["mouth"])
    else:
        line([on(-.044, -.112, .004), on(-.018, -.128, .006), on(.018, -.128, .006), on(.044, -.112, .004)], (.0085,) * 4, K["mouth"])


M.face = face
_arm = M.Hiker.arm


def arm(self, s, target, elbow_dir):
    end = _arm(self, s, target, elbow_dir)
    inward = V((.045 if s == 0 else -.045, 0, 0))                    # the thumb: on the top of the mitten, towards the body
    base = end + inward * .6 + V((0, .02, .035))
    S.Blob().capsule(base, base + V((0, .045, .05)) + inward * .25, .032, .022).make(f"thumb{s}", M.mats()["skin"], .006, self.root, 0)
    return end


M.Hiker.arm = arm


def jacket(self):
    """A cream jacket: straight hem over the hips, collar, zip; below it a belt with a buckle and the trouser seat."""
    K = M.mats(); n = 56
    prof = [(-.015, .236, .205), (.035, .222, .192), (.12, .204, .190), (.24, .212, .205), (.35, .220, .215), (.42, .195, .185), (.47, .130, .125)]

    def rings(pr, close_bottom=True):
        v = [(rx * math.cos(2 * math.pi * i / n), ry * math.sin(2 * math.pi * i / n), z) for z, rx, ry in pr for i in range(n)]
        f = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(len(pr) - 1) for i in range(n)]
        f.append(tuple(range(n))[::-1]); f.append(tuple(range((len(pr) - 1) * n, len(pr) * n)))
        return v, f
    b = S.Blob(); b.push(*rings(prof)); b.capsule((-.21, 0, .38), (.21, 0, .38), .095, .095)
    b.make("torso", K["jk"], .009, self.up, 1)
    S.obj("belt", *rings([(-.070, .205, .180), (-.012, .208, .183)]), S.mat("belt", "3A2418", .6, clay=False), parent=self.up)
    S.obj("seat", *rings([(-.175, .120, .100), (-.150, .175, .150), (-.068, .200, .176)]), K["tr"], parent=self.up)
    S.rbox("beltbuckle", (.075, .022, .05), K["buckle"], .01, self.up, (0, .186, -.040))
    S.Blob().capsule((0, .197, .0), (0, .196, .12), .008, .008).capsule((0, .196, .12), (0, .214, .25), .008, .008).capsule((0, .214, .25), (0, .219, .35), .008, .008) \
        .capsule((0, .219, .35), (0, .187, .425), .008, .008).make("zip", S.mat("zipline", "8A6B45", .5, clay=False), .003, self.up, 0)
    S.rbox("zippull", (.02, .012, .045), K["buckle"], .004, self.up, (.0, .222, .335))
    for sx in (-1, 1):                                                  # collar points
        S.obj("collar", [(sx * .015, .150, .47), (sx * .135, .120, .462), (sx * .075, .212, .385)], [(0, 1, 2)], K["jk"], smooth=False, parent=self.up)
    S.torus("collarband", .112, .018, K["jk"], self.up, (0, .005, .468))


M.Hiker.torso = jacket


# ------------------------------------------------------------------ the hill of the plan
def height(x, y):
    r = -y
    if r > 0:
        h = H.land(x, r)
    else:
        h = 0.0
        d = math.hypot((x - 1.0) / 15.0, (y - 14.75) / 11.6) + .05 * noise.noise((x * .3, y * .3, 4))
        h -= .6 * S.smooth01((1.08 - d) / .12)
    return h + .035 * noise.noise((x * .8, y * .8, .3))


LEAF = ("C9601E", "A8361A", "DE9A2A", "B4481A")


def leaf_src():
    out = []
    for i, c in enumerate(LEAF):
        m = S.mat(f"leaf{i}", c, .85, clay=False)
        rim = [(0, -.95), (.30, -.72), (.52, -.35), (.55, .05), (.44, .45), (.22, .78), (0, 1.05), (-.22, .78), (-.44, .45), (-.55, .05), (-.52, -.35), (-.30, -.72)]
        v = [(x_, y_, .16 * abs(x_) + .08 * y_ * y_) for x_, y_ in rim] + [(0, 0, -.05)]
        f = [(i_, (i_ + 1) % 12, 12) for i_ in range(12)]
        out.append(S.obj(f"leafsrc{i}", v, f, m, smooth=False, loc=(0, 0, -60)))
    return out
