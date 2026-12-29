# The tutor: a 60 second product demo, wide, built with cheap workers (29 Dec 2026)

Rega's words at the end: "good job all, this is the good example of nibie use on product demo or video produce".
Parts: [`rigs/app-demo/`](../../rigs/app-demo/).

## Who did what
| Part | Who |
|---|---|
| Song | Rega, in Google Flow, from a prompt with the exact seconds. He remixed it to half phonk, half soft EDM |
| Questions, story, words, drawings, briefs, all checks and last fixes | one Opus window at medium effort |
| The model scene (the first one) and the shared base | the same Opus window |
| The other scenes | five DeepSeek flash workers at the same time, each with one or two scenes |
| Voice | Google text to speech, only on the last line |

## The order that worked
1. Facts: what the app really does today. Only that goes in the film.
2. Questions to Rega first: story, shape, length, language, look, voice.
3. Drawings of every scene and a rough cut with a stand-in voice. His notes changed the opening: people must know what it can do before one example.
4. His OK on the drawings. Then the music prompt, alone in its message.
5. Film every state of the real app once, very sharp (typing, sending, answer, tick), from a local copy with recorded answers. Nothing is redrawn, and the live site is not touched.
6. One scene built by the lead, as the model. Then one brief with the shared rules, plus a few lines per scene with the exact seconds of each tap.
7. Five workers at once. Each one looks at its own frames at least two rounds.
8. The lead joins the scenes, looks at frames of the whole film, and fixes the rest itself.
9. The song is cut to the film: the drop on the moment the product opens, the soft part on the change from dark to light, muffled while the person is stuck.

## Numbers
- Workers started at 20:21 and the last one was done at 20:43. The first moving film was with Rega at 20:48.
- Workers used 30.9M tokens (31.2M with the tests), and 0.4 US cents of real money, because a free daily package paid for it. Without such a package the price is different: check first.
- Each worker: 3.5M to 9.2M tokens in 55 to 92 steps. A step late in a session costs about 160,000 tokens, because the whole session is read again.

## What was right
- The real app on screen, with a camera that travels over it.
- The words on screen tell the story alone, so the film works without a voice. Rega took the voice out and said "it is fire". The voice came back only for the name and the main line.
- A model scene, not a long explanation. All scenes look like one film.
- Hiding the skill list from the workers: a first step fell from about 31,000 to 10,000 tokens.

## What was wrong
- The half-used line of the token budget was missed: it passed between two looks. Let the counter itself send that line.
- Long worker sessions. Better: one scene for each worker, stop after two rounds of looking, small faults go to the lead.
- One recorded answer was lost, because it was saved only at the end. Save each answer when it comes.
- A voice was written and cut before anyone asked if the film needs one. Show the film without a voice first.
- The free voice limit is ten a day. Do the whole script in one request.
- The captions took seven rounds. Rega's line for the next one: `rega-pen plain no-robot no-advert no-you no-headache no-example no-confession`. First line: "I'm building a <what it is>, <name>: <link>", then what was done.
