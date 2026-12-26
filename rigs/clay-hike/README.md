# Clay hike: a walking film from code

The engine behind the hiking film: 35 seconds, one man, one mountain, six places. Blender draws, and every shape, step,
camera and light comes from Python. No pictures from an AI. One model is not code: the trail lantern
(`checkpoint_lantern.glb`). **Lantern model by Rega.**

![one still for each scene, drawn by this folder](preview.jpg)

```
pip install numpy pillow                 # and Blender 4.3; ffmpeg for a movie
export CYCLES_DEVICE=METAL               # or CUDA
export BLENDER=/path/to/blender
python3 example.py out                   # one still for each scene, and a sheet of them
CHECK_ONLY=1 blender -b --factory-startup --python-exit-code 1 -P build2.py -- out 1 A,B,C    # build all, draw nothing
FULL=1 blender -b --factory-startup --python-exit-code 1 -P build2.py -- raw 32 A,B,C         # the film, full size
python3 post.py look raw look            # grade, lamp glow, rain, the rock wipe
python3 post.py movie look film.mp4 en sound.wav                                              # words and end card
blender -b --factory-startup --python-exit-code 1 -P export_glb.py -- models world            # the GLB files
```

`post.py` takes your own `FONT_WORDS`, `FONT_CARD` and `LOGO` if you set them. Without them it uses Pillow's font and a
plain dot. No fonts, logo, music or sounds are here.

| File | What it does |
|---|---|
| `plan2shots.py`, `shots.py`, `timeline.py`, `timeline.json` | **the film as numbers**: ground, every step, the slide, the hat, the camera |
| `act.py`, `act2.py`, `evening.py` | the acting. `act2.plan(T)` is the one time map |
| `hiker.py`, `hands.py`, `hands2.py`, `shapes.py` | the man as rigid parts, one fixed hand shape for each grip |
| `build2.py`, `build.py` | builds each stage, keys everything in one go, draws it with the lamp masks |
| `world.py`, `places.py`, `real.py`, `still.py`, `lib/` | the mountain, path, plants, rocks, lake, rain, mist, mud, materials |
| `lantern.py` | the lantern on top of the model: number plate, glass, glow, the far version |
| `mud.py`, `plough.py` | what he ploughs when he slides |
| `post.py` | after the render: grade, glow, rain, the wipe, words for each language with a time for each word, end card |
| `checks/` | five checks, each written after a mistake |

## Worth copying into any walking film

1. **A planted boot is a fixed point.** The boot says where the ankle is, the leg bends to reach it. Arms and legs cannot
   stretch. On a slope the sole lies along the slope.
2. **A grip is a hand shape placed on the thing first.** Then the arm reaches for the wrist.
3. **The hat has two lives:** a child of the head, or free with its own road: it flies, rolls on its brim, wobbles like a
   coin, lies flat.
4. **A failed try, then the real one.** He pushes, gets slower, shakes, almost makes it, falls back with weight. Then he
   tries another way.
5. **Far things shrink by one rule.** Lanterns and the path get smaller with height by the same falloff, so they never drift
   apart and the top becomes a point of light.
6. **Near things wipe the camera.** A trunk, then a rock edge, cross the lens from one side to the other. The old scene is
   ahead of the edge, the new one behind it.
7. **Lamp glow is added after the render,** from a mask of the glass. Far lamps become small dots, hidden when a rock or the
   man is in front.
8. **Plants are a few shapes copied thousands of times,** and they never grow on the path.

## Checks

| Run | The mistake that made us write it |
|---|---|
| `python3 checks/hatcheck.py` | the hat showed through his head as it slid off |
| `python3 checks/stepcheck.py` | his boots floated across a gap in the rock and he seemed to fly |
| `python3 checks/glowcheck.py raw look` | two lamps blinked out for one picture each, and the old check averaged it away |
| `python3 checks/joincheck.py look` | a join or a pop that reads as a broken render |
| `python3 checks/reach.py` | a part of a frame was redrawn and the change reached further than the box, leaving a straight seam |

`glowcheck` and `joincheck` need finished pictures. `reach` lists where he leaves the sides of the picture; in the slide
that is on purpose.

## Good to know

- Some names are history: `build2`, `act2`, `plan2shots` are the second version of the film, the only one that is here.
  `lib/` holds helpers that began as test scenes.
- A full-size picture took about 2 seconds on a rented L40S card.
- The film itself was drawn in parts and put together. This folder draws it in one go; a whole full-size film was not drawn
  again from this copy, only stills and short ranges.

Licence: CC BY 4.0
