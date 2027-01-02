---
name: rega-reels
description: Rega's own playbook for making short promo films (Instagram Reels, TikTok, vertical video) with code: story, look, motion, music, the build flow and the review loop, written from what went right and wrong on a real run. Use before planning, scripting, storyboarding, animating or rendering any Reel or short video for Rega, and before each review round on one.
---

# rega-reels

Rega asked for this skill after the first Reels run. It holds the rules that came out of that run.
Read it all before the first frame.

## 0. Our own stash: start here, and add back to it

This repo (https://github.com/regahr/2d-stash) is the stash of 2D assets and best practices. Before drawing anything
new, look in `sprites/` and `looks/` and reuse a sprite (its joints are named groups) before drawing a new one. After a
film is approved, add its good sprites and looks back here. Never add music, fonts, third-party code or anything
private.

## Learn as you go, not at the end

Add a lesson the moment Rega corrects something, or the moment a Gemini note works. Do not wait for the end of a run.
A lessons list covers the whole run, every session. Every new film starts by reading this playbook.

## Working with Gemini

Claude sees only still frames and cannot hear; Gemini Helium watches and listens. Every round: ask Gemini for
direction or a review, show Rega the conversation log first, then build. Sound effects are made in code with Helium as
the ear: it writes the recipe, Claude synthesises, Helium listens and judges, repeat.

When the connector is out, Rega carries the review by hand in the Gemini app:
- Post the film with plain notes first. Wait until it shows (a big upload lands late). Then post the prompt alone in
  its own message, no intro, no code block, so it can be copied in one go.
- The prompt, every round: for each note of the last round, fixed, partly or not, with the time; then what still feels
  off as time, what a viewer sees, why it feels wrong, the exact change; then must-fix or polish for each; end with
  the three changes that matter most, or "ready to post".
- Take every note, no filtering. If one cannot be followed, say which and why.
- Except cuts: when the reviewer says to cut a joke, a beat or a character, keep it and fix the reason it gave. Only the
  owner cuts. A "weak" joke is often one the viewer could not see.
- Stop when only polish is left. One film went from about ten notes to ready in three rounds.
- Before each round, keep a copy of the film and the code; save each review in the run.
- A pasted answer can lose its tables. When an answer refers to a table that is not there, ask for a screenshot.

## 0.2 The way we build now: pure code in Blender (overrides older tool rules below)

- **Picture: code only, in Blender Cycles**. No Tripo, no Higgsfield, no AI video, no
  bought or downloaded models. Not a browser 3D
  page: its flat light and bent full bodies are what Rega rejected.
- **Music and dub: ElevenLabs.** It spends credits: say the cost and what is left, wait for his yes, then make takes. He
  picks by ear.
- Rega's own pictures still lead the look (room, light, mood, how a thing is held). They give no measurements.

How (method learnt from
github.com/Zambrini/squirrel-view-opus-5-6, MIT):

1. **Choose shots that need little.** See through the person's eyes; hands and things close up. A whole body or a face
   is the most expensive thing to make and the first to look fake.
2. **Body parts from bones**: joints in metres -> round cones blended into one skin -> mesh; nails apart.
   Check plain grey shapes from three sides before any light.
3. **Acting is a timetable first**: every touch, pause and look as numbers, and what is touched moves
   exactly with the finger. Check for sudden jumps in numbers before rendering. Share a bend over all joints; keep the
   nail end stiff.
4. **Light and lens**: one warm and one cold source, real blur behind, dark room.
5. **One still first**, then a few moments of the move, then the full shot. Show Rega the still.
6. Render in the background, one Blender at a time, with finished frames skipped so it can resume.

## 1. The flow, in this order (Rega's own)

Rega: "turns out directly brainstorming inside threejs is bad". The order:

1. **design-dna**: pull the brand look into one DNA JSON from the brand's real files (logo, cover, posts). Measure
   colours with its script, never by eye. Add a `reel_extension` block: ground colours, light, where the accent may
   appear, type on screen, texture, how much depth.
2. **Story on paper**: shot list with a "stranger test" line per shot (section 2). No building before it.
3. **gsap-timeline + gsap-core**: one paused timeline per film, `tl.seek(t)` for the render, real time for live play.
4. **motion-design**: timing, easing, overlap, arcs, staging. Pose to pose.
5. **2D first** (Rega: "2d first, as long as it beautiful"). The 2D is a finished film, not a
   draft.
6. **three.js only for depth**, after the 2D is approved. Never brainstorm inside three.js.
7. **genjutsu `paint`** for the final look audit.

Before step 1:
- Understand first: ask Gemini for direction, study references, ask Rega what only Rega knows. A build that rests on
  a guess costs a review round.
- Plan sketch, script, music and sound on paper before any code. Show a light preview of one beat before the full film.
- Be original. Words, diagrams and numbers alone are the baseline Rega rejects.

Load the skills by name: `design-dna`, `gsap-core`, `gsap-timeline`, `gsap-performance`, `gsap-plugins`,
`motion-design`, `threejs-*`, `paint`. GSAP's plugins need its `utils/` folder next to them in a local copy.

## 2. Story: every action must read for a stranger

The worst failure of the run: a story built on symbols that only make sense if you read the plan (stones = days, a bird =
the tutor, a torn strand = "cut it in half", day and night flicker = time passing). On screen they read as random.

- Each shot has one sentence a stranger could say back. If you can't write it, the shot is wrong.
- Every effect has a visible cause. Fire comes from a method people know (bow drill: spin, smoke, ember, dry grass,
  blow, flame). Nothing appears from nowhere, nothing flies, nothing falls from something.
- Progress shown as something a person makes and anyone can count (one scratched mark per day).
- A helper is a person who shows the trick with their hands, not an animal or a sign.
- Time passes as one real time-lapse of the same place (this replaces "locked cuts"): camera locked, one eased light
  curve (day, dusk, night) drives sky, rim light, floor and figures, the moon rises on an arc, the person jumps
  between spots. Never flicker. The last light state equals the next shot's first frame.
- Things that grow (beard, marks) grow on one continuous line, a few at a time, never doubling at once.
- The story carries the product's meaning: learning something hard, among distractions, goes better with someone who
  checks your progress and helps. The last line names it before the logo ("Keep trying. You're never alone.").
  Read the brand's DNA page before the story and name it in every brief. Test: cover the last card; if it could be any
  brand's film, rewrite it.
- What worked and Rega kept: a match cut from one face to another ("face transition to modern is ok lah").
- End where the story peaks. Rega cut the last scene and ended on the fire turning into the call to action.

## 3. Camera and motion

- One continuous camera by default: no cuts, no fade to black. Each beat leaves in the direction the next one
  arrives from. Many sliced camera changes felt choppy.
- Calm. Few moves, each with a reason. Rega flagged "why the camera movement is awkward" and "the motion so fast".
  A fast, flashy camera prompt does not overrule calm when little happens on screen.
- One light per shot. Light changes inside a shot only when a visible thing causes it (the fire growing).
- Every move is time-based (seconds, normalised 0 to 1), never frame steps. Turns blend with quaternions in 3D.
  Big moves and small hand-held drift sit on separate layers. Moves start fast and settle long.
  (Rega's camera rules.)
- The last moment holds dead still. Nothing returns fast at the end.
- But nothing sits frozen right before a reveal: the glowing dot swells a little before it opens into the logo.
- Length: Instagram rewards watching to the end, not short films. Let the story set it (about 32 s worked). Trim
  empty walking and dead air, never story beats.
- When a trim sits on both sides of one cut, cut the music once there, so later cuts stay on their notes.
- A fix to a transition keeps the moving object on screen in every frame. Fading it out and growing the next thing
  from nothing reads as a cut.
- After the hook, the lower half never sits empty for more than about 1 s: the next picture starts to draw while the
  viewer still reads.
- A pointer fades out right after its click and never crosses the key word.

## 4. People: the hardest part

Rega's reviews on drawn people:

- No arm enters from the frame edge without a shoulder and body behind it. Frame close-ups wide enough to show
  whose hand it is.
- Walk with real steps (contact, down, passing, up; planted feet; opposite arm swing) or cut instead. Never slide.
- Limited animation: strong held poses, only the acting limb moves, the rest breathes a little.
- Hands hold things the way real hands do: a real pencil grip, cupped palms under a nest, fingers that don't cross
  like sticks.
- Objects rest on surfaces. A notebook lies on the desk, a phone placed face down is face down.
- Faces not stiffly frontal with closed eyes. Turn the head a little and let the eyes look at what the hands hold.
- **Ceiling:** people drawn by code from scratch hit a quality ceiling, and patching one flaw shows the next. Before
  building people, choose a method that can reach the bar: shadow play (silhouettes against fire, moon, lamp:
  actions read by outline), people drawn by a real artist (a library with a free licence), or real motion capture in
  3D. Simple figures (a smooth clay mannequin with no face) passed in a studio film. Detailed people by code did not.
- Before any 3D hand action, draw in rough 2D how a real person holds the thing, from the film's camera, and get an OK.
  "The hand touches it" is not a check. Real fingers, the held thing fixed to the hand, its screen where the person
  needs it. Look at each hold close up.
- Save good sprites with their joint pivots as named groups, so the next film reuses them.
- Phone scale: small idle motion vanishes on a phone. Breathing, nods and shoulder rises need about twice what looks
  fine at full size. Judge on a thumbnail.
- Emotion shows in the body before the cut: giving up is a head drop and shoulder sag over about 0.4 s.
- A held object never stands on its own when let go: a hand stays on it, or it is laid down.

## 5. Look

- The brand look comes from the DNA. The accent colour (lime on the Halve run) lives only on the logo and one word of
  the line. Fire stays warm, never the accent.
- Fine static grain and a soft vignette tie dark scenes to the end card.
- End card: brand ground, the exact brand logo from its own file, then the words. Headline at least 96 px, second
  line at least 48 px, inside the Reel safe box (x 65 to 1015, y 270 to 1152 on 1080x1920).
- The logo is never cropped: an animated reveal ends exactly on the real circle. Look at a crop of it before posting.
- During a camera pan, side panels keep at least 64 px from the frame edge; a panel touching the edge reads as a
  layout error.
- Hold about 3 s after the logo lands, so a stranger reads both lines and the logo on a phone.

## 6. Music and sound

- The picture team and the sound team are separate. Hand a locked picture to sound with its length and cut points.
  Temp music under a cut is only for timing.
- This replaces the old "real tracks only" rule: machine-made music is fine when Gemini is the ear and the sound team
  owns it. Cut on clear notes of the track.

## 7. Review loop

- Before posting, look like a stranger: a contact sheet of the whole film, plus every frame around each human action,
  each cut and each transition. Check each shot's stranger line.
- Post the film with: what changed, in plain words; what is still weak, honestly. No metrics.
- When Rega sends a recording or a screenshot, look at it first and name exactly what is wrong in the picture before
  fixing.
- A revision changes only what Rega points at and keeps the rest. Say so if asked about effort.
- If the same kind of flaw comes back twice, stop patching and offer a different method (section 4, Ceiling).
- Check every transition from the rendered film at 10 frames a second, cropped to the gap or seam, and look at each
  at full size. A watching model can miss small leftovers for several rounds.
- Stay calm and short. Rega's taste is the bar: "elegant yet beautiful".

## 8. What went right

- A one-page look board (swatches, type, mood frames, plotted motion curves, and each past concern beside what
  replaces it) made the direction clear before the build.
- A simple studio film with one physical action (a person lifts a stone, it splits into the logo) was approved first
  time in 2D.
- Storyboard-level stranger lines caught weak shots before any rendering.
- Posters with Google Flow: Flow paints only the picture (no words, no logo, empty top third), a script lays the
  exact headline and the real logo on top. Attach Reel stills as style references, never the logo. Rega sends 2
  versions per poster; finish both, show them side by side with one pick and why.
- A carousel is never stills chopped from the Reel: Rega found that "a bit meaningless". Plan it with Gemini (post
  the Reel, then one prompt asking for the idea, the words per slide and one Flow prompt per new picture), let Flow
  paint, then the script adds the words and the real logo. Reel stills only where the plan calls for one.
  Say in the first line what the post is about (the product and its user). Gemini took the Reel's example topic
  for the subject and planned a lesson on it.
  Roles (my note to myself: "be more directive", "you're the
  CEO or marketing manager, gemini the art directive, don't let art director steer the wheel"): I decide the story,
  slides, words and the subject of every picture; Gemini only advises on the look that hooks (camera, light, one
  scroll-stopping detail). I write the final Flow prompts myself. Left to plan alone, Gemini's Flow prompts went
  abstract (stones, discs, beads, glass) and had no people.
  No app-screenshot slides in a story carousel either ("i hate
  slides 3 and 4"): every slide is a painted picture of the same person; the product shows in the words.

## 9. Voice and hook

- When a Reel has a dubbed line, the spoken line with its subtitle is the hook. No separate hook text on screen.
- Cover (thumbnail) words: write 5 tries in the owner's voice, show them with one pick. Never promise a result the
  product cannot.
- Voices: the owner writes the spoken lines; give them the lines first, then make takes. Text-to-speech mood tags
  may do nothing; check by comparing outputs. Render each line in every candidate voice and let the owner pick by ear.
- The bar for drawn-by-code films: one warm light, the rest in shadow; anticipation before a move and follow-through
  after; a sound on every move. No round-head cartoon people. Avoid faces up close: show the back of the head, a
  torso, a hand.
- Sketches given to an image model are drawn at true scale: it copies the proportions as drawn. Project real sizes
  through a simple camera instead of placing boxes by eye.
- A closer shot of the same place moves the camera, never the furniture. Draw it from the same room model.
- When an image model puts things in the wrong place, make a fresh picture from a true-scale sketch of that exact view; edits are for size and detail fixes only.
- An image model copies empty space too: frame the sketch as the final shot, or plan to push in by code.
- Separate generated paintings cannot carry one continuous camera; for a gliding camera build one scene once and use paintings only as look references.

## 0.3 Test the joke as a rough moving sketch first

Reel 5 (2026-12-24) took five Blender boards that Rega called "still weird, still not funny, still
maksakeun". A rough 2D drawing that moves got "yep smile, much better than looking at ugly 3D"
.

- Before any 3D or still board: a rough 2D puppet drawn by code, playing at film speed with the words on screen. Still
  pictures cannot show if a joke works. It renders in seconds, so a note costs minutes.
- One joke, nothing else. Each round of notes had added a lesson, an app screen and a second scene, and the joke drowned.
  When Rega says it is forced, cut; do not patch.
- Halve comes only as the logo and one line at the end. An ending about practising English sold a rival app.
- No zoom to land a gag: people must see the whole scene to know he is faking.
- Smooth moves: eased keys, hair that lags, no hopping lines. Only the freeze is sudden.
- A comic line that depends on how it is said: ask Rega for a voice note first and use his real voice, untouched. Four
  computer takes of "...sinyal, Bu." failed; his own note worked at once, and the converted copy "seems robot altered so
  bad".
- Hands: a right hand with the palm to us has its thumb toward his face. Check that before any shape detail; both Gemini
  and I missed it.
- Ask "did you smile, and at which second did it lose you?", not "is the board OK?".


## Lessons from reference Reels

Every reference Reel is a lesson for all next Reels, not only the current one. Watch it, write the lesson here, apply it.
- Hook types: anticipation (we see a disaster coming and wait for it), visual (read in one glance), stitch (a screen filming the thing, then the real thing). Anticipation works best.
- Open loops: after the hook, a line that teases what's next before each new part.
- Sound: a rising sound into a moment, a hit when it lands, keep it moving. Silence only as a planned beat.
- Story loop: care, curious, surprise, curious again.
- Story arc for a feed: start mid-story, no setup. A big moment within 5-10 s. Then small peaks one after another until the end.
- Our own data: a dark, small, still first frame lost half the viewers in about 2 s. Open on a big, bright face already doing something.
- Do not post the same story twice within a day.

## 11. Story notes from Gemini on "Catch me" (2026-12-24)

Taken into the first moving sketch; not yet proven on viewers.

- A bad day must look like a flop, never like danger. A swimmer under water with wide eyes reads as drowning.
- The helper stays in every beat. The moment the funny one leaves the picture is where people swipe.
- If a brave character is scared later, plant one tiny flinch early, or it looks like a mistake.
- Sweet needs salt: a strict, slightly annoyed child is funnier than a caring one.
- What turns into the logo must be what they earned (the day stars), not the thing they leave behind (the float).
- The end card shows the name in letters, not only the mark, so a stranger can search it.
- A child and water: lifeguard, lane rope, other swimmers, an adult who can stand, no jump close to the wall.
- Every end card has a call to action and the house slogan type: Geist 620, 104 px on 1080x1920, letter-spacing -3.6, two
  lines ("Hard goals," / "cut into days."), then the call to action in Geist 560 grey, then the logo with its name. Copy
  it from the last film, never set it again by eye.

## 12. Sound mix notes from "Catch me" (2026-12-24)

- Music and effects blend when they share a little room, but the same echo on everything buries the jokes. Keep small
  joke sounds (a tap, a click) dry, and put most of the echo on water and distant sounds.
- Don't cut the music for a joke and don't let it run flat: dip it 6 to 8 dB for the beat, and return on the payoff.
- Real human gasps, sighs and laughs carry a drawn film. Trim each laugh so it ends before the next joke sound.
- One splash is the biggest: the climax. Make the earlier ones smaller and less boomy.
- A silent, tender moment needs a faint warm bed. Real silence sounds like a mistake.
- Gemini can hear a mix. Give it the list of sounds with times, ask for a table (time, sound, dB, seconds, how sure), and
  make it prove it listened by naming where the music stops. It samples about 4 frames a second, so check every timing
  note on real frames before moving a sound: here about half were already right.

## 13. Sound-off checks from Gemini on the dino film (2026-12-25)

Applied in the second rough film; not yet proven on viewers.

- Give a person's line its own look (a speech bubble with a tail to the head). The same caption style as the other
  characters makes viewers credit the wrong speaker when the speaker's back is turned.
- A phone call needs a visible ring: the phone comes up into view, lit, with small buzz marks, before it goes to the ear.
- A voice from off screen: heads turn towards it, the words grow as we get nearer, and the speaker is still saying it
  when they appear.
- Things people hold stay clear of the joke: a flag is lowered when a face, a badge or an egg is behind it.
- Friends react to each other. After each joke, trade a short look; when the sky changes, look up.
- An exit reads when the camera stays and the people leave the picture. A camera that leaves with them looks parked.
- Check the camera's whole path for leaves and props before drawing the film.

## LinkedIn is its own thing

Instagram and Facebook Reels are not made for LinkedIn. A LinkedIn hook makes people think, then think harder, then
leaves them amazed. Plain updates, product ads and corny jokes don't belong there. LinkedIn never gets the same Reel as
Instagram and Facebook, not even a wide recut: it gets its own film and its own post.

### From "The squire"
- Music: ask the client for the style word first ("hardbeat", "phonk", "calm Renaissance glory"). Never name a style from measurements. A long, strict music request came back soft and wrong; short and plain worked better.
- Music: a piece the client said no to never comes back in another place of the film.
- Glory in a calm film is calm: lute, soft choir, old strings, a warm major key. Horns and big drums read as an arena.
- The music never stops for a spoken word. It steps back a little and runs on.
- No human breath, sigh or gasp as a sound effect. It kills the mood.
- A big moment needs a build: slow time, short memories that say why it matters, one breath of silence, a small crack first, then all of it. Without it the win comes out of nowhere.
- Let one thing carry the changes between scenes: the evening sun became the moon, the red sun, then the light in his eye.
- A tear is one fast rip, never a row of small cuts.
- A king sounds like a king: give the one big word its own deep voice and a large hall.
- Run the free price check before telling the client a price. The listed price was higher than the real charge.

Update: LinkedIn is now for technical posts only. Reels stay on Instagram and Facebook.

## Story check before the direction sheet

After the mood, colours and style are picked, write the story with [`rega-viral-story`](story-skills/rega-viral-story/SKILL.md).
It checks the opening, then every moment after it, then if the ending pays what the opening promised. Rega picks the story.
The direction sheet comes after and never changes it. Not proven on viewers yet: note after each Reel if it helped.

## Direction sheet before the sketch

Same idea, same AI: a directed film beats a described one. After the mood, colours and style are picked, write a
direction sheet with seven points (look and colours; the one moment and when it hits; wind-up, release, settle; fast-move
frames; where the eye goes and the empty space; the loop; what to avoid), get the OK, then sketch.

The sheet directs how the film moves, not the story. It never changes story, lines, length or ending. Per action it says
what gathers, the held breath, the burst, what follows late, and the calm back to rest. Test it by animating one moment
twice, described against directed, side by side.

What worked in the first test: tell the animator only what a person feels, second by second, and leave the face free. Give
the things (light, objects, words, the fast drop) the full sheet with numbers.

## 14. Sound and flow lessons from the dino film (2026-12-25)

- **Music flows in one piece.** Never build the bed from short parts cut to the picture: eight pieces sounded broken. Take one
  unbroken stretch, shift its start so its own closing hit lands on the planned stop, and shape it only with slow volume swells
  and soft dips. One planned silence is enough.
- **Never squeeze one scene's time.** Speeding the acting up in one part and slowing it in another makes that scene feel cut
  from another film. Every scene plays at the same natural speed; if it is too long, remove an action or give the film more time.
- **Animal characters: real voices with a funny growl.** The path was plain real voices (rejected), robot mumble (liked more),
  then the winner: a real character voice told to growl, one growl before each line, a little under the words, each animal
  at its own pitch. Use the free mumble only as the stand-in while timing. Check with a
  speech reader that a sound effect does not turn a word into another one ("on file" was heard as "on fire").
- **Words on a clay film look like clay:** a round, chunky font with a dark outline, not the clean brand font and a shadow.
- **A character that did something gets to speak.** The long-neck eats the CV, swallows, says his line, and then the sign pops
  up as the last laugh.
- **A paid render script is tested with a few stills first,** from every part of the film, next to the rough pictures. It showed
  wrong tree colours and missing objects before the whole film was paid for.
- **End card on a joke film ends with a joke, not the slogan.** The joke takes the slogan's place; the call to action and the logo stay. A callback to an earlier gag beat the shortest line.

## 15. What the biggest plan taught us (the dino film, 2026-12-25)

- **Start from the rig.** A 3D clay film starts at `rigs/clay-film/`, characters at `models/hr-park/`, the place at `worlds/hr-park/`.
- **One timetable.** Times, poses, camera, words and sound cues live in one file, and everything reads it.
- **Leave out what we can't do well.** Nobody walks: they ride, and the picture ends at their hips.
- **One joke as verses, then turned around.** Put the ending in the first picture, tiny, and let it grow.
- **A stranger's sentence for each moment,** and a new reason to stay before each point where people leave.
- **A table of what could look fake,** each with a way around it and the cheapest early test.
- **Code checks before eyes:** is it in view, does it pass through something, does the hand reach, does it jump.
- **Hands:** put the hand on the thing first, then let the arm reach for the hand.
- **Look at the big stretches close up, at full size.** A neck that stretches too far folds open at the back, and small pictures hide it.
- **A paid render has a hard cap** that is checked before each step, and six test pictures before the film.
- **Export the models when the film is done.** Code is not a model: make GLB files, open them again, bend a joint, look.

## Looks by name (check)

Before any Blender film is built, its brief names every look with the real word, and says in plain words what each one
changes on screen (dust in the air hides the far cliffs; soft shadows put the cars on the ground). "Make it realistic",
"cinematic" or "pretty" alone fails the check. From [ali's race Reel](https://www.instagram.com/reel/DhVKMwOzeMP/). First
test: a hiking game in the Halve look, with the word list explained before anything starts.

Two lists to pick from: [ali's race](https://www.instagram.com/reel/DhVKMwOzeMP/) for desert scenes, and
[the valley](https://www.instagram.com/reel/DhYAcN0BPSK/) for nature scenes like ours (reel-studies study 17). Kept moves
from the valley: open on the finished picture before the flat one, and a small 1/10 counter.

Third list: [the miniature train station](https://www.instagram.com/reel/DhX2wiPxMat/) for clay and toy scenes (reel-studies
study 18). Moves kept: before/after split opening, a hand-drawn circle and arrow on each change, the tabletop blur.

How to choose between the three lists, and where they clash: reel-studies/choosing-looks.md.

## 17. Lessons from the hiking film (2026-12-26)

From an outside review, each note compared with our own pictures.

- **A failed try must look like hard work.** Push, slow down, shake, almost there, stop, then fall back with weight and a
  sound. A quick fall-back read as a glitch, not as a joke.
- **Build the world past the edge of the picture.** Check the camera's whole path for places where a mountain, a trail, a tree
  trunk or the ground just stops. Slopes run down out of sight, with mist and a dark ridge behind.
- **What passes the camera slides past.** A blurred edge crosses from one side to the other, with the old scene ahead of it
  and the new one behind. A rock that fills the whole picture, even for a blink, reads as a broken render.
- **A trip starts at the foot.** The toe sticks first, the body is thrown over it, and the hat lifts from its front edge and
  tumbles. What he lands on gives a little.
- **A slide stays on top of the ground:** a dark shadow under the body, mud thrown behind, nothing sinks into the slope.
- **Weather and light fade.** Rain that stops in under half a second reads as a switch.
- **Small things settle.** A hat bounces, rocks and lies flat, never on its edge. Every touch gets its own small sound.
- **The last card stands complete for 3 seconds and nothing else moves.** We had this rule in part 5 and still missed it: put
  it in the timetable as a check. Drinking or waving happens before the card.
- **Keep doing:** music off and one long look at us after the big fall; one small sign that starts open and comes back ticked.
- **Cover words go through `rega-viral` first**: check each one for delay, confusion, somebody
  else's problem and no interest, and let the words say the opposite of the picture. Then show 5 with one pick.
- **A cover is one package: picture and line are chosen together**.
  Go through the whole film for moments where the line and the picture say opposite things. Never offer them apart.
- **Captions come from the three story skills:** one by `rega-viral`, one by `rega-story`, one by
  `rega-viral-story`. The voice rules stay on top.
- **AI label on Instagram and on Facebook**: a Reel with an AI voice gets it on both. Read
  both back after scheduling. Drawn pictures alone don't need it.
- **How to read a review like this:** put every note next to the real pictures first. Three notes were wrong (one named a sign
  that was a grey stone), but a wrong note can still show what confuses a viewer.

## 18. What "Tanya senior" and "Freeze" have in common (2026-12-27)

Two films are few, so treat these as good bets, not proof. I picked all five.

- **Start from a sentence people have already heard,** in a Reel that already won. Retell it our way. "Mau nanya, Kak" did
  this with a "masa gini aja ga bisa" Reel, and it's the only film of ours that people sent around.
- **One small embarrassing moment.** A clear, worried face in the first second, and words that name the moment. The weak films
  opened on a phone, a logo, people's backs or a figure without a face.
- **Be kind to the person in trouble.** Before building, ask: who would I send this to, and what would it say about them?
  "This is us" gets sent. "You lie on your CV" gets a laugh and stays there.
- **Open like Freeze, end like Mau nanya, Kak.** Somebody talks right away, help comes early, the end is warm. Keep it near
  Freeze's 26 seconds: it held people best.
- **Keep my ear and voice.** I cut what feels forced, write the punchline and speak the line that sounds wrong.
- **Still unsolved:** people enjoy the film and leave. Halve inside the story did not bring followers.

## 19. Lessons from the ice tea film (2026-12-27)

No viewer numbers yet: they come after it is live.

- **No American joke in Bahasa words**. Pick one
  real thing people here say or do, not pieces of several ideas.
- **Say it the easy way.** I took the plain wording from the review over my own line. Put every line through the review's naturalness list before the picture is final.
- **A thought floating over a head is only for the viewer**. Nobody in the film looks at it or reacts to it.
- **Follow all the written notes, copy nothing extra**. A note left out on purpose is named, with the reason, before I ask.
- **Let the review hear the first voices.** Our first Gemini prompt told it to skip the voices, so the voices were made, fitted and
  then partly made again. Ask it for acting directions per line before spending credits.
- **Quote the price of the exact text, directions included.** The acting directions are charged too: told 920, paid about 1,414.
- **Voices by ear, one page:** old next to new, one press to hear the talk with the music. I could pick every time without a question.
- **New voices make a film longer.** Natural pace plus laugh pauses took this one from 41 to 47 seconds. Plan the length after the voices.
- **Free sound search has a small daily limit** (about 10 new searches on 2026-12-27). Search for the real sounds early, not on the last day.

## 20. Lessons from the angkot film (2026-12-29)

No viewer numbers yet: they come after it is live. I had this film made twice.

- **"You choose" hands over the pick, never the step.** The builder read "I don't need to interfere" as leave to skip the moments where I see mood, look, hands, sketch and still. The film came out far from my saved looks and was finished a second time.
- **Put one finished still next to the saved looks before the full render.** Tick each look by name, colour grading too. Our looks were in the plan and got lost on the way to the build, and nobody compared.
- **The joke is a choice at the start.** A film without one is tested on whether the feeling lands, not on whether somebody smiled.
- **Hands before the film.** Draw a ControlNet guide from our own pose, compare, then look at every hand close up. The open palm was wrong in the finished film, so all three days had to be rendered again.
- **The first line is tested inside the real mix.** The softest take was picked by its numbers. It was too slow and hard to hear. Cut a few takes, put each into the mix, and let speech-to-text read the first seconds. The startled, quick take was the clearest.
- **Colour grading is a step of its own after the render.** It costs no new render, so there is never a reason to leave it out.
- **Put the same person from every scene side by side.** The old man's skin is brown on two days and almost pink on the other two, because of the light. It was seen only in the finished film, and I took the film as it was.
- **Mark an invented situation as invented.** Nothing in our files proved that people are shy to call out their stop. Start from a real Reel or sentence with a link, or say that it is a guess.
- **Say what is weak in the same message as the film.** The first version went out without a word about the skipped steps.
- **A render on rented machines stops when the window that started it closes.** Pictures already drawn are safe. Write the command that goes on into the handoff before starting. After that, going on took one command.
- **Let the graphics card also clean the noise.** In Blender: `cycles.denoising_use_gpu = True`. One picture took about 3 seconds in place of 13.5.

## 21. 3D films: the whole world first, then the film (2026-12-29)

It comes after story, look and plan are picked, and before poses, moving sketch, animation and render. A drawn 2D film skips it.

1. **List everything** the plan needs: people, animals, things, the place, the street or sky behind it, light for each time of day.
   Look in the saved library first. Mark each one: reuse, change, new.
2. **Make each one whole, not only the side this film shows.** People with feet, back of the head, every mouth, hand and shirt. Animals
   with a body. The place closed on all sides, with what lies outside its windows.
3. **Each one is its own GLB,** with named parts that turn at the joints, real sizes in metres, and the origin where it stands or hangs.
   The place is a set of such files plus one plan of where they stand.
4. **The look is saved too.** A GLB drops the clay dents and noise of Blender's own materials: bake them into pictures inside the GLB, or save a
   `.blend` next to it. Flat colours alone do not count as done.
5. **Proof 1, one sheet:** each file opened again from its own GLB, front, side and back.
6. **Proof 2, a different scene:** the same files in a small picture that is not in this film (another camera, another place to stand,
   another time of day). If something is missing or looks open, it is not done.
7. **My OK on both pictures.** Then the files go into the library, and only after that poses, sketch and film begin.
8. **The film loads these files.** No shape is made inside the film's own code. Something new found on the way is added to the library
   first, then loaded.

**Why:** in "Kiri, Bang" the files were made after the film. The people had no shoes, the rooster no body, the colours were flat and each person had one mouth.

## Block people: real Minecraft shapes (2027-01-01)
For every block film:
- Look at real Minecraft characters online before drawing any person, and put a picture of one next to ours before the world step.
- One man is six plain boxes. In pixels, wide x high x deep: head 8x8x8, body 8x12x4, each arm 4x12x4, each leg 4x12x4. So the whole man is 32 high: only four heads tall, and 16 wide with his arms. Short and stocky, not tall. No neck, no feet.
- No hands: no palm, no fingers, no thumb. The arm is one box and simply ends. No elbow and no knee either: an arm or leg turns only at the shoulder or hip.
- A thing he holds sits at the end of the arm box. Asking for money = one straight arm held out. Show it with the whole arm, head and body, never with fingers.
- The arm check then only looks at where the arm points and what it crosses. Skip finger and palm work: it is lost effort here.
- Own skins and colours, never a game's textures.
Sources: https://mcreator.net/wiki/entity-model-sizes , https://www.katsbits.com/codex/minecraft-blender (elbows and knees only exist when extra bones are added), https://docs.labymod.net/pages/cosmetics/positioning . The total of 32 is the sum of the parts.

## The send rule for Bahasa films (2026-12-31)

It works at the **idea step**, before the story and before anything is drawn.

- **"Who do I send this to, and what do I write with it?"** One kind of person and the real words ("lu banget ini"). No clear answer,
  no film. "Everybody" is no answer.
- **One joke, about 15 seconds.** For Bahasa films this goes before the other length rules here.
- Why: people stayed for "Kiri, Bang", and then almost nobody liked it or sent it on. This is a bet, not proof: check it against the
  next Bahasa film.

## Films without a joke: what broke out and what flopped (2026-12-31)

From eleven films of one account (study 20 in the stash, `reel-studies/studies/20-round-head-motivation.md`). Hints, not proof.

**Do**
- One person the viewer loves, one small thing that hurts, in the first ten seconds. A chat that could be on your own phone is a strong first picture.
- A climb you can count (day 1, 45, 200), then a real win. The end answers the opening with the same words or the same thing.
- **Two silences, two hits.** Take the music almost away just before the turn, then let it hit on the exact frame of the break. Take it away
  once more before the last warm moment, leave one real sound (a knock), and bring it back when the light changes.
- End on one easy thing to do for that person ("Call your mom today").

**Do not repeat**
- An idea without a person. A first five seconds without the reason. Tiny words.
- "Tag somebody who...". Blood in the first second. A fight we know nothing about.
- A sad end without a win. The same subject again days after a hit. The same film posted twice. A trailer without its end.

### Reference for jokes: a tiny problem sung as a huge tragedy

Four films of pixle.mandem, picked as references for jokes; the favourite is the sneeze (instagram.com/reel/DhQo9NUAa5a). Study 21
(`reel-studies/studies/21-tiny-problem-huge-song.md`) says how the joke is built: one small thing everybody knows, dead serious, growing each
round, and a flat ending. A reference, not a rule: the send rule and the 15 seconds for Bahasa films stay.
