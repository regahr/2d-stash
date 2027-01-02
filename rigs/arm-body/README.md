# arm-body: is this arm and hand one a person would really make?

A posable 3D body (Meta MHR) that gets the palm side, thumb, elbow and wrist right, and checks our flat cartoon arms against it.

**Version 2** (2026-12-31): stricter for a flat thing given, taken or put up; reads close-ups and the moving sketch; a hand that was never checked is a fail. Version 1: commit 334a80b.

## When to use
- Before drawing a pose: `suggest.py` gives the elbow place, f, n, thumb side, view, a HOLDS row and guide pictures.
- After drawing, before rendering a film: `naturalcheck.py` on the whole film.
- For movement: `move.py`.

## Setup (once)
    ./setup.sh                      # pinned wheels + model files (sha256 checked) into ~/.cache/arm-body
    export ARM_BODY_HOME=/some/dir  # optional, another place; set it the same for every run
    ./run selftest.py               # all known good and wrong cases. Faster: start flat, solid, suggest and move side by side
Needs uv, curl, unzip, ffmpeg. About 1.7 GB, nothing of it in git. Always start scripts with `./run`: it clears the environment.

## Commands
    ./run naturalcheck.py <film hands folder or holds.py or rows.json> [--only NAME] [--full] [--json out.json]
    ./run suggest.py --side right --shoulder -228 -1190 --wrist -420 -1010 --upper 320 --holds stick --out out/
    ./run pose.py --side right --wrist -41 131 15 --f -1 0 0.15 --use tool --hold stick --out out/
    ./run move.py lift --out out/
    ./run move.py from-to flowers glasses --out out/
    ./run move.py check frames.json
Exit code 1 = something fails.

`--holds`: stick, pinch, paper, glass, nothing, table. `--upper` = the character's upper arm at full length, in picture pixels.

rows.json: `{"rows":[{"name","who","hand":"right|left","shoulder":[x,y],"elbow":[x,y],"wrist":[x,y],"f":deg,"n":word or [x,y,z],"draw","why"?,"upper"?,"fore"?}]}`
Picture pixels, y down. f: 0 = fingers up, 90 = picture right. n as in the film's holds.py. Arm lengths are the longest drawn per `who`, so give all of a film's rows together.
`holds.py` or a folder only works for films drawn like dinner-with-her-dad. film_rows.py reads its full poses, its close-ups and every place where an arm rests in ../sketch/sketch.py. Other films: write rows.json with the close-ups and the resting places too. The way between two resting places: `move.py check`.

## What it judges
1. Elbow: drawn above the line shoulder-wrist on an arm that reaches out; or held up however the depth is read.
2. Forearm, wrist, upper arm: fails only if no depth reading stays inside daily-life ranges.
3. Palm: "unusual, say why" when it is more than 70 degrees from what the arm picks by itself. Add `why=` to the row to allow it.
   For a flat thing given, taken or put up (draw 'pinch' or 'offer', or use 'give' in the row) the limit is 30: palm to the viewer, thumb on top.
   Judged only for these, for hands holding a tool and for free hands. Not for a hand lying on something, or a page being read.

Why 30: Rega refused three hands (Mia gives, Ben takes, Ben at the fridge, all palm down): 45 to 54 at best. The redraws score 0 to 23.

Why 70: in dinner-with-her-dad, full search, the good tool and free hands score 0 to 48; the rejected dad-serves 127; a hanging palm turned to the front 90 to 102. Forearm turn alone was tried and does not separate them (the shoulder takes up the turn: 21 for the front palm, under some good arms).

## What it cannot do
- A flat drawing has no depth. It gives the drawing the benefit of every doubt, so it misses some wrong arms.
- A FLAT hand with the thumb down on a surface (the slap) looks the same to the numbers as a wrong one. It is not judged.
- The arm only, one at a time. No two-hand holds, no hand against face or body, no clothes beyond flat colours.
- Finger shapes of the flat drawing are not checked.
- Guide pictures use our body and camera, not the film character's proportions (`to_picture` in the json maps them).
- Films' frames: `move.py check` sees jumps, over-long forearm, a folded-back hand and an elbow flipping in 2D; true joint limits only with 3D frames.
- The serves fork still shows a small gap under the thumb.

## Numbers that are our own choice
70 (palm), 0.35 (elbow held up), 10 degrees slack, 90 (upper arm turn, drawn arms), jump thresholds, all solver weights. Joint ranges: CDC, StatPearls (not verified at source), Gates 2016 (its text does not say which sign is which, so bands are symmetric).

## Licence
MHR code and model files: Apache 2.0, Meta (LICENSES/). Downloaded from github.com/facebookresearch/MHR release v1.2.2 and PyPI wheels. Gates et al. 2016: PMC4690598.
