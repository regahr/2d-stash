# app-demo

A wide product film made from true screenshots of an app, with a camera that travels over them. Built with HyperFrames (HTML and GSAP, rendered to video).

![six frames](preview.jpg)

| File | What it is |
|---|---|
| `model-scene.html` | One finished scene. `cam()` puts a point of the app at a point of the frame, `on()` swaps one screenshot for the next at the tap, and the end moves out to the left into the next scene. Copy this for every scene. |
| `worker-brief.md` | The shared rules that five workers got at the same time. Add the lines of one scene under it, with the seconds of each tap. |
| `mix.py` | Voice, small sounds and song on the film's clock. The song goes down under the voice. Set `SOUND_STASH` to the sound-stash folder. |
| `mix_end.py` | The same with only the last line spoken, each phrase on its words. Reads the sound list of `mix.py`. |
| `arrange.py` | Cuts one finished song to the film: drop, soft part, one bar out, muffled for a moment. |

Not included: screenshots, logo, fonts, song and voices. The times in the scripts belong to the tutor film, change them.
Read [the plan](../../reel-studies/plans/the-tutor.md) first.
