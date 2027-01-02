# Black and white shapes

## Making steps
1. Cut black shapes: Only solid black on white.
2. Cut white holes: Faces appear as holes in the black.
3. Throw the coffee: One wide splash and a few drops.
4. Swap across a line: Past the line, black turns white.
5. Swing the line: The spill throws the line across.

## Tools and commands
python3.11 with numpy and PIL, ffmpeg (H.264, two passes). No browser, no library code copied.
draw.py: shapes are ink or holes at twice the size, then swapped across a swinging line and brought down to size; edge pixels are the only in-between tones; the switch list is STEPS.
- One picture: /opt/homebrew/opt/python@3.11/bin/python3.11 draw.py --t 2.3 --out still.png
- One making step: draw.py --step 3 --out step-3.png
- All frames, in parts: draw.py --all frames-blackwhite --from 0 --to 40 (then 40-80, 80-120)
- Time measured: about 1.5 s a picture, 120 pictures in about 3 minutes

## Reused and new
story.py (timing) copied from reel-styles/samples/cartoon. Nothing from the stash. New: engine.py (double size), the graphic shapes, the line.
