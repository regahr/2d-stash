# The HR park

![the desk clearing, the long-neck's corner, the hatchery, and the sky at the end](preview.jpg)

**Feels like:** a cheeky theme park a long time ago. Warm, misty, a bit too quiet, and there is a meteor in the sky.

**Light:** a low warm sun from the front left, cream air that swallows everything far away. At the end the whole sky turns
orange. One number does that (`doom` in `timeline.py`).

**Main colours:** deep fern green, cream sky, brown wood, one teal phone.

**Where people stand:** on a cart that follows the path. Stops, in metres (x right, y forward): the desk `(0, -5.2)`, the
long-neck's corner `(0.45, 11.2)`, the hatchery `(6.5, 20)`.

**Use it, quick:** `hr-park.glb`. The path, 1,500 plants, the desk, three signs, the nest. No light, mist, sky or meteor in it.

**Use it, as in the film:** the rig builds it with light, mist and meteor. Blender 4.3, nothing to download:

```
cd rigs/clay-film        # build the shapes first, see its README
CYCLES_DEVICE=METAL blender -b --factory-startup --python-exit-code 1 -P park.py -- out 45 48
```

Characters for it: [`models/hr-park/`](../../models/hr-park/). Film: "We'll call you". Licence: CC BY 4.0
