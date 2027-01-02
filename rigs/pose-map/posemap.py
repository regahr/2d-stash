"""The pose map: named arm poses, saved once, used for ever.  python3 posemap.py  rebuilds map.json from poses.json.
Screen sides: L = the arm on the left of the picture. Every length is in shoulder widths, every point counted from its own shoulder.
  get('throw-salt', mirror=True)            the pose
  fit(pose, L=(x,y), R=(x,y), k=1.0)        shoulder, elbow, wrist in picture pixels for a character with those shoulder points
"""
import json, math
from pathlib import Path
HERE = Path(__file__).resolve().parent
PICK = {k: (v['joints'], 'LR', v['shows']) for k, v in json.loads((HERE / 'poses.json').read_text()).items()}     # add a pose there
SIDE = {'L': (2, 3, 4, 92), 'R': (5, 6, 7, 113)}
MIN = 2.0           # DWPose score under this = not seen


def build():
    out = {}
    for name, (f, sides, note) in PICK.items():
        d = json.loads((HERE / f'joints/{f}.json').read_text()); p, s = d['pts'], d['score']
        W = math.dist(p[2], p[5])
        e = {'source': f, 'shows': note, 'arms': {}}
        # which hand block belongs to which wrist
        for sd in sides:
            a, b, c, _ = SIDE[sd]
            h = min((92, 113), key=lambda q: math.dist(p[q], p[c]))
            r = lambda i, o: [round((p[i][0]-p[o][0])/W, 3), round((p[i][1]-p[o][1])/W, 3)]
            assert min(s[a], s[b], s[c]) > MIN, (name, sd, 'joint not seen')
            e['arms'][sd] = {'elbow': r(b, a), 'wrist': r(c, a), 'hand': [r(h+k, c) for k in range(21)] if s[h+9] > MIN else None}
        n = [(p[2][0]+p[5][0])/2, (p[2][1]+p[5][1])/2]
        e['nose'] = [round((p[0][0]-n[0])/W, 3), round((p[0][1]-n[1])/W, 3)]
        out[name] = e
    (HERE / 'map.json').write_text(json.dumps(out, indent=1))
    return out


def get(name, mirror=False):
    e = json.loads((HERE / 'map.json').read_text())[name]
    if not mirror: return e
    m = lambda q: [-q[0], q[1]]
    f = lambda a: {'elbow': m(a['elbow']), 'wrist': m(a['wrist']), 'hand': a['hand'] and [m(q) for q in a['hand']]}
    return {**e, 'nose': m(e['nose']), 'arms': {{'L': 'R', 'R': 'L'}[k]: f(v) for k, v in e['arms'].items()}}


def fit(pose, L, R, k=1.0):
    W = math.dist(L, R) * k; o = {}
    for sd, S in (('L', L), ('R', R)):
        a = pose['arms'].get(sd)
        if not a: continue
        at = lambda q: (S[0] + q[0]*W, S[1] + q[1]*W)
        w = at(a['wrist'])
        o[sd] = dict(shoulder=tuple(S), elbow=at(a['elbow']), wrist=w, hand=a['hand'] and [(w[0]+q[0]*W, w[1]+q[1]*W) for q in a['hand']])
    return o


if __name__ == '__main__':
    for n, e in build().items():
        t = []
        for sd, a in e['arms'].items():
            u, f = math.hypot(*a['elbow']), math.dist(a['elbow'], a['wrist'])
            t.append(f'{sd} elbow {a["elbow"]} wrist {a["wrist"]} upper {u:.2f} fore {f:.2f}')
        print(f'{n:11}', ' | '.join(t))
