# Carved black print

Making steps (the STEPS table in draw.py; `--step n`)

| Step | What the code does |
|---|---|
| 1 | Outlines with chiselled edges |
| 2 | Solid black areas |
| 3 | White gouge cuts |
| 4 | Black cuts: face, fur, small ridges |
| 5 | Sun rays, hatched patch behind the cat, frame |
| 6a, 6b | On threes; figures re-cut each pose |
| 7 | Rough edges, ink misses, cream paper (the finished still) |

Movement: on threes (10 a second); each pose shifts the cuts and edges of the figures by a hair. The room is not re-cut.

Patterns over moving parts: cuts belong to their shapes and move with them. The ink misses and rough-edge noise stay fixed to the page on purpose, so they do not crawl.

Tools: Python writes SVG, headless Chromium (Playwright shell) shoots it, Python with numpy and PIL for the print pass, ffmpeg makes sample.mp4 (libx264, yuv420p, 30 a second), PIL makes sheet.jpg (12 pictures, 6 by 2).
Commands (Python is /opt/homebrew/opt/python@3.11/bin/python3.11): `draw.py --t 2.3 --out still.png`, `draw.py --step 6a --out step-6a.png`, `draw.py --all frames-woodcut --from 0 --to 40` (three parts of 40; only the distinct poses are drawn, the rest are copied), then `ffmpeg -framerate 30 -i frames-woodcut/%03d.png -c:v libx264 -crf 23 -pix_fmt yuv420p sample.mp4`.
Measured on this Mac, one drawing process: about 0.6 s per drawn picture.
Reused: story.py from samples/cartoon, unchanged (same timing); nothing from the stash or the library code.
New: draw.py, base.py.
