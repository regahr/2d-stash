# Voice fit

The picture is drawn and timed with free computer voices. Then the real voices arrive and every line has another length.
This fits the picture to them without touching one drawing key, and cuts the lines out of the takes.

```
python3 example.py        # makes its own beeps, writes out/
```

## When to use it

- The animation is finished and hangs on placeholder voice times.
- New voices are longer or shorter than the old ones (they were: one film grew from 41 to 47 seconds).
- You want to set each pause by hand, in seconds, and keep the movement natural.

Not for a film that is not timed yet: time it from the real voices from the start.

## How

```python
m = TimeMap(slowest=.5, fastest=2.5)
m.gap(old_start_of_line_1, .05)
for each line:
    at = m.line(new_length, old_start, old_end)     # pinned start to start and end to end
    m.gap(old_start_of_next_line, seconds)          # the pause, by hand
picture = draw_old_frame(m.old_of(t))               # t = second of the new film
sound_at = m.new_of(old_event_second)               # knocks, thuds, music cues
```

- **Speed limit.** A gap that is much longer than drawn would make the picture crawl. Then it also takes the last part
  of the line before (mouths follow the voice, not this clock). What still breaks the limit is listed in `m.notes`.
- **Fast actions inside a gap** (a knock, something falling) should keep their own speed. Split the gap with two `gap`
  calls, one for the action at its drawn length.
- **Words.** `line(..., inner=[(new seconds from line start, old second)])` pins single words.

## Cutting takes

One generation can hold several lines. `cut(samples, window, splits)` trims to the sound and splits at the quietest
moment near the second you give. `joined=True` for pieces that continue each other: no fade, nothing lost.
Measure the edges yourself: cut points from a tool clipped the first sound of some words.

Never change the speed or pitch of a voice to make it fit. Change the gaps.

Licence: CC BY 4.0
