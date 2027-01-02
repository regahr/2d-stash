# Space: how it is made

1. Fill the room with a deep purple gradient and light strips.
2. Open a huge arched window: sky gradient, stars, ringed planet, moon, cloud, far towers.
3. Build the man, cat and things from rounded geometric shapes with no outlines, using hard faces of light and dark.
4. Add the glow: window edge, desk edge, rim light from the window, ring on the floor.
5. Darken the bottom a little, then shoot it with headless Chromium.

Tools: Python 3 writes SVG, headless Chromium takes the picture.

    python3 draw.py --t 2.3 --out still.png
    python3 draw.py --all <frames folder> --from 0 --to 40      # then 40 to 80, 80 to 120
    ffmpeg -framerate 30 -i <frames folder>/%03d.png -frames:v 120 -an -c:v libx264 -preset slow -crf 22 -maxrate 5000k -bufsize 8000k -pix_fmt yuv420p -movflags +faststart sample.mp4

Movement: smooth and floating; planets, moon and cloud drift slowly.

Measured on this Mac: all 120 pictures 42 s (3 parts, 13 to 16 s each), 2 at a time; video 1 s; sample.mp4 0.5 MB. sheet.jpg shows 12 moments.

Reused from the stash: nothing.
New: `draw.py`, `story.py` (timing and shooting).

Step pictures (step-1.png to step-4.png, step 4 equals still.png): 1 bare grey shapes, 2 colour fades and faces, 3 planets and sky, 4 glow.

    python3 draw.py --t 2.3 --step 1 --out step-1.png      # same for 2, 3, 4
