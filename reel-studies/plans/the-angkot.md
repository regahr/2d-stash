# The angkot: the plan, and what became of it

A 30.7-second clay film in Bahasa Indonesia, made on 29 December 2026 in Blender. A shy student says "Kiri, Bang" (stop here,
please) so softly that the driver never hears it and he rides past his campus. An older man with a rooster lets him practise,
one seat further away each day. No viewer numbers yet.

## The idea that holds it together

**The words "Kiri, Bang" are things made of clay.** They droop, fall, get eaten by a rooster, land in an open palm and at last
bump the driver's cap. All other lines are normal subtitles. Nobody shouts and nobody gives a lesson.

- People, rooster and things: [`models/angkot/`](../../models/angkot/)
- The minibus and the street: [`worlds/angkot/`](../../worlds/angkot/)
- The engine: [`rigs/clay-angkot/`](../../rigs/clay-angkot/)

## The story in beats

| Second | What happens |
|---|---|
| 0.0 | "Kiri, Bang..." droops out of his mouth. The campus sign slides away behind him |
| 1.0 | a rooster takes "bang" out of the air, then "kiri", and swallows |
| 1.6 | he looks ahead as if nothing happened. "Fine... further on is fine" |
| 4 | the man across from him saw it all: "It didn't get there" |
| 6 | "I have an exam on Thursday." Now there is a date |
| 8 | an open palm: "Say it to me first" |
| 10 | the word lands in the palm. The man passes it on, and the minibus brakes |
| 13 | "Tomorrow I move one seat" |
| 14 to 20 | Tuesday one seat further, Wednesday two. The word sinks once: "Breathe first" |
| 20 | Thursday. The seats are empty |
| 22 | he says it in his normal voice. It flies past every seat to the driver. "Got it!" |
| 25 | the man was in the front all along: "There... it got there" |
| 27 | he and the rooster look at us: "Where you live, what do you say?" |

A goal with a date, a small part each day, and help when stuck are the plot. Nobody has to say them.

## The lines

| Who | Line | In English |
|---|---|---|
| Student | Kiri, Bang... | Stop here, please... |
| Student | Ya udah... depan aja. | Fine... further on is fine. |
| Man | Nggak nyampe, Mas. | It didn't get there. |
| Student | Kamis saya ujian, Pak. | I have an exam on Thursday. |
| Man | Sini, ke saya aja dulu. | Here, say it to me first. |
| Man | Besok saya geser satu. | Tomorrow I move one seat. |
| Man | Napas dulu. | Breathe first. |
| Driver | Siap, Mas! | Got it! |
| Man | Nah... nyampe. | There... it got there. |
| Man | Kalo di daerah kamu, bilangnya apa? | Where you live, what do you say? |

"Nyampe" means the voice arrived and he arrived. That joke only exists in Bahasa.

## Sound plan

- Three computer voices from a paid service. One cheerful koplo take at its own speed, no stretching.
- Story moments sit on the half beat of the music, moved by at most 0.12 s.
- On Thursday the music falls away. One breath, then the word.
- The rooster, the brake and the engine are made by code. No voices or music are in this repo.

## Build order as it really went

1. Facts, the plan, and a blind score of the opening.
2. A moving sketch, two rounds.
3. Voices and music, then the timing fitted to them.
4. Eight test pictures, a rough film, three rounds of fixes, the full render.
5. The first film was not good enough: hands, first voice and colours. A second film with those three repaired.

## What was right

1. **One rule for the words.** Because only one sentence is solid, a viewer knows what to follow.
2. **The rooster.** The laugh needs no sound and comes in the second second.
3. **One seat a day** shows progress without a chart or a number.
4. **One timetable** for picture, words and sound. A new first voice moved everything after it by one beat, in one place.
5. **Pictures were saved as they were drawn.** A stopped render went on where it was.

## What was wrong, and what was better

| Wrong | Better |
|---|---|
| I was not shown mood, look, hands, sketch or still, because I had said that I didn't need to interfere | the step always runs. Only the pick can be handed over |
| the film looked nothing like the looks I had saved | one finished still next to them, ticked by name, before the full render |
| the open palm did not look like a hand that offers | a ControlNet picture as guide, then every hand close up |
| the first line was slow and hard to hear | several takes inside the real mix. The quick, startled one won |
| no colour grading | the golden grade from the hiking film. It needs no new render |
| the shyness was assumed | start from something real, or call it a guess |
| one picture took 13.5 seconds | about 3, once the graphics card also cleaned the noise |

Still weak in the final film: the old man's skin is much paler on Tuesday and Wednesday than on Monday and Thursday. The cause is the fixed
lamp over the aisle: each seat he moves brings his head closer to it. No second
model reviewed it. Nobody checked whether a stranger understands the seat game without help.

## What is not known yet

- No viewer numbers.
- Whether people answer the last question with the words of their own town.
- Whether clay was the right look. My drawn films had done better before this one.
