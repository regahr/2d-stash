# Shadow: one green lamp

1. A dark room whose wall and haze keep some lamp light, so dark shapes stand out; night window, quiet shelf and curtain.
2. The person (three-quarter, facing the cat), a tall slim cat and the cup as almost black shapes.
3. A thin lit line and a little light on the lamp side; only the eyes are bright; a soft pool of light on the floor.
4. A jointed desk lamp, its cone and dust, black leaves in front of the lens.
5. Movement by the scene times (same timing as the painted one), a slow camera push.

## Commands (run in this folder)
    export PYTHONDONTWRITEBYTECODE=1
    PY=<project>/runs/men-reels/film/.venv/bin/python
    $PY sample.py --t 2.3 --out still.png          (1.3 s)
    $PY sample.py --film p1.mp4 --from 0 --to 1.3
    $PY sample.py --film p2.mp4 --from 1.3 --to 2.2
    $PY sample.py --film p3.mp4 --from 2.2 --to 2.5
    $PY sample.py --film p4.mp4 --from 2.5 --to 2.8
    $PY sample.py --film p5.mp4 --from 2.8 --to 4
    $PY sample.py --join sample.mp4 p1.mp4 p2.mp4 p3.mp4 p4.mp4 p5.mp4
    $PY sample.py --sheet sheet.jpg                (2 s)

Measured, one part after another: 7, 6, 13, 17, 6 s; join 2 s; about 51 s in all. The fall (2.2 to 2.8 s) is slow to draw because each picture is taken nine times, for the smear.

## Reused and new
- From 2d-stash/rigs/bridge-2d, copied unchanged: kit.py, render.py.
- New: actors.py (timing, the same in both styles, then this style's own shapes), paint.py (room and look), sample.py. The cat is new.

## Making-step pictures
`$PY steps.py` writes step-1.png to step-4.png (about 2 s). steps.json holds the plain words.
1. The bare shapes from actors.py. 2. The flat layers (room, person, desk with cat and cup) pulled apart as sheets. 3. The layers put together before the lit lines: lamp on the wall, no edge light, cone, leaves or grain. 4. The finished still.
