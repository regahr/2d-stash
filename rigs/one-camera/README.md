# One-camera rig

One world, one camera, no cuts. The camera is a pure function of time, so any frame can be drawn alone and renders
come out the same each run.

![one camera](preview.png)

*The example at 0, 1.5, 3, 4.5 and 7 seconds.*

## Files

- `camera.js`: `curve(knots)` and `oneCamera({ x, y, zoom }, { anchor })` with `at`, `apply`, `project`, `speed`.
- `example.html`: three cards and one camera path. Open it to watch.
- `render.mjs`: `seek(t)`, screenshot, ffmpeg. `node render.mjs example.html film.mp4`

## Rules that make it feel like one shot

- Keep the speed above zero until the final hold. `render.mjs` prints the slowest moment. Where one axis turns round,
  keep another axis (or the zoom) moving.
- Zoom is curved in log space, so a push does not rush at one end.
- After `HOLD` the time is clamped, so the last frames are dead still.
- Draw pointers and captions above the world and place them with `cam.project`.

## Knobs

`x`, `y`, `zoom` knots; `anchor` (screen point the camera looks through, default the middle of 1080 x 1920); `DUR` and
`HOLD` in the page; `FPS` in `render.mjs`.
