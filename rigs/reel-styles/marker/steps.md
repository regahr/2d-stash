# Marker lines and lamp light: how it is made

1. Paint the night-blue room, window, shelf and floor rug.
2. Draw round heads and soft bodies; each shape gets colour, a soft purple shadow, a gold edge toward the lamp and a thick dark line.
3. Hang the lamp with its cone of light, and the man's shadow on the wall.
4. Shake every line a little, the same way in every picture, so it looks drawn by hand.
5. Lay dust in the light, a warm glow, dark corners and grain, then shoot it with headless Chromium.

Tools: Python 3 writes SVG, headless Chromium takes the picture.

    python3 draw.py --t 2.3 --out still.png
    python3 draw.py --all <frames folder> --from 0 --to 40      # then 40 to 80, 80 to 120
    ffmpeg -framerate 30 -i <frames folder>/%03d.png -frames:v 120 -an -c:v libx264 -preset slow -crf 22 -maxrate 5000k -bufsize 8000k -pix_fmt yuv420p -movflags +faststart sample.mp4

Movement: a little loose; the lines are redrawn 8 times a second.

Measured on this Mac: all 120 pictures 59 s (3 parts, 18 to 23 s each), 2 at a time; video 2 s; sample.mp4 1.1 MB. sheet.jpg shows 12 moments.

Reused from the stash: nothing. The idea of the look comes from runs/direction-test/film.
New: `draw.py`, `story.py` (timing and shooting).

Step pictures (step-1.png to step-4.png, step 4 equals still.png): 1 pen lines, 2 flat colour, 3 shading and gold edges, 4 lamp light, dust, dark corners and grain.

    python3 draw.py --t 2.3 --step 1 --out step-1.png      # same for 2, 3, 4
