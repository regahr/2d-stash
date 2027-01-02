# Blue pen scribble: how it is made

1. Take squared paper. Start with a pale squared page with holes down the side.
2. Sketch the outlines. Draw every shape twice in quick, loose lines that overshoot a little.
3. Loop in the volume. Scribble small loops inside each shape.
4. Loop more for shadow. Go over the shaded sides again with closer loops.
5. Press hard for black. Scrub the hair and the cat's stripes until they are nearly solid.
6. Draw the faces. Draw large eyes, noses, mouths and whiskers, with bare paper around the eyes.
7. Let the coffee fly. Draw a short wide splash with round bumps, then scrub it nearly solid with loops. Add a few loose drops.
8. Doodle in the margin. Fill the empty space under the desk with little drawings, with no letters.
9. Redraw it as it moves. Draw the picture again about eight times a second, with the outlines never quite the same.

Tools: SVG written by draw.py, shot with headless Chromium. ffmpeg makes the video.

    python3 draw.py --t 2.3 --out still.png
    python3 draw.py --step 3 --out step-3.png        # 1 to 9, 9a, 9b; the list is STEPS in draw.py
    python3 draw.py --all frames-bluepen --from 0 --to 60   # then the rest
    ffmpeg -framerate 30 -i frames-bluepen/%03d.png -frames:v 120 -an -c:v libx264 -preset medium -crf 23 -maxrate 6000k -bufsize 3000k -pix_fmt yuv420p -movflags +faststart sample.mp4

Measured on this Mac, one drawing process: about 1.3 s one picture; all 120 about 50 s (2 parts); redrawn every 4th frame.

Files: draw.py, geom.py, story.py (from cartoon; changed: one browser at a time, frames drawn every 4th and copied).
New: draw.py (own man, cat, room and cup shapes). No library code or characters copied.
