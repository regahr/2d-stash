# Tiny cute people: making steps

1. Stack big round shapes: A huge head on a tiny body.
2. Pour candy colours: Soft pink, mint, lilac and lemon.
3. Draw a plum line: One thick soft purple outline.
4. Give huge shiny eyes: Giant eyes with stars inside.
5. Add blush and shine: Pink cheeks and glossy hair.
6. Decorate the room: Hearts, flags, a round window.
7. Make it springy: They squash and stretch like jelly.
8. Sprinkle little charms: Twinkles, hearts and a sweat drop.

## Tools and commands
Python 3 writes SVG; headless Chromium (Playwright's headless shell, own temporary profile) shoots it. ffmpeg encodes. No paid tools, no uploads, no library code copied.
- One picture: `python3 draw.py --t 2.3 --out still.png`
- One making step: `python3 draw.py --step 3 --out step-3.png`; all step pictures: `python3 draw.py --step-pictures`
- Words: `python3 draw.py --steps-json` (the table STEPS and PICS in draw.py)
- Film: `python3 draw.py --all frames-chibi --from 0 --to 40` (then 40-80, 80-120), then `ffmpeg -framerate 30 -i frames-chibi/%03d.png -c:v libx264 -pix_fmt yuv420p -crf 23 -an sample.mp4`
- sheet.jpg: pictures 0 15 30 42 54 63 69 78 90 96 104 116, 6 by 2.

Measured: about 0.4 s per picture, one at a time.

## Movement
A damped spring on both figures after each push, the shock and the blink.

## Reused and new
Reused: story.py timing (copied from the cartoon sample). New: draw.py and lib.py (shapes of man, cat, cup, room, the movement and the step switch).
