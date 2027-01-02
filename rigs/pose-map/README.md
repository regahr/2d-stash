# pose-map
Real arm poses, found once, saved for ever. Look at `index.jpg`, take a name, draw. Never guess a shoulder, elbow or wrist, and never ask Rega for photos.

**Use a pose (free, at once)**
```python
import posemap as PM
arms = PM.fit(PM.get('throw-salt', mirror=False), L=(728, 1160), R=(1016, 1160))   # our person's two shoulder points
arms['L']['shoulder'], arms['L']['elbow'], arms['L']['wrist'], arms['L']['hand']      # picture pixels
```
L and R are sides of the picture. Mix two poses: one arm from each. Both arms, every time.

**The pose is not in the map**
1. Make a picture of a person doing it: a job with `"control": null` in `draw_modal.py` (3 seeds). Free-licence photos work too, but a helper found none in 10 minutes.
2. `skeleton.py pictures/<file>.jpg` reads the joints (Mac, free). Look at `joints/<file>-over.jpg`: right number of arms, joints on the body.
3. Add the name to `poses.json`, run `posemap.py`, then `index.py`.
Only if this keeps failing: ask Rega for an HTML with pictures from Gemini (he offered, 2026-12-28).

**See the pose on our own person (ControlNet)**
`example-layout.py` turns the fitted joints plus our person's head into an OpenPose picture and writes the jobs; `draw_modal.py` draws them. Use the result as a guide for shape, sleeve and overlap. Never put it in the film: it draws a new person each time.

**What the 13 poses teach**
- Upper arm is about 0.8 of the shoulder width, in every pose. The elbow hangs beside the body, about 0.75 below the shoulder.
- So there must be about 0.8 shoulder widths of room between the shoulders and the table. On "Secukupnya" the counter was at chest height, and five film versions had wrong arms. Lowering the counter fixed all of them.
- An arm behind a pot is drawn before the pot, or the elbow lands in the soup.
- A pose turned in the wrist needs the hand turned with the forearm, or the wrist looks broken.
- If two people stand close, a hand must show the sleeve it comes from, or it reads as the other person's.

**Licences (checked 2026-12-28):** DWPose and the ControlNet Apache 2.0, SDXL base openrail++, VAE MIT. OpenPose itself is not free for business, so it is not used, only its picture format.
**Cost:** about $0.04 to $0.11 a run on Modal. `spent.jsonl` is written next to the script. Modal: `runs/research-blender-assets/build/modal/venv/bin/modal`.

## Palms first (2026-12-31)
For every hand: decide the side before drawing. Never choose a mirror by eye.
- x = right in the picture, y = up, z = toward the viewer. The person's RIGHT arm is on the LEFT of the picture.
- f = wrist to knuckles, n = out of the palm, t = thumb side. Right hand t = f x n, left hand t = n x f.
- Palm to us: fingertips and nails, thumb in front. Back to us: knuckles, no fingertips, thumb behind. Edge: thumb and first finger in front, or little finger in front.
- The right side is not enough: the turn must be one a person would really use for that action, elbow too. The 3D body in `../arm-body` decides that. An arm that reaches out has its elbow BELOW the line from shoulder to wrist. Serving with a fork: elbow low, thumb on top of the handle, never a fist with the thumb down at the tines (Rega, 2026-12-31).
- A stick in a fist runs along t. A back view never shows one lone straight finger (it reads as a rude sign).

**Run** (from this folder)
```
python3 handside.py                                   # tests of the rule
uv run --no-project --with numpy --with opencv-python-headless python hand_control.py draw --hand right --f up --n "to us" --curl fist -o hand.png
uv run --no-project --with rtmlib --with onnxruntime --with opencv-python-headless --with numpy python hand_control.py read photo.jpg --hand right --f down --n "to own thigh" --curl loose
```
`read` answers PASS or FAIL for the thumb side only. Back or palm, and whether the hand does the thing, is still looked at by eye.
The flat drawings and their gate are in `../flat-hands/`.

**What ControlNet can and cannot do with hands (two runs, 2026-12-31)**
- From a skeleton only, it guesses. 90 pictures with our own flat skeletons: 4 usable, none with a held thing. 24 more with the 3D body's skeleton (fingers included): elbow and thumb were still not kept reliably.
- From the 3D body's depth picture, it follows: elbow bend and thumb side were kept, with depth alone and with skeleton + depth + normal (`draw_body.py`, default all three).
- It follows a WRONG body just as well: the unnatural fork serve was drawn faithfully. So the body and its check come first. `draw_body.py` refuses a pose whose verdict is not "natural".
- The body and its check are in `../arm-body/`. It does not judge the palm of a hand that lies on something or holds a page: look at those yourself.
- It copies the body's shape too (bald head, build, tight clothes). The result is a guide for shape, sleeve and overlap. Never put it in the film.
- For flat drawings the computed rule above still decides; a generated photo of a hand is only a help.

```
modal run draw_body.py --export <body export folder> --jobs jobs.json --out drawn          # cost estimate, no GPU
modal run draw_body.py --export <body export folder> --jobs jobs.json --out drawn --yes    # draws
```
The export folder holds `<name>-depth.png`, `-normal.png`, `-joints.json`; the jobs file is described at the top of `draw_body.py`. One L40S, at most about 0.48 dollars a run; our 76 pictures cost at most 0.268. Union ControlNet: Apache 2.0.

The 4 usable pictures of the first run are still in `pictures/` and `joints/`: `palm-table-hand-right`, `palm-hanging-left`, `palm-heart-right`, `palm-arms-hang-both`.
