# Flat jointed cartoon: how it is made

1. Lay the flat colour areas: tiled green wall, window, lower wall, floor.
2. Draw the man, laptop and cat as jointed flat shapes; each gets one hard shadow shape.
3. Put a flat drop shadow of the same figures on the wall behind them.
4. Add the desk, cup, coffee and the small surprise marks.
5. Lay paper grain over the whole picture, then shoot it with headless Chromium.

Tools: Python 3 writes SVG, headless Chromium (Playwright's headless shell) takes the picture.

    python3 draw.py --t 2.3 --out still.png
    python3 draw.py --all <frames folder> --from 0 --to 40      # then 40 to 80, 80 to 120
    ffmpeg -framerate 30 -i <frames folder>/%03d.png -frames:v 120 -an -c:v libx264 -preset slow -crf 22 -maxrate 5000k -bufsize 8000k -pix_fmt yuv420p -movflags +faststart sample.mp4

Movement: quick poses that go a little past and settle.

Measured on this Mac: all 120 pictures 38 s (3 parts of about 13 s), 2 at a time; video 3 s; sample.mp4 1.2 MB. sheet.jpg shows 12 moments.

Reused from the stash: `es_teh.py` (copied from 2d-stash/sprites/es-teh): shapes, shading clips, eyes, limbs, drop shadow. Look follows sprites/picture-day.
New: `draw.py` (man, cat, room, cup), `story.py` (timing and shooting).

Step pictures (step-1.png to step-4.png, step 4 equals still.png): 1 the cut shapes in one colour, 2 flat colours, 3 faces and details, 4 shadows and paper grain.

    python3 draw.py --t 2.3 --step 1 --out step-1.png      # same for 2, 3, 4
