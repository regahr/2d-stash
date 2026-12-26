"""The first pass of the acting, on the film's plan time: act(t) -> (pose, hand shapes). Camera, boots, slide and hat come from plan2shots."""
import math
from functools import lru_cache
import hiker as K
import plan2shots as H
import hands2; hands2.add()
from hiker import Rz, Rx, Ry, mm, mv, add, sub, lerp

PI = math.pi
s01, pulse, win = H.s01, H.pulse, H.win
BODY = [(n, K.points(n)) for n in ('hips', 'upper', 'head', 'bag')]


def flat_hand(P, side, point, yaw):
    """A flat hand laid on something: point = under the palm, fingers towards root direction yaw."""
    P['grip' + side] = ('rockL' if side == 'L' else 'flatR', mm(P['root_R'], Rz(yaw)), tuple(point))


def ground_hands(P, sides='LR'):
    """Both hands flat on the red ground beside his shoulders, as in P08 and P10."""
    root = H.root(P)
    for s, k in (('L', -1), ('R', 1)):
        if s not in sides: continue
        q = root.at((k * .50, -.41, .02)); flat_hand(P, s, (q[0], q[1], .02), math.atan2(-k, -.4))


def on_post(P, t):
    """His left hand holds the lantern post (stills2 on_post)."""
    hold = (H.FLAG[0], H.FLAG[1], .93); sh = H.shoulder(P, -1); R = Rz(math.atan2(sh[1] - hold[1], sh[0] - hold[0]) + PI)
    c = H.cam(t); q = sub(c.p, hold); ly = R[0][1] * q[0] + R[1][1] * q[1]
    return ('postaL' if ly < 0 else 'postbL', R, hold)


# ------------------------------------------------------------------ the slide: every bump runs through him, bag first
def knock(t, delay, up, down): return sum(k * pulse(t, tb + delay, up, down) for tb, k in H.BUMPS + [(H.HOP[1], 1.4)])


def side_knock(t, delay, up, down): return sum(k * pulse(t, tb + delay, up, down) * (1 if i % 2 else -1) for i, (tb, k) in enumerate(H.BUMPS))


def ground_fit(P):
    """How far to lift or lower him so that the lowest point of hips, back, head and bag presses 1 cm into the ground."""
    fr = K.solve(P)[0]; low = 9.
    for n, pts in BODY:
        f = fr[n]
        for p in pts:
            q = f.at(p); g = H.land(q[0], q[1])
            if g > -8: low = min(low, q[2] - g)
    return -.01 - low if low < 8 else 0.


def _lift(P, dz):
    p = P['root_p']; P['root_p'] = (p[0], p[1], p[2] + dz)
    for s in 'LR':
        a, ang, yaw = P['boot' + s]; P['boot' + s] = ((a[0], a[1], max(a[2] + dz, H.land(a[0], a[1]) + .13)), ang, yaw)
        h = P['hand' + s]
        if h[0] == 'w': P['hand' + s] = ('w', (h[1][0], h[1][1], h[1][2] + dz))


def _fit_amount(t):
    a, b = H.HOP
    if t < 13.05 or t >= H.STOP: return 0.
    w = s01((t - 13.05) / .25) * (1 - s01((t - 15.0) / .48))                 # he digs into the pile: at 15.50 he lies as in P08
    if a < t < b:
        u = (t - a) / (b - a); return w * (_fit_raw(a) * (1 - u) + _fit_raw(b) * u)
    return w * _fit_raw(t)


def _fit_raw(t): return ground_fit(_slide_body(t))


def _slide_body(t):
    P = dict(H.pose(t))
    if t >= H.STOP: return P
    on = s01((t - 12.98) / .2); air = win(t, H.HOP[0], H.HOP[1] - .06, .07); flat = pulse(t, H.HOP[1] - .01, .035, .24)
    P['pitch'] += on * (.16 * min(1.4, knock(t, .035, .07, .14)) - .07 * min(1.4, knock(t, .18, .08, .16))) - .22 * flat + .14 * air
    P['head_nod'] += on * (-.36 * min(1.3, knock(t, .08, .08, .14)) + .24 * min(1.3, knock(t, .21, .09, .16)))
    P['roll'] += on * .24 * side_knock(t, .04, .08, .22); P['head_tilt'] += on * .2 * side_knock(t, .09, .08, .18)
    for s, k in (('L', -1), ('R', 1)):
        a, ang, yaw = P['boot' + s]; late = knock(t, .13 + .04 * (k > 0), .07, .16)
        P['boot' + s] = ((a[0], a[1], a[2] + on * (.07 * min(1.3, late))), ang + on * .2 * late, yaw)
        h = P['hand' + s]
        if h[0] == 'a': P['hand' + s] = ('a', h[1] + on * .5 * knock(t, .16 + .05 * (k < 0), .08, .18), h[2] + on * .25 * k * side_knock(t, .2, .08, .2), h[3])
    return P


def _slide(t):
    P = _slide_body(t); kind = {}
    near = [_slide_body(min(H.STOP - 1e-3, max(H.GO, t + k / 30)))for k in (-3, -2, -1, 0)]
    for s in 'LR':
        h = [p['hand' + s] for p in near if p['hand' + s][0] == 'a']
        if P['hand' + s][0] == 'a' and len(h) == 4: P['hand' + s] = ('a',) + tuple(sum(v[i] for v in h) / 4 for i in (1, 2, 3))
    if t < 13.0: kind['R'] = 'pointR'
    elif t < 15.25: kind.update(L='openL', R='openR')
    b = s01((t - 15.2) / .3)                                        # the hands go back and down before the stop, so nothing jumps at 15.50
    if b > 0:
        L = H._lying(H.STOP + 1e-3, dict(H.pose(H.STOP + 1e-3)))
        for s in 'LR': P['hand' + s] = H.mixed(P['hand' + s], L['hand' + s], b)
    dz = _fit_amount(t)
    if dz: _lift(P, dz)
    return P, kind


def _stop_jolt(P, t):
    """15.50: the mud wave stops him. His back and head come up, the boots kick and fall to the sides."""
    j = pulse(t, H.STOP - .02, .09, .30); late = pulse(t, H.STOP + .07, .10, .34)
    P['pitch'] += .62 * j; P['head_nod'] += .30 * late - .10 * j
    for s, k in (('L', -1), ('R', 1)):
        a, ang, yaw = P['boot' + s]; up = pulse(t, H.STOP + (.03 if k > 0 else 0), .08, .26)
        P['boot' + s] = ((a[0] + k * .05 * late, a[1], a[2] + .24 * up), ang + .45 * up, yaw - k * .3 * late)


def _down(t):
    """15.50 to 19.10: on his back."""
    P = dict(H.pose(t)); kind = {}
    if t < H.STOP + .1:                                             # hands still in the air for three pictures, then flat
        _stop_jolt(P, t); return P, kind
    _stop_jolt(P, t)
    pat = win(t, H.PAT, 16.86, .13)
    ground_hands(P, 'LR')
    if pat > 0:
        head = H.pose(t)['handR']                                    # plan2shots: the hand on its way to his head and back
        if head[0] == 'mix':
            q = H.root(P).at((.50, -.41, .09)); P.pop('gripR', None); P['handR'] = ('mix', ('w', q), head[2], head[3]) if head[3] < 1 else head[2]; P['elbowR'] = (1., -.2, .9); kind['R'] = 'flatR'
        elif head[0] == 'w' and pat >= 1: P.pop('gripR', None); P['handR'] = head; P['elbowR'] = (1., -.2, .9); kind['R'] = 'flatR'
    if 15.6 < t < 15.9: P['eyes'] = .12
    if t >= H.STARE - .1: P['eyes'] = 1.3; P['mouth'] = 'flat'; P['brows'] = (.014, -.12)          # P10
    b = math.sin(2 * PI * .55 * (t - 15.5)); P['bag'] = (P['bag'][0], P['bag'][1] + .006 * b, P['bag'][2])          # he breathes
    tuft = pulse(t, 16.55, .06, .4) + pulse(t, 16.75, .06, .4)
    P['tuft_sway'] = (.35 * tuft * math.sin(30 * t), .25 * tuft * math.cos(27 * t))
    return P, kind


# ------------------------------------------------------------------ he gets up: hands down, a push, the left boot goes back under him, one knee
KNEE_L, KNEE_R = (-.13, -.30, .215), (.13, .42, .14)                # root places of the boots on one knee (plan2shots _flag)


@lru_cache(maxsize=None)
def _knee_drop():
    """How far his hips must come down at 20.00 for the back knee to rest on the ground, as in P11. Worked out once, then faded in and out."""
    P = _stand(20.0); d = 0.
    while d < .24 and K.solve(P)[2]['kneeL'][2] > .10: P['hip'] -= .01; d += .01
    return d


def _getup(t):
    lie = dict(H.pose(H.UP - 1e-3)); r = H.root(lie)
    P = H.blank(H.man(H.UP)); P['hat_free'] = H.hat_at(t); P['tuft'] = 1.
    P['root_p'] = lie['root_p']; P['root_R'] = lie['root_R']; P['yaw'] = lie['yaw']; r = H.root(P)
    hands = s01((t - 19.10) / .14)                                  # 1. the hands find the ground beside his hips
    push = s01((t - 19.18) / .40)                                   # 2. he pushes: chest up, seat off the mud, rolled to his left
    knee = s01((t - 19.46) / .30)                                   # 3. over on to the left knee, forward, and a small settle
    over, settle = pulse(t, 19.66, .10, .20), pulse(t, 19.76, .10, .22)
    P['pitch'] = H._mix(H._mix(lie['pitch'], -.30, push), .40, knee) + .14 * over
    P['hip'] = H._mix(H._mix(.17, .30, push), .46, knee) + .025 * over - .022 * settle
    P['roll'] = -.30 * push * (1 - knee); P['sway'] = -.07 * push * (1 - knee); P['twist'] = .18 * push * (1 - knee)
    P['head_nod'] = H.K_(t, (19.10, lie['head_nod']), (19.19, .20), (19.34, .50), (19.54, .34), (19.70, .10), (19.82, .42))
    P['head_turn'] = H.K_(t, (19.10, 0), (19.3, -.35), (19.55, 0))
    P['knee_out'] = H._mix(.5, .14, knee); P['mouth'] = 'frown' if t < 19.55 else 'flat'; P['brows'] = (-.012, -.25)
    jolt = pulse(t, 19.35, .06, .30); P['bag'] = (.34 * jolt, -.05 * jolt, 1.); P['cup'] = (-.6 * jolt, .25 * jolt)          # the bag leaves the mud last
    for s, k in (('L', -1), ('R', 1)):
        a, ang, yaw = lie['boot' + s]
        if s == 'L':                                                # out to the side and back under him, over the ground
            u = s01((t - 19.24) / .46); start = a; end = r.at(KNEE_L); mid = r.at((-.46, .06, .18))
            q = lerp(lerp(start, mid, u), lerp(mid, end, u), u)
            P['boot' + s] = (q, H._mix(ang, -1.15, u), H._mix(yaw, 0., u))
        else:
            u = s01((t - 19.36) / .34); P['boot' + s] = (lerp(a, r.at(KNEE_R), u), H._mix(ang, 0., u), H._mix(yaw, -.1, u))
        flat = r.at((k * (.38 if s == 'L' else .40), -.13, .02))
        P['hand' + s] = H.mixed(lie['hand' + s], ('w', (flat[0], flat[1], .09)), hands)
        lift = 19.32 if s == 'R' else 19.36
        if 19.18 <= t < lift: flat_hand(P, s, (flat[0], flat[1], .02), math.atan2(-k, -.5))
    return P


def _to_knee(t, P):
    """19.5 to 20.3: right hand on the raised knee, he looks at the flag, then his face turns to us (P11 at 20.00)."""
    w = win(t, 19.56, 20.22, .2)
    if t < 19.5: return
    P['hip'] -= _knee_drop() * s01((t - 19.5) / .2) * (1 - s01((t - 20.15) / .3))
    r = H.root(P); J = K.solve(P)[2]; q = J['kneeR']; c = H.cam(t)
    look = win(t, 19.82, 20.12, .22)
    P['head_turn'] += -1.05 * look; P['twist'] += -.34 * look; P['cup'] = (P['cup'][0] - 1.25 * look, P['cup'][1] - .3 * look)
    n = math.hypot(c.p[0] - q[0], c.p[1] - q[1]); cv = ((c.p[0] - q[0]) / n, (c.p[1] - q[1]) / n)
    J = K.solve(P)[2]; q = J['kneeR']
    spot = (q[0] + cv[0] * .13 + c.r[0] * .07, q[1] + cv[1] * .13 + c.r[1] * .07, q[2] + .08)
    if 19.68 <= t < 20.18:
        flat_hand(P, 'R', spot, -.35)
    else:
        P['handR'] = H.mixed(P['handR'], ('w', spot), s01((t - 19.5) / .14) * (1 - s01((t - 20.18) / .24)))
    P['handL'] = H.mixed(P['handL'], ('a', .12, .34, .93), w); P['elbowR'] = lerp(P['elbowR'], (1., .25, .2), w)


# ------------------------------------------------------------------ the last steps: weight back, the boot hangs, comes down flat, then body, head and bag
STEPS_DOWN = [(p[0], -1 if side == 0 else 1) for side in (0, 1) for p in H.FEET_W.P[side] if 20.7 <= p[0] < 23.4]


def _walk_weight(t, P):
    w = win(t, 20.45, 23.35, .25)
    if w <= 0: return
    for tl, k in STEPS_DOWN:
        back = pulse(t, tl - .62, .22, .22); land = pulse(t, tl - .04, .08, .30); head = pulse(t, tl + .05, .10, .28); bag = pulse(t, tl + .11, .08, .28)
        P['pitch'] += w * (-.07 * back + .08 * land)
        P['hip'] += -w * .030 * land
        P['sway'] += w * -k * .045 * pulse(t, tl - .50, .28, .34)          # over the boot that stays
        P['head_nod'] += w * .10 * head
        P['bag'] = (P['bag'][0] + w * .12 * bag, P['bag'][1] - w * .028 * bag, P['bag'][2])
        P['cup'] = (P['cup'][0] + w * .35 * pulse(t, tl + .14, .1, .34), P['cup'][1])


def _stand(t):
    """20.3 on: plan2shots walks him; the knee pose hands over to it."""
    P = dict(H.pose(t)); P['hat_free'] = H.hat_at(t)
    _walk_weight(t, P)
    if t < 20.5:                                                     # the toe of the kneeling boot stays on the ground, not in it
        a, ang, yaw = P['bootL']; P['bootL'] = ((a[0], a[1], a[2] + .09 * (1 - s01((t - 20.18) / .26))), ang, yaw)
    if t >= 23.0:                                                    # the hand goes round the post, as in P13
        g = on_post(P, t); u = s01((t - 23.0) / .45)
        P.pop('gripL', None); P['handL'] = H.mixed(H.pose(22.95)['handL'], ('w', g[2]), u); P['elbowL'] = (-1., -.3, -.9)
        if t >= H.HAND - .04: P['gripL'] = g; P['handL'] = ('w', g[2])
        P['mouth'] = 'smile' if t >= 23.4 else P['mouth']; P['eyes'] = .8 if t > H.HAND else 1.
    return P


def act(t):
    if H.GO <= t < H.STOP: return _slide(t)
    if H.STOP <= t < H.UP: return _down(t)
    if H.UP <= t < 25.:
        if t < 19.74: P = _getup(t)
        else:
            u = s01((t - 19.74) / .12)
            if u < 1:
                A, B = _getup(t), _stand(t)
                P = dict(B)
                for k in ('pitch', 'hip', 'roll', 'sway', 'twist', 'head_nod', 'head_turn', 'knee_out'): P[k] = H._mix(A[k], B[k], u)
                for s in 'LR':
                    P['boot' + s] = tuple(H._mix(a, b, u) for a, b in zip(A['boot' + s], B['boot' + s])); P['hand' + s] = H.mixed(A['hand' + s], B['hand' + s], u)
                P['bag'] = B['bag']
            else: P = _stand(t)
        if t < 20.5: _to_knee(t, P)
        return P, {}
    P = dict(H.pose(t)); kind = {}
    if H.ROCK > t >= 6.62: kind.update(L='openL', R='openR')
    if t < 2.4: kind['L'] = 'pointL'
    if t >= H.ROCK and t < H.GO:
        if t >= 11.0: kind['R'] = 'pointR'
    if H.TRIP <= t < H.SAVED:                                        # the weight of each running step
        for side in (0, 1):
            for p in H.FEET_B.P[side]:
                if H.TRIP < p[0] < H.SAVED: P['head_nod'] += .09 * pulse(t, p[0] + .04, .05, .10); P['bag'] = (P['bag'][0] + .06 * pulse(t, p[0] + .06, .05, .10), P['bag'][1], P['bag'][2])
    if 5.9 <= t < H.ROCK:                                            # on the round log each sole presses 1 cm into the wood (plan 17.3)
        for s in 'LR':
            a, ang, yaw = P['boot' + s]; P['boot' + s] = ((a[0], a[1], a[2] - .024 * s01((a[0] - H.EDGE_L + .15) / .2)), ang, yaw)
    return P, kind


# ------------------------------------------------------------------ the hat: the bent spot hops, then it wobbles like a coin
def hat_extra(t, R, p):
    """Changes to plan2shots.hat_at between 17.00 and 18.00 (plan 17.5): 2 cm hop once a turn, three wobbles, still at 18.00."""
    if not H.HATIN - .2 <= t < H.FLOP + .001: return R, p
    if t < 17.56:
        k = H.herm(t, [(q[0], q[1]) for q in H.HATWAY]); turn = -(k + 3.6) / H.HAT_R
        return R, (p[0], p[1], p[2] + .02 * max(0., math.cos(turn)) ** 12)
    flat_R, flat_p = H.hat_at(H.FLOP)[:2]
    v = min(1., (t - 17.56) / .44); amp = .55 * (1 - v) ** 1.1 * s01(v / .12); phase = 2 * PI * 3 * v ** 1.7
    tilt = mm(Rx(amp * math.cos(phase)), Ry(amp * math.sin(phase)))
    u = s01((t - 17.56) / .12)
    if u < 1: return R, p                                           # it is still going over, as planned
    return mm(tilt, flat_R), (p[0], p[1], flat_p[2] + H.HAT_R * abs(math.sin(amp)) * .9)


def pose_for(t):
    """(pose, hand shapes) with every change applied: what is keyed and what is checked."""
    P, kind = act(t)
    if P.get('hat_free') is not None and H.HATIN - .2 <= t < H.FLOP + .001:
        R, p, s = P['hat_free']
        if H.FLOP - .45 <= t:
            u = s01((t - 17.56) / .1); R2, p2 = hat_extra(max(t, 17.68), R, p)
            if t >= 17.68: R, p = R2, p2
        else: R, p = hat_extra(t, R, p)
        P['hat_free'] = (R, p, s)
    return P, kind
