# Old crime film

## Making steps
1. Cut the plain shapes: Everything starts as flat grey cut-outs.
2. Make everything round: Soft light turns flat shapes into solid ones.
3. Switch on one lamp: One hard light from the side.
4. Slice it with blinds: Stripes of light cross wall, man and floor.
5. Throw shadows on wall: Man and cat cast hard shadows behind.
6. Edge the cup with light: A bright rim pulls the eye to coffee.
7. Let the rain run: Rain streaks and drops cover the window.
8. Creep the camera closer: The view slowly moves in on them.
9. Age it like film: Grain, deep blacks and fine scratches.

## Tools and commands
python3.11 with numpy and PIL, ffmpeg (H.264, two passes). No browser, no library code copied.
draw.py: every shape is a distance field with a puffed-up height, so one hard light can fall on it; the switch list is STEPS in draw.py.
- One picture: /opt/homebrew/opt/python@3.11/bin/python3.11 draw.py --t 2.3 --out still.png
- One making step: draw.py --step 3 --out step-3.png
- All frames, in parts: draw.py --all frames-noir --from 0 --to 40 (then 40-80, 80-120)
- Time measured: about 2.5 s a picture, 120 pictures in about 5 minutes

## Reused and new
story.py (timing) copied from reel-styles/samples/cartoon. Nothing from the stash. New: engine.py, the man and cat shapes, the lighting.
