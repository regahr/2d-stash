# The autumn mountain

![lake shore, woods, gap, storm ridge, lantern path at dusk, night camp](preview.jpg)

Six stills from the film, without words. The hiker is in five of them: the film has almost no moment without him. To get
a place without him, leave the hiker out when you build it in the rig.

**Feels like:** a long walk in autumn. One giant mountain that is always in front of you, a path up it, and a small light
at every stop. Big and far, but you can do today's part.

**Six places, in order:** lake shore, golden woods, a log over a gap, a bare storm ridge, the lantern field under the
mountain, a night camp.

## Light, by time of day

| Time | Sky: horizon / top | Light |
|---|---|---|
| Morning at the lake | `#F4DCA8` / `#77A8A4` | warm low sun from the left, a weak blue sun from behind |
| Golden woods | `#E8B864` / `#7E9C96` | strong warm sun, sunbeams between the trunks, red leaves |
| Rain coming | `#7E8A92` / `#C6CCCA` | grey and soft, one wide face light |
| Storm | `#2A2F3A` / `#9AA2AA` | cold suns from the sides and behind, flashes, rain |
| After the storm | `#E0BC8C` / `#5E8490` | warm sun breaks through, amber glow |
| Late | `#F4DCA8` / `#77A8A4` | a very low orange sun added |
| Dusk | `#17324A` / `#8A5E60` | one low orange sun, the lamps start to matter |
| Night camp | `#F4A45C` / `#1F5A66` | the fire and the lanterns do the work |

The exact numbers are the `LIGHT` table in [`rigs/clay-hike/build2.py`](../../rigs/clay-hike/build2.py). One number set
moves smoothly into the next: no switch, so no jump.

## Main colours

- Teal hat and bag, orange bedroll, cream shirt.
- Mountain: ochre rock `#A9784A` on top, plum brown `#5A3436` below. The top must not look like snow.
- Ground: red heather and ochre, golden leaves in the woods.
- Lantern glass: lime. It is the only lime thing, so the eye finds the path.

The film's last step is a golden grade: a little more contrast, teal in the shadows, amber in the lights (`grade` in
`post.py`).

## Use it

- **Quick:** `mountain-and-trail.glb`: the mountain, its path, the trees, bushes and stones, and the far lanterns. The
  mountain has painted vertex colours, everything else flat colours. No sky, rain, mist, lake or glow.
- **As in the film:** the rig builds all six places with their light. See [`rigs/clay-hike/`](../../rigs/clay-hike/):
  `python3 example.py out` draws one still of each.

Things for it: [`models/hiking/`](../../models/hiking/). The film's plan:
[`reel-studies/plans/the-hike.md`](../../reel-studies/plans/the-hike.md). Lantern model by Rega. Licence: CC BY 4.0
