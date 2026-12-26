"""The film as numbers: three stages, every step, the stumble, the slide, the hat, the camera. Plain Python, no Blender.
Metres and seconds, 30 pictures a second. x = right, y = away from the camera, z = up. A direction in degrees: 0 = away, 90 = right."""
import bisect, math, os, sys
from functools import lru_cache
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import hiker as K
from hiker import Rx, Ry, Rz, mm, mv, add, sub, mul, lerp, F

FPS, LEN = 30, 32.0
W, HH = 1080, 1920
PI = math.pi
# ------------------------------------------------------------------ the marks (120 beats a minute: a beat is 0.5 s, 16 bars of 2 s)
HATSLIP, DOWN, SIGN1, OFF = .32, 1.5, 2.15, 2.45                      # his hat drops over his eyes; his finger comes down the mountain; DAY 1 opens; he walks off
TREE = 3.5                                                           # a trunk covers the lens: stage A to stage B
TRIP, SAVED, TADA, LOOK, RAIN = 5.0, 6.5, 6.8, 7.4, 8.0              # the toe meets the root; the hat is back on his head; ta-da; he looks down; it rains
ROCK = 9.0                                                           # a rock covers the lens: stage B to stage C
POINT, SAG, GO = 11.25, 11.6, 12.0                                   # he points at flag 1; the ground drops a hand; it goes
HATOFF, STOP = 12.86, 15.5                                           # the hat leaves; he lies still, short of the flag
PAT, HATIN, FLOP, STARE = 16.4, 17.0, 18.0, 18.25                    # "where is my hat?"; it comes by; it lies down at the flag; he looks at us
UP, KNEE = 19.10, 19.60                                              # he gets up; he rests on one knee until 20.20 (picture e2b)
STEPS = [20.7, 21.4, 22.1, 22.8]                                     # his last steps, one every 0.7 s
HAND, LEAVE = 23.5, 24.4                                             # his hand on the pole: DAY 1 DONE; the camera looks up
SWAP, PEAK, FIRE = 25.6, 25.8, 26.85                                 # he is out of the picture: standing becomes sitting; the top; back down at the fire
HATFALL, LINE, BALL, LOGO = 27.05, 27.3, 28.3, 29.0                  # the hat slides off; "That'll do for today."; the lime ball leaves flag 1; it is the Halve mark


def s01(t):
    t = min(1., max(0., t)); return t * t * (3 - 2 * t)


def herm(t, KK):
    """A smooth curve through (time, value) marks. It never overshoots, and it rests where two marks are equal."""
    if t <= KK[0][0]: return KK[0][1]
    if t >= KK[-1][0]: return KK[-1][1]
    i = bisect.bisect_right([k[0] for k in KK], t) - 1
    (t0, a), (t1, b) = KK[i], KK[i + 1]; h = t1 - t0

    def tan(j):
        if j <= 0 or j >= len(KK) - 1: return 0.
        w0, w1 = KK[j][0] - KK[j - 1][0], KK[j + 1][0] - KK[j][0]
        d0, d1 = (KK[j][1] - KK[j - 1][1]) / w0, (KK[j + 1][1] - KK[j][1]) / w1
        if d0 * d1 <= 0: return 0.
        lim = 3 * min(abs(d0), abs(d1)); return max(-lim, min(lim, (d0 * w1 + d1 * w0) / (w0 + w1)))
    m0, m1, u = tan(i), tan(i + 1), (t - t0) / h
    return a * (1 + 2 * u) * (1 - u) ** 2 + m0 * h * u * (1 - u) ** 2 + b * u * u * (3 - 2 * u) + m1 * h * u * u * (u - 1)


def K_(t, *m): return herm(t, list(m))


def pulse(t, t0, up, down):
    """0, up to 1 in `up` seconds from t0, back to 0 in `down` seconds."""
    if t <= t0 or t >= t0 + up + down: return 0.
    return s01((t - t0) / up) if t < t0 + up else 1 - s01((t - t0 - up) / down)


def win(t, a, b, fade=.2): return s01((t - a) / fade) * (1 - s01((t - b) / fade))


def stage(t): return 'A' if t < TREE - 1e-9 else 'B' if t < ROCK - 1e-9 else 'C'


# ------------------------------------------------------------------ stage B: the woods end at a gap, a log lies over it
EDGE_L, EDGE_R = 4.10, 7.00                                          # the two edges of the gap
LOG_TOP, LOG_R = .03, .20                                            # the log is dead straight; its top is one height, 3 cm over the ground
ROOT_X, ROOT_Z = 1.74, .13                                           # where his toe meets the root

# ------------------------------------------------------------------ stage C: ridge, far side, flag 1. s = metres along his way, 0 = the crest. He lies still at x 0, y 0
HEAD0, HEAD1 = 60., 14.                                              # he starts across the picture and ends going into it
S_BEND, S_STOP, RIDGE_DIR = (6.5, 14.4), 17.6, 88.
SLOPE = [(-3.2, .55), (-.55, .55), (-.25, .0), (.55, -.05), (.95, -.70), (6.6, -.70), (7.7, -.30), (8.3, -.55), (11.2, -.50), (15.0, -.06), (17.0, 0.), (40., 0.)]
LIP_AT, LIP_L, LIP_H = 7.9, .55, .15                                 # a lip of mud: it throws him, once, briefly


def heading(s): return HEAD0 if s <= S_BEND[0] else HEAD0 + (HEAD1 - HEAD0) * s01((s - S_BEND[0]) / (S_BEND[1] - S_BEND[0]))


def _path():
    ds = .02; x = y = 0.; P = [(0., 0.)]
    for i in range(int(24 / ds)): a = math.radians(heading((i + .5) * ds)); x += math.sin(a) * ds; y += math.cos(a) * ds; P.append((x, y))
    ox, oy = P[int(round(S_STOP / ds))]; return ds, [(a - ox, b - oy) for a, b in P]


_DS, _P = _path()
CREST = _P[0]


def way(s):
    """The point of his way at s, on the plan."""
    if s < 0: a = math.radians(RIDGE_DIR); return CREST[0] + s * math.sin(a), CREST[1] + s * math.cos(a)
    u = min(len(_P) - 1.001, s / _DS); i = int(u); f = u - i; return _P[i][0] + (_P[i + 1][0] - _P[i][0]) * f, _P[i][1] + (_P[i + 1][1] - _P[i][1]) * f


def _slope(s):
    if s <= SLOPE[0][0]: return SLOPE[0][1]
    for (a, u), (b, v) in zip(SLOPE, SLOPE[1:]):
        if s <= b: return u + (v - u) * s01((s - a) / (b - a))
    return 0.


_Z0, _ZD = -4.0, .02
_Z = [0.]
for _i in range(int(28 / _ZD)): _Z.append(_Z[-1] + _slope(_Z0 + (_i + .5) * _ZD) * _ZD)
_zs = _Z[int(round((S_STOP - _Z0) / _ZD))]; _Z = [z - _zs for z in _Z]


def rise(s, lip=True):
    """Height of the ground along his way. 0 where he lies still."""
    u = max(0., min(len(_Z) - 1.001, (s - _Z0) / _ZD)); i = int(u); z = _Z[i] + (_Z[i + 1] - _Z[i]) * (u - i)
    if lip:
        v = (s - LIP_AT) / LIP_L
        z += LIP_H * max(0., 1 + v) if -1 < v <= 0 else LIP_H * max(0., 1 - (s - LIP_AT) / .06) if v > 0 else 0.
    return z


def cut(s):
    """How far the hill goes on towards us from his way, before it is cut open like a cake. The camera flies outside the cut."""
    return .28 + 1.0 * s01((s - .5) / 2.) + 5.5 * s01((s - 8.6) / 4.)


@lru_cache(maxsize=None)
def _cell(i, j):
    """The nearest sample of his way for one cell of 25 cm. Worked out once a cell, so no point of the ground ever searches the whole way again."""
    x, y = (i + .5) * .25, (j + .5) * .25; return min(range(-20, 120), key=lambda k: (way(k * .2)[0] - x) ** 2 + (way(k * .2)[1] - y) ** 2)


def near(x, y):
    """(s, side) of a point of the last stage: how far along his way, how far to his right."""
    k = _cell(math.floor(x / .25), math.floor(y / .25)) * .2; s = min((k + q * .05 for q in range(-6, 7)), key=lambda u: (way(u)[0] - x) ** 2 + (way(u)[1] - y) ** 2)
    a = math.radians(heading(s) if s >= 0 else RIDGE_DIR); p = way(s); return s, (x - p[0]) * math.cos(a) - (y - p[1]) * math.sin(a)


def land(x, y):
    """Height of the ground at any place of the last stage. Nothing (minus 9 m) where the hill is cut open."""
    s, side = near(x, y); return rise(s, abs(side) < .6) if side < cut(s) else -9.


def last(k, side=0., z=0.):
    """A point on the open ground: k metres on from his hips towards flag 1, side metres to his right."""
    d = math.radians(HEAD1); return k * math.sin(d) + side * math.cos(d), k * math.cos(d) - side * math.sin(d), z


FLAG_D, FS = 2.80, .90                                               # flag 1 stands this far from his hips; its size (pole 2.0 m, cloth .9 x .6 m, times FS)
FLAG = last(FLAG_D)
SEAT = (FLAG[0] + .86, FLAG[1] - .72, 0.)                            # the evening: he sits to the right of flag 1
FIREPIT, BAG_OFF = (FLAG[0] + 1.80, FLAG[1] - .32, .02), (FLAG[0] - .16, FLAG[1] - .16, .25)

# ------------------------------------------------------------------ the mountain: one shape, placed for each stage (x, y, height of its foot, height, radius)
MOUNT = {'A': (24.5, 232., -.5, 41.0, 31.5), 'B': (13.0, 156., -1.0, 46.0, 35.4), 'C': (.6, 33.6, -.6, 35., 27.)}
FLAG_SPOTS = [(2, .90, -.16), (3, .74, .20), (4, .60, -.10), (5, .47, .14), (6, .35, -.10), (7, .24, .10), (8, .13, -.06), (9, .0, 0.)]     # number, share of the radius, side
FLAGS_C = {2: (FLAG[0] + 1.36, FLAG[1] + 3.18, .82), 3: (FLAG[0] + 2.24, FLAG[1] + 5.46, .97), 4: (FLAG[0] + 3.12, FLAG[1] + 6.36, 1.02)}      # last stage: x, y, size. They climb like stairs at the fire
FLAG_A, FLAG_A_S = (4.4, 60.0, .1), 3.2                              # on the first stage flag 1 waits on the far shore


def mountain_z(q): return max(0., 1 - q) ** 1.28


def meadow(x, y):
    m = MOUNT['C']; return max(.10 * max(0., y - 5.) ** 1.15, m[2] + m[3] * mountain_z(math.hypot(x - m[0], y - m[1]) / m[4]))


def spot(st, u, side, n=0):
    if st == 'C' and n in FLAGS_C: x, y, _ = FLAGS_C[n]; return x, y, meadow(x, y)
    x, y, z, h, r = MOUNT[st]; a = -PI / 2 + side; return x + r * u * math.cos(a), y + r * u * math.sin(a), z + h * mountain_z(u)


# ------------------------------------------------------------------ steps: the boots are planned on the ground first, the body follows
class Feet:
    """One list for his left boot, one for his right: (lands, lifts, x, y, direction, height, sole angle or none, how high it swings)."""

    def __init__(s, left, right, lift=.10): s.P = (left, right); s.lift = lift

    def at(s, side, t):
        """(ankle, sole angle, direction, planted)"""
        P = s.P[side]; i = 0
        while i + 1 < len(P) and P[i + 1][0] <= t: i += 1
        a = P[i]; A = math.radians(34); fixed = len(a) > 6 and a[6] is not None
        if t <= a[1] or i + 1 >= len(P):
            u = max(0., min(1., (t - a[0]) / max(1e-6, a[1] - a[0]))) if a[1] < 90 else .3
            ang = a[6] if fixed else math.radians(-34 * s01((u - .62) / .38) + 10 * s01(1 - u / .14)); return s._stand(a, ang), ang, a[4], True
        b = P[i + 1]; u = (t - a[1]) / (b[0] - a[1]); a0 = a[6] if fixed else -A; b0 = b[6] if len(b) > 6 and b[6] is not None else math.radians(10)
        p, q = s._stand(a, a0), s._stand(b, b0); high = (b[7] if len(b) > 7 else s.lift) * math.sin(PI * u) ** 1.2
        return (p[0] + (q[0] - p[0]) * s01(u), p[1] + (q[1] - p[1]) * s01(u), p[2] + (q[2] - p[2]) * s01(u / .8) + high), a0 * (1 - s01(u / .55)) + b0 * s01((u - .55) / .45), a[4] + (b[4] - a[4]) * s01(u), False

    @staticmethod
    def _stand(a, ang):
        """The ankle of a sole that stands at a and is tipped by ang: heel up turns on the ball, toe up on the heel."""
        y = .14 if ang < 0 else -.07; c, q = math.cos(ang), math.sin(ang); d = math.radians(a[4]); along = y - (c * y + q * K.ANKLE); up = -(q * y - c * K.ANKLE)
        return a[2] + along * math.sin(d), a[3] + along * math.cos(d), a[5] + up


def _feet_b():
    """The woods: three easy steps, the toe meets the root at 5.00, seven quick steps carry him out on to the log, a hop to face us, tiny side steps."""
    n, T = .07, LOG_TOP; P = lambda land, lift, x, y=0., d=90., z=0., *m: (land, lift, x, y, d, z) + m
    L = [P(3.5, 4.04, .27, n), P(4.5, 5.06, 1.47, n), P(5.32, 5.48, 2.66, n), P(5.70, 5.86, 3.60, n * .7), P(6.06, 6.22, 4.46, .02, 90, T), P(6.42, 6.60, 5.08, .01, 90, T, .0), P(6.80, 8.06, 5.12, .0, 166, T, .0, .09)]
    R = [P(3.0, 3.54, -.33, -n), P(4.0, 4.54, .87, -n), P(4.97, 5.10, ROOT_X - .16, -n, 90, ROOT_Z - .02, -.30, .05), P(5.51, 5.67, 3.14, -n), P(5.88, 6.04, 4.05, -.03, 90, 0.), P(6.24, 6.66, 4.80, -.01, 90, T, .0), P(6.88, 8.20, 4.80, .0, 194, T, .0, .09)]
    for k in range(4): L.append(P(8.16 + .28 * k, 8.34 + .28 * k, 5.12 + .17 * (k + 1), .0, 166, T, .0, .045)); R.append(P(8.30 + .28 * k, 8.48 + .28 * k, 4.80 + .17 * (k + 1), .0, 194, T, .0, .045))
    return Feet(L, R)


def _feet_ridge():
    """Heavy steps up natural steps in the rock, 0.22 to 0.28 m along his way each, the last one on to the lip of wet earth."""
    def p(land, lift, s, side): x, y = way(s); d = RIDGE_DIR if s < 0 else 72.; a = math.radians(d); return land, lift, x + side * math.cos(a), y - side * math.sin(a), d, rise(s, False), .0
    L = [p(8.4, 9.05, -1.42, -.10), p(9.40, 10.12, -.98, -.10), p(10.42, 10.88, -.48, -.10), p(11.16, 99, -.06, -.10)]
    R = [p(8.8, 9.60, -1.20, .10), p(9.92, 10.48, -.74, .10), p(10.94, 99, .08, .10)]
    return Feet(L, R, .15)


def _feet_last():
    """From one knee to the flag: four slow steps, and one to stand."""
    def p(land, lift, k, side, turn=0., *m): x, y, z = last(k, side); return (land, lift, x, y, HEAD1 + turn, 0.) + m
    L = [p(20.42, 20.82, .20, -.10), p(21.4, 22.14, 1.14, -.10), p(22.8, 99, 2.12, -.08, 60., 0.)]
    R = [p(19.4, 20.28, .42, .10, 0, 0.), p(20.7, 21.45, .65, .10), p(22.1, 22.86, 1.64, .10), p(23.22, 99, 1.98, .16, 112, 0.)]
    return Feet(L, R, .07)


FEET_B, FEET_R, FEET_W = _feet_b(), _feet_ridge(), _feet_last()

# ------------------------------------------------------------------ the slide. An earlier approved run, 1.5 s later: the same bumps, the same speeds until 13.95, then a little slower.
# Then the mud that piles up before his boots stops him. He does not glide out: he loses his last speed in a jolt
BUMPS = [(12.98, .8), (13.20, .6), (13.38, .7), (13.96, .8), (14.16, .6), (14.45, .9), (14.71, 1.0), (14.95, .7), (15.12, .9), (15.30, .7)]
V_SLIDE = [(12.0, .3), (12.5, 2.4), (13.0, 5.4), (13.4, 7.4), (13.7, 6.2), (13.95, 7.6), (14.25, 9.6), (14.5, 8.6), (14.8, 6.3), (15.1, 4.0), (15.35, 2.2), (15.5, 1.2)]
S_GO, HOP_T = .02, .28                                               # his hips when it goes; how long the lip throws him


def _runs(land, dt=1 / 1200):
    def speed(t):
        v = herm(t, V_SLIDE)
        for tb, k in BUMPS: v *= 1 - .40 * k * pulse(t, tb, .03, .16)
        return v * (1 - .45 * pulse(t, land, .03, .22))
    vs = [speed(GO + (i + .5) * dt) for i in range(int(round((STOP - GO) / dt)))]
    k = (S_STOP - S_GO) / (sum(vs) * dt); s, out = S_GO, [(GO, S_GO)]
    for i, v in enumerate(vs): s += v * k * dt; out.append((GO + (i + 1) * dt, s))
    return out, k


def _slide(dt=1 / 1200, g=9.81):
    probe, _ = _runs(GO + 2.0, dt); t0 = next(t for t, s in probe if s >= LIP_AT)
    run, k = _runs(t0 + HOP_T, dt)
    i0 = next(i for i, (t, s) in enumerate(run) if s >= LIP_AT); t0 = run[i0][0]
    i1 = next(i for i, (t, s) in enumerate(run) if t >= t0 + HOP_T - 1e-9); land = run[i1][0]
    z0, z1, TT = rise(run[i0][1]), rise(run[i1][1]), land - t0; vz = (z1 - z0 + g * TT * TT / 2) / TT          # nothing but gravity between the lip and the mud
    return [(t - GO, s, z0 + vz * (t - t0) - .5 * g * (t - t0) ** 2 if t0 < t < land else rise(s), t0 < t < land) for t, s in run][::5], (t0, land), k


SLIDE, HOP, SPEED_K = _slide()


def slide_at(t):
    """(how far along his way, height, in the air)"""
    u = min(max(0., t - GO), SLIDE[-1][0]); d = SLIDE[1][0] - SLIDE[0][0]; i = min(len(SLIDE) - 2, int(u / d)); a, b = SLIDE[i], SLIDE[i + 1]
    f = max(0., (u - a[0]) / (b[0] - a[0])); return a[1] + (b[1] - a[1]) * f, a[2] + (b[2] - a[2]) * f, a[3]


def turn(t):
    """The turtle: one whole turn on his bag, in jerks, one at each bump. Boots first again from 14.86 on."""
    a, b = HOP
    return herm(t, [(13.22, 0.), (13.36, .13), (13.42, .15), (13.56, .30), (a, .40), (b, .60), (b + .10, .63), (14.30, .77), (14.44, .80), (14.60, .90), (14.72, .91), (14.86, 1.0), (14.97, .985), (15.10, 1.01), (15.30, 1.0)])


# ------------------------------------------------------------------ where he is: the point under his hips, direction, hip height, lean (radians, + = forward)
X_A = [(2.35, 0.), (2.75, .10), (3.0, .32), (3.5, .92), (4.1, 1.64), (4.6, 2.24)]
X_B = [(2.6, -1.08), (3.0, -.60), (3.5, 0.), (4.0, .60), (4.5, 1.20), (4.9, 1.68), (5.1, 1.93), (5.32, 2.40), (5.70, 3.34), (6.06, 4.22), (6.3, 4.72), (6.5, 4.92), (6.7, 4.96), (8.08, 4.96), (8.36, 5.10), (9.2, 5.61), (9.5, 5.79)]
S_R = [(8.3, -1.56), (8.8, -1.36), (9.12, -1.28), (9.45, -1.12), (9.67, -1.06), (10.0, -.86), (10.22, -.79), (10.55, -.57), (10.7, -.48), (11.0, -.12), (11.25, .0), (12.0, .02)]
WALKED = [(20.2, .02), (20.4, .22), (20.7, .42), (21.4, .90), (22.1, 1.40), (22.8, 1.89), (23.2, 2.08), (23.5, 2.11)]


def man(t, st=None):
    st = st or stage(t)
    if st == 'A': return dict(p=(herm(t, X_A), 0., 0.), dir=K_(t, (2.2, 138.), (2.95, 92.)), hip=.665, lean=.04)
    if st == 'B':
        x = herm(t, X_B)
        return dict(p=(x, 0., LOG_TOP * s01((t - 5.9) / .2)), dir=K_(t, (6.58, 90.), (6.86, 180.)),
                    hip=K_(t, (3.5, .66), (4.95, .66), (5.15, .60), (5.4, .55), (6.1, .55), (6.4, .53), (6.6, .60), (6.72, .66), (6.95, .69), (7.38, .69), (7.52, .60), (8.0, .60), (8.2, .62)),
                    lean=K_(t, (3.5, .05), (4.9, .07), (5.05, .24), (5.25, .74), (5.5, .66), (5.8, .55), (6.1, .28), (6.38, -.20), (6.58, -.10), (6.8, -.02), (7.0, -.08), (7.38, -.08), (7.52, .12), (8.0, .12), (8.2, .06)))
    if t < GO:
        s = herm(t, S_R); x, y = way(s)
        return dict(p=(x, y, rise(s, False) + sag(t)), dir=K_(t, (9.0, RIDGE_DIR), (10.8, RIDGE_DIR), (11.2, 72.)), lean=K_(t, (9.0, .36), (10.4, .32), (10.9, .16), (11.25, .0), (11.62, -.04), (11.8, .05), (12.0, .02)),
                    hip=K_(t, (9.0, .60), (9.5, .585), (9.8, .62), (10.2, .585), (10.5, .62), (10.8, .60), (11.2, .705), (11.6, .705), (11.8, .67), (12.0, .675)))
    if t < STOP:
        s, z, air = slide_at(t); x, y = way(s)
        return dict(p=(x, y, z + sag(GO) * (1 - s01((t - GO) / .9))), dir=heading(s) if t > 12.8 else K_(t, (12.0, 72.), (12.8, HEAD0)), s=s, air=air, hip=K_(t, (12.0, .675), (12.5, .62), (12.90, .60), (13.26, .19), (15.50, .17)),
                    lean=K_(t, (12.0, .02), (12.6, .10), (12.90, .02), (13.02, -.20), (13.28, -1.24)))
    if t < SWAP:
        k = herm(t, WALKED) if t > 20.2 else 0.
        return dict(p=last(k), dir=HEAD1 if t < 23.1 else K_(t, (23.1, HEAD1), (23.55, 122.)), hip=K_(t, (15.5, .17), (UP, .17), (19.36, .30), (KNEE, .45), (20.2, .46), (20.5, .60), (20.7, .64), (23.8, .665)),
                    lean=K_(t, (15.5, -1.24), (UP, -1.24), (19.40, .30), (KNEE, .40), (19.9, .34), (20.2, .44), (20.45, .34), (20.7, .20), (22.7, .16), (23.4, .02)))
    return dict(p=SEAT, dir=49., hip=.19, lean=-.24)


def sag(t): return -.09 * s01((t - SAG) / .18)


# ------------------------------------------------------------------ rough acting on the film's own figure: enough to see each moment on a small picture. The film's acting is the builder's
def blank(m):
    yaw = -math.radians(m['dir'])
    P = dict(yaw=yaw, sway=0., hip_fwd=0., hip=m['hip'], hip_yaw=0., pitch=m['lean'], roll=0., twist=0., head_turn=0., head_tilt=0., head_nod=.05, hat_free=None, hat_back=.42, hat_tall=1., tuft=.001,
             tuft_sway=(0., 0.), moustache=0., eyes=1., brows=(0., 0.), mouth='flat', knee_out=.14, bag=(0., 0., 1.), cup=(0., 0.), elbowL=(-.7, -1., -.2), elbowR=(.7, -1., -.2))
    P['root_R'] = Rz(yaw); P['root_p'] = m['p']; P['handL'] = ('a', .1, .3, .93); P['handR'] = ('a', .1, .3, .93); return P


def root(P): return F(P['root_R'], P['root_p'])


def shoulder(P, side): return root(P).child(mm(Rz(P['twist']), mm(Rx(-P['pitch']), Ry(P['roll']))), (P['sway'], P['hip_fwd'], P['hip'])).at((side * .21, 0., .38))


def boots(P, feet, t, dz=0.):
    for i, s in enumerate('LR'): a, ang, d, _ = feet.at(i, t); P['boot' + s] = ((a[0], a[1], a[2] + dz), ang, math.radians(-d) - P['yaw'])


def point_at(P, side, c, X, Y, deep):
    """A straight arm that lies, on the picture, on the line from his shoulder to X, Y."""
    sh = shoulder(P, side); a = c.at(sh); dx, dy = X - a[0], -(Y - a[1]); n = math.hypot(dx, dy); v = K.unit(tuple(c.r[k] * dx / n + c.u[k] * dy / n + c.f[k] * deep for k in range(3)))
    return 'w', tuple(sh[k] + v[k] * K.ARM * .972 for k in range(3))


def mixed(a, b, u): return a if u <= 0 else b if u >= 1 else ('mix', a, b, u)


def _mix(a, b, u): return tuple(x + (y - x) * u for x, y in zip(a, b)) if isinstance(a, tuple) else a + (b - a) * u


def _about(ax, a):
    x, y, z = ax; c, s = math.cos(a), math.sin(a); C_ = 1 - c
    return ((c + x * x * C_, x * y * C_ - z * s, x * z * C_ + y * s), (y * x * C_ + z * s, c + y * y * C_, y * z * C_ - x * s), (z * x * C_ - y * s, z * y * C_ + x * s, c + z * z * C_))


def pose(t):
    m = man(t); P = blank(m); st = stage(t); P['hip'] += .004 * math.sin(2 * PI * .5 * t)
    if st == 'A': return _shore(t, P)
    if st == 'B': return _woods(t, P)
    if t < GO: return _ridge(t, P)
    if t < STOP: return _sliding(t, P, m)
    if t < SWAP: return _flag(t, P, m)
    return _evening(t, P)


def _shore(t, P):
    r = root(P); walk = s01((t - 2.6) / .4); ph = 2 * PI * (t - 3.5)
    for s, k in (('L', -1), ('R', 1)): a = ph + (0 if k < 0 else PI); P['boot' + s] = (r.at((k * .13, .24 * walk * math.sin(a), .14 + max(0., .08 * walk * math.cos(a)))), 0., 0.)          # his boots are under the picture's edge
    c = cam(t); X, Y = finger(t); up = 1 - s01((t - 2.35) / .35)
    P['twist'] = .25 * up; P['handL'] = mixed(('a', .25 * math.sin(ph) * walk, .34, .93), point_at(P, -1, c, X, Y, K_(t, (0., -.30), (1.5, -.30), (2.1, .15))), up); P['elbowL'] = (-.3, -.4, -1.); P['handR'] = ('a', -.35 * math.sin(ph) * walk, .34, .93)
    P['head_turn'] = K_(t, (0, -.55), (1.35, -.55), (1.62, .85), (2.2, .85), (2.6, .0)); P['head_nod'] = K_(t, (0, .10), (HATSLIP, .10), (.52, -.06), (.84, .0), (1.05, .18), (1.35, .10), (1.6, .34), (2.15, .10), (2.6, .10))
    P['mouth'] = ('o' if int(t * 7) % 2 else 'smile') if t < 1.35 else 'smile'; P['brows'] = (.02, 0.); P['eyes'] = 1.1
    P['hat_back'] = K_(t, (0., .55), (HATSLIP, .58), (.48, -.46), (.82, -.46), (1.0, .72), (1.18, .55)); u = s01((t - .50) / .26) * (1 - s01((t - 1.04) / .30))          # the swing of his arm drops the hat over his eyes; he points on, blind, and pushes it up
    if u > 0: P['handR'] = mixed(P['handR'], ('brim',), u); P['elbowR'] = (1., -.2, -.5)
    if .78 <= t < 1.04: P['gripR'] = ('brimR', K.I3, (0., 0., 0.))
    return P


def _woods(t, P):
    boots(P, FEET_B, t); ph = 2 * PI * (t - 3.5); run = win(t, 5.05, 6.35, .12)
    P['handL'] = ('a', .5 * math.cos(ph), .32, .93); P['handR'] = ('a', -.5 * math.cos(ph), .32, .93)
    P['head_nod'] = K_(t, (3.5, .34), (4.9, .40), (5.1, .0), (5.35, .75), (5.9, .80), (6.35, .62), (6.5, .30), (6.8, .16), (7.30, .16), (7.47, -.62), (7.8, -.62), (7.95, .30), (8.1, .05), (8.3, -.10)); P['head_turn'] = K_(t, (3.5, -.20), (4.9, -.20), (5.2, .0), (8.1, .0), (8.3, .55))
    if run > 0:
        w = math.sin(2 * PI * 2.2 * (t - 5.0))
        P['handL'] = mixed(P['handL'], ('a', 1.7 + .7 * w, .75, .95), run); P['handR'] = mixed(P['handR'], ('a', 1.7 - .7 * w, .75, .95), run)
    wide = s01((t - 6.62) / .2)                                      # "ta-da": both arms wide. From 7.4 on the same arms keep him on the log
    wob = .20 * math.sin(2 * PI * 1.6 * (t - 7.5)) * win(t, 7.5, 8.05, .12) + .07 * math.sin(2 * PI * 3.57 * (t - 8.06)) * s01((t - 8.06) / .1); P['roll'] = wob
    if wide > 0:
        for s, k in (('L', -1), ('R', 1)): P['hand' + s] = mixed(P['hand' + s], ('a', .10, 1.62 + .10 * pulse(t, TADA, .1, .2) - k * wob * 2.2 - .20 * s01((t - LOOK) / .1), .97), wide); P['elbow' + s] = (k * .3, -.3, -1.)
    P['tuft'] = 1. if 5.04 < t < SAVED else .001; P['eyes'] = 1.25 if t > 5.0 and not 6.6 < t < 7.4 else 1.
    P['mouth'] = 'o' if 4.97 < t < 6.5 or 7.4 < t else 'smile'; P['brows'] = (.02, .12) if t > 7.4 or 5 < t < 6.4 else (.012, 0.)
    P['hat_tall'] = 1 - .22 * pulse(t, SAVED, .05, .22); P['bag'] = (.12 * pulse(t, 5.05, .2, .4), .03 * math.sin(2 * PI * 4 * t) * run, 1.); P['cup'] = (-.7 * run, .3 * run)
    if 5.04 <= t < SAVED: P['hat_free'] = hat_at(t)
    return P


def _ridge(t, P):
    boots(P, FEET_R, t, sag(t)); w = s01((t - 10.88) / .3); P['twist'] = -.10; P['handL'] = ('a', .5, .55, .93); P['hat_back'] = K_(t, (9.0, .24), (10.8, .26), (11.1, .50)); P['brows'] = (-.012, -.30) if t < 10.8 else (.022, 0.)
    P['mouth'] = 'frown' if t < 10.8 else 'smile' if t < SAG else 'flat'; P['cup'] = (.5, .3); P['eyes'] = .85 if t < 10.8 else 1.2
    P['head_turn'] = K_(t, (9.0, -.45), (10.7, -.40), (11.1, .10), (11.65, .10), (11.8, -.1), (12.0, -.1)); P['head_nod'] = K_(t, (9.0, .16), (10.7, .20), (11.1, -.02), (11.64, -.02), (11.82, -.55), (12.0, -.50))
    if w < .02: P['gripR'] = ('brimR', K.I3, (0., 0., 0.)); P['handR'] = ('brim',); P['elbowR'] = (1., -.1, -.55)
    else: P['handR'] = mixed(('brim',), _down_there(t, P), w); P['elbowR'] = (.5, .3, -1.)
    return P


def _down_there(t, P): c = cam(t); q = c.at((FLAG[0], FLAG[1], 2.6)); return point_at(P, 1, c, q[0], q[1], .30)


def _sliding(t, P, m):
    s = m['s']; tilt = math.atan2(rise(s - .35, False) - rise(s + .35, False), .7); down = s01((t - 12.94) / .34); d = m['dir'] + 360 * turn(t); h = math.radians(m['dir'])
    P['yaw'] = -math.radians(d); P['root_R'] = mm(_about((math.cos(h), -math.sin(h), 0.), -tilt * down), Rz(P['yaw']))
    n = lambda b: 1 if (b * 7 + 3) % 5 < 2 else -1
    kn, jolt = sum(k * pulse(t, tb, .05, .15) * n(b) for b, (tb, k) in enumerate(BUMPS)), sum(k * pulse(t, tb, .05, .15) for tb, k in BUMPS); r = root(P); o = man(GO - 1e-4)['p']
    for i, (s_, k) in enumerate((('L', -1), ('R', 1))):
        lie = r.at((k * (.27 + .05 * kn), .45 + .04 * k * kn, .16 + .10 * jolt + (.12 if m['air'] else 0) + .06 * k * kn)); A, _, dd, _ = FEET_R.at(i, GO - 1e-4); stand = tuple(A[j] + (sag(GO) if j == 2 else 0) + P['root_p'][j] - o[j] for j in range(3))
        P['boot' + s_] = (lerp(stand, lie, down), .95 * down, (math.radians(-dd) + math.radians(d)) * (1 - down) - k * .35 * down)
        P['hand' + s_] = ('a', (1.2 if k > 0 else .3) + .9 * k * kn - .5 * (k < 0) * s01((t - 14.4) / .4), 1.05 + .4 * kn * k, .95)
    if t < 13.05:                                                    # he still points, then he paddles
        fl = 9 * (t - 12.5); P['handR'] = mixed(_down_there(t, P), ('a', 1.6 + .8 * math.sin(fl), 1.0, .95), s01((t - 12.58) / .12)); P['elbowR'] = (.5, .3, -1.); P['handL'] = mixed(('a', .5, .55, .93), ('a', 1.6 - .8 * math.sin(fl), 1.0, .95), s01((t - 12.52) / .12))
    P['pitch'] += .16 * kn * down; P['roll'] = .22 * kn * down; P['head_nod'] = K_(t, (12.0, -.5), (12.3, -.15), (12.6, .1), (13.0, .4), (14.8, .10), (15.2, .05), (15.50, .55)) - .35 * jolt * down; P['head_turn'] = -.25 * kn
    P['tuft'] = s01((t - HATOFF) / .05); P['mouth'] = 'o'; P['eyes'] = 1.3; P['brows'] = (.03, .12); P['knee_out'] = .14 + .4 * down; P['cup'] = (.6 * kn, .3)
    if t >= HATOFF: P['hat_free'] = hat_at(t)
    return P


def _lying(t, P):
    """On his back on the bag, boots towards the flag. He looks at the flag, feels for his hat, watches it go by, looks at us."""
    r = root(P); P['knee_out'] = .5; P['tuft'] = 1.; jolt = pulse(t, STOP, .07, .25)
    for s, k in (('L', -1), ('R', 1)): P['boot' + s] = (r.at((k * .27, .47, .135 + .02 * k)), 1.0, -k * .42); P['hand' + s] = ('w', r.at((k * .50, -.41 + .10 * jolt, .10))); P['elbow' + s] = (k * 1., -.3, .3)
    P['head_nod'] = K_(t, (15.5, .55), (15.6, .10), (15.8, .62), (16.08, .60), (16.25, -.88), (16.95, -.84), (17.12, -.70), (17.4, -.86), (18.10, -.90), (STARE + .02, .92), (19.08, .90), (19.3, .3)); P['head_turn'] = K_(t, (16.9, 0.), (17.1, .55), (17.5, .12), (17.8, -.10), (18.1, -.12), (STARE, 0.))
    P['eyes'] = .1 if 15.6 < t < 15.9 else 1.; P['mouth'] = 'o' if t < 16.1 else 'flat'; pat = win(t, PAT, 16.86, .13)
    if pat > 0: q = K.solve(dict(P, hat_free=(K.I3, (0., 0., -9.), (.001,) * 3)))[0]['head'].at((.09, -.13, .29 + .05 * abs(math.sin(PI * (t - PAT) / .20)))); P['handR'] = mixed(P['handR'], ('w', q), pat); P['elbowR'] = (1., -.2, .9)
    return P


def _flag(t, P, m):
    P['hat_free'] = hat_at(t); L = _lying(t, dict(P)); up = s01((t - UP) / .40)
    if up <= 0: return L
    P['tuft'] = 1.; w = s01((t - 20.18) / .26); w2 = s01((t - 20.2) / .28); boots(P, FEET_W, t)
    kL, kR = (last(-.30, -.13, .125), -1.15, 0.), (last(.42, .13, .14), 0., -.1); P['bootL'] = tuple(_mix(a, b, w) for a, b in zip(kL, P['bootL'])); P['bootR'] = tuple(_mix(a, b, w) for a, b in zip(kR, P['bootR']))
    ph = PI * (t - STEPS[0]) / .7; P['handR'] = mixed(('w', last(.36, .15, .50)), ('a', -.32 * math.cos(ph), .30, .92), w2); P['handL'] = mixed(('r', last(.34, -.30, .07)), ('a', .32 * math.cos(ph), .30, .92), w2)
    P['head_nod'] = K_(t, (19.4, .3), (KNEE, .10), (19.75, .42), (20.2, .40), (20.6, .15), (22.9, .12), (23.5, .16), (24.0, .16), (24.25, .5)); P['roll'] = .05 * math.sin(ph) * win(t, 20.6, 23.0); P['brows'] = (-.01, -.2) if t < 22.9 else (.03, .05); P['mouth'] = 'flat' if t < 23.4 else 'smile'
    if t > 22.95:                                                    # his left hand closes round the pole (hands.py cupL, as in e2d)
        hold = (FLAG[0], FLAG[1], 1.02 * FS); sh = shoulder(P, -1); R_ = Rz(math.atan2(sh[1] - hold[1], sh[0] - hold[0])); P['handL'] = mixed(P['handL'], ('w', add(hold, mv(R_, (.10, 0, 0)))), s01((t - 23.0) / .45)); P['elbowL'] = (-1., -.2, -.8); P['eyes'] = .8 if t > HAND else 1.
        if t >= HAND - .02: P['gripL'] = ('cupL', R_, sub(hold, mv(R_, (.17, 0, 0))))
    if up < 1:
        for k in ('hip', 'pitch', 'roll', 'head_nod', 'head_turn', 'knee_out'): L[k] = L[k] + (P[k] - L[k]) * up
        for s in 'LR': L['boot' + s] = tuple(_mix(a, b, up) for a, b in zip(L['boot' + s], P['boot' + s])); L['hand' + s] = mixed(L['hand' + s], P['hand' + s], up)
        return L
    return P


def _evening(t, P):
    r = root(P); P['knee_out'] = .3; P['hat_back'] = K_(t, (26.6, .86), (27.05, 1.02))
    for s, k in (('L', -1), ('R', 1)): P['boot' + s] = (r.at((k * .15, .53 - .05 * (k > 0), .135 + .05 * (k > 0))), 1.05, -k * .12)
    P['head_nod'] = K_(t, (26.7, .58), (27.05, .62), (27.3, .34), (28.6, .24), (29.2, .50), (30., .36)); P['head_turn'] = K_(t, (26.7, -.80), (27.1, -.80), (27.3, -.95), (28.4, -.95), (29., -.80)); P['mouth'] = 'o' if t < 27.2 else ('o' if int(t * 7) % 2 else 'smile') if t < 28.6 else 'smile'
    P['handL'] = ('w', r.at((-.22, .32, .52))); P['mug_R'] = Rz(P['yaw']); P['mug_at'] = r.at((-.20, .40, .58)); P['handR'] = ('w', r.at((.34, -.30, .09))); P['elbowL'] = (-1, -.2, -.6); P['elbowR'] = (1, -.3, .1); P['bag_world'] = (mm(Rz(-.3), Rx(-.18)), BAG_OFF)
    if t >= HATFALL: P['hat_free'] = hat_at(t); P['tuft'] = 1.
    return P


# ------------------------------------------------------------------ the hat: it flies back on to his head; it leaves without him; it is at the flag before him; he lets it lie
HAT_R = .345
HATWAY = [(16.50, -3.6, -1.05), (16.80, -1.9, -1.0), (17.01, -.35, -.84), (17.32, 1.05, -.52), (17.58, 2.10, .0), (17.78, 2.48, .28), (17.95, 2.58, .38), (40., 2.58, .38)]     # time, metres towards the flag, metres to his right


@lru_cache(maxsize=None)
def _hat_on(t): P = pose(t); P['hat_free'] = None; f = K.solve(P)[0]['hat']; return f.R, f.p


def hat_at(t):
    """(turn, place, size) of the hat while it is not on his head."""
    if t < SAVED:                                                    # up and over him while he runs under it, once round, down on his head
        R0, p0 = _hat_on(5.03); R1, p1 = _hat_on(SAVED); u = (t - 5.04) / (SAVED - 5.04); p = lerp(p0, p1, u)
        return mm(Ry(2 * PI * s01(u)), R0 if u < .5 else R1), (p[0] + .22 * math.sin(PI * u), p[1], p[2] + 3.2 * u * (1 - u)), (1., 1., 1.)
    if t < HATIN - .2:                                               # the wind keeps it a little over him, then he is gone
        R0, p0 = _hat_on(HATOFF - .01); d = t - HATOFF; size = max(.001, 1 - s01((t - 14.1) / .1)); a, b = slide_at(t), slide_at(HATOFF); (x, y), (x0, y0) = way(a[0]), way(b[0])
        p = (p0[0] + (x - x0) * .86 - .1 * d, p0[1] + (y - y0) * .86 + .3 * d, p0[2] + (a[1] - b[1]) * .80 + .22 * (1 - (1 - min(1, d / .4)) ** 2))
        return mm(Rz(1.3 * d), mm(Ry(-.5 + .5 * math.sin(6 * d)), Rx(.5 * math.sin(4.4 * d)))), p, (size,) * 3
    if t < SWAP:                                                     # it rolls past him on its brim, leans, wobbles like a coin, lies down at the pole
        a_, b_ = [(q[0], q[1]) for q in HATWAY], [(q[0], q[2]) for q in HATWAY]; k, sd = herm(t, a_), herm(t, b_); k2, sd2 = herm(t + .02, a_), herm(t + .02, b_); v = math.atan2(sd2 - sd, k2 - k) if k2 - k > 1e-5 else .2
        w = t - (FLOP - .45); lean = 0. if w <= 0 else min(1., w / .45) ** 1.6 * PI / 2; lean -= .30 * abs(math.sin((w - .22) * 27)) * (1 - (w - .22) / .23) if .22 < w < .45 else 0.
        a = math.radians(HEAD1) + v; rgt, fw = (math.cos(a), -math.sin(a)), (math.sin(a), math.cos(a), 0.); z = (rgt[0] * math.cos(lean), rgt[1] * math.cos(lean), math.sin(lean)); up = K.cross(z, fw); r = -(k + 3.6) / HAT_R
        x = add(mul(fw, math.cos(r)), mul(up, math.sin(r))); g = last(k, sd); return K.tr((x, K.cross(z, x), z)), (g[0], g[1], max(-.045, HAT_R * math.cos(lean) - .06 * math.sin(lean) + .005)), (1., 1., 1.)
    R0, p0 = _hat_on(HATFALL - .01); u = min(1., (t - HATFALL) / .30); d = math.radians(49.); p1 = (SEAT[0] - .74 * math.sin(d), SEAT[1] - .74 * math.cos(d), .02); p = lerp(p0, p1, u)
    return mm(Rz(-d), mm(Rx(.3 + .95 * s01(u) - .12), Ry(.1))), (p[0], p[1], p0[2] + (p1[2] - p0[2]) * u * u), (1., 1., 1.)


# ------------------------------------------------------------------ the camera
class Cam:
    def __init__(s, pos, yaw, pitch, fov):
        y, p = math.radians(yaw), math.radians(pitch); s.p, s.yaw, s.pitch, s.fov = pos, yaw, pitch, fov
        s.f = (math.sin(y) * math.cos(p), math.cos(y) * math.cos(p), math.sin(p)); s.r = (math.cos(y), -math.sin(y), 0.)
        s.u = (-math.sin(y) * math.sin(p), -math.cos(y) * math.sin(p), math.cos(p)); s.F = HH / 2 / math.tan(math.radians(fov / 2))

    def at(s, q):
        d = [q[k] - s.p[k] for k in range(3)]; z, x, y = (sum(d[k] * a[k] for k in range(3)) for a in (s.f, s.r, s.u))
        return None if z <= .05 else (W / 2 + s.F * x / z, HH / 2 - s.F * y / z, z)


def aim(pos, q, X, Y, fov):
    """The yaw and pitch that put point q on picture position X, Y."""
    d = [q[k] - pos[k] for k in range(3)]; yaw, pit = math.degrees(math.atan2(d[0], d[1])), math.degrees(math.atan2(d[2], math.hypot(d[0], d[1])))
    for _ in range(30): c = Cam(pos, yaw, pit, fov); a = c.at(q); yaw += math.degrees(math.atan((a[0] - X) / c.F)); pit -= math.degrees(math.atan((a[1] - Y) / c.F))
    return yaw, pit


_SM = [(GO + .5 * i, slide_at(GO + .5 * i)[0]) for i in range(8)]


def _ride(t, dx, dy, dz): s = herm(t, _SM); x, y = way(s); return x + dx, y + dy, rise(s, False) + dz          # the camera follows the smooth run, not the bumps


def _round(theta, d, k, z):
    """A place on the arc that brings the camera from behind his head to his side: theta degrees off his way, d metres from the point k on his way."""
    a = math.radians(HEAD1 - theta); x, y, _ = last(k); return x - d * math.sin(a), y - d * math.cos(a), z


def _body(t, what, st=None):
    """His face or his middle from the plain numbers above, so that the camera does not wait for the acting."""
    m = man(t, st); h, l = math.radians(m['dir']), m['lean']; k = .70 if what == 'face' else K_(t, (12.94, .30), (13.28, .10), (UP, .10), (19.5, .30))
    f, p = math.sin(l) * k, m['p']; return p[0] + math.sin(h) * f, p[1] + math.cos(h) * f, p[2] + m['hip'] + math.cos(l) * k


def _keys():
    """(time, x, y, z, vertical angle, (what, X, Y) or (yaw, pitch))"""
    c0 = lambda dx, dy, dz: (CREST[0] + dx, CREST[1] + dy, rise(0) + dz); LOG = ('pt', (4.96, 0., .9)); lie = last(-.78, 0., .42)
    A = [(0.0, .30, -3.40, 1.52, 44, ('face', 290, 1170)), (1.5, .32, -3.50, 1.52, 44, ('face', 290, 1170)), (2.4, .36, -3.62, 1.50, 44, ('face', 295, 1150)), (3.5, 1.20, -4.60, 1.20, 44, ('face', 430, 985)), (4.1, 2.02, -5.10, 1.05, 44, ('face', 430, 990))]          # the last key lies behind the join: the camera crosses it at speed
    B = [(2.9, -.54, -4.10, 1.35, 44, ('face', 430, 980)), (3.5, .28, -4.60, 1.20, 44, ('face', 430, 985)), (4.7, 1.85, -5.55, .85, 44, ('face', 425, 1010)), (5.4, 3.05, -6.3, .82, 43, ('mid', 455, 1130)), (6.1, 4.70, -11.4, .0, 36, ('mid', 465, 1060)), (7.1, 5.55, -18.6, -1.7, 28, ('mid', 440, 960)),
         (8.2, 5.60, -18.4, -1.7, 28, (*LOG, 440, 960)), (9.0, 7.0, -12.4, -.6, 30, (*LOG, 290, 900)), (9.6, 8.3, -7.4, .8, 32, (*LOG, 60, 900))]
    C = [(8.4, *c0(-2.0, -7.6, -2.75), 45, ('face', 520, 560)), (9.0, *c0(-1.9, -6.6, -1.75), 45, ('face', 500, 700)), (9.5, *c0(-1.85, -6.2, -.95), 45, ('face', 465, 800)), (10.1, *c0(-1.75, -6.0, -.40), 46, ('face', 420, 850)), (10.7, *c0(-1.55, -5.9, .35), 49, ('face', 340, 860)), (11.4, *c0(-1.25, -5.9, 1.80), 53, ('face', 262, 830)), (12.0, *c0(-1.25, -5.9, 1.80), 53, ('face', 262, 830)),
         (12.7, *_ride(12.7, -1.0, -6.0, 2.0), 50, ('mid', 262, 1060)), (13.3, *_ride(13.3, -.8, -6.0, 2.0), 45, ('mid', 262, 1130)), (13.9, *_ride(13.9, -.5, -5.9, 2.4), 43, ('mid', 340, 1170)), (14.5, *_ride(14.5, -.2, -5.4, 2.5), 43, ('mid', 380, 1190)),
         (15.0, *_ride(15.0, .0, -4.3, 2.1), 46, ('mid', 380, 1240)), (15.85, *last(-2.95, .42, 1.95), 50, ('pt', lie, 390, 1500)), (16.7, *last(-2.85, .42, 1.88), 50, ('pt', lie, 390, 1505)), (UP, *last(-2.85, .42, 1.88), 50, ('pt', lie, 390, 1505)),
         (19.95, *_round(35, 5.7, 1.30, 1.35), 50, ('pt', last(1.30, 0, .70), 540, 1010)), (20.6, *_round(42, 5.6, 1.45, 1.15), 50, ('pt', last(1.45, 0, .85), 535, 1000)), (21.4, *_round(48, 5.2, 1.70, 1.02), 50, ('pt', last(1.70, 0, .9), 525, 1000)), (22.1, *_round(54, 4.8, 1.95, .92), 50, ('pt', last(1.95, 0, .95), 515, 1000)),
         (22.8, *_round(59, 4.4, 2.25, .82), 50, ('pt', last(2.25, 0, 1.0), 500, 1005)), (HAND, *_round(63, 4.05, 2.5, .72), 50, ('pt', last(2.5, 0, 1.05), 490, 1020)), (LEAVE, *_round(63, 4.05, 2.5, .72), 50, ('pt', last(2.5, 0, 1.05), 490, 1020)),
         (PEAK, FLAG[0] + 1.9, FLAG[1] - 3.8, 1.1, 48, (-1., 35.)), (FIRE, FLAG[0] + .95, FLAG[1] - 5.85, 1.35, 47, (1., 3.0)), (LEN, FLAG[0] + .95, FLAG[1] - 5.85, 1.35, 47, (1., 3.0))]
    return A, B, C


CAM = None


def cam(t):
    global CAM
    if CAM is None:
        CAM = []
        for st, S in zip('ABC', _keys()):
            L = []
            for tk, x, y, z, fov, fr in S:
                L.append((tk, x, y, z, fov) + (aim((x, y, z), _body(tk, fr[0], st), fr[1], fr[2], fov) if fr[0] in ('face', 'mid') else aim((x, y, z), fr[1], fr[2], fr[3], fov) if fr[0] == 'pt' else fr))
            CAM.append([[(k[0], k[j]) for k in L] for j in range(1, 7)])
    x, y, z, fov, yaw, pit = (herm(t, L) for L in CAM['ABC'.index(stage(t))]); return Cam((x, y, z - .03 * pulse(t, HOP[1], .02, .2)), yaw, pit, fov)          # one bump of 3 cm when he lands


def finger(t):
    """What his finger points at, on the picture: the top until 1.5, then flag by flag down to flag 1 at 2.15."""
    c = cam(t); P = [c.at(add(spot('A', u, a), (0, 0, 2.))) for n, u, a in reversed(FLAG_SPOTS)] + [c.at(add(FLAG_A, (0, 0, 4.5)))]
    u = K_(t, (DOWN, 0.), (SIGN1, len(P) - 1.)); i = min(len(P) - 2, int(u)); f = u - i; return P[i][0] + (P[i + 1][0] - P[i][0]) * f, P[i][1] + (P[i + 1][1] - P[i][1]) * f
