# Dinner with her dad

A man learns to say three Spanish sentences for his girlfriend's dad, and her little sister is the teacher. These are the
people and props from that 38 second drawn film: Ben, Mia, Ana and the dad. There are no other guests in the film.

![all the sprites](../../previews/dinner-dad.png)

- `svg/`: 27 people and 14 props, cropped to the drawing. `png/`: previews on a clear ground.
- The shapes come from the film's own drawing code. Nothing was drawn again.

## Move them

- In a person, the parts are named groups: `body` (legs and torso), `head`, `arm_left`, `arm_right`. Left and right are
  as you see them.
- Some have `head_extra` (a note on the forehead, a grin), `hands` (both hands laced) or `arms_juice` (both arms with the
  glass). Ben and the dad at the door are one `body` group each.
- The people stand on their full legs. In the film the table hid the legs of the ones who sit.
- The pot has two groups, `steam` and `pot`. The steam is see-through and has no outline: with a dark outline it read as
  noodles.
- The fork and the flowers sit inside the arm that holds them.
- There is no serving spoon. The dad serves with a fork, and the spoon here is Ben's wooden stirring spoon.

The hand holds are in [`rigs/flat-hands/`](../../rigs/flat-hands/) (`offer()` for the note and the photo, `serve()` for the fork).

The place is in [`worlds/dinner-table/`](../../worlds/dinner-table/), and the story in
[the plan](../../reel-studies/plans/the-dinner.md).

Licence: CC BY 4.0
