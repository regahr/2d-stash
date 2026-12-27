# Voice picker

![the page: takes side by side](preview.png)

Pick voices and music by ear on one page: old next to new, one press to listen, one press to choose, one to copy the
answer, and one to **hear the chosen voices talk to each other over the chosen music**. That last button is why the
picks came back without a single question.

```
python3 make-example.py                       # tones, picker.json, out/picker.html
python3 make.py your.json your-page.html      # your own takes
```

One self-contained HTML file with the sounds inside. No packages. ffmpeg only if your takes are not WAV and you want
the wave picture.

`picker.json` is written by the example; the fields are listed at the top of `make.py`. `cuts` says where each line
sits inside a take, so one generation can hold many lines. The button words can be changed with `labels` (mine were
Indonesian: `Dengar`, `Choose`, `Copy answer`).

The pauses on this button are only roughly the film's, and there are no sound effects: say so on the page.

The page holds your takes. Check who may hear them before you share it.

Licence: CC BY 4.0
