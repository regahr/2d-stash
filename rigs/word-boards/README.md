# Word boards

![a word leaving the mouth, going round the cheek, the pile, and a knock](preview.jpg)

A long sentence that weighs something. Each word comes out of the lips, is held big under the chin long enough to read,
goes round the cheek and drops on the head. The pile pushes the head down, the hair goes flat, and a fist can break one
board in two. From the ice tea film. No packages, no fonts.

```
sh example.sh                                                             # words.html and four stills
python3 words.py --words "ONE|MORE|THING" --times 0.3,1.0,1.7 --knock 3.5:1
```

`--times` is when each word leaves the lips: take them from the real voice. `--knock time:word` counts words from 0.

## The timing that works

| Step | Seconds after it leaves |
|---|---|
| out of the lips, overshooting a little | 0 to 0.13 |
| held big under the chin | 0.13 to 0.36 |
| round the cheek, turning side by side | 0.36 to 0.56 |
| drop, fast at the end | 0.56 to 0.68 |

A knock is: lift 0.16, **hang 0.14**, strike 0.07 (slow then very fast), squashed 0.06, back 0.30. The hang is what
makes it hit hard. The board cracks on the hit and breaks 0.06 later.

The head sinks and squashes a little for each board, up to six. The boards exist only in his head: nobody else in the
scene should look at them.

The head here is a plain stand-in. For the film's own face see [`sprites/es-teh/`](../../sprites/es-teh/).

Licence: CC BY 4.0
