"""Small helpers on top of story.py (timing untouched): end-of-scene looks, the cup resting on the floor,
the pushing leg as one tapered shape, and the --step switch."""
import math, sys
import story
from story import keys, cup_at, drops, splash, DESK_Y, EDGE, CAT_DX

story.EASE = 'smooth'
FLOOR_T = 2.67                       # the cup reaches the floor


def step_arg(default=4):
    if '--step' in sys.argv:
        i = sys.argv.index('--step'); n = int(sys.argv[i + 1]); del sys.argv[i:i + 2]
        return n
    return default


def ell(cx, cy, rx, ry=None):
    ry = ry or rx
    return f'M{cx-rx:.1f} {cy:.1f}a{rx:.1f} {ry:.1f} 0 1 0 {2*rx:.1f} 0a{rx:.1f} {ry:.1f} 0 1 0 {-2*rx:.1f} 0Z'


def state(t):
    s = story.state(t)
    # person: eyes to the floor first, then slowly up to the cat
    if t >= 2.3:
        s['lx'] = keys(t, (2.3, s['lx'] if t < 2.3 else .9), (2.45, .75), (2.95, .75), (3.3, 1.0))
        s['ly'] = keys(t, (2.3, .7), (2.5, 1.0), (2.95, 1.0), (3.3, .05))
    s['hturn'] = keys(t, (2.25, 0), (2.55, .9), (3.05, .9), (3.55, 1.0))
    s['hdown'] = keys(t, (2.25, .25), (2.55, 1.0), (3.05, 1.0), (3.55, .25))
    s['flat'] = keys(t, (3.0, 0), (3.45, 1))           # shock turns into a flat stare
    s['smug'] = keys(t, (2.85, 0), (3.3, 1))           # cat lifts its chin
    if t >= FLOOR_T:
        u = t - FLOOR_T
        hop = 46 * abs(math.sin(min(u, .3) / .3 * math.pi)) * max(0, 1 - u * 2.2) if u < .3 else 0
        s['cx'], s['cy'], s['cr'] = 884, 1742 - hop, keys(t, (FLOOR_T, 170), (2.95, 264))
    s['floor'] = t >= FLOOR_T
    return s


def leg(s, w0=104, w1=54, sx=None, sy=1072):
    """the pushing front leg: a tapered band out of the shoulder. -> (closed fill path, upper edge, lower edge)"""
    sx = 676 + CAT_DX if sx is None else sx
    px, py = s['px'], s['py']
    mx, my = (sx + px) / 2 + 8, (sy + py) / 2 + 30
    a, b = [], []
    for i in range(17):
        u = i / 16
        x = (1-u)**2 * sx + 2*u*(1-u) * mx + u*u * px
        y = (1-u)**2 * sy + 2*u*(1-u) * my + u*u * py
        dx = 2*(1-u)*(mx-sx) + 2*u*(px-mx); dy = 2*(1-u)*(my-sy) + 2*u*(py-my)
        n = math.hypot(dx, dy) or 1
        w = (w0 + (w1 - w0) * (u ** .6)) / 2
        a.append((x + dy/n*w, y - dx/n*w)); b.append((x - dy/n*w, y + dx/n*w))
    line = lambda p: 'M' + ' L'.join(f'{x:.1f} {y:.1f}' for x, y in p)
    return line(a + b[::-1]) + 'Z', line(a[4:]), line(b[4:])


def drop_path(sz):
    return f'M0 {-sz*1.7:.1f} C{sz*.6:.1f} {-sz*.6:.1f} {sz} {-sz*.1:.1f} {sz} {sz*.3:.1f} A{sz} {sz} 0 0 1 {-sz} {sz*.3:.1f} C{-sz} {-sz*.1:.1f} {-sz*.6:.1f} {-sz*.6:.1f} 0 {-sz*1.7:.1f}Z'
