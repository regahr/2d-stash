"""Fit a piece of music to a film without breaking it. Everything is done in code, on this machine: no sound is sent anywhere.
Needs numpy, scipy, soundfile, ffmpeg. Sounds are arrays (2, samples) at 48 kHz.

  load(path)                       any audio or video file
  beat_clock(marks, land)          a beat that speeds up and slows down, and still falls exactly on the big moment
  one_beat(take, second, length)   cuts a single beat at its own attack
  beats(times, slices, end)        places beats one by one, each cut off softly by the next
  join_bars(take, start, bar, order, length)   joins whole bars into one line of any length, with no gap and no stretching
  holes(x)                         finds silences, to prove that the music never stops"""
import subprocess

import numpy as np

SR = 48000


def load(path):
    p = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(path), '-vn', '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True)
    return np.frombuffer(p.stdout, np.float32).reshape(-1, 2).T.astype(np.float64)


def beat_clock(marks, land):
    """marks: [(film second, beats a minute)], first mark = first beat. land: the film second that must be a beat.
    The speeds after the middle are changed a little until a whole number of beats fits. Returns the seconds of all beats up to land, land included."""
    t = np.array([m[0] for m in marks], float)
    v = np.array([m[1] for m in marks], float) / 60
    grid = np.linspace(t[0], land, 100001)

    def count(k):
        r = np.interp(grid, t, np.where(np.arange(len(v)) >= len(v) // 2, v * k, v))
        return np.concatenate([[0], np.cumsum((r[1:] + r[:-1]) / 2 * np.diff(grid))])
    n = round(count(1.0)[-1])
    lo, hi = .5, 2.0
    for _ in range(60):
        k = (lo + hi) / 2
        lo, hi = (k, hi) if count(k)[-1] < n else (lo, k)
    return np.interp(np.arange(n + 1), count(lo), grid)


def one_beat(take, second, length, look=.035):
    """second: about where the beat is. The cut starts at the sharpest jump close to it."""
    m = np.abs(np.diff(take.mean(0), prepend=0))
    c, w = int(second * SR), int(look * SR)
    a = max(0, c - w)
    on = max(0, a + int(np.argmax(m[a:c + w])) - int(.004 * SR))
    return take[:, on:on + int(length * SR)].copy()


def beats(times, slices, end, gain=None):
    """times: seconds of the beats. slices: a few single beats, used in turn, so it doesn't sound like a machine. gain(second) in dB."""
    out = np.zeros((2, int(end * SR)))
    stop = list(times[1:]) + [end]
    for i, (t, e) in enumerate(zip(times, stop)):
        s = slices[i % len(slices)]
        a = int(round(t * SR))
        n = min(s.shape[1], int((e - t) * SR), out.shape[1] - a)
        if n <= 0:
            continue
        w = np.ones(n)
        k = min(44, n)
        w[:k] *= np.linspace(0, 1, k)
        k = min(int(.018 * SR), n)
        w[-k:] *= np.linspace(1, 0, k)
        out[:, a:a + n] += s[:, :n] * w * 10 ** ((gain(t) if gain else 0) / 20)
    return out


def join_bars(take, start, bar, order, length, fade=.05):
    """start: second of bar 1 in the take. bar: seconds of one bar. order: which bars, counted from 1. length: how long the new line must be.
    Each bar gives up a few hundredths at its end, and they overlap at the bar lines, where a new hit hides the join."""
    step = length / len(order)
    if not .9 * bar < step <= bar * 1.0001:
        raise ValueError(f'{len(order)} bars make {len(order) * bar:.2f} s. They can be made up to a tenth shorter, not longer. You want {length:.2f} s: use another number of bars')
    f = int(fade * SR)
    out = np.zeros((2, int(length * SR) + f))
    q = np.linspace(0, np.pi / 2, f)
    for k, b in enumerate(order):
        a = int((start + (b - 1) * bar) * SR)
        z = take[:, a:a + int(step * SR) + f].copy()
        if k:
            z[:, :f] *= np.sin(q)
        z[:, -f:] *= np.cos(q)
        i = int(k * step * SR)
        n = min(z.shape[1], out.shape[1] - i)
        out[:, i:i + n] += z[:, :n]
    return out


def holes(x, below=-50, longer=.05):
    """[(from, to)] in seconds where the sound is gone."""
    w = int(.01 * SR)
    n = x.shape[1] // w
    e = 10 * np.log10((x[:, :n * w] ** 2).reshape(2, n, w).mean((0, 2)) + 1e-12)
    q = np.flatnonzero(np.diff(np.r_[0, (e < below).astype(int), 0]))
    return [(round(a * .01, 2), round(b * .01, 2)) for a, b in zip(q[::2], q[1::2]) if (b - a) * .01 > longer]


if __name__ == '__main__':                                               # a test with plain tones
    t = np.arange(20 * SR) / SR
    tone = np.stack([np.sin(2 * np.pi * 220 * t)] * 2) * .3
    line = join_bars(tone, 0, 2.0, [1, 2, 3, 6, 7], 9.75)
    print('joined line', round(line.shape[1] / SR, 2), 's, holes', holes(line))
    b = beat_clock([(0, 121), (6, 121), (8, 145), (9, 84), (12, 78), (16.5, 168)], 16.5)
    print('beats', len(b), 'the last one at', round(float(b[-1]), 3), 'shortest and longest gap', np.diff(b).min().round(2), np.diff(b).max().round(2))
    click = np.stack([np.exp(-t[:SR // 2] * 30) * np.sin(2 * np.pi * 60 * t[:SR // 2])] * 2)
    print('beats track', beats(b, [click], 17).shape)
