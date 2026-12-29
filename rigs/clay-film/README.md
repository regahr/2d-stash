# Clay film: a whole 3D film from code

The engine behind "We'll call you", a 32-second film with one camera and no cuts. Blender does the drawing, and every shape,
move and camera comes from Python. No downloaded models, no pictures from an AI.

![four moments, drawn by this folder](preview.jpg)

```
pip install numpy scikit-image pillow          # and ffmpeg, and Blender 4.3
python dino.py .012; python people.py; python shapes_long.py; python hands_clay.py; python flag.py     # the shapes, a few seconds
export CYCLES_DEVICE=METAL                      # or CUDA
blender -b --factory-startup --python-exit-code 1 -P render.py -- out EEVEE 33.4 8 f0:956:2             # the rough film
blender -b --factory-startup --python-exit-code 1 -P checks.py -- 6 checks.txt                          # does every joke show?
ONLY=130,480 blender -b --factory-startup --python-exit-code 1 -P film.py -- out 40 100 0 956           # two finished pictures
```

| File | What it does |
|---|---|
| `timeline.py` | **the film as numbers.** Every time, pose, camera, word and sound cue. Picture, words and sound all read it, so they can't drift apart |
| `scene.py` | builds the park and `apply(t)`: everything at one moment |
| `film.py` | the real render with motion blur. Compares the finished film with the timetable before it draws |
| `render.py`, `park.py` | quick stills and the rough film; the empty park |
| `checks.py` | without drawing: is each thing the joke needs in view, does anything pass through anything, do hands reach what they hold, does anything jump |
| `dino.py`, `people.py`, `shapes_long.py`, `hand.py`, `hands_clay.py` | shapes from maths: round cones melted into one skin |
| `rig.py`, `bones.py` | clay surface, eyes with lids, skeleton, camera, light |
| `words.py` | puts the words on the pictures afterwards, so a word change needs no new render. Bring your own fonts |
| `export_glb.py` | makes the GLB files in `models/` and `worlds/` |
| `cloud/` | renders on rented graphics cards (Modal) with a hard money cap |

## Worth copying into any film

1. **One timetable.** Change one number and picture, words and sound move together.
2. **The camera rides with the cart** and only its framing changes. That is the whole "no cuts" trick.
3. **`checks.py` before anybody looks.** It shoots rays from the camera at each thing a joke needs, with a limit for each.
4. **All movement is written once, in one go,** then compared with the timetable. It caught eyes that were one picture late.
5. **Hands:** one hand mesh per grip, placed on the thing first. Then the arm reaches for the hand, never the other way round.
6. **`cloud/render_on_modal.py`** writes the worst price of a step down before it rents anything, refuses a step that could
   pass the cap, and cancels on every way out. First six pictures, then the film.

On a rented card, leave `cycles.denoising_use_gpu = True` in `rig.py`: on a later film that one line made a picture about
3 s instead of 13.5 s. `film.py` skips pictures already saved, so a stopped run goes on where it was.

`flag.py` draws a plain flag, put your own mark there. No sound, music or fonts are included: the growls come from
[`rigs/growl-voice/`](../growl-voice/), the unbroken music from [`rigs/music-fit/`](../music-fit/).

Licence: CC BY 4.0

A second clay film engine, for walking: [`rigs/clay-hike/`](../clay-hike/).
