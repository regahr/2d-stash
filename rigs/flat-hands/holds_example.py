"""One row for every hand a film holds: copy this file, change the rows. The side and the mirror are computed.
hand = the PERSON's right or left. n = where the palm looks. draw = which drawing of hand_draw.py.
ARM = the forearm's screen angle, elbow to wrist (0 up, 90 right); here the hand carries straight on from it.
python3 holds_example.py  -> hand-proof.svg, one tiny drawing of each."""
import math, sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / 'pose-map'))
import hand_draw as H
from handside import Side, from_angle

BODY = 'to own body'
# name: (hand, forearm angle, n, drawing, camera elevation)
_ROWS = {
    'wave-left':     ('left', 10, 'to us', 'flat', 0),
    'heart-right':   ('right', 75, BODY, 'flat', 0),
    'table-right':   ('right', 100, 'down', 'table', 25),
    'flowers-right': ('right', 100, BODY, 'fist', 0),
    'piece-left':    ('left', 125, 'down', 'pinch', 0),
    'glasses-right': ('right', 70, BODY, 'pinchback', 0),
    'paper-right':   ('right', 10, BODY, 'holdback', 0),
    'hang-left':     ('left', 180, 'to own thigh', 'hang', 0),
    'box-right':     ('right', 82, BODY, 'wrap', 0),
    'serve-right':   ('right', -80, 'to us', 'serve', 0),
    'offer-left':    ('left', 105, 'to us', 'offer', 0),
    'laced-right':   ('right', 90, (.7, 0, -.7), 'clasp', 0),
    'laced-left':    ('left', -90, (-.7, 0, -.7), 'clasp', 0),
}
HOLDS = {k: dict(hand=h, n=n, draw=d, elev=e) for k, (h, a, n, d, e) in _ROWS.items()}
ARM = {k: r[1] for k, r in _ROWS.items()}
SKIN = ('#FACBA3', '#DE9670')


def side(name):
    r = HOLDS[name]
    return Side(r['hand'], from_angle(ARM[name]), r['n'], r['elev'])


def forearm(wr, ang, size):
    el = (wr[0] - math.sin(math.radians(ang)) * size, wr[1] + math.cos(math.radians(ang)) * size)
    return [H.capsule(el, size * .2, wr, size * .172)]


def draw(name, wrist=(0, 0), size=100, lw=4):
    """svg of one hand with its forearm. The two laced hands are drawn together, under the right one's name."""
    r, s = HOLDS[name], side(name)
    if r['draw'] == 'clasp':
        if name != 'laced-right': return ''
        f = H.Frame(wrist, 0, size * .8, SKIN, lw, 1)
        low = H.clasp_low(f, forearm(f.p((60, 0)), -90, size))
        return low + H.clasp(f, forearm(f.p((-60, 0)), 90, size), 'laced-right', 'laced-left')
    f = H.Frame(wrist, s.ang, size, SKIN, lw, s.chir, name)
    arm = forearm(wrist, ARM[name], size)
    kind = r['draw']
    if kind == 'flat': return H.flat(f, arm, s.view, spread=.3)
    if kind == 'table': return H.flat_table(f, arm)
    if kind == 'fist': return H.fist_back(f, arm)
    if kind == 'pinch': return H.pinch(f, arm)
    if kind == 'pinchback': return H.pinch_back(f, arm)
    if kind == 'holdback': return H.hold_back(f, arm)
    if kind == 'hang': return H.edge_hang(f, arm)
    if kind == 'offer':
        x, y = f.p(H.OFFER)
        return H.offer(f, arm, H.P(f'M{x - 8:.1f},{y - 22:.1f} h62 v50 h-62 Z', '#FFE92E', 4))
    if kind == 'serve': return H.serve(f, arm, H.P('M%.1f,%.1f L%.1f,%.1f' % (*f.p(H.SERVE[0]), *f.p((-38, -127))), sw=9))
    return H.wrap(f, arm)


def proof():
    names = [n for n in HOLDS if n != 'laced-left']
    cw, cols = 300, 6
    out = ''
    for i, n in enumerate(names):
        x, y = (i % cols) * cw, (i // cols) * cw
        ang = math.radians(ARM[n]) if HOLDS[n]['draw'] != 'clasp' else 0
        wr = (x + cw / 2 - math.sin(ang) * 20, y + cw / 2 + math.cos(ang) * 20)
        label = 'laced, both' if n == 'laced-right' else f'{n}: {side(n).view}'
        out += (f'<svg x="{x}" y="{y}" width="{cw}" height="{cw}" viewBox="{x} {y} {cw} {cw}">{draw(n, wr, 105)}</svg>'
                f'<text x="{x + 10}" y="{y + 22}" font-family="sans-serif" font-size="18">{label}</text>')
    h = cw * ((len(names) + cols - 1) // cols)
    (HERE / 'hand-proof.svg').write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="{cw * cols}" height="{h}">'
                                         f'<rect width="100%" height="100%" fill="#F7E5C1"/>{out}</svg>')
    print(HERE / 'hand-proof.svg')


if __name__ == '__main__': proof()
