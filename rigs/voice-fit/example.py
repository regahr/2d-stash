"""Makes two "takes" of beeps, cuts them at the quiet points, fits a picture to them and writes the new voice track.
python3 example.py       writes out/take-a.wav, out/take-b.wav, out/voices.wav and prints the map"""
import math, os, sys
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from voicefit import TimeMap, cut, read, write

R = 48000
OUT = os.path.join(HERE, 'out'); os.makedirs(OUT, exist_ok=True)


def beeps(parts):
    """[(pitch in Hz or 0 for quiet, seconds)]"""
    o = []
    for f, d in parts:
        n = int(d * R)
        o += [9000 * math.sin(2 * math.pi * f * i / R) * min(1, i / 480, (n - i) / 480) for i in range(n)]
    return o


write(f'{OUT}/take-a.wav', beeps([(0, .3), (440, 1.2), (0, .8), (392, .9), (0, .5), (523, .7), (0, .4)]))
write(f'{OUT}/take-b.wav', beeps([(0, .2), (220, 2.0), (0, .3), (196, 1.0), (0, .4)]))
a, b = read(f'{OUT}/take-a.wav'), read(f'{OUT}/take-b.wav')

# cut each line out of its take; "answer" is one window split into two lines at the pause
ask = cut(a, (0, 1.9))[0]
hm = cut(a, (1.9, 3.5))[0]
one, two = cut(b, (0, 4.0), splits=[(2.35, .2, False)])
end = cut(a, (3.4, 4.8))[0]
lines = [ask, one, two, hm, end]

# the picture was drawn with these placeholder times (old seconds): (start, end) of each line
old = [(.10, 1.10), (1.50, 2.90), (3.00, 3.60), (4.60, 5.10), (5.60, 6.20)]
# the quiet after each line, chosen by hand (new seconds). A laugh needs about a second
gaps = [.30, .15, 1.00, .45]
m = TimeMap(slowest=.5, fastest=2.5)
m.gap(old[0][0], .05, 'start')
starts = []
for n, ((_, sound), (o0, o1)) in enumerate(zip(lines, old)):
    starts.append(m.line(len(sound) / R, o0, o1))
    if n < len(gaps):
        m.gap(old[n + 1][0], gaps[n], f'after line {n + 1}')

total = m.now + 1.0
track = [0.0] * int(total * R)
for at, (_, sound) in zip(starts, lines):
    i = int(at * R)
    track[i:i + len(sound)] = sound
write(f'{OUT}/voices.wav', track)

print('line   new start   old start')
for n, (at, o) in enumerate(zip(starts, old)):
    print(f'{n + 1:4} {at:11.2f} {o[0]:11.2f}')
print('knots (new -> old):', ' '.join(f'{x:.2f}>{y:.2f}' for x, y in m.knots))
print('an event at old second 4.00 now happens at', round(m.new_of(4.0), 2))
print('speed warnings:', m.notes or 'none')
for f in range(0, int(total * 30), 45):
    print(f'frame {f:4} ({f / 30:5.2f} s) draws old second {m.old_of(f / 30):5.2f}')
