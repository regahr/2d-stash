# The dinosaur park: characters and props (GLB)

![all of them, the T-rex and the long-neck also with a bent skeleton](preview.jpg)

From the film "We'll call you": three dinosaurs who work in HR, one that just hatched, three visitors, a cart. Every shape
is made from maths in our own code (see [`rigs/clay-film/`](../../rigs/clay-film/)). Sizes in metres. They open in
Blender, three.js, Unity, Godot.

| File | How it moves |
|---|---|
| `t-rex.glb` | **a real skeleton**, 15 bones: hip, belly, chest, neck, head, two arms of three bones, tail of four. Jaw (`JAW`), eyes (`GAZE`), brows and badge turn on their own |
| `long-neck.glb` | **a real skeleton**, 7 bones: `root` and six along the neck. The head sits on the last one, jaw `LNJAW` |
| `raptor.glb` | no skeleton. Head `RPHEAD`, jaw `RPJAW`, arms with the card `RPARMS` turn as parts |
| `hatchling.glb` | no skeleton. Egg, lid `CAP`, baby `BABY`, jaw `BBJAW`, two hands |
| `visitor-girl.glb`, `visitor-guy.glb`, `visitor-topknot.glb` | no skeleton. Shoulders, elbows, hands and head turn as parts |
| `tour-cart.glb`, `desk-phone.glb`, `cv.glb` | wheels, lever, lantern and handset turn as parts |

## Good to know

- They are made for one camera. The T-rex and the raptor have **no legs**: a desk and a log hid them. The raptor's arms are
  only there behind the card. The visitors' legs are plain, the cart hid them, so they can't walk.
- No animations inside. The acting lives in `timeline.py` in the rig.
- The pressed-clay surface is not in the files, glTF can't carry it. The rig has it, and the thick skins too: these are thinned.
- `hr-park.glb`, the place itself, is in [`worlds/hr-park/`](../../worlds/hr-park/).

Licence: CC BY 4.0
