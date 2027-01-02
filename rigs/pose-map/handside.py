"""Which side of a hand we see and where its thumb is: the rule of README.md, "Palms first".

In:  hand ('right'/'left' of the PERSON), f (wrist to knuckles), n (out of the palm), both 3D or words.
Out: t (thumb side), view (palm / back / edge-thumb / edge-little), chir (the mirror for our drawings, which all use
     "fingers -y, thumb -x"), ang (0 = fingers up, 90 = to picture right), and a 3D hand of 21 joints.
Axes: x = right in the picture, y = UP, z = toward the viewer. Picture pixels have y DOWN (see project()).
Never choose a mirror by eye: hand + f + n go in, the rest is computed.
python3 handside.py  runs the tests."""
import math

WORDS = {'to us': (0, 0, 1), 'away': (0, 0, -1), 'to own body': (0, 0, -1), 'up': (0, 1, 0), 'down': (0, -1, 0),
         'picture right': (1, 0, 0), 'picture left': (-1, 0, 0)}


def vec(w, hand):
    if isinstance(w, str):
        if w in ('to own thigh', 'to midline'):          # a person's right hand is on the picture's left
            return (1, 0, 0) if hand == 'right' else (-1, 0, 0)
        w = WORDS[w]
    return unit(w)


def unit(v):
    d = math.sqrt(sum(c * c for c in v)) or 1
    return tuple(c / d for c in v)


def cross(a, b): return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])
def dot(a, b): return sum(x * y for x, y in zip(a, b))
def cross2(a, b): return a[0] * b[1] - a[1] * b[0]


def screen(v, elev=0.0):
    """3D direction -> (right, UP) as a camera looking down by `elev` degrees sees it"""
    e = math.radians(elev)
    return (v[0], v[1] * math.cos(e) - v[2] * math.sin(e))


def depth(v, elev=0.0):
    e = math.radians(elev)
    return v[1] * math.sin(e) + v[2] * math.cos(e)


def from_angle(ang):
    """screen angle (0 = up, 90 = right) -> f in the picture plane"""
    a = math.radians(ang)
    return (math.sin(a), math.cos(a), 0.0)


# ---------------------------------------------------------------- the 3D hand. a = toward thumb, b = along f, c = out of the palm.
# Units: one hand length (wrist to middle tip).
ROOT = {'index': (.19, .48), 'middle': (.04, .50), 'ring': (-.09, .47), 'little': (-.21, .42)}
BONE = {'index': (.22, .14, .11), 'middle': (.25, .16, .11), 'ring': (.23, .15, .11), 'little': (.18, .11, .10)}
THUMB = {'flat': ((.14, .12, 0), (.28, .27, .02), (.36, .40, .03), (.40, .52, .04)),
         'loose': ((.14, .12, .02), (.25, .28, .08), (.28, .42, .13), (.29, .54, .16)),
         'fist': ((.15, .12, .02), (.27, .30, .14), (.20, .45, .27), (.08, .51, .33)),
         'pinch': ((.15, .12, .04), (.28, .30, .12), (.28, .47, .23), (.21, .62, .31)),
         'grip': ((.15, .12, .02), (.29, .29, .12), (.27, .44, .24), (.18, .55, .32))}
CURL = {'flat': (0, 0, 0), 'loose': (18, 28, 18), 'fist': (80, 100, 70), 'grip': (60, 85, 55)}
FINGERS = ('index', 'middle', 'ring', 'little')


def hand_local(pose):
    """21 points (a, b, c) in OpenPose order: wrist, thumb, index, middle, ring, little"""
    pts = [(0.0, 0.0, 0.0)] + list(THUMB[pose])
    for name in FINGERS:
        curl = CURL['fist' if pose == 'pinch' and name != 'index' else 'loose' if pose == 'pinch' else pose]
        if pose == 'pinch' and name == 'index': curl = (32, 38, 30)
        a, b = ROOT[name]
        c, turn = 0.0, 0.0
        pts.append((a, b, c))
        for bone, k in zip(BONE[name], curl):
            turn += math.radians(k)
            b, c = b + bone * math.cos(turn), c + bone * math.sin(turn)
            a_ = a * (1.0 if pose != 'flat' else 1.12)          # a flat hand spreads a little
            pts.append((a_, b, c))
    return pts


class Side:
    def __init__(s, hand, f, n, elev=0.0):
        assert hand in ('right', 'left'), hand
        s.hand, s.elev = hand, elev
        s.f = vec(f, hand) if not isinstance(f, (int, float)) else from_angle(f)
        n = vec(n, hand)
        k = dot(n, s.f)
        s.n = unit(tuple(a - k * b for a, b in zip(n, s.f)))          # n square to f
        s.t = cross(s.f, s.n) if hand == 'right' else cross(s.n, s.f)
        see = depth(s.n, elev)
        s.view = 'palm' if see > .35 else 'back' if see < -.35 else 'edge-thumb' if depth(s.t, elev) > 0 else 'edge-little'
        fs = screen(s.f, elev)
        other = screen(s.n if s.view.startswith('edge') else s.t, elev)          # edge: the mirror follows the palm side
        s.chir = 1 if cross2(fs, other) > 0 else -1
        s.ang = math.degrees(math.atan2(fs[0], fs[1]))

    def joints3d(s, pose):
        return [tuple(a * t + b * f + c * n for t, f, n in zip(s.t, s.f, s.n)) for a, b, c in hand_local(pose)]

    def project(s, wrist_px, H, pose):
        """the 21 joints in picture pixels (y DOWN), wrist at wrist_px, H = hand length in pixels"""
        out = []
        for p in s.joints3d(pose):
            x, up = screen(p, s.elev)
            out.append((wrist_px[0] + x * H, wrist_px[1] - up * H))
        return out


# ---------------------------------------------------------------- tests
def _test():
    s = Side('right', 'up', 'to us')
    assert s.t[0] > .99 and s.view == 'palm' and s.chir == -1          # thumb on the right of the picture, toward the face
    l = Side('left', 'up', 'to us')
    assert l.t[0] < -.99 and l.view == 'palm' and l.chir == 1
    # both palms to us: each thumb toward the face (the face is between them)
    assert s.t[0] > 0 > l.t[0]
    # arms hang, palms backward: backs to us, thumbs toward the body
    r, l = Side('right', 'down', 'away'), Side('left', 'down', 'away')
    assert r.view == l.view == 'back' and r.t[0] > .99 and l.t[0] < -.99
    # palms on the thighs: both thumbs in front
    r, l = Side('right', 'down', 'to own thigh'), Side('left', 'down', 'to own thigh')
    assert r.t[2] > .99 and l.t[2] > .99 and r.view == l.view == 'edge-thumb'
    # after projection to pixels (y down). Right hand, fingers up, palm to us, wrist at (500, 800)
    for hand, side in (('right', 1), ('left', -1)):
        for pose in ('flat', 'loose', 'fist', 'pinch', 'grip'):
            p = Side(hand, 'up', 'to us').project((500, 800), 400, pose)
            assert len(p) == 21 and p[9][1] < 800 - 150, 'knuckles must be ABOVE the wrist in pixels'
            assert (p[2][0] - 500) * side > 60 and (p[5][0] - 500) * side > 0 > (p[17][0] - 500) * side, (hand, pose)
        q = Side(hand, 'down', 'away').project((500, 200), 400, 'flat')
        assert q[12][1] > 200 + 300 and (q[4][0] - 500) * side > 0, 'hanging hand: fingers below, thumb toward the body'
    # a table hand seen from a little above: back, thumb far (higher in the picture) than the little finger
    d = Side('right', 'picture right', 'down', elev=25)
    p = d.project((0, 0), 100, 'flat')
    assert d.view == 'back' and p[2][1] < p[17][1]
    print('handside: tests pass')


if __name__ == '__main__':
    _test()
