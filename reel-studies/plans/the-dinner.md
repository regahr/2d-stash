# The dinner: the plan, and what became of it

A 38.4 second drawn film in English and Spanish, made on 31 December 2026. A man meets his girlfriend's dad on Sunday.
Her little sister says the dad only speaks Spanish and gives him one sentence a day. He says all three at dinner, and the
dad answers in perfect English. Viewer numbers after one day are near the end.

## The idea that holds it together

**Meeting the final boss.** Everything before the dinner builds the boss. One word in English melts him.

The mood: terracotta, cream and olive, with a boss light that grows with his fear.

- People and props: [`sprites/dinner-dad/`](../../sprites/dinner-dad/)
- Kitchen and table: [`worlds/dinner-table/`](../../worlds/dinner-table/)
- Hand holds: [`rigs/flat-hands/`](../../rigs/flat-hands/)

## The story in beats

| Second | What happens |
|---|---|
| 0.0 | the little sister pins him to the wall with a big framed photo of the dad |
| 3.0 | she slaps a yellow note on his forehead |
| 3.4 | he tries one word of Spanish on the photo |
| 7.0 | Monday: he stirs a pot and reads. "Again." |
| 10.2 | Wednesday: stuck. She tears the long note into three pieces |
| 14.8 | Friday: no note. He says it to a photo of his girlfriend and means it |
| 18.2 | Sunday: the door opens and the dad fills it |
| 20.0 | at the table he stands up and says all three sentences |
| 26.0 | nobody moves. The dad puts down his fork |
| 27.6 | the dad answers in perfect English |
| 31.0 | all heads turn to the sister. She is not sorry |
| 33.6 | the dad gives him the biggest piece and fights a grin |
| 35.4 | the question to the viewer |

## The lines

| Second | Who | Line | In English |
|---|---|---|---|
| 0.1 | Mia | Sunday you meet our dad. He only speaks Spanish. | |
| 3.7 | Ben | ...Hola? | Hello? |
| 4.7 | Mia | My sister picked you? One sentence a day. | |
| 7.4 | Ben | Gracias por invitarme. | Thank you for having me. |
| 9.3 | Mia | Again. | |
| 10.4 | Ben | Huele... huele... | It smells... |
| 11.9 | Mia | Small pieces. | |
| 12.8 | Ben | Huele. Muy. Bien. | It smells very good. |
| 15.3 | Ben | Su hija me hace muy feliz. | Your daughter makes me very happy. |
| 20.7 | Ben | Gracias por invitarme. Huele muy bien. Su hija me hace muy feliz. | all three |
| 28.0 | Dad | Lovely. I teach English. You could have just asked. | |
| 32.4 | Mia | But now you like him. | |
| 34.0 | Dad | Say the last one again. | |

The last words on screen: "What did you learn to say for their family?"

The callback: the three sentences learned in small pieces come back in one breath, and the dad asks for the last one again.

## Timing

- The story was 36.6 seconds. The last scene got 1.8 seconds more, so the question can be read for 3 seconds.
- A big move leans back first (3 to 5 pictures), goes fast, passes its goal a little, then settles.
- A new drawing every 2nd picture, at 30 pictures a second.
- The camera rests whenever somebody speaks.

## Look

- Drawn, flat colours with one soft wash, then a soft grade and paper grain.
- Faces in the upper middle. The top 18 percent stays quiet for words.
- No zoom to land a joke, no floating hands, not everybody moving at once, no black shadows, no mean faces.
- A scared person never stands dead still.
- No cuts: every change of scene is one camera move.
- The end card is not included here.

## Sound plan

- **Voices:** three computer voices from a paid service, two takes, picked by ear on one page. Every spoken line goes
  through [`rigs/clear-voice/`](../../rigs/clear-voice/), and only the repaired voice is used.
- **Music:** one Spanish guitar take from a paid AI music tool. It is joined inside the dead quiet, so the last chord
  lands on the last picture.
- **Quiet:** the music steps back 14 dB from 26.0 to 27.9.
- **Effects:** all from my [sound-stash](https://github.com/regahr/sound-stash): a snap for the note, slide whooshes for the camera, paper for the tear,
  door air, a swell, cloth, a clink for the fork, a spoon and a pop for the plate.

No sounds, music or voices are in this repo.

## Build order

1. The idea, then the story, rewritten until approved.
2. Mood and colours, picked from real pictures.
3. Look list, then a movement plan second by second, with what each person thinks.
4. Poses and hand holds.
5. A rough moving sketch. Read and approved before the real picture.
6. The real picture, drawn by code.
7. Voices and music, picked by ear.
8. The full film, then a picture review by a second model. **This film skipped that review.**
9. Cover and caption as one package: [`rigs/film-cover/`](../../rigs/film-cover/).

## What was right

1. **The rough sketch came before the real picture.** The notes on it fixed the hands and the cuts.
2. **A new hold for giving a flat thing:** thumb on top, fingers behind the paper.
3. **Three hard cuts became camera moves.**
4. **Soft steam with no outline.**
5. **Arms checked against a 3D body,** which caught a twisted serving arm.

## What was wrong, and what was better

| Wrong | Better |
|---|---|
| the hand giving and taking a card looked awkward | the `offer` hold |
| several scene changes had no move between them | one camera move for each |
| the dad's lifting arm looked twisted: elbow held up, thumb to the side | elbow lower, thumb up and toward us |
| steam with a dark outline read as noodles | soft see-through steam |

Still weak in the final film: the fork fingers are muddy, the serving arm is long, the tear on Wednesday is quick, and one
head turn is weak.

## What viewers did in the first 24 hours

| | Instagram | Facebook |
|---|---|---|
| Views | 1,967 | 268 |
| Likes | 54 | 1 |
| Comments | 0 | 0 |
| Shares | 0 | 0 |
| Saves | 2 | not known |
| Average watch per view | 15.5 of 38.4 seconds | not known |

- Almost all Instagram views came in the first 4 hours (1,907).
- Nobody answered the question at the end.
- The average watch is less than half of the film and the joke lands in the last third, so many viewers probably never
  saw it. Where they left is not known.

To try next time (ideas, one film proves nothing): show a taste of the payoff in the first seconds, reach the payoff
sooner, and ask something that can be answered in one word.

## Prompt: review of the full film

Fill in the blanks in capitals. Attach the video. This film skipped this review, so it is not tested on this film.

```
Please review the step "Full film" of my Reel "TITLE".
The words are in this language: LANGUAGE.
Viewers are on a phone, and many watch without sound.

Look at each thing below. Is it there, and is it the right thing?
- The result of the program check
- The film that plays
- The colour grading of the film

Approved, these must stay:
LIST OF APPROVED STEPS
The story, as approved:
SCENE BY SCENE: TIME, WHAT HAPPENS, WHO SAYS WHAT
Do not cut any of them. Only I cut things.
Every joke must stay too.

For each problem give: the time (or which thing, for a picture), what a viewer sees, why it feels wrong, the exact change,
and MUST FIX or POLISH.
If something approved does not work, say why and how to fix it.
End with the three changes that matter most, or "ready to go on".

Answer with one complete HTML file, up to </html>. All words as normal text, not inside JavaScript. No outside files.
Ten lines of CSS at most. Most important changes first.
```

Licence: CC BY 4.0
