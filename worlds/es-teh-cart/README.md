# The ice tea cart

![hot, turning, shade](preview.png)

**Feels like:** first a street where the sun presses on you, then the relief of standing under someone's umbrella.

**Light:** there is no lamp. The colour is the weather. Red and orange is hot, deep green and cream is shade.

| Part | Sun | Shade |
|---|---|---|
| Wall | `#EE5F38` | `#5E9B7A` |
| Ground | `#D24527` | `#35705A` |
| Houses | `#D64B2D` | `#478064` |
| Roofs | `#BA3D25` | `#32634B` |
| Road | `#8A7370` | `#6F7478` |
| Kerb | `#B89A92` | `#9AA0A3` |

Umbrella `#FFC64A` and `#FFF0DA`, cart wood `#6B4632`, cart body `#DE9A2E`. In the shade, round spots of light
`#FFD772` come through the leaves. People also change: warm skin and hard shadows in the sun, cooler skin and soft
shadows in the shade (`HOT` and `SHADE` in [`es_teh.py`](../../sprites/es-teh/es_teh.py)).

## How the heat turns to shade

1. The cart rolls in from the right, fast first and slow at the end (0.75 s).
2. Behind its front edge the green street is wiped over the red one, with a slanted, very soft mask edge.
3. A hot strip stays at the left. Its edge is slanted and soft. An upright hard line looks like a broken picture.
4. The person's colours cross over to the shade colours in a quarter of a second, and the red leaves his face.
5. The cart settles with a small bounce and the umbrella sways once.

When the sun comes back in the story, it is a slanted shape on the wall behind him. It never puts a seam on a face.

## Where people stand

The picture is 1080 x 1920. The umbrella covers the top 360. The counter top is at `y = 1400`, the wheels stand at
`y = 1750`. She stands behind the counter with her face at `(790, 880)`, he stands in front with his at `(310, 880)`.
Speech bubbles go between the umbrella and their heads.

## Make it again

```
python3 world.py        # hot.svg, turning.svg, shade.svg
```

`frame(u)` draws any moment of the change (`u` from 0 to 1). The fonts of the price sign are not included; it falls
back to system fonts. Draw your people between the shade and the counter.

Film: the ice tea film. Licence: CC BY 4.0
