# Catch me

A dad of 41 learns to swim, and his strict little daughter is the coach. These are the people, props and pool from that
30 second film. 42 sprites, all drawn in code.

![most of the sprites](../../previews/catch-me.png)

- `svg/`: every pose, cropped to the drawing. `png/`: previews on a clear ground.
- `catch_me.py`: the puppets. `export.py` writes the poses, `crop.mjs` crops them and makes the previews.

## Move them

These people are posed by numbers, not by turning joints. You say where a hand or a foot goes, and the arm or leg bends to
reach it. So for animation, call the function once per frame:

```python
from catch_me import *
body, arms, head = man(x, hip_y, lean, head_turn, (eyes, mouth, worry, look), (left_hand, right_hand), feet)
kid = girl_(x, y, (eyes, mouth, brows, look), (left_hand, right_hand), size, turn, feet, elbow_sides, head_turn)
```

- Water line: `y = 0`. Pool floor: `y = 170`. The deck starts at `x = 250`.
- `man`: hands and feet are places in the pool. `lean` 0 stands, 82 swims. Arms come back alone, so a float can go behind
  or in front of them.
- `girl_`: hands and feet are counted from the middle of her head.
- Eyes: `open` `wide` `down` `shut` `happy`. Mouth: `flat` `tight` `smile` `laugh` `oh` `blow`, and `frown` for her. Her
  brows can be `'raise'` for one eyebrow.
- `kf(t, (0, a), (1, b))` moves softly from a to b. `st` jumps. `NOW[0] = t` drives blinking.
- `back`, `rail`, `deck`, `front` make the pool. Draw people between `deck` and `front`, so the water covers them.
- In the SVG files the parts are named groups: `head`, `torso`, `arm_left`, `arm_right`, `leg_left`, `leg_right`. Left and
  right are as you see them.

## Make the files again

```
python3 export.py svg
PLAYWRIGHT_FROM=/a/project/with/playwright node crop.mjs svg png
```

What I learned from the film is in the [playbook](../../practices/rega-reels.md), and the research before it in
[top 10 accounts](../../reel-studies/research/07-halve-flsr.md).

Licence: CC BY 4.0
