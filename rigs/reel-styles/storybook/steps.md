# Watercolour story book: how it is made

1. Wet the room first. Lay large, pale patches of colour on cream paper. Paint the window view and the shelf.
2. Block in flat colour. Fill each person and thing with one pale, even colour.
3. Let the paint pool. Darken the rim of each patch, let colour settle into the paper and add pale blotches.
4. Add a second layer. Brush thin see-through colour over the parts turned from the light. Add the stripes, cheeks and soft shadows.
5. Draw soft pencil lines. Go around the shapes with two thin, slightly uneven pencil lines.
6. Give them faces. Paint the eyes, then draw brows, mouths and the little marks of surprise.
7. Let washes run over. Drop wet colour across some edges and lift some paint off to bare paper.
8. Move it gently. Move the shapes softly and keep each one's paint marks fixed to it.

Tools: Washes, pencil and dots drawn with numpy and PIL. ffmpeg makes the video.

    /opt/homebrew/opt/python@3.11/bin/python3.11 draw.py --t 2.3 --out still.png
    /opt/homebrew/opt/python@3.11/bin/python3.11 draw.py --step 3 --out step-3.png        # 1 to 8, 8a, 8b; the list is STEPS in draw.py
    /opt/homebrew/opt/python@3.11/bin/python3.11 draw.py --all frames-storybook --from 0 --to 60   # then the rest
    ffmpeg -framerate 30 -i frames-storybook/%03d.png -frames:v 120 -an -c:v libx264 -preset medium -crf 23 -maxrate 6000k -bufsize 3000k -pix_fmt yuv420p -movflags +faststart sample.mp4

Measured on this Mac, one drawing process: about 1.0 s one picture; all 120 about 62 s (3 parts).

Files: draw.py, geom.py (copy of the shared shapes), story.py (timing, copied from reel-styles/samples/cartoon, unchanged).
New: draw.py (own man, cat, room and cup shapes). No library code or characters copied.
