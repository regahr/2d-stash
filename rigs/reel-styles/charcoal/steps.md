# Charcoal with one red thing: how it is made

1. Rub in the wall. Smear grey charcoal unevenly over the whole sheet and wipe a pale patch near the man.
2. Block in grey shapes. Lay each thing as one flat grey, darker or lighter than its neighbour.
3. Darken the shaded side. Rub more charcoal on the sides turned away from the light and throw a shadow on the wall.
4. Draw edges and fur. Go round the shapes with pressed lines, thick in the middle and thin at the ends. Flick in hair, fur and streaks.
5. Draw the faces. Add the faces with the darkest charcoal and leave the eye whites clean.
6. Lift light with eraser. Rub away charcoal on the screen, the cat's chest, the coffee and the wall.
7. Let the paper bite. Make the charcoal catch on the high points of rough paper and miss the low ones.
8. Colour one thing red. Paint the cup red and leave all else grey.
9. Leave rubbed ghosts. Redraw ten times a second and leave a half-erased outline where the head, paw and cup just were.

Tools: One darkness layer in numpy and PIL, paper grain at the end, the cup composited in red. ffmpeg makes the video.

    /opt/homebrew/opt/python@3.11/bin/python3.11 draw.py --t 2.3 --out still.png
    /opt/homebrew/opt/python@3.11/bin/python3.11 draw.py --step 3 --out step-3.png        # 1 to 9, 9a, 9b; the list is STEPS in draw.py
    /opt/homebrew/opt/python@3.11/bin/python3.11 draw.py --all frames-charcoal --from 0 --to 60   # then the rest
    ffmpeg -framerate 30 -i frames-charcoal/%03d.png -frames:v 120 -an -c:v libx264 -preset medium -crf 23 -maxrate 6000k -bufsize 3000k -pix_fmt yuv420p -movflags +faststart sample.mp4

Measured on this Mac, one drawing process: about 1.2 s one picture; all 120 about 32 s (2 parts); redrawn on threes.

Files: draw.py, geom.py, story.py (unchanged).
New: draw.py (own man, cat, room and cup shapes). No library code or characters copied.
