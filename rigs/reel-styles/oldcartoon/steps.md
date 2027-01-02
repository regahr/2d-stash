# Cartoon from 1930: making steps

1. Draw the ink lines: Every shape as one black outline.
2. Fill black and white: Only black, white and a few greys.
3. Cut the pie eyes: Each black eye gets a missing slice.
4. Paint a soft room: A blurry grey room sits behind.
5. Make it all bounce: Everyone dips and rises to a beat.
6. Add dust and scratches: Specks, hairs, scratches and grain.
7. Darken the corners: A dim edge and a soft flicker.

## Tools and commands
Python 3 writes SVG; headless Chromium (Playwright's headless shell, own temporary profile) shoots it. ffmpeg encodes. No paid tools, no uploads, no library code copied.
- One picture: `python3 draw.py --t 2.3 --out still.png`
- One making step: `python3 draw.py --step 3 --out step-3.png`; all step pictures: `python3 draw.py --step-pictures`
- Words: `python3 draw.py --steps-json` (the table STEPS and PICS in draw.py)
- Film: `python3 draw.py --all frames-oldcartoon --from 0 --to 40` (then 40-80, 80-120), then `ffmpeg -framerate 30 -i frames-oldcartoon/%03d.png -c:v libx264 -pix_fmt yuv420p -crf 23 -an sample.mp4`
- sheet.jpg: pictures 0 15 30 42 54 63 69 78 90 96 104 116, 6 by 2.

Measured: about 0.7 s per picture, one at a time.

## Movement
Action drawn on twos, a four-pose squash and stretch beat held four pictures each, one slow blink then a wide grin.

## Reused and new
Reused: story.py timing (copied from the cartoon sample). New: draw.py and lib.py (shapes of man, cat, cup, room, the movement and the step switch).
