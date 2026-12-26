"""The hiker as 22 rigid parts (plan 12.1). Plain Python 3: shapes, placement and the two-bone solve. Blender only builds the meshes (real.py).
Each part is built once in its own space; solve(pose) gives (rotation, position, scale) in the world for every part.
Sizes are the approved hiker's (mood.py class Hiker, plan-pics/draw.py jacket, face, thumbs, tuft). Arms cannot stretch: the pieces are rigid.
Root frame: x side (-x is his own left), y forward (the way he faces), z up, origin on the ground under him."""
import math
import hands as HD_

THIGH, SHIN, ANKLE = .28, .27, .14
UPPER_ARM, FORE, HAND = .25, .24, .07
ARM = UPPER_ARM + FORE + HAND
MUG_GRIP = .155                                                      # middle of the mug to the far bar of its handle


# ------------------------------------------------------------------ small vector maths
def add(a, b): return (a[0] + b[0], a[1] + b[1], a[2] + b[2])
def sub(a, b): return (a[0] - b[0], a[1] - b[1], a[2] - b[2])
def mul(a, k): return (a[0] * k, a[1] * k, a[2] * k)
def dot(a, b): return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]
def cross(a, b): return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])
def length(a): return math.sqrt(dot(a, a))
def unit(a):
    n = length(a); return (a[0] / n, a[1] / n, a[2] / n) if n > 1e-9 else (0., 0., 1.)
def lerp(a, b, u): return tuple(x + (y - x) * u for x, y in zip(a, b))


def mm(A, B): return tuple(tuple(A[i][0] * B[0][j] + A[i][1] * B[1][j] + A[i][2] * B[2][j] for j in range(3)) for i in range(3))
def mv(A, v): return (dot(A[0], v), dot(A[1], v), dot(A[2], v))
def tr(A): return tuple(zip(*A))
def Rx(a): c, s = math.cos(a), math.sin(a); return ((1, 0, 0), (0, c, -s), (0, s, c))
def Ry(a): c, s = math.cos(a), math.sin(a); return ((c, 0, s), (0, 1, 0), (-s, 0, c))
def Rz(a): c, s = math.cos(a), math.sin(a); return ((c, -s, 0), (s, c, 0), (0, 0, 1))
I3 = ((1, 0, 0), (0, 1, 0), (0, 0, 1))


def bone(d, fwd):
    """The rotation that lays a piece built along -z onto direction d, with its +y as near fwd as it can be."""
    z = unit(mul(d, -1)); y = sub(fwd, mul(z, dot(fwd, z)))
    if length(y) < 1e-4: y = cross(z, (1, 0, 0))
    y = unit(y); x = cross(y, z); return tr((x, y, z))


class F:
    """A placed frame: rotation, position, scale."""
    __slots__ = ('R', 'p', 's')

    def __init__(s, R=I3, p=(0., 0., 0.), sc=(1., 1., 1.)): s.R, s.p, s.s = R, p, sc

    def at(s, q): return add(s.p, mv(s.R, (q[0] * s.s[0], q[1] * s.s[1], q[2] * s.s[2])))

    def child(s, R=I3, p=(0., 0., 0.), sc=(1., 1., 1.)): return F(mm(s.R, R), s.at(p), sc)


def ik(a, target, l1, l2, pole):
    """Two fixed bones, one bend. Returns (joint, end, how far the target is as a share of the whole length)."""
    d = sub(target, a); dist = length(d); u = unit(d); ratio = dist / (l1 + l2)
    dist = max(abs(l1 - l2) + 1e-3, min(l1 + l2 - 1e-4, dist))
    x = (l1 * l1 - l2 * l2 + dist * dist) / (2 * dist); h = math.sqrt(max(0., l1 * l1 - x * x))
    p = sub(pole, mul(u, dot(pole, u))); p = unit(p)
    return add(add(a, mul(u, x)), mul(p, h)), add(a, mul(u, dist)), ratio


# ------------------------------------------------------------------ the shapes (name: list of pieces; 'c' capsule, 'b' ball, 'x' box, 'l' lathe, 't' torus)
def C(a, b, r0, r1): return ('c', a, b, r0, r1)
def B(c, r, s=(1, 1, 1)): return ('b', c, r, s)
def X(size, at, bevel=.02): return ('x', size, at, bevel)


HD = (0., .005, .14)                                                  # head centre in the neck pivot's space


def _head_on(x, z, lift=0.):
    return (HD[0] + x, HD[1] + .97 * math.sqrt(max(.0004, .215 ** 2 - x * x - (z / .98) ** 2)) + lift, HD[2] + z)


def _taper(pts, radii): return [C(a, c, ra, rc) for a, c, ra, rc in zip(pts, pts[1:], radii, radii[1:])]


def _jacket():
    prof = [(-.015, .236, .205), (.035, .222, .192), (.12, .204, .190), (.24, .212, .205), (.35, .220, .215), (.42, .195, .185), (.47, .130, .125)]
    return prof


# (z, rx, ry) rings, as draw.py jacket()
JACKET = _jacket()
BELT = [(-.070, .205, .180), (-.012, .208, .183)]
SEAT_RINGS = [(-.175, .120, .100), (-.150, .175, .150), (-.068, .200, .176)]
HAT_PROF = [(.34, .05), (.345, .072), (.29, .095), (.235, .11), (.215, .23), (.14, .30), (0., .315)]
STRAPS = [[(sx * .95, -.17, .48), (sx * 1.05, -.02, .535), (sx * 1.08, .135, .45), (sx * 1.06, .185, .29), (sx * .98, .11, .22)] for sx in (-.14, .14)]

PARTS = {   # part: (grey, [pieces])
    'hips': ('belt', [('r', 'belt', BELT), ('r', 'seat', SEAT_RINGS), X((.075, .022, .05), (0, .186, -.040), .008)]),
    'upper': ('jacket', [('r', 'jacket', JACKET), C((-.21, 0, .38), (.21, 0, .38), .095, .095), C((0, .197, .0), (0, .196, .12), .008, .008), C((0, .196, .12), (0, .219, .35), .008, .008),
                         ('t', (0, .005, .468), .112, .018)] + [('s', C(a, b, .027, .027)) for s in STRAPS for a, b in zip(s, s[1:])]),
    'head': ('skin', [B(HD, .215, (1, .97, .98)), C(add(HD, (0, 0, -.22)), add(HD, (0, 0, -.1)), .085, .085), B(add(HD, (-.21, .01, -.03)), .05, (.55, 1, 1.2)),
                      B(add(HD, (.21, .01, -.03)), .05, (.55, 1, 1.2)), B(add(HD, (0, .21, -.035)), .033),
                      ('h', B(add(HD, (0, -.04, .01)), .222, (1, .95, .92))), ('h', B(add(HD, (0, -.09, -.08)), .155, (1.15, .85, .9)))]),
    'hat': ('hat', [('l', HAT_PROF)]),
    'tuft': ('hair', [p for dx, dz, r in ((0, .13, .022), (.05, .10, .018), (-.035, .09, .016))
                      for p in (C((0, 0, 0), (dx * .5, .01, dz * .6), .038, r), C((dx * .5, .01, dz * .6), (dx * 1.4, .05, dz), r, .007))]),
    'moustache': ('hair', [p for s in (-1, 1) for p in _taper([_head_on(s * .006, -.064, .022), _head_on(s * .048, -.072, .020), _head_on(s * .090, -.088, .010), _head_on(s * .110, -.078, .006)], (.024, .022, .012, .005))]),
    'bag': ('bag', [X((.43, .24, .46), (0, 0, 0), .085), X((.45, .27, .15), (0, 0, .22), .065), X((.30, .08, .18), (0, -.135, -.10), .035),
                    ('o', C((-.25, .02, .375), (.25, .02, .375), .095, .095)), X((.105, .035, .085), (0, -.155, .165), .016)]),
    'cup': ('steel', [C((0, 0, 0), (0, -.02, -.09), .012, .012), C((0, -.02, -.095), (0, -.02, -.20), .082, .086), ('t', (.105, -.02, -.145), .046, .014, 'y')]),
}
for side, sx in (('L', -1), ('R', 1)):          # L = his own left = local -x
    PARTS['thigh' + side] = ('trousers', [C((0, 0, 0), (0, 0, -THIGH), .105, .085)])
    PARTS['shin' + side] = ('trousers', [C((0, 0, 0), (0, 0, -SHIN), .085, .072)])
    PARTS['boot' + side] = ('boot', [C((0, -.01, -.005), (0, .14, -.05), .098, .082), C((0, 0, .05), (0, 0, 0), .085, .09), X((.165, .27, .048), (0, .07, -.102), .023)])
    PARTS['uarm' + side] = ('jacket', [C((0, 0, 0), (0, 0, -UPPER_ARM), .09, .072)])
    PARTS['farm' + side] = ('jacket', [C((0, 0, 0), (0, 0, -FORE), .072, .058)])
    PARTS['hand' + side] = ('skin', [B((0, 0, 0), .074), C((-sx * .027, .02, -.02), (-sx * .038, .065, -.07), .032, .022)])
    PARTS['brow' + side] = ('hair', [C((-sx * .034, 0, 0), (sx * .038, 0, 0), .012, .012)])
assert len(PARTS) == 22, len(PARTS)
EYES = [B(_head_on(s * .078, .028, -.002), .030, (1, .75, 1.15)) for s in (-1, 1)]            # a face swap part, not a moving part
MOUTHS = {'frown': _taper([_head_on(-.044, -.130, .004), _head_on(-.018, -.113, .007), _head_on(.018, -.113, .007), _head_on(.044, -.130, .004)], (.0085,) * 4),
          'smile': _taper([_head_on(-.052, -.103, .004), _head_on(-.020, -.130, .007), _head_on(.020, -.130, .007), _head_on(.052, -.103, .004)], (.0085,) * 4),
          'flat': _taper([_head_on(-.044, -.112, .004), _head_on(-.018, -.128, .006), _head_on(.018, -.128, .006), _head_on(.044, -.112, .004)], (.0085,) * 4),
          'content': _taper([_head_on(-.070, -.106, .006), _head_on(-.034, -.142, .012), _head_on(.034, -.142, .012), _head_on(.070, -.106, .006)], (.0105,) * 4),          # job 7: a quiet closed smile, clear of the moustache
          'o': [B(_head_on(0, -.125, -.006), .032, (1.05, .55, 1.15))]}


# ------------------------------------------------------------------ pose to places
def solve(P):
    """P: see timeline.pose(). Returns (frames by part name plus 'eyes', 'mouth_flat', 'mouth_o', reach by limb, joints)."""
    out, reach, J = {}, {}, {}
    root = F(P['root_R'], P['root_p'])
    hip = (P['sway'], P.get('hip_fwd', 0.), P['hip'])
    Rh = mm(Rz(P['hip_yaw']), mm(Rx(-P['pitch'] * .35), Ry(P['roll'] * .6)))
    Ru = mm(Rz(P['twist']), mm(Rx(-P['pitch']), Ry(P['roll'])))
    out['hips'] = root.child(Rh, hip)
    up = out['upper'] = root.child(Ru, hip)                            # origin at the hip point; the standing chest is .35 above it

    def upper(p): return up.at((p[0], p[1], p[2] - .70))               # a point given for the standing body, as in mood.py
    Rn = mm(Rz(P['head_turn']), mm(Ry(P['head_tilt']), Rx(P['head_nod'])))
    head = out['head'] = up.child(Rn, (0, .015, .56))
    if P['hat_free'] is None:
        out['hat'] = head.child(Rx(P['hat_back']), add(HD, (0, -.01, .035)), (1., 1., P.get('hat_tall', 1.)))
    else:
        out['hat'] = F(*P['hat_free'])
    k = P['tuft']
    out['tuft'] = head.child(mm(Rx(P['tuft_sway'][0]), Ry(P['tuft_sway'][1])), add(HD, (0, -.03, .195)), (k, k, k))
    out['moustache'] = head.child(p=(0, 0, P['moustache']))
    out['eyes'] = head.child(p=(0, 0, 0))
    out['eyes'].s = (1., 1., P['eyes'])                                # shut = a flat line; scaled about the eye line
    out['eyes'].p = head.at((0, 0, (HD[2] + .028) * (1 - P['eyes'])))
    for name in MOUTHS:
        out['mouth_' + name] = F(head.R, head.p, (1., 1., 1.) if P['mouth'] == name else (.001, .001, .001))
    for side, sx in (('L', -1), ('R', 1)):
        lift, ang = P['brows']
        x = sx * .078; z = .100 + lift
        out['brow' + side] = head.child(Ry(sx * ang), _head_on(x, z, .008))
        # leg: the boot says where the ankle is, the knee follows
        ankle_w, bpitch, byaw = P['boot' + side]                        # ankle in the world; boot turn about its own axes
        h = root.at(add(hip, mv(Rh, (sx * .13, 0, -.04))))
        t = ankle_w
        d = mv(tr(root.R), sub(t, h))                                   # the knee stays a quarter turn ahead of the leg: it cannot flip
        pole = mv(root.R, unit((sx * P['knee_out'] * length(d), -d[2], d[1])))
        knee, ankle, ratio = ik(h, t, THIGH, SHIN, pole)
        reach['leg' + side] = ratio
        fwd = mv(root.R, (0, 1, 0))
        out['thigh' + side] = F(bone(sub(knee, h), fwd), h)
        out['shin' + side] = F(bone(sub(ankle, knee), fwd), knee)
        out['boot' + side] = F(mm(root.R, mm(Rz(byaw), Rx(bpitch))), ankle)
        J['hip' + side], J['knee' + side], J['ankle' + side], J['ankle_want' + side] = h, knee, ankle, t
        # arm
        sh = upper((sx * .21, 0, 1.08))
        target = _arm_target(root, sh, sx, P['hand' + side], upper, out)     # ('w', point) | ('a', swing, out, share) | ('mix', one, other, how much)
        fwd2 = mv(root.R, (0, 1, .3))
        grip = P.get('grip' + side)
        if grip is None:
            elbow, end, ratio = ik(sh, target, UPPER_ARM, FORE + HAND, mv(root.R, unit(P['elbow' + side])))
            d = unit(sub(end, elbow)); wrist = add(elbow, mul(d, FORE))
            out['hand' + side] = F(bone(d, fwd2), wrist); out['kind' + side] = 'relax' + side
        else:                                                          # the hand is on the thing already: the arm reaches for its wrist
            name, R, origin = grip
            if name == 'brimR': R, origin = out['hat'].R, out['hat'].p
            want_w = F(R, origin).at(HD_.WRIST[name])
            elbow, wrist, ratio = ik(sh, want_w, UPPER_ARM, FORE, mv(root.R, unit(P['elbow' + side])))
            d = unit(sub(wrist, elbow))
            out['hand' + side] = F(R, add(origin, sub(wrist, want_w))); out['kind' + side] = name
            J['miss' + side] = length(sub(wrist, want_w))
        reach['arm' + side] = ratio
        out['uarm' + side] = F(bone(sub(elbow, sh), fwd2), sh)
        out['farm' + side] = F(bone(d, fwd2), elbow)
        J['shoulder' + side], J['elbow' + side], J['wrist' + side], J['grip' + side], J['want' + side] = sh, elbow, wrist, add(wrist, mul(d, HAND)), target
    # the bag hangs on the back with a little give; the cup hangs from the bag by gravity
    bp, bz, bsq = P['bag']                                             # nod of the bag, rise, squash
    slip = P.get('bag_slip', 0.)
    bag = out['bag'] = up.child(mm(Ry(slip * 3), Rx(bp)), (slip, -.26, .23 + bz - slip), (1 + (1 - bsq) * .9, bsq, 1. + (1 - bsq) * .4))
    if P.get('bag_world'): bag = out['bag'] = F(*P['bag_world'])
    hook = bag.at((.16, -.11, -.19))
    cx, cy = P['cup']
    out['cup'] = F(mm(Rz(P['yaw']), mm(Rx(cx), Ry(cy))), hook)
    none = (.001, .001, .001)
    out['mug'] = F(I3, (0., 0., -5.), none)
    if 'mug_R' in P:                                                   # in the evening the cup is in his hand
        out['cup'] = F(I3, hook, none)
        g = P.get('gripL')
        at = P.get('mug_at') or (out['handL'].p if g and g[0] == 'cupL' else sub(J['gripL'], mv(P['mug_R'], (MUG_GRIP, 0, 0))))
        out['mug'] = F(P['mug_R'], at)
    return out, reach, J


def _arm_target(root, sh, sx, want, upper, out):
    kind = want[0]
    if kind == 'mix':
        if want[3] <= 0: return _arm_target(root, sh, sx, want[1], upper, out)
        if want[3] >= 1: return _arm_target(root, sh, sx, want[2], upper, out)
        return lerp(_arm_target(root, sh, sx, want[1], upper, out), _arm_target(root, sh, sx, want[2], upper, out), want[3])
    if kind == 'w': return want[1]
    if kind == 'r':                                                    # reach for a place, as far as the arm goes
        d = sub(want[1], sh); return add(sh, mul(unit(d), min(length(d), ARM * .93)))
    if kind == 'u': return upper((want[1][0], want[1][1], want[1][2]))
    if kind == 'brim':                                                  # the front brim of the hat, on that side
        return out['hat'].at((sx * .42, .06, .045))                    # where the gripping hand is, so the swap does not show
    _, swing, side, share = want                                        # a pendulum from the shoulder, in the body's own directions
    d = (sx * math.sin(side), math.cos(side) * math.sin(swing), -math.cos(side) * math.cos(swing))
    return add(sh, mul(mv(root.R, d), ARM * share))


# ------------------------------------------------------------------ points on a part, for ground and jump checks
def points(part, n=8):
    out = []
    for q in PARTS[part][1]:
        if q[0] in ('s', 'h', 'o'): q = q[1]
        if q[0] == 'c':
            _, a, b, r0, r1 = q
            for c, r in ((a, r0), (b, r1)):
                for d in ((r, 0, 0), (-r, 0, 0), (0, r, 0), (0, -r, 0), (0, 0, r), (0, 0, -r)): out.append(add(c, d))
        elif q[0] == 'b':
            _, c, r, s = q
            for d in ((r, 0, 0), (-r, 0, 0), (0, r, 0), (0, -r, 0), (0, 0, r), (0, 0, -r)): out.append(add(c, (d[0] * s[0], d[1] * s[1], d[2] * s[2])))
        elif q[0] == 'x':
            _, size, at, bev = q
            for i in (-1, 1):
                for j in (-1, 1):
                    for k in (-1, 1): out.append((at[0] + i * (size[0] / 2 - bev * .3), at[1] + j * (size[1] / 2 - bev * .3), at[2] + k * (size[2] / 2 - bev * .3)))
    return out


SOLE_POINTS = [(x, y, -.126) for x in (-.07, .07) for y in (-.05, .07, .19)]
