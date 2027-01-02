# Tiny cut-open room

## Making steps
1. Project floor, walls, desk and props onto exact isometric coordinates.
2. Add person, cat and cup as round figures on the same grid, in grey.
3. Colour: top, left and right faces each their own tone.
4. Soft shadows, window light on the floor, backdrop and ground shadow.

## Tools
Python writes SVG (own isometric projection), headless Chromium, ffmpeg.

## Commands
```
python3 draw.py --t 2.3 --out still.png [--step 1..4]
python3 draw.py --all <frames> --from 0 --to 120
ffmpeg -framerate 30 -i <frames>/%03d.png -c:v libx264 -crf 20 -preset slow -pix_fmt yuv420p -movflags +faststart sample.mp4
```

## Times measured
One picture 0.5 s; about 22 s for the 120 pictures, 2 at a time.

## Reused and new
Timing from marker/story.py. Room, person, cat, fall and floor spill are new. Nothing taken from the stash.
