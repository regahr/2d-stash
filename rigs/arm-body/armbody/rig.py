"""MHR loaded once, plus the geometry read back from result joints.
Axes (cm): x = right in the picture, y = up, z = toward the viewer. The person faces +z, their left is +x."""
import os
import numpy as np
import torch
from mhr import MHR

torch.set_num_threads(1)      # tiny matrices: more threads only get in each other's way
ASSETS = os.path.join(os.environ.get('ARM_BODY_HOME') or os.path.expanduser('~/.cache/arm-body'), 'assets')
if not os.path.exists(os.path.join(ASSETS, 'rig.npz')):
    raise SystemExit(f'model files missing in {ASSETS}: run setup.sh (and set ARM_BODY_HOME the same way)')
M = MHR.from_files(folder=ASSETS, device='cpu', lod=1)
CH = M.character_torch
NAMES = CH.parameter_transform.parameter_names
JN = CH.skeleton.joint_names
J = {n: i for i, n in enumerate(JN)}
P = {n: i for i, n in enumerate(NAMES)}
NM = 204
_lim = CH.parameter_limits
LIMITS = {NAMES[int(p)]: (float(a), float(b)) for a, b, p in
          zip(_lim.minmax_min, _lim.minmax_max, _lim.minmax_parameter_index)}
PT = CH.parameter_transform.parameter_transform[:, :NM]
FACES = M.faces.numpy()
SKIN_I = CH.linear_blend_skinning.skin_indices.numpy()
SKIN_W = CH.linear_blend_skinning.skin_weights.numpy()
DOM = SKIN_I[np.arange(len(SKIN_I)), SKIN_W.argmax(1)]


def fk(pm):
    """pm (B,204) numpy -> skeleton state (B,127,8): t, quat xyzw, scale"""
    t = torch.from_numpy(np.asarray(pm, np.float32))
    return CH.skeleton(t @ PT.T).numpy().astype(np.float64)


def mesh(pm):
    with torch.no_grad():
        v, s = M(torch.zeros(1, 45), torch.from_numpy(np.asarray(pm, np.float32))[None], None)
    return v[0].numpy().astype(np.float64), s[0].numpy().astype(np.float64)


def qmat(q):
    q = q / np.linalg.norm(q)
    x, y, z, w = q
    return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
                     [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
                     [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])


def unit(v):
    n = np.linalg.norm(v)
    return v / n if n > 1e-9 else v


def ortho(v, a):
    return unit(v - a * np.dot(v, a))


def ang(a, b):
    return np.degrees(np.arccos(np.clip(np.dot(unit(a), unit(b)), -1, 1)))


def swing(a, b):
    """smallest rotation matrix taking unit a to unit b"""
    v = np.cross(a, b)
    c = float(np.dot(a, b))
    if c < -0.9999:
        o = ortho(np.array([0.0, 0, 1]), a)
        return 2 * np.outer(o, o) - np.eye(3)
    K = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]])
    return np.eye(3) + K + K @ K / (1 + c)


def pre(side):
    return 'r_' if side == 'right' else 'l_'


def hand_frame(S, side):
    """f, n, t from joint positions only. right: t = f x n. left: t = n x f."""
    p = pre(side)
    w = S[J[p + 'wrist'], :3]
    f = unit(S[J[p + 'middle1'], :3] - w)
    t = ortho(S[J[p + 'index1'], :3] - S[J[p + 'pinky1'], :3], f)
    n = np.cross(t, f) if side == 'right' else np.cross(f, t)
    return f, n, t


def _calibrate_hinge():
    """sign of the elbow hinge axis: the way the wrist moves when the elbow bends more"""
    out = {}
    z = np.zeros((2, NM))
    for side in ('right', 'left'):
        p = pre(side)
        z[:] = 0
        z[1, P[p + 'elbow_bend']] = 0.05
        S = fk(z)
        a = unit(S[0, J[p + 'wrist'], :3] - S[0, J[p + 'lowarm'], :3])
        d = S[1, J[p + 'wrist'], :3] - S[0, J[p + 'wrist'], :3]
        h = qmat(S[0, J[p + 'lowarm'], 3:7])[:, 2]
        out[side] = np.sign(np.dot(np.cross(h, a), d))
    return out


HINGE = _calibrate_hinge()


def measure(S, side):
    """anatomical angles, all from the resulting joint positions and the elbow hinge axis (degrees)"""
    p = pre(side)
    sh, el, wr = (S[J[p + k], :3] for k in ('uparm', 'lowarm', 'wrist'))
    u, a = unit(el - sh), unit(wr - el)
    h = HINGE[side] * qmat(S[J[p + 'lowarm'], 3:7])[:, 2]
    d = unit(np.cross(h, a))                         # where the forearm goes if the elbow bends more
    n0 = np.cross(d, a) if side == 'right' else np.cross(a, d)   # palm at neutral forearm: faces the body
    f, n, t = hand_frame(S, side)
    R = swing(f, a)                                  # take the wrist bend out, what is left is forearm turn
    ts, ns = R @ t, R @ n
    pron = np.degrees(np.arctan2(np.dot(ts, n0), np.dot(ts, d)))
    flex = np.degrees(np.arctan2(np.dot(f, ns), np.dot(f, a)))
    uln = np.degrees(np.arctan2(-np.dot(f, ts), np.dot(f, a)))
    elbow = ang(u, a)
    # upper arm turn: swing the upper arm back to hanging, see where the forearm would point
    down = np.array([0.0, -1, 0])
    du = unit(np.cross(h, u))
    fwd = ortho(np.array([0.0, 0, 1]), down)
    med = np.array([1.0 if side == 'right' else -1.0, 0, 0])
    dd = swing(u, down) @ du
    hum = np.degrees(np.arctan2(np.dot(dd, med), np.dot(dd, fwd)))
    elev = ang(u, down)
    # elbow height against the lowest it could hang with the same shoulder and wrist
    axis = unit(wr - sh)
    c = sh + axis * np.dot(el - sh, axis)
    r = np.linalg.norm(el - c)
    lo = c[1] - r * np.sqrt(max(0.0, 1 - axis[1] ** 2))
    raise_ = (el[1] - lo) / np.linalg.norm(el - sh)
    line_y = c[1]
    return dict(pron=pron, flex=flex, ulnar=uln, elbow=elbow, hum=hum, elev=elev, raise_=raise_,
                elbow_below_line=float(line_y - el[1]), f=f, n=n, t=t, a=a, u=u, sh=sh, el=el, wr=wr)


def _torso_profile():
    """torso/head half width and front/back per 4 cm of height, from the rest mesh without the arms"""
    v, _ = mesh(np.zeros(NM))
    body = np.array([not any(k in JN[j] for k in ('arm', 'wrist', 'thumb', 'index', 'middle', 'ring', 'pinky',
                                                  'clavicle')) for j in DOM])
    v = v[body]
    ys = np.arange(60, 176, 4.0)
    prof = []
    for y in ys:
        s = v[np.abs(v[:, 1] - y) < 3]
        prof.append((np.abs(s[:, 0]).max(), s[:, 2].min(), s[:, 2].max()) if len(s) else (1, 0, 0))
    return ys, np.array(prof)


TORSO_Y, TORSO = _torso_profile()


def torso_depth(pts, rad):
    """how far (cm) each point with radius rad sits inside the torso's elliptic tube"""
    y = pts[:, 1]
    hw = np.interp(y, TORSO_Y, TORSO[:, 0]) + rad
    z0 = np.interp(y, TORSO_Y, TORSO[:, 1])
    z1 = np.interp(y, TORSO_Y, TORSO[:, 2])
    cz, hz = (z0 + z1) / 2, (z1 - z0) / 2 + rad
    q = np.sqrt((pts[:, 0] / hw) ** 2 + ((pts[:, 2] - cz) / hz) ** 2)
    return np.where(y < TORSO_Y[-1] + 4, np.maximum(0, 1 - q) * np.minimum(hw, hz), 0)


def skin(S, idx):
    """plain linear blend skinning of the chosen vertices (no pose correctives), for fast contact tests"""
    lbs = CH.linear_blend_skinning
    ib = lbs.inverse_bind_pose.numpy().astype(np.float64)
    rest = CH.mesh.rest_vertices.numpy()[idx].astype(np.float64)
    out = np.zeros((len(idx), 3))
    ji, w = SKIN_I[idx], SKIN_W[idx]
    Rj = np.stack([qmat(S[j, 3:7]) * S[j, 7] for j in range(len(JN))])
    Ri = np.stack([qmat(ib[j, 3:7]) * ib[j, 7] for j in range(len(JN))])
    for k in range(ji.shape[1]):
        j = ji[:, k]
        local = np.einsum('nij,nj->ni', Ri[j], rest) + ib[j, :3]
        out += w[:, k:k + 1] * (np.einsum('nij,nj->ni', Rj[j], local) + S[j, :3])
    return out
