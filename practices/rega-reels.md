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
- Stop when only polish is left. One film went from about ten notes to ready in three rounds.
- Before each round, keep a copy of the film and the code; save each review in the run.
- A pasted answer can lose its tables. When an answer refers to a table that is not there, ask for a screenshot.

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

## 9. Story notes from Gemini on "Catch me" (2026-12-24)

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

## 10. Sound mix notes from "Catch me" (2026-12-24)

- Music and effects blend when they share a little room, but the same echo on everything buries the jokes. Keep small
  joke sounds (a tap, a click) dry, and put most of the echo on water and distant sounds.
- Don't cut the music for a joke and don't let it run flat: dip it 6 to 8 dB for the beat, and return on the payoff.
- Real human gasps, sighs and laughs carry a drawn film. Trim each laugh so it ends before the next joke sound.
- One splash is the biggest: the climax. Make the earlier ones smaller and less boomy.
- A silent, tender moment needs a faint warm bed. Real silence sounds like a mistake.
- Gemini can hear a mix. Give it the list of sounds with times, ask for a table (time, sound, dB, seconds, how sure), and
  make it prove it listened by naming where the music stops. It samples about 4 frames a second, so check every timing
  note on real frames before moving a sound: here about half were already right.
