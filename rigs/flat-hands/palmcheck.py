"""STOPS the build when a drawn hand disagrees with its row. Run it before every render.
  python3 palmcheck.py holds_example.py     (or your film's own holds file)
  python3 palmcheck.py --self-test          it must refuse a palm-side fist on a back row, a lone finger, a thumb across a back

A holds file has HOLDS {name: dict(hand, f, n, draw, elev?)}, side(name) -> handside.Side, ARM {name: forearm screen
angle, elbow to wrist, 0 up 90 right} and draw(name) -> svg, which draws the hand with hand_draw.py under that name.

Not covered: whether it looks right (overlaps, a thumb painted as part of the hand shape and not marked), whether the row itself is right,
the width of the wrist."""
import importlib.util, math, sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / 'pose-map'))
import hand_draw as H
from handside import cross2, screen

MAX_WRIST = 30          # degrees the hand may leave the line of the forearm


def unit(a, b):
    d = math.dist(a, b) or 1
    return ((b[0] - a[0]) / d, (a[1] - b[1]) / d)          # pixels (y down) -> y up


def check(notes, holds):
    bad, seen = [], set()
    for n in notes:
        hold = n['hold']
        if hold not in holds.HOLDS: bad.append(f'{hold}: a hand drawn without a row'); continue
        seen.add(hold)
        row = holds.side(hold)
        want_f, drawn_f = screen(row.f, row.elev), unit(n['wrist'], n['axis'])
        ang = math.degrees(math.atan2(drawn_f[0], drawn_f[1]))
        off = lambda other: abs((ang - other + 180) % 360 - 180)
        if off(math.degrees(math.atan2(*want_f))) > 2: bad.append(f'{hold}: fingers do not point where the row says')
        if n['shows'] != row.view: bad.append(f'{hold}: drawing shows the {n["shows"]} side, the rule says {row.view}')
        if row.view.startswith('edge'):          # the thumb is in front by construction; the palm must be on n's side
            what, want, got = 'palm side', cross2(want_f, screen(row.n, row.elev)), cross2(drawn_f, unit(n['wrist'], n['palm']))
        else:
            what, want, got = 'thumb', cross2(want_f, screen(row.t, row.elev)), cross2(drawn_f, unit(n['wrist'], n['thumb']))
        if want * got <= 0: bad.append(f'{hold}: {what} on the wrong side')
        if row.view == 'back' and n['nails'] > n['straight']: bad.append(f'{hold}: fingertips showing on a hand seen from the back')
        if row.view == 'back' and n['fingers'] == 1: bad.append(f'{hold}: one lone straight finger on a back view (reads as a rude sign)')
        if row.view == 'back' and n['thumb_front']:
            bad.append(f'{hold}: thumb drawn in front of a hand seen from the back (it lies on the far side)')
        if off(holds.ARM[hold]) > MAX_WRIST + .5: bad.append(f'{hold}: wrist bent {off(holds.ARM[hold]):.0f} degrees')
    bad += [f'{hold}: has a row but was never drawn' for hold in holds.HOLDS if hold not in seen]
    return list(dict.fromkeys(bad))


def load(path):
    spec = importlib.util.spec_from_file_location('film_holds', Path(path).resolve())
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def run(holds):
    H.LOG.clear()
    for name in holds.HOLDS: holds.draw(name)
    return list(H.LOG)


def self_test():
    holds = load(HERE / 'holds_example.py')
    good = run(holds)
    assert not check(good, holds), check(good, holds)
    lone = [dict(n, fingers=1) if n['hold'] == 'paper-right' else n for n in good]
    assert any('lone straight finger' in b for b in check(lone, holds))
    over = [dict(n, thumb_front=True) if n['hold'] == 'flowers-right' else n for n in good]
    assert any('thumb drawn in front' in b for b in check(over, holds))
    real = H.fist_back

    def thumb_across(f, arm, item=''):          # the old mistake: the whole thumb laid over the back of the fist
        o = real(f, arm, item) + H.finger(f, [(-18, -18, 11.5), (-33, -35, 9.6), (-32, -66, 6.8)], thumb=True)
        H.LOG[-1]['thumb_front'] = H.thumb_in_front(o)
        return o
    H.fist_back = thumb_across
    assert any('thumb drawn in front' in b for b in check(run(holds), holds))
    H.fist_back = real
    H.fist_back = H.fist_palm          # the old mistake: fingertips on a fist seen from the back
    bad = check(run(holds), holds)
    assert any(b.startswith('flowers-right: drawing shows the palm side') for b in bad), bad
    print('palmcheck self-test: the good holds pass, a palm-side fist, a lone finger and a thumb across the back are refused')


if __name__ == '__main__':
    if len(sys.argv) != 2: sys.exit(__doc__)
    if sys.argv[1] == '--self-test': sys.exit(self_test())
    holds = load(sys.argv[1])
    bad = check(run(holds), holds)
    for b in bad: print('  FAIL', b)
    print(f'palmcheck: {len(bad)} failures' if bad else f'palmcheck: {len(holds.HOLDS)} holds agree with their rows')
    sys.exit(1 if bad else 0)
