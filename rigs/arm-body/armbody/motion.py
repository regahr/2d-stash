"""From one hold to another (and the table-glass lift), and the check of any per-frame joint list."""
import os
import shutil
import subprocess

import numpy as np
from scipy.spatial.transform import Rotation, Slerp

from . import rig, solve, body, render as R
from .rig import J, P, NM, unit, pre

UP = np.array([0.0, 1, 0])
FPS = 24
JUMP_DEG = 12.0        # anatomical angle change in one frame that reads as a jump (MY CHOICE)
JUMP_REACH = 0.22      # elbow or wrist travel in one frame, in upper arms (MY CHOICE)


def ease(t):
    t = np.clip(t, 0, 1)
    return t * t * t * (10 - 15 * t + 6 * t * t)


def frame_quat(f, n):
    return Rotation.from_matrix(np.stack([f, n, np.cross(f, n)], 1))


def finger_ids(side):
    return [i for i, n in enumerate(rig.NAMES[:NM]) if n.startswith(pre(side)) and
            any(k in n for k in ('thumb', 'index', 'middle', 'ring', 'pinky'))]


def joints_of(S, side):
    """shoulder, elbow, wrist and the 21 hand points, 3D cm and 1024 px"""
    p = pre(side)
    order = ['wrist', 'thumb1', 'thumb2', 'thumb3', 'thumb_null']
    for fg in solve.FINGERS:
        order += [f'{fg}1', f'{fg}2', f'{fg}3', f'{fg}_null']
    pts = dict(shoulder=S[J[p + 'uparm'], :3], elbow=S[J[p + 'lowarm'], :3], wrist=S[J[p + 'wrist'], :3],
               hand=S[[J[p + k] for k in order], :3])
    cm = {k: np.round(v, 2).tolist() for k, v in pts.items()}
    px = {k: np.round(solve.project(np.atleast_2d(v), 1024), 1).reshape(np.shape(v)[:-1] + (2,)).tolist() for k, v in pts.items()}
    return cm, px


def check_frames(frames, side, upper=None, fore=None):
    """Any per-frame list, ours or a film's. Each frame: shoulder, elbow, wrist as 3D cm (y up) or picture pixels
    (y down); optional f (3D vector, or screen angle in pixels) and n (3D). Returns a list of problems in plain words."""
    three = len(frames[0]['shoulder']) == 3
    S, E, W = (np.array([f[k] for f in frames], float) for k in ('shoulder', 'elbow', 'wrist'))
    u, a = E - S, W - E
    upper = upper or float(np.median(np.linalg.norm(u, axis=1)))
    fore = fore or upper * solve.FORE_RATIO
    out = []
    for name, pts in (('elbow', E), ('wrist', W)):
        step = np.linalg.norm(np.diff(pts, axis=0), axis=1) / upper
        for i in np.where(step > JUMP_REACH)[0]:
            out.append(f'frame {i + 2}: {name} jumps ({step[i]:.2f} upper arms in one frame)')
    for i in np.where(np.linalg.norm(a, axis=1) > fore * 1.15)[0]:
        out.append(f'frame {i + 1}: forearm drawn longer than the arm has')
    if three and 'f' in frames[0] and 'n' in frames[0]:
        from .flat import angles
        before = None
        for i, fr in enumerate(frames):
            m = angles(side, S[i], E[i], W[i], unit(np.array(fr['f'], float)), unit(np.array(fr['n'], float)))
            for k, (lo, hi) in solve.HARD.items():
                if solve.over(m[k], lo, hi) > 3:
                    out.append(f'frame {i + 1}: {dict(pron="forearm turn", flex="wrist bend", ulnar="wrist side", elbow="elbow")[k]} '
                               f'{m[k]:.0f} is past the limit {lo}..{hi}')
            if before is not None:
                for k in ('pron', 'flex', 'ulnar'):
                    if m['elbow'] > 20 and abs((m[k] - before[k] + 180) % 360 - 180) > JUMP_DEG:
                        out.append(f'frame {i + 1}: {k} jumps {abs(m[k] - before[k]):.0f} degrees')
            before = m
    elif 'f' in frames[0] and not three:
        for i, fr in enumerate(frames):
            fa = np.degrees(np.arctan2(a[i, 0], -a[i, 1]))
            bend = abs((fr['f'] - fa + 180) % 360 - 180)
            if bend > 80:
                out.append(f'frame {i + 1}: hand is {bend:.0f} degrees off the forearm, more than a wrist bends')
    # elbow changing side: the bend turns the other way while clearly bent
    line = W - S
    line = line / np.linalg.norm(line, axis=1)[:, None]
    off = u - line * (u * line).sum(1)[:, None]
    big = np.linalg.norm(off, axis=1) / upper
    last = None
    for i in range(len(frames)):
        if big[i] < 0.12:          # nearly straight: passing through straight is how an elbow may change side
            if big[i] < 0.06:
                last = None
            continue
        v = off[i] / np.linalg.norm(off[i])
        if last is not None and np.dot(v, last[1]) < 0 and i - last[0] < 4:
            out.append(f'frame {i + 1}: elbow flips to the other side')
        last = (i, v)
    return out


def move(a, b, N=36):
    """a, b: dict(side, wrist, n or None, f or None, curl preset). Same side. Returns frames and pictures' poses"""
    side = a['side']
    assert b['side'] == side, 'a move is one arm'
    ends = []
    for h in (a, b):
        r = solve.solve_arm(side, h['wrist'], h.get('n'), h.get('f'))
        pm = body.base_pose(side, r['x'], r['arm'])
        body.make_props(pm, side, h.get('kind', h.get('curl', 'loose')) if h.get('kind', h.get('curl')) in ('loose', 'flat', 'table') else h.get('kind', 'stick'))
        ends.append((r, pm))
    arm = ends[0][0]['arm']
    m0, m1 = ends[0][0]['m'], ends[1][0]['m']
    slerp = Slerp([0, 1], Rotation.concatenate([frame_quat(m0['f'], unit(m0['n'])), frame_quat(m1['f'], unit(m1['n']))]))
    ids = finger_ids(side)
    x = ends[0][0]['x']
    poses = []
    for i in range(N):
        t = ease(i / (N - 1))
        M = slerp([t])[0].as_matrix()
        goal = dict(wrist=m0['wr'] * (1 - t) + m1['wr'] * t, f=M[:, 0], n=M[:, 1])
        x, _ = solve.optimise(arm, goal, x, True, prev=x)
        pm = body.base_pose(side, x, arm)
        pm[ids] = ends[0][1][ids] * (1 - t) + ends[1][1][ids] * t
        poses.append(pm)
    return poses


def records(poses, side):
    out = []
    for i, pm in enumerate(poses):
        S = rig.fk(pm[None])[0]
        cm, px = joints_of(S, side)
        f, n, _ = rig.hand_frame(S, side)
        out.append(dict(frame=i + 1, f=np.round(f, 3).tolist(), n=np.round(n, 3).tolist(), **cm, px=px))
    return out


def video(images, folder, name):
    tmp = os.path.join(folder, name + '-frames')
    shutil.rmtree(tmp, ignore_errors=True)
    os.makedirs(tmp)
    for i, im in enumerate(images):
        body.label(im, f'frame {i + 1}', 22).save(f'{tmp}/{i:03d}.png')
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', str(FPS), '-i', f'{tmp}/%03d.png', '-vf',
                    'tpad=stop_mode=clone:stop_duration=0.6', '-pix_fmt', 'yuv420p', f'{folder}/{name}.mp4'], check=True)
    from PIL import Image
    pick = np.linspace(0, len(images) - 1, 8).round().astype(int)
    strip = Image.new('RGB', (600 * 4, 600 * 2), 'white')
    for k, i in enumerate(pick):
        strip.paste(images[i], ((k % 4) * 600, (k // 4) * 600))
    strip.save(f'{folder}/{name}-strip.png')
    shutil.rmtree(tmp)


# ---- the lift: hand rests on the table, takes a glass, raises it -------------------------------------------
def lift(N=48):
    side = 'right'
    f_table, n_table = unit(np.array([0.6, 0, 1.0])), np.array([0, -1.0, 0])      # seen at a slant, so it reads flat
    f_side = unit(np.array([.25, 0, 1.0]))
    n_side = unit(np.cross(UP, -f_side))
    n_side = n_side if n_side[0] > 0 else -n_side
    w_grab = np.array([-17, 112.0, 26])
    arm = solve.Arm(side)
    # the grasp first. The knuckle line is not square to the fingers, so the hand is tipped by that angle until the
    # glass it holds stands upright; glass and table are then put where the hand is
    for turn in range(2):
        g = solve.solve_arm(side, w_grab, n_side, f_side)
        closed = body.base_pose(side, g['x'], arm)
        _, _, info = body.make_props(closed, side, 'glass')
        gl = info['glass']
        if turn == 0:
            fix = rig.swing(unit(gl['a']), UP)
            f_side, n_side = unit(fix @ f_side), unit(fix @ n_side)
    base0 = gl['c'] - gl['a'] * gl['lo']
    table_y = float(base0[1])
    w_up = w_grab + np.array([4.0, 22, -1])
    ids = finger_ids(side)
    flat_hand = np.zeros(NM)
    body.fingers_each(flat_hand, side, ((0, 3, 2), (0, 3, 2), (2, 4, 3), (3, 5, 3)))
    body.relaxed_thumb(flat_hand, side, (0, 0, 0))
    hand_all = solve.verts_of(side, ['wrist'] + [f'{fg}{k}' for fg in solve.FINGERS for k in (1, 2, 3)]
                              + ['thumb1', 'thumb2', 'thumb3', 'thumb_null'])
    w0 = np.array([-28, table_y + 3.0, 24])
    for _ in range(4):
        x0 = solve.solve_arm(side, w0, n_table, f_table)['x']
        pm0 = body.base_pose(side, x0, arm)
        pm0[ids] = flat_hand[ids]
        S0 = rig.fk(pm0[None])[0]
        tgt = body.Hand(pm0, side).g('index1') + body.Hand(pm0, side).t * 4.5 + body.Hand(pm0, side).f * 1.0
        tgt[1] = table_y + 1.0
        solve.solve_thumb(pm0, side, tgt)
        flat_hand[ids] = pm0[ids]
        under = table_y - rig.mesh(pm0)[0][hand_all, 1].min()
        if abs(under) < 0.3:
            break
        w0 = w0 + [0, under, 0]
    # open hand on the way in: fingers nearly straight, thumb held clear of the glass
    opened = closed.copy()
    for fg in solve.FINGERS:
        solve.set_finger(opened, side, fg, (6, 16, 10))
    tip = rig.fk(opened[None])[0][J['r_thumb_null'], :3]
    axis, c = unit(gl['a']), gl['c']
    out = unit(rig.ortho(tip - c, axis))
    solve.solve_thumb(opened, side, c + axis * np.dot(tip - c, axis) + out * (gl['r'] + 3.0),
                      [dict(kind='cyl', a=c - axis * 8, b=c + axis * 8, r=gl['r'] + 1.5)])

    key = dict(rest=4, reach=24, close=35, up=N - 1)
    q_table, q_side = frame_quat(f_table, n_table), frame_quat(f_side, n_side)
    slerp = Slerp([0, 1], Rotation.concatenate([q_table, q_side]))
    pre_grab = w_grab - n_side * 7.0 - f_side * 1.0 + np.array([0, 1.0, 0])   # come from the side, not through the glass
    frames, x, R_grab = [], x0, None
    for i in range(N):
        fing = flat_hand.copy()
        if i <= key['rest']:
            w, rot = w0, q_table
        elif i <= key['reach']:
            a = ease((i - key['rest']) / (key['reach'] - key['rest']))
            w = (1 - a) ** 2 * w0 + 2 * a * (1 - a) * (pre_grab + [-4, 6, 0]) + a * a * pre_grab
            rot = slerp([a])[0]
            fing[ids] = flat_hand[ids] * (1 - a) + opened[ids] * a
        elif i <= key['close']:
            a = ease((i - key['reach']) / (key['close'] - key['reach']))
            w, rot = pre_grab * (1 - a) + w_grab * a, q_side
            fing[ids] = opened[ids] * (1 - a) + closed[ids] * a
        else:
            a = ease((i - key['close']) / (key['up'] - key['close']))
            w, rot = w_grab * (1 - a) + w_up * a, q_side
            fing[ids] = closed[ids]
        M = rot.as_matrix()
        if i > key['close']:                       # once held, keep the hand turned exactly as it took the glass
            M = R_grab
        goal = dict(wrist=np.array(w, float), f=M[:, 0], n=M[:, 1])
        x, _ = solve.optimise(arm, goal, x, True, prev=x)
        pm = body.base_pose(side, x, arm)
        pm[ids] = fing[ids]
        h = body.Hand(pm, side)
        if i < key['close']:
            base, up_axis = base0.copy(), UP.copy()
        else:
            now = np.stack([h.f, h.n, np.cross(h.f, h.n)], 1)
            if R_grab is None:
                R_grab, off, local = now, now.T @ (base0 - h.w), now.T @ UP
            base, up_axis = h.w + now @ off, now @ local
        frames.append(dict(pm=pm, base=base, a=up_axis))
    return dict(frames=frames, r=gl['r'], H=gl['lo'] + gl['hi'], table_y=table_y, grab=key['close'])


def lift_report(L, picture=True):
    r, H, table_y = L['r'], L['H'], L['table_y']
    cam = solve.CAM
    hand_v = solve.verts_of('right', ['wrist'] + [f'{fg}{k}' for fg in solve.FINGERS for k in (1, 2, 3)]
                            + ['thumb1', 'thumb2', 'thumb3', 'thumb_null'])
    images, hist = [], []
    for fr in L['frames']:
        base, a = fr['base'], unit(fr['a'])
        top = base + a * H
        v, _ = rig.mesh(fr['pm'])
        inglass = solve.prop_dist([dict(kind='cyl', a=base + a * r, b=top - a * r, r=r)], v[hand_v])
        hist.append(dict(tilt=float(rig.ang(a, UP)), below=float(max(0, table_y - v[hand_v, 1].min())),
                         inglass=float(max(0, -inglass.min()))))
        if not picture:
            continue
        things = [body.mesh_only(R.tube([base, base + a * .6], r, sides=36), (150, 200, 225)),
                  body.mesh_only(R.tube([base + a * .6, base + a * 7.5], r - .35, sides=36), (226, 150, 60))]
        rim = [top + rig.swing(UP, a) @ np.array([r * np.cos(q), 0, r * np.sin(q)]) for q in np.linspace(0, 6.283, 40, endpoint=False)]
        things.append(body.mesh_only(R.tube(rim, .22, closed=True), (110, 160, 190)))
        _, _, objs = body.scene(fr['pm'], things)
        objs.append(body.table_obj(table_y))
        images.append(R.shaded(objs, 600, cam['center'], cam['half'], cam['dist'],
                               [R.tube([base, top], r, sides=36, cap=False) + ((150, 200, 225),)], ss=2))
    summary = dict(max_glass_tilt_after_grab_deg=round(max(h['tilt'] for h in hist[L['grab']:]), 1),
                   max_below_table_cm=round(max(h['below'] for h in hist), 1),
                   max_hand_in_glass_cm=round(max(h['inglass'] for h in hist), 1))
    return images, summary
