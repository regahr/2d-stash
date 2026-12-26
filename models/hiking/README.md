# The hike: hiker, things and trail props (GLB)

![all of them, each opened again from its own file](preview.jpg)

From the hiking film: a man who points at a mountain and walks there one day at a time. Every shape is made from maths
in our own code (see [`rigs/clay-hike/`](../../rigs/clay-hike/)). Sizes in metres. The preview shows each file opened
again in an empty scene. **Lantern model by Rega.**

| File | What is in it |
|---|---|
| `hiker.glb` | **no skeleton: named parts in a tree, each with its origin at the joint.** `hips` > `upper` > `head` (`hat`, `tuft`, `moustache`, `eyes`, `browL/R`, `mouth_smile`), `bag` > `cup`, `straps`; `uarmL` > `farmL` > `handL`; `hips` > `thighL` > `shinL` > `bootL`; the same on the right. About 1.8 m, standing |
| `hat.glb` | crown, brim and band, origin where it sits on his head |
| `backpack.glb` | the bag with its bedroll, the straps and the steel cup hanging from it |
| `mug.glb` | the camp mug with tea and a handle big enough for four fingers |
| `snail.glb` | coral shell with a cream spiral. It only ever watches |
| `lantern.glb` | the trail lantern with its number plate. The lamp hangs from `swing`: turn it to swing |
| `campfire.glb` | nine stones, four logs, five flames |
| `log-bridge.glb` | the log over the gap, 4 m, with its moss and cut end |
| `ledge.glb` | the piece of wet rock and mud that leaves with him, cut 1.7 m under its top |
| `wet-rock.glb` | one cracked boulder, wet |
| `conifer.glb` | the small autumn tree of the far slopes, 60 triangles |
| `bush-and-grass.glb` | one bush and one grass tuft, side by side |

## Good to know

- Colours are flat. The clay finger dents, the noise textures and the glow are not in the files, glTF cannot carry them.
  The rig has them.
- No animations inside. The acting is code in the rig. Only the smiling mouth is in the file; the other mouths are in the rig.
- To make the files again: `rigs/clay-hike/export_glb.py`.
- The place itself is in [`worlds/autumn-mountain/`](../../worlds/autumn-mountain/).

Licence: CC BY 4.0
