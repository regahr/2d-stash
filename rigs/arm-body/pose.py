#!/usr/bin/env python3
"""One arm in 3D: wrist target + palm n + finger direction f (either may be left out) -> joints and a verdict.
  ./run pose.py --side right --wrist -41 131 15 --f -1 0 0.15 --use tool [--out DIR --hold stick]
Axes (cm): x right in the picture, y up, z toward the viewer. The person's RIGHT side is negative x.
Exit 1 unless the verdict is natural."""
import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--side', choices=('right', 'left'), required=True)
    ap.add_argument('--wrist', type=float, nargs=3, required=True)
    ap.add_argument('--n', type=float, nargs=3)
    ap.add_argument('--f', type=float, nargs=3)
    ap.add_argument('--use', choices=('tool', 'free', 'paper', 'surface'), default='free')
    ap.add_argument('--why', help='why an unusual palm is meant')
    ap.add_argument('--hold', choices=('stick', 'pinch', 'paper', 'glass', 'loose', 'flat', 'table'), default='loose')
    ap.add_argument('--elbow-up', action='store_true', help='force the elbow up (negative tests)')
    ap.add_argument('--out', help='also write shaded, depth, normal and joints pictures here')
    a = ap.parse_args()
    from armbody import body, solve
    spec = dict(side=a.side, wrist=a.wrist, n=a.n, f=a.f, use=a.use, why=a.why, kind=a.hold, elbow_up=a.elbow_up)
    b = body.build('pose', spec)
    rep = b['rep']
    rep.pop('limit_distance_deg', None)
    cm = {k: [round(float(c), 1) for c in b['S'][solve.J[solve.pre(a.side) + k], :3]] for k in ('uparm', 'lowarm', 'wrist')}
    rep['joints_cm'] = cm
    print(json.dumps(rep, indent=1, default=float))
    if a.out:
        os.makedirs(a.out, exist_ok=True)
        body.export(b, 'pose', a.out)
    return 0 if rep['verdict'].startswith('natural') else 1


if __name__ == '__main__':
    sys.exit(main())
