# Cartoon in a real place

## Making steps
1. Draw the person and cat as outlined shapes.
2. Fill flat colour.
3. Build the room by code: blurred window and shelves, out-of-focus lamps, grained wooden desk, metal laptop.
4. Shade left sides, warm the window side, contact shadows thrown left, grain and dark corners.

## Tools
Python writes SVG, headless Chromium, ffmpeg. No photo used.

## Commands
```
python3 draw.py --t 2.3 --out still.png [--step 1..4]
python3 draw.py --all <frames> --from 0 --to 120
ffmpeg -framerate 30 -i <frames>/%03d.png -c:v libx264 -crf 20 -preset slow -pix_fmt yuv420p -movflags +faststart sample.mp4
```

## Times measured
One picture 1.3 s; about 69 s for the 120 pictures, 2 at a time.

## Reused and new
Timing, slosh and drops from marker/story.py. Person, cat and room are new. Nothing taken from the stash.
