# Painted 2D: a film rig for cinematic, hand-painted looking films

**Start here when we want "cinetic" again.** People, places, weather, light and camera, all drawn in Python. No pictures
from an AI, no 3D, no browser. This is the engine behind "The squire".

![the example](preview.jpg)

*The example: two days cut open by a blade, slow motion, three memories, the eyes, the strike, the crack.*

```
pip install numpy skia-python opencv-python-headless      # and ffmpeg
python3 example.py film out.mp4            # 11 seconds, about 20 seconds to draw at half size
python3 example.py stills .                # the pictures on this page
```

## What is in the box

| File | What it does |
|---|---|
| `camera.py` | the camera, slow motion, camera shake, lightning, and `field()`: the whole scene in depth |
| `changes.py` | scene changes that belong to the story |
| `world.py` | sky, clouds, hills, castle, field, rain, the post; ten kinds of weather and light in `DAYS` |
| `figure.py`, `heads.py`, `hands.py` | one jointed person: a pose is a set of numbers |
| `poses.py` | 27 poses, from "too heavy" to "it landed" |
| `memories.py` | three finished scenes: family, empty bowl, lost battle |
| `props.py` | lantern, old knight, great sword, person from behind, banners, round window, crowd |
| `light.py` | the lights: storm, lantern, sun, fog, moon, embers |
| `kit.py` | drawing helpers, colours, easing, paint grain |
| `render.py` | pictures to video, the open shutter, and a check for jumps between scenes |

## The camera and the parallax

Every layer has a distance. The hero stands at 1. One formula places everything:

`screen = middle + (place - camera) x size / (distance - how far the camera went in)`

So nobody sets a speed by hand, and a push really goes through the world.

![the same camera, moved sideways and then in](preview-parallax.jpg)

*Left: the camera glides. The post runs away, the castle hardly moves. Right: it goes in, and the post passes us.*

| Layer | Distance | It moves, when the hero moves 100 |
|---|---|---|
| stars, sun, moon | 40, 30 | 3 |
| clouds | 16, 10 | 6, 10 |
| hills | 11, 8 | 9, 13 |
| castle | 6 | 17 |
| fence | 2.6 | 38 |
| ground, three strips | 1.7, 1.25, 1 | 59, 80, 100 |
| hero, post, shadow | 1 | 100 |
| near grass, soft | 0.62 | 161 |

Why it doesn't look like stickers:

- Feet, shadow and post live in the same layer as the ground under them.
- Rain falls in four depths, between the layers. Thick drops never cross a face.
- Far things take the colour of the air.
- The camera goes in more than it goes sideways.
- `key_cam` keeps the zoom even to the eye, and the place follows the zoom, so nothing drifts.
- Aim at a body part, not at a number: `look_at(585, 650, *px(-150, -1400), 4.3)` is "his face, this big, here".

**Slow motion.** `slow(t, marks)` turns film time into world time. Draw the body, the rain and the cloth from world time,
and everything slows down together. Let it run fast again just before the hit.

## Scene changes

Something always goes on from the old picture into the new one.

| Change | What goes on | In the code |
|---|---|---|
| The blade cuts the picture, the next day is behind it | his body, the post, the blade | `changes.blade_cut` |
| One light travels: sun, moon, red sun, a point in his eye | the light | `changes.carried_light` |
| Lightning goes white, then warm | the brightness | `changes.flash_to` |
| One little crack, a held breath, more, then all of it | the line of his marks | `changes.crack_steps` with `world.BREAK` |
| The same body in another time | the outline: use the same pose twice | `poses.MUD` with two dresses |

![one light](preview-light.jpg)

![the crack](preview-crack.jpg)

## People

- Mix from pose to pose with `act(t, [(second, pose, curve), ...])`. Knees and elbows follow by themselves.
- Before a big move, a small one the other way. After it, a moment of nothing.
- Cloth and hair use the pose of a tenth of a second ago (`LAG`).
- Hands pass over the head or in front of it, never across the face. Check every strike picture by picture.
- For a child: smaller scale, `tired=0`, eyes wide. Same joints.
- New clothes are one line: `Dress(tunic=..., cloak=..., sleeve=...)`.

## A new film in this look

1. Copy the folder. Keep `kit`, `light`, `figure`, `heads`, `hands`, `camera`, `changes`, `render`.
2. Draw your own place like `world.py`: one function per layer, each inside `Layer(c, cam, distance)`.
3. Put all seconds of the film in one list. Never write a second anywhere else.
4. Draw stills first and get a yes. Then a small moving version. Full size only once, at the end, in three or four parts
   side by side.
5. Run `render.jumps` on every place where two scenes meet.

The plan of the film it comes from: [`reel-studies/plans/the-squire.md`](../../reel-studies/plans/the-squire.md).

Licence: CC BY 4.0. The stair on the post is a plain stair. Put your own line there (`world.STEP`).
