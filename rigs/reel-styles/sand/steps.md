# Sand on a light table

## Making steps
1. Light the glass: An empty, warm lit table.
2. Spread a thin veil: A light dusting, swept with the hand.
3. Pour the dark piles: Heaps of sand make the round shapes.
4. Wipe faces with fingers: Clearing sand lets the light draw eyes.
5. Comb hair and fur: A fingernail scratches the fine lines.
6. Throw the coffee: Dense sand leaps out of the tipped cup.
7. Melt into the next: One pose is pushed into the next.
8. Show every grain: Grain and the lamp glow finish it.

## Tools and commands
python3.11 with numpy and PIL, ffmpeg (H.264, two passes). No browser, no library code copied.
draw.py: one map of sand thickness over an amber lamp; a pose is built ten times a second and each melts into the next; the switch list is STEPS.
- One picture: /opt/homebrew/opt/python@3.11/bin/python3.11 draw.py --t 2.3 --out still.png
- One making step: draw.py --step 3 --out step-3.png
- All frames, in parts: draw.py --all frames-sand --from 0 --to 40 (then 40-80, 80-120)
- Time measured: about 2 s a picture with saved poses, 120 pictures in about 4 minutes

## Reused and new
story.py (timing) copied from reel-styles/samples/cartoon. Nothing from the stash. New: engine.py, the sand piles, wipes, grains and melt.
