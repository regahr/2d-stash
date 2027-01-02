// What happens at time t (seconds, 0..4). Pure: same t, same answer. Places are in 1080x1920 pixels.
const clamp = (v) => Math.max(0, Math.min(1, v));
const lerp = (a, b, u) => a + (b - a) * u;
const ease = (u) => { u = clamp(u); return u * u * (3 - 2 * u); };
const span = (t, a, b) => ease((t - a) / (b - a));
const EDGE = 902, DESK = 1238, CUPW = 124, CUPH = 148;
function story(t) {
  const s = {};
  // cup: rests, is pushed twice, tips over the corner, falls
  let cx = 830 + 32 * span(t, 1.0, 1.35) + 38 * span(t, 1.75, 2.12), cy = DESK - CUPH / 2, rot = 0;
  if (t > 2.12) { const u = t - 2.12; rot = Math.min(2.5, u * 3.6 + u * u * 4); cx = 900 + u * 115; cy = DESK - CUPH / 2 + u * 60 + u * u * 2600; }
  s.cup = { x: cx, y: cy, rot };
  // paw: how far the front leg reaches (x of the paw tip)
  const touch = (x) => x - CUPW / 2 + 6;
  let paw = 735;
  if (t < 1.0) paw = lerp(735, touch(830), span(t, 0.8, 1.0));
  else if (t < 1.4) paw = touch(830 + 32 * span(t, 1.0, 1.35));
  else if (t < 1.75) paw = lerp(touch(862), 770, span(t, 1.4, 1.55)) + (touch(862) - 770) * span(t, 1.6, 1.75);
  else if (t < 2.12) paw = touch(862 + 38 * span(t, 1.75, 2.12));
  else paw = lerp(touch(900), 892, span(t, 2.12, 2.24));
  s.paw = paw;
  s.raise = span(t, 0.78, 1.0) * (1 - span(t, 2.6, 3.1));   // front leg: 0 down on the desk, 1 reaching out
  // person: eyes jump first (2.2), the head follows; then they watch the floor and look slowly to the cat
  const jump = span(t, 2.2, 2.27), fall = span(t, 2.3, 2.62), back = span(t, 2.9, 3.6);
  s.eyeX = lerp(lerp(-0.25, 1, jump), 0.95, back);
  s.eyeY = lerp(lerp(lerp(0.85, 0.55, jump), 1, fall), 0.15, back);
  const hj = span(t, 2.3, 2.55), hb = span(t, 3.1, 3.85);
  s.headX = lerp(lerp(0, 20, hj), 26, hb);
  s.headY = lerp(lerp(0, 14, hj), 2, hb);
  s.tilt = lerp(lerp(0, 0.09, hj), 0.05, hb);
  s.open = jump * (1 - 0.85 * span(t, 2.9, 3.5));
  s.brow = jump * (1 - 0.6 * back);
  s.typing = Math.sin(t * 24) * 6 * (1 - span(t, 1.1, 1.5));
  // cat: turns its head to the person, one slow half blink, one full blink at the end
  s.turn = span(t, 0.3, 0.7);
  // lid: 0 shut, 1 wide. The slow half blink goes down, holds, and comes back
  const half = span(t, 0.72, 1.02) * (1 - span(t, 1.4, 1.7)), blink = Math.sin(Math.PI * clamp((t - 3.15) / 0.65));
  s.lid = 0.68 * (1 - 0.68 * half) * (1 - clamp(blink * 1.3)) * (1 - 0.22 * span(t, 2.8, 3.1));
  s.catLook = -s.turn;
  s.pleased = span(t, 2.15, 2.45);
  // coffee: age of the splash
  s.splash = t > 2.14 ? t - 2.14 : -1;
  return s;
}
