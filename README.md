# 2d-stash

Rega's own stash of 2D film assets and best practices: drawn sprites with named joints, brand looks, and the playbook
for making short promo films (Instagram Reels and other vertical video) with code.

## What is here

See every asset with a picture in the **[catalogue](CATALOGUE.md)**.

**Want a cinematic 2D film?** Start with [`rigs/painted-2d/`](rigs/painted-2d/), then read [the plan of The squire](reel-studies/plans/the-squire.md).

**Want a 3D clay film?** Start with [`rigs/clay-film/`](rigs/clay-film/), then read [the plan of the dinosaur park](reel-studies/plans/the-dino-park.md).

**Want two people talking, with words that weigh something?** Start with [`sprites/es-teh/`](sprites/es-teh/), then read
[the plan of the ice tea](reel-studies/plans/the-ice-tea.md).

**Want someone who walks, slips and gets up?** Start with [`rigs/clay-hike/`](rigs/clay-hike/), then read [the plan of the hike](reel-studies/plans/the-hike.md).

**Want a parent and a child, three days and a school photo?** Start with [`sprites/picture-day/`](sprites/picture-day/), then read
[the plan of Picture Day](reel-studies/plans/picture-day.md).

**Want a language lesson that ends at a family dinner?** Start with [`sprites/dinner-dad/`](sprites/dinner-dad/), then read
[the plan of the dinner](reel-studies/plans/the-dinner.md).

**Want a family question turned back on the one who dodged it?** Start with [`sprites/kapan-nikah/`](sprites/kapan-nikah/), then read
[the plan of Kapan nikah](reel-studies/plans/the-kapan-nikah.md).

**Want a block world, and a friend who still owes money at the end of it?** Start with [`rigs/block-world/`](rigs/block-world/), then read
[the plan of Utang Sebelum Kiamat](reel-studies/plans/the-utang.md).

**Want a pet that runs the show, painted and warm?** Start with [`rigs/painted-cat/`](rigs/painted-cat/), then read
[the plan of The cat decides](reel-studies/plans/the-cat.md).

**Want to show an app, with its real screens?** Start with [`rigs/app-demo/`](rigs/app-demo/), then read [the plan of the tutor film](reel-studies/plans/the-tutor.md).

**Want a talking comedy in one small place, where a rooster eats the words?** Start with [`rigs/clay-angkot/`](rigs/clay-angkot/).

<a href="rigs/clay-hike/"><img src="rigs/clay-hike/preview.jpg" width="540" alt="six scenes of the hiking film"></a>

| Folder | What it holds |
|---|---|
| `worlds/` | The places our films happen in, without the people: the pool, the cave land, the night room, the call room, the castle field, three memories, the HR park, the autumn mountain, the ice tea cart, the braid bathroom, the angkot, the dinner table, the Lebaran street. Each with its light, colours and how to make it again. |
| `models/hr-park/` | 3D characters and props as GLB: a T-rex and a long-neck with real skeletons, a raptor, a hatchling, three visitors, a cart. |
| `models/hiking/` | A hiker in named parts, his hat, bag, mug, a snail, the trail lantern (model by Rega), a campfire, a log bridge, trees and rocks, as GLB. |
| `models/angkot/` | A student, an old man, a driver and a rooster in named parts, their bag and backpack, the minibus cabin, a road sign, a tree and a house, as GLB. |
| `sprites/caveman/` | 45 sprites from the Halve caveman film: Pebble in each pose, old Ula, two friends, the cave, sky and land, the bow drill, ember, smoke, flame, wall marks and rocks. `svg/` keeps each figure's joints as named groups, so it can be animated again; `png/` holds previews; `sheet.html` shows them all; `README.md` lists the pivots. |
| `sprites/catch-me/` | 42 sprites from the Halve film "Catch me": a dad learning to swim, his strict daughter, the float with its stars, a duck, swimmers and the pool at four times of day. Posed by numbers in Python, so every frame can be drawn alone. |
| `sprites/es-teh/` | 41 sprites from the ice tea film: a student and an iced tea seller in their moods and arm poses, his thesis, day notes, word boards, ice, ice pick, glasses and speech bubbles. |
| `sprites/picture-day/` | 35 sprites from the braid film: a bearded dad, his daughter, her hair from wild to two braids, a dog with a braid, lime strings, a school photo print. |
| `sprites/squire/` | 18 poses of a young squire, the old knight, a person from behind, a lantern, three banners. Drawn by the painted-2d rig. |
| `sprites/dinner-dad/` | 27 poses and 14 props from the dinner film: a boyfriend, a strict little sister, her big sister and their dad, a yellow note, a photo, flowers, a roast and a pot with soft steam. |
| `sprites/kapan-nikah/` | 16 people and 11 props from a Bahasa comedy: an aunt, her nephew, five relatives, a yellow scooter, two helmets and a sandal. |
| `looks/halve/` | The Halve look: `halve-dna.json` (design DNA with colours measured from the brand's own files), `motion-spec.md` (timing, easing and camera rules), `look-board.html` (the look on one page), `halve-logo.svg`. |
| `looks/halve/door-fold/` | The mark opening like a door and folding shut along its stepped line. |
| `parts/chat-ui/` | Composer with typing caret, message bubble, streamed answer, saved-chats rail, arrow pointer. No brand. |
| `parts/diagrams/token-bucket/` | A token-bucket rate limiter as an animated diagram. |
| `rigs/one-camera/` | One camera over one world, plus the frame-by-frame render loop. |
| `rigs/painted-2d/` | A whole film engine: people, weather, light, one camera with real depth, slow motion, scene changes, and an 11-second example. |
| `rigs/clay-film/` | A whole 3D film from code in Blender: one timetable for picture, words and sound, automatic checks, GLB export, and a cloud render with a money cap. |
| `rigs/clay-hike/` | A walking film engine in Blender: planted boots on slopes, a slide, getting up, a hat with its own life, lanterns that shrink with distance, rain, glow and words per language, with five checks. |
| `rigs/clay-angkot/` | A talking film engine in Blender: faces, batik, a rooster, words as clay objects that fall and get eaten, a looping street, and checks. No voices or fonts included. |
| `rigs/app-demo/` | A wide product film from true screenshots: a model scene with a travelling camera, the brief for several workers at once, and scripts that cut a song to the film. No screenshots, logo, song or voices included. |
| `rigs/music-fit/` | Puts music on a film's clock: beats that speed up and still land, bars joined without a gap, or one unbroken piece with a planned silence. |
| `rigs/sound-mix/` | One sound track from a plain list of sounds and times, and a list of free sounds that worked. No sounds included. |
| `rigs/growl-voice/` | Animal characters: a real voice with a funny growl before and under the words. No voices included. |
| `rigs/photo-flash/` | A photo lands with a camera flash: white, settle, still, a word pops, then a second print on top. With an example. |
| `rigs/word-boards/` | Words leave a mouth, grow, land as boards on a head, the hair goes flat, a knock breaks one. Text and times are arguments. |
| `rigs/voice-fit/` | Fits a finished animation to new voices with one time map, and cuts takes at quiet points. |
| `rigs/voice-picker/` | A page that puts takes next to each other: listen, choose, copy the answer, and hear them together with the music. |
| `rigs/film-cover/` | A cover from one picture and one line, safe inside the profile grid's crop. |
| `models/block-world/` | The things of a block-world comedy as GLB: roof, tank, washing line, earths, dust, blocks, phone, stars. |
| `rigs/block-world/` | Two block-game men (GLB and code), their moves, the look and fast headless drawing. |
| `previews/` | Preview pictures for the catalogue. |
| `practices/rega-reels.md` | The playbook: the build flow, story rules, camera and motion, how drawn people must move and hold things, music, and the review loop. Written from what went right and wrong on a real run. |
| `practices/story-skills/` | Three Claude skills that check a Reel's opening, its story, and if the ending pays the opening. Based on Artem Novitckii's content-skills (MIT). |
| `reel-studies/plans/` | Whole plans of films, with what was right and wrong in them. |
| `reel-studies/plans/bank/` | Reel stories that are planned and not built yet. |
| `reel-studies/` | What I learned making Halve Reels: a diagram of the build flow, one study per Reel I learned from, and research on our own Reels' numbers. Each lesson ends as a rule in the playbook. |

## Reuse

Open an SVG, find the joint groups (`arm_near_shoulder`, `leg_far_knee` and so on; see `sprites/caveman/README.md`),
and rotate them about their pivots with GSAP. Keep one paused timeline per film and seek it per frame to render.

## Licence

The sprites, models, worlds, looks, parts, rigs, motion spec and playbook are licensed under
[Creative Commons Attribution 4.0 International](https://creativecommons.org/licenses/by/4.0/) (CC BY 4.0), full text
in `LICENSE`. Credit: "regahr, 2d-stash" with a link to this repo.

The Halve name and logo are not covered by this licence, and neither is `looks/halve/door-fold/`, which is built from
the logo. They are included only so the looks are complete; all rights reserved.

`practices/story-skills/` is based on [content-skills](https://github.com/artemnovitckii/content-skills) by Artem Novitckii and
stays under the MIT licence in its folders.

No music, fonts or other third-party code are included. The films these sprites come from used "Small Steps" by Lee Rosevere
(CC BY 4.0, Free Music Archive), the Geist font (SIL OFL), GSAP and three.js, each under its own licence.
