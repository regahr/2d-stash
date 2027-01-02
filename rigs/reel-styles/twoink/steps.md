# Two-ink poster

Making steps (the STEPS table in draw.py; `--step n`)

| Step | What the code does |
|---|---|
| 1 | Blue drum as smooth tones |
| 2 | Blue drum screened into dots |
| 3 | Pink drum alone |
| 4 | Both drums, overprint, in register |
| 5 | Pink drum off register |
| 6a, 6b | On twos; pink slip changes per pose |
| 7 | Grain, uneven ink, paper (the finished still) |

Movement: on twos (15 a second); the pink drum moves up to 2 pixels from pose to pose, zero at 2.3 s.

Patterns over moving parts: dot screens and grain are fixed to the page on purpose, as on a fresh print each pose; flat solid areas carry most moving parts, so the dots do not draw the eye.

The man's face uses a finer dot screen than the rest; that patch follows his head.

Tools: Python writes SVG, headless Chromium (Playwright shell) shoots it, Python with numpy and PIL for screens and overprint, ffmpeg makes sample.mp4 (libx264, yuv420p, 30 a second), PIL makes sheet.jpg (12 pictures, 6 by 2).
Commands (Python is /opt/homebrew/opt/python@3.11/bin/python3.11): `draw.py --t 2.3 --out still.png`, `draw.py --step 6a --out step-6a.png`, `draw.py --all frames-twoink --from 0 --to 40` (three parts of 40; only the distinct poses are drawn, the rest are copied), then `ffmpeg -framerate 30 -i frames-twoink/%03d.png -c:v libx264 -crf 28 -pix_fmt yuv420p sample.mp4`.
Measured on this Mac, one drawing process: about 1.5 s per drawn picture.
Reused: story.py from samples/cartoon, unchanged (same timing); nothing from the stash or the library code.
New: draw.py, base.py.
