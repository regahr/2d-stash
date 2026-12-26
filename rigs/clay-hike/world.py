"""The three stages (A shore, B woods and log, C ridge, slope, flag 1, camp) and the one mountain, in the metres of plan2shots.py."""
import bpy, math, os, random, sys, importlib.util
from mathutils import Vector as V, Matrix, noise

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))


def _load(name, file):
    spec = importlib.util.spec_from_file_location(name, os.path.join(HERE, file)); m = importlib.util.module_from_spec(spec); sys.modules[name] = m; spec.loader.exec_module(m); return m


P = _load("places", "places.py")
H = _load("plan2shots", "plan2shots.py")
R, K, D, C, M, S, TS = P.R, P.K, P.D, P.C, P.M, P.S, P.TS
PI = math.pi
lin, mat, rock, grid, speckle, scatter, tufts, mist = P.lin, P.mat, P.rock, P.grid, P.speckle, P.scatter, P.tufts, P.mist


def smooth(a, b, x):
    u = max(0.0, min(1.0, (x - a) / (b - a))); return u * u * (3 - 2 * u)


LN = _load("lantern", "lantern.py")
KIT = {}
ARM = math.radians(40)                                                   # where every arm points: to the right and a little away, in all cameras


def kit():
    if not KIT: KIT.update(LN.load(S))
    return KIT


class Cells:
    """Points in a grid of cells: the nearest one is found in the nine cells round a place, never by a scan of all."""

    def __init__(s, pts, cell):
        s.c = cell; s.g = {}
        for p in pts: s.g.setdefault((math.floor(p[0] / cell), math.floor(p[1] / cell)), []).append(p)

    def near(s, x, y):
        i, j = math.floor(x / s.c), math.floor(y / s.c); best = None; bd = 1e18
        for a in (i - 1, i, i + 1):
            for b in (j - 1, j, j + 1):
                for p in s.g.get((a, b), ()):
                    d = (p[0] - x) ** 2 + (p[1] - y) ** 2
                    if d < bd: bd, best = d, p
        return (math.sqrt(bd), best) if best else (1e9, None)


PATHS = []                                                               # (cells of a ground path, half width): nothing grows or lies on it


def on_path(x, y, more=0.0):
    for cells, half in PATHS:
        if cells.near(x, y)[0] < half + more: return True
    return False


def path(points, half, zf, col, seed=1, stones=True):
    """A trodden earth path over ground with height zf(x, y): sunk in the middle, a low rim of pushed-up earth, ragged edges."""
    pts = LN._spline([(float(a), float(b)) for a, b in points], 40)
    dense = [pts[0]]
    for q in pts[1:]:
        if math.dist(q, dense[-1]) > .07: dense.append(q)
    prof = ((-1.25, .000, 0), (-1.0, .022, 0), (-.72, .006, 1), (0.0, .004, 1), (.72, .006, 1), (1.0, .022, 0), (1.25, .000, 0))
    v = []; k = len(prof)
    for i, (x, y) in enumerate(dense):
        a, b = dense[max(0, i - 1)], dense[min(len(dense) - 1, i + 1)]; dx, dy = b[0] - a[0], b[1] - a[1]; n = math.hypot(dx, dy) or 1.0; nx, ny = -dy / n, dx / n
        for u, lz, _ in prof:
            w = half * (1 + .30 * noise.noise((i * .17, u * 2.0, seed)))
            px, py = x + nx * u * w, y + ny * u * w
            v.append((px, py, zf(px, py) + .006 + lz))
    f_in = []; f_rim = []
    for i in range(len(dense) - 1):
        for j in range(k - 1):
            q = (k * i + j, k * i + j + 1, k * (i + 1) + j + 1, k * (i + 1) + j)
            (f_in if prof[j][2] and prof[j + 1][2] else f_rim).append(q)
    inner = speckle(mat("path" + col, col, .95, clay=False), ("9A7444", col, col), 5.0)
    rim = mat("pathrim" + col, "85592C", .95, clay=False)
    o = S.obj("path", v, f_in + f_rim, inner); o.data.materials.append(rim)
    for p in o.data.polygons[len(f_in):]: p.material_index = 1
    PATHS.append((Cells(dense, max(.3, half * 1.6)), half * 1.15))
    if stones:
        rg = random.Random(seed); st = S.Blob().ball((0, 0, 0), 1.0, (1.2, 1, .6), 10, 7).make("pebsrc", S.mat("fstone", "8C7A68", .9), .2, None, 0, loc=(0, 0, -60))
        for i in range(0, len(dense), 3):
            if rg.random() < .6:
                x, y = dense[i]; a_ = rg.random() * 6.28; q = half * rg.uniform(.95, 1.25); r_ = rg.uniform(.018, .045)
                px, py = x + math.cos(a_) * q, y + math.sin(a_) * q
                S.inst(st, (px, py, zf(px, py) + r_ * .4), (0, 0, a_), (r_, r_, r_))


def _plant_sources():
    """A few meshes, copied many times. Origin at the foot, height about 1."""
    def cone_pine(name, col):
        v = []; f = []; n = 9
        for z0, z1, r_ in ((.18, .62, .34), (.40, .84, .26), (.62, 1.05, .18)):
            b = len(v); v += [(r_ * math.cos(2 * PI * i / n), r_ * math.sin(2 * PI * i / n), z0) for i in range(n)] + [(0, 0, z1)]
            f += [(b + i, b + (i + 1) % n, b + n) for i in range(n)] + [tuple(b + i for i in range(n - 1, -1, -1))]
        b = len(v); v += [(.05 * math.cos(2 * PI * i / 6), .05 * math.sin(2 * PI * i / 6), z) for z in (-.08, .22) for i in range(6)]
        f += [(b + i, b + (i + 1) % 6, b + 6 + (i + 1) % 6, b + 6 + i) for i in range(6)]
        return S.obj(name, v, f, mat(name, col, .9, clay=False), smooth=False, loc=(0, 0, -80))

    def bush(name, col):
        bl = S.Blob()
        for dx, dy, dz, r_ in ((0, 0, .34, .40), (.30, .06, .24, .28), (-.28, -.08, .22, .27), (.05, -.24, .20, .25), (-.04, .20, .46, .22)): bl.ball((dx, dy, dz), r_, (1, 1, .85), 8, 6)
        return bl.make(name, mat(name, col, .92, clay=False), .09, None, 0, loc=(0, 0, -80))

    def tuft(name, col, seed):
        rg = random.Random(seed); v = []; f = []
        for i in range(16):
            a = rg.random() * 6.28; rad = rg.random() * .18; lean = .15 + rg.random() * .35; h = .5 + rg.random() * .6; wd = .06
            bx, by = rad * math.cos(a), rad * math.sin(a); px, py = -math.sin(a) * wd, math.cos(a) * wd; n = len(v)
            v += [(bx - px, by - py, -.02), (bx + px, by + py, -.02), (bx + lean * math.cos(a), by + lean * math.sin(a), h)]; f.append((n, n + 1, n + 2))
        return S.obj(name, v, f, mat(name, col, .9, clay=False), smooth=False, loc=(0, 0, -80))

    def moss(name, col):
        bl = S.Blob()
        for dx, dy, r_ in ((0, 0, .5), (.42, .14, .32), (-.34, .26, .28), (.10, -.40, .30)): bl.ball((dx, dy, 0), r_, (1, 1, .38), 8, 5)
        return bl.make(name, mat(name, col, .97, clay=False), .09, None, 0, loc=(0, 0, -80))
    return dict(pine=[cone_pine("mpine0", "4E4A1E"), cone_pine("mpine1", "7A3E14"), cone_pine("mpine2", "A06A18")],
                bush=[bush("mbush0", "8A2E16"), bush("mbush1", "A85A18"), bush("mbush2", "6A6422"), bush("mbush3", "BA8420")],
                tuft=[tuft("mtuft0", "B8861E", 3), tuft("mtuft1", "9A4A18", 4), tuft("mtuft2", "7E2A18", 5)],
                bushd=[bush("mbushd0", "4A2016"), bush("mbushd1", "5A3414"), bush("mbushd2", "3A3818")],
                tuftd=[tuft("mtuftd0", "6A4A14", 6), tuft("mtuftd1", "5A2A12", 7)],
                moss=[moss("mmoss0", "46430F"), moss("mmoss1", "5A4A12")])


SRC = {}


def sources():
    if not SRC: SRC.update(_plant_sources())
    return SRC


def dress_mountain(st, cx, cy, rad, hz, trail, seed=4, n=4200, sunset=False, base=0.0, high=1.0):
    """Full autumn on the lower slopes, in patches and gullies; thin in the middle; the top stays bare rock. Smaller with height."""
    src = sources(); rg = random.Random(31); count = 0
    if sunset:                                                          # the last sun: the plants keep their own colour, they are not black dots
        for kind_ in ("pine", "bush", "tuft", "bushd", "tuftd"):
            for o_ in src[kind_]:
                bb = o_.data.materials[0].node_tree.nodes["Principled BSDF"]
                c_ = bb.inputs["Base Color"].default_value; bb.inputs["Emission Color"].default_value = (min(1, c_[0] * 1.5 + .06), min(1, c_[1] * 1.6 + .03), c_[2], 1); bb.inputs["Emission Strength"].default_value = .9
    spots = []
    for num, u, side in LN.WAY:
        a_ = -PI / 2 + side; spots.append((cx + rad * u * math.cos(a_), cy + rad * u * math.sin(a_), LN.way_size(st, u)))
    lamps = Cells([(x, y, s_) for x, y, s_ in spots], rad * .10)
    for i in range(n):
        u = .30 + (.72 if st == "A" else .50 if st == "B" else .66) * rg.random() ** .62; side = rg.uniform(-1.75, 1.75); a = -PI / 2 + side
        x, y = cx + rad * u * math.cos(a), cy + rad * u * math.sin(a)
        near_foot = st == "C" and y < 19.0 and -7.0 < x < 13.0              # behind the lanterns: small and dark, so that lamps and hat stay clear
        if st == "C" and y < 9.5 and -4.5 < x < 9.5: continue
        patch = noise.noise((x * 7.0 / rad + seed, y * 7.0 / rad, 1.3))
        gully = abs(noise.noise((math.cos(a) * 2.6 + seed, math.sin(a) * 2.6, u * 1.2)))          # the same field as the ribs
        if patch < (-.12 if near_foot else .02) and gully < .22: continue
        if u < .45 and rg.random() > .28: continue
        d, q = trail.near(x, y)
        if q and d < q[3] * 1.8 + .15: continue
        dl, ql = lamps.near(x, y)
        if ql and dl < ql[2] * 1.3: continue
        z = hz(x, y); size = LN.way_size(st, u)
        if st == "B" and z < base + high * .24: continue                     # no far trees seen through the gap under the log
        roll = rg.random()
        if u > .74: kind = "pine" if roll < (.30 if st == "C" else .42) else "bush" if roll < .86 else "tuft"; k_ = {"pine": 1.15, "bush": .62, "tuft": .40}[kind]
        elif u > .45: kind = "bush" if roll < .40 else "tuft"; k_ = {"bush": .50, "tuft": .46}[kind]
        else: kind = "tuft"; k_ = .34
        size = max(size, rad * .012) * k_ * rg.uniform(.7, 1.3) * (1.35 if st == "C" else 1.0)
        pick = src[kind][rg.randrange(len(src[kind]))]
        if near_foot:
            kind = "bush" if rg.random() < .6 else "tuft"; pick = src[kind + "d"][rg.randrange(len(src[kind + "d"]))]; size *= .62
        S.inst(pick, (x, y, z - .06 * size), (rg.uniform(-.1, .1), rg.uniform(-.1, .1), rg.random() * 6.28), (size, size, size))
        count += 1
    return count


def moss_on(obj, n, size, seed, tufts_too=True, front=None):
    """Moss and a few tufts in the cracks of rock or wood: copies on points of its faces."""
    src = sources(); rg = random.Random(seed); me = obj.data; polys = me.polygons; done = 0
    if not len(polys): return
    M_ = obj.matrix_world
    for i in range(n * 4):
        if done >= n: break
        p = polys[rg.randrange(len(polys))]; c_ = M_ @ p.center; nor = p.normal
        if front and not front(c_, nor): continue
        if noise.noise((c_.x * 1.7, c_.y * 1.7, c_.z * 1.7)) < .05: continue            # in patches
        s_ = size * rg.uniform(.6, 1.4)
        e = S.inst(src["moss"][rg.randrange(2)], tuple(c_ + nor * .004), (0, 0, 0), (s_, s_, s_ * .8))
        e.rotation_euler = nor.to_track_quat("Z", "Y").to_euler()
        if tufts_too and nor.z > .5 and rg.random() < .18:
            S.inst(src["tuft"][rg.randrange(3)], tuple(c_), (0, 0, rg.random() * 6.28), (s_ * 1.6,) * 3)
        done += 1


def plant(x, y, z, seed, r=.30, n_stones=5, grass=True):
    """The lantern stands in the ground: a few stones round the post and some grass."""
    rg = random.Random(seed)
    for i in range(n_stones):
        a = 6.28 * i / n_stones + rg.uniform(-.3, .3); q = r * rg.uniform(.55, 1.0); rr = rg.uniform(.055, .10)
        S.Blob().ball((0, 0, 0), rr, (1.2, 1, .7), 14, 9).ball((rr * .6, rr * .3, 0), rr * .6, (1, 1, .7)).make("fstone", S.mat("fstone", "8C7A68", .9), rr * .14, None, 1, loc=(x + q * math.cos(a), y + q * math.sin(a), z + rr * .35))
    if grass:
        src = [S.tuft_src(k, 60 + k) for k in range(3)]
        for i in range(9):
            a = rg.random() * 6.28; q = rg.uniform(.16, r + .12)
            S.inst(src[i % 3], (x + q * math.cos(a), y + q * math.sin(a), z), (0, 0, rg.random() * 6.28), (.75,) * 3)


def snail(pos, yaw, asleep=False, s=1.0):
    """A small clay snail. yaw: where it crawls (radians, 0 = +x). Its shell is coral red with a cream spiral."""
    e = S.empty("snail", tuple(pos)); e.rotation_euler = (0, 0, yaw); e.scale = (s, s, s)
    shell = S.mat("snshell", "E2402E", .45); cream = S.mat("sncream", "FFE7B8", .6); skin = S.mat("snskin", "F2B48C", .7); black = S.mat("sneye", "120C0A", .3, clay=False)
    tilt = 0.0 if not asleep else .0
    zc = .118 if not asleep else .095
    S.Blob().ball((-.01, 0, zc), .10, (1.05, .62, 1.0), 28, 18).ball((-.04, 0, zc - .045), .07, (1.1, .7, .8)).make("shell", shell, .007, e, 1)
    for side in (-1, 1):
        bl = S.Blob(); prev = None
        for i in range(34):
            u = i / 33; a = 4.2 * math.pi * u; rr = .078 * (1 - u * .9)
            p_ = (-.01 + rr * math.cos(a + 2.4), side * (.062 + .006 * u), zc + rr * math.sin(a + 2.4))
            if prev: bl.capsule(prev, p_, .0095 * (1 - .5 * u), .0095 * (1 - .5 * u))
            prev = p_
        bl.make("spiral", cream, .0035, e, 0)
    if not asleep:
        S.Blob().capsule((-.14, 0, .016), (.07, 0, .028), .012, .040).capsule((.07, 0, .028), (.14, 0, .075), .040, .032).ball((.145, 0, .085), .040).make("sbody", skin, .006, e, 2)
        for side in (-1, 1):
            S.Blob().capsule((.15, side * .018, .10), (.175, side * .045, .175), .011, .008).make("stalk", skin, .003, e, 1)
            S.Blob().ball((0, 0, 0), .017).make("seye", black, .003, e, 0, loc=(.178, side * .047, .186))
    else:
        S.Blob().capsule((-.07, 0, .012), (.08, 0, .014), .016, .022).make("sbody", skin, .005, e, 1)     # just the edge of its foot under the shell
    return e


# ------------------------------------------------------------------ the one mountain: one seed, height to radius 1.3, dry ocher rock on top
GAP_CAMS, PINE_OK, BOUGH_OK, FILM, B7 = [], None, None, False, False
B7_ROCK = False                            # set by the film only
HAZE = {"A": ("D9B89A", .36), "B": ("C9A98E", .26), "B2": ("A9A2A6", .28), "storm": ("4A3A4A", .08), "slide": ("A8887C", .19), "clear": ("C79A86", .09), "eve": ("7A4A52", .06)}


EVE_FLAGS = {2: (2.01, 4.50), 3: (3.27, 8.82), 4: (4.10, 9.93)}
LAMPS = []                                                               # lamps on the mountain (place, scale): the bloom gives the tiny ones a point of light


def upright(c, base, h):
    """A small sideways tip so that a post looks straight up in a picture that looks steeply up."""
    def lean(a_):
        R_ = Matrix.Rotation(a_, 3, V(c.f)); t_ = V(base) + R_ @ V((0, 0, h))
        p, q = c.at(tuple(base)), c.at(tuple(t_))
        return q[0] - p[0]
    a0, a1 = 0.0, .1
    for _ in range(8):
        f0, f1 = lean(a0), lean(a1)
        if abs(f1 - f0) < 1e-9: break
        a0, a1 = a1, a1 - f1 * (a1 - a0) / (f1 - f0)
    return Matrix.Rotation(a1, 3, V(c.f))
DAY_FLAGS = {2: (2.55, 6.13), 3: (3.57, 9.22), 4: (5.53, 10.10)}                          # by day; in the evening the stairs below. Life size: only distance makes them small


def ledge(st, line, zc, sl, nrm, m, base, high, now):
    """The path itself: a real ledge that follows the slope. Flat earth, a low rim on each side, an earth face below the edge that hangs free,
    crisp uneven edges, a few stones and tufts. Its colour is the slope's own, a little lighter."""
    m2 = m.copy(); m2.name = "ledge"; t = m2.node_tree; N = t.nodes; L = t.links.new; b = next(n for n in N if n.bl_idname == "ShaderNodeBsdfPrincipled")
    low, hi = ("58383A", "684434") if now > 26.5 else ("C49674", "EEC28E")
    for lk in list(b.inputs["Base Color"].links): t.links.remove(lk)
    at = N.new("ShaderNodeAttribute"); at.attribute_name = "top"; mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"; L(at.outputs["Fac"], mx.inputs[0])
    if b.inputs["Emission Strength"].links and 25.0 < now < 26.5:       # in the last sun the path is clearly lighter than the slope
        for lk in list(b.inputs["Emission Strength"].links) + list(b.inputs["Emission Color"].links): t.links.remove(lk)
        b.inputs["Emission Color"].default_value = (*lin("F2B878"), 1); b.inputs["Emission Strength"].default_value = .34
    if not b.inputs["Emission Strength"].links and not (25.0 < now < 26.5):
        b.inputs["Emission Color"].default_value = (*lin(low), 1); b.inputs["Emission Strength"].default_value = .0 if now > 26.5 else .10
    mx.inputs[6].default_value = (*lin(low), 1); mx.inputs[7].default_value = (*lin(hi), 1); L(mx.outputs[2], b.inputs["Base Color"])
    face = mat("ledgeface" + st, "4C3034" if now > 26.5 else "7A5034", .97, clay=False); bank = mat("ledgebank" + st, "48302E" if now > 26.5 else "4A2A1C", .98, clay=False)
    for m_ in (face, bank):
        bb = m_.node_tree.nodes["Principled BSDF"]; bb.inputs["Emission Color"].default_value = bb.inputs["Base Color"].default_value; bb.inputs["Emission Strength"].default_value = .0 if now > 26.5 else (.10 if m_ is face else .04)
    lift = {"A": .12, "B": .12, "C": .04}[st]
    far_meadow = mat("ledgemeadow", "4C3034" if now > 26.5 else "8A5A3A", .97, clay=False)     # by the near lanterns: darker, the numbers stay clear
    prof = ((-1.45, -.9), (-1.12, .010), (-.90, .040), (-.70, .012), (0.0, .006), (.70, .012), (.90, .040), (1.12, .010), (1.45, -.9))
    k = len(prof); v = []; top_ = []
    for i, (x, y, u, w, meadow_) in enumerate(line):
        nx, ny = nrm[i]
        end = min(1.0, .35 + (len(line) - 1 - i) * .02)
        for o_, lz in prof:
            ww = w * end * (1 + .16 * noise.noise((i * .12, o_ * 1.7, 4.0)))
            t_ = o_ * ww; px, py = x + nx * t_, y + ny * t_
            plane = zc[i] + sl[i] * t_ + lift
            v.append((px, py, plane + lz if lz > -.5 else plane - max(.12, w * .8))); top_.append(smooth(.58, .68, (zc[i] - base) / high))
    flat = []; side = []
    for i in range(len(line) - 1):
        for j in range(k - 1):
            q = (k * i + j, k * i + j + 1, k * (i + 1) + j + 1, k * (i + 1) + j)
            (side if j in (0, k - 2) else flat).append(q)
    up = []
    for i in range(len(line) - 1):                                       # the cut bank: a low dark strip along the uphill edge
        sg = 1 if sl[i] >= 0 else -1
        j = 6 if sg > 0 else 2
        a_, b__ = v[k * i + j], v[k * (i + 1) + j]; n0 = len(v); hi_ = line[i][3] * .35
        for q_, p_, ni in ((a_, line[i], nrm[i]), (b__, line[i + 1], nrm[i + 1])):
            ox, oy = q_[0] + ni[0] * sg * p_[3] * .35, q_[1] + ni[1] * sg * p_[3] * .35
            v.append((q_[0], q_[1], q_[2])); v.append((ox, oy, q_[2] + hi_))
        top_ += [top_[k * i + j]] * 4
        up.append((n0, n0 + 2, n0 + 3, n0 + 1))
    o = S.obj("ledge", v, flat + side + up, m2, smooth=False); o.data.materials.append(face); o.data.materials.append(bank); o.data.materials.append(far_meadow)
    for i_, p in enumerate(o.data.polygons):
        p.material_index = 0 if i_ < len(flat) else 1 if i_ < len(flat) + len(side) else 2
        if i_ < len(flat) and line[i_ // (k - 3)][4]: p.material_index = 3
    for name, vals in (("top", top_), ("crack", [0.0] * len(v)), ("way", [0.0 if now > 26.5 else .55] * len(v))): o.data.attributes.new(name, "FLOAT", "POINT").data.foreach_set("value", vals)
    rg = random.Random(8); src = sources(); stone = S.mat("lstone", "7A6A5C", .95)
    peb = S.Blob().ball((0, 0, 0), 1.0, (1.2, 1, .7), 10, 7).make("lpeb", stone, .22, None, 0, loc=(0, 0, -90))
    i = 0
    while i < len(line) - 1:
        x, y, u, w, meadow_ = line[i]; a, c_ = line[max(0, i - 2)], line[min(len(line) - 1, i + 2)]; dx, dy = c_[0] - a[0], c_[1] - a[1]; ln_ = math.hypot(dx, dy) or 1.0
        sgn = rg.choice((-1, 1)); px, py = x - dy / ln_ * sgn * w * 1.2, y + dx / ln_ * sgn * w * 1.2
        r_ = w * rg.uniform(.22, .42)
        S.inst(peb, (px, py, zc[i] + r_ * .3), (0, 0, rg.random() * 6.3), (r_, r_, r_))
        if rg.random() < .35: S.inst(src["tuft"][rg.randrange(3)], (px - dy / ln_ * sgn * w * .4, py + dx / ln_ * sgn * w * .4, zc[i]), (0, 0, rg.random() * 6.3), (w * 1.5,) * 3)
        i += max(1, int(w * rg.uniform(1.6, 3.2) / .22))


def mountain(st, yaw, haze, flash=(), flags=True, seed=4, sunset=False, now=0.0, cam=None):
    cx, cy, base, high, rad = H.MOUNT[st]; col, fade = HAZE[haze]
    ctrl = []                                                            # (x, y, u, half width, is meadow)
    if st == "C":                                                        # one line: off the meadow path past lantern 4 and up
        for x_, y_, w_ in ((3.0, 8.3, .30), (3.9, 9.4, .28), (4.85, 10.35, .24), (4.4, 11.4, .20), (3.0, 12.0, .17)):
            ctrl.append((x_, y_, .86, w_, 1))
    for u_, side_ in LN.trail_uv():
        if st == "C" and u_ > .80: continue
        a_ = -PI / 2 + side_; ctrl.append((cx + rad * u_ * math.cos(a_), cy + rad * u_ * math.sin(a_), u_, LN.trail_width(st, u_, rad), 0))
    line = [ctrl[0]]
    for p0, p1 in zip(ctrl, ctrl[1:]):
        n_ = max(1, int(math.hypot(p1[0] - p0[0], p1[1] - p0[1]) / .22))
        for k in range(1, n_ + 1):
            t_ = k / n_; line.append(tuple(p0[j] + (p1[j] - p0[j]) * t_ for j in range(4)) + (p1[4],))
    zc = []
    trail = Cells([(p[0], p[1], p[2], p[3], i) for i, p in enumerate(line)], max(1.4, rad * .05))
    PAD = .45

    def rawz(x, y):
        dx, dy = x - cx, y - cy; q = math.hypot(dx, dy) / rad
        if q >= 1: return base - .5
        a = math.atan2(dy, dx)
        r1 = 1 - abs(noise.noise((math.cos(a) * 2.6 + seed, math.sin(a) * 2.6, q * 1.2))) * 1.8
        r2 = 1 - abs(noise.noise((math.cos(a) * 7 + seed, math.sin(a) * 7, q * 3.0))) * 1.8
        r3 = 1 - abs(noise.noise((math.cos(a) * 19 + seed, math.sin(a) * 19, q * 6.0))) * 1.8
        k = 1 + (.24 * max(0, r1) ** 2 + .09 * max(0, r2) ** 2 + .035 * max(0, r3) ** 2 - .16) * min(1.0, q * 4)
        return base + high * H.mountain_z(q) * k

    sl = []; nrm = []

    def hz(x, y):                                                        # the rock, cut or filled to meet the calm ledge
        z = rawz(x, y)
        if zc:
            d, p_ = trail.near(x, y)
            if p_:
                r1 = max(p_[3] * 1.7, .55); r2 = r1 + .9
                if d < r2:
                    i = p_[4]; nx, ny = nrm[i]; plane = zc[i] + sl[i] * ((x - line[i][0]) * nx + (y - line[i][1]) * ny)
                    z += (plane - z) * (1.0 - smooth(r1, r2, d))
        return z
    raw = [rawz(p[0], p[1]) for p in line]
    if st == "C": raw = [max(z_, .10 * max(0.0, p[1] - 5.0) ** 1.15) if p[1] < 14 else z_ for z_, p in zip(raw, line)]
    def mean(vals, half):
        acc = [0.0]
        for x_ in vals: acc.append(acc[-1] + x_)
        return [(acc[min(len(vals), i + half + 1)] - acc[max(0, i - half)]) / (min(len(vals), i + half + 1) - max(0, i - half)) for i in range(len(vals))]
    for i, p in enumerate(line):
        a_, c_ = line[max(0, i - 3)], line[min(len(line) - 1, i + 3)]; dx, dy = c_[0] - a_[0], c_[1] - a_[1]; ln_ = math.hypot(dx, dy) or 1.0; nrm.append((-dy / ln_, dx / ln_))
    cross = [(rawz(p[0] + n_[0] * 1.2, p[1] + n_[1] * 1.2) - rawz(p[0] - n_[0] * 1.2, p[1] - n_[1] * 1.2)) / 2.4 for p, n_ in zip(line, nrm)]
    sl.extend(max(-.8, min(.8, v_)) for v_ in mean(mean(cross, 16), 16))
    zc.extend(mean(mean(raw, 16), 16))                                   # the height along the path, widely smoothed: no teeth over the ribs
    for i, p in enumerate(line):                                         # on the meadow the path stays flat: the near lanterns do not rise with it
        j = next((k_ for k_ in range(i, max(-1, i - 30), -1) if line[k_][4]), None)
        if j is not None: t_ = 0.0 if line[i][4] else (i - j) / 30.0; zc[i] = raw[i] + (zc[i] - raw[i]) * t_; sl[i] *= t_
    n, rings = 480, 190; v = [(cx, cy, hz(cx, cy))]; top = [1.0]; crack = [0.0]; way_ = [0.0]
    for j in range(1, rings + 1):
        r = rad * (j / rings) ** 1.15
        for i in range(n):
            a = 2 * PI * i / n; x, y = cx + r * math.cos(a), cy + r * math.sin(a); z = hz(x, y); v.append((x, y, z))
            h = (z - base) / high; way_.append(0.0)
            up = max(0.0, 1 - abs(noise.noise((math.cos(a) * 24, math.sin(a) * 24, 1.7))) * 4.5)        # upright cracks: they keep their angle from top to foot
            up2 = max(0.0, 1 - abs(noise.noise((math.cos(a) * 55, math.sin(a) * 55, h * 3.0))) * 4.0)
            edge = .63 - .15 * up ** 2 - .07 * up2 + .05 * noise.noise((math.cos(a) * 6, math.sin(a) * 6, 5.0))
            top.append(smooth(edge - .012, edge + .012, h))
            crack.append(min(1.0, up ** 2 * .9 + up2 * .55) * (1.0 if noise.noise((math.cos(a) * 9, math.sin(a) * 9, h * 7.0)) > -.25 else .25) * (.12 if sunset and abs(a - 1.5 * PI) < .4 else 1.0))
    for i in range(n):                                                   # a skirt: the foot goes down into the mist, no floating edge
        a = 2 * PI * i / n; v.append((cx + rad * 1.03 * math.cos(a), cy + rad * 1.03 * math.sin(a), base - 16)); top.append(0.0); crack.append(0.0); way_.append(0.0)
    f = [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)]
    f += [(1 + (j - 1) * n + i, 1 + j * n + i, 1 + j * n + (i + 1) % n, 1 + (j - 1) * n + (i + 1) % n) for j in range(1, rings + 1) for i in range(n)]
    m = bpy.data.materials.new("goal"); m.use_nodes = True; t = m.node_tree; N = t.nodes; L = t.links.new; b = N["Principled BSDF"]
    b.inputs["Roughness"].default_value = .97; b.inputs["Specular IOR Level"].default_value = .02

    def attr(name):
        a_ = N.new("ShaderNodeAttribute"); a_.attribute_name = name; return a_.outputs["Fac"]

    def mix(fac, a, bb):
        mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"; L(fac, mx.inputs[0])
        for slot, val in ((6, a), (7, bb)):
            if isinstance(val, str): mx.inputs[slot].default_value = (*lin(val), 1)
            else: L(val, mx.inputs[slot])
        return mx.outputs[2]
    tc = N.new("ShaderNodeTexCoord"); mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (6 / rad * 5, 6 / rad * 5, 6 / rad); L(tc.outputs["Object"], mp.inputs["Vector"])
    nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 1.6; nz.inputs["Detail"].default_value = 5; L(mp.outputs[0], nz.inputs["Vector"])
    rng_ = N.new("ShaderNodeMapRange"); rng_.inputs[1].default_value = .42; rng_.inputs[2].default_value = .58; L(nz.outputs["Fac"], rng_.inputs[0])
    ocher = mix(rng_.outputs[0], "8E5F38", "A9784A"); body = mix(rng_.outputs[0], "4E2C30", "5A3436")
    c = mix(attr("top"), body, ocher); c = mix(attr("crack"), c, "3A2220"); L(c, b.inputs["Base Color"])
    if sunset or FILM:                                                   # the last sun stands on the top only
        sep = N.new("ShaderNodeSeparateXYZ"); L(tc.outputs["Object"], sep.inputs[0])
        hi = N.new("ShaderNodeMapRange"); hi.interpolation_type = "SMOOTHSTEP"; hi.inputs[1].default_value = base + high * .10; hi.inputs[2].default_value = base + high * .80; hi.inputs[3].default_value = .30; L(sep.outputs["Z"], hi.inputs[0])
        inv = N.new("ShaderNodeMath"); inv.operation = "SUBTRACT"; inv.inputs[0].default_value = 1; L(attr("crack"), inv.inputs[1])
        mu = N.new("ShaderNodeMath"); mu.operation = "MULTIPLY"; L(hi.outputs[0], mu.inputs[0]); L(inv.outputs[0], mu.inputs[1])
        st_ = N.new("ShaderNodeMath"); st_.operation = "MULTIPLY"; st_.inputs[1].default_value = .46; L(mu.outputs[0], st_.inputs[0])
        b.inputs["Emission Color"].default_value = (*lin("D9823E"), 1)
        ad_ = N.new("ShaderNodeMath"); ad_.operation = "MULTIPLY_ADD"; ad_.inputs[1].default_value = .30; L(attr("way"), ad_.inputs[0]); L(st_.outputs[0], ad_.inputs[2]); L(ad_.outputs[0], b.inputs["Emission Strength"])
    em = N.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (*lin(col), 1)
    ms = N.new("ShaderNodeMixShader"); ms.inputs[0].default_value = fade; L(b.outputs[0], ms.inputs[1]); L(em.outputs[0], ms.inputs[2]); L(ms.outputs[0], N["Material Output"].inputs["Surface"])
    o = S.obj("goal", v, f, m); o.data.set_sharp_from_angle(angle=math.radians(30))
    for name, vals in (("top", top), ("crack", crack), ("way", way_)): o.data.attributes.new(name, "FLOAT", "POINT").data.foreach_set("value", vals)
    ledge(st, line, zc, sl, nrm, m, base, high, now)
    print("@@ plants", st, dress_mountain(st, cx, cy, rad, hz, trail, sunset=sunset, base=base, high=high), flush=True)
    across = yaw if False else -yaw                                      # the arm lies across the view
    if flags:
        if st == "C":                                                    # lanterns 2, 3, 4 stand near lantern 1, all of life size
            fc = EVE_FLAGS if now > 25.0 else DAY_FLAGS
            for num in (2, 3, 4):
                if sunset: break
                x, y = fc[num]; z = max(.10 * max(0.0, y - 5.0) ** 1.15, hz(x, y))
                LN.build(kit(), (x, y, z), ARM, s=1.0, number=str(num), glow=1.0, face=math.radians(18), light=now > 24.5)
                plant(x, y, z, 70 + num, .30, 4, grass=False)
                LAMPS.append(((x + math.cos(ARM) * LN.ARM_REACH, y + math.sin(ARM) * LN.ARM_REACH, z + LN.LAMP_Z), 1.0))
        for num, u, side in LN.WAY:                                      # in the last stage the way goes on beyond the near ones
            if st == "C" and (num == 2 or now > 26.5): continue           # at the fire the words stand on the dark wall
            a_ = -PI / 2 + side; x, y = cx + rad * u * math.cos(a_), cy + rad * u * math.sin(a_)
            size = LN.way_size(st, u)
            i = min(range(len(line)), key=lambda k_: (line[k_][0] - x) ** 2 + (line[k_][1] - y) ** 2)
            if math.hypot(line[i][0] - x, line[i][1] - y) < rad * .09 and not line[i][4]:    # its foot stands on the path, at the turn
                x, y = line[i][0] + nrm[i][0] * line[i][3] * .5, line[i][1] + nrm[i][1] * line[i][3] * .5
            z = hz(x, y) - .03 * size
            tilt = upright(cam, (x, y, z), 2.0 * size) if sunset else None
            LN.far(kit(), (x, y, z), across, s=size, number=None, glow=1.0, face=0.0, tilt=tilt)
            LAMPS.append(((x + math.cos(across) * .95 * size, y + math.sin(across) * .95 * size, z + 1.05 * size), size))
    return hz


# ------------------------------------------------------------------ stage A: the shore
def stage_a(c, yaw, t, flash=()):
    P.lake(58.0)
    mountain("A", yaw, "A", flash, cam=c)
    gone = []
    for o in bpy.context.scene.collection.objects:                      # trees in front of a flag
        q = o.location
        if o.parent is None and o.type in ("MESH", "EMPTY") and 58.0 < q.y < 75.0 and q.z > -1 and not o.name.startswith(("flag", "farshore")):
            a_ = c.at((q.x, q.y, 1.0))
            if a_ and 735 < a_[0] < 905: gone += [o] + list(o.children_recursive)
    for o in set(gone): bpy.data.objects.remove(o)
    mist("wall_w", .35, 4.0, 50.0, 190, 1.4, "F0DEC0", .7)
    x, y, z = H.FLAG_A; LN.far(kit(), (x, y, z), -yaw, s=2.1, number="1", glow=1.0, face=0.0)
    grass = speckle(mat("shore2", "B07E28", .95, clay=False), ("8A5A1E", "B9852A", "D2A43E"), 2.6)
    for x0, x1 in ((-90, -15.9), (15.9, 90)): grid("side", x0, x1, -7, 6, 1.5, P.shore_h, grass)
    path(((1.25, -4.2), (.55, -2.2), (.15, -.9), (.34, -.15), (.95, .9), (.55, 2.0), (.95, 2.95)), .27, P.shore_h, "CDA66C", seed=2)

    def place(g):
        a, b = g.uniform(-4, 6), g.uniform(-2.5, 3.0)
        if on_path(a, b, .04): return None
        if abs(a - .2) < .4 and abs(b) < .35: return None
        return (a, b, P.shore_h(a, b))
    scatter(tufts(), 420, place, (.7, 1.25), 8)
    for a, b, r in ((-1.9, 2.5, .26), (3.1, 1.2, .24), (1.9, 2.8, .16)): rock(a, b, P.shore_h(a, b) + r * 1.3, r, 300 + int(r * 100), col="8A7866")


# ------------------------------------------------------------------ stage B: the woods end at a gap, a log lies over it
def _trunks():
    rng = random.Random(7); out = []
    for y0, y1, col, n, r0, r1 in ((14., 20., "D29A3C", 26, .16, .28), (8., 13., "A36C26", 20, .17, .28), (4.6, 7.4, "6A3C18", 13, .18, .28), (2.0, 3.8, "3A2010", 8, .20, .30)):
        for i in range(n):
            x = -9 + 13.4 * (i + rng.uniform(.1, .9)) / n; y = rng.uniform(y0, y1); out.append((x, y, rng.uniform(r0, r1), col))
    return out


def wall(name, a, b, z0, top, depth, seed, col, n=(70, 110), strata=None):
    """A rough rock face from point a to point b (plan), top(u) its upper edge, z0 its foot. It bulges `depth` to the right of a to b."""
    nu, nz = n; off = V((seed * 3.1, seed, 0)); v = []
    ax, ay = a; bx, by = b; ln = math.hypot(bx - ax, by - ay); ox, oy = (by - ay) / ln, -(bx - ax) / ln
    for j in range(nz + 1):
        for i in range(nu + 1):
            u = i / nu; z = z0 + (top(u) - z0) * j / nz; s = u * ln
            d = noise.voronoi(V((s * 1.3, z * .8, .3)) + off)[0]; cr = max(0.0, 1 - (d[1] - d[0]) / .10)
            but = 1.0 - abs(noise.noise(V((s * .9, z * .12, seed))))
            k = (.45 * noise.noise(V((s * .8, z * .55, 0)) + off) + .55 * but ** 3 - .16 * cr) * depth * min(1.0, (top(u) - z) / .5) * min(1.0, 4 * u + .05, 4 * (1 - u) + .05)
            v.append((ax + (bx - ax) * u + ox * k, ay + (by - ay) * u + oy * k, z))
    w = nu + 1
    f = [(j * w + i, j * w + i + 1, (j + 1) * w + i + 1, (j + 1) * w + i) for j in range(nz) for i in range(nu)]
    m = mat(name, col, .95, spec=.12)
    if strata: speckle(m, strata, 1.1)
    o = S.obj(name, v, f, m); o.data.set_sharp_from_angle(angle=math.radians(30)); return o


def bark_(m):
    """Ridges up the trunk, so that a far trunk is not a plain stripe."""
    t = m.node_tree; N = t.nodes; L = t.links.new; b = N["Principled BSDF"]; base = tuple(b.inputs["Base Color"].default_value)
    tc = N.new("ShaderNodeTexCoord"); mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (11, 11, 1.5); L(tc.outputs["Object"], mp.inputs["Vector"])
    nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 1.0; nz.inputs["Detail"].default_value = 3; nz.inputs["Distortion"].default_value = .5; L(mp.outputs[0], nz.inputs["Vector"])
    r = N.new("ShaderNodeValToRGB"); e = r.color_ramp.elements; e[0].position, e[1].position = .40, .62
    e[0].color = (base[0] * .35, base[1] * .35, base[2] * .35, 1); e[1].color = (min(1, base[0] * 1.45), min(1, base[1] * 1.45), min(1, base[2] * 1.45), 1)
    L(nz.outputs["Fac"], r.inputs[0]); L(r.outputs[0], b.inputs["Base Color"])
    if b.inputs["Emission Strength"].default_value > 0: L(r.outputs[0], b.inputs["Emission Color"])


def stage_b(c, yaw, t, rain_on=False):
    L_, R_ = H.EDGE_L, H.EDGE_R
    mountain("B", yaw, "B" if t < 6.5 else "B2", cam=c)
    ground = speckle(mat("litter", "8A4A1C", .95, clay=False), ("6E3514", "9A561E", "C58A2A"), 3.0)
    hf = lambda x, y: .012 * noise.noise((x * .7, y * .7, 1.0))
    grid("floor", -40, L_, -3.4, 24, .25, hf, ground)
    S.ground_h = hf
    # the cake: front faces towards us, the two sides of the gap
    wall("frontL", (-30, -3.4), (L_, -3.4), -16, lambda u: -.02, 1.5, 3, "7A5238", (260, 120), ("4E2E1E", "7A5238", "97684A"))
    wall("sideL", (L_, -3.4), (L_, 9.0), -16, lambda u: -.02, .7, 4, "5E3E2C", (90, 120), ("3A241A", "5E3E2C", "7A543A"))
    wall("sideR", (R_, 9.0), (R_, -3.4), -16, lambda u: -.02, .7, 9, "55463A", (90, 120), ("382C24", "55463A", "74604E"))
    prof = lambda x: H.herm(x, [(R_, -.02), (R_ + 1.3, .1), (R_ + 2.8, .6), (R_ + 6, 2.6), (R_ + 22, 7.0)])
    wall("frontR", (R_, -3.4), (R_ + 22, -3.4), -16, lambda u: prof(R_ + 22 * u), 1.5, 7, "6A584A", (220, 140), ("46382E", "6A584A", "88735E"))
    grid("topR", R_, R_ + 22, -3.4, 4.0, .25, lambda x, y: prof(x) + .08 * noise.noise((x * 2.3, y * 2.3, 0)) * min(1, (x - R_)), mat("topR", "75685C", .95, spec=.12))
    wall("backR", (R_ + 2.6, 3.4), (R_ + 20, 3.4), -1, lambda u: prof(R_ + 2.6 + 17.4 * u) + .5 * min(1, 6 * u), .9, 12, "5C524A", (90, 60), ("3C342E", "5C524A", "7A6E62"))
    rng = random.Random(5); sprig = tufts()
    for i in range(40):
        side = rng.random() < .5
        x, z = (rng.uniform(1.0, L_ - .2), rng.uniform(-7, -.4)) if side else (rng.uniform(R_ + .2, R_ + 3.5), rng.uniform(-7, -.4))
        S.inst(sprig[i % 3], (x, -3.75, z), (rng.uniform(.3, .9), 0, rng.random() * 6.28), (1.2,) * 3)
    wall("edgeL", (L_ - .85, -3.80), (L_ + .16, -2.95), -16, lambda u: -.015, 1.0, 41, "7A5238", (40, 170), ("42291B", "7A5238", "96745A"))      # the corner as one broken rock edge
    wall("edgeR", (R_ - .16, -2.95), (R_ + .85, -3.80), -16, lambda u: -.015, 1.0, 43, "66564A", (40, 170), ("382C24", "66564A", "8A7662"))
    # the gap is deep: tiny tree tops far down, mist layer on layer
    for i in range(5):
        z = -4.0 - i * 1.7; y = 14 - i * 2.2; r2 = random.Random(20 + i)
        mist(f"wall_g{i}", z - 3.0, 6.0, y + .5, 30, 7.0, ("8E8694", "9A929E", "A69EA8", "B2AAB2", "BEB6BC")[i], .80)
        for k in range(30): S.pine(r2.uniform(1.0, 10.5), y - .3, r2.uniform(.34, .62), k % 3, z=z - .55 + r2.uniform(-.25, .25))
    # the log, dead straight, its top 3 cm over the earth
    bark = speckle(mat("logm", "5A3418", .95), ("3E2210", "5F3819", "7A4C24"), 9.0)
    r = H.LOG_R; zc = H.LOG_TOP - r; bl = S.Blob(); n = 16; x0, x1 = L_ - .4, R_ + .4; rg = random.Random(8)
    for i in range(n):
        a, b = x0 + (x1 - x0) * i / n, x0 + (x1 - x0) * (i + 1) / n
        bl.capsule((a, 0, zc), (b, 0, zc), r, r, 24, 4)
    if not B7:
        for x in (L_ + .7, L_ + 2.1): bl.capsule((x, 0, zc - .12), (x + .05, -.1, zc - .46), .06, .03)
    bl.make("log", bark, .016, None, 0)
    S.Blob().ball((0, 0, 0), r * .96, (.12, 1, 1)).make("logend", mat("endwood", "D8B070", .9, clay=False), .012, None, 0, loc=(x0 - r * .9, 0, zc))
    # the root in his way: it comes out of the foot of a tree, lies flat, and his toe is under it
    x = H.ROOT_X; bl = S.Blob()
    mx_, my_ = H.MOUNT["B"][0], H.MOUNT["B"][1]
    open_ = [(tx, ty, tr) for tx, ty, tr, _ in _trunks() if not (tx > L_ - .5 and ty < 9) and all(abs(tx - (g.p[0] + (mx_ - g.p[0]) * (ty - g.p[1]) / (my_ - g.p[1]))) >= .085 * (ty - g.p[1]) for g in (GAP_CAMS or [c]))]
    tx, ty, tr = min(open_, key=lambda q: math.hypot(q[0] - (x + .7), q[1] - 2.4))
    over = V((x + .04, -.12, .055))
    toe = V(K.solve(H.pose(H.TRIP + .08))[0]["bootR"].at((0, .14, -.02))); over = toe + V((.0, -.085, .105))     # film: the root stands where his toe will meet it
    rpath = [V((tx, ty - tr, .20)), V(((tx + x) / 2 + .22, ty * .52, .055)), V((x + .38, .52, .05)), over, V((over.x - .42, over.y - .14, .025)), V((over.x - .82, over.y - .24, -.07))]
    wid = (.26, .15, .115, .072, .055, .02)
    rg_ = random.Random(14)
    for i in range(len(rpath) - 1):
        p0, p1 = rpath[i], rpath[i + 1]; n_ = max(3, int((p1 - p0).length / .05))
        for k in range(n_ + 1):
            u = k / n_; p_ = p0.lerp(p1, u); w_ = (wid[i] + (wid[i + 1] - wid[i]) * u) * rg_.uniform(.88, 1.12)
            squash = 1.0 if (p_ - over).length < .2 else .55
            bl.ball((p_.x + rg_.uniform(-.012, .012), p_.y + rg_.uniform(-.012, .012), p_.z), w_, (1, 1, squash), 12, 8)
    for i, d_ in ((2, (.34, -.28, -.03)), (1, (.55, -.05, -.05)), (1, (-.50, -.10, -.05))):
        bl.capsule(rpath[i], rpath[i] + V(d_), wid[i] * .5, .012)
    for k in range(5): bl.capsule((tx, ty, .5), (tx + rg_.uniform(-.5, .5), ty - tr - rg_.uniform(.1, .5), -.03), tr * .55, .05)     # the flare of the trunk's foot
    bl.make("root", speckle(mat("triproot", "6E5232", .95), ("2A1C10", "6E5232", "8E7048"), 7.0), .012, None, 1)
    # trunks, with a gap in them towards the mountain
    boughs = [P.bough_src(k, col) for k, col in enumerate(("7A4A10", "B8801C", "D6A534", "4E5A22"))]
    mx, my = H.MOUNT["B"][0], H.MOUNT["B"][1]
    def off_gap(x, y): return x - (c.p[0] + (mx - c.p[0]) * (y - c.p[1]) / (my - c.p[1]))
    barks = {}
    for i, (x, y, rr, col) in enumerate(_trunks()):
        if x > L_ - .5 and y < 9: continue
        if any(abs(x - (g.p[0] + (mx - g.p[0]) * (y - g.p[1]) / (my - g.p[1]))) < .085 * (y - g.p[1]) for g in (GAP_CAMS or [c])): continue
        m = barks.get(col)
        if m is None:
            m = barks[col] = mat("bark" + col, col, .95, clay=False)
            if col in ("D29A3C", "A36C26") and t >= 6.5: m = barks[col] = mat("barkg" + col, "8A7464" if col == "D29A3C" else "6A5040", .95, clay=False); bb = m.node_tree.nodes["Principled BSDF"]; bb.inputs["Emission Color"].default_value = (*lin("7A6A62"), 1); bb.inputs["Emission Strength"].default_value = .16 if col == "D29A3C" else .06
            elif col in ("D29A3C", "A36C26"):
                bb = m.node_tree.nodes["Principled BSDF"]; bb.inputs["Emission Color"].default_value = (*lin(col), 1); bb.inputs["Emission Strength"].default_value = .45 if col == "D29A3C" else .2
            if B7: bark_(m)
        S.lathe("trunk", [(rr * 1.6, -.05), (rr * 1.12, .2), (rr, .7), (rr * .9, 4.0), (rr * .76, 10.0)] + ([(rr * .6, 45.0)] if t >= 6.5 else []), m, 18, None, loc=(x, y, 0), wob=.07, seed=i)
        if y < 13:
            for j in range(5):
                z = rng.uniform(2.4, 6.0); a = rng.random() * 6.28; s = rng.uniform(.7, 1.15)
                if abs(off_gap(x, y)) < .15 * (y - c.p[1]) and z < 4.5: continue
                if BOUGH_OK and not BOUGH_OK(x, y, z): continue
                S.inst(boughs[rng.randrange(4)], (x + math.cos(a) * rr * .7, y + math.sin(a) * rr * .7, z), (0, rng.uniform(-.1, .2), a), (s, s, s))
        if t >= 6.5 and y < 9:                                       # seen from far off, the last trunks must not be bare poles
            for j in range(9):
                z = .7 + j * .34; a = j * 2.4 + i; s = 1.5 - j * .06
                if BOUGH_OK and not BOUGH_OK(x, y, z): continue
                S.inst(boughs[j % 4], (x + math.cos(a) * rr * .7, y + math.sin(a) * rr * .7, z), (0, .12, a), (s, s, s))
    for i in range(240):
        x, y, z = rng.uniform(-9, L_), rng.uniform(2.5, 12), rng.uniform(3.4, 7.5)
        if abs(off_gap(x, y)) < .2 * (y - c.p[1]) and z < 1.4 + .3 * (y - c.p[1]): continue
        if BOUGH_OK and not BOUGH_OK(x, y, z): continue
        S.inst(boughs[rng.randrange(4)], (x, y, z), (rng.uniform(-.3, .3), rng.uniform(-.2, .4), rng.random() * 6.28), (rng.uniform(.9, 1.5),) * 3)
    if t >= 6.5:
        rp = random.Random(31)
        for i in range(34):
            x, y = rp.uniform(-8, L_ - .9), rp.uniform(1.6, 9)
            s_ = rp.uniform(.7, 1.6)
            if PINE_OK is None or PINE_OK(x, y, s_): S.pine(x, y, s_, i % 3, z=0)
    path(((-7.0, -.30), (-3.0, .12), (-.5, -.10), (1.4, -.05), (2.9, .06), (L_ - .02, .0)), .36, hf, "C49258", seed=5, stones=False)
    src = D.leaf_src()
    scatter(src, 1900, lambda g: (lambda x, y: None if on_path(x, y, -.03) and g.random() < .93 else (x, y, .012 + .02 * g.random()))(g.uniform(-6, L_ - .06), g.uniform(-3.3, 5)), (.05, .10), 6, .5)
    scatter(tufts(), 130, lambda g: (lambda x, y: None if on_path(x, y, .05) else (x, y, 0))(g.uniform(-6, L_ - .15), g.uniform(.7, 6)), (.7, 1.3), 8)
    for name_, n_, size_, sd in (("log", 46, .10, 11), ("frontL", 70, .17, 12), ("frontR", 60, .17, 13), ("edgeL", 26, .14, 14), ("edgeR", 26, .14, 15), ("topR", 40, .16, 16)):
        ob = bpy.context.scene.collection.objects.get(name_)
        if ob: bpy.context.view_layer.update(); moss_on(ob, n_, size_, sd, tufts_too=name_ != "log", front=(lambda c_, nor: nor.y < .3 and nor.z > -.3 and c_.z > -5 and not (name_ == "log" and c_.z > H.LOG_TOP - .02)))


# ------------------------------------------------------------------ stage C: ridge, far side, flag 1, camp
CUT_END = 19.0


LIP_DROP = .16


def _footholds():
    return [(p[2], p[3], p[5]) for feet in H.FEET_R.P for p in feet]


def stage_c(c, yaw, t, haze, lip="on"):
    """lip: 'on' whole, 'sag' dropped with the dark crack, 'gone'."""
    S.ground_h = lambda x, y: 0.0
    mountain("C", yaw, haze, flash=(), sunset=25.0 < t < 26.5, now=t, cam=c)
    foot = _footholds()
    ss = [-5.0 + .1 * i for i in range(int((CUT_END + 5.0) / .1) + 1)]
    nu = 80
    def umin(s): return -.65 - 8.0 * smooth(.3, 2.2, s)
    colors = []; v = []; worn = []
    for s in ss:
        lo, hi = umin(s), H.cut(s); base = H.rise(s, True)
        h = math.radians(H.heading(s) if s >= 0 else H.RIDGE_DIR); px, py = H.way(s)
        for j in range(nu + 1):
            u = lo + (hi - lo) * j / nu; x, y = px + u * math.cos(h), py - u * math.sin(h); z = base
            if s < .75:                                                      # bare rock: broken, flat where a boot stands
                d = noise.voronoi((x * 2.2, y * 2.2, z * 1.5))[0]; cr = max(0.0, 1 - (d[1] - d[0]) / .10)
                k = min((math.hypot(x - fx, y - fy) for fx, fy, _ in foot), default=9)
                z += (.14 * noise.noise((x * 1.6, y * 1.6, 3.0)) - .09 * cr) * smooth(.17, .40, k)
            else:
                z += .025 * noise.noise((x * 2.6, y * 2.6, 0)) + .05 * noise.noise((x * .7, y * .7, 2)) * smooth(.3, 1.4, abs(u))
            far_ = max(0.0, -u - 1.6)
            if far_ > 0 and s >= -.28:
                q = smooth(.75, 2.0, s); z = max(-1.2, z - (.55 * far_ + .25 * far_ ** 1.5) * q + .25 * q * noise.noise((x * .5, y * .5, 7)) * min(1, far_))
            v.append((x, y, z))
            step = 1.0 if (s * 3.1 + noise.noise((s * 1.3, 2.0, 0))) % 1.0 < .72 else .15          # broken into worn steps
            worn.append((1.0 - smooth(.13, .30, abs(u - .04 * noise.noise((s * 2.1, 0, 5))))) * step if s < .1 else 0.0)
    w = nu + 1
    gap_lo = -.60 if lip == "sag" else -.28
    def part(s):
        return "rock" if s < gap_lo else "lip" if s < .75 else "mud"
    faces = {"rock": [], "lip": [], "mud": []}
    for i in range(len(ss) - 1):
        for j in range(nu): faces[part(ss[i] + .05)].append((i * w + j, i * w + j + 1, (i + 1) * w + j + 1, (i + 1) * w + j))
    stone = speckle(mat("ridge", "6A5C50", .92, spec=.25), ("55483E", "6E6054", "83735F"), 2.4)
    wet = speckle(mat("lipm", "5A3418", .28, clay=False), ("43260F", "5E3A1C", "714624"), 5.0)
    mud = speckle(mat("slide", "8A6244", .8, clay=False), ("6B4530", "8A6244", "9C7350"), 1.3)
    for name, m_, dz in (("rock", stone, 0), ("lip", wet, -.09 if lip == "sag" else 0), ("mud", mud, 0)):
        if name == "lip" and lip in ("gone", "sag"): continue
        used = sorted({k for f in faces[name] for k in f}); idx = {k: n for n, k in enumerate(used)}
        o = S.obj("g_" + name, [(v[k][0], v[k][1], v[k][2] + dz) for k in used], [tuple(idx[k] for k in f) for f in faces[name]], m_)
        o.data.set_sharp_from_angle(angle=math.radians(36))
        if name == "rock":
            o.data.attributes.new("worn", "FLOAT", "POINT").data.foreach_set("value", [worn[k] for k in used])
            t_ = m_.node_tree; N = t_.nodes; L = t_.links.new; b = N["Principled BSDF"]; inp = b.inputs["Base Color"]
            at_ = N.new("ShaderNodeAttribute"); at_.attribute_name = "worn"; mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"
            L(at_.outputs["Fac"], mx.inputs[0]); L(inp.links[0].from_socket, mx.inputs[6]); mx.inputs[7].default_value = (*lin("C9A37A"), 1); L(mx.outputs[2], inp)
            bpy.context.view_layer.update(); moss_on(o, 130, .085, 17, front=lambda c_, nor: H.near(c_.x, c_.y)[1] > .24 or H.near(c_.x, c_.y)[1] < -.34)
    # the cut faces, on our side and behind the ridge
    for side, col, nm in ((nu, "4A3022", "cutfront"), (0, "55483E", "cutback")):
        cv = []; nz = 40
        for i, s in enumerate(ss):
            x, y, z = v[i * w + side]
            h = math.radians(H.heading(s) if s >= 0 else H.RIDGE_DIR); ox, oy = math.cos(h), -math.sin(h)
            if side == 0: ox, oy = -ox, -oy
            drop = -.09 if lip == "sag" and -.28 <= s < .75 else 0
            for k in range(nz + 1):
                q = (k / nz) ** 1.6; zz = z + drop - q * (z + 9.0)
                d = noise.voronoi((s * 1.4, zz * 1.1, 5.0))[0]; cr = max(0.0, 1 - (d[1] - d[0]) / .12)
                out = (.25 * noise.noise((s * 1.1, zz * .7, side)) - .14 * cr + .5 * q) * min(1.0, k / 3)
                cv.append((x + ox * out, y + oy * out, zz))
        fc = {"r": [], "e": []}
        for i, s in enumerate(ss[:-1]):
            if (lip != "on" and gap_lo <= s < .75) or (side == 0 and s > 1.2): continue
            for k in range(nz): fc["r" if s < .75 else "e"].append((i * (nz + 1) + k, (i + 1) * (nz + 1) + k, (i + 1) * (nz + 1) + k + 1, i * (nz + 1) + k + 1))
        for kk, fl in fc.items():
            if not fl: continue
            o = S.obj(nm + kk, cv, fl, speckle(mat(nm + kk, col if kk == "e" else "6A5C50", .95, spec=.1), ("3A2418", "4E3222", "65452C") if kk == "e" else ("4A3E36", "5E5146", "77695A"), 1.6))
            o.data.set_sharp_from_angle(angle=math.radians(34))
    if lip == "sag" and B7_ROCK:                                     # job 7: until the ground drops, the rock goes on from the ridge to the ledge
        def piece(name, rows, cols, index, verts, m_):
            used, faces_ = {}, []
            for i in rows:
                for j in cols:
                    q = [index(i, j), index(i, j + 1), index(i + 1, j + 1), index(i + 1, j)]
                    faces_.append(tuple(used.setdefault(k, len(used)) for k in q))
            o = S.obj(name, [verts[k] for k in sorted(used, key=used.get)], faces_, m_); o.data.set_sharp_from_angle(angle=math.radians(36))
        stone_rows = [i for i in range(len(ss) - 1) if gap_lo <= ss[i] + .05 < -.28]
        wet_rows = [i for i in range(len(ss) - 1) if -.28 <= ss[i] + .05 < -.08]
        piece("bridge_top", stone_rows, range(nu), lambda i, j: i * w + j, v, stone); piece("bridge_lip", wet_rows, range(nu), lambda i, j: i * w + j, v, wet)
        face_m = speckle(mat("bridgef", "6A5C50", .95, spec=.1), ("4A3E36", "5E5146", "77695A"), 1.6)
        under_rows = [i for i in range(len(ss) - 1) if gap_lo <= ss[i] + .05 < .75]          # in front the rock goes on under the wet ledge, up to the mud: no edge left standing
        for side, name in ((nu, "bridge_front"), (0, "bridge_back")):
            fv = []; nz = 40
            for i, s in enumerate(ss):
                x, y, z = v[i * w + side]; h = math.radians(H.heading(s) if s >= 0 else H.RIDGE_DIR); ox, oy = math.cos(h), -math.sin(h)
                if side == 0: ox, oy = -ox, -oy
                for k in range(nz + 1):
                    q = (k / nz) ** 1.6; zz = z - q * (z + 9.0)
                    d = noise.voronoi((s * 1.4, zz * 1.1, 5.0))[0]; cr = max(0.0, 1 - (d[1] - d[0]) / .12)
                    out = (.25 * noise.noise((s * 1.1, zz * .7, side)) - .14 * cr + .5 * q) * min(1.0, k / 3)
                    if s > -.14:                                          # behind and below the ledge's own front
                        out = min(out, .5 * q - .05); zz -= .24 * (1 - q) * smooth(-.14, -.04, s)
                    fv.append((x + ox * out, y + oy * out, zz))
            piece(name, under_rows if side == nu else stone_rows + wet_rows, range(nz), lambda i, k: i * (nz + 1) + k, fv, face_m)
    if lip == "sag":                                                  # one solid slab of wet earth hangs lower, and one clean dark gap opens behind it
        def pt(sv, u, dz):
            x, y = H.way(sv); h = math.radians(H.heading(sv) if sv >= 0 else H.RIDGE_DIR); return (x + u * math.cos(h), y - u * math.sin(h), H.rise(sv) + dz)
        ns, sa, sb = 16, -.14, .76; bv = []
        for i in range(ns + 1):
            sv = sa + (sb - sa) * i / ns; hi_ = H.cut(sv) + .03
            thick = .36 + .04 * noise.noise((sv * 5, 2, 0))
            bv += [pt(sv, -.62, -LIP_DROP), pt(sv, hi_, -LIP_DROP), pt(sv, hi_ - .07, -LIP_DROP - thick), pt(sv, -.55, -LIP_DROP - thick)]
        bf = [(4 * i + j, 4 * i + 4 + j, 4 * i + 4 + (j + 1) % 4, 4 * i + (j + 1) % 4) for i in range(ns) for j in range(4)]
        bf += [(0, 1, 2, 3), (4 * ns + 3, 4 * ns + 2, 4 * ns + 1, 4 * ns)]
        o = S.obj("slab", bv, bf, speckle(mat("slabm", "5E3A1C", .22, clay=False), ("39200E", "5E3A1C", "7E5128"), 4.0), smooth=True)
        md = o.modifiers.new("rm", "REMESH"); md.mode = "VOXEL"; md.voxel_size = .022; md.use_smooth_shade = True
        tx = bpy.data.textures.new("lump", "CLOUDS"); tx.noise_scale = .16
        dm = o.modifiers.new("d", "DISPLACE"); dm.texture = tx; dm.strength = .07; dm.mid_level = .5; dm.texture_coords = "GLOBAL"
        rl = random.Random(4); sl = S.Blob()
        for i in range(14):
            sv = sa + (sb - sa) * (i + .5) / 14; sl.ball(pt(sv, H.cut(sv) + .02, -LIP_DROP - rl.uniform(.02, .07)), rl.uniform(.035, .06))
        sl.make("sliplip", mat("slabm2", "70471F", .2, clay=False), .016, None, 1)
        black = S.mat("p_black", "0A0503", 1, clay=False)
        S.obj("gap", [pt(-.61, .17, -.015), pt(-.13, .17, -LIP_DROP - .03), pt(-.37, .17, -1.7), pt(-.61, -.55, -.015), pt(-.13, -.55, -LIP_DROP - .03), pt(-.37, -.55, -1.7)],
              [(0, 1, 2), (5, 4, 3), (0, 2, 5, 3), (2, 1, 4, 5)], black, smooth=False)
    rg = random.Random(21)
    for i in range(26):                                              # loose stones on the crest, none on his way
        s = rg.uniform(-4.5, -.4); u = rg.uniform(-.5, .2); r = rg.uniform(.04, .14)
        x, y = H.way(s); y -= u
        if abs(u) < .22: continue
        rock(x, y, H.rise(s) + r * 1.0, r, 400 + i, col="75675A")
    # the groove he ploughs
    if t > 12.9:
        s1 = min(H.S_STOP + .35, H.slide_at(min(t, H.STOP))[0] + .3)
        pts = []; s = .9
        while s < s1:
            x, y = H.way(s); pts.append((x, y)); s += .35
        prof = ((-.50, .00), (-.40, .060), (-.30, .030), (-.18, .012), (0, .008), (.18, .012), (.30, .030), (.40, .060), (.50, .00))
        gv = []; s = .9; n = 0; k = len(prof)
        while s < s1:
            x, y = H.way(s); h = math.radians(H.heading(s)); run = min(1.0, .25 + (s - .9), .2 + 1.4 * (s1 - s))
            for u, lz in prof:
                u = u * (1 + .5 * noise.noise((s * 2.7, u * 5, 3))) * run
                gv.append((x + u * math.cos(h), y - u * math.sin(h), H.rise(s) + lz * run * (1 + 1.2 * noise.noise((s * 5, u * 7, 1))) + .006))
            s += .08; n += 1
        S.obj("groove", gv, [(k * i + j, k * i + j + 1, k * (i + 1) + j + 1, k * (i + 1) + j) for i in range(n - 1) for j in range(k - 1)], speckle(mat("groovem", "6E4628", .45, clay=False), ("4A2C18", "6E4628", "8A5C38"), 6.0))
        rg = random.Random(2); mm_ = [mat("clod" + str(i), col, .5) for i, col in enumerate(("4A2C18", "5E3A20", "3E2414"))]
        def clod(p, r, i):
            S.Blob().ball((0, 0, 0), r, (1, 1, .8), 12, 8).ball((r * .8, 0, 0), r * .6).ball((-r * .4, r * .7, 0), r * .5).make("clod", mm_[i % 3], r * .2, None, 1, loc=p)
        for side in (-1, 1):                                          # raised lips of the groove
            s = 1.2
            while s < s1 - .6:
                x, y = H.way(s); h = math.radians(H.heading(s)); u = side * rg.uniform(.42, .56); r = rg.uniform(.035, .075)
                clod((x + u * math.cos(h), y - u * math.sin(h), H.rise(s) + r * .4), r, rg.randrange(3))
                s += rg.uniform(.16, .34)
        if t > 15.3:
            for i in range(26):
                s = H.S_STOP + rg.uniform(.50, .80); u = rg.uniform(-.55, .55); x, y = H.way(s); h = math.radians(H.heading(s)); r = rg.uniform(.05, .11) * (1 - .5 * abs(u))
                clod((x + u * math.cos(h), y - u * math.sin(h), H.rise(s) + r * .5), r, i)
    # the foot of the mountain: red heather ground, the lake behind on the left
    soil = speckle(mat("heath", "9A4A2A", .95, clay=False), ("7E3A24", "9E4E2E", "B0683A"), 1.1)
    def mz(x, y): return .10 * max(0.0, y - 5.0) ** 1.15 - .035 + .015 * noise.noise((x * 1.3, y * 1.3, 0))     # flat: the mountain mesh does the climbing
    grid("meadow", -4.6, 22, -9, 12, .2, mz, soil)
    path(((-.05, .55), (.10, 1.6), (.30, 2.6), (1.25, 4.1)), .30, mz, "C08A5C", seed=9)
    path(((1.25, 4.1), (2.55, 6.4), (3.25, 8.8)), .27, mz, "8E603E", seed=10, stones=False)
    grid("meadow2", -4.6, 40, 12, 40, 1.0, lambda x, y: -.6 + .0 * x, soil)
    water = mat("water3", "A9BEBC", .05, metal=1.0, clay=False)
    S.obj("lake", [(-120, -20, -.55), (-3.2, -6, -.55), (-1, 30, -.55), (10, 90, -.55), (-120, 90, -.55)], [(0, 1, 2, 3, 4)], water, smooth=False)
    far = mat("farland", "8A5A3A", 1.0, clay=False)
    S.obj("farground", [(-300, 60, -.7), (300, 60, -.7), (300, 420, 4), (-300, 420, 4)], [(0, 1, 2, 3)], far, smooth=False)
    rg = random.Random(9)
    for i in range(46): S.pine(rg.uniform(-70, -14), rg.uniform(52, 72), rg.uniform(1.6, 3.2), i % 3, z=-.4)
    heather = [S.tuft_src(k, 40 + k) for k in range(3)]
    if True:
        red = [mat("heather" + str(k), col, .9, clay=False) for k, col in enumerate(("B8482A", "7E2E22", "D27A34"))]
        for k, o in enumerate(heather):
            o.data = o.data.copy(); o.data.materials.clear(); o.data.materials.append(red[k])
    fx, fy = H.FLAG[0], H.FLAG[1]
    def place(g):
        x, y = g.uniform(-4.4, 11), g.uniform(-7, 11)
        s, side = H.near(x, y)
        if on_path(x, y, .06): return None
        if abs(side) < (.75 if s < 18.6 else .55) and 14 < s < 21.5: return None
        if math.hypot(x, y) < 1.0 or math.hypot(x - H.SEAT[0], y - H.SEAT[1]) < .8 or math.hypot(x - H.FIREPIT[0], y - H.FIREPIT[1]) < .5: return None
        if H.rise(s) > .12 and abs(side) < H.cut(s): return None
        return (x, y, mz(x, y))
    scatter(heather, 2400, place, (.45, .8), 9)
    for i, (x, y, r) in enumerate(((3.2, -2.6, .16), (-1.6, 3.4, .12))): rock(x, y, mz(x, y) + r * .7, r, 900 + i, col="6E5F55")
    if not 25.0 < t < 26.5:
        lit = t >= H.HAND - 1e-6                                          # it burns brighter once his hand is on the post
        L1 = LN.build(kit(), (H.FLAG[0], H.FLAG[1], 0.0), ARM, s=1.0, number="1", glow=2.8 if lit else 1.0, face=math.radians(20))
        if t > 25.0: L1["swing"].location.z += .13                       # at the fire the lamp hangs a little higher, clear of his hair
        plant(H.FLAG[0], H.FLAG[1], 0.0, 11, .34, 6)
        LAMPS.append(((H.FLAG[0] + math.cos(ARM) * LN.ARM_REACH, H.FLAG[1] + math.sin(ARM) * LN.ARM_REACH, LN.LAMP_Z), 1.0))
