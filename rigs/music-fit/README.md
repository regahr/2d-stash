# Music fit

Puts a finished piece of music on a film's clock: the beat speeds up, slows down and still lands on the big moment, and
the music can run to the end without a gap. No sounds are included.

```
python3 fit.py        # a test with plain tones
```

```python
from fit import *
take = load("lute.mp3")
clock = beat_clock([(0, 121), (6, 121), (8, 145), (9, 84), (12, 78), (16.5, 168)], land=16.5)   # faster, slow, build, strike
one = [one_beat(take, s, .47) for s in (16.5, 17.0, 17.5, 18.0)]
drums = beats(clock, one, end=17)
line = join_bars(take, start=0, bar=1.9835, order=[1, 2, 3, 6, 7], length=9.75)                  # one line, no gap
print(holes(line))                                                                               # must be empty
```

## One unbroken piece

For a film that should flow: `one_piece.py` takes one stretch of the music, with one planned silence and the last chord after it.

```python
from fit import load
from one_piece import one_piece
bed = one_piece(load("take.mp3"), length=32, start=24.6, stop=26.4, back=29.7, chord=136,
                swells=[(0, -4), (5, 0), (12, -5), (14, 0)])          # film second, dB: slow swells, no cuts
```

Choose `start` so that a closing hit of the music itself lands on `stop`. `python3 one_piece.py` runs a test with plain tones.

## What I learned with it

- Music cut into eight pieces to follow the scenes sounded broken. One piece with slow swells felt right.

- Ask the music maker for one steady piece. Do the timing in code. The tempo comes out as asked, the arrangement doesn't.
- Speed a beat up by placing single beats closer together. Stretching the sound makes it soft and quieter.
- To make a line a little shorter, take a few hundredths from the end of every bar. Don't stretch it.
- Choose the bars so that the waiting chord opens exactly on the big word or picture.
- Two pieces fit together when they have the same speed and the same home note. Minor before the win and major after it
  is a change you feel.
- One breath of silence before the strike does more than another drum.
- Never let the music stop for a spoken word. Let it step back a little.

Licence: CC BY 4.0
