# Film cover

![two covers from one picture](preview.jpg)

A cover for a vertical film: one picture from it plus one line, as one package.

```
PLAYWRIGHT_FROM=/a/project/with/playwright node cover.mjs picture.png "The line" --box top --shift 190 --out cover.jpg
PLAYWRIGHT_FROM=/a/project/with/playwright node cover.mjs example.json       # writes out/
```

- **The crop.** A profile grid shows only the middle of a 9:16 cover (rows 240 to 1680 of 1920). The words stay inside
  it, and the script stops if the line cannot fit.
- **`box`** puts the words at the top or the bottom of that part. **`shift`** moves the picture down (or up, negative)
  so the words do not sit on a face.
- **The empty strip** left by a shift is filled with the colour of the picture's own edge, so it does not show.
- Pictures: PNG, JPG, WebP or SVG, 9:16.
- Make several pairs of picture and line, look at them next to each other, then pick.

No font is included: it asks for Arial Rounded and falls back to a system font.

Licence: CC BY 4.0
