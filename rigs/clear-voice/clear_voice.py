"""Clear speech in a film: repair the lines, give each speaker the tone of clear Reels, keep music and effects out of the way.
In a film's own sound code (needs numpy and ffmpeg):
    import clear_voice as CV
    lines = CV.clear_lines({'L1': ('MAS', 'voice/l1.wav'), ...})       # key: (speaker, file) -> {key: samples, 48 kHz mono}
    music = CV.step_back(music, [(start_seconds, samples), ...], 'music')      # samples as they sound in the film, level included
    sounds = CV.step_back(sounds, [...], 'effect')
rigs/sound-mix/mix.py does all of this by itself for every `voice` cue. How and why: README.md. CC BY 4.0, regahr, 2d-stash."""
import hashlib, json, os, subprocess, sys, tempfile
from pathlib import Path
import numpy as np
SR = 48000; HOME = Path.home() / '.cache/clear-voice'; PY = HOME / 'venv/bin/python'; HERE = Path(__file__).resolve().parent
lin = lambda d: 10 ** (d / 20)
db = lambda x: 20 * np.log10(np.abs(x) + 1e-12)
EDGES = [80, 150, 300, 600, 1000, 2000, 4000, 6000, 10000, 16000]
CENTRE = np.sqrt(np.array(EDGES[:-1]) * np.array(EDGES[1:]))
TARGET = np.array([-19, -9, -5, -7, -7.5, -10, -15, -17.5, -22.])     # clear speech: each band next to the whole voice, dB
UP = np.array([0, 0, 3, 9, 9, 8, 6, 6, 6.]); DOWN = np.array([10, 6, 5, 4, 4, 4, 5, 5, 5.])   # the most a band may move
# music: the same calm level through a whole talk. (from Hz, to Hz, how far under the voice, most it may cut), dB; the first row moves all of it
CALM = [(None, None, 12, 6), (120, 500, 14, 10), (500, 5000, 20, 14), (5000, 16000, 12, 7)]
PAUSE = 2.2                                                         # seconds without a word before the music may come up again
BACK = dict(effect=[(120, 500, 10, 8), (500, 5000, 16, 18)])        # sounds follow the hits, line by line

def read(path, ch=1):
    p = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(path), '-f', 'f32le', '-ac', str(ch), '-ar', str(SR), '-'], capture_output=True, check=True)
    x = np.frombuffer(p.stdout, np.float32).astype(np.float64); return x.reshape(-1, ch) if ch > 1 else x.copy()
def write(path, x):
    x = np.asarray(x, np.float32); ch = x.shape[1] if x.ndim > 1 else 1
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', str(ch), '-i', '-', '-c:a', 'pcm_f32le', str(path)], input=x.tobytes(), check=True)
def frames(x, h):
    n = len(x) // h; return np.sqrt(np.mean(x[:n * h].reshape(n, h) ** 2, 1))
def active(x):
    h = SR // 100; r = frames(x, h); on = np.repeat(r > r.max() * .08, h); return x[:len(on)][on]
def level(x): return db(np.sqrt(np.mean(active(x) ** 2)))
def tone(xs):
    """how one speaker sounds, over all of their lines: each band next to the whole voice, dB."""
    x = np.concatenate([active(x) / np.sqrt(np.mean(active(x) ** 2)) for x in xs])
    P = np.abs(np.fft.rfft(x)) ** 2; f = np.fft.rfftfreq(len(x), 1 / SR)
    p = np.array([P[(f >= a) & (f < b)].sum() for a, b in zip(EDGES, EDGES[1:])]); return 10 * np.log10(p / p.sum() + 1e-12)
def eq(x, g):
    pad = SR // 10; y = np.concatenate([np.zeros(pad), x, np.zeros(pad)]); f = np.fft.rfftfreq(len(y), 1 / SR)
    G = lin(np.interp(np.log(np.maximum(f, 20)), np.log(CENTRE), g)) / np.sqrt(1 + (85 / np.maximum(f, 1)) ** 6)
    return np.fft.irfft(np.fft.rfft(y) * G, len(y))[pad:-pad]
def band(x, lo, hi):
    f = np.fft.rfftfreq(len(x), 1 / SR); g = 1 / (1 + (lo / np.maximum(f, 1)) ** 6) / (1 + (f / hi) ** 6)
    X = np.fft.rfft(x, axis=0); return np.fft.irfft(X * (g[:, None] if x.ndim > 1 else g), len(x), axis=0)
def follow(x, up, down, h=48):
    """how loud it is right now, in 1 ms steps; quick up, slower down."""
    r = frames(np.concatenate([x, np.zeros(h)]), h); a, b = np.exp(-h / SR / up), np.exp(-h / SR / down); y = np.empty(len(r)); s = 0.
    for i, v in enumerate(r.tolist()): c = a if v > s else b; s = c * s + (1 - c) * v; y[i] = s
    return np.interp(np.arange(len(x)), np.arange(len(r)) * h + h / 2, y)
def even(x, ratio=2.5, over=-2): return x * lin(-np.maximum(0, db(follow(x, .005, .09)) - level(x) - over) * (1 - 1 / ratio))
def soft_s(x, limit=-9):
    s = band(x, 4800, 11000); cut = np.minimum(0, limit + level(x) - db(follow(s, .002, .04))); return x + s * (lin(np.maximum(cut, -9)) - 1)
def treat(x, g):
    y = soft_s(even(eq(x, g))); y *= lin(level(x) - level(y)); a, b = int(.004 * SR), int(.02 * SR)
    y[:a] *= np.linspace(0, 1, a); y[-b:] *= np.linspace(1, 0, b); return y

def repair(paths):
    """Sidon, once per file: the result is kept in ~/.cache/clear-voice/lines, named by what is in the file and the model."""
    if not PY.exists(): sys.exit(f'The voice repair is not set up on this computer. Run: sh {HERE}/setup.sh')
    keep = HOME / 'lines'; keep.mkdir(parents=True, exist_ok=True); ver = (HERE / 'revision.py').read_bytes() + (HERE / 'repair.py').read_bytes()
    out = {p: keep / (hashlib.sha256(ver + Path(p).read_bytes()).hexdigest()[:24] + '.wav') for p in paths}
    with tempfile.TemporaryDirectory(dir=HOME) as t:
        todo = {q: (p, Path(t) / q.name) for p, q in out.items() if not q.exists()}
        if todo:
            for q, (p, w) in list(todo.items()):          # any format ffmpeg reads
                subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(p), '-ac', '1', '-c:a', 'pcm_f32le', str(w) + '.in.wav'], check=True)
            job = Path(t) / 'job.json'; job.write_text(json.dumps([[str(w) + '.in.wav', str(w)] for p, w in todo.values()]))
            subprocess.run([str(PY), str(HERE / 'repair.py'), str(job)], check=True, env=dict(os.environ, PYTHONDONTWRITEBYTECODE='1'))
            for q, (p, w) in todo.items(): os.replace(w, q)
    return out
def clear_lines(lines, fix=True):
    """{key: (speaker, file)} -> {key: samples}. Each line keeps the level its file had."""
    files = repair({str(f) for _, f in lines.values()}) if fix else {}
    raw = {k: read(files.get(str(f), f)) for k, (_, f) in lines.items()}; by = {}
    for k, (who, _) in lines.items(): by.setdefault(who, []).append(raw[k])
    move = {w: np.clip(TARGET - tone(xs), -DOWN, UP) for w, xs in by.items()}; done = {}
    for k, (who, f) in lines.items():
        y = treat(raw[k], move[who]); done[k] = y * lin(level(read(f)) - level(y)) if fix else y
    return done
def air(lines):
    """{key: (speaker, samples)} of lines that are clear already: only the top of the voice, towards TARGET."""
    by = {}
    for who, x in lines.values(): by.setdefault(who, []).append(x)
    move = {w: np.where(CENTRE > 6000, np.clip(TARGET - tone(xs), 0, UP), 0) for w, xs in by.items()}; out = {}
    for k, (w, x) in lines.items(): y = soft_s(eq(x, move[w])); out[k] = y * lin(level(x) - level(y))
    return out
def talks(lines, pause=PAUSE):
    """lines that follow each other within `pause` seconds are one talk: [(start, end, [samples])]"""
    out = []
    for a, x in sorted(lines, key=lambda l: l[0]):
        b = a + len(x) / SR
        if out and a - out[-1][1] < pause: out[-1][1] = max(out[-1][1], b); out[-1][2].append(x)
        else: out.append([a, b, [x]])
    return out
def slow(m, sec=2.):
    """level over the seconds around each moment, silence left out: a stop or a start of the song does not move it."""
    h = SR // 100; p = np.pad(frames(m, h) ** 2, (0, 1)); on = p > 1e-8; w = int(sec * 100); k = np.ones(w)
    v = 10 * np.log10(np.convolve(p * on, k, 'same') / np.maximum(np.convolve(on, k, 'same'), 1) + 1e-12)
    return np.interp(np.arange(len(m)), np.arange(len(v)) * h + h / 2, v)
def calm(back, lines):
    n = len(back); t = np.arange(n) / SR; out = back.copy(); T = talks(lines)
    for lo, hi, under, most in CALM:
        part = out if lo is None else band(out, lo, hi); now = slow(part.mean(1)); cut = np.zeros(n)
        for a, b, xs in T:
            x = np.concatenate(xs); want = np.clip(level(x if lo is None else band(x, lo, hi)) - under - now, -most, 0)
            cut = np.minimum(cut, want * np.interp(t, [a - .50, a - .05, b + .15, b + 1.35], [0, 1, 1, 0]))
        out = out + part * (lin(cut) - 1)[:, None]
    return out
def same_loud(lines, gains=None):
    """{key: samples} -> how much to turn each line, dB, so that no line of the film gets lost: most of the way to the middle one."""
    g = gains or {}; l = {k: level(x) + g.get(k, 0) for k, x in lines.items()}; mid = np.median(list(l.values()))
    return {k: float(np.clip(.85 * (mid - v), -7, 7)) for k, v in l.items()}
def step_back(back, lines, kind='music'):
    """back: n x 2 samples. 'music' goes to one calm level for a whole talk and comes up only in a real pause. 'effect' follows
    the hits under each line, in the parts where the voice lives. Nothing changes where nobody talks."""
    if not lines: return back.copy()
    if kind == 'music': return calm(back, lines)
    n = len(back); out = back.copy()
    for f0, f1, under, most in BACK[kind]:
        part = band(back, f0, f1); now = db(follow(part.mean(1), .003, .08)); cut = np.zeros(n)
        for a, x in lines:
            i = int(a * SR); j = min(n, i + len(x)); lo, hi = max(0, i - int(.10 * SR)), min(n, j + int(.18 * SR))
            if i >= n: continue
            want = level(band(x, f0, f1)) - under - now[lo:hi]
            cut[lo:hi] = np.minimum(cut[lo:hi], np.clip(want, -most, 0) * np.interp(np.arange(lo, hi), [lo, max(i, lo + 1), j, max(hi, j + 1)], [0, 1, 1, 0]))
        w = int(.01 * SR); cut = np.convolve(cut, np.ones(w) / w, 'same'); out += part * (lin(cut) - 1)[:, None]
    return out

if __name__ == '__main__':                                 # used by rigs/sound-mix/mix.py, so that one needs no packages itself
    if len(sys.argv) != 2: sys.exit(__doc__)
    job = json.load(open(sys.argv[1]))
    if 'lines' in job:
        done = clear_lines({k: (v[0], v[1]) for k, v in job['lines'].items()}); turn = same_loud(done, {k: v[3] for k, v in job['lines'].items()})
        for k, y in done.items(): write(job['lines'][k][2], y * lin(turn[k]))
    for path, kind in job.get('backs', []):
        write(path + '.new.wav', step_back(read(path, 2), [(a, read(f)) for a, f in job['heard']], kind)); os.replace(path + '.new.wav', path)
