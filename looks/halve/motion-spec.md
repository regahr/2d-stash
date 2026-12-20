# Motion spec: Halve Reels 1 and 2 (Emil Kowalski, 2026-12-20)

This is the motion language that both Reels use. The builder of step 2 (gsap-skills) and step 4 (threejs-skills) codes against it. The look tokens are in `halve-dna.json`. The pictures are in `look-board.html`.

## Offer: my tools, and how each changed this spec
- `~/.claude-personal/skills/emil-design-eng/SKILL.md`, "Never animate from scale(0)" and "Use blur to mask imperfect transitions": nothing in either Reel enters from nothing. Every new thing comes from a thing already on screen (the logo from the stone, fire from the ember). The one approved transition, face to face, may use a light blur.
- Same skill, "Asymmetric enter/exit timing" and "Stagger Animations" (30-80 ms is for UI): a film needs readable time, so the stagger here is longer (0.12 s) but still non-uniform and under the skill's 500 ms budget.
- `~/.claude/skills/motion-design/SKILL.md` (LottieFiles): Premium personality, the material table (stone is rigid, 1.2x time, 0 % overshoot; smoke is gas, 2x time), the 1/3 rules, and the three layers. `director/disney-principles.md` L1-92 drives section 7. `director/choreography.md` L21-35 drives the setup/action/resolution split. `reference/timing-easing-tables.md` L62-71 drives the material timing.
- `~/.claude/skills/motion-doctrine` (Vera's gateway, read for coherence only): no idle wobble, stillness before the climax. This overrides the motion-design skill's "always three layers" where they clash (section 4).
- Not used: `animate`, `choreograph`, `gestures`, `improve-animations`. They are UI and interaction tools, and these are films with no touch.

## 0. The rule that answers Rega's concern
Fact, `../brief.md` L12-15: "every action must read on screen for a stranger. Nothing appears from nowhere, nothing flies, nothing causes something without a visible cause. Camera calm when little happens. Light steady inside a shot."
In motion terms (Opinion), every moving thing must pass three checks before it is keyed:
1. **Cause:** what on screen makes it move? Name it in the timeline comment. No name, no motion.
2. **Path:** where was it one frame before it was seen? If the answer is "nowhere", it is wrong.
3. **Time:** could a stranger say what happened at normal speed? If a move is shorter than its readable minimum (section 2), it is too fast.

## 1. Rega's concern, point by point (Fact: `../brief.md` L7-10)
| # | Rega asked | What the motion now does | Check in the build |
|---|---|---|---|
| 1 | "why the stone are flying" | No object moves without a hand or gravity on it. A stone is only ever in a hand, on the ground or on the pedestal. Reel 1 stone travels only while gripped (attach at contact frame, release only after it rests). | Every object tween's start has a named cause. Object speed never exceeds the hand's speed |
| 2 | "why the bird" | No birds. The prop list is closed (`halve-dna.json` reel_extension.props_allowed). | The scene builds only listed props |
| 3 | "why there are stairs" | Reel 2: no stair shape at all. Reel 1: the only steps are the logo's, and they grow out of the stone on the pedestal, slice by slice, so it reads as the stone changing. | Grep the scene for stair/ladder in Reel 2: zero |
| 4 | "why the camera movement is awkward" | Section 5. Reel 2 camera is locked except two slow moves. Reel 1 is one continuous rig move with no change of direction. No whips, no crash zooms. | Plot the camera speed: one bump per move, no reversal |
| 5 | "why there's ladder in front of the people" | Nothing ever stands between the camera and a face. A foreground layer may only be at the frame edge and out of focus. | Each frame: no shape overlaps a face box |
| 6 | "why the ladder added so fast" | Nothing is added. Things that grow take at least 0.9 s each (section 2). The logo steps rise one by one, 0.12 s apart. | Minimum durations in section 2 |
| 7 | "why the lighting dark and bright so awkward on ladder" | One light per shot, fixed. The only light change in either Reel is the fire's glow growing in Reel 2 shot 9, caused by the flame. | Light values are constants per shot, not tweens (except shot 9) |
| 8 | "why the person drop the stone" | The stone is placed, never dropped. Hands stay on it until it rests on the pedestal plus 4 frames, then open slowly (0.4 s). | Release frame is after the rest frame |
| 9 | "why suddenly there are bird on top of the ladder" | No bird, no ladder, nothing appears on top of anything. | Prop list |
| 10 | "why are there stone from top of the bird" | Nothing falls in either Reel. | No gravity tween anywhere |
| 11 | "why dropping woods suddenly bring fire" | Fire comes through every visible step of a bow drill: spin, thin smoke, thick smoke, a red dot in the dust, into the grass nest, a blow, more smoke, then flame (Reel 2 shots 7-9). Each step lasts long enough to see. | Section 8 timings |
| 12 | "face transition to modern is ok lah" | Kept as approved. Same face size and place on both sides of the cut. | Overlay the two frames: face boxes match within 2 % |
| 13 | "suddenly the stairs coming back and the motion si so fast, so weird" | Reel 2 ends with no stair and no shape morph. The logo fades and rises slowly (1.2 s), then the lines, then nothing moves for the last 1.5 s. | Last 1.5 s: zero motion |

## 2. Durations (30 fps; seconds)
Personality: **Premium** (motion-design SKILL.md, Motion Personality; 0 % overshoot, no squash and stretch on objects). A film needs longer times than UI, so these are film minimums.

| What | Time | Note |
|---|---|---|
| Smallest readable action (a hand opens, a head turns) | 0.4 s minimum | 12 frames |
| A person's full action (reach, stand, place, step back) | 1.0-1.8 s | stone is rigid, 1.2x (timing-easing-tables L66) |
| Something grows (logo step, wall mark, flame) | 0.9 s minimum each | never faster, this is Rega's point 6 |
| Smoke rising one rise | 2.0-3.0 s | gas, 2x (timing-easing-tables L70) |
| Camera move | 1.2 s minimum, usually the whole shot | |
| Text line arrives | 0.6 s | |
| Hold before the climax | 0.3 s of stillness | motion-doctrine: stillness before climax |
| Final hold | Reel 1: 1.0 s; Reel 2: 1.5 s | nothing moves |
| Shot length, Reel 2 | 2.0 s minimum | from story.md |

Brand duration palette (DNA `motion.duration_scale`): quick 0.3 s, standard 0.6 s, slow 1.6 s.

## 3. Easing curves (named GSAP eases; GSAP 3.15.1 local copy)
| Name in code | GSAP | Used for | Why |
|---|---|---|---|
| move | `power3.inOut` | camera rig moves, a body moving across the frame, the stone carried | smooth both ends, on-screen travel (Rega's prompt names it) |
| arrive | `expo.out` | logo steps rising, text lines, camera settle at the end | fast start, long soft landing (Rega's prompt names it) |
| reach | `power2.inOut` | arm and leg joints in a reach or a step | gentler than move, so joints never snap |
| strain | `CustomEase.create("strain","M0,0 C0.5,0 0.6,0.15 0.72,0.5 C0.82,0.82 0.9,1 1,1")` | the first lift of the heavy stone off the ground | slow to start (weight), then up, then soft at the top |
| place | `power2.out` | the last 20 cm of setting the stone down | it lands softly, no bounce (rigid, 0 % overshoot) |
| stroke | `sine.inOut` | each push and pull of the bow, the spindle's spin, hand rubbing | back-and-forth motion with no snap at the turn |
| breath | `sine.inOut`, yoyo, repeat -1 | chest 0.25 Hz (4 s a breath), Rega's prompt | the only idle motion allowed |
| glow | `power1.inOut` | ember and firelight strength | light grows without a pop |
| settle | `camera-v2.md` rule 4: 15 % fast ramp, then exponential settle (k 7) | in-shot camera moves in Reel 2 shots 2 and 9 | Rega's own rule, kept |
| none | `"none"` (linear) | only the steady spin of the spindle inside one stroke | spatial moves are never linear |

Never used: `back.*`, `elastic.*`, `bounce.*` (overshoot is off-brand and reads cartoonish), `ease-in` on anything entering.

## 4. What may move, what must stay still
**May move:** the character's body (with a cause), objects in a hand, smoke, ember, flame and its light, water at the river (shot 3 only, slow), the camera as in section 5, end-card text once.
**Must stay still:** the ground, walls, pedestal, the sky, the light (except the fire), every prop not in a hand, the logo once it is formed, all text once it lands, the camera during every hold.
**Idle life (the motion-design "ambient layer"):** the skill says every scene needs an ambient layer (SKILL.md Quality Rules, CRITICAL 4). Motion-doctrine bans idle wobble, breathing included, as filler (`~/.claude/skills/motion-doctrine/SKILL.md` L122-126). Rega's own prompt asks for a 0.25 Hz breath (`../../caveman/rega-studio-prompt.md`, section 3), and his words win. Opinion: they meet here: breath only rides on a character who is also doing something, never as filler. The only ambient motion is breathing (chest, 0.25 Hz, at most 1.5 % scale), the fire's flicker (shape only, at most 4 %, 2-3 Hz, seeded noise so renders repeat) and the river. No floating, no pulsing logo, no drifting background.

## 5. Camera calm rules
1. Time, not frames: every cue in seconds; frame n samples t = n/30 (camera-v2 rule 1).
2. One move per shot at most, and only for a reason a viewer feels (Reel 2: shot 2 pushes to read the mark; shot 9 rises with the fire's light). All other Reel 2 shots are locked.
3. A move never changes direction mid-shot. Speed has one bump: up, then down.
4. Move size: a 2D push is at most 1.00 to 1.10 scale; a pan at most 1/3 of the frame (motion-design 1/3 rule).
5. Rig and micro layers (camera-v2 rule 3): rig = the shot move; micro = drift of at most 0.1 degree and 2 px, only in Reel 1 while the rig moves, zero during holds. Reel 2 has no micro drift.
6. Roll: Reel 1 only, 1.5 degrees at the start easing to 0 by 5.0 s (`power3.inOut`). Reel 2: never.
7. Lens: Reel 1 eases from 50 mm to 65 mm (in 2D: scale 1.00 to 1.30 about the pedestal) across 1.8-6.0 s. Reel 2: fixed lens.
8. Aims are look-at quaternions with slerp in 3D (camera-v2 rule 2). In 2D the same is one transform-origin per move, never two chained rotations.
9. Cuts (Reel 2): hard cuts on music hits. No whip, no crash zoom, no blur on cuts. The one exception is the approved face transition (shot 9 to 10), kept as built.
10. Before and after each move: 0.2 s locked minimum, so a move never starts on the cut frame.

## 6. Choreography and stagger
- Setup, action, resolution: 25 % / 40 % / 35 % of each shot (choreography.md L23-27). Reel 1: setup 0-1.8, action 1.8-5.0, resolution 5.0-6.0.
- One main action at a time. With three or more moving parts, at most one third move at once (choreography.md L35). Reel 1: while the steps rise, the character steps back slowly into the far layer, at 30 % of the steps' speed and blurred, so the eye stays on the steps.
- Stagger: logo steps rise left to right, 0.12 s apart, each 0.9 s, `expo.out` (total 1.26 s). Slightly irregular gaps are allowed (0.12, 0.13, 0.11) so it does not tick like a clock. Wall marks in Reel 2: one mark per day, drawn by his hand, never a row appearing at once.
- Overlap (follow-through): body parts start in this order, each 0.06-0.12 s after the last: hips, spine, shoulder, elbow, wrist, hand (Rega's prompt: hips and spine first; joints lag 0.3-0.6 rad).
- Text on the end card: logo first (1.2 s, opacity plus rise of 24 px, `expo.out`), then line 1 at +0.5 s, line 2 at +0.62 s (0.6 s each), then stillness.

## 7. Disney's 12 principles, applied (Fact: `motion-design/director/disney-principles.md`)
| Principle | Reel 1: a person lifts a heavy stone and places it | Reel 2: Pebble spins a bow drill |
|---|---|---|
| 1 Squash and stretch | None on the stone (rigid). The body compresses instead: knees and hips fold, spine curves; on the lift the legs straighten first. | None on the stick. The cord goes slightly slack at each turn of the stroke and tight in the middle. |
| 2 Anticipation | Before reaching, a small weight shift to the side (pelvis 2-3 cm, 0.3 s). Before lifting, a 0.2 s settle down into the grip. | Before the first stroke, he leans in and presses the top stone down (0.3 s). Ula draws the bow back before her first push. |
| 3 Staging | Medium-low side view so the full squat reads. Nothing in front of the person. As the steps rise, the person goes soft and dim in the back (40-60 %). | Shots 7-8 are close on the hands; the spindle tip and the dust are in the middle of the frame, where the red dot will appear. |
| 4 Straight ahead vs pose to pose | Pose to pose: crouch, grip, lift, carry, place, release, step back. Seven key poses, eased between. | Pose to pose for the body; straight ahead (seeded noise) for smoke and flame only. |
| 5 Follow-through and overlap | Joints lag the shoulder and hip by 0.3-0.6 rad (Rega's prompt). After placing, the arms settle 0.15 s after the hands open. | Elbows and shoulders lag the bow by 0.08 s. His hair and fur wrap settle 0.1 s after he stops. |
| 6 Slow in, slow out | Lift: `strain` (slow off the ground). Carry: `power3.inOut`. Set down: `power2.out`. | Each stroke `sine.inOut`: slow at both ends where the bow turns, fast in the middle. |
| 7 Arcs | The stone travels on a low arc from floor to pedestal (top of arc 10-15 % of the distance), never a straight line. | The hand on the bow moves in a flat arc, not a perfect line; the elbow swings in an arc too. |
| 8 Secondary action | Head and gaze stay on the stone (Rega's prompt). A small breath out on release. | Ula's hands creep toward the warmth (shot 9). His shoulders ache: he shakes his hands once in shot 1. |
| 9 Timing | Reach 1.8 s; lift and place 1.6 s; heavy, so 1.2x the plain time. | Ula's strokes are slow and get slower (0.6 to 0.8 s each, her hands shake). His start at 0.5 s and quicken to 0.32 s as the smoke thickens: the speed up shows he is getting it. |
| 10 Exaggeration | 0 % (premium). Weight is shown by time and posture, not by wobble. | 0-5 %. The only push is the speed-up of his strokes. |
| 11 Solid drawing | Body proportions fixed in every pose; the contact shadow under the feet and stone matches the one key light. | Hands keep their size through the strokes; the spindle stays upright and its tip stays on the board. |
| 12 Appeal | Calm, sure, unhurried. The person feels composed, never robotic: one breath cycle visible before the reach. | His face is shown by posture: head down when it fails (shot 6), head up into the light when it works (shot 9). |

## 8. Shot timings that carry the story (Reel 2; story times from `../reel2/story.md`, Vera locks cuts to music)
- Shot 1 hand-spin: 3 rubs at 0.5 s each; thin smoke rises 1.0 s then thins over 0.8 s (it dies, so nothing appears from nowhere: it was already thin).
- Shot 2 mark: one stroke of the stone, the mark draws on in 0.5 s (`power2.out`) under the stone's tip, and only where the tip has been.
- Shot 7 Ula's bow: 4 strokes, 0.6 to 0.8 s each, the last one shaky (a 2 px noise on her hand). Hand over of the bow 0.6 s.
- Shot 8 his bow: 7 strokes, 0.5 s down to 0.32 s. Smoke from thin to thick over 2.0 s. The red dot fades in over 0.8 s (`glow`) only after the smoke is thick. Tipping it into the nest: 0.8 s.
- Shot 9 blow: 2 soft blows, 0.7 s each (cheeks hidden, chest and nest show it); smoke grows; flame grows from the nest over 1.2 s; the light on his face grows with the flame (the only light tween in either film).
- Shot 11 end card: section 6, then 1.5 s still.

## 9. One choice for Rega (camera prompt vs calm)
Fact: Rega's camera prompt (`../../caveman/rega-camera-prompt.md` L7-10) asks for crash zooms, motion blur, and 0.3-0.5 s speed cuts. Fact: his concern (`../brief.md` L7) asks "why the camera movement is awkward", and the chair rule asks for a calm camera (`../brief.md` L13).
1. **Calm everywhere (my pick).** Keep only the parts of the camera prompt that make cuts feel joined (the move leaving one shot matches the next) and drop crash zooms and whips in both Reels.
2. Calm story, one fast hook: a single 0.4 s speed cut in the first second of Reel 2 only, to stop the scroll, then calm.
3. Full camera prompt in both Reels.
This goes to Rega through the chair. Until he answers, builders use option 1.
