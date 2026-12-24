# The night room

![window, desk, desk from above, morning](preview.png)

**Feels like:** late at night, tired, one warm lamp. You are the one on the bed, with a blanket over your knees.

**Light:** `night` (warm lamp, blue city behind the window) or `morning` (lamp off, sun in the window).

**Main colours:** dark grey wall, brown wood, a cold blue window against an orange lamp. That warm and cold pair is the look.

**Views:** `window` from the bed, `desk` in front of the wall of paper notes, `top` looking down at the empty desk.

**Where things go:** the desk top is at `z = -0.395`, around `x = 0.62, y = 2.65`. Sizes are in metres.

**Use it:** Blender 4.3, no textures, nothing to download.

```
blender -b --factory-startup -P room.py -- night.png window night 1080 1920 128
blender -b --factory-startup -P room.py -- morning.png desk morning 1080 1920 128
```

On Linux or Windows it uses CUDA; set `CYCLES_DEVICE` for another kind of graphics card. The paper notes are blank, so you can
write your own. `notes(12)` sets how many; more notes means more days gone by.

Film: Halve Reel 4. Licence: CC BY 4.0
