"""Does he stay inside the picture? How far right and up he reaches, picture by picture, from the numbers only (stage C, the storm side).
python3 checks/reach.py [FIRST LAST]      picture numbers; the safe box is x 0..1080, y 0..1920"""
import math, os, sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import act2 as F
import hiker as K

H = F.H


def reach(n):
    """(right-most x, top-most y) of his parts and joints on the 1080 x 1920 picture."""
    T = n / 30; c = F.cam(T); P = F.pose_for(T)[0]; fr, _, J = K.solve(P)
    pts = [f.p for f in fr.values() if hasattr(f, "s") and min(f.s) > .01] + [q for q in J.values() if isinstance(q, tuple)]
    right, left, top = 0., 1080., 1920.
    for q in pts:
        a = c.at(q)
        if not a: continue
        right = max(right, a[0]); left = min(left, a[0]); top = min(top, a[1])
    return left, right, top


if __name__ == "__main__":
    lo, hi = (int(x) for x in sys.argv[1:3]) if len(sys.argv) > 2 else (270, 1062)
    rows = [(n, *reach(n)) for n in range(lo, hi)]
    out = [(n, int(l), int(r)) for n, l, r, t in rows if l < 0 or r > 1080]
    print("furthest left %d, right %d, highest %d" % (min(r[1] for r in rows), max(r[2] for r in rows), min(r[3] for r in rows)))
    print("pictures with a part or joint outside the sides:", len(out), out[:8])
