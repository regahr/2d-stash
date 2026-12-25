# Growl voice

An animal character that talks like a real person, with a silly growl. The growl comes first, then the words, with a little
of the same growl underneath. This is the voice of the dinosaurs in [We'll call you](../../reel-studies/plans/the-dino-park.md).
No voices are included.

```
python3 growl.py                      # a test with plain tones
python3 growl.py plan.json lines/     # one sound file per line
```

```json
{ "take": "my-take.mp3",
  "tone": "highpass=f=60",
  "lines": [
    { "name": "call-you", "growl": [0, 0.86], "words": [1.28, 2.30], "word_at": 3.4 },
    { "name": "on-file",  "growl": [2.92, 3.66], "words": [4.03, 5.28], "height": 0.95, "speed": 1.13 },
    { "name": "come-back", "growl": [8.54, 8.80], "words": [8.82, 9.93], "far": true } ] }
```

- `growl` and `words`: from and to, in seconds of the take. `word_at`: the film second for the first word. The tool tells you
  where to start the file, so the mouth still fits.
- `height`: 1 is the voice as it is, lower for a big animal, higher for a small one. `speed`: only the words get faster.
- `far`: a shout from down the road.

## What I learned with it

- Robot mumble is funny for a rough film. A real voice that growls is funnier in the final one.
- Ask for the growl in the take itself: one growl before each line, then a short pause. An added growl sounds glued on.
- One take can play all the animals. Give each its own height, so they don't sound like the same guy.
- Let a speech reader write down what it hears. A growl turned "on file" into "on fire". Less growl under that line and
  quicker words fixed it.

Licence: CC BY 4.0
