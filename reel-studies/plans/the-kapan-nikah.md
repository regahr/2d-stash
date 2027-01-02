# Kapan nikah: the plan, and what became of it

A 32.4 second drawn comedy in Bahasa, for young people who go home for Lebaran. An aunt asks "when are you getting
married?". Her nephew says "when you can ride a scooter". She is scared of scooters, and she learns.

## The idea that holds it together

**One shake that changes owner.** It starts in the scooter, jumps into her, gets smaller every time the sandal moves
further, and at the end it is his.

The goal is on screen: pick me up at the station next Lebaran. The small step each time is his sandal, put a bit further.

- People and props: [`sprites/kapan-nikah/`](../../sprites/kapan-nikah/)
- Places: [`worlds/lebaran-street/`](../../worlds/lebaran-street/)

## The story in beats

| Second | What happens |
|---|---|
| 0.0 | nose to nose: she asks. She sits on a new scooter, still in its plastic |
| 0.9 | "later, when you can ride a scooter". He slaps the seat |
| 1.3 | she flies off it and hides behind him |
| 3.1 | the family laughs. He is safe |
| 3.6 | she holds up her little finger: promise? She means it |
| 5.8 | evening, alone. She tries, and her feet say no. He sees it from the door |
| 8.5 | morning. He drops his sandal a few steps ahead: only to there |
| 11.9 | it moves |
| 15.2 | he has to leave. She keeps the sandal. "Next Lebaran, pick me up at the station" |
| 18.7 | three days, three stops: the warung, the mosque, the market |
| 22.9 | a year later at the station. She came. She holds out the pink helmet |
| 25.4 | the ride home at dusk. She is proud, she raises the little finger |
| 28.4 | "so, when are you getting married?" |
| 29.75 | the music stops. He looks left and right: too fast to jump |
| 30.5 | the question to the viewer |

## The lines

| Second | Who | Line | In English |
|---|---|---|---|
| 0.0 | aunt | Kapan nikah? | When are you getting married? |
| 0.9 | nephew | Nanti, kalau Tante udah bisa naik motor. | Later, when you can ride a scooter, Auntie. |
| 4.5 | aunt | Janji, ya? | Promise? |
| 6.7 | aunt | Tante takut jatuh. | I am scared of falling. |
| 10.0 | nephew | Sampai sandal ini dulu, Tan. | Only as far as this sandal first. |
| 12.9 | aunt | Eh, jalan! Jalan! | It moves! It moves! |
| 15.7 | nephew | Lebaran depan, jemput aku di stasiun, ya. | Next Lebaran, pick me up at the station. |
| 24.2 | aunt | Ayo, naik! | Come on, get on! |
| 26.3 | aunt | Tante udah bisa, lho. | See, I can do it now. |
| 28.1 | aunt | Jadi, kapan nikah? | So, when are you getting married? |

The words on screen at the end: "Tante kamu nanya kapan apa?" (what does your aunt ask you "when" about?)

## Timing

- The story gave the second scene 1.9 seconds. His line takes about 2.3, with a slap, a jump and a laugh around it. It got
  0.8 seconds more, taken in small bits from later scenes. Count the syllables before you time a scene (about six a second).
- The one stop: the music ends dead at 29.75, as her last word ends. The sound set that time and the picture followed.
- 30 drawings a second. Only fast moves get one or two stretched pictures.
- Words come with the voice, grow a little, settle, and are gone 0.3 seconds after it.

## Look

- Drawn, flat colours, pink and turquoise, a yellow scooter. One grade for the whole film.
- Loud and calm scenes take turns. Only the last two are tense.
- No shaking of the whole picture at the slap. Nobody laughs at her after the second scene.
- She is left, he is right, and everything travels to the right.

## Sound plan

- **Voices:** computer voices from a paid service, picked by ear as whole mixes. Every spoken line goes through
  [`rigs/clear-voice/`](../../rigs/clear-voice/) and is set to the same level.
- **Music:** one take from a paid AI music tool. Only its high soft part plays under the evening scene. It stops dead on
  the key word.
- **Engine:** idle and roll from one made recording. It goes on alone after the stop.
- **Effects:** the small ones are made in code and are in my [sound-stash](https://github.com/regahr/sound-stash) as the
  `r10_` files. The rest were already in the stash.
- **Under a line** the music, small sounds and engine step back. Hits do not.

No sounds, music or voices are in this repo.

## Build order

1. The story, as a few pitches, then rewritten and scored again and again.
2. Mood and colours, picked from real pictures. Drawn won against clay.
3. Looks, then a movement plan second by second, with who shakes and how much.
4. Still frames, then every hand close up.
5. A rough moving sketch with a stand-in voice.
6. The real picture, drawn by code.
7. Voices and music, picked by ear.
8. The full film and its cover: [`rigs/film-cover/`](../../rigs/film-cover/).

## What was right

1. **The scooter is in the first picture,** so the joke has its thing from the start.
2. **The plastic on the scooter** shows she never rode it.
3. **The sandal makes progress visible.** No words are needed for three days of practice.
4. **Arms and hands checked against a 3D body** before the sketch.
5. **One exact stop time** shared by sound and picture.

## What was wrong, and what was better

| Wrong | Better |
|---|---|
| her turn came late, and three Lebarans were shown before it | one picture, and her turn at about 3 seconds |
| arms with the elbow held up and the thumb down | natural arms, checked against the 3D body |
| a scene too short for its line | time the line first, then cut the scene |
| a sketch with lines that ran about 0.4 seconds long in the stand-in voice | watch for it when picking the real takes |
| voice choices mixed across people on one page | one list of choices per person |

Known flaws in the posted film: a double hand in the hug, and the scooter sits too far left at the station. One jump from
seated to flying happens in a single picture.

The story scores moved between 7 and 8 out of 10 whatever I changed. I stopped chasing 10.

## How it did

Day one.

| | Instagram | Facebook |
|---|---|---|
| Views | 54,770 (36,626 people) | 505 at 4 hours, 62,789 at 24 hours |
| Likes | 442 | 614 |
| Comments | 3 | 0 |
| Saves | 24 | |
| Shares | 3 | 1 |
| Watched on average | 21.9 of 32.4 seconds | |
| Skip rate | 25.3 percent | |

Followers: 26, no change seen.

## What I take from it

1. **Wait a day before judging Facebook.**
2. **People stay, but hardly share.** Next I test an ending worth sending to one person. This is a guess, not proven.
3. **Show who is who in the first seconds.** One viewer first thought the aunt was marrying him.
4. **Give voice choices as one list per person.**
