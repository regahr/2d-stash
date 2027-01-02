# Cartoon from the 1950s: making steps

1. Cut sharp shapes: Everything is built from angles.
2. Fill flat colours: Teal, coral, mustard, cream and charcoal.
3. Add pointed faces: Small eyes, long nose, heavy brows.
4. Slip the lines off: Thin lines sit beside the colour.
5. Place a simple room: Wall, window, lamp and floor.
6. Cut a slant of light: One hard block of pale light.
7. Throw a big shadow: The man and cat, extra large.
8. Hold, then snap: Few poses, held, with quick changes.
9. Scatter little stars: Sparks on the wall and cup.

## Tools and commands
Python 3 writes SVG; headless Chromium (Playwright's headless shell, own temporary profile) shoots it. ffmpeg encodes. No paid tools, no uploads, no library code copied.
- One picture: `python3 draw.py --t 2.3 --out still.png`
- One making step: `python3 draw.py --step 3 --out step-3.png`; all step pictures: `python3 draw.py --step-pictures`
- Words: `python3 draw.py --steps-json` (the table STEPS and PICS in draw.py)
- Film: `python3 draw.py --all frames-jazzcartoon --from 0 --to 40` (then 40-80, 80-120), then `ffmpeg -framerate 30 -i frames-jazzcartoon/%03d.png -c:v libx264 -pix_fmt yuv420p -crf 23 -an sample.mp4`
- sheet.jpg: pictures 0 15 30 42 54 63 69 78 90 96 104 116, 6 by 2.

Measured: about 0.8 s per picture, one at a time.

## Movement
Eleven held poses with a short snap between them; the fall of the cup is never held.

## Reused and new
Reused: story.py timing (copied from the cartoon sample). New: draw.py and lib.py (shapes of man, cat, cup, room, the movement and the step switch).
