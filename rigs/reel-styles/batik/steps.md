# Batik

Making steps (the STEPS table in draw.py; `--step n`)

| Step | What the code does |
|---|---|
| 1 | Wax lines only, on pale cloth (dye colours replaced by the cloth colour) |
| 2 | Filler patterns in wax |
| 3 | Indigo dye |
| 4 | Soga brown dye |
| 5 | Wax off: wax colour becomes cream |
| 6a, 6b | Held poses; the coffee pattern grows |
| 7 | Crackle, dye mottling, weave (the finished still) |

Movement: held poses (6 to 10 a second, faster around the fall); the coffee pattern grows and gains curls.

Patterns over moving parts: patterns are tied to their own shape and move with it (head, cat, cup, coffee, paw). The wall pattern, crackle and weave stay fixed to the cloth on purpose; the crackle is faded over the face.

Motifs used: kawung (wall, cat chest, cup), parang (the man's shirt only, small scale), mega mendung clouds (window), tumpal (floor border), cecek dots, sawut strokes, ukel curls, wood-grain lines (galaran style) on the desk.
The motifs were drawn from memory and have not been checked against a reference. Parang and kawung were once court-restricted motifs in Java.

Tools: Python writes SVG, headless Chromium (Playwright shell) shoots it, Python with numpy and PIL for the cloth pass, ffmpeg makes sample.mp4 (libx264, yuv420p, 30 a second), PIL makes sheet.jpg (12 pictures, 6 by 2).
Commands (Python is /opt/homebrew/opt/python@3.11/bin/python3.11): `draw.py --t 2.3 --out still.png`, `draw.py --step 6a --out step-6a.png`, `draw.py --all frames-batik --from 0 --to 40` (three parts of 40; only the distinct poses are drawn, the rest are copied), then `ffmpeg -framerate 30 -i frames-batik/%03d.png -c:v libx264 -crf 23 -pix_fmt yuv420p sample.mp4`.
Measured on this Mac, one drawing process: about 1.1 s per drawn picture.
Reused: story.py from samples/cartoon, unchanged (same timing); nothing from the stash or the library code.
New: draw.py, base.py.
