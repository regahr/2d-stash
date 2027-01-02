# Moving diagram

## Making steps
1. Mark the three places: you, cat, coffee, on the desk line.
2. Draw each as a thin-line figure.
3. Colour them; add the sight line, ghost box and fall path.
4. Add the attention gauge, counters, the pleased bar and the few words.

## Tools
Python writes SVG, headless Chromium shoots it, ffmpeg encodes.

## Commands
```
python3 draw.py --t 2.3 --out still.png [--step 1..4]
python3 draw.py --all <frames> --from 0 --to 120
ffmpeg -framerate 30 -i <frames>/%03d.png -c:v libx264 -crf 20 -preset slow -pix_fmt yuv420p -movflags +faststart sample.mp4
```

## Times measured
One picture 0.3 s; about 31 s for the 120 pictures, 2 at a time.

## Reused and new
Timing and coffee drops from marker/story.py. All shapes are new. Words used: attention, work, cat, coffee, coffees, pushes, pleased, you, edge. Nothing taken from the stash.
