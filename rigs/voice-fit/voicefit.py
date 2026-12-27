"""Fit a picture to real voices without redrawing it, and cut takes at quiet points. Standard library only
(ffmpeg is used only to read files that are not 16 bit WAV).

The idea: the picture was timed with placeholder voices ("old" seconds). The real voices have other lengths ("new"
seconds). One piecewise-straight map takes a second of the new film to a second of the old film, so every picture key
follows the voices. Lines are pinned start to start and end to end. The gaps between them are set by hand, in seconds."""
import array, shutil, subprocess, wave
from bisect import bisect_right


def piecewise(x, knots, i=0, j=1):
    """knots: [(new, old)] going up. i, j pick the direction. Past the ends it keeps running at speed 1."""
    keys = [k[i] for k in knots]
    n = bisect_right(keys, x)
    if n == 0: return knots[0][j] + x - knots[0][i]
    if n == len(knots): return knots[-1][j] + x - knots[-1][i]
    p, q = knots[n - 1], knots[n]
    return p[j] + (q[j] - p[j]) * (x - p[i]) / (q[i] - p[i])


class TimeMap:
    """slowest, fastest: how far the picture may run from its own speed inside a gap (1.0 = as drawn)"""

    def __init__(self, slowest=.5, fastest=2.5):
        self.knots = [(0.0, 0.0)]
        self.slowest, self.fastest = slowest, fastest
        self.notes = []

    @property
    def now(self):
        return self.knots[-1][0]

    def line(self, new_len, old_start, old_end, inner=()):
        """a spoken line: new_len seconds now, old_start..old_end in the old picture.
        inner: [(new seconds from the line start, old second)] to pin single words."""
        start = self.now
        for n, o in inner:
            self.knots.append((start + n, o))
        self.knots.append((start + new_len, old_end))
        assert abs(self.knots[-len(inner) - 2][1] - old_start) < 1e-6, 'the line must start where the gap before it ended'
        return start

    def gap(self, old_to, new_len, name=''):
        """the quiet stretch up to old second old_to becomes new_len seconds. If that would make the picture crawl,
        the end of the line before is given to the gap too (mouths follow the voice, not this clock)."""
        new, old = self.knots[-1]
        length = old_to - old
        assert new_len > 0 and length > 0, (name, 'a gap needs a length')
        if length / new_len < self.slowest and len(self.knots) > 1:
            before_new, before_old = self.knots[-2]
            # solve (old_to - a) = slowest * new_len, but keep the line before above the same speed
            a = max(old_to - self.slowest * new_len, before_old + self.slowest * (new - before_new))
            if a < old:
                self.knots[-1] = (new, a)
        speed = (old_to - self.knots[-1][1]) / new_len
        if not self.slowest - 1e-6 <= speed <= self.fastest + 1e-6:
            self.notes.append(f'{name or "gap"}: the picture runs at {speed:.2f}x')
        self.knots.append((new + new_len, old_to))

    def old_of(self, new):
        """the film second being drawn -> the second of the old picture"""
        return piecewise(new, self.knots, 0, 1)

    def new_of(self, old):
        """a sound or event of the old picture -> its second in the new film"""
        return piecewise(old, self.knots, 1, 0)


# ---------------------------------------------------------------- cutting takes at quiet points
def read(path, rate=48000):
    """mono 16 bit samples"""
    if str(path).endswith('.wav'):
        with wave.open(str(path)) as w:
            if w.getsampwidth() == 2 and w.getframerate() == rate and w.getnchannels() == 1:
                return array.array('h', w.readframes(w.getnframes()))
    assert shutil.which('ffmpeg'), 'ffmpeg is needed to read ' + str(path)
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(path), '-ac', '1', '-ar', str(rate), '-f', 's16le', '-'],
                         capture_output=True, check=True).stdout
    return array.array('h', raw)


def write(path, samples, rate=48000):
    with wave.open(str(path), 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(rate)
        w.writeframes(array.array('h', (max(-32768, min(32767, int(x))) for x in samples)).tobytes())


def rms(a, i, n):
    s = a[max(0, i):i + n]
    return (sum(x * x for x in s) / len(s)) ** .5 if s else 0.0


def voiced(a, t0, t1, rate=48000, floor_db=-45, hole=.09):
    """[start, end] seconds of the sound inside t0..t1: 5 ms blocks above the floor, short holes closed"""
    step, floor = rate // 200, 32768 * 10 ** (floor_db / 20)
    out = []
    for i in range(int(t0 * rate), min(len(a), int(t1 * rate)), step):
        if rms(a, i, step) <= floor: continue
        s, e = i / rate, (i + step) / rate
        if out and s - out[-1][1] <= hole: out[-1][1] = e
        else: out.append([s, e])
    return out


def quietest(a, t, half=.1, rate=48000):
    """the quietest 10 ms moment near second t"""
    step = rate // 200
    return min(range(int((t - half) * rate), int((t + half) * rate), step // 5), key=lambda i: rms(a, i - step, 2 * step)) / rate


def fade(s, head, tail, rate=48000):
    n = len(s)
    for i in range(min(int(head * rate), n)): s[i] *= i / (head * rate)
    for i in range(min(int(tail * rate), n)): s[n - 1 - i] *= i / (tail * rate)


def cut(a, window, splits=(), rate=48000):
    """window: (from, to) seconds of one line in the take. splits: [(about second, how far to look, joined)].
    joined=True: the two pieces continue each other (no fade between them, nothing lost).
    -> [(start second in the take, samples)]"""
    spans = voiced(a, *window, rate=rate)
    assert spans, f'nothing above the floor in {window}'
    first = max(window[0], spans[0][0] - .02)
    last = min(window[1], spans[-1][1] + .07, len(a) / rate)
    edges = [first] + [quietest(a, t, h, rate) for t, h, _ in splits] + [last]
    out = []
    for n, (s, e) in enumerate(zip(edges, edges[1:])):
        left, right = n > 0 and splits[n - 1][2], n < len(splits) and splits[n][2]
        inside = voiced(a, s, e, rate=rate)
        if n > 0 and not left: s = max(s, inside[0][0] - .025)
        if n < len(splits) and not right: e = min(e, inside[-1][1] + .07)
        piece = [float(x) for x in a[int(s * rate):int(e * rate)]]
        fade(piece, 0 if left else .004, 0 if right else .025, rate)
        out.append((s, piece))
    return out
