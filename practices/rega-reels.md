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

## Working with Gemini

Claude sees only still frames and cannot hear; Gemini Helium watches and listens. Every round: ask Gemini for
direction or a review, show Rega the conversation log first, then build. Sound effects are made in code with Helium as
the ear: it writes the recipe, Claude synthesises, Helium listens and judges, repeat. Real music stays a real track.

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
- Time passes in locked, steady cuts (same frame: morning, dusk, more marks, longer beard), never in flicker.
- What worked and Rega kept: a match cut from one face to another ("face transition to modern is ok lah").
- End where the story peaks. Rega cut the last scene and ended on the fire turning into the call to action.

## 3. Camera and motion

- Calm. Few moves, each with a reason. Rega flagged "why the camera movement is awkward" and "the motion so fast".
  A fast, flashy camera prompt does not overrule calm when little happens on screen.
- One light per shot. Light changes inside a shot only when a visible thing causes it (the fire growing).
- Every move is time-based (seconds, normalised 0 to 1), never frame steps. Turns blend with quaternions in 3D.
  Big moves and small hand-held drift sit on separate layers. Moves start fast and settle long.
  (Rega's camera rules.)
- The last moment holds dead still. Nothing returns fast at the end.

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

## 5. Look

- The brand look comes from the DNA. The accent colour (lime on the Halve run) lives only on the logo and one word of
  the line. Fire stays warm, never the accent.
- Fine static grain and a soft vignette tie dark scenes to the end card.
- End card: brand ground, the exact brand logo from its own file, then the words. Headline at least 96 px, second
  line at least 48 px, inside the Reel safe box (x 65 to 1015, y 270 to 1152 on 1080x1920).

## 6. Music and sound

Rega hates AI or code-made music and sounds. Use real tracks by real musicians with a free
licence and credit (for example a CC BY track from the Free Music Archive), or the platform's own library. Never
synthesise music or effects. Cut on clear notes of the track.

## 7. Review loop

- Before posting, look like a stranger: a contact sheet of the whole film, plus every frame around each human action,
  each cut and each transition. Check each shot's stranger line.
- Post the film with: what changed, in plain words; what is still weak, honestly. No metrics.
- When Rega sends a recording or a screenshot, look at it first and name exactly what is wrong in the picture before
  fixing.
- A revision changes only what Rega points at and keeps the rest. Say so if asked about effort.
- If the same kind of flaw comes back twice, stop patching and offer a different method (section 4, Ceiling).
- Stay calm and short. Rega's taste is the bar: "elegant yet beautiful".

## 8. What went right

- A one-page look board (swatches, type, mood frames, plotted motion curves, and each past concern beside what
  replaces it) made the direction clear before the build.
- A simple studio film with one physical action (a person lifts a stone, it splits into the logo) was approved first
  time in 2D.
- Storyboard-level stranger lines caught weak shots before any rendering.
