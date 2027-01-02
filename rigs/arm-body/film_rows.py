#!/usr/bin/env python3
"""Film adapter for films drawn like 'dinner-with-her-dad' (holds.py + poses.py + arm.py): writes one row per drawn arm
for naturalcheck.py.   python3 film_rows.py <film hands folder> [out.json]
Reads the full poses, the close-ups and, if there is a ../sketch/sketch.py, every place where an arm rests in the moving sketch.
It IMPORTS the film's own drawing code (our code, not downloaded) and only reads what each pose function records.
Films drawn another way can write the same JSON themselves, see README."""
import json
import os
import sys

sys.dont_write_bytecode = True


def rows(folder):
    folder = os.path.abspath(folder)
    sys.path.insert(0, folder)
    import poses
    import holds
    import arm as ARM
    import folded
    poses.PP.TORSO.clear()
    for who in ('ben', 'mia', 'ana', 'dad'):
        poses.body(who)
    out = []

    def add(name, pose, hold, who, S, el, wr, f):
        r = holds.HOLDS[hold]
        out.append(dict(name=name, pose=pose, hold=hold, who=who, hand=r['hand'], shoulder=[round(v, 1) for v in S],
                        elbow=[round(v, 1) for v in el], wrist=[round(v, 1) for v in wr], f=f, n=r['n'], draw=r['draw'], why=r.get('why')))

    for pose, fn in poses.POSES.items():
        poses.HANDS.clear()
        fn(8)
        for hold, h in poses.HANDS.items():
            r = holds.HOLDS[hold]
            f = r['f']
            ang = h['arm_ang'] if f == 'arm' else h['arm_ang'] + f[1] if isinstance(f, tuple) else f
            add(f'{hold}@{pose}', pose, hold, h['who'], h['S'], h['el'], h['wrist'], round(float(ang), 1))
    seen = [(r['who'], r['hold'], r['elbow'], r['wrist']) for r in out]

    def add_new(where):
        for hold, h in poses.HANDS.items():
            if any(w == h['who'] and n == hold and max(abs(a - b) for a, b in zip([*e, *v], [*h['el'], *h['wrist']])) < 25
                   for w, n, e, v in seen):            # a film has a few dozen resting places, so this list stays short
                continue
            seen.append((h['who'], hold, h['el'], h['wrist']))
            f = holds.HOLDS[hold]['f']
            ang = h['arm_ang'] if f == 'arm' else h['arm_ang'] + f[1] if isinstance(f, tuple) else f
            add(f'{hold}@{where}', where, hold, h['who'], h['S'], h['el'], h['wrist'], round(float(ang), 1))

    for close, fn in poses.CLOSE.items():
        poses.HANDS.clear()
        fn(8)
        add_new(f'close-{close}')
    if os.path.exists(os.path.join(folder, '..', 'sketch', 'sketch.py')):
        moving(folder, poses, add_new)
    for hold, elbow, wrist in (('dad-folded-left', folded.ELBOW['R'], folded.BACK_WRIST),
                               ('dad-folded-right', folded.ELBOW['L'], folded.FRONT_WRIST)):
        letter = poses.holds.arm_letter(hold)
        add(f'{hold}@dad-folded', 'dad-folded', hold, 'dad', ARM.shoulder('dad', letter), elbow, wrist, holds.HOLDS[hold]['f'])
    for hold in sorted(set(holds.HOLDS) - {r['hold'] for r in out}):
        out.append(dict(name=hold, hold=hold, missing=True))
    return out


def moving(folder, poses, add_new, every=2):
    """draws the sketch in memory and hands over each arm that rests (the same place in two looks after each other)"""
    sys.path.insert(0, os.path.join(folder, '..', 'sketch'))
    import sketch
    last, now, draw = {}, {}, sketch.hand_svg

    def noted(who, side, hold, el, wr, *a, **kw):
        poses.HANDS.clear()
        res = draw(who, side, hold, el, wr, *a, **kw)
        key, place = (who, side, hold), [*el, *wr]
        now[key] = place
        if key in last and max(abs(a - b) for a, b in zip(last[key], place)) < 8:
            add_new(f'sketch-{noted.t:.1f}s')
        return res
    sketch.hand_svg = noted
    for i in range(0, sketch.TOTAL, every):
        noted.t = i / sketch.FPS
        now.clear()
        sketch.picture(i)
        last = dict(now)
    sketch.hand_svg = draw


if __name__ == '__main__':
    data = dict(source=os.path.abspath(sys.argv[1]), y='down (picture pixels)', f='screen angle, 0 up 90 right', rows=rows(sys.argv[1]))
    text = '{\n "source": %s,\n "y": %s,\n "f": %s,\n "rows": [\n  %s\n ]\n}\n' % (
        json.dumps(data['source']), json.dumps(data['y']), json.dumps(data['f']), ',\n  '.join(json.dumps(r) for r in data['rows']))
    if len(sys.argv) > 2:
        open(sys.argv[2], 'w').write(text)
    else:
        print(text)
