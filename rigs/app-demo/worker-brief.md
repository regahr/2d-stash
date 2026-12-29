You build scenes of a 60 second product film (1920x1080, 30 fps) about the AI tutor of an app called Halve. The film is HTML: each scene is one file with a paused GSAP timeline. Your folder is the film folder. Nobody can answer questions: decide and go on.

READ FIRST: compositions/s01.html. It is the approved model scene. Copy its structure exactly: <template>, scoped ids with the scene prefix, @font-face, the `cam()` helper, the `on()` helper, the seam at the end, the registration at the end. Do not edit it, nor index.html, nor any scene that is not yours, nor anything in assets/.

THE APP IS REAL. assets/app/*.png are true screenshots, 390 x 844 css px at 4x. Never redraw app parts in HTML. You move a camera over them with cam(scale, focusX, focusY, frameX, frameY) in css px of the screen, and you swap pictures by turning the next one on over the last one (`on("#id", time)`). All pictures are written as <img> in the HTML, never made by script.
- Typing: full picture `X-type-00.png` below, and over it the strips `X-strip-NN.png`. A strip shows only a part of the screen: for bin, explain and spanish style="left:0;top:640px;width:390px;height:204px"; for bug and good style="left:0;top:280px;width:390px;height:380px". Turn the strips on one after another. When the next full picture comes on, it must cover all strips (it stands later in the HTML).
- assets/app/rects.json has [x, y, width, height] in css px of buttons and lines, per picture. Use it for the tap dot and for the camera focus. (Ignore c2..c91 of the pic pictures, they are wrong.)

LOOK
- Dark scenes: ground #0B0C0E, words #F1F2F0, lime #D4FF3F for one word. Light scenes: ground #F1F2F0, words #0B0C0E, and the lime word becomes a lime box: background #D4FF3F; color #0B0C0E; padding 0 .12em; border-radius 14px 14px 40px 14px.
- Headline: Geist 650, letter-spacing -0.045em, left 132px, 100 to 124 px, two lines, vertically about the middle. It must never touch or run under the phone screen: keep 60px of air.
- The usual layout: headline left, the app screen big on the right with cam scale about 2.4 (the screen is then 940 px wide, its centre at frame x 1356, full frame height, no rounded phone edge needed), with the top and bottom fading out softly by a CSS mask on a wrapper that does NOT move.
- Nothing important may be cut in the middle of a word at the frame's edge, except what the soft fade at the bottom hides.
- No other text than the headlines named in your scene. No invented claims.

MOTION
- 100 BPM: one beat is 0.6 s of film time. Taps, swaps and headline hits land on the times given.
- The film moves LEFT. A scene opens with its things coming from x +240 to 0, power4.out, 0.42 s, already visible (opacity 0.4 to 1) at time 0. It ends with things leaving to x -420, power4.in, 0.33 s, ending at (scene length - 0.01). Exception: where your scene says "continues".
- Never idle: no floating or breathing. The camera always travels with a purpose or the app does something. Slow camera moves use power2.inOut or sine.inOut.
- Tap = the dot of s01: comes in 0.4 s before, presses (scale 0.8) at the tap time minus 0.1, the picture changes exactly at the tap time, the dot bursts away.
- Before a big result: 0.3 s of stillness.

CODE LIMITS: animate only transforms, opacity, clip-path, filter. No Math.random, timers, repeat:-1, network. Use fromTo for first moves; use immediateRender:false when a later fromTo touches the same property of the same thing. Two tweens must not fight over one property at the same time. Escape nothing, no frameworks.

CHECK YOUR WORK (this is most of the job)
1. `hyperframes lint | tail -20`
2. `hyperframes snapshot --at <8 to 12 comma separated film times across your scene> --no-end -o qa/<scene> | tail -3` then open qa/<scene>/contact-sheet.jpg with your read tool, and the single frames that look doubtful. Film time = scene start + local time.
3. Look for: headline over the screen, blurry or empty frames, a picture that did not swap, a dot off its button, words cut at the edge, a jump. Fix and look again until clean. At least two rounds.
Allowed commands: hyperframes lint, check, snapshot, and normal file reading. Nothing online.
End with 5 lines: what you built, the times of each tap and hit (film time), what is still weak.

