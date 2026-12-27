"""Words leave a mouth, grow, and land as boards on a head. The hair flattens. A knock breaks one.

python3 words.py --words "A|LONG|TITLE" --times 0.4,1.1,1.8 --knock 3.4:1 --out words.html
--times  when each word leaves the lips, in seconds     --knock  time:word (word 0 is the first)
The output is one HTML file that plays in any browser. No packages needed."""
import argparse, json, math

FPS = 30
FONT = "'DIN Condensed','Oswald','Arial Narrow',sans-serif"
CX, FACE_Y, ROW, BIG_W, BIG_H = 540, 1180, 70, 750, 140

cl = lambda u, a=0, b=1: min(b, max(a, u))
lerp = lambda a, b, u: a + (b - a) * u
EASE = dict(lin=lambda u: u, io=lambda u: u * u * (3 - 2 * u), o=lambda u: 1 - (1 - u) ** 2,
            back=lambda u: 1 + 2.7 * (u - 1) ** 3 + 1.7 * (u - 1) ** 2)
ph = lambda t, a, b, e='io': EASE[e](cl((t - a) / (b - a)))


def kf(x, keys):
    """keys: [(time, tuple)], straight lines between them"""
    if x <= keys[0][0]: return keys[0][1]
    for (a, p), (b, q) in zip(keys, keys[1:]):
        if x <= b: return tuple(lerp(i, j, (x - a) / (b - a)) for i, j in zip(p, q))
    return keys[-1][1]


class Film:
    def __init__(self, words, times, knocks=(), flatten_at=3):
        assert len(words) == len(times), 'one time for every word'
        assert times == sorted(times), 'times must go up'
        self.words, self.out = words, times
        self.land = [t + .68 for t in times]               # grow .13, hold .23, round the cheek .20, drop .12
        self.knock = {i: t for t, i in knocks}             # word -> the moment the fist hits it
        for i, t in self.knock.items():
            assert 0 <= i < len(words) and t > self.land[i] + .4, 'a knock must come after its word has landed'
        self.flat_at = self.land[min(flatten_at, len(words)) - 1] + .066
        self.seconds = max(self.land + [t + .5 for t in self.knock.values()]) + 1.0

    # ---------------- the head takes the weight
    def landed(self, t):
        return sum(ph(t, a - .02, a + .06, 'o') for a in self.land)

    def face_y(self, t):
        y = FACE_Y + 18 * min(6, self.landed(t))
        for a in self.land:
            if 0 <= t - a < .1: y += 16 * math.sin(math.pi * (t - a) / .1)
        return y

    def squash(self, t):
        n = min(6, self.landed(t))
        return 1 + .02 * n, 1 - .025 * n

    def bottom(self, t):
        """the lowest board sits on the head, however squashed it is"""
        return self.face_y(t) + 225 - (560 if t < self.flat_at else 535) * self.squash(t)[1]

    # ---------------- the pile
    def row(self, t, i):
        """where board i rests: newer words push older ones up, broken ones let them fall"""
        up = sum(ph(t, self.out[j] + .36, self.out[j] + .58) for j in range(i + 1, len(self.words)))
        up -= sum(ph(t, at + .06, at + .26) for j, at in self.knock.items() if j > i)
        return CX + (-9, 8, -7, 10, -8, 7)[i % 6], self.bottom(t) - ROW / 2 - ROW * up

    def shake(self, t):
        for at in self.knock.values():
            if at <= t < at + .18:
                q = (t - at) / .18
                return 6 * math.sin(q * 40) * (1 - q), 7 * math.cos(q * 32) * (1 - q)
        return 0, 0

    def boards(self, t):
        o = []
        cy = self.face_y(t)
        last = max([a for a in self.land if a <= t], default=None)
        sx, sy = self.shake(t)
        for i, word in enumerate(self.words):
            d = t - self.out[i]
            if d < 0: continue
            side = -1 if i % 2 == 0 else 1
            cx, ry = self.row(t, i)
            if d >= .68:
                hit = self.knock.get(i)
                if hit is not None and t >= hit:
                    u = (t - hit - .06) / .42
                    if u < 0: o.append(board(cx + sx, ry + sy, 640, ROW, word) + crack(cx, ry))
                    elif u < 1: o.append(halves(cx, ry, 640, ROW, word, u))
                    continue
                tilt = 1.5 * math.sin((t - last) * 42) * max(0, 1 - (t - last) / .2) if last is not None else 0
                o.append(f'<g transform="rotate({tilt:.2f} {CX} {self.bottom(t):.0f})">{board(cx + sx, ry + sy, 640, ROW, word)}</g>')
            elif d < .13:                                  # out of the lips
                k = EASE['back'](d / .13)
                o.append(board(CX, lerp(cy + 150, cy + 372, k), max(60, lerp(170, BIG_W, k)), max(20, lerp(44, BIG_H, k)), word, side * 3 * k))
            elif d < .36:                                  # held big under the chin: time to read it
                o.append(board(CX, lerp(cy + 372, cy + 352, (d - .13) / .23), BIG_W, BIG_H, word, side * 3))
            elif d < .56:                                  # round the cheek
                x = (d - .36) / .2
                q = 2 * x * x if x < .5 else 1 - (-2 * x + 2) ** 2 / 2
                px = CX + side * 378
                x_, y_, w, h, r = kf(q, [(0, (CX, cy + 352, BIG_W, BIG_H, side * 3)), (.32, (px, cy + 130, 292, 128, side * 8)),
                                         (.62, (px, cy - 170, 292, 112, side * 5)), (1, (cx, ry - 50, 640, ROW, 0))])
                o.append(board(x_, y_, w, h, word, r))
            else:                                          # the drop
                o.append(board(cx, lerp(ry - 50, ry, ((d - .56) / .12) ** 3), 640, ROW, word))
        return ''.join(o)

    # ---------------- the fist: lift, hang, strike, stop, back
    def fist(self, t):
        rest, up = (120, 1760, 1, 1), (96, 868, 1.15, 1.15)
        for i, hit in self.knock.items():
            start = hit - .07 - .14 - .16
            if not start <= t < hit + .36: continue
            y = self.row(hit - .01, i)[1]
            down = (230, y, 1, 1)
            mix = lambda a, b, q: tuple(lerp(m, n, q) for m, n in zip(a, b))
            if t < hit - .21: p = mix(rest, up, EASE['o']((t - start) / .16))
            elif t < hit - .07: p = up
            elif t < hit: p = mix(up, down, 2 ** (10 * (t - hit + .07) / .07 - 10))
            elif t < hit + .06: p = (230, y, 1.18, .82)    # one frame or two squashed: the hit
            else: p = mix(down, rest, EASE['io']((t - hit - .06) / .30))
            x, y, kx, ky = p
            return (f'<path d="M-80 1920 L{x - 40:.0f} {y + 10:.0f}" stroke="#DDA075" stroke-width="66" stroke-linecap="round" fill="none"/>'
                    f'<rect x="{x - 46 * kx:.0f}" y="{y - 41 * ky:.0f}" width="{92 * kx:.0f}" height="{82 * ky:.0f}" rx="30" fill="#DDA075" stroke="#3A1424" stroke-width="7"/>')
        return ''

    # ---------------- a plain head to land on
    def head(self, t):
        kx, ky = self.squash(t)
        y = self.face_y(t)
        flat = t >= self.flat_at
        mouth = 14
        for a in self.out:
            if 0 <= t - a < .3: mouth = 14 + 40 * math.sin(math.pi * (t - a) / .3)
        hair = ('<rect x="-260" y="-312" width="520" height="104" rx="52" fill="#3A1424"/>' if flat else
                ''.join(f'<circle cx="{x}" cy="{yy}" r="66" fill="#3A1424"/>' for x, yy in ((-150, -180), (-100, -250), (0, -280), (100, -250), (150, -180))))
        eyes = ''.join(f'<circle cx="{s * 92}" cy="0" r="68" fill="#fff" stroke="#3A1424" stroke-width="11"/>'
                       f'<circle cx="{s * 92}" cy="{-30 if self.landed(t) else 0}" r="17" fill="#1E0B14"/>' for s in (-1, 1))
        return (f'<g transform="translate({CX} {y + 225:.0f}) scale({kx:.3f} {ky:.3f}) translate(0 -225)">'
                f'<ellipse rx="190" ry="225" fill="#DDA075"/>{hair}{eyes}<ellipse cy="150" rx="40" ry="{mouth / 2 + 4:.0f}" fill="#6B1F2A"/></g>')

    def frame(self, t):
        return f'<rect width="1080" height="1920" fill="#EE5F38"/>{self.head(t)}{self.boards(t)}{self.fist(t)}'

    def svg(self, t):
        return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1080 1920">{self.frame(t)}</svg>'


def board(cx, cy, w, h, word, rot=0):
    size = min(h * .84, 130)
    fit = f' textLength="{w - 34:.0f}" lengthAdjust="spacingAndGlyphs"' if len(word) * size * .48 > w - 34 else ''
    ins = min(6, h * .1)
    word = word.replace('&', '&amp;').replace('<', '&lt;')
    return (f'<g transform="translate({cx:.1f} {cy:.1f}) rotate({rot:.2f})"><rect x="{-w / 2:.0f}" y="{-h / 2:.0f}" width="{w:.0f}" height="{h:.0f}" rx="8" fill="#8E2A1E"/>'
            f'<rect x="{-w / 2 + ins:.0f}" y="{-h / 2 + ins:.0f}" width="{w - 2 * ins:.0f}" height="{h - 2 * ins:.0f}" rx="5" fill="none" stroke="#FAF3E3" stroke-width="3.5" stroke-dasharray="13 9"/>'
            f'<text y="{size * .34:.0f}" font-family="{FONT}" font-weight="900" font-size="{size:.0f}" text-anchor="middle" fill="#FFF0DA"{fit}>{word}</text></g>')


def crack(cx, cy):
    return f'<path d="M{cx - 14} {cy - 40} L{cx + 14} {cy - 14} L{cx - 14} {cy + 12} L{cx + 14} {cy + 40}" fill="none" stroke="#fff" stroke-width="10"/>'


def halves(cx, cy, w, h, word, u):
    """broken on a jagged line: the left half spins away, the right half fades"""
    o = []
    whole = board(cx, cy, w, h, word)
    for side in (-1, 1):
        zig = ' '.join(f'L{cx + (16 if k % 2 else -16):.0f} {cy - h / 2 - 4 + (h + 8) * k / 3:.0f}' for k in range(4))
        edge = cx + side * (w / 2 + 4)
        name = f'h{int(cy)}{"l" if side < 0 else "r"}{int(u * 1000)}'
        piece = f'<clipPath id="{name}"><path d="M{edge} {cy - h / 2 - 4} {zig} L{edge} {cy + h / 2 + 4}Z"/></clipPath><g clip-path="url(#{name})">{whole}</g>'
        if side < 0:
            o.append(f'<g transform="translate({-520 * u:.0f} {-90 * math.sin(math.pi * u) + 520 * u * u:.0f}) rotate({-200 * u:.0f} {cx - w / 4:.0f} {cy:.0f})">{piece}</g>')
        else:
            o.append(f'<g transform="translate({26 * u:.0f} {150 * u * u:.0f}) rotate({38 * u:.0f} {cx + w / 4:.0f} {cy:.0f})" opacity="{cl(1 - u * 1.8):.2f}">{piece}</g>')
    return ''.join(o)


def page(film):
    frames = [film.frame(i / FPS) for i in range(int(film.seconds * FPS))]
    data = json.dumps(frames).replace('</', '<\\/')
    return ('<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Word boards</title>'
            '<body style="margin:0;background:#111;display:grid;place-items:center;height:100vh"><svg id="s" viewBox="0 0 1080 1920" style="height:100vh;max-width:100vw"></svg>'
            f'<script>const F={data};let a=performance.now();(function go(n){{document.getElementById("s").innerHTML=F[Math.floor((n-a)/1000*{FPS})%F.length];requestAnimationFrame(go)}})(a)</script>')


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--words', required=True, help='words or short pieces, split by |')
    ap.add_argument('--times', required=True, help='seconds each one leaves the lips, split by ,')
    ap.add_argument('--knock', action='append', default=[], help='time:word, may be given more than once')
    ap.add_argument('--flatten-at', type=int, default=3, help='the hair flattens when this many boards have landed')
    ap.add_argument('--out', default='words.html')
    ap.add_argument('--still', action='append', default=[], type=float, help='also write one SVG at this second')
    a = ap.parse_args(argv)
    knocks = [(float(k.split(':')[0]), int(k.split(':')[1])) for k in a.knock]
    film = Film(a.words.split('|'), [float(x) for x in a.times.split(',')], knocks, a.flatten_at)
    open(a.out, 'w').write(page(film))
    for t in a.still:
        open(f'{a.out.rsplit(".", 1)[0]}-{t:g}.svg', 'w').write(film.svg(t))
    print(a.out, f'{film.seconds:.1f} s', f'{len(film.words)} boards', f'{len(film.knock)} knocks')


if __name__ == '__main__':
    main()
