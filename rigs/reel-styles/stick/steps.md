# Stick figure on lined paper

## Making steps
1. Draw the lined paper with a red margin line.
2. A true stick person (single lines, one blue scribble) and a loose scribbled cat; coffee is a looping brown pen line.
3. Put the pieces in order: window, person, desk, laptop, cat, cup, coffee.
4. Move to the scene times; the lines are redrawn 8 times a second, the same on every run.

## Tools and commands
Node v24.22.3, headless Chromium through Playwright (borrowed from <project>/halve/node_modules, nothing installed; another copy: PLAYWRIGHT=<path>).
- One picture: `node render.mjs --t 2.3 --out still.png`
- Making-step pictures step-1.png to step-4.png: `node render.mjs --steps`
- All 120 into frames/: `node render.mjs --all` (in parts: `--from 0 --to 60`)
- Film: `ffmpeg -framerate 30 -i frames/%04d.png -c:v libx264 -preset slow -crf 26 -maxrate 5M -bufsize 8M -pix_fmt yuv420p -movflags +faststart -an sample.mp4`
- sheet.jpg: 12 of the frames, 6 by 2.

## Times measured (this Mac)
One still about 1 s. All 120 pictures 33 s. Film file 3 s, 1.0 MB.

## Reused and new
Reused: nothing from the stash. New: scene.html, story.js (timing), render.mjs. No human hands show.

Words for the four step pictures: steps.json.
