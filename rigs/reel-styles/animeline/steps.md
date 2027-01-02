# Clean manga line

Making steps
1. Pencil: blue outlines and perspective guides.
2. Clean ink lines, white fill.
3. Black hair, light flat colour, eyes.
4. Perspective floor, dot tone on the wall, shade, manga speed lines at the surprise.

Tools: Python writes SVG, headless Chromium (Playwright shell) shoots it, ffmpeg makes sample.mp4 (libx264, crf 23, yuv420p, 30 a second) and sheet.jpg.
Commands: `python3 draw.py --t 2.3 --out still.png` draws one moment, `python3 draw.py --all <dir> --from 0 --to 40` draws the pictures (three parts of 40), `--step 1..4` draws the making steps.
Measured on this Mac, 2 drawing processes: 120 pictures in about 32 s.
Reused: story.py from samples/cartoon (same timing; where the person looks tuned so floor and cat read apart); nothing from the stash.
New: draw.py, kit.py (cat's flowing front leg, loose coffee stream).
