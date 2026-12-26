"""The acting on film time, on top of act.py. THE one time map is plan(T): movement, camera, hat, light and words all go through it."""
import math
import plan2shots as H
import act as A
import hiker as K
from hiker import Rx, Ry, Rz, mm, mv, add, sub, mul, lerp

PI = math.pi
s01, pulse, win = H.s01, H.pulse, H.win
INSERT_AT, INSERT = 19.1, 1.0


def plan(T):
    """Plan time for film time T: the same until 19.10, held for one second, then 1.0 s later."""
    return T if T < INSERT_AT else max(INSERT_AT, T - INSERT)


# ------------------------------------------------------------------ the camera (ruling 1): still until he has rolled, then back and round
def _still(): return H.cam(19.0)


_KEYS = None


def _keys():
    global _KEYS
    if _KEYS is None:
        c = _still(); a = H.cam(21.4); b = H.cam(21.7)
        _KEYS = [(20.15, c.p, c.yaw, c.pitch), (20.75, (.50, -4.65, 1.55), -4.14, -5.51), (21.70, (2.24, -4.19, 1.35), -20.34, -5.08), (22.40, a.p, a.yaw, a.pitch), (22.70, b.p, b.yaw, b.pitch)]
    return _KEYS


def cam(T):
    if T < 19.1: return H.cam(T)
    if T >= 22.7: return H.cam(T - 1.0)
    c = _still()
    if T <= 20.15: return c
    KK = _keys()
    p = tuple(H.herm(T, [(k[0], k[1][i]) for k in KK]) for i in range(3))
    return H.Cam(p, H.herm(T, [(k[0], k[2]) for k in KK]), H.herm(T, [(k[0], k[3]) for k in KK]), 50)


# ------------------------------------------------------------------ the hat (ruling 2): 0.20 s earlier on the road, then three wobbles in 0.65 s, flat at 18.00
WOBBLES = [(17.35, 17.65, 32.), (17.65, 17.85, 20.), (17.85, 17.97, 10.)]


def _road(T):
    """(metres towards the lantern, metres to his right) of the rolling hat: the plan's road, started 0.20 s earlier, settling by 17.45."""
    told = H.herm(T, [(16.6, 16.8), (17.10, 17.30), (17.45, 17.95)])
    return H.herm(told, [(q[0], q[1]) for q in H.HATWAY]), H.herm(told, [(q[0], q[2]) for q in H.HATWAY])


def hat(T):
    """(turn, place, size) of the loose hat for 16.60 <= T < 18.0, else None."""
    if not 16.6 <= T < 18.0: return None
    flat_R, flat_p = H.hat_at(H.FLOP)[:2]
    if T < 17.35:
        k, sd = _road(T); k2, sd2 = _road(T + .02); v = math.atan2(sd2 - sd, k2 - k) if k2 - k > 1e-5 else .2
        lean = .62 * s01((T - 17.12) / .23)                       # it leans and nearly stays up; it arrives at the first wobble's tilt
        a = math.radians(H.HEAD1) + v; rgt, fw = (math.cos(a), -math.sin(a)), (math.sin(a), math.cos(a), 0.)
        lean_up = PI / 2 * s01((T - 17.20) / .15)
        lean = lean_up - math.radians(WOBBLES[0][2]) * s01((T - 17.20) / .15)          # from upright to 32 degrees from flat
        tip = lean if T > 17.2 else 0.
        z = (rgt[0] * math.cos(tip), rgt[1] * math.cos(tip), math.sin(tip)); up = K.cross(z, fw); r = -(k + 3.6) / H.HAT_R
        x = add(mul(fw, math.cos(r)), mul(up, math.sin(r))); g = H.last(k, sd)
        hop = .02 * max(0., math.cos(-r)) ** 12
        return K.tr((x, K.cross(z, x), z)), (g[0], g[1], max(-.045, H.HAT_R * math.cos(tip) - .06 * math.sin(tip) + .005) + hop), (1., 1., 1.)
    u = s01((T - 17.35) / .10)
    for a, b, deg in WOBBLES:
        if a <= T < b:
            v = (T - a) / (b - a); tilt = math.radians(deg) * (1 - .25 * v); phase = 2 * PI * v
            break
    else:
        tilt, phase = 0., 0.
    R = mm(mm(Rz(phase), mm(Rx(tilt), Rz(-phase))), flat_R)
    k, sd = _road(T); g = H.last(k, sd)
    x, y = lerp((g[0], g[1]), (flat_p[0], flat_p[1]), u)
    off = sub(mv(R, (0, 0, .09)), mv(flat_R, (0, 0, .09)))        # the crown's middle stays where it is
    return R, (x - off[0], y - off[1], flat_p[2] + H.HAT_R * math.sin(tilt)), (1., 1., 1.)


# ------------------------------------------------------------------ the pats (ruling 2): 16.35 and 16.55, a flat palm, fingers together, on top of his bald head
def _norm(a): return K.unit(a)


def _frame(n, fingers):
    z = _norm(n); y = _norm(sub(fingers, mul(z, K.dot(fingers, z)))); x = K.cross(y, z); return K.tr((x, y, z))


def _blend_grip(a, b, u, arc=(0., 0., 0.)):
    """A flat hand moving from one laid place to another: one mesh all the way, nothing swaps."""
    Ra, pa = a; Rb, pb = b
    cols = lambda R, i: (R[0][i], R[1][i], R[2][i])
    z = lerp(cols(Ra, 2), cols(Rb, 2), u); y = lerp(cols(Ra, 1), cols(Rb, 1), u)
    p = lerp(pa, pb, u); h = math.sin(PI * u)
    return _frame(z, y), add(p, mul(arc, h))


def _pat(T, P):
    A.ground_hands(P, 'LR')
    ground = (P['gripR'][1], P['gripR'][2])
    if not 16.12 < T < 16.72: return
    head = K.solve(P)[0]['head']
    n = mv(head.R, (0., 0., 1.)); across = mv(head.R, (-1., .25, 0.))
    lift = H.herm(T, [(16.12, .08), (16.28, .09), (16.35, .0), (16.45, .075), (16.55, .0), (16.62, .05), (16.72, .08)])
    top = head.at(add(K.HD, (.16, .02, .17)))
    n = _norm(mv(head.R, (.55, .1, .83)))
    on = (_frame(n, mv(head.R, (-.83, .1, .55))), add(top, mul(n, lift)))
    u = s01((T - 16.12) / .17) * (1 - s01((T - 16.56) / .16))
    R, p = _blend_grip(ground, on, u, (.16, -.05, .14))
    P['gripR'] = ('flatR', R, p); P['elbowR'] = lerp((.7, -1., -.2), (1., -.2, .7), u)


_END = None
_LOW = None


def _lie_low(lie):
    global _LOW
    if _LOW is None:
        fr = K.solve(lie)[0]; _LOW = min(fr[n].at(q)[2] for n, pts in A.BODY for q in pts)
    return _LOW


def _end():
    global _END
    if _END is None: _END = A.pose_for(19.85)[0]
    return _END


def getup(T):
    """Round 2: no roll. Chin down, palms beside the hips, try 1 to 50 degrees, the bag pulls him back, try 2, the left knee."""
    lie = A.pose_for(H.UP - 1e-3)[0]; B = _end()
    P = dict(lie); P['hat_free'] = H.hat_at(H.UP); P['tuft'] = 1.; P.pop('gripL', None); P.pop('gripR', None)
    root = K.F(lie['root_R'], lie['root_p'])
    deg = lambda d: -math.radians(90 - d)                          # torso angle above the ground to the figure's lean
    lay = deg(20)
    pitch = H.herm(T, [(19.10, lie['pitch']), (19.45, lay), (19.62, deg(41)), (19.80, deg(50)), (19.85, deg(50))])
    if T >= 19.85: u = s01((T - 19.85) / .15) if T >= 20. else max(0., (T - 19.85) / .15) ** 2; pitch = H._mix(deg(50), lay, u)          # speeding up, no bounce
    if T >= 20.20: pitch = H.herm(T, [(20.20, lay), (20.35, deg(45)), (20.55, deg(80)), (20.62, deg(84))])
    fwd = s01((T - 20.55) / .26)                                   # he leans forward on to the knee
    P['pitch'] = H._mix(pitch, B['pitch'], fwd) + .012 * math.sin(2 * PI * 14 * T) * win(T, 19.80, 19.85, .02)
    P['hip'] = H._mix(.17 + .03 * pulse(T, 19.25, .12, .16) + .03 * pulse(T, 20.02, .09, .12), B['hip'], s01((T - 20.58) / .24)) - .025 * pulse(T, 20.78, .04, .14)
    P['head_nod'] = H.K_(T, (19.10, lie['head_nod']), (19.24, -.90), (19.45, -.80), (19.80, -.45), (19.87, -.45), (20.00, -.40), (20.04, -.92), (20.20, -.85), (20.34, -.70), (20.55, -.20), (20.85, B['head_nod']))          # chin to chest: the crown, never the face
    for k in ('head_turn', 'head_tilt', 'twist', 'roll', 'sway'): P[k] = H._mix(0., B.get(k, 0.), fwd)
    P['knee_out'] = H._mix(.5, B['knee_out'], fwd); P['mouth'] = 'flat'; P['eyes'] = 1. if T > 19.2 else .5; P['brows'] = (-.012, -.2)
    for s in 'LR':
        a, ang, yaw = lie['boot' + s]; b, bang, byaw = B['boot' + s]
        u = s01((T - (20.57 if s == 'L' else 20.66)) / (.21 if s == 'L' else .18))
        side = root.at((-.40, .05, .16)) if s == 'L' else lerp(a, b, .5)
        q = lerp(lerp(a, side, u), lerp(side, b, u), u)
        P['boot' + s] = (q, H._mix(ang, bang, u), H._mix(yaw, byaw, u))
    # hands: they slide in beside his hips, a little behind, 0.48 m each side, palms down, fingers out
    into = .02 - .025 * win(T, 20.22, 20.55, .06)
    shake = .01 * math.sin(2 * PI * 13 * T) * win(T, 19.80, 19.85, .02)
    for s, k in (('L', -1), ('R', 1)):
        old = (mm(lie['root_R'], Rz(math.atan2(-k, -.4))), root.at((k * .50, -.41, .02)))
        new = (mm(lie['root_R'], Rz(-k * PI / 2)), root.at((k * .48 + shake, -.14, into)))
        u = s01((T - 19.25) / .20); R_, p_ = _blend_grip(old, new, u, (0., 0., .04))
        P['elbow' + s] = lerp((k * 1., -.6, .0), (k * 1., -.1, .25), u)
        free = s01((T - 20.60) / .22)
        if free <= 0: P['grip' + s] = ('flatR' if s == 'R' else 'rockL', R_, p_)
        else:
            wr = add(p_, mv(R_, (0, -.09, .046)))
            P['hand' + s] = H.mixed(('w', wr), B['hand' + s], free); P['elbow' + s] = lerp(P['elbow' + s], B['elbow' + s], free)
    # the bag stays in the mud on try 1 (its straps stretch), lands with a squash, and pops free at 20.40 on try 2
    squash = 1. - .12 * pulse(T, 19.99, .035, .14); drop = pulse(T, 20.86, .06, .2)
    P['bag'] = (.25 * pulse(T, 20.40, .06, .22), .030 * pulse(T, 20.02, .09, .12) - .045 * drop, squash)
    P['cup'] = lerp((0., 0.), B['cup'], fwd)
    hold = win(T, 19.45, 19.90, .10) + win(T, 20.20, 20.40, .06)
    if hold > 0:                                                   # held back towards the mud by up to 6 cm from where it would ride
        P['bag_slip'] = 0.; P['bag'] = (P['bag'][0] - .55 * hold * (P['pitch'] - lay), P['bag'][1] - .02 * hold, P['bag'][2])
    if fwd >= 1:
        for k in ('gripR', 'gripL'): P.pop(k, None)
    fr = K.solve(P)[0]
    low = min(fr[n].at(q)[2] for n, pts in A.BODY for q in pts)
    dz = max(0., min(-.06, _lie_low(lie)) - low)                   # as deep in the mud as he lies, never deeper
    if dz > 0:
        o = P['root_p']; P['root_p'] = (o[0], o[1], o[2] + dz)
    return P


# ------------------------------------------------------------------ job 7: the first try is effort (film 19.20 to 21.25, then the old 20.55 on, 0.70 s later)
STRETCH = .70


def getup7(T):
    """He pushes, slows, shakes, stops almost up, the bag tips, he drops back with weight, lies still, then a second try on the right hand first."""
    if T < 19.20: return getup(T)
    lie = A.pose_for(H.UP - 1e-3)[0]; base = getup(19.2); end = getup(20.55)
    deg = lambda d: -math.radians(90 - d)
    P = dict(base); root = K.F(lie['root_R'], lie['root_p'])
    ang = H.herm(T, [(19.20, 20.), (19.40, 20.5), (19.58, 40.), (19.72, 53.), (19.86, 61.), (19.95, 63.), (20.08, 61.5), (20.16, 62.), (20.28, 55.)])
    if T >= 20.28: ang = H._mix(55., 19., s01((T - 20.28) / .17)) if T >= 20.45 else H._mix(55., 19., ((T - 20.28) / .17) ** 2)
    if T >= 20.85: ang = H.herm(T, [(20.85, 19.), (21.02, 31.), (21.10, 40.), (21.19, 66.), (21.25, 80.)])
    strain = win(T, 19.62, 20.22, .12); shake = math.sin(2 * PI * 10.5 * T) * strain
    P['pitch'] = deg(ang) + .016 * shake
    P['hip'] = .17 + .02 * pulse(T, 19.24, .10, .14) + .012 * shake + .025 * pulse(T, 20.47, .05, .12)
    P['head_nod'] = H.K_(T, (19.20, base['head_nod']), (19.36, -.80), (19.70, -.30), (19.95, -.22), (20.16, -.35), (20.30, .10), (20.45, -.10), (20.50, -.95), (20.62, -.82), (20.85, -.85), (20.98, -.72), (21.10, -.55), (21.25, end['head_nod']))
    second = win(T, 20.78, 21.16, .14)
    P['head_turn'] = H.K_(T, (20.80, 0.), (20.95, -.45), (21.12, -.30), (21.22, 0.))          # he looks to the hand he will push on
    P['head_tilt'] = 0.; P['mouth'] = 'flat'; P['eyes'] = .55 if 20.46 <= T < 20.72 else 1.; P['brows'] = (-.012, -.25)
    P['twist'] = .14 * second; P['roll'] = .17 * second
    for s, k in (('L', -1), ('R', 1)):
        P['boot' + s] = tuple(lie['boot' + s])
        R_, p_ = (mm(lie['root_R'], Rz(-k * PI / 2)), root.at((k * .48, -.14, .02)))          # the old planted places
        u = s01((T - 19.22) / .20); old = (mm(lie['root_R'], Rz(math.atan2(-k, -.4))), root.at((k * .50, -.41, .02)))
        if T < 19.45: R_, p_ = _blend_grip(old, (R_, p_), u, (0., 0., .04))
        p_ = add(p_, (shake * .008, 0., -.012 * strain))
        if s == 'R':                                                 # second try: the right hand lifts and goes down again, behind him, to push from there
            back = (mm(lie['root_R'], Rz(math.radians(-150))), root.at((.36, -.24, .02)))
            go = s01((T - 20.72) / .16); home = s01((T - 21.10) / .15)
            if go > 0 and home < 1:
                R_, p_ = _blend_grip((R_, p_), back, go, (0., 0., .16))
                if home > 0: R_, p_ = _blend_grip((R_, p_), (mm(lie['root_R'], Rz(-PI / 2)), root.at((.48, -.14, .02))), home, (0., 0., .10))
        P['grip' + s] = ('flatR' if s == 'R' else 'rockL', R_, p_)
        P['elbow' + s] = lerp((k * 1., -.6, .0), (k * 1., -.1, .25), u) if not (s == 'R' and second > 0) else lerp((1., -.1, .25), (.5, -1., .2), second)          # u: from the old elbows, no jump at 19.20
    # the bag stays in the mud, tips back and takes him with it, lands with a squash
    tip = pulse(T, 20.16, .14, .18); slam = pulse(T, 20.44, .03, .16)
    hold = win(T, 19.40, 20.36, .12) + win(T, 20.88, 21.15, .06)
    P['bag'] = (-.34 * tip + .55 * hold * -(P['pitch'] - deg(20)) * .9 + .25 * pulse(T, 21.14, .05, .16), .030 * pulse(T, 20.55, .10, .16) - .03 * hold, 1. - .18 * slam)
    P['cup'] = (-.5 * slam + .3 * tip, 0.)
    w = s01((T - 21.17) / .08)
    if w > 0:                                                        # arrives exactly in the old pose of 20.55
        for k_ in ('pitch', 'hip', 'head_nod', 'head_turn', 'twist', 'roll'): P[k_] = H._mix(P[k_], end.get(k_, 0.), w)
        P['bag'] = tuple(H._mix(a_, b_, w) for a_, b_ in zip(P['bag'], end['bag']))
    if w >= 1: P = dict(end)
    fr = K.solve(P)[0]
    low = min(fr[n].at(q)[2] for n, pts in A.BODY for q in pts)
    dz = max(0., min(-.06, _lie_low(lie)) - low)
    if dz > 0 and T < 21.25:
        o = P['root_p']; P['root_p'] = (o[0], o[1], o[2] + dz)
    return P


def old_time(T):
    """Job 7: the time of the 33.0 s film that shows the same thing (for everything but the authored first try)."""
    return T if T < 19.2 else T - STRETCH if T >= 20.85 else 19.19


# ------------------------------------------------------------------ job 7: every planted boot stands on the rock (9.0 to 12.0)
RETIME = {(0, 1): (9.40, 9.94), (0, 2): (10.42, 10.88), (1, 1): (9.92, 10.44), (1, 2): (10.86, 99)}          # (left or right, step): (lands, lifts)


def _ridge_feet():
    """The same steps in the same places, but each sole lies along its slope, pressed 8 mm in, and a boot lifts before the leg would drag it off the rock."""
    def one(side, i, p):
        land, lift, x, y, d, z, _ = p; s = H.near(x, y)[0]; sl = (H.rise(s + .05, False) - H.rise(s - .05, False)) / .1; ang = math.atan(max(0., sl))
        land, lift = RETIME.get((side, i), (land, lift))
        return land, lift, x, y, d, H.rise(s - .07, False) - .022, ang
    return H.Feet(*[[one(side, i, p) for i, p in enumerate(feet)] for side, feet in enumerate(H.FEET_R.P)], .10)          # a lower swing: a heavy walker's step, never a float


FEET_R7 = _ridge_feet()
LANDS = (9.40, 9.92, 10.42, 10.86, 11.16)


def on_rock(P, t):
    back = s01((t - 11.86) / .12)                                     # by 11.98 the ground goes and he is where the slide of the old film starts
    for i, s in enumerate('LR'):
        a, ang, d, _ = FEET_R7.at(i, t); new = (a[0], a[1], a[2] + H.sag(t)); old = P['boot' + s]
        P['boot' + s] = (lerp(new, old[0], back), H._mix(ang, old[1], back), old[2])
    P['hip'] -= .032 * sum(pulse(t, L, .07, .22) for L in LANDS)      # his weight comes down on each step
    P['hip'] -= .045 * pulse(t, 10.74, .12, .20)                       # and lower over the wide one, so the back boot stays on the rock until it lifts


# ------------------------------------------------------------------ one pose for one film time
def pose_for(T):
    """(pose, hand shapes) at film time T."""
    if 19.1 <= T < 20.85:
        P = getup(T)
        u = s01((T - 20.74) / .11)
        if u > 0:                                                  # it arrives exactly in act.py's knee pose
            B = _end()
            for k in ('pitch', 'hip', 'roll', 'sway', 'twist', 'head_nod', 'head_turn', 'head_tilt', 'knee_out'): P[k] = H._mix(P[k], B.get(k, 0.), u)
            for s in 'LR':
                P['boot' + s] = tuple(H._mix(a, b, u) for a, b in zip(P['boot' + s], B['boot' + s])); P['hand' + s] = H.mixed(P['hand' + s], B['hand' + s], u)
            if u >= .99: P = dict(B); P['hat_free'] = H.hat_at(H.UP)
        return _clear_boots(P, T), {}
    t = T if T < 19.1 else T - 1.0
    P, kind = A.pose_for(t)
    if 9.0 <= T < 12.0: on_rock(P, T)
    if H.STOP + .1 <= t < H.UP:                                    # ruling 2: head up, pats, then the hat
        P['head_nod'] = H.K_(T, (15.5, .55), (15.6, .10), (15.8, .62), (16.05, .60), (16.20, -.88), (16.72, -.84), (16.95, -.72), (17.3, -.86), (18.10, -.90), (18.27, .92), (19.08, .90), (19.1, .9))
        P['tuft'] = 1.; kind = {}
        _pat(T, P)
        tuft = pulse(T, 16.37, .06, .3) + pulse(T, 16.57, .06, .4)
        P['tuft_sway'] = (.35 * tuft * math.sin(30 * T), .25 * tuft * math.cos(27 * T))
        h = hat(T)
        if h: P['hat_free'] = h
        elif T < 16.6: P['hat_free'] = (K.I3, (0., 0., -9.), (.001,) * 3)
    if H.TRIP + .1 <= T < 6.3:                                     # ruling B4: less hop, a boot near the ground, the body falls forward
        w = win(T, H.TRIP + .1, 6.15, .12)
        for s in 'LR':
            a, ang, yaw = P['boot' + s]; ground = .13 + (H.LOG_TOP if a[0] > H.EDGE_L else 0.)
            high = a[2] - ground
            if high > .02: P['boot' + s] = ((a[0], a[1], ground + .02 + (high - .02) * (1 - .62 * w)), ang * (1 - .4 * w), yaw)
        P['pitch'] += .17 * w; P['hip'] -= .025 * w
    if 9.0 <= T < 12.0: return P, kind                                # on the rock the boots are already exact
    return _clear_boots(P, T), kind


def _clear_boots(P, T):
    """On the slope and at the lantern no sole goes below the ground."""
    if T < H.STOP or T >= 25.6: return P
    for s in 'LR':
        a, ang, yaw = P['boot' + s]
        low = K.F(mm(P['root_R'], mm(Rz(yaw), Rx(ang))), a)
        dz = max(0., -.008 - min(low.at(q)[2] for q in K.SOLE_POINTS))
        if dz > 0: P['boot' + s] = ((a[0], a[1], a[2] + dz), ang, yaw)
    return P


# ------------------------------------------------------------------ at the fire: the arms as drawn by the director (film 27 to 33)
MUG = (.26, .34, .57)                                               # forward of the chest towards the fire, below the chin: the film camera sees the forearm (root frame)


HAT_REST = (H.SEAT[0] - .44, H.SEAT[1] - .96)                        # front left, on the ground before the green bag, clear of it, the snail and his hand


SLIDE, DOWN = .20, .45                                               # s after HATFALL: off the back of his head by then; on the ground by then


def _turn(A_, B_, w):
    """The turn w of the way from A_ to B_, along the shortest way."""
    D = mm(B_, K.tr(A_)); c = max(-1., min(1., (D[0][0] + D[1][1] + D[2][2] - 1) / 2)); a = math.acos(c)
    if a < 1e-4: return B_
    axis = K.unit((D[2][1] - D[1][2], D[0][2] - D[2][0], D[1][0] - D[0][1]))
    return mm(H._about(axis, a * w), A_)


def fire_hat(pt, head):
    """From where it sits, tipped back, it slides off BACKWARDS, tipping further, drops behind him to the front left, rocks and lies FLAT.
    head: the head's frame in this picture. The first picture of the fall is the hat as he wears it."""
    d = pt - H.HATFALL; flat = Rz(math.radians(-35)); zf = -.035
    if d < DOWN:
        def off(u):                                                   # in the head's own space: back off the crown, tipping further back
            q = u ** 1.5
            return mm(head.R, Rx(1.02 + .80 * q)), head.at(add(K.HD, (0., -.01 - .25 * q, .035 - .07 * q)))
        if d <= SLIDE: R, p = off(max(0., d) / SLIDE); return R, p, (1., 1., 1.)
        R1, p1 = off(1.); w = (d - SLIDE) / (DOWN - SLIDE)
        land = (HAT_REST[0], HAT_REST[1], zf + H.HAT_R * math.sin(.55))
        back = K.unit(sub(p1, head.at(add(K.HD, (0., 0., 0.)))))
        via = (p1[0] + .22 * back[0], p1[1] + .22 * back[1] - .10, p1[2] - .10)
        g = 1 - (1 - w) ** 1.5
        p = tuple((1 - g) ** 2 * p1[i] + 2 * g * (1 - g) * via[i] + g * g * land[i] for i in range(3))
        return _turn(R1, mm(flat, Rx(.55)), s01(w)), p, (1., 1., 1.)
    v = min(1., (d - DOWN) / .85)
    tilt = .55 * (1 - v) ** 2 * math.cos(2 * PI * 1.5 * v)
    return mm(flat, Rx(tilt)), (HAT_REST[0], HAT_REST[1], zf + H.HAT_R * abs(math.sin(tilt))), (1., 1., 1.)


def camp(T, P):
    """Leaning back on his RIGHT arm, the hand flat BEHIND his hips, fingers back and out. LEFT arm: upper arm down along the ribs,
    forearm forward and up to the cup, handle towards his left. When he drinks the elbow stays low and the forearm lifts the cup."""
    P = dict(P); P['pitch'] = -.32; P['roll'] = .17
    P['twist'] = -math.radians(8); P['head_turn'] += math.radians(8)      # the chest opens 8 degrees to the fire; his look does not move
    root = H.root(P)
    point = root.at((.285, -.285, .0))
    P['gripR'] = ('flatR', mm(P['root_R'], Rz(math.radians(-150))), (point[0], point[1], .012)); P['elbowR'] = (1., -.35, .0)
    sip = H.herm(T, [(29.95, 0.), (30.30, 1.), (30.60, 1.), (30.95, 0.)])          # job 7: after his line, before the logo (film 30.65 to 31.65)
    P['head_turn'] *= 1 - .25 * sip; P['head_nod'] = H._mix(P['head_nod'], -.02, s01(sip / .7)); P['pitch'] += .08 * sip; P['roll'] += .02 * sip          # he bends to meet the cup, so the elbow can stay low
    R = mm(P['root_R'], Rz(PI)); w_at = root.at(MUG)
    if sip > 0:                                                      # the near rim meets the lower lip, under the moustache; the mug stays outside his face
        head = K.solve(P)[0]['head']; lip = head.at(add(K.HD, (0., .212, -.137))); n = K.unit(mv(head.R, (0., 1., -.12)))
        axis = K.unit(K.cross((0., 0., 1.), mul(n, -1.))); R1 = mm(H._about(axis, .62), R)
        toface = mv(K.tr(R1), mul(n, -1.)); d = K.unit((toface[0], toface[1], 0.))
        rim = (d[0] * .09, d[1] * .09, .074)
        at_lip = sub(add(lip, mul(n, .006)), mv(R1, rim))
        u = s01(sip / .85); R = mm(H._about(axis, .62 * s01((sip - .35) / .65)), R)
        w_at = add(lerp(w_at, at_lip, sip), mul((0., 0., 1.), .03 * math.sin(PI * sip)))
        w_at = add(w_at, mul(n, .07 * math.sin(PI * sip)))          # it comes up in front of the face, never through it
    pt = plan(T)
    if pt >= H.HATFALL: P['hat_free'] = fire_hat(pt, K.solve(dict(P, hat_free=None))[0]['head'])
    if pt >= H.HATFALL: P['tuft'] = max(.001, s01((pt - H.HATFALL - .05) / .08))          # it comes up as the crown leaves it
    if pt >= 28.6: P['mouth'] = 'content'
    P['mug_R'] = R; P['mug_at'] = w_at; P['gripL'] = ('cupL', R, w_at); P['handL'] = ('w', w_at)
    P['elbowL'] = (-.25, -.15, -1.)
    return P
