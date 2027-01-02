# Sound mix

One sound track for a short film, from a plain list: which sound, when, how loud. It puts everything in the same small
room, lets the music step back for voices and jokes, and evens out the loudness for a phone.

```
python3 mix.py plan.json out.wav film.mp4 film-with-sound.mp4
```

No sounds are included. To hear it work with plain test tones:

```
python3 make-example.py && python3 mix.py example/plan.json example/out.wav
```

## The plan

```json
{ "length": 30.4,
  "dips": [[10.27, 10.92, 8]],
  "cues": [
    { "file": "music.wav",  "at": 0,     "kind": "music",  "gain": -8 },
    { "file": "splash.wav", "at": 5.98,  "kind": "effect", "gain": -9, "tone": "highpass=f=180" },
    { "file": "tap.wav",    "at": 10.36, "kind": "dry",    "gain": -5, "pan": 0.2 },
    { "file": "laugh.wav",  "at": 23.46, "kind": "voice",  "gain": -2, "raw": true } ] }
```

- `at` is seconds in the film. `gain` is dB. `pan` goes from -1 (left) to 1 (right). `tone` is any ffmpeg audio filter.
- `kind`: `voice` is a spoken line: it is repaired and made clear, gets no echo, and music and sounds step back under it
  ([clear-voice](../clear-voice/README.md), set up once with `sh ../clear-voice/setup.sh`). Give each line its speaker: `"who": "MAS"`.
  A laugh, a gasp or a sung line gets `"raw": true`: no repair, a little room. `music` and `effect` share the room, `dry` gets no room (small
  joke sounds), `bed` is a quiet background such as water.
- `dips`: from, to, how many dB the music steps back.

## What I learned with it

- The same echo on everything buries the jokes. Keep a tap or a click dry.
- Dip the music 6 to 8 dB for a joke, and let it return on the payoff.
- Put a faint warm background under a tender silence.
- One splash is the biggest, and it is the climax.
- A free recording of a real child is allowed by its licence, but you can't ask the family. I made her laugh with
  ElevenLabs, four takes, and picked by ear inside the real scene, next to the real one. The prompt: "A real four-year-old
  girl laughing with delight: first a small giggle, then a bubbly belly laugh that slowly settles. One child only, close
  microphone, dry, no music, no other people, no background noise."

## Where the film's effects came from

All CC0 on Freesound, so you can fetch them yourself:
[wet slap](https://freesound.org/people/j1987/sounds/532140/) (the star), [glass tap](https://freesound.org/people/CJspellsfish/sounds/668383/)
(finger on the wrist), [rubber duck](https://freesound.org/people/csaszi/sounds/350917/),
[splashes](https://freesound.org/people/felix.blume/sounds/434978/), [cannonball](https://freesound.org/people/tbsounddesigns/sounds/530152/)
(the catch), [body dive](https://freesound.org/people/kyles/sounds/637823/) (the flop),
[swimming](https://freesound.org/people/craigsmith/sounds/438845/), [close water](https://freesound.org/people/craigsmith/sounds/438852/),
[busy pool](https://freesound.org/people/Sandermotions/sounds/278864/), [gasp](https://freesound.org/people/jawbutch/sounds/344415/),
[sigh](https://freesound.org/people/purplereptar/sounds/449438/), [man laughing](https://freesound.org/people/moxobna/sounds/44884/).

Licence: CC BY 4.0
- Free recordings that worked are in [`free-sounds.md`](free-sounds.md).
- Changed on 1 Jan 2027: all spoken lines come out about equally loud, and the music stays calm through a whole talk. An older plan mixed
  again will sound different.
- Changed on 31 Dec 2026: spoken lines are made clear by default. An older plan mixed again will sound different.
- Repaired on 25 Dec 2026: newer ffmpeg versions sometimes cut the music off early when the last voice was long over.
