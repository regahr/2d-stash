// The five moves as functions of film time, for the sketch. Men move in 10 steps a second (step() below).
// at(t) returns what changes on top of poses.js for that scene: { doni, raka, phone, pull }.
// Arm values: see poses.js, plus { mix: [from, to, k] } (k 0..1 between two arm places) and { up: degrees, of: arm } (nod upward).
// head = [yaw, pitch, roll] radians; lean, tilt radians; lift and off in scene units.
import { POSES, ASK, ASK_LEAN, ASK_ROLL, REST, PHONE_LOW, PHONE_UP, PHONE_OFF } from "./poses.js";

export const step = (t, t0) => Math.floor((t - t0) * 10 + 1e-6);          // which step since the move began (< 0: not yet)
const pick = (list, n) => list[Math.max(0, Math.min(list.length - 1, n + 1))];          // list[0] = before the move
const lerp = (a, b, k) => a + (b - a) * k, lerps = (a, b, k) => a.map((v, i) => lerp(v, b[i], k));

// 1. Raka's arm comes up on the hit (3.78), two small "come on, pay" bounces (4.38, 4.68), down before the touch (5.08 to 5.38)
const askK = t => t < 5.08 - 1e-6 ? pick([0, 0.4, 0.85, 1], step(t, 3.78)) : pick([1, 0.75, 0.4, 0.1, 0], step(t, 5.08));
const askUp = t => [6, 9].includes(step(t, 3.78)) ? 16 : 0;
const askAt = t => {
  const k = askK(t), R = { mix: [REST, ASK, k] };
  return { raka: { R: askUp(t) ? { up: askUp(t), of: R } : R, lean: ASK_LEAN * k, head: [-0.2, 0.02, ASK_ROLL * k] } };
};
// 2. Doni finds his phone and holds it up (6.6 to 7.1)
const upAt = t => {
  const k = pick([0, 0.15, 0.45, 0.8, 1, 1], step(t, 6.6)), d = POSES["03"].doni;
  return { doni: { R: { mix: [PHONE_LOW, PHONE_UP, k] }, L: { mix: [REST, d.L, k] }, tilt: d.tilt * k, face: k < 0.5 ? "smile" : "party", head: lerps([0.1, 0.22, 0], d.head, k),
    legs: { L: [0, d.legs.L[1] * k], R: [d.legs.R[0] * k, d.legs.R[1] * k] }, phone: PHONE_OFF } };
};
// 3. Doni startled by the block (9.44): arms fly up, he jumps, the phone drops, he lands with the arms still up
export const HAND_PHONE = { pos: [-2.633, -1.476, 1.242], rot: [0.764, -0.378, 0.34], scale: 0.839 };          // where the phone is the moment he lets go (measured: job=handphone)
const startledAt = t => {
  const n = step(t, 9.44), d = POSES["04"].doni, free = POSES["04"].free;
  if (n < 0) return { doni: { R: PHONE_LOW, L: REST, face: "smile", x: -1.36, lift: 0, air: false, tilt: 0, legs: { L: [0, 0], R: [0, 0] }, phone: PHONE_OFF }, phone: null };
  const k = pick([0, 0.65, 1], n), lift = pick([0, 0.22, 0.35, 0.35, 0.18, 0], n), f = [0.08, 0.28, 0.52, 0.78, 1][Math.min(4, n)];
  const pos = lerps(HAND_PHONE.pos, free.pos, f); pos[1] = lerp(HAND_PHONE.pos[1], free.pos[1], f * f); pos[2] += 0.7 * Math.sin(Math.PI * f);
  return { doni: { R: { mix: [PHONE_LOW, d.R, k] }, L: n === 0 ? { az: 4, el: 14 } : d.L, x: n === 0 ? -1.36 : n === 1 ? -1.31 : d.x, face: "o", lift, air: lift > 0, tilt: d.tilt * k, legs: { L: [0, 0.22 * k], R: [0, 0.22 * k] } },
    phone: { pos, rot: lerps(HAND_PHONE.rot, free.rot, f), scale: lerp(HAND_PHONE.scale, free.scale, f) } };
};
// 4. Raka's arm shoots up and grabs the shirt without looking (13.8); Doni stops with a jerk and bobs
const grabAt = t => {
  const n = step(t, 13.8), k = pick([0, 0.5, 1.05, 1], n);          // first step swings up in front
  const off = pick([[-0.36, 0.55], [-0.3, 0.5], [-0.18, 0.28], [-0.08, 0.1], [0.06, -0.13], [0, 0.07], [0, -0.03], [0, 0]], n);
  return { doni: { off }, raka: { R: n === 0 ? { az: -46, el: -8 } : { mix: [REST, POSES["05"].raka.R, k] } }, pull: n >= 2 };
};
// 5. Raka turns his head slowly from Doni to us (24.45 to 24.95)
const lookAt = t => {
  const k = pick([0, 0, 0.08, 0.3, 0.62, 0.9, 1], step(t, 24.45));
  return { raka: { head: lerps([-0.55, 0.05, ASK_ROLL], [0.35, 0, ASK_ROLL], k), yaw: -0.42 } };
};

export const MOVES = [
  { name: "raka-asks", title: "Raka asks, then two bounces", scene: "02", from: 3.68, to: 5.48, frames: [3.68, 3.78, 3.98, 4.38, 4.48, 4.68], at: askAt },
  { name: "doni-phone-up", title: "Doni lifts the phone", scene: "03", from: 6.5, to: 7.1, frames: [6.5, 6.6, 6.7, 6.8, 6.9, 7.1], at: upAt },
  { name: "doni-startled", title: "Doni is startled", scene: "04", from: 9.34, to: 9.94, frames: [9.34, 9.44, 9.54, 9.64, 9.74, 9.84], at: startledAt },
  { name: "raka-grabs", title: "Raka grabs the shirt", scene: "05", from: 13.7, to: 14.5, frames: [13.7, 13.8, 13.9, 14.0, 14.2, 14.5], at: grabAt },
  { name: "raka-looks", title: "Raka looks at us", scene: "09", from: 24.45, to: 25.0, frames: [24.45, 24.55, 24.65, 24.75, 24.85, 24.95], at: lookAt },
];
