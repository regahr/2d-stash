// Every number of every pose. Pose pictures, guides, close-ups, moves and checks all read these.
// x, s, yaw, lift (scene units above the floor) place the man; lean = upper body only (top toward picture right), legs stay put;
// tilt = the whole man; air = feet may leave the floor. head = [yaw, pitch, roll].
// Arms: [x, y, z] in the man's space | { az, el } degrees in the man's space (az 0 = front, -90 = his right; el up)
//       | { world: { az, el } } the same, but az measured in the scene. Legs: [forward, out] radians.

// Raka's "pay me" arm: toward Doni, turned to us so the bare flat end shows, held a little low like an open hand. One value for scenes 2, 7, 8, 9.
export const ASK = { world: { az: -48, el: -14 } };
export const ASK_LEAN = -0.07;          // upper body leans toward Doni
export const ASK_ROLL = 0.07;           // head tilted a little
export const REST = [0, -1, 0];

export const PHONE_LOW = { az: -46, el: -40 };
export const PHONE_UP = { az: -44, el: 2 };
const PHONE = { screen: "video", scale: 1.15, shift: 0.34 };
export const PHONE_OFF = { screen: "nosignal", scale: 1.15, shift: 0.34 };

const roofRaka = { x: 1.45, s: 0.9, yaw: -0.18, head: [0.02, 0.03, 0] };
const askRaka = { lean: ASK_LEAN, R: ASK };
const islandRaka = { x: 1.6, s: 0.76, yaw: -0.42, head: [-0.55, 0.05, ASK_ROLL], eyes: "us", dust: true, ...askRaka };
const islandDoni = { x: -1.68, s: 0.76, dust: true };

export const POSES = {
  "01": {
    doni: { x: -1.34, s: 0.9, yaw: 0.3, lean: 0.11, face: "hope", head: [0.12, -0.03, 0.06], R: PHONE_LOW, phone: PHONE },
    raka: roofRaka,
  },
  "02": {
    doni: { x: -1.7, s: 0.76, yaw: 0.28, face: "smile", eyes: "down_left", head: [0.18, 0.2, 0] },
    raka: { x: 1.6, s: 0.76, yaw: -0.25, head: [-0.2, 0.02, ASK_ROLL], ...askRaka },
  },
  "03": {
    doni: { x: -1.14, s: 0.8, yaw: 0.28, tilt: -0.13, face: "party", head: [0.1, 0, -0.08], R: PHONE_UP, L: [0.5, -0.65, -0.55], legs: { L: [0, 0.4], R: [0.15, 0.05] }, phone: PHONE_OFF },
    raka: { x: 1.45, s: 0.81, yaw: -0.18 },
  },
  "04": {
    doni: { x: -1.28, s: 0.73, yaw: 0.3, tilt: -0.04, lift: 0.35, air: true, face: "o", R: [-0.28, 0.92, 0.3], L: [0.18, 0.93, 0.32], legs: { L: [0, 0.22], R: [0, 0.22] } },
    raka: { x: 0.68, s: 0.73, yaw: -0.15 },
    free: { pos: [-0.45, -1.75, 0.95], rot: [-0.35, 0.3, 0.75], scale: 0.62 },          // the falling phone
  },
  "05": {
    doni: { x: 0, s: 0.74, yaw: 0.22, tilt: -0.12, air: true, face: "party", head: [0, -0.05, -0.04], R: [-0.7, 0.72, 0], L: [0.7, 0.72, 0], legs: { L: [0.25, 0.24], R: [-0.1, 0.18] } },
    raka: { x: 1.5, s: 0.74, R: [-0.62, 0.78, 0] },
    shirt: [0.52, -0.54, 0.66],          // from Doni's chest to the point of the pulled shirt
  },
  "07": {
    doni: { ...islandDoni, yaw: 0.3, face: "o", eyes: "down_left", head: [0.28, 0.3, 0] },
    raka: islandRaka,
  },
  "08": {
    doni: { ...islandDoni, yaw: 0.25, lean: 0.06, face: "big_smile", head: [0.2, -0.03, 0.08] },
    raka: islandRaka,
  },
  "09": {
    doni: { ...islandDoni, yaw: 0.22, face: "smile", head: [0.05, 0, 0.05] },
    raka: { ...islandRaka, yaw: -0.35, head: [0.35, 0, ASK_ROLL] },
  },
};

// picture name -> scene and man
export const NAMES = {
  "1 Doni asks with hope": ["01", "doni"], "2 Raka wants his money": ["02", "raka"], "3 Doni shows the phone": ["03", "doni"],
  "4 Doni jumps": ["04", "doni"], "4 Raka does not move": ["04", "raka"], "5 Doni floats": ["05", "doni"], "5 Raka holds him": ["05", "raka"],
  "7 Doni sees the arm": ["07", "doni"], "8 Doni smiles sweetly": ["08", "doni"], "9 Raka looks at us": ["09", "raka"],
};
