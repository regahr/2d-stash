# The ice tea film

A student with a thesis defence in three days, and a woman who sells iced tea. These are the people and things from
that film. 41 sprites, all drawn in code.

![all the sprites](../../previews/es-teh.png)

- `svg/`: every pose and thing, cropped to the drawing, with named groups. `png/`: previews on a clear ground.
- `es_teh.py`: the drawing functions. `export.py` writes the poses, `crop.mjs` fits the words, crops and makes previews.

## What is in it

- **Mas** (the student): worried, all red, tired, angry with his fist up, bright, ready in his campus jacket. Three heads:
  curly, flattened, neat hair.
- **Ibu** (the seller): calm, teasing, flat, asking. Arms: resting, holding the ice block, ice pick raised, one hand on
  the umbrella pole, holding a glass, palms up.
- **Things:** the thesis (held and flat), four day notes, a blank board, a title board, a gold board, the stack, what
  is left of it, a broken board, the ice block, small cubes, ice pick, glasses, tray, syrup bottle, speech bubbles.

The street, cart and umbrella are in [`worlds/es-teh-cart/`](../../worlds/es-teh-cart/). How the words get from his mouth
to his head is in [`rigs/word-boards/`](../../rigs/word-boards/).

## Named groups

- Mas: `torso`, `head`, `arm_left`, `arm_right`, `book`. Inside `head`: `hair_back`, `face`, `eyes`, `glasses`, `brows`,
  `mouth`, `hair_front`.
- Ibu: `torso`, `head`, `mouth`, `arm_left`, `arm_right`, and `pick`, `pole`, `glass`, `ice`, `fingers` where she holds one.
- Left and right are as you see them.

## Pivots

Numbers are in the SVG's own coordinates, which are the film's 1080 x 1920 picture.

| Part | Turns or squashes about | Notes |
|---|---|---|
| Mas, in the sun | head drawn from the middle of his face `(0, 0)`, chin about `(0, 225)` | squash the head from the chin when a board lands |
| Mas, at the cart | face `(310, 880)` (tired and bright: `(310, 1000)`, jacket: `(310, 870)`), head turns about the chin, `230 x 0.8` below | drawn at 0.8 size |
| Mas's shoulders, at the cart | `(118, 1224)` and `(502, 1224)` | 36 lower when tired, 14 higher in the jacket |
| Mas's knocking arm | shoulder `(130, 1192)`, elbow `(48, 1088)`, fist `(76, 868)` | `fist_arm(...)` in `export.py` takes the three points |
| Hair | squash about `(0, -190)` in head coordinates | make it wider by `0.38` of what you take off the height |
| Ibu | face `(790, 880)`, leans about `(790, 1400)` | |
| Ibu's shoulders | `(650, 1180)` and `(930, 1180)` | an arm is five numbers: elbow x, y, hand x, y, hand angle |
| Board | its own middle | gold boards pop in from 0.6 to 1.08 and settle at 1 |
| Umbrella | `(540, 236)` | |

## Move them

These people are posed by numbers. Call the functions once per frame:

```python
from es_teh import *
face = {**POSE0, 'brow': BROW['fight'], 'curve': -.1, 'look': (-14, 34)}
body = torso(SHADE, 380) + head(SHADE, face, hair='curly')
her_body = her(SHADE, brows='dry', mouth='smirk', lid=.25)
```

- `head(colours, face, hair, wash, puff, hair_sq)`: `face` holds `look`, `pr` (pupil), `brow`, `mo` and `mw` (mouth
  open and wide), `curve` (smile), `wavy`, `lid`, `blink`, `eh` (eye height). `wash` turns him red. `puff` fills the cheeks.
- `HOT` is the colours in the sun, `SHADE` under the umbrella.
- Use `DEFS` as well: clips and masks are collected there, and must go into the SVG. Empty it for each frame.
- The soft shading needs the `soft` filter written at the top of `export.py`.

## Make the files again

```
python3 export.py svg
PLAYWRIGHT_FROM=/a/project/with/playwright node crop.mjs svg png
```

## Words and fonts

The words are Indonesian (skripsi is a thesis, sidang its defence, H-3 is three days before). The film used DIN
Condensed Bold and Arial Rounded Bold. No font is included: the files ask for them and fall back to system fonts.

Licence: CC BY 4.0
