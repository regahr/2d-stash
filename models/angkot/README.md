# The angkot: three people, a rooster and the minibus (GLB)

![all of them, each opened again from its own file](preview.jpg)

From "Kiri, Bang", a talking comedy in an Indonesian minibus. Every shape is made from maths in our own code (see
[`rigs/clay-angkot/`](../../rigs/clay-angkot/)). Sizes in metres. The preview shows each file opened again in an empty scene.

| File | What is in it |
|---|---|
| `student.glb` | **no skeleton: named parts in a tree, each with its origin at the joint.** `hips` > `upper` > `head` (brows, eyes with glints, mouth, hair), `torso`, `yoke`, `collar`, `uarmL` > `farmL` > `handL`; `hips` > `thighL` > `shinL`; the same on the right. 1.8 m, standing |
| `old-man.glb` | the same tree, with his `peci` cap, moustache, side hair and a batik shirt |
| `driver.glb` | the same tree, with `caproot` (turn it to tip the cap), sunglasses, beard and towel |
| `student-hair-combed.glb` | his neat hair of the last day. Put it on `head` in place of `mop` |
| `open-palm.glb` | the old man's offered hand, palm up, origin at the wrist |
| `rooster.glb` | `neck` > `head` > `beak_upper`, `beak_lower`, two eyes with lids; `tail`. Turn the neck, open the beak. **He has no wings and no body:** he sits in the bag |
| `striped-bag.glb` | the bag, origin at its foot. Put it 0.21 m under the rooster's origin |
| `backpack.glb` | the yellow backpack with pocket, zip, loop and two straps |
| `seat.glb` | one seat: bench, two cushions and their piping |
| `hand-strap-ring.glb` | strap and ring. `swing` has its origin on the rail |
| `angkot-cabin.glb` | the whole inside without people: walls, windows, benches, rails, `ring1` to `ring3`, the driver's seat and wheel |
| `road-sign.glb` | the blue road sign with a blank board |
| `tree.glb`, `house.glb` | the street tree and one house |

## Good to know

- Colours are flat. The clay finger dents and noise textures are not in the files, glTF cannot carry them. The rig has
  them. The batik is the one thing baked into small pictures.
- No animations inside. The acting is code in the rig. Only the smiling mouth is in each file; the other mouths are in
  the rig. So are the other hand shapes.
- Other days: the student's shirts are `MAS_SHIRT` and the old man's batik colours are `BATIK` in `timeline.py`. For the
  student, set his shirt's base colour in any 3D tool. For the batik, change `T.BATIK[0]` in `export_glb.py` to another
  day and run it again with `ONLY=old-man`.
- To make the files again: `rigs/clay-angkot/export_glb.py`.
- The place itself is in [`worlds/angkot/`](../../worlds/angkot/).

Licence: CC BY 4.0
