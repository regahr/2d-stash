"""A FLAT drawn arm read as a 3D arm. The picture gives shoulder, elbow, wrist, the finger direction f and the palm n.
It does not give depth, so every plausible depth of the upper arm, the forearm and the fingers is tried (and the palm
word is allowed some play, the film's words are coarse). Angles are measured the same way as on the 3D body."""
import numpy as np

from .rig import unit, ang, swing

WORDS = {'to us': (0, 0, 1), 'away': (0, 0, -1), 'to own body': (0, 0, -1), 'up': (0, 1, 0), 'down': (0, -1, 0),
         'picture right': (1, 0, 0), 'picture left': (-1, 0, 0)}
DEPTHS = (-1.0, -0.5, 0.0, 0.5, 1.0)      # share of the depth that the bone's true length would allow
FINGER_DEPTHS = (-2.0, -1.2, -0.7, -0.3, 0.0, 0.3, 0.7, 1.2, 2.0)
PALM_PLAY = (0, -30, -15, 15, 30, -45, 45)   # degrees about the fingers; MY CHOICE, the film's words are coarse


def palm_vec(n, side):
    """the film's palm word or 3D vector -> unit vector (same words as handside.py)"""
    if isinstance(n, str):
        if n in ('to own thigh', 'to midline'):
            return np.array([1.0, 0, 0]) if side == 'right' else np.array([-1.0, 0, 0])
        n = WORDS[n]
    return unit(np.array(n, float))


def screen_dir(deg):
    """film finger angle (0 = up, 90 = picture right) -> (right, up)"""
    a = np.radians(deg)
    return np.array([np.sin(a), np.cos(a)])


def angles(side, S, E, W, f, n):
    """anatomical angles of an arm given as 3D points, f and n. Same definitions as rig.measure"""
    u, a = unit(E - S), unit(W - E)
    elbow = ang(u, a)
    d = a * np.dot(u, a) - u                       # where the forearm goes if the elbow bends more
    if elbow < 12 or elbow > 175 or np.linalg.norm(d) < 1e-3:     # straight arm: the shoulder is free, assume forward
        d = np.array([0.0, 0, 1]) - a * a[2]
        if np.linalg.norm(d) < 1e-3:
            d = np.array([0.0, 1, 0])
    d = unit(d)
    n0 = np.cross(d, a) if side == 'right' else np.cross(a, d)
    t = np.cross(f, n) if side == 'right' else np.cross(n, f)
    Rm = swing(f, a)
    ts, ns = Rm @ t, Rm @ n
    pron = np.degrees(np.arctan2(np.dot(ts, n0), np.dot(ts, d)))
    flex = np.degrees(np.arctan2(np.dot(f, ns), np.dot(f, a)))
    uln = np.degrees(np.arctan2(-np.dot(f, ts), np.dot(f, a)))
    h = np.cross(a, d)
    down = np.array([0.0, -1, 0])
    med = np.array([1.0 if side == 'right' else -1.0, 0, 0])
    dd = swing(u, down) @ unit(np.cross(h, u))
    hum = np.degrees(np.arctan2(np.dot(dd, med), dd[2] if abs(dd[2]) > 1e-9 else 1e-9))
    axis = unit(W - S)
    c = S + axis * np.dot(E - S, axis)
    r = np.linalg.norm(E - c)
    lo = c[1] - r * np.sqrt(max(0.0, 1 - axis[1] ** 2))
    raise_ = (E[1] - lo) / np.linalg.norm(E - S)
    return dict(elbow=elbow, pron=pron, flex=flex, ulnar=uln, hum=hum, raise_=float(raise_), elev=ang(u, down))


def readings(side, shoulder, elbow, wrist, f_deg, n, upper, fore):
    """every 3D reading of one drawn arm. Picture pixels (y down); upper/fore = the character's true bone lengths.
    Yields (depths, points, angles) with points in pixels, y UP, z toward the viewer."""
    flip = np.array([1.0, -1.0])
    S2, E2, W2 = (np.array(p, float) * flip for p in (shoulder, elbow, wrist))
    u2, a2 = E2 - S2, W2 - E2
    du = np.sqrt(max(0.0, upper ** 2 - u2 @ u2))
    da = np.sqrt(max(0.0, fore ** 2 - a2 @ a2))
    f2, n3 = screen_dir(f_deg), palm_vec(n, side)
    for ku in DEPTHS:
        for ka in DEPTHS:
            S = np.array([S2[0], S2[1], 0.0])
            E = S + np.array([u2[0], u2[1], ku * du])
            W = E + np.array([a2[0], a2[1], ka * da])
            words = [n3]
            if n == 'to own body':           # a hand beside the face: "to own body" is toward the middle of the person
                middle = S[0] + (0.6 if side == 'right' else -0.6) * upper    # the person's centre line
                words.append(unit(np.array([middle - W[0], 0.0, -W[2]])))
            for kf in FINGER_DEPTHS:
                f = unit(np.array([f2[0], f2[1], kf]))
                for word in words:
                    base = word - f * (word @ f)
                    if np.linalg.norm(base) < 0.45:          # palm word along the fingers: this depth does not fit it
                        continue
                    base = unit(base)
                    for play in PALM_PLAY:
                        p = np.radians(play)
                        nn = base * np.cos(p) + np.cross(f, base) * np.sin(p)
                        yield (ku, ka, kf, play), (S, E, W, f, nn), angles(side, S, E, W, f, nn)


def lengths(rows, fore_ratio):
    """true upper arm and forearm of each character: the longest one drawn anywhere in the film, kept in proportion"""
    top = {}
    for r in rows:
        u = np.hypot(*np.subtract(r['elbow'], r['shoulder']))
        a = np.hypot(*np.subtract(r['wrist'], r['elbow']))
        top[r['who']] = max(top.get(r['who'], 0), u, a / fore_ratio)
    return {w: (v, v * fore_ratio) for w, v in top.items()}


# ---- the judgement of one drawn arm ------------------------------------------------------------------------
REACH = 0.6        # wrist this far to the side of the shoulder (in upper arms) = an arm that reaches out
HUM_MAX = 90       # upper arm turn allowed for a drawn arm (MY CHOICE)
ABOVE = 0.015      # elbow this far above the shoulder-wrist line (in upper arms) = drawn above it
USE_OF_DRAW = {'fist': 'tool', 'serve': 'tool', 'pinch': 'give', 'offer': 'give', 'pinchback': 'tool', 'holdback': 'paper',
               'hang': 'free', 'flat': 'surface', 'table': 'surface', 'wrap': 'surface', 'clasp': 'surface'}


def elbow_line(shoulder, elbow, wrist, upper):
    """(how far the elbow sits above the shoulder-wrist line, how far the wrist reaches sideways), in upper arms"""
    flip = np.array([1.0, -1.0])
    S, E, W = (np.array(p, float) * flip for p in (shoulder, elbow, wrist))
    ax = unit(W - S)
    off = (E - S) - ax * ((E - S) @ ax)
    return float(off[1] / upper), float(abs(W[0] - S[0]) / upper)


def best_reading(row, upper, fore):
    """the most human of all depth readings"""
    from . import solve
    best = None
    for d, pts, m in readings(row['hand'], row['shoulder'], row['elbow'], row['wrist'], row['f'], row['n'], upper, fore):
        bad = {k: solve.over(m[k], lo - solve.SLACK, hi + solve.SLACK) for k, (lo, hi) in solve.BAND.items()}
        bad['hum'] = solve.over(m['hum'], -HUM_MAX, HUM_MAX)          # crossed arms turn the upper arm this far
        bad['raise'] = max(0.0, m['raise_'] - solve.RAISE_MAX) * 100
        cost = (3 * (sum(bad.values()) + sum(solve.over(m[k], *solve.HARD[k]) for k in solve.HARD))
                + abs(m['pron']) / 30 + abs(m['flex']) / 30 + m['raise_'] * 10 + abs(m['hum']) / 40
                + d[0] ** 2 + d[1] ** 2 + d[3] ** 2 / 2000)
        if best is None or cost < best[0]:
            best = (cost, bad, m, pts)
    return best


def words_for(t, side):
    """a thumb direction in plain words"""
    order = sorted(range(3), key=lambda k: -abs(t[k]))
    table = {0: ('toward picture right', 'toward picture left'), 1: ('up', 'down'), 2: ('toward the viewer', 'away from the viewer')}
    out = [table[k][0 if t[k] > 0 else 1] for k in order[:2] if abs(t[k]) > 0.45]
    return ' and '.join(out) or 'between directions'


def thumb_of(side, f, n):
    return np.cross(f, n) if side == 'right' else np.cross(n, f)


def own_choice(row, upper, fore, stop_at):
    """How far the drawn palm is from the palm the body picks by itself for the same wrist place (palm left free).
    Depth is unknown, so several wrist and finger depths are tried and the drawing gets the closest one.
    Returns (degrees, the most comfortable of those solves, thumb as drawn); degrees None if the palm cannot be read."""
    from . import rig, solve
    side = row['hand']
    flip = np.array([1.0, -1.0])
    S2, E2, W2 = (np.array(row[k], float) * flip for k in ('shoulder', 'elbow', 'wrist'))
    scale = solve.UPPER_CM / upper
    du = np.sqrt(max(0.0, upper ** 2 - (E2 - S2) @ (E2 - S2)))
    da = np.sqrt(max(0.0, fore ** 2 - (W2 - E2) @ (W2 - E2)))
    n = palm_vec(row['n'], side)
    f_flat = np.r_[screen_dir(row['f']), 0.0]
    drawn = unit(thumb_of(side, f_flat, unit(n - f_flat * (n @ f_flat))))
    shoulder = solve.SHOULDER_CM[side]
    depths = sorted({round(float(a * du + b * da)) for a in (0.5, 0.0) for b in (0.5, 0.0, 1.0)}, key=lambda z: abs(z - 0.5 * da))
    best, comfy = None, None
    for dz in depths:
        w = shoulder + np.r_[(W2 - S2) * scale, max(dz, 0) * scale]
        while rig.torso_depth(w[None], 4.0)[0] > 0.5:          # a hand in front of the body, never inside it
            w = w + [0, 0, 2]
        for kf in (0.0, -0.7, 0.7):
            f = unit(np.r_[screen_dir(row['f']), kf])
            res = solve.solve_arm(side, w, None, f, starts=6)
            if res['err']['pos_cm'] > 3 or res['err']['f_deg'] > 20:
                continue
            m = res['m']
            if comfy is None or res['cost'] < comfy['cost']:
                comfy = res
                res['elbow_px'] = [round(float(row['shoulder'][0] + (m['el'] - shoulder)[0] / scale)),
                                   round(float(row['shoulder'][1] - (m['el'] - shoulder)[1] / scale))]
            a = n - m['f'] * (n @ m['f'])
            if np.linalg.norm(a) < 0.45:
                continue
            d = float(ang(unit(a), m['n']))
            best = d if best is None else min(best, d)
            if best <= stop_at:
                return best, comfy, drawn
    return best, comfy, drawn


def check(row, upper, fore, full=False):
    """-> dict(ok, reasons, notes, palm_deg, ...) in plain words"""
    from . import solve
    use = row.get('use') or USE_OF_DRAW.get(row.get('draw'), 'free')
    reasons, notes = [], []
    up, reach = elbow_line(row['shoulder'], row['elbow'], row['wrist'], upper)
    _, bad, m, _ = best_reading(row, upper, fore)
    elbow_bad = False
    if reach > REACH and up > ABOVE:
        reasons.append('ELBOW: drawn above the line from shoulder to wrist, so it reads as an elbow held up')
        elbow_bad = True
    if bad['raise'] > 0:
        reasons.append('ELBOW: however the depth is read, it has to be held up')
        elbow_bad = True
    names = {'pron': 'FOREARM: turned further than in daily life', 'flex': 'WRIST: bent further than in daily life',
             'ulnar': 'WRIST: cocked sideways further than in daily life', 'hum': 'UPPER ARM: twisted further than it goes'}
    reasons += [names[k] for k in names if bad[k] > 0]

    palm, own, drawn = None, None, None
    unusual = False
    if use in solve.LIMIT:
        palm, own, drawn = own_choice(row, upper, fore, 0 if full else solve.LIMIT[use])
        if palm is None:
            notes.append('palm not checked: the palm word cannot be read with these finger directions')
        elif palm > solve.LIMIT[use]:
            unusual = True
            text = (f'THUMB: unusual, say why. Drawn thumb points {words_for(drawn, row["hand"])}; '
                    f'left to itself the arm puts it {words_for(own["m"]["t"], row["hand"])}')
            if row.get('why'):
                notes.append(f'unusual palm, allowed because: {row["why"]}')
            else:
                reasons.append(text)
    else:
        notes.append('palm not judged: ' + ('a page must face its reader' if use == 'paper'
                                            else 'the hand lies on something, which decides the palm'))
    instead = None
    if reasons:
        _, own, drawn = own_choice(row, upper, fore, 0)          # every depth, for the most comfortable arm
        if own is not None:
            x, y = own['elbow_px']
            instead = f'the arm would choose: thumb {words_for(own["m"]["t"], row["hand"])}, elbow near ({x}, {y}) in the picture'
    return dict(ok=not reasons, reasons=reasons, notes=notes, instead=instead, use=use, unusual=unusual,
                elbow_bad=elbow_bad, palm_deg=None if palm is None else round(palm), elbow_above=round(up, 3),
                reach=round(reach, 2), forearm_turn_deg=round(float(m['pron'])))
