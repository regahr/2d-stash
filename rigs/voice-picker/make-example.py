"""Makes six takes out of plain tones, writes picker.json and builds picker.html: python3 make-example.py"""
import array, json, math, os, sys, wave
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from make import build

R = 22050
OUT = os.path.join(HERE, 'out'); os.makedirs(OUT, exist_ok=True)


def tones(path, parts):
    """[(Hz or 0, seconds)] -> wav, and where each sound starts and ends"""
    o, spans, t = array.array('h'), [], 0.0
    for f, d in parts:
        n = int(d * R)
        o.extend(int(7000 * math.sin(2 * math.pi * f * i / R) * min(1, i / 300, (n - i) / 300)) for i in range(n))
        if f: spans.append([round(t, 2), round(t + d, 2)])
        t += d
    with wave.open(path, 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(R); w.writeframes(o.tobytes())
    return spans


def voice(name, pitches, lines, lens):
    parts = [(0, .2)]
    for f, d in zip(pitches, lens):
        parts += [(f, d), (0, .4)]
    return dict(zip(lines, tones(f'{OUT}/{name}.wav', parts)))


def take(i, name, note, file, cuts=None):
    return dict(id=i, name=name, note=note, file=file, cuts=cuts or {})


asks, answers = ['q1', 'q2'], ['a1', 'a2']
tones(f'{OUT}/mus-1.wav', [(f, .5) for f in (262, 330, 392, 330) * 4])
tones(f'{OUT}/mus-2.wav', [(f, .25) for f in (196, 247, 294, 247) * 8])
spec = dict(
    title='Pick the voices and the music', intro='Plain tones stand in for voices. Pick one in every part.',
    labels=dict(listen='Dengar'),
    groups=[
        dict(id='seller', name='Seller', takes=[take('1', 'Take 1', 'lower, slower', 'out/seller-1.wav', voice('seller-1', (330, 370), asks, (1.1, 1.4))),
                                                take('2', 'Take 2', 'higher, quicker', 'out/seller-2.wav', voice('seller-2', (440, 494), asks, (.8, 1.1)))]),
        dict(id='student', name='Student', takes=[take('1', 'Take 1', 'calm', 'out/student-1.wav', voice('student-1', (165, 147), answers, (1.6, .9))),
                                                  take('2', 'Take 2', 'rushed', 'out/student-2.wav', voice('student-2', (220, 196), answers, (1.0, .6)))]),
        dict(id='music', name='Music', kind='music', takes=[take('1', 'Take 1', 'slow', 'out/mus-1.wav'), take('2', 'Take 2', 'busy', 'out/mus-2.wav')])],
    together=[['seller', 'q1', .2], ['student', 'a1', .5], ['seller', 'q2', 1.0], ['student', 'a2', 0]],
    music=dict(gain=.2))
with open(f'{HERE}/picker.json', 'w') as f:
    json.dump(spec, f, indent=1)
build(f'{HERE}/picker.json', f'{OUT}/picker.html')
