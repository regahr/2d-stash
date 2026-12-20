# 2d-stash

Rega's own stash of 2D film assets and best practices: drawn sprites with named joints, brand looks, and the playbook
for making short promo films (Instagram Reels and other vertical video) with code.

## What is here

| Folder | What it holds |
|---|---|
| `sprites/caveman/` | 45 sprites from the Halve caveman film: Pebble in each pose, old Ula, two friends, the cave, sky and land, the bow drill, ember, smoke, flame, wall marks and rocks. `svg/` keeps each figure's joints as named groups, so it can be animated again; `png/` holds previews; `sheet.html` shows them all; `README.md` lists the pivots. |
| `looks/halve/` | The Halve look: `halve-dna.json` (design DNA with colours measured from the brand's own files), `motion-spec.md` (timing, easing and camera rules), `look-board.html` (the look on one page), `halve-logo.svg`. |
| `practices/rega-reels.md` | The playbook: the build flow, story rules, camera and motion, how drawn people must move and hold things, music, and the review loop. Written from what went right and wrong on a real run. |

## Reuse

Open an SVG, find the joint groups (`arm_near_shoulder`, `leg_far_knee` and so on; see `sprites/caveman/README.md`),
and rotate them about their pivots with GSAP. Keep one paused timeline per film and seek it per frame to render.

## Licence

The sprites, looks, motion spec and playbook are licensed under
[Creative Commons Attribution 4.0 International](https://creativecommons.org/licenses/by/4.0/) (CC BY 4.0), full text
in `LICENSE`. Credit: "regahr, 2d-stash" with a link to this repo.

The Halve name and logo are not covered by this licence. They are included only so the looks are complete; all rights
reserved.

No music, fonts or third-party code are included. The films these sprites come from used "Small Steps" by Lee Rosevere
(CC BY 4.0, Free Music Archive), the Geist font (SIL OFL), GSAP and three.js, each under its own licence.
