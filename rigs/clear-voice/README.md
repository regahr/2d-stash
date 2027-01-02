# Clear voice

Spoken lines that sounded dull and covered, made clear. Rega heard a talking film before and after and said yes to this one
(31 Dec 2026). It runs on this computer; no voice is sent anywhere.

```
sh setup.sh          # once per computer. The model, about 1 GB, downloads on first use
```

`rigs/sound-mix/mix.py` uses it by itself for every `voice` cue. A film with its own sound code (numpy) calls it:

```python
import clear_voice as CV                                             # put this folder on sys.path
lines  = CV.clear_lines({'L1': ('MAS', 'voice/l1.wav')})             # key: (speaker, file). All lines of one speaker together
turn   = CV.same_loud(lines)                                         # dB per line, so that no line gets lost: lines[k] * CV.lin(turn[k])
music  = CV.step_back(music,  [(start, samples)], 'music')           # samples with their level in the film
sounds = CV.step_back(sounds, [(start, samples)], 'effect')
```

## What it does, in this order

1. **Repair.** [Sidon](https://github.com/sarulab-speech/Sidon) v0.1 (MIT, code and weights) rebuilds the line. A voice tool can hand
   you a dull take, and turning knobs alone was not enough: that version got a no.
2. **Tone.** One curve per speaker, towards the tone of clear Reels. It moves only what is missing.
3. **Even.** Loud and soft syllables closer together, sharp s sounds held down.
4. **Every line about equally loud.** A quiet line gets lost, and it also pulls the music down with it.
5. **Calm music.** It goes to one level for a whole talk, with more room where the voice lives, its deep part too. It comes up again
   only in a real pause (2.2 seconds without a word). Sounds still step back line by line, following each hit.

## Rules

- Speech only. A laugh, a gasp, a growl or a sung line stays as it is (`"raw": true` in a mix plan): not tested on those.
- No shared echo on a spoken line.
- The repair can change a sound a little. A speech-to-text check heard "Simi" for "sini" on one line alone. Read every line back
  before and after, and let a person listen.
- The repaired version is the only one offered, in every language. Do not prepare one without the repair to compare.
- Repair: tested by ear on one Bahasa film. Even lines and calm music (1 Jan 2027): picked by ear on one English film, over the older
  mix. In that film some lines were 10 dB quieter than others, so the music jumped up and down. Check your lines first.
- A line that must stay a whisper: give it its own level after `same_loud`, or mark it `raw` in a mix plan.
- Lines made clear with an older version: `CV.air` brings only the top of the voice up to the newer tone.
- Lines of up to 30 seconds each. Each repaired line is kept in `~/.cache/clear-voice/lines`.

Licence: CC BY 4.0 for this code. Sidon keeps its own MIT licence.
