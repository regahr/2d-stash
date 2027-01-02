"""The coffee, with the shape language and timing of samples/oldcartoon: a short wide slosh sitting in the whole
mouth of the cup with three rounded bumps, a few separate drops, and only drops once the cup has fallen."""
import math
import numpy as np
from story import drops, mouth_of_cup


def _smooth(p, n=10):
    p = np.array(p, float); N = len(p); out = []
    for i in range(N):
        a, b, c, d = (p[(i + k - 1) % N] for k in range(4))
        for j in range(n):
            s = j / n
            out.append(.5 * (2*b + (c-a)*s + (2*a-5*b+4*c-d)*s*s + (3*b-a-3*c+d)*s**3))
    return np.array(out, np.float32)


def _circle(x, y, r):
    a = np.linspace(0, 2 * np.pi, 24, endpoint=False)
    return np.stack([x + r * np.cos(a), y + r * np.sin(a)], 1).astype(np.float32)


def _drop(x, y, sz, ang):
    """round drop with a short soft tail; ang 0 = tail up"""
    r = sz * 1.1; a = math.radians(ang)
    p = [(0, -r * 1.55), (r * .7, -r * .65), (r, r * .2), (r * .6, r), (0, r * 1.2), (-r * .6, r), (-r, r * .2), (-r * .7, -r * .65)]
    return _smooth([(x + u * math.cos(a) - v * math.sin(a), y + u * math.sin(a) + v * math.cos(a)) for u, v in p], 5)


def coffee_shapes(s):
    """(slosh outline or None, [drop outlines])"""
    u = s['spill']
    if u is None: return None, []
    if u <= .3:
        k = min(1, u / .11)
        g = k * max(.35, 1 - 3 * max(0, u - .14))          # oldcartoon: grows at once, then shortens as the cup empties
        if g > .12:
            mx, my = mouth_of_cup(s)
            r = math.radians(s['cr']); ax, ay = math.cos(r), math.sin(r); ux, uy = ay, -ax
            w = .75 + .25 * g
            # the foot is the rim itself (it turns with the cup); the slosh stands upright on it, as wide as the rim
            foot = lambda a, b=0: (mx + a * ax - b * ay, my + a * ay + b * ax)
            up = lambda x, y: (mx + x * (.6 + .4 * g), my + y * g)
            blob = _smooth([foot(-72), up(-86, -62), up(-100, -100), up(-82, -122), up(-56, -104), up(-40, -102), up(-32, -156), up(-8, -174),
                            up(16, -156), up(18, -108), up(32, -96), up(52, -122), up(74, -108), up(80, -68), up(74, -18), foot(72), foot(34, 16), foot(-34, 16)])
            out = []
            for x, y, rr in ((-118, -156, 15), (-70, -182, 10), (-8, -222, 17), (42, -178, 10), (68, -160, 11)):
                px, py = up(x, y); px = min(px, 1046)
                back = math.degrees(math.atan2(my - py, mx - px)) - 90           # the tail looks back at the mouth
                out.append(_drop(px, py, rr * (.5 + .5 * g), back + 180))
            return blob, out
        return None, []
    return None, [_drop(x, y, sz, a) for x, y, sz, a in drops(s) if -40 < x < 1060 and y < 1900][-6:]
