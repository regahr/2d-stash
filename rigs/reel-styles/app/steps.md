# App screens

## Making steps
1. Build one chat screen from the chat parts, with made-up text and a drawn picture card.
2. Put it in an upright phone.
3. Move the camera in, tap Send, the message goes up and three dots show.
4. Move the camera out to the whole phone.

## Tools and commands
Node v24.22.3, headless Chromium through Playwright (borrowed from <project>/halve/node_modules, nothing installed; another copy: PLAYWRIGHT=<path>).
- One picture: `node render.mjs --t 2.3 --out still.png`
- Making-step pictures step-1.png to step-4.png: `node render.mjs --steps`
- All 120 into frames/: `node render.mjs --all` (in parts: `--from 0 --to 60`)
- Film: `ffmpeg -framerate 30 -i frames/%04d.png -c:v libx264 -preset slow -crf 26 -maxrate 5M -bufsize 8M -pix_fmt yuv420p -movflags +faststart -an sample.mp4`
- sheet.jpg: 12 of the frames, 6 by 2.

## Times measured (this Mac)
One still about 0.5 s. All 120 pictures 21 s. Film file 4 s, 0.5 MB.

## Reused and new
Reused: chat-ui.css and chat-ui.js copied from 2d-stash/parts/chat-ui (composer, bubble, stream); the camera and tap idea from 2d-stash/rigs/app-demo (written again in plain JavaScript, HyperFrames not used).
New: scene.html (phone, screen, picture card, timing), render.mjs. Font is the Mac system font.

Words for the four step pictures: steps.json.
