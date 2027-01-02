#!/usr/bin/env python3
"""Move one arm from hold A to hold B, make the table-glass lift, or check any per-frame joint list. Exit 1 on a problem.
  ./run move.py lift [--frames 48] --out DIR
  ./run move.py from-to A B [--frames 36] --out DIR      A, B: a sample hold name, or a JSON file with
                                                         {"side","wrist","n","f","curl"}
  ./run move.py check frames.json                        {"side", "upper"?, "frames":[{"shoulder","elbow","wrist",
                                                          "f"?, "n"?}]}  3D cm (y up) or picture pixels (y down)"""
import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def report(problems):
    for p in problems[:30]:
        print('  ' + p)
    print(f'{len(problems)} problems')
    return 1 if problems else 0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('what', choices=('lift', 'from-to', 'check'))
    ap.add_argument('args', nargs='*')
    ap.add_argument('--frames', type=int)
    ap.add_argument('--out', default='.')
    ap.add_argument('--no-video', action='store_true')
    a = ap.parse_args()
    from armbody import motion, body
    if a.what == 'check':
        d = json.load(open(a.args[0]))
        return report(motion.check_frames(d['frames'], d.get('side', 'right'), d.get('upper'), d.get('fore')))
    os.makedirs(a.out, exist_ok=True)
    extra = {}
    if a.what == 'lift':
        side, name = 'right', 'lift'
        L = motion.lift(a.frames or 48)
        poses = [f['pm'] for f in L['frames']]
        images, extra = motion.lift_report(L, not a.no_video)
    else:
        ends = [body.HOLDS[x] if x in body.HOLDS else json.load(open(x)) for x in a.args]
        side, name = ends[0]['side'], 'move'
        poses = motion.move(ends[0], ends[1], a.frames or 36)
        images = []
        if not a.no_video:
            from armbody import render, solve
            c = solve.CAM
            images = [render.shaded(body.scene(pm, [])[2], 600, c['center'], c['half'], c['dist']) for pm in poses]
    frames = motion.records(poses, side)
    json.dump(dict(side=side, fps=motion.FPS, frames=frames), open(f'{a.out}/{name}-joints.json', 'w'))
    if images:
        motion.video(images, a.out, name)
    if extra:
        print(json.dumps(extra))
    return report(motion.check_frames(frames, side))


if __name__ == '__main__':
    sys.exit(main())
