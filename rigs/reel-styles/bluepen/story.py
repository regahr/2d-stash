"""What happens at time t (0..4 s). Positions in the 1080x1920 picture. No randomness. Also shoots the SVG with headless Chromium."""
import argparse, glob, math, os, shutil, subprocess, tempfile  # one browser at a time: draw.py keeps its state in globals
from concurrent.futures import ThreadPoolExecutor

DESK_Y, EDGE = 1238, 872          # desk top line, right end of the desk
CAT_DX = -28                      # the cat sits a little left of the first stills, to leave room for the cup
EASE = 'smooth'                   # how this style moves between poses: 'snap', 'loose' or 'float'; draw.py sets it


def _ease(u, kind):
    if kind == 'snap':            # quick, goes a little past, settles
        u = min(1, u * 1.18); c = 1.5
        return 1 + (c + 1) * (u - 1) ** 3 + c * (u - 1) ** 2
    if kind == 'loose':           # soft start, a small late swing
        return u * u * (3 - 2 * u) + .06 * math.sin(math.pi * u) * u
    if kind == 'float':
        return u * u * u * (u * (6 * u - 15) + 10)
    return u * u * (3 - 2 * u)


def keys(t, *ks, e='smooth'):
    """(time, value) keys, eased between them"""
    if t <= ks[0][0]: return ks[0][1]
    for (a, va), (b, vb) in zip(ks, ks[1:]):
        if t <= b:
            return va + (vb - va) * _ease((t - a) / (b - a), e)
    return ks[-1][1]


def clamp(v, a=-1, b=1): return max(a, min(b, v))


def cup_at(t):
    """centre and turn of the cup: two pushes with a stop, then a real fall"""
    if t <= 2.2:
        cx = keys(t, (.8, 785), (1.3, 815), (1.6, 815), (2.2, 862))
        cy = keys(t, (1.6, 1154), (2.2, 1162))
        cr = keys(t, (.8, 0), (.98, 5), (1.3, 0), (1.75, 0), (2.2, 18))
    else:
        u = t - 2.2
        cx = 862 + 410 * min(u, .1) - 30 * max(0, u - .1)
        cy = 1162 + 130 * u + 2500 * u * u
        cr = 18 + 260 * u + 250 * u * u
    return cx, cy, cr


def state(t):
    a = lambda *ks: keys(t, *ks, e=EASE)
    s = {}
    typing = keys(t, (0, 1), (1.9, 1), (2.15, 0))
    s['bob'] = 4 * math.sin(t * 2 * math.pi * 3) * typing        # typing, in the shoulders
    # the person: the eyes move first, then the head
    s['lx'] = clamp(a((2.16, -.05), (2.27, .95), (2.85, .95), (3.45, .8)))
    s['ly'] = clamp(a((2.16, .85), (2.27, .6), (2.5, 1), (2.82, 1), (3.45, .45)))
    s['hturn'] = a((2.25, 0), (2.5, 1), (3.0, 1), (3.8, .65))
    s['hdown'] = a((2.25, .55), (2.5, .85), (3.0, .85), (3.8, .4))
    s['shock'] = max(0, a((2.16, 0), (2.29, 1), (2.9, 1), (3.55, .45)))
    s['mark'] = max(0, keys(t, (2.19, 0), (2.29, 1), (2.75, 1), (2.9, 0), e=EASE))
    # the cat: turns to the person, half blinks slowly, pushes, is pleased
    s['turn'] = a((.1, .25), (.55, -1), (2.85, -1), (3.3, -.25))
    s['lid'] = clamp(keys(t, (0, .34), (.55, .4), (.95, .8), (1.15, .8), (1.55, .48), (3.18, .48), (3.32, 1), (3.44, 1), (3.62, .55)), 0, 1)
    s['pleased'] = keys(t, (0, .25), (2.2, .25), (2.6, 1))
    # paw (the front leg nearest the cup); goes back down after the drop
    s['px'] = keys(t, (.5, 672), (.8, 687), (1.3, 717), (1.6, 717), (2.2, 775), (2.3, 855), (2.6, 849), (3.1, 672), e='loose' if EASE == 'loose' else 'smooth')
    s['py'] = keys(t, (.5, 1208), (.8, 1150), (1.6, 1150), (2.2, 1111), (2.3, 1106), (2.6, 1110), (3.1, 1208))
    s['cx'], s['cy'], s['cr'] = cup_at(t)
    # flying coffee: seconds since it left the cup (None = none yet)
    s['spill'] = t - 2.18 if t > 2.18 else None
    return s


def mouth_of_cup(s):
    a = math.radians(s['cr'])
    return s['cx'] + 82 * math.sin(a), s['cy'] - 82 * math.cos(a)


def splash(s, loose=False):
    """the slosh of coffee leaving the cup, as an SVG path ('' when there is none)"""
    u = s['spill']
    if u is None or u > .3: return ''
    k = min(1, u / .11)
    q = max(.35, 1 - 3 * max(0, u - .14))                  # it shortens as the cup empties
    x, y = mouth_of_cup(s)
    turn = math.radians(s['cr'] - 45)
    def P(dx, dy, grow=True):
        a = turn if not grow else turn * .3                # the foot stays on the rim, the tongue leans less than the cup
        g = k * q if grow else 1
        dx, dy = dx * g, dy * g
        return f'{x + dx * math.cos(a) - dy * math.sin(a):.0f} {y + dx * math.sin(a) + dy * math.cos(a):.0f}'
    def C(a, b, c): return f'C{P(*a)} {P(*b)} {P(*c)} '
    if not loose:
        return (f'M{P(-54, -48, False)} ' + C((-108, -78), (-136, -150), (-104, -196)) + C((-78, -232), (-28, -222), (-30, -184))
                + C((-32, -152), (-66, -158), (-54, -130)) + C((-42, -100), (-4, -138), (26, -116)) + C((54, -94), (34, -68), (46, -44))
                + f'C{P(62, -20)} {P(58, 14)} {P(46, 42, False)}Z')
    d = (f'M{P(-54, -48, False)} ' + C((-96, -74), (-106, -124), (-86, -150)) + C((-68, -170), (-46, -154), (-56, -134))
         + C((-70, -104), (-34, -96), (-16, -124)) + C((2, -156), (34, -142), (20, -112)) + C((12, -90), (30, -80), (42, -58))
         + f'C{P(58, -30)} {P(58, 12)} {P(46, 42, False)}Z')
    for bx, by, r in ((-116, -198, 22), (-60, -214, 13), (36, -178, 17), (-134, -150, 10)):
        r *= k * q
        if r > 1: d += f' M{x + bx * k - r:.0f} {y + by * k:.0f} a{r:.0f} {r:.0f} 0 1 0 {2 * r:.0f} 0 a{r:.0f} {r:.0f} 0 1 0 {-2 * r:.0f} 0Z'
    return d


def drops(s):
    """(x, y, size, angle) of the loose coffee in the air"""
    u = s['spill']
    if u is None or u > .72: return []
    out = []
    w = max(0, u - .11); k = min(1, u / .11)
    for ox, oy, vx, vy, sz in ((-108, -172, -240, -700, 19), (-36, -250, -90, -900, 14), (44, -196, 60, -650, 17), (-150, -88, -330, -420, 14),
                               (48, -66, 120, -250, 12), (-90, -240, -200, -950, 9), (20, -40, 90, -100, 9)):
        x = 960 + ox * k + vx * w
        y = 1138 + oy * k + vy * w + 6500 * w * w + 400 * w
        ang = math.degrees(math.atan2(-oy - (13000 * w + vy + 400 if w else 0), -ox)) - 90 if not w else math.degrees(math.atan2(13000 * w + vy + 400, vx)) + 90
        out.append((x, y, sz, ang))
    # a trail that leaves the mouth of the cup as it falls
    for born, sz, side in ((.16, 17, -44), (.21, 12, 10), (.27, 15, -20)):
        if u > born:
            bx, by, br = cup_at(2.18 + born)
            mx, my = mouth_of_cup({'cx': bx, 'cy': by, 'cr': br})
            a = u - born
            out.append((min(1040, mx) + side + side * a, my + 500 * a + 5200 * a * a, sz, 180))
    return out


def run(picture):
    """picture(t) -> a full <svg> of 1080x1920"""
    ap = argparse.ArgumentParser()
    ap.add_argument('--t', type=float, default=2.3)
    ap.add_argument('--out', default='still.png')
    ap.add_argument('--all', metavar='DIR', help='draw the 120 pictures into DIR')
    ap.add_argument('--from', dest='a', type=int, default=0)
    ap.add_argument('--to', type=int, default=120)
    ap.add_argument('--svg', action='store_true', help='also keep the .svg next to the png')
    args = ap.parse_args()
    shell = sorted(glob.glob(os.path.expanduser('~/Library/Caches/ms-playwright/chromium_headless_shell-*/*/*headless*shell*')))[-1]

    def shoot(job):
        t, out = job
        out = os.path.abspath(out)
        tmp = tempfile.mkdtemp(prefix='shot-')
        try:
            html = os.path.join(tmp, 'p.html')
            svg = picture(t)
            with open(html, 'w') as f: f.write('<body style="margin:0;overflow:hidden">' + svg)
            if args.svg:
                with open(os.path.splitext(out)[0] + '.svg', 'w') as f: f.write(svg)
            subprocess.run([shell, '--window-size=1080,1920', '--hide-scrollbars', '--force-device-scale-factor=1',
                            f'--user-data-dir={tmp}/u', f'--screenshot={out}', 'file://' + html], check=True, timeout=50, capture_output=True)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    if args.all:
        os.makedirs(args.all, exist_ok=True)
        with ThreadPoolExecutor(1) as ex:
            done = {}                         # redrawn every 4th frame (about 8 a second): the frames between are copies
            for i in range(args.a, args.to):
                k, out = i // 4 * 4, os.path.join(args.all, f'{i:03d}.png')
                if k not in done: shoot((k / 30, out)); done[k] = out
                else: shutil.copy(done[k], out)
    else:
        shoot((args.t, args.out))
