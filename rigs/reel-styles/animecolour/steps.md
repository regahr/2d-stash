# Anime film in colour: making steps

1. Draw thin clean lines: Fine coloured outlines, not black.
2. Lay flat colours: One clear colour for each part.
3. Add one hard shadow: A darker shape on one side.
4. Fill the big eyes: Colour rings and white lights.
5. Paint sky and room: Big clouds, a window, a warm wall.
6. Let hair and light move: Hair, curtain and clouds drift.
7. Pour in the sunlight: Glow, sun rays and dimmer edges.
8. Float dust and glints: Small specks shine in the air.

## Tools and commands
Python 3 writes SVG; headless Chromium (Playwright's headless shell, own temporary profile) shoots it. ffmpeg encodes. No paid tools, no uploads, no library code copied.
- One picture: `python3 draw.py --t 2.3 --out still.png`
- One making step: `python3 draw.py --step 3 --out step-3.png`; all step pictures: `python3 draw.py --step-pictures`
- Words: `python3 draw.py --steps-json` (the table STEPS and PICS in draw.py)
- Film: `python3 draw.py --all frames-animecolour --from 0 --to 40` (then 40-80, 80-120), then `ffmpeg -framerate 30 -i frames-animecolour/%03d.png -c:v libx264 -pix_fmt yuv420p -crf 23 -an sample.mp4`
- sheet.jpg: pictures 0 15 30 42 54 63 69 78 90 96 104 116, 6 by 2.

Measured: about 0.5 s per picture, one at a time.

## Movement
Hair, curtain and clouds drift; one slow blink into a long happy face with a head tilt.

## Reused and new
Reused: story.py timing (copied from the cartoon sample). New: draw.py and lib.py (shapes of man, cat, cup, room, the movement and the step switch).
