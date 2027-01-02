# Old Japanese print

Making steps (the STEPS table in draw.py; `--step n`)

| Step | What the code does |
|---|---|
| 1 | Key block only: brush outlines of changing width |
| 2 | Colour block, flat |
| 3 | Bokashi fades (sky, window, floor, desk) |
| 4 | Patterns (half-circle waves, shirt crests) |
| 5 | Key block printed over the colour, 2 pixels off |
| 6a, 6b | Held poses; the coffee wave rises and curls |
| 7 | Paper, mottling, wood grain in the sky only (the finished still) |

Movement: held poses; the wave unrolls and then curls further while it falls.

Patterns over moving parts: wave patterns and crests sit on their own shapes. Paper and grain stay fixed to the page on purpose, as on one sheet.

The wave and every figure are own drawings; no existing print is copied.

Tools: Python writes SVG, headless Chromium (Playwright shell) shoots it, Python with numpy and PIL to join the two blocks and add paper, ffmpeg makes sample.mp4 (libx264, yuv420p, 30 a second), PIL makes sheet.jpg (12 pictures, 6 by 2).
Commands (Python is /opt/homebrew/opt/python@3.11/bin/python3.11): `draw.py --t 2.3 --out still.png`, `draw.py --step 6a --out step-6a.png`, `draw.py --all frames-woodblock --from 0 --to 40` (three parts of 40; only the distinct poses are drawn, the rest are copied), then `ffmpeg -framerate 30 -i frames-woodblock/%03d.png -c:v libx264 -crf 23 -pix_fmt yuv420p sample.mp4`.
Measured on this Mac, one drawing process: about 1.5 s per drawn picture.
Reused: story.py from samples/cartoon, unchanged (same timing); nothing from the stash or the library code.
New: draw.py, base.py.
