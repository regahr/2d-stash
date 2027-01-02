# Thick swirling paint: how it is made

1. Lay flat colour shapes. Cover the picture with plain patches: wall, lamp, window, man, cat, desk and coffee.
2. Swirl the wall. Paint the wall in level strokes that curl round the lamp light and round the man's head. Paint the floor too.
3. Turn the window sky. Fill the window with strokes turning in circles.
4. Stroke along each form. Paint the man, cat and table with strokes that follow their shapes, fanning around the eyes.
5. Comb in bristle grooves. Split every stroke into lighter and darker threads.
6. Draw faces and edges. Add the eyes, brows, mouth, nose, whiskers and a dark rim around the main shapes.
7. Raise the paint. Light one side of every stroke and shade the other.
8. Let the strokes drift. Redraw the picture a little less often than film does, and slide the wall and sky strokes slowly along their paths.

Tools: Every mark is a PIL line in a colour layer and a height layer; numpy lights the height. ffmpeg makes the video.

    /opt/homebrew/opt/python@3.11/bin/python3.11 draw.py --t 2.3 --out still.png
    /opt/homebrew/opt/python@3.11/bin/python3.11 draw.py --step 3 --out step-3.png        # 1 to 8, 8a, 8b; the list is STEPS in draw.py
    /opt/homebrew/opt/python@3.11/bin/python3.11 draw.py --all frames-swirl --from 0 --to 60   # then the rest
    ffmpeg -framerate 30 -i frames-swirl/%03d.png -frames:v 120 -an -c:v libx264 -preset medium -crf 23 -maxrate 6000k -bufsize 3000k -pix_fmt yuv420p -movflags +faststart sample.mp4

Measured on this Mac, one drawing process: about 3.1 s one picture (1.3 s after the first in one run); all 120 about 150 s (3 parts); redrawn on threes.

Files: draw.py, geom.py, story.py (unchanged).
New: draw.py (own man, cat, room and cup shapes). No library code or characters copied.
