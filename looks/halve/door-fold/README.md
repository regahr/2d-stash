# Door and fold along the stepped line

The mark's two halves part along their stepped cut so the camera can pass through (door), and later open a little,
flash the line and close again (fold).

![door and fold](preview.png)

*Door at 0, 0.9 and 1.15 s; fold 0.25 and 1.8 s after it starts.*

## Use

Load `door-fold.js` and put the returned markup inside an SVG with `viewBox="0 0 1080 1920"`:

```js
svg.innerHTML = DoorFold.door(t);          // t from 0 to 1.8 s
svg.innerHTML = DoorFold.fold(t - 25);     // fold starting at 25 s
```

## Knobs

`door`: `dur`, `from`, `to` (mark size in px), `cx`, `cy`, `spread` (how far each half slides, `[x, y]`).
`fold`: `size`, `cx`, `cy`, `gap` (px), `tilt` (degrees).

## Licence

The Halve mark, and so this folder, is Halve brand: not under CC BY. All rights reserved.
