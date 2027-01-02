# Little gold tiles

## Making steps
1. Draw the plan: Flat colours show where everything goes.
2. Cut figures into rows: Tiles follow the shape of each part.
3. Lay the gold ground: Gold wall, blue window, red stone below.
4. Flow gold around them: Two gold rows follow each outline.
5. Set eyes in glass: Whole cut pieces make eyes and mouth.
6. Drop loose tiles: The coffee falls as brown tiles.
7. Tilt every tile: Each tile catches light its own way.
8. Let glints run: A band of light sweeps the gold.

## Tools and commands
python3.11 with numpy and PIL, ffmpeg (H.264, two passes). No browser, no library code copied.
draw.py: every shape is cut into rows along its own outline, each tile with its own tone and lean; figures hold each pose for a tenth of a second; the switch list is STEPS.
- One picture: /opt/homebrew/opt/python@3.11/bin/python3.11 draw.py --t 2.3 --out still.png
- One making step: draw.py --step 3 --out step-3.png
- All frames, in parts: draw.py --all frames-mosaic --from 0 --to 40 (then 40-80, 80-120)
- Time measured: about 3.2 s a picture, 120 pictures in about 6 to 7 minutes

## Reused and new
story.py (timing) copied from reel-styles/samples/cartoon. Nothing from the stash. New: engine.py, the tile laying, the icon man and heraldic cat.
