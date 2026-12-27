# Photo flash

A photo lands with a camera flash. White for a frame or two, the print settles and then holds still, the word above it
pops. A second flash can drop a second print on top.

![flash, landing, still, second print, still](preview.png)

```
python3 example.py            # writes out/example.html: open it, it plays in a loop. No packages
export PLAYWRIGHT_FROM=/a/project/with/playwright
python3 example.py preview    # also preview.png
```

## Use it

Each function takes the film second `t`, so any frame can be drawn alone (`photo_flash.py`, standard library only):

- `flash(t, t0, hold=2, fade=8, peak=1.0)`: the white rectangle. Draw it last.
- `land(t, t0, t1, scale=(1.12, 1.0), turn=(7.0, 2.0))`: size and angle of the print as it drops.
- `placed(your_drawing, scale, angle)`: puts your print on the frame.
- `pop(t, t0)` with `scaled(...)`: the squash of the word.

## What made it work

| Moment | First flash | Second flash |
|---|---|---|
| White | 2 frames, fades over 8 | 1 frame, fades over 5, a little weaker |
| Print | shrinks from 1.0 to 0.84, rests 0.4 s after the flash | drops from 1.12 to 1.0 in 0.15 s |
| After | nothing moves, room to laugh | nothing moves for more than a second |

The first one is the big one: the loudest sound of the film and a strong beat of the music sit on that frame. The second
is smaller, so it reads as "one more", not as a new ending. Used with
[`sprites/picture-day/`](../../sprites/picture-day/); the plan is in
[`reel-studies/plans/picture-day.md`](../../reel-studies/plans/picture-day.md).

Licence: CC BY 4.0
