#!/usr/bin/env python3
"""All the known good and wrong cases. ./run selftest.py [flat|solid|suggest|move ...]   No name = all.
The four parts do not depend on each other: start them side by side to save time. Exit 1 if any check fails."""
import json
import os
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
T0 = time.time()
import naturalcheck  # noqa: E402
import suggest  # noqa: E402
from armbody import body, motion, solve  # noqa: E402

FAILED = []
PARTS = sys.argv[1:] or ['flat', 'solid', 'suggest', 'move']


def check(name, ok, extra=''):
    print(f"{'ok  ' if ok else 'BAD '} {name} {extra}")
    if not ok:
        FAILED.append(name)



if __name__ == '__main__':          # the check starts helpers, and each helper reads this file again
    # 1. the film Rega called great except dad-serves (flat arms)
    if 'flat' in PARTS:
        rows = naturalcheck.load(os.path.join(HERE, 'testdata', 'dinner-rows.json'))
        things = naturalcheck.load(os.path.join(HERE, 'testdata', 'flat-things.json'))
        both = dict(naturalcheck.run(rows + things))          # one run for all
        names = {r['name'] for r in things}
        results = {k: v for k, v in both.items() if k not in names}
        great = {k: v for k, v in results.items() if not k.startswith(('dad-serves@', 'mia-gives@'))}
        check(f'flat: all {len(great)} arms Rega called great pass', all(v['ok'] for v in great.values()),
              ' '.join(k for k, v in great.items() if not v['ok']))
        now = results['dad-serves@dad-serves']
        check('flat: today\'s dad-serves fails on the elbow only (known: still drawn above the line)',
              not now['ok'] and now['elbow_bad'] and not now['unusual'], str(now['reasons']))
        old = dict(naturalcheck.run(naturalcheck.load(os.path.join(HERE, 'testdata', 'dinner-old-serves.json')), 'OLD'))['OLD-dad-serves']
        check('flat: the rejected dad-serves fails on the elbow AND the thumb', old['elbow_bad'] and old['unusual'],
              f"(palm {old['palm_deg']})")
        row = dict(json.load(open(os.path.join(HERE, 'testdata', 'dinner-old-serves.json')))['rows'][-1], why='test')
        size = naturalcheck.flat.lengths(rows, solve.FORE_RATIO)['dad']
        w = naturalcheck.flat.check(row, *size)
        check('flat: a why line excuses the palm but not the elbow', not w['ok'] and not any('THUMB' in r for r in w['reasons']))

        got = {k: v for k, v in both.items() if k in names}
        bad = {k: v for k, v in got.items() if k.startswith('BAD-')}
        check('flat: giving, taking and putting up with the palm down is refused, 3 of 3', len(bad) == 3 and all(v['unusual'] for v in bad.values()),
              str({k: v['palm_deg'] for k, v in bad.items()}))
        fine = {k: v for k, v in got.items() if k not in bad}
        check(f'flat: the {len(fine)} redraws (palm to us, thumb on top) pass', len(fine) > 4 and all(v['ok'] for v in fine.values()),
              str({k: v['palm_deg'] for k, v in fine.items()}))
        lost = naturalcheck.run([dict(name='lost', hold='lost', missing=True)])
        check('flat: a hand that was never checked is a fail, not silence', not lost[0][1]['ok'])

    # 2. the sample holds in 3D
    if 'solid' in PARTS:
        for name, h in body.HOLDS.items():
            r = solve.solve_checked(h['side'], h['wrist'], h['n'], h['f'], h['use'])
            check(f'3d: {name} natural', r['verdict'] == 'natural', f"({r['verdict']}, palm {r['palm_deg'] and round(r['palm_deg'])})")

        # 3. wrong ones in 3D
        H = body.HOLDS
        r = solve.solve_checked('left', H['hang']['wrist'], (0, 0, 1), H['hang']['f'], 'free')
        check('3d: hanging arm, palm to the front -> unusual', r['verdict'] == 'unusual: say why', f"({r['verdict']}, {round(r['palm_deg'])})")
        r = solve.solve_checked('left', H['hang']['wrist'], (0, 0, 1), H['hang']['f'], 'free', why='shows the palm')
        check('3d: the same with a why -> passes', r['verdict'] == 'natural (reason given)')
        r = solve.solve_checked('right', H['serves']['wrist'], (0, 0, -1), H['serves']['f'], 'tool', elbow_up=True)
        check('3d: serves thumb down elbow up -> refused', not r['verdict'].startswith('natural'), f"({r['verdict']})")
        r = solve.solve_checked('right', H['serves']['wrist'], (0, 0, -1), H['serves']['f'], 'tool')
        check('3d: serves thumb down, elbow left free -> refused', not r['verdict'].startswith('natural'), f"({r['verdict']})")
        r = solve.solve_checked('right', H['flowers']['wrist'], (0, 0, 1), H['flowers']['f'], 'tool')
        check('3d: flowers palm out -> refused', not r['verdict'].startswith('natural'), f"({r['verdict']})")

    # 4. suggest -> its own flat check, and guide pictures
    if 'suggest' in PARTS:
        s = suggest.suggest('right', (-228, -1190), (-420, -1010), 320, holds='stick', name='t')
        check('suggest: a stick held out to the side passes the flat check', s['verdict'] == 'natural' and s['flat_check']['ok'], s['holds_row'])
        with tempfile.TemporaryDirectory() as d:
            b = body.build('t', s['spec'])
            body.export(b, 't', d)
            j = json.load(open(f'{d}/t-joints.json'))
            check('export: 4 files, 18 body and 21+21 hand points',
                  len(os.listdir(d)) == 4 and (len(j['body']), len(j['right_hand']), len(j['left_hand'])) == (18, 21, 21))

    # 5. movement
    if 'move' in PARTS:
        L = motion.lift(48)
        poses = [f['pm'] for f in L['frames']]
        _, summary = motion.lift_report(L, picture=False)
        frames = motion.records(poses, 'right')
        problems = motion.check_frames(frames, 'right')
        check('lift: 48 frames, no jump, nothing past a limit, no elbow flip', not problems, str(problems[:3]))
        check('lift: glass stays upright, hand stays above the table',
              summary['max_glass_tilt_after_grab_deg'] < 5 and summary['max_below_table_cm'] < 0.5, str(summary))
        flat_film = [dict(shoulder=[0, 0], elbow=[-100, 100], wrist=[0, 160]) for _ in range(6)]
        check('frames: a still film arm is clean', not motion.check_frames(flat_film, 'right', 141, 148))
        flip = flat_film[:3] + [dict(shoulder=[0, 0], elbow=[60, 30], wrist=[0, 160])] * 3
        found = motion.check_frames(flip, 'right', 141, 148)
        check('frames: an elbow that flips and jumps is caught', any('flips' in p for p in found) and any('jumps' in p for p in found))
        bent = [dict(shoulder=[0, 0], elbow=[0, 140], wrist=[0, 280], f=0)] * 3
        check('frames: a hand folded back on the forearm is caught', any('wrist' in p for p in motion.check_frames(bent, 'right', 141, 148)))

    print(f'\n{len(FAILED)} checks failed, {time.time() - T0:.0f} s')
    sys.exit(1 if FAILED else 0)
