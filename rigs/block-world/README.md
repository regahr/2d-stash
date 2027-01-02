# Block world: two block-game men

![the cover of the film](../../previews/utang-sebelum-kiamat.jpg)

Doni and Raka from "Utang Sebelum Kiamat", a Bahasa comedy on a roof at the end of the world. three.js in a headless
browser.

| File | What it holds |
|---|---|
| `glb/doni.glb`, `glb/raka.glb` | the two men, each opened from its own file |
| `src/men.js` | how they are built and their skins are painted |
| `src/people-move.js` | point an arm or a leg, swap a face, look, blink, turn the head, hold a thing |
| `src/poses.js` | every number of every pose, per scene |
| `src/moves.js` | the five moves as functions of film time |
| `src/load.js` | loads a GLB and puts the look back on it |
| `src/post.js` | the look: bloom, gold rim light, colour grade, soft backdrop, vignette, shake |
| `src/run.mjs` | fast headless drawing: 28 seconds of film in about 1 minute |
| `src/kit.js` | small helpers the others use |

## Small moves

- Six plain boxes per man, four heads tall. No hands.
- Arms and legs turn only at shoulder and hip. Nothing else bends.
- The men move in 10 steps a second. Camera, light and dust move smoothly at 30.
- Faces and looks are swapped hard. Raka has sleepy lids (`raka-lids.glb` in [the models](../../models/block-world/)).
- "Pay me": the arm held low, its flat end turned to us, the body leaning a little (`ASK` in `poses.js`).

## To use it

These are parts, not the whole film engine, and they were not run again from this folder. You need three.js r169
(`three.module.js`, `GLTFLoader.js`, `BufferGeometryUtils.js` in `src/lib/`) and Playwright. `run.mjs` also needs your
own `src/index.html` that sets `window.film` with a `draw(seconds, true)` method. It looks for models in `../glb`.
Its drawing flags are for a Mac (Metal).

The things are in [`models/block-world/`](../../models/block-world/), the story in
[the plan](../../reel-studies/plans/the-utang.md).

Licence: CC BY 4.0
