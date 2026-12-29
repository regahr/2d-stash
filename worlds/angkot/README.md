# The angkot

![the inside of the minibus, empty, with the street behind](preview.jpg)

The inside of an Indonesian minibus and the street behind its windows, without the people. Two benches face to face,
three red cushions on one side, hand rings, a small DOA IBU plate, and a street that loops.

## Light

| Lamp | Where | Power | Colour |
|---|---|---|---|
| key | area, over the aisle near the middle | 17 | `#FFEDD6` |
| lens | small area that follows the camera | 6 | `#FFF2E0` |
| fill | wide area from the front | 14 | `#FFEDD6` |
| back | area under the rear window | 5 | `#FFF0D0` |
| sun | from outside, a little weaker on day three | 3.5 | `#FFDCA3` |

The sky is `#CFE6EA` at 0.85. Each new day starts with a short dip to dark: all lamps go down to 0.3 and come back.
View transform AgX, look "Medium High Contrast". Watch the key lamp: a face that sits close under it goes pale.

## Colours

Walls `#2E9C93`, ceiling `#EFE3C6`, floor `#5A4A3F`, green cushions `#1F7F7A`, red cushions `#C4483C`, piping `#F7EBCB`.
After the render, `grade()` in `words.py` pushes the shadows to teal and the light to amber.

## Make it again

`rigs/clay-angkot/angkot.py` builds the cabin, `street.py` the street (a 63 m loop with houses, trees, lamp posts, two
shop signs, the KAMPUS board and a footbridge that passes at each change of day), `camlight.py` the light. The GLB of the
cabin is in [`models/angkot/`](../../models/angkot/).

Licence: CC BY 4.0
