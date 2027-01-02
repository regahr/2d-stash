# Glowing little hero

## Making steps
1. Paint several hill layers, each moving at its own depth.
2. Add sky, moon, desk, the white figure with red scarf, cat and cup.
3. Blur a coloured copy of each figure behind it; add hill rims.
4. Warm lamp light, drifting sparks, dark corners.

## Tools
Python writes SVG, headless Chromium, ffmpeg.

## Commands
```
python3 draw.py --t 2.3 --out still.png [--step 1..4]
python3 draw.py --all <frames> --from 0 --to 120
ffmpeg -framerate 30 -i <frames>/%03d.png -c:v libx264 -crf 20 -preset slow -pix_fmt yuv420p -movflags +faststart sample.mp4
```

## Times measured
One picture 0.8 s; about 68 s for the 120 pictures, 2 at a time.

## Reused and new
Timing, slosh and drops from marker/story.py. Figures, hills and landing burst are new. Nothing taken from the stash.
