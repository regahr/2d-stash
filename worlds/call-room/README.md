# The call room

![tall and wide](preview.png)

**Feels like:** a bedroom wall behind someone on a video call. Light, homely, a bit awkward. The lines wobble like a hand drew
them.

**Light:** plain day, no shadows.

| Part | Colour |
|---|---|
| Wall | `#F4EFE6` |
| Paper notes, books | `#EFD9AE` `#CBD9E4` `#EBC4AE` |
| Fan blades | `#E07A4B` |
| Outline | `#1F2428` |

**Where people sit:** the empty middle, face around `x = 500, y = 900`. The body covers the foot of the fan. Call
`placeCallRoom(ctx, wide)` first and your character lands in the same space.

**Use it:** no packages. Open `example.html` through a local server.

```js
import {drawCallRoom} from './call-room.js';
drawCallRoom(ctx, seconds, {wide: false, fan: 0});   // fan: 0 faces us, 1 to the side, null for none
```

Film: Halve Reel 5. Licence: CC BY 4.0
