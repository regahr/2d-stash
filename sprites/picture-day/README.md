# The braid film

A dad with a beard who has until Friday to learn to braid, his daughter, her hair in every state, their dog and their
bathroom things. 35 sprites, all drawn in code.

![all the sprites](../../previews/picture-day.png)

- `svg/`: every pose and thing, cropped to the drawing, with named groups. `png/`: previews on a clear ground.
- `picture_day.py`: the drawing functions. `export.py` writes the sprites, `sheet.mjs` makes the sheet.
- Basic shapes, hands, arms and eyes come from [`../es-teh/es_teh.py`](../es-teh/es_teh.py), and so does the cropper.

## What is in it

- **Dad:** braiding with his tongue out, showing open hands, hands on hips. Heads: scared, laughing, with a braid in his
  beard, caught in the retake.
- **Daughter:** wild hair, half tamed, one braid that sticks out, leaning so it hangs straight, one good braid, two
  braids with a gap-tooth smile, two braids and a bored face, her fist with three strings.
- **Hair:** three back layers (wild, half, tied), four braids (good, sticking out, very crooked, beard), the bow, the
  strings.
- **Dog:** with a braid on one ear, open eyes and mid blink.
- **Things:** comb, spoon, hairbrush, toothbrush cup, hair tie jar, the school photo print, a speech bubble, the day
  plate and the day tag.

The bathroom and the photo backdrop are in [`worlds/picture-day-bathroom/`](../../worlds/picture-day-bathroom/). How the
print lands with a flash is in [`rigs/photo-flash/`](../../rigs/photo-flash/).

## Named groups

- Dad: `arm_left`, `arm_right`, `torso`, `head`. Inside `head`: `face`, `beard`, `eyes`, `nose`, `brows`, `mouth`, `hair`,
  `beard_braid`.
- Daughter: `hair_back`, `torso`, `head`, and `braid` or `braid_left` and `braid_right`. Inside `head`: `face`, `eyes`,
  `brows`, `nose`, `mouth`, `fringe`.
- Strings and fist: `arm`, `string_1` to `string_3`, `fist`.
- Dog: `chest`, `head`, `ears`, `muzzle`, `eyes`, `nose`, `braid`, `paws`.
- Left and right are as you see them.

## Pivots

Heads are drawn from the middle of the face, `(0, 0)`. Whole people in a room use the film's 1080 x 1920 picture.

| Part | Turns or squashes about | Notes |
|---|---|---|
| Dad | face `(540, 690)`, drawn at 0.92 | |
| Dad's head | tilts about the neck, `(0, 250)` in head coordinates | |
| Dad's shoulders | `(250, 985)` and `(830, 985)` | in the picture's coordinates |
| Daughter | face `(540, 1330)`, drawn at 1.0 | |
| Daughter's head | tilts about `(0, 200)` | the lean: head 28 degrees, then her whole body 14 about `(540, 1900)` |
| Her hair | squash about `(0, -90)` | wider as it gets shorter |
| A braid | swings about its first point | `STRAIGHT` starts at `(178, 118)`, mirror it for the left one |
| Beard braid | grows down from `(0, 340)` | `beard_braid(p, grow)` |
| Strings arm | turns about its shoulder `(735, 1610)` | the fist is at `(942, 1215)` |

## Move them

These people are posed by numbers. Call the functions once per frame:

```python
from picture_day import *
people = (dad(RED, ('#2F6E8E', '#1E4B66'), 'grip', brow='focus', mo='tongue', look=(4, 30), lid=.1)
          + at(540, 1330, 1.0, girl(RED, 'wild', h=900, look=(0, -20))))
```

- `dad(colours, shirt, arms, h, **face)`: `arms` is `grip`, `open`, `hips` or `rest`. `face` holds `look`, `lid`, `brow`
  (`focus`, `fear`, `proud`, `flat`, `one`), `mo` (mouth), `pr` (pupil), `eh` (eye height), `happy`, `braided`.
- `girl(colours, hair, h, lean, **face)`: `hair` is `wild`, `half`, `sticking`, `one` or `two`.
- `h` is how far a torso runs down. Use 900 or more in a room.
- `RED` is the colours of the first three days, `BLUE` of the school photo.
- Put `FILTERS` and `E.DEFS` into the SVG. Empty `E.DEFS` for each frame.

## Make the files again

```
python3 export.py svg
export PLAYWRIGHT_FROM=/a/project/with/playwright
node ../es-teh/crop.mjs svg png
node sheet.mjs
```

## Words and fonts

The words are English. The film used DIN Condensed Bold and Arial Rounded Bold. No font is included: the files ask for
them and fall back to system fonts.

Licence: CC BY 4.0
