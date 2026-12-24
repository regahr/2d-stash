# The pool

![four times of day](preview.png)

**Feels like:** a bright public pool. Safe on purpose: a lifeguard, a lane rope, other swimmers, steps with a rail.

**Light:** the windows change the time of day: morning, day, afternoon, evening.

| Part | Colour |
|---|---|
| Wall tiles | `#EAF3F2` |
| Water | `#9AD6E4` to `#6FB9D0`, with `#7CC4D8` over people |
| Deck | `#E7DDC9` |
| Windows | morning `#FBEBC2`, day `#F6E7C8`, afternoon `#F9D9A0`, evening `#C9D3E8` |
| Outline | `#1F2428` |

**Where people stand:** the water line is `y = 0`, the floor `y = 170`, the deck starts at `x = 250`.

**Use it:** ready pictures are `pool-*.svg` in [`sprites/catch-me/svg/`](../../sprites/catch-me/svg/). To let the water move
and cover people, draw it per frame with [`catch_me.py`](../../sprites/catch-me/catch_me.py): `back`, `rail`, `deck`, then your
people, then `front`.

Film: "Catch me". Licence: CC BY 4.0
