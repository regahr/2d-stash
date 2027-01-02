#!/usr/bin/env python3
"""Start a drawing from here: where the shoulder and wrist are and what the hand holds -> elbow place, f, n, thumb side,
view, a HOLDS row and guide pictures.
  ./run suggest.py --side right --shoulder -228 -1190 --wrist -562 -1034 --upper 320 --holds stick --out DIR
Picture pixels, y DOWN, as in the film's poses. --upper / --fore = the character's upper arm and forearm at full
length (the longest drawn anywhere); --fore defaults to the human proportion."""
import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

DRAW = {'stick': 'fist', 'pinch': 'offer', 'paper': 'holdback', 'glass': 'wrap', 'nothing': 'hang', 'table': 'table'}
KIND = {'stick': 'stick', 'pinch': 'pinch', 'paper': 'paper', 'glass': 'glass', 'nothing': 'loose', 'table': 'table'}
USE = {'stick': 'tool', 'pinch': 'give', 'paper': 'paper', 'glass': 'tool', 'nothing': 'free', 'table': 'surface'}


def suggest(side, shoulder, wrist, upper, fore=None, holds='nothing', name='suggested'):
    import numpy as np
    from armbody import solve, flat, rig, body
    fore = fore or upper * solve.FORE_RATIO
    flip = np.array([1.0, -1.0])
    S2, W2 = np.array(shoulder, float) * flip, np.array(wrist, float) * flip
    scale = solve.UPPER_CM / upper
    sh = solve.SHOULDER_CM[side]
    d = (W2 - S2) * scale
    medial = 1.0 if side == 'right' else -1.0
    reach = solve.UPPER_CM * (1 + solve.FORE_RATIO)
    room = np.sqrt(max(0.0, (0.97 * reach) ** 2 - d @ d))
    n = f = None
    hanging = holds == 'nothing' and d[1] < -0.72 * reach and abs(d[0]) < 0.35 * reach     # wrist by the hip or lower
    if holds == 'table':                                 # flat on the table, fingers forward and a little inward
        n, f = (0, -1, 0), (0.6 * medial, 0, 1)
    if hanging:                                          # palm to the thigh, fingers on down the arm
        n, f = (medial, 0, 0), tuple(rig.unit(np.array([d[0], d[1], 0.05 * np.linalg.norm(d[:2])])))
    if holds == 'glass':
        n, f = (medial, 0, 0), (0, 0, 1)
    tried = []
    depths = [6.0] if hanging else [s * room for s in (0.15, 0.35, 0.55, 0.75)]   # the drawing gives no depth
    for depth in depths:                                  # try several, keep the best (a hanging hand is by the thigh)
        w = sh + np.r_[d, depth]
        while rig.torso_depth(w[None], 4.0)[0] > 0.5:
            w = w + [0, 0, 2]
        if np.linalg.norm(w - sh) > reach:
            continue
        nn = n
        if holds == 'paper':                             # the page faces the head
            nn = tuple(rig.unit(np.array([sh[0] * 0.2, sh[1] + 20, 8.0]) - w))
        r = solve.solve_arm(side, w, nn, f, starts=10)
        rank = (r['verdict'] != 'natural', r['cost'] + 4 * max(0.0, r['m']['raise_'] - 0.2))
        tried.append((rank, w, r))
    if not tried:
        raise SystemExit('the wrist is further from the shoulder than the arm is long')
    _, w, r = min(tried, key=lambda t: t[0])
    m = r['m']
    el = [round(float(shoulder[0] + (m['el'] - sh)[0] / scale)), round(float(shoulder[1] - (m['el'] - sh)[1] / scale))]
    f_deg = round(float(np.degrees(np.arctan2(m['f'][0], m['f'][1]))))
    n3 = tuple(round(float(v), 2) for v in m['n'])
    t = m['t']
    view = 'palm' if m['n'][2] > .35 else 'back' if m['n'][2] < -.35 else 'edge-thumb' if t[2] > 0 else 'edge-little'
    R, L = 'R', 'L'
    row = f"'{name}': H_({R if side == 'right' else L}, {f_deg}, {n3}, '{DRAW[holds]}'),"
    spec = dict(side=side, wrist=tuple(w), n=None if r['goal']['n'] is None else tuple(r['goal']['n']),
                f=None if f is None else f, use=USE[holds], kind=KIND[holds])
    as_row = dict(name=name, who='x', hand=side, shoulder=list(shoulder), elbow=el, wrist=list(wrist), f=f_deg,
                  n=list(n3), draw=DRAW[holds], upper=upper, fore=fore)
    check = flat.check(as_row, upper, fore)
    return dict(elbow_px=el, f_deg=f_deg, n=n3, thumb_side=[round(float(v), 2) for v in t],
                thumb_words=flat.words_for(t, side), view=view, holds_row=row, verdict=r['verdict'],
                reasons=r['reasons'], flat_check=dict(ok=check['ok'], reasons=check['reasons']), spec=spec,
                row=as_row, to_picture=dict(shoulder_px=list(shoulder), shoulder_cm=sh.round(2).tolist(),
                                             px_per_cm=round(float(1 / scale), 3)))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--side', choices=('right', 'left'), required=True)
    ap.add_argument('--shoulder', type=float, nargs=2, required=True)
    ap.add_argument('--wrist', type=float, nargs=2, required=True)
    ap.add_argument('--upper', type=float, required=True)
    ap.add_argument('--fore', type=float)
    ap.add_argument('--holds', choices=tuple(DRAW), default='nothing')
    ap.add_argument('--name', default='suggested')
    ap.add_argument('--out', help='write the guide pictures and suggestion.json here')
    a = ap.parse_args()
    res = suggest(a.side, a.shoulder, a.wrist, a.upper, a.fore, a.holds, a.name)
    spec = res.pop('spec')
    if a.out:
        from armbody import body
        os.makedirs(a.out, exist_ok=True)
        b = body.build(a.name, spec)
        body.export(b, a.name, a.out)
        json.dump(res, open(f'{a.out}/{a.name}.json', 'w'), indent=1)
    print(json.dumps(res, indent=1))
    return 0 if res['verdict'] == 'natural' and res['flat_check']['ok'] else 1


if __name__ == '__main__':
    sys.exit(main())
