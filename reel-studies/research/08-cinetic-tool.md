# 08. Is the free launch-film tool "Cinetic" worth it?

**Short answer:** yes, for small jobs. It doesn't make a film by itself.

**How I looked** (24 and 25 Dec 2026): read all 25 files of [Leonxlnx/cinetic](https://github.com/Leonxlnx/cinetic) at
commit `3f7836b` before running anything, then made a whole film with it.

| Question | Answer |
|---|---|
| Real, free, open? | Yes, MIT |
| Safe? | The tool itself sends nothing. The one-line `npx` installer does send a usage report. Copy the folder by hand |
| Does it draw people, places, stories? | No. The 3D man in the advert is not in the box |
| Does it work on a Mac? | Only after one fix: words with a space were drawn wrong. In `lettering.py`, line 469, ask for each letter by itself: `paths = [vector.getPath(i) for i in ids]` |

**What it was good for:** shaping words, sending pictures to a video file with the right colours, the open shutter for fast
moves, and checks. Its frame check found two small jumps I had missed. My own check found eight more.

**What it was not good for:** its sound mixer lifts a quiet room to a loud hiss. Its guide is made for software films and
tells you to leave props and places out.

**So:** the look of The squire came from our own code, now in [`rigs/painted-2d/`](../../rigs/painted-2d/). That rig has its
own small renderer and doesn't need the tool.

**Status:** done.
