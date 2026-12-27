# The bathroom and the school photo

![day 1, day 2, day 3, the school photo](preview.png)

**Feels like:** a bathroom that calms down. Hot red on the first day, soft blue on the third, then the flat blue cloth of
a school photo.

**Light:** there is no lamp. The colour is the day.

| Part | Day 1 | Day 2 | Day 3 |
|---|---|---|---|
| Wall | `#F0623C` | `#D9737A` | `#8F9FD0` |
| Tile lines | `#E4532F` | `#C9636B` | `#7F8FC2` |
| Low wall | `#D2482A` | `#B9545E` | `#6B7BB0` |
| Counter top | `#FFE9CC` | `#FBE7DA` | `#EFEBF4` |
| Counter front | `#9E3A2A` | `#8E3E4C` | `#4E5C90` |
| Counter shade | `#7E2A1E` | `#6F2C39` | `#39456F` |
| His shadow | `#C93F24` | `#B35660` | `#6776AC` |
| Her shadow | `#A53420` | `#95424C` | `#525F92` |

The school photo: blue cloth `#3D78B8` with soft blurred spots of `#6FA9DC`, `#2C5C9A`, `#86BCE4` and `#4F8CCB`, a white
print on a cream table `#F6E2BE`.

The room is a wall of square tiles, a counter, a hairbrush, two toothbrushes in a cup and a jar of hair ties. There is no
mirror in the picture: the viewer stands where it would be.

## How a new day comes

The wall and the counter of the new day run in from the left in 8 film frames (`turn(draw, day, k)`). The people change
on the 4th frame.

## Where people stand

The picture is 1080 x 1920. Room and people sit in one group, `translate(118.8 127) scale(0.78)`, and the words stay
outside it. Inside the group he stands with his face at `(540, 690)`, she with hers at `(540, 1330)`, the counter top is
at `y = 1815`. The wall is drawn 300 px wider on every side.

## Make it again

```
python3 world.py            # day1.svg, day2.svg, day3.svg, school-photo.svg
export PLAYWRIGHT_FROM=/a/project/with/playwright
python3 world.py preview    # also preview.png
```

`room(day, people, k)` and `school_photo(people)` take your people. The people are in
[`sprites/picture-day/`](../../sprites/picture-day/). No font is included: the words fall back to system fonts.

Licence: CC BY 4.0
