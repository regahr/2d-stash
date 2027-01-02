"""One hand with its forearm, from the rule: which hand, where the fingers go (f), where the palm looks (n), how it curls.

draw  the OpenPose control picture for ControlNet (the hand large in the middle of the picture):
  uv run --no-project --with numpy --with opencv-python-headless python hand_control.py draw \
      --hand right --f up --n "to us" --curl fist -o hand.png
read  a finished photo back and say PASS or FAIL by the rule:
  uv run --no-project --with rtmlib --with onnxruntime --with opencv-python-headless --with numpy python hand_control.py read \
      photo.jpg --hand right --f up --n "to us" --curl fist

--hand is the PERSON's right or left. --f and --n take a word (up, down, "to us", away, "to own body", "to own thigh",
"picture left", "picture right") or "x,y,z" (x right, y up, z toward the viewer). --f also takes a screen angle
(0 up, 90 picture right). --elev 25 = the camera looks down a little (a hand on a table).

PASS only means the thumb is on the side the rule says. Back or palm, and whether the hand does the thing, is yours to
look at: a fist showing its fingertips is not the back of a hand."""
import argparse, math, sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from handside import Side, cross2

SIZE = 1024


def word(v):
    if ',' in v: return tuple(float(c) for c in v.split(','))
    try: return float(v)
    except ValueError: return v


def side_of(a):
    n = word(a.n)
    return Side(a.hand, word(a.f), n, a.elev)


def draw(a):
    import cv2, numpy as np
    import skeleton
    s = side_of(a)
    J = np.array(s.project((0, 0), 1.0, a.curl))
    lo, hi = J.min(axis=0), J.max(axis=0)
    hand = 460 / float(max(hi - lo))          # the hand fills 460 of 1024 pixels
    J = J * hand + (SIZE / 2 - (lo + hi) / 2 * hand)
    ang = math.radians(a.arm if a.arm is not None else s.ang)
    back = np.array((-math.sin(ang), math.cos(ang)))          # from the wrist back to the elbow, pixels
    pts, ok = np.zeros((134, 2)), np.zeros(134, bool)
    elbow, wrist, base = (3, 4, 113) if a.hand == 'right' else (6, 7, 92)
    pts[wrist], pts[elbow] = J[0], J[0] + back * hand * 1.4
    pts[base:base + 21] = J
    ok[[elbow, wrist]] = True
    ok[base:base + 21] = True
    cv2.imwrite(a.out, skeleton.draw(pts, ok, SIZE, SIZE)[..., ::-1])
    print(f'{a.out}: {a.hand} hand, we see the {s.view}, thumb side {tuple(round(float(c), 2) + 0 for c in s.t)}')


def read(a):
    import cv2
    from rtmlib import Wholebody
    s = side_of(a)
    J = s.project((0, 0), 1.0, a.curl)
    want = cross2((J[9][0], -J[9][1]), (J[2][0], -J[2][1]))          # middle knuckle against thumb knuckle: a fist's tip can cross over
    if abs(want) < .02:
        print('FAIL: this hold puts the thumb in line with the hand, a photo cannot be judged by it'); return 2
    net = Wholebody(to_openpose=True, mode='performance', backend='onnxruntime', device='cpu')
    worst = 0
    for f in a.photo:
        im = cv2.imread(f)
        if im is None: print(f'FAIL {f}: cannot open'); worst = 2; continue
        k = 1216 / max(im.shape[:2])
        P, S = net(cv2.resize(im, (round(im.shape[1] * k), round(im.shape[0] * k))))
        if not len(P): print(f'FAIL {f}: nobody found'); worst = 2; continue
        i = max(range(len(P)), key=lambda i: S[i][92:134].sum())
        p, sc = P[i], S[i]
        blocks = [b for b in (92, 113) if sc[b:b + 21].mean() > 4]          # lower is a guessed hand
        wr = 4 if a.hand == 'right' else 7          # the body reader knows the person's right from left
        if sc[wr] > 4:
            blocks = [b for b in blocks if math.dist(p[b], p[wr]) < 80]
        if not blocks: print(f'FAIL {f}: the {a.hand} hand cannot be read'); worst = 2; continue
        b = max(blocks, key=lambda b: sc[b:b + 21].mean())
        up = lambda j: (p[b + j][0] - p[b][0], p[b][1] - p[b + j][1])
        if cross2(up(9), up(2)) * want > 0:
            print(f'PASS {f}: thumb on the right side. Now look: is it the {s.view}, and does the hand do the thing?')
        else:
            print(f'FAIL {f}: thumb on the wrong side, throw it away'); worst = 2
    return worst


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('what', choices=('draw', 'read'))
    ap.add_argument('photo', nargs='*')
    ap.add_argument('--hand', choices=('right', 'left'), required=True)
    ap.add_argument('--f', required=True)
    ap.add_argument('--n', required=True)
    ap.add_argument('--curl', choices=('flat', 'loose', 'fist', 'pinch', 'grip'), default='loose')
    ap.add_argument('--elev', type=float, default=0.0)
    ap.add_argument('--arm', type=float, help='screen angle of the forearm, elbow to wrist. Default: straight on from the hand')
    ap.add_argument('-o', '--out', default='hand-control.png')
    a = ap.parse_args()
    if a.what == 'draw': return draw(a)
    if not a.photo: ap.error('read needs a photo')
    return read(a)


if __name__ == '__main__': sys.exit(main())
