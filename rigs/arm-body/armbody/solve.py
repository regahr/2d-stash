"""Arm solver (inside limits, with a naturalness cost), the verdict, finger presets and thumb.
Axes (cm): x right in the picture, y up, z toward the viewer. The person's RIGHT side is negative x."""
import numpy as np
from scipy.optimize import least_squares

from . import rig
from .rig import P, J, NM, unit, measure, hand_frame, pre

ARM = ['clavicle_ry', 'clavicle_rz', 'uparm_twist', 'uparm_ry', 'uparm_rz', 'elbow_bend', 'lowarm_twist',
       'wrist_ry', 'wrist_rz']

# ---- limits and bands. Source column is repeated in notes.md -------------------------------------------
HARD = {  # measured on the result; upper ends of the ranges in research file B2 (CDC, StatPearls)
    'pron': (-90, 82),    # supination 85-91, pronation 77-82 (CDC)
    'flex': (-75, 80),    # extension 55-75, flexion 65-80 (StatPearls, not verified at source)
    'ulnar': (-25, 45),   # radial 15-25, ulnar 30-45 (same)
    'elbow': (0, 145),    # MY CHOICE (B2 has no elbow maximum; Gates daily tasks use 0-121)
}
BAND = {  # daily-life band, Gates 2016. The paper text I read does not say which sign is which side
    'pron': (-53, 53),    # paper: -53/0/13. MY CHOICE: 53 both ways so that neither reading is punished
    'flex': (-40, 38),
    'ulnar': (-28, 38),
    'hum': (-67, 67),     # paper: -55/0/79. MY CHOICE: middle value both ways, same reason
}
SLACK = 10              # degrees past a band before the verdict says "unnatural" (MY CHOICE)
RAISE_MAX = 0.35        # elbow height above its lowest possible, in upper-arm lengths (MY CHOICE)
PALM_FAR = 70           # degrees between the asked palm and the palm the arm picks by itself: "unusual, say why"
                        # chosen from the data (README): good film arms reach 48 at most, the known wrong ones 90+
PALM_GIVE = 30          # the same for a flat thing given, taken or put up (Rega, 2026-12-31): refused hands 45 to 54, palm to us 0 to 7
LIMIT = {'tool': PALM_FAR, 'free': PALM_FAR, 'give': PALM_GIVE}     # the palm is judged for these uses only
USES = tuple(LIMIT) + ('paper', 'surface')
_rest_state = rig.fk(np.zeros((1, NM)))[0]
SHOULDER_CM = {s: _rest_state[J[pre(s) + 'uparm'], :3].copy() for s in ('right', 'left')}
UPPER_CM = float(np.linalg.norm(_rest_state[J['r_lowarm'], :3] - _rest_state[J['r_uparm'], :3]))
FORE_RATIO = float(np.linalg.norm(_rest_state[J['r_wrist'], :3] - _rest_state[J['r_lowarm'], :3]) / UPPER_CM)


def over(x, lo, hi):
    return max(0.0, lo - x) + max(0.0, x - hi)


def angle_between(a, b):
    return float(rig.ang(a, b))


class Arm:
    def __init__(self, side):
        self.side = side
        p = pre(side)
        self.idx = [P[p + n] for n in ARM]
        lim = [rig.LIMITS[p + n] for n in ARM]
        self.lo = np.array([a for a, _ in lim]) - 1e-6
        self.hi = np.array([b for _, b in lim]) + 1e-6
        self.arm_pts = [J[p + k] for k in ('lowarm', 'wrist', 'index1', 'pinky1', 'index_null', 'middle_null')]

    def full(self, x, base=None):
        pm = np.zeros((len(x), NM)) if base is None else np.repeat(base[None], len(x), 0)
        pm[:, self.idx] = x
        return pm


def residuals(S, x, arm, goal, natural=True):
    m = measure(S, arm.side)
    r = []
    r += list((m['wr'] - goal['wrist']) / 1.0)
    for key in ('f', 'n'):
        tgt = goal.get(key)
        r += list((m[key] - unit(tgt)) * 14) if tgt is not None else [0, 0, 0]
    for key, (lo, hi) in HARD.items():
        r.append(over(m[key], lo, hi) / 1.5)
    # body: the arm must not sink into the trunk or head
    pts = S[arm.arm_pts, :3]
    pts = np.vstack([pts, (m['el'] + m['wr']) / 2, (m['el'] + m['sh']) / 2])
    rad = np.array([4.0, 3.0, 1.5, 1.5, 1.0, 1.0, 4.0, 1.0])
    r += list(rig.torso_depth(pts, rad) * 1.5)
    r.append((max(0.0, m['raise_'] - 0.9) * 10) if goal.get('elbow_up') else 0.0)   # only for negative tests
    if goal.get('elbow_up'):
        r[-1] = max(0.0, 0.85 - m['raise_']) * 40
    # ---- natural cost: the same terms for every hold ----
    w = 1.0 if natural else 0.0
    for key, (lo, hi) in BAND.items():
        r.append(w * over(m[key], lo, hi) / 14.0)
    r.append(w * m['pron'] / 90.0)                 # weak pull to the neutral forearm
    r.append(w * m['flex'] / 60.0)                 # weak pull to a straight wrist
    r.append(w * m['ulnar'] / 60.0)
    r.append(w * m['hum'] / 250.0)
    r.append(w * m['raise_'] * 3.0)                # gravity: the elbow hangs as low as it can
    r.append(w * m['elev'] / 120.0)                # upper arm close to hanging
    r.append(w * x[0] / 0.20)                      # shoulder relaxed (clavicle, radians)
    r.append(w * x[1] / 0.20)
    r += list(w * np.clip(np.abs(x[2:5]) - 0.0, 0, None) * 0.05)   # tiny tie-breaker
    return np.array(r, float), m


def optimise(arm, goal, x0, natural, prev=None, nfev=60):
    cache = {}

    def fun(x):
        S = rig.fk(arm.full(x[None]))[0]
        r, _ = residuals(S, x, arm, goal, natural)
        if prev is not None:
            r = np.concatenate([r, (x - prev) * 6.0])
        return r

    def jac(x):
        h = np.where(x + 2e-3 > arm.hi, -2e-3, 2e-3)
        X = np.repeat(x[None], len(x) + 1, 0)
        X[np.arange(1, len(x) + 1), np.arange(len(x))] += h
        S = rig.fk(arm.full(X))
        rs = []
        for k in range(len(X)):
            r, _ = residuals(S[k], X[k], arm, goal, natural)
            if prev is not None:
                r = np.concatenate([r, (X[k] - prev) * 6.0])
            rs.append(r)
        return np.stack([(rs[k + 1] - rs[0]) / h[k] for k in range(len(x))], 1)

    res = least_squares(fun, np.clip(x0, arm.lo, arm.hi), jac=jac, bounds=(arm.lo, arm.hi), max_nfev=nfev)
    return res.x, float(res.cost)


def search(arm, goal, natural, starts=28, seed=1):
    rng = np.random.default_rng(seed)
    X = [np.zeros(9)] + [rng.uniform(arm.lo, arm.hi) * np.array([.3, .3, 1, 1, 1, 1, 1, .6, .6])
                         for _ in range(starts - 1)]
    tried = [optimise(arm, goal, x0, natural, nfev=25) for x0 in X]
    tried.sort(key=lambda a: a[1])
    best = [optimise(arm, goal, x, natural, nfev=80) for x, _ in tried[:4]]
    return min(best, key=lambda a: a[1])


def errors(m, goal):
    e = {'pos_cm': float(np.linalg.norm(m['wr'] - goal['wrist']))}
    for k in ('f', 'n'):
        e[k + '_deg'] = angle_between(m[k], goal[k]) if goal.get(k) is not None else None
    e['past_hard_deg'] = max(over(m[k], *HARD[k]) for k in HARD)
    return e


def reached(e):
    return (e['pos_cm'] < 2.0 and e['past_hard_deg'] < 3.0
            and all(e[k] is None or e[k] < 15 for k in ('f_deg', 'n_deg')))


def judge(S, x, arm, goal, reach_ok):
    m = measure(S, arm.side)
    e = errors(m, goal)
    reasons = []
    if not reach_ok:
        parts = []
        if e['pos_cm'] >= 2:
            parts.append(f"wrist misses the target by {e['pos_cm']:.0f} cm")
        for k, name in (('n_deg', 'palm'), ('f_deg', 'fingers')):
            if e[k] is not None and e[k] >= 15:
                parts.append(f'{name} stay {e[k]:.0f} degrees off')
        if e['past_hard_deg'] >= 3:
            parts.append(f"a joint is {e['past_hard_deg']:.0f} degrees past its limit")
        return 'impossible', ['no arm position inside the limits does it: ' + ', '.join(parts)], m, e
    names = {'pron': 'forearm turned', 'flex': 'wrist bent', 'ulnar': 'wrist cocked sideways', 'hum': 'upper arm twisted'}
    for k, (lo, hi) in BAND.items():
        if over(m[k], lo, hi) > SLACK:
            reasons.append(f'{names[k]} {m[k]:.0f} degrees, daily life stays in {lo}..{hi}')
    if m['raise_'] > RAISE_MAX:
        reasons.append(f"elbow held up ({m['raise_']:.2f} upper-arm lengths above where it could hang)")
    pts = S[arm.arm_pts, :3]
    depth = float(rig.torso_depth(pts, 1.0).max())
    if depth > 2:
        reasons.append(f'arm sinks {depth:.0f} cm into the body')
    return ('natural' if not reasons else 'possible but unnatural'), reasons or ['all measures inside the bands'], m, e


def solve_arm(side, wrist, n=None, f=None, elbow_up=False, starts=14):
    arm = Arm(side)
    goal = dict(wrist=np.array(wrist, float), n=None if n is None else unit(np.array(n, float)),
                f=None if f is None else unit(np.array(f, float)), elbow_up=elbow_up)
    x, cost = search(arm, goal, True, starts)
    S = rig.fk(arm.full(x[None]))[0]
    ok = reached(errors(measure(S, side), goal))
    if not ok:  # is it possible at all, when naturalness is ignored?
        x2, _ = search(arm, goal, False, starts, seed=2)
        x2, c2 = optimise(arm, goal, x2, True)
        S2 = rig.fk(arm.full(x2[None]))[0]
        if reached(errors(measure(S2, side), goal)):
            x, cost, S, ok = x2, c2, S2, True
    verdict, reasons, m, e = judge(S, x, arm, goal, ok)
    return dict(arm=arm, x=x, cost=cost, S=S, m=m, err=e, verdict=verdict, reasons=reasons, goal=goal)


def solve_checked(side, wrist, n=None, f=None, use='free', why=None, elbow_up=False):
    """solve, then ask: is the asked palm the one this arm would pick by itself?"""
    assert use in USES, use
    res = solve_arm(side, wrist, n, f, elbow_up)
    res['palm_deg'] = None
    if n is None or use not in LIMIT:
        return res
    own = solve_arm(side, wrist, None, f, starts=12)
    m = res['m']
    asked = res['goal']['n'] - own['m']['f'] * np.dot(res['goal']['n'], own['m']['f'])
    res['palm_deg'] = float(rig.ang(asked, own['m']['n']))
    res['turn_deg'] = float(abs(m['hum'] + m['pron'] - own['m']['hum'] - own['m']['pron']))
    res['forearm_deg'] = float(abs(m['pron'] - own['m']['pron']))
    res['own_t'] = own['m']['t']
    if res['palm_deg'] > LIMIT[use]:
        text = f"palm is {res['palm_deg']:.0f} degrees from the one the arm picks by itself"
        if res['verdict'] == 'natural':
            res['verdict'] = 'natural (reason given)' if why else 'unusual: say why'
            res['reasons'] = [text + (f': {why}' if why else '')]
        else:
            res['reasons'] = res['reasons'] + [text]
    return res


# ---- fingers -------------------------------------------------------------------------------------------
FINGERS = ('index', 'middle', 'ring', 'pinky')
# (MCP, PIP, DIP) anatomical flexion, degrees. glass/power/pinch: B2 (Chao 1989 table). loose/flat: mine.
PRESETS = {
    'fist':  dict(start=(62, 48, 23), close_to=(90, 107, 70)),
    'glass': dict(start=(5, 48, 20), close_to=(75, 90, 60)),
    'pinch': dict(index=(48, 50, 25), others=((45, 65, 35), (50, 72, 40), (55, 78, 45))),
    'loose': dict(each=((18, 25, 12), (24, 34, 18), (30, 42, 22), (36, 48, 26))),
    'flat':  dict(each=((0, 0, 0),) * 4),
    'table': dict(each=((5, 10, 5),) * 4),
}


def _rest_flexion():
    """how bent each finger joint already is when its parameter is zero, so presets can be anatomical"""
    S = rig.fk(np.zeros((1, NM)))[0]
    out = {}
    for side in ('right', 'left'):
        p = pre(side)
        _, n, _ = hand_frame(S, side)
        for fg in FINGERS:
            pts = [S[J[p + 'wrist'], :3]] + [S[J[p + fg + s], :3] for s in ('1', '2', '3', '_null')]
            seg = [unit(b - a) for a, b in zip(pts, pts[1:])]
            for k in (1, 2, 3):
                s = np.sign(np.dot(seg[k] - seg[k - 1], n)) or 1
                out[p + f'{fg}{k}_rz'] = s * angle_between(seg[k - 1], seg[k]) if k > 1 else 0.0
    return out


REST = _rest_flexion()


def set_joint(pm, name, anatomical_deg):
    lo, hi = rig.LIMITS[name]
    pm[P[name]] = np.clip(np.radians(anatomical_deg - REST.get(name, 0.0)), lo, hi)


def set_finger(pm, side, fg, angles):
    for k, a in enumerate(angles, 1):
        set_joint(pm, f'{pre(side)}{fg}{k}_rz', a)


def verts_of(side, joint_names):
    ids = {J[pre(side) + n] for n in joint_names}
    sel = np.isin(rig.SKIN_I, list(ids)) * rig.SKIN_W
    return np.where(sel.sum(1) > 0.55)[0]


def prop_dist(prims, pts):
    """signed distance (cm) from points to the nearest prop surface; negative = inside"""
    d = np.full(len(pts), 1e3)
    for pr in prims:
        if pr['kind'] == 'cyl':
            a, b = pr['a'], pr['b']
            ab = b - a
            t = np.clip((pts - a) @ ab / (ab @ ab), 0, 1)
            d = np.minimum(d, np.linalg.norm(pts - a - t[:, None] * ab, axis=1) - pr['r'])
        elif pr['kind'] == 'box':
            q = np.abs((pts - pr['c']) @ pr['R']) - pr['h']
            d = np.minimum(d, np.linalg.norm(np.maximum(q, 0), axis=1) + np.minimum(q.max(1), 0))
    return d


def close_fingers(pm, side, preset, prims):
    """each finger closes joint by joint from its start angles until its skin touches the prop"""
    spec = PRESETS[preset]
    p = pre(side)
    segs = {fg: [verts_of(side, [fg + '1']), verts_of(side, [fg + '2']), verts_of(side, [fg + '3', fg + '_null'])]
            for fg in FINGERS}
    everything = np.unique(np.concatenate([v for s in segs.values() for v in s]))
    where = {v: i for i, v in enumerate(everything)}
    local = {fg: [np.array([where[v] for v in s]) for s in segs[fg]] for fg in FINGERS}
    ang = {fg: list(spec['start']) for fg in FINGERS}
    stop = {fg: [False] * 3 for fg in FINGERS}
    for fg in FINGERS:
        set_finger(pm, side, fg, ang[fg])
    for _ in range(45):
        d = prop_dist(prims, rig.skin(rig.fk(pm[None])[0], everything))
        for fg in FINGERS:
            touching = [bool((d[local[fg][k]] < -0.15).any()) for k in range(3)]
            for k in range(3):
                distal = any(touching[k:])
                deep = d[local[fg][k]].min() < -0.6
                if not stop[fg][k]:
                    if distal:
                        stop[fg][k] = True
                        if deep:  # started inside the prop: open that joint until it is out
                            stop[fg][k] = False
                            ang[fg][k] -= 4
                    else:
                        ang[fg][k] = min(spec['close_to'][k], ang[fg][k] + 3)
                elif deep and ang[fg][k] > 0:
                    ang[fg][k] -= 1.5
            set_finger(pm, side, fg, ang[fg])
    return {fg: [round(float(a)) for a in ang[fg]] for fg in FINGERS}


THUMB = ['thumb0_ry', 'thumb0_rz', 'thumb1_rx', 'thumb1_ry', 'thumb1_rz', 'thumb2_rz', 'thumb3_rz']


def solve_thumb(pm, side, target, prims=(), pad_dir=None, seed=0):
    """thumb tip to a point, inside the thumb's own MHR limits, not through the props"""
    p = pre(side)
    idx = [P[p + n] for n in THUMB]
    lo = np.array([rig.LIMITS[p + n][0] for n in THUMB]) - 1e-6
    hi = np.array([rig.LIMITS[p + n][1] for n in THUMB]) + 1e-6
    tipv = verts_of(side, ['thumb2', 'thumb3', 'thumb_null'])
    others = verts_of(side, [fg + s for fg in FINGERS for s in ('1', '2', '3')])

    def fun(x):
        q = pm.copy()
        q[idx] = x
        S = rig.fk(q[None])[0]
        tip = S[J[p + 'thumb_null'], :3]
        r = list(tip - target)
        v = rig.skin(S, tipv)
        d = prop_dist(prims, v) if prims else np.full(len(v), 1.0)
        r.append(np.sqrt(np.sum(np.minimum(0, d + 0.15) ** 2)) * 1.5)
        r += list(x * 0.6)
        return np.array(r)

    rng = np.random.default_rng(seed)
    best = None
    for k in range(5):
        x0 = np.zeros(7) if k == 0 else rng.uniform(lo, hi) * 0.6
        res = least_squares(fun, np.clip(x0, lo, hi), bounds=(lo, hi), max_nfev=40, diff_step=1e-2)
        if best is None or res.cost < best.cost:
            best = res
    pm[idx] = best.x
    S = rig.fk(pm[None])[0]
    return float(np.linalg.norm(S[J[p + 'thumb_null'], :3] - target))


def joint_limit_distance(pm, side):
    """degrees from each arm parameter to its nearer MHR limit"""
    out = {}
    for n in ARM:
        k = pre(side) + n
        lo, hi = rig.LIMITS[k]
        v = pm[P[k]]
        out[n] = dict(value=round(float(np.degrees(v)), 1), to_limit=round(float(np.degrees(min(v - lo, hi - v))), 1))
    return out


def report(res, side):
    m = res['m']
    return dict(side=side, verdict=res['verdict'], reasons=res['reasons'],
                anatomical_deg={k: round(float(m[k]), 1) for k in ('pron', 'flex', 'ulnar', 'elbow', 'hum', 'elev')},
                elbow_raise=round(float(m['raise_']), 2), elbow_below_line_cm=round(m['elbow_below_line'], 1),
                n=[round(float(v), 2) for v in m['n']], t=[round(float(v), 2) for v in m['t']],
                f=[round(float(v), 2) for v in m['f']], wrist=[round(float(v), 1) for v in m['wr']],
                elbow=[round(float(v), 1) for v in m['el']], shoulder=[round(float(v), 1) for v in m['sh']],
                error={k: (None if v is None else round(float(v), 1)) for k, v in res['err'].items()})


# ---- the shared camera (also used by build.py) -----------------------------------------------------------
CAM = dict(center=np.array([-13.0, 130.0, 0.0]), half=57.0, dist=420.0)


def project(pts, size=900, center=None, half=None):
    c = CAM['center'] if center is None else center
    h = CAM['half'] if half is None else half
    d = CAM['dist']
    rel = pts - c
    s = (size / 2) / h * d / (d - rel[:, 2])
    return np.stack([size / 2 + rel[:, 0] * s, size / 2 - rel[:, 1] * s], 1)
