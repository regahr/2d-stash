# Painted cat: a woman, her orange cat and a very thick book

![moments of the film](preview.jpg)

Everything drawn for "The Cat Decides", a 31 second warm painted film. Python and skia, no generated pictures.

| File | What it holds |
|---|---|
| `src/scene.py` | the room, the woman, the cat in four ways (`cat_sit`, `cat_flat`, `cat_loaf`, `cat_back`), sleeves, hands, the book, the paper, the words |
| `src/film.py` | the whole film as one function of time, the colour pass (`grade`), and drawing in 24 parts side by side |
| `src/themes.py` | evening, night, morning |
| `src/paint.py`, `kit.py`, `light.py`, `render.py`, `actors.py` | the painting tools, from the Warm painting style |
| `src/cover_example.py` | covers from a moment of the film without its words |
| `arms.json` | the joints of every arm, all passed by [`rigs/arm-body/`](../arm-body/) |
| `scenes.json` | the story, scene by scene |

```
K=.5 python src/film.py --out moments.jpg --sheet 2.6 4.9 16 28    # single moments
K=1  python src/film.py --blur --out film.mp4                       # the whole film, under 2 minutes on a Mac
```

Needs numpy, skia-python and ffmpeg. The letters use Marker Felt, a Mac font. The end carries the Halve mark: take out
`mark` for another film. Licence: CC BY 4.0, the Halve mark and name not included.

The plan and the lessons: [the cat](../../reel-studies/plans/the-cat.md).
