# Photocopy and highlighter: making steps

1. SVG shapes drawn by code: figures with thick black lines, plain white fills.
2. Solid black plus coarse dot patterns (SVG patterns), white paper halo round each figure.
3. Copier finish: rough edges (turbulence displacement, changes four times a second or so), toner flecks and clouds, streak, dirt specks, crooked sheet with dark edges.
4. Yellow marker path multiplied over the cup, swiped on from 2.16 to 2.30 s; it stays on the cup to the floor.

## Tools and commands

Python 3 writes SVG, headless Chromium (Playwright's headless shell) shoots it, ffmpeg encodes. All free.

    python3 draw.py --t 2.3 --out still.png          # one picture
    python3 draw.py --t 2.3 --step 1 --out step-1.png # making steps 1 to 4
    ./make.sh <frames-folder>                         # 120 pictures (2 at a time), sample.mp4, sheet.jpg, still, steps

Measured: full run about 80 s, sample.mp4 2.9 MB.

Reused: story.py from samples/marker, unchanged (timing, cup, coffee). kit.py and make.sh are shared by photocopy, idphoto, storytime and nightcave (a copy in each).
New: draw.py (own shapes for person and cat). kit.py changes on top of story.py: eyes go to the floor then to the cat, flat stare at the end, cup comes to rest on the floor, tapered front leg.
No stash parts. No human hand shows.
