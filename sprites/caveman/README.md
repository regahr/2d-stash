# Reel 2 sprites

These are the drawings from the Halve caveman film, saved so the next film can reuse them. The modern woman and her
desk, phone, notebook, pencil and lamp are left out on purpose.

- `svg/<name>.svg`: one standalone SVG per sprite. Each file carries its own gradients and filters.
- `png/<name>.png`: a preview on a transparent ground.
- `sheet.html`: a sheet of all the sprites with their names. Open it in any browser.

## Jointed figures: the pivots

Every figure is built by the `Rig` class (`r2-kit.js`). Each joint is a named group. The group's own `transform` is
`translate(pivot) rotate(angle)`, so you animate a joint by rotating its group about that pivot. The groups nest, so a
child turns with its parent:

```
root_pelvis                       translate(x,y) scale(s*f, s)   (f = -1 faces left)
  torso_back > arm_far_shoulder > arm_far_elbow > arm_far_wrist > hand_far
  leg_far_hip > leg_far_knee > leg_far_ankle
  torso
  leg_near_hip > leg_near_knee > leg_near_ankle
  lap                             (props held on the lap, e.g. the hand-drill stick)
  torso_front > head_neck (> topknot, beard)
              > props_slot        (props in front of the body, behind the near arm)
              > arm_near_shoulder > arm_near_elbow > arm_near_wrist > hand_near
```

The pivots in the figure's own units (before scale): shoulder (4,-136), neck (8,-148), hips at (2,0) near and (-6,0)
far, elbow 92 below the shoulder, wrist 84 below the elbow, knee 112 below the hip, ankle 106 below the knee.
`torso_back` and `torso_front` turn together as the body lean.

| Sprite | What it is | Drawn by |
|---|---|---|
| pebble-standing, pebble-walk, pebble-run | Pebble, the caveman: standing, mid-step, running | `new Rig(parent, look, pose)` |
| pebble-hand-drill-seated | seated, spinning the stick between his palms | `drillPebble()` |
| pebble-head-on-knees | given up, head down on his knees | `drillPebble()` with the hands released |
| pebble-crouch-pickup | crouching to pick up the stick (wet hair) | `Rig` |
| pebble-scratch-wall | large, in profile, fist with the sharp stone raised to the wall | `Rig` + `sideHands` |
| pebble-kneel-bowdrill | right knee down, left foot forward, left hand flat, right fist on the bow | `Rig` + `sideHands` |
| ula-seated-with-bow | old Ula sitting, her bow across her knees | `seatedUla()` |
| ula-kneel | Ula kneeling, reaching with a fist (holds the bow tip) | `Rig` + `sideHands` |
| ula-from-behind-shivering | Ula from behind, the foreground of shot 4 (no joints: one picture) | `ulaBack()` |
| friend-a-waving, friend-b-waving | the two friends at the river | `Rig` |
| pebble-face-firelit | the close-up face lit by fire, turned a little, eyes down (no joints) | `faceLayer()` |
| hands-cupped-with-nest | two cupped hands, palms up, the nest inside | `cuppedHands()` |
| hand-side-fist, hand-side-flat, hand-side-open | the hands that sit in `hand_near` / `hand_far` of a large figure | `sideHands()`; `H.set("fist"/"flat"/"open")` |
| hand-fist-on-stick, hand-flat-pressing, hand-cup-palm-up, hand-mitten | close-up hands | `fist()`, `flatHand()`, `cupHand()`, `mitten()` |
| cave-full-*, sky-and-land-*, cave-rock-and-floor-* | the cave seen from inside toward the mouth, in dusk, morning and night light; the sky and land layer and the rock and floor layer apart | `cave()` |
| cave-from-inside-reverse-dusk | the cave the other way, toward the mouth, colder dusk | `reverseCave()` |
| wall-close-dusk | close wall by the cave mouth | `wallClose()` |
| wall-marks-24 | two rows of scratched day marks | `drawMark()` |
| cold-stones | the ring of cold fire stones | `coldStones()` |
| fireboard, spindle, socket-stone, bow-with-cord, bark-chip-with-dust | the bow-drill parts | `board()`, `spinStick()`, the shapes in `bowScene()` |
| grass-nest, ember, flame, smoke-puff, smoke-thread | the fire, from cause to flame | `nestShape()`, `flamePath()`, `Smoke` |

## Reuse with GSAP

The simplest way: inline an SVG, read each joint's pivot from its `translate(...)`, and let GSAP tween a plain angle
that you write back into the attribute. This keeps the pivot exact even inside the scaled, nested groups:

```js
import { gsap } from "../motion/looks/lib/gsap/index.js";
document.querySelector("#host").innerHTML = await (await fetch("sprites/svg/pebble-standing.svg")).text();
const joint = id => {
  const e = document.getElementById(id), m = e.getAttribute("transform").match(/translate\(([^,]+),([^)]+)\)\s*rotate\(([^)]+)\)/);
  const j = { x: +m[1], y: +m[2], a: +m[3] };
  j.set = () => e.setAttribute("transform", `translate(${j.x},${j.y}) rotate(${j.a})`);
  return j;
};
const sh = joint("arm_near_shoulder"), el = joint("arm_near_elbow");
gsap.to(sh, { a: -120, duration: 0.6, ease: "power2.inOut", onUpdate: sh.set });           // raise the arm
gsap.to(el, { a: -40, duration: 0.5, ease: "power2.inOut", delay: 0.08, onUpdate: el.set }); // the elbow follows
```

For a pose to pose film like Reel 2, build the figure live with the kit instead. You get the two-bone reach (hand and
foot targets) and the walk with planted feet:

```js
import { Rig } from "../reel2/r2-kit.js";
const peb = new Rig(stageGroup, look, { x: 500, y: 1300, s: 1.5, f: -1, walk: 1, x0: 500, ph0: 0, stride: 66 });
const tl = gsap.timeline({ paused: true });
tl.to(peb.p, { x: 300, duration: 1.2, ease: "sine.out" }, 0);   // the steps follow the distance, so feet never slide
gsap.ticker.add(() => peb.apply(tl.time()));
```

Hand and foot targets (`h1x, h1y, h1w` and the like) are in the figure's own units. `toL(pose, worldX, worldY)` in
`r2-shots.js` converts from screen space.
