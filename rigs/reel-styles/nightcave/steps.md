# Quiet night with warm glows: making steps

1. SVG flat shapes, no outlines.
2. Arch window: sky, moon, stars, hills.
3. Candle with flickering flame, warm edge light and glows.
4. Cool moon edge light, eye glow, specks, vignette, grain.

## Tools and commands

Python 3 writes SVG, headless Chromium (Playwright's headless shell) shoots it, ffmpeg encodes. All free.

    python3 draw.py --t 2.3 --out still.png          # one picture
    python3 draw.py --t 2.3 --step 1 --out step-1.png # making steps 1 to 4
    ./make.sh <frames-folder>                         # 120 pictures (2 at a time), sample.mp4, sheet.jpg, still, steps

Measured: full run about 100 s, sample.mp4 0.4 MB.

Reused: story.py from samples/marker, unchanged (timing, cup, coffee). kit.py and make.sh are shared by photocopy, idphoto, storytime and nightcave (a copy in each).
New: draw.py (own shapes for person and cat). kit.py changes on top of story.py: eyes go to the floor then to the cat, flat stare at the end, cup comes to rest on the floor, tapered front leg.
No stash parts. No human hand shows.
