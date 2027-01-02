# Big-head web comic

Making steps
1. Rough shapes in two greys.
2. Flat colour.
3. Thin lines and simple faces.
4. Blurred grey backdrop (window, shelf) and soft contact shadows.

Tools: Python writes SVG, headless Chromium (Playwright shell) shoots it, ffmpeg makes sample.mp4 (libx264, crf 23, yuv420p, 30 a second) and sheet.jpg.
Commands: `python3 draw.py --t 2.3 --out still.png` draws one moment, `python3 draw.py --all <dir> --from 0 --to 40` draws the pictures (three parts of 40), `--step 1..4` draws the making steps.
Measured on this Mac, 2 drawing processes: 120 pictures in about 37 s.
Reused: story.py from samples/cartoon (same timing; where the person looks tuned so floor and cat read apart); nothing from the stash.
New: draw.py, kit.py (cat's flowing front leg, loose coffee stream).
