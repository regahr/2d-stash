"""The body in a pose: other arm, fingers, held things, clothes, pictures and export."""
import json
import time
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.optimize import least_squares

from . import rig, solve as pose, render as R
from .rig import J, P, NM, unit, pre

SKIN, SHIRT, TROUSERS = (222, 172, 140), (104, 146, 132), (78, 88, 108)
GREEN, WOOD, METAL, PAPER, DARK = (72, 140, 76), (170, 120, 72), (175, 182, 190), (248, 246, 236), (52, 52, 60)
UP = np.array([0.0, 1, 0])

# wrist target (cm), palm n, finger f, what the hand holds, what the hand is doing. Sample holds: no scoring here.
HOLDS = {
    'flowers': dict(side='right', wrist=(-4, 122, 22), n=(0, 0, -1), f=(1, .15, 0), kind='stems', use='tool'),
    'spoon':   dict(side='left', wrist=(12, 114, 26), n=(0, 0, -1), f=(-1, -.05, 0), kind='spoon', use='tool'),
    'note':    dict(side='right', wrist=(-20, 146, 29), n=(.55, 0, -.84), f=(.15, 1, 0), kind='paper', use='paper'),
    'glasses': dict(side='right', wrist=(-6, 120, 24), n=(0, .42, -.91), f=(1, .25, 0), kind='glasses', use='tool'),
    'hang':    dict(side='left', wrist=(25, 91, 3), n=(-1, 0, 0), f=(0, -1, .05), kind='loose', use='free'),
    'serves':  dict(side='right', wrist=(-41, 131, 15), n=None, f=(-1, 0, .15), kind='fork', use='tool'),
}

_rest = {}


def rest_arm(side):
    """the other arm hangs, solved by the same solver"""
    if side not in _rest:
        sx = 1 if side == 'left' else -1
        r = pose.solve_arm(side, (25 * sx, 91, 3), n=(-sx, 0, 0), f=(0, -1, .05), starts=16)
        _rest[side] = (r['arm'].idx, r['x'])
    return _rest[side]


def fingers_each(pm, side, table):
    for fg, a in zip(pose.FINGERS, table):
        pose.set_finger(pm, side, fg, a)


def relaxed_thumb(pm, side, flex=(8, 10, 12)):
    for name, a in zip(('thumb1_rz', 'thumb2_rz', 'thumb3_rz'), flex):
        pose.set_joint(pm, pre(side) + name, a)


def base_pose(side, x, arm):
    pm = np.zeros(NM)
    pm[arm.idx] = x
    other = 'left' if side == 'right' else 'right'
    idx, ox = rest_arm(other)
    pm[idx] = ox
    fingers_each(pm, other, pose.PRESETS['loose']['each'])
    relaxed_thumb(pm, other)
    return pm


class Hand:
    """positions of the solved hand, read from the joints"""

    def __init__(self, pm, side):
        S = rig.fk(pm[None])[0]
        p = pre(side)
        g = lambda k: S[J[p + k], :3].copy()
        self.S, self.g = S, g
        self.f, self.n, self.t = rig.hand_frame(S, side)
        self.w = g('wrist')
        self.knuckles = (g('index1') + g('middle1') + g('ring1') + g('pinky1')) / 4
        self.axis = unit(g('index1') - g('pinky1'))


def grip_point(pm, side, r, along=0.78, axis=None):
    """centre of a held cylinder: across the far palm, pushed out until the palm skin does not cut it"""
    h = Hand(pm, side)
    axis = h.axis if axis is None else unit(axis)
    c = h.w + (h.knuckles - h.w) * along + h.n * (r + 1.0)
    palm = pose.verts_of(side, ['wrist'] + (['thumb1'] if r > 2 else []))
    v = rig.skin(h.S, palm)
    for _ in range(40):
        d = pose.prop_dist([dict(kind='cyl', a=c - axis * 8, b=c + axis * 8, r=r)], v)
        if d.min() > -0.2:
            break
        c = c + h.n * 0.15
    return c, axis, h


def cyl(a, b, r, col):
    return dict(prim=dict(kind='cyl', a=a, b=b, r=r), mesh=R.tube([a, b], r) + (col,))


def mesh_only(vf, col):
    return dict(prim=None, mesh=vf + (col,))


def make_props(pm, side, kind):
    """shape the fingers and build the things in the hand, all placed from the solved hand frame"""
    info, things, glass = {}, [], []
    h = Hand(pm, side)
    if kind == 'table':                      # the resting hand of the lift, on a table edge just under it
        fingers_each(pm, side, ((0, 3, 2), (0, 3, 2), (2, 4, 3), (3, 5, 3)))
        relaxed_thumb(pm, side, (0, 0, 0))
        target = h.g('index1') + h.t * 4.5 + h.f * 1.0      # beside the first finger, on the thumb's own side
        target[1] = h.w[1] - 2.0
        pose.solve_thumb(pm, side, target)
        skin_v = pose.verts_of(side, ['wrist'] + [f'{fg}{k}' for fg in pose.FINGERS for k in (1, 2, 3)]
                               + ['thumb1', 'thumb2', 'thumb3', 'thumb_null'])
        top = float(rig.mesh(pm)[0][skin_v, 1].min())
        edge = table_obj(top, x=(h.w[0] - 17, h.w[0] + 23), z=(max(15.0, h.w[2] - 9), max(15.0, h.w[2] - 9) + 26))
        return [dict(prim=None, mesh=edge)], glass, dict(curl=kind, table_y=top)
    if kind in ('loose', 'flat'):
        fingers_each(pm, side, pose.PRESETS[kind]['each'])
        relaxed_thumb(pm, side)
        return things, glass, dict(curl=kind)
    if kind in ('stems', 'spoon', 'fork', 'glass', 'stick'):
        r = dict(stems=1.25, spoon=1.0, fork=0.95, glass=3.2, stick=1.1)[kind]
        axis = unit(h.axis + h.f * 0.65) if kind == 'fork' else None
        c, a, h = grip_point(pm, side, r, 0.80 if kind != 'glass' else 0.72, axis)
        lo, hi = dict(stems=(9, 9), spoon=(9, 8), fork=(6, 10), glass=(5.5, 6.5), stick=(9, 9))[kind]
        grip = dict(kind='cyl', a=c - a * lo, b=c + a * hi, r=r)
        preset = 'glass' if kind == 'glass' else 'fist'
        info['fingers'] = pose.close_fingers(pm, side, preset, [dict(grip, r=r + 0.2)])
        h = Hand(pm, side)
        g = h.g
        if kind == 'glass':
            out = unit(h.n * 0.85 - h.f * 0.5)
            on_axis = c + a * np.dot(g('thumb1') - c, a)
            target = on_axis + unit(rig.ortho(out, a)) * (r + 0.8) + a * 1.0
        elif kind in ('stems', 'spoon', 'stick'):       # thumb tip comes over the top of the first finger
            target = (g('index1') + g('index2')) / 2 + a * 2.3 + h.n * 0.8
        else:                                   # fork: the thumb lies along the top of the handle
            on_axis = c + a * (np.dot(g('thumb2') - c, a) + 1.2)
            target = on_axis + unit(rig.ortho(h.t + h.n * 1.2, a)) * (r + 0.05)
        info['thumb_miss_cm'] = round(pose.solve_thumb(pm, side, target, [dict(grip, r=r if kind == 'fork' else r + 0.2)]), 1)
        if kind == 'stems':
            u = unit(rig.ortho(h.n, a))
            v = np.cross(a, u)
            cols = [(226, 92, 124), (240, 190, 60), (236, 236, 240), (200, 90, 190), (232, 130, 70)]
            for k, (du, dv, ln) in enumerate(((0, 0, 17), (.75, .2, 14), (-.7, .35, 15), (.15, -.8, 13), (-.3, -.5, 16))):
                off = u * du + v * dv
                top = c + off + a * ln + (off * 2.2)
                things.append(mesh_only(R.tube([c + off - a * 9, c + off + a * 7, top], 0.38), GREEN))
                things.append(mesh_only(R.ellipsoid(top, np.eye(3), np.array([2.3, 2.3, 2.3])), cols[k]))
            things.append(dict(prim=grip, mesh=(np.zeros((0, 3)), np.zeros((0, 3), int), GREEN)))
        elif kind == 'stick':
            things.append(cyl(c - a * lo, c + a * hi, r, WOOD))
        elif kind == 'spoon':
            things.append(cyl(c - a * 9, c + a * 8, r, WOOD))
            bowl = c - a * 11.5
            things.append(mesh_only(R.ellipsoid(bowl, np.eye(3), np.array([2.4, 3.0, 1.4])), WOOD))
            py = bowl[1] - 3
            things.append(mesh_only(R.tube([(c[0], py - 8, c[2]), (c[0], py + 1, c[2])], 10, sides=40), METAL))
        elif kind == 'fork':
            things.append(cyl(c - a * 6, c + a * 8, r, METAL))
            u = unit(rig.ortho(h.n, a))
            v = np.cross(a, u)
            head = c + a * 9.5
            for off in (-1.2, 0, 1.2):
                things.append(mesh_only(R.tube([c + a * 8, head + v * off, head + v * off + a * 4.5], 0.3), METAL))
            meat = head + a * 5.5
            B = np.stack([u, v, a], 1)
            things.append(mesh_only(R.ellipsoid(meat, B, np.array([2.8, 2.8, 3.8])), (176, 102, 48)))
            things.append(mesh_only(R.tube([meat + a * 3, meat + a * 8], 0.75), (238, 228, 205)))
            for k in (-0.6, 0.6):
                things.append(mesh_only(R.ellipsoid(meat + a * 8.3 + v * k, B, np.array([.8, .8, .8])), (238, 228, 205)))
        else:
            base, top = c - a * lo, c + a * hi
            glass.append(R.tube([base, top], r, sides=36, cap=False) + ((150, 200, 225),))
            things.append(mesh_only(R.tube([base, base + a * 0.6], r, sides=36), (150, 200, 225)))
            things.append(mesh_only(R.tube([base + a * 0.6, base + a * 7.5], r - 0.35, sides=36), (226, 150, 60)))
            rim = [top + rig.swing(UP, a) @ np.array([r * np.cos(q), 0, r * np.sin(q)])
                   for q in np.linspace(0, 2 * np.pi, 40, endpoint=False)]
            things.append(mesh_only(R.tube(rim, 0.22, closed=True), (110, 160, 190)))
            info['glass'] = dict(c=c, a=a, r=r, lo=lo, hi=hi)
        info['grip_prim'] = grip
        return things, glass, info
    # pinch: paper or the side arm of glasses between thumb tip and first finger
    spec = pose.PRESETS['pinch']
    fingers_each(pm, side, (spec['index'],) + (((70, 85, 50), (75, 88, 55), (80, 90, 55)) if kind == 'glasses' else spec['others']))
    h = Hand(pm, side)
    g = h.g
    pad = (g('index3') + g('index_null')) / 2
    toward = unit(g('thumb1') - pad)
    if kind == 'glasses':                   # thumb on top of the side arm, first finger under it: both show
        toward = unit(UP * 0.9 + toward * 0.3)
    if kind == 'paper':                     # the sheet faces the reader, so the pinch closes along that line
        face = rig.fk(pm[None])[0]
        face = (face[J['r_eye'], :3] + face[J['l_eye'], :3]) / 2
        N_ = unit(face - pad)
        toward = N_ * (1 if np.dot(N_, toward) >= 0 else -1)
    target = pad + toward * 1.4
    info['thumb_miss_cm'] = round(pose.solve_thumb(pm, side, target), 1)
    h = Hand(pm, side)
    g = h.g
    tip = (g('thumb3') + 2 * g('thumb_null')) / 3
    pad = (g('index3') + 2 * g('index_null')) / 3
    mid = (tip + pad) / 2
    info['pinch_gap_cm'] = round(float(np.linalg.norm(tip - pad)), 1)
    squeeze = unit(pad - tip)
    if kind == 'paper':
        e1 = rig.ortho(UP * 0.8 + h.f * 0.2, squeeze)
        e2 = np.cross(squeeze, e1)
        e2 = e2 if e2[0] > 0 else -e2
        B = np.stack([e1, e2, squeeze], 1)
        c = mid + e1 * 4.5 + e2 * 3.0
        things.append(dict(prim=dict(kind='box', c=c, R=B, h=np.array([6.5, 5, .08])), mesh=R.box(c, B, [6.5, 5, .08]) + (PAPER,)))
        for k in range(5):
            for s in (-1, 1):
                q = c + e1 * (4 - k * 1.9) + squeeze * 0.12 * s
                things.append(mesh_only(R.box(q, B, [.18, 3.6, .02]), (120, 120, 130)))
    elif kind == 'pinch':
        e1 = rig.ortho(h.f, squeeze)
        B = np.stack([e1, np.cross(squeeze, e1), squeeze], 1)
        c = mid + e1 * 1.2
        things.append(dict(prim=dict(kind='box', c=c, R=B, h=np.array([2.2, 1.8, .12])), mesh=R.box(c, B, [2.2, 1.8, .12]) + (PAPER,)))
    else:
        out = unit(rig.ortho(h.f, UP))  # the side arm runs on past the fingertips
        hinge = mid + out * 9
        things.append(cyl(mid - out * 4, hinge, 0.22, DARK))
        things.append(mesh_only(R.tube([mid - out * 4, mid - out * 6 - UP * 2], 0.25), DARK))
        across = unit(np.cross(UP, out))
        across = across if across[2] > 0 else -across
        look = unit(across * 0.55 + out * 0.45)
        for k in (0, 1):
            cc = hinge + look * (3.6 + k * 7.6) - UP * 1.4
            ring = [cc + look * 3.1 * np.cos(q) + UP * 2.2 * np.sin(q) for q in np.linspace(0, 2 * np.pi, 36, endpoint=False)]
            things.append(mesh_only(R.tube(ring, 0.28, closed=True), DARK))
            glass.append(R.ellipsoid(cc, np.stack([look, UP, np.cross(look, UP)], 1), np.array([3.0, 2.1, .05])) + ((170, 200, 215),))
        things.append(mesh_only(R.tube([hinge, hinge + look * 0.6], 0.25), DARK))
        things.append(mesh_only(R.tube([hinge + look * 6.7, hinge + look * 8.1], 0.25), DARK))
    return things, glass, info


def aim_head(pm, point):
    """turn head and neck (inside MHR neck limits) toward a point"""
    names = ['neck_twist', 'neck_lean', 'neck_bend']
    idx = [P[n] for n in names]
    lo = np.array([rig.LIMITS[n][0] for n in names])
    hi = np.array([rig.LIMITS[n][1] for n in names])
    S0 = rig.fk(np.zeros((1, NM)))[0]
    local = rig.qmat(S0[J['c_head'], 3:7]).T @ np.array([0, 0, 1.0])

    def fun(x):
        q = pm.copy()
        q[idx] = x
        S = rig.fk(q[None])[0]
        eye = (S[J['r_eye'], :3] + S[J['l_eye'], :3]) / 2
        fwd = rig.qmat(S[J['c_head'], 3:7]) @ local
        return np.r_[fwd - unit(point - eye), x * 0.25]

    pm[idx] = least_squares(fun, np.zeros(3), bounds=(lo - 1e-6, hi + 1e-6)).x


def _cut(verts_n, faces, value):
    """split triangles along value == 0. Returns the new points as (i, j, w) and the faces on each side"""
    new, plus, minus, seen = [], [], [], {}
    for f in faces:
        up = value[f] >= 0
        if up.all() or not up.any():
            (plus if up[0] else minus).append(tuple(f))
            continue
        k = int(np.argmax(up)) if up.sum() == 1 else int(np.argmin(up))      # the corner alone on its side
        a, b, c = f[k], f[(k + 1) % 3], f[(k + 2) % 3]
        ids = []
        for o in (b, c):
            key = (a, o)
            if key not in seen:
                seen[key] = verts_n + len(new)
                new.append((a, o, value[a] / (value[a] - value[o])))
            ids.append(seen[key])
        ab, ac = ids
        (plus if up[k] else minus).append((a, ab, ac))
        (minus if up[k] else plus).extend([(ab, b, c), (ab, c, ac)])
    i, j, w = (np.array(q) for q in zip(*new))
    return (i, j, w[:, None]), np.array(plus), np.array(minus)


def _grow(v, cut):
    i, j, w = cut
    return np.vstack([v, v[i] * (1 - w) + v[j] * w])


def _clothes():
    """plain trousers and T-shirt, decided once on the rest body"""
    v, S = rig.mesh(np.zeros(NM))
    names = np.array(rig.JN)[rig.DOM]
    arm = np.array([any(k in n for k in ('lowarm', 'wrist', 'thumb', 'index', 'middle', 'ring', 'pinky')) for n in names])
    upper = np.array(['uparm' in n for n in names])
    low = np.where(arm | upper, -50.0, 102.0 - v[:, 1])                   # > 0 trousers
    cut1, trousers, rest = _cut(len(v), rig.FACES, low)
    v1 = _grow(v, cut1)
    shirt = np.maximum(148.0 - v1[:, 1], (np.abs(v1[:, 0]) - 7.5) * 2)    # neckline
    head = np.array([any(k in n for k in ('head', 'jaw', 'eye', 'teeth', 'tongue')) for n in names])
    shirt[:len(v)][arm | head] = -50.0
    for side, p in (('right', 'r_'), ('left', 'l_')):                     # short sleeve: 55% of the upper arm
        a, b = S[J[p + 'uparm'], :3], S[J[p + 'lowarm'], :3]
        t = (v - a) @ (b - a) / ((b - a) @ (b - a))
        mine = upper & (v[:, 0] * (b[0]) > 0)
        shirt[:len(v)][mine] = (0.55 - t[mine]) * 25
    cut2, shirt_f, skin_f = _cut(len(v1), rest, shirt)
    return (cut1, cut2), [(skin_f, SKIN), (shirt_f, SHIRT), (trousers, TROUSERS)]


CUTS, PARTS = _clothes()


def scene(pm, things):
    v, S = rig.mesh(pm)
    vv = _grow(_grow(v, CUTS[0]), CUTS[1])
    objs = [(vv, faces, col) for faces, col in PARTS] + [t['mesh'] for t in things]
    return v, S, objs


def table_obj(y, x=(-55, 25), z=(19, 44)):
    c = np.array([(x[0] + x[1]) / 2, y - 1.2, (z[0] + z[1]) / 2])
    h = [(x[1] - x[0]) / 2, 1.2, (z[1] - z[0]) / 2]
    return R.box(c, np.eye(3), h) + ((150, 112, 82),)


def penetration(v, things, side):
    """deepest the hand skin sits inside a prop (cm)"""
    hand = pose.verts_of(side, ['wrist'] + [f'{fg}{k}' for fg in pose.FINGERS for k in (1, 2, 3)]
                         + [fg + '_null' for fg in pose.FINGERS] + ['thumb1', 'thumb2', 'thumb3', 'thumb_null'])
    prims = [t['prim'] for t in things if t['prim']]
    if not prims:
        return 0.0, 0
    d = pose.prop_dist(prims, v[hand])
    return round(float(max(0, -d.min())), 2), int((d < -0.3).sum())


def build(name, spec, other_arm=True):
    t0 = time.time()
    side = spec['side']
    res = pose.solve_checked(side, spec['wrist'], spec['n'], spec['f'], spec.get('use', 'free'), spec.get('why'),
                             spec.get('elbow_up', False))
    t_arm = time.time() - t0
    pm = base_pose(side, res['x'], res['arm'])
    things, glass, info = make_props(pm, side, spec['kind'])
    if spec['kind'] == 'paper':
        aim_head(pm, Hand(pm, side).knuckles + np.array([3.0, 4, 0]))
    rep = pose.report(res, side)
    rep['cost'] = round(res['cost'], 2)
    rep['limit_distance_deg'] = pose.joint_limit_distance(pm, side)
    v, S, objs = scene(pm, things)
    rep['prop_penetration_cm'], rep['verts_deeper_3mm'] = penetration(v, things, side)
    rep.update({k: info[k] for k in ('fingers', 'thumb_miss_cm', 'pinch_gap_cm') if k in info})
    rep['seconds_solve'] = round(t_arm, 1)
    rep['seconds_total'] = round(time.time() - t0, 1)
    return dict(res=res, name=name, side=side, pm=pm, things=things, glass=glass, v=v, S=S, objs=objs, rep=rep, info=info)


def closeup_view(b):
    h = Hand(b['pm'], b['side'])
    return (h.w + h.knuckles) / 2 + h.f * 1.0, 13.0


def pictures(b, size=900):
    cam = pose.CAM
    whole = R.shaded(b['objs'], size, cam['center'], cam['half'], cam['dist'], b['glass'])
    c, half = closeup_view(b)
    close = R.shaded(b['objs'], size, c, half, cam['dist'], b['glass'])
    return whole, close


def keypoints(b, size):
    S, v = b['S'], b['v']
    g = lambda k: S[J[k], :3]
    eye_y = g('r_eye')[1]
    eye_z = g('r_eye')[2]
    mid = v[(np.abs(v[:, 0] - g('c_head')[0]) < 2.0) & (v[:, 1] < eye_y - 1) & (v[:, 1] > eye_y - 6) & (v[:, 2] > eye_z - 4)]
    nose = mid[((mid - g('c_head')) @ unit((g('r_eye') + g('l_eye')) / 2 - g('c_head'))).argmax()]
    ear = v[(np.abs(v[:, 1] - (eye_y - 1.5)) < 2) & (v[:, 2] < eye_z - 6) & (v[:, 2] > eye_z - 13) & (np.abs(v[:, 0]) < 12)]
    body = [nose, (g('r_uparm') + g('l_uparm')) / 2,
            g('r_uparm'), g('r_lowarm'), g('r_wrist'), g('l_uparm'), g('l_lowarm'), g('l_wrist'),
            g('r_upleg'), g('r_lowleg'), g('r_foot'), g('l_upleg'), g('l_lowleg'), g('l_foot'),
            g('r_eye'), g('l_eye'), ear[ear[:, 0].argmin()], ear[ear[:, 0].argmax()]]
    hands = {}
    for side, p in (('right', 'r_'), ('left', 'l_')):
        order = ['wrist', 'thumb1', 'thumb2', 'thumb3', 'thumb_null']
        for fg in pose.FINGERS:
            order += [f'{fg}1', f'{fg}2', f'{fg}3', f'{fg}_null']
        hands[side] = [g(p + k) for k in order]
    px = lambda pts: [[round(float(a), 1) for a in q] for q in pose.project(np.array(pts), size)]
    cm = lambda pts: [[round(float(a), 2) for a in q] for q in pts]
    return dict(w=size, h=size, body=px(body), right_hand=px(hands['right']), left_hand=px(hands['left']),
                body_cm=cm(body), right_hand_cm=cm(hands['right']), left_hand_cm=cm(hands['left']),
                order="OpenPose body-18; hands 21 points in OpenPose hand order; right/left are the person's",
                camera=dict(center_cm=pose.CAM['center'].tolist(), half_width_cm=pose.CAM['half'],
                            distance_cm=pose.CAM['dist'], looks='-z', up='y'))


def export(b, name, folder):
    cam = pose.CAM
    allobjs = b['objs'] + b['glass']
    d, n, near, far = R.depth_normal(allobjs, 1024, cam['center'], cam['half'], cam['dist'])
    d.save(f'{folder}/{name}-depth.png')
    n.save(f'{folder}/{name}-normal.png')
    R.shaded(b['objs'], 1024, cam['center'], cam['half'], cam['dist'], b['glass']).save(f'{folder}/{name}-shaded.png')
    k = keypoints(b, 1024)
    k['depth_cm_near_far'] = [round(near, 1), round(far, 1)]
    k['verdict'] = b['rep']['verdict']
    json.dump(k, open(f'{folder}/{name}-joints.json', 'w'))


def font(sz):
    return ImageFont.truetype('/System/Library/Fonts/Helvetica.ttc', sz)


def label(img, text, sz=30):
    d = ImageDraw.Draw(img)
    w = d.textlength(text, font=font(sz))
    d.rectangle([0, 0, w + 24, sz + 18], fill=(30, 30, 36))
    d.text((12, 8), text, font=font(sz), fill=(255, 255, 255))
    return img


def sheet(cells, path, cell=600):
    """cells: list of (title, whole, close, note)"""
    W = Image.new('RGB', (cell * len(cells), cell * 2), 'white')
    for i, (title, whole, close, note) in enumerate(cells):
        W.paste(label(whole.resize((cell, cell), Image.LANCZOS), title), (i * cell, 0))
        W.paste(label(close.resize((cell, cell), Image.LANCZOS), note, 24), (i * cell, cell))
        ImageDraw.Draw(W).line([(i * cell, 0), (i * cell, cell * 2)], fill=(90, 90, 90), width=3)
    W.save(path)


