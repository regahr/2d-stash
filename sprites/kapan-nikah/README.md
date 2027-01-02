# Kapan nikah

An aunt asks her nephew when he is getting married. He says: when you can ride a scooter. These are the people and props
from that 32 second drawn comedy in Bahasa: the aunt, the nephew, five relatives, the scooter, two helmets and the sandal.

![all the sprites](../../previews/kapan-nikah.png)

- `svg/`: 16 people and 11 props, cropped to the drawing. `png/`: previews on a clear ground.
- The shapes come from the film's own drawing code. The standing poses were put together from its parts for this stash,
  so the film has no frame that looks exactly like them. The long skirt of the standing aunt is new here, in her batik.
- The film's hard side shadow is left out, so the edges stay clean.

## Move them

The parts are named groups. Left and right are as you see them. The numbers are pivot points in the file's own
coordinates (the `viewBox` keeps them).

| Files | Groups, back to front | Pivots |
|---|---|---|
| `aunt-*` standing | `legs`, `body`, `head`, `arm_left`, `arm_right` | head `0 -100`, shoulders `-124 112` and `124 112` |
| `nephew-*` | `legs`, `body`, `head`, `arm_left`, `arm_right` | head `0 -100`, shoulders `-128 116` and `128 116` |
| `aunt-riding`, `aunt-riding-scared` | `far_leg`, `far_arm`, `scooter`, `body`, `head`, `near_leg`, `near_arm` | head `-80 -600`, near shoulder `-124 -486`, far shoulder `-114 -494`, wheels `-300 0` and `300 0` |
| `family-*` | `legs`, `upper` | |
| `scooter-side*` | `scooter` | wheels `-300 0` and `300 0` |
| `scooter-front*` | `scooter` | the ground under the front wheel is `0 0`, the grips are at `-215 -520` and `215 -520` |
| `helmet-pink`, `helmet-mint` | `helmet`, `straps` | middle `0 0` |
| `sandal`, `sandal-flying` | `sandal` (and `speed_lines`) | middle `0 0` |
| `travel-bag` | `bag` | handle `0 0` |
| `ketupat` | `ketupat` | top of the cord `0 -160` |

The places are in [`worlds/lebaran-street/`](../../worlds/lebaran-street/), and the story in
[the plan](../../reel-studies/plans/the-kapan-nikah.md).

Licence: CC BY 4.0
