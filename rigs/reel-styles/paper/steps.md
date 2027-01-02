# Paper cut-out collage

## Making steps
1. Lay the grid paper, the torn blue and red sheets and the scrap with grey lines (no words).
2. Cut each thing as its own paper piece with a white edge and a drop shadow.
3. Print the person and the cat as black dots: face on white, top on flat blue, cat on flat orange paper.
4. Add solid cut shapes for eyes and mouth, then the yellow hand-drawn circle.
5. Slide and push the camera over the 4 s in 12 jumps a second: nearer layers move and grow more and throw larger shadows; one blurred piece sits closest. The coffee is one torn liquid piece.

## Tools and commands
Node v24.22.3, headless Chromium through Playwright (borrowed from <project>/halve/node_modules, nothing installed; another copy: PLAYWRIGHT=<path>).
- One picture: `node render.mjs --t 2.3 --out still.png`
- Making-step pictures step-1.png to step-4.png (the 2.3 s moment): `node render.mjs --steps`
- All 120 into frames/: `node render.mjs --all` (in parts: `--from 0 --to 60`)
- Film: `ffmpeg -framerate 30 -i frames/%04d.png -c:v libx264 -preset slow -crf 26 -maxrate 5M -bufsize 8M -pix_fmt yuv420p -movflags +faststart -an sample.mp4`
- sheet.jpg: 12 of the frames, 6 by 2.

## Times measured (this Mac)
One still about 1 s. All 120 pictures: two halves side by side, 40 s. Film file 4 s, 1.4 MB. Four step pictures 3 s.

## Reused and new
Reused: nothing from the stash (story.js is a copy of the stick one). New: scene.html. No human hands show.

Words for the four step pictures: steps.json.
