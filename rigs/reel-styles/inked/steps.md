# Bold ink cartoon

Making steps
1. Ink: every shape as an even black outline on paper white.
2. Flat colour.
3. Room patterns, props and face detail.
4. One shadow tone per shape, hard shadow on the tiles, fine grain.

Tools: Python writes SVG, headless Chromium (Playwright shell) shoots it, ffmpeg makes sample.mp4 (libx264, crf 23, yuv420p, 30 a second) and sheet.jpg.
Commands: `python3 draw.py --t 2.3 --out still.png` draws one moment, `python3 draw.py --all <dir> --from 0 --to 40` draws the pictures (three parts of 40), `--step 1..4` draws the making steps.
Measured on this Mac, 2 drawing processes: 120 pictures in about 52 s.
Reused: story.py from samples/cartoon (same timing; where the person looks tuned so floor and cat read apart); cel (colour plus one shifted shadow tone) follows our own film6 kit.py; nothing copied from the stash.
New: draw.py, kit.py (cat's flowing front leg, loose coffee stream).
