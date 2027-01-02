# Pixel art

## Making steps
1. Draw each shape on a 180x320 grid, outline added around it.
2. Fill from a fixed palette of 40 named colours.
3. Shade and window light with checker dithering.
4. Place faces, stripes and shock marks; enlarge 6 times with hard pixels, 12 pictures a second.

## Tools
Python only (own tiny pixel canvas), ffmpeg for enlarging and encoding. No browser.

## Commands
```
python3 draw.py --t 2.3 --out still.png [--step 1..4]
python3 draw.py --video sample.mp4
```

## Times measured
One picture 0.2 s; 9 s for the film.

## Reused and new
Timing from marker/story.py. All shapes, person and cat are new. Nothing taken from the stash.
