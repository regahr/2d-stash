# Clay angkot: a talking film in one minibus, from code

The engine behind "Kiri, Bang", a 30-second talking comedy inside an angkot, an Indonesian minibus. A student tries to
say "stop here", his words come out as clay letters, and a rooster eats them. An old man moves one seat away each day.
Blender does the drawing. Every shape, move and camera comes from Python.

![four moments, drawn by this folder with the fallback fonts](preview.jpg)

```
pip install numpy pillow                                        # and Blender 4.3, and ffmpeg for your own cut
B="blender -b --factory-startup --python-exit-code 1"
$B -P render.py -- out EEVEE 30 monday:8.0,wednesday:17.6       # quick pictures: name:second, at 30 percent
$B -P checks.py                                                 # does every joke show? no drawing
export CYCLES_DEVICE=METAL                                      # or CUDA, OPTIX, NONE
$B -P film.py -- raw 40 100 0 922                               # every picture, final quality
python3 film.py post raw small                                  # grade, grain and words, at 360x640
python3 words.py raw1 graded name:8.0                           # the same, full size, for chosen pictures
$B -P export_glb.py -- glb                                      # the files in models/angkot/
```

| File | What it does |
|---|---|
| `timeline.py` | **the film as numbers.** Every time, pose, camera, word and sound cue. Picture, words and sound all read it |
| `scene.py` | builds everything and `apply(t)`: one moment |
| `kit.py` | clay materials and shapes from maths, melted into one skin |
| `heads.py`, `people.py` | three heads with their faces; bodies, arms with fixed lengths, hands, the backpack, the batik |
| `rooster.py` | the rooster: sliding neck, beak, lids, tail, and his striped bag |
| `angkot.py`, `street.py` | the cabin; the street that loops behind the windows |
| `camlight.py` | camera, lamps and render settings |
| `letters.py`, `words.py` | words as clay objects; words, day pills and the golden grade on the finished pictures |
| `film.py`, `render.py` | the film picture by picture; quick stills |
| `checks.py` | without drawing: is each thing the joke needs in view, is a word over an eye, can an arm reach |
| `export_glb.py` | makes the GLB files |

## Worth copying

1. **Words that weigh something.** Each letter is its own clay object. It forms, falls on a bag, gets pecked up and
   eaten, or lands in a palm and pushes it down.
2. **The camera moves back while the seat gap grows.** The distance between two people is the story, and the wide view
   shows it without a word.
3. **Golden colours** from `grade()` in `words.py`: teal in the shadows, amber in the light. Put on after the render, so a
   colour change needs no new render.
4. **On a rented card:** `cycles.denoising_use_gpu = True` made a picture about 3 s instead of 13.5 s. And `film.py` skips
   pictures already saved, so a stopped run goes on where it was. The cloud script with a money cap is in
   [`rigs/clay-film/cloud/`](../clay-film/cloud/).

## Fonts and voices

No fonts and no voices are in this repo.

- The film used **Titan One** (SIL OFL, on Google Fonts) for the words and a narrow bold system face for the signs. Put
  `TitanOne-Regular.ttf` and `Condensed-Bold.ttf` in `fonts/`, or set `ANGKOT_FONT` and `ANGKOT_FONT_COND`. Without them
  the letters use Blender's own built-in font, and the words on top use Pillow's (10.1 or newer). The letter spacing was
  set for Titan One.
- Line lengths are in `timeline.py`. Put your own `voice/lines/<name>.wav` (mono, 16 bit) there and the mouths open with
  your voice. Without them they move on made-up syllables.

## What the checks say

`checks.py` ends with three rules failing, the same three as on the film itself: the KAMPUS sign is partly hidden in the
very first picture, the comb or a word crosses a mouth for a moment, and the driver's arm is a hair too short for a moment.

## A known flaw: the old man goes pale

![Wednesday with all lamps, and with the fixed key lamp off](pale-face.jpg)

On days two and three his face goes pale. I first blamed the small lamp that follows the camera. It is not that: switching
it off changes nothing. It is the fixed key lamp over the aisle (`key` in `camlight.py`). Moving seats brings his head from
about 1.24 m to 0.68 m from it, so he gets far more light than on Monday. Switching it off darkens everybody, so that is a
test and not a fix. Next time: give the key lamp less power as he comes near, or hang it further from the seats.

Licence: CC BY 4.0
