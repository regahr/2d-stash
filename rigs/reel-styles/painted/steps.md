# Painted 2D: warm evening light

1. The evening sky, roofs and sun behind the window.
2. The room in flat layers at real distances: wall with soft paint strokes, shelf, curtain, floor, desk.
3. The person (soft face, hair in big painted masses), the cat (in parts) and the cup, with a lit side, a shadow side and a warm rim.
4. A strong beam from the window over the desk, dust in it, a house plant in front of the lens.
5. Movement by the scene times, the coffee as a loose ribbon that breaks into drops, a slow camera push.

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
    $PY sample.py --sheet sheet.jpg                (3 s)

Measured, one part after another: 11, 9, 20, 23, 10 s; join 2 s; about 75 s in all. The fall (2.2 to 2.8 s) is slow to draw because each picture is taken nine times, for the smear.

## Reused and new
- From 2d-stash/rigs/painted-2d, copied unchanged: kit.py, light.py (the Light class), render.py.
- New: actors.py (timing, the same in both styles, then this style's own shapes), paint.py (room and look), sample.py. The cat is new.

## Making-step pictures
`$PY steps.py` writes step-1.png to step-4.png (about 2 s). steps.json holds the plain words.
1. The bare shapes from actors.py. 2. The flat layers (room, person, desk with cat and cup) pulled apart as sheets. 3. The layers put together before the light: plain colours, no beam, dust, leaves or grain. 4. The finished still.
