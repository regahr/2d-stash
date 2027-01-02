// Doni and Raka as block-game men: six boxes, one pixel size, skins painted here by code.
import * as THREE from "three";
import { seeded } from "./kit.js";

export const P = 0.17;                                  // one pixel of a man, in plan units
const AW = 128, AH = 128;
const FACES = ["px", "nx", "py", "ny", "pz", "nz"];     // BoxGeometry order; +z = front, +x = his own left

// ---------- one atlas per man: box faces and single colour cells ----------
function atlas(seed) {
  const c = document.createElement("canvas"); c.width = AW; c.height = AH; const x = c.getContext("2d"), r = seeded(seed);
  let sx = 0, sy = 0, rowH = 0; const swatches = new Map();
  const take = (w, h) => { if (sx + w > AW) { sx = 0; sy += rowH + 1; rowH = 0; } const at = [sx, sy]; sx += w + 1; rowH = Math.max(rowH, h); return at; };
  const shade = (col, k) => { const n = parseInt(col.slice(1), 16); return "rgb(" + [n >> 16, (n >> 8) & 255, n & 255].map(v => Math.max(0, Math.min(255, Math.round(v * k)))).join(",") + ")"; };
  const tex = new THREE.CanvasTexture(c); tex.magFilter = tex.minFilter = THREE.NearestFilter; tex.generateMipmaps = false; tex.colorSpace = THREE.SRGBColorSpace;
  const material = new THREE.MeshStandardMaterial({ map: tex, roughness: 1, metalness: 0 });
  return {
    material,
    // paint(x, y) -> colour; x left to right and y top to bottom, as seen from outside
    face(w, h, paint, grain = 0.07) { const [ax, ay] = take(w, h); for (let i = 0; i < w; i++) for (let j = 0; j < h; j++) { x.fillStyle = shade(paint(i, j), 1 + (r() - 0.5) * grain); x.fillRect(ax + i, ay + j, 1, 1); } return [ax, ay, w, h]; },
    swatch(col) { let at = swatches.get(col); if (!at) { const [ax, ay] = take(2, 2); x.fillStyle = col; x.fillRect(ax, ay, 2, 2); swatches.set(col, at = [(ax + 1) / AW, 1 - (ay + 1) / AH]); } return at; },
  };
}
// a box of w x h x d pixels with its six painted faces, as one mesh
function skinBox(A, w, h, d, paint) {
  const g = new THREE.BoxGeometry(w * P, h * P, d * P), uv = g.attributes.uv, size = { px: [d, h], nx: [d, h], py: [w, d], ny: [w, d], pz: [w, h], nz: [w, h] };
  FACES.forEach((f, n) => {
    const [fw, fh] = size[f], [ax, ay] = A.face(fw, fh, (i, j) => paint(f, i, j));
    for (let k = n * 4; k < n * 4 + 4; k++) uv.setXY(k, (ax + uv.getX(k) * fw) / AW, 1 - (ay + (1 - uv.getY(k)) * fh) / AH);
  });
  g.clearGroups();
  const m = new THREE.Mesh(g, A.material); m.userData = { box: [w, h, d], shadow: 1 }; return m;
}
// ---------- flat coloured squares, gathered into one mesh ----------
function quads(A, name) {
  const pos = [], nor = [], uv = [], idx = [];
  const api = {
    // four corners in pixels, counter clockwise seen from outside
    add(col, a, b, c, d) {
      const v = pos.length / 3, n = new THREE.Vector3().subVectors(new THREE.Vector3(...b), new THREE.Vector3(...a)).cross(new THREE.Vector3().subVectors(new THREE.Vector3(...d), new THREE.Vector3(...a))).normalize(), at = A.swatch(col);
      for (const p of [a, b, c, d]) { pos.push(p[0] * P, p[1] * P, p[2] * P); nor.push(n.x, n.y, n.z); uv.push(at[0], at[1]); }
      idx.push(v, v + 1, v + 2, v, v + 2, v + 3);
    },
    // a small cube: centre and size in pixels
    cube(col, x, y, z, s) {
      const g = new THREE.BoxGeometry(s, s, s), p = g.attributes.position, at = (k) => [p.getX(k) + x, p.getY(k) + y, p.getZ(k) + z];
      for (let f = 0; f < 6; f++) api.add(col, at(f * 4 + 2), at(f * 4 + 3), at(f * 4 + 1), at(f * 4));
    },
    mesh() {
      const g = new THREE.BufferGeometry();
      g.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute("normal", new THREE.Float32BufferAttribute(nor, 3)); g.setAttribute("uv", new THREE.Float32BufferAttribute(uv, 2)); g.setIndex(idx);
      const m = new THREE.Mesh(g, A.material); m.name = name; return m;
    },
  };
  return api;
}
// 8 x 8 drawing on the front of the head: one letter = one pixel, "." = nothing
function drawn(A, name, rows, colours, z) {
  const q = quads(A, name);
  Object.entries(rows).forEach(([j, line]) => [...line].forEach((ch, i) => {
    if (ch === ".") return;
    const x0 = i - 4, y1 = 8 - +j;
    q.add(colours[ch], [x0, y1 - 1, z], [x0 + 1, y1 - 1, z], [x0 + 1, y1, z], [x0, y1, z]);
  }));
  return q.mesh();
}
const hide = o => { o.visible = false; o.userData.hidden = true; return o; };
const node = (parent, name, x, y, z) => { const g = new THREE.Group(); g.name = name; g.position.set(x * P, y * P, z * P); parent.add(g); return g; };
const pick = (list, i, j, k = 0) => list[Math.abs((i * 7 + j * 13 + i * j * 3 + k) % list.length)];

// ---------- the skins ----------
const DONI = {
  skin: "#eeb98e", skinD: "#d59a72", hair: ["#6a3a1c", "#4e2812", "#83512b", "#5c3117", "#3e1f0d"],
  shirt: "#f3a51d", shirtD: "#d8880f", stripe: "#fff3da", leg: "#43649e", legD: "#365283", shoe: "#2b2028",
  colours: { b: "#4a2511", W: "#ffffff", P: "#2a1710", D: "#6d1c22", M: "#a85848", T: "#fffdf2", G: "#e5716b", c: "#f0927e", l: "#a96a48", s: "#c98c6a", t: "#74c6f7" },
};
const RAKA = {
  skin: "#dd9f70", skinD: "#cd9064", stubble: "#c09078", hair: ["#1b161d", "#131015", "#241e26"],
  shirt: "#2f57ae", shirtD: "#24458f", light: "#8db0ee", button: "#eef3ff", leg: "#33323f", legD: "#282732", shoe: "#0d0c11",
  colours: { b: "#130d0d", W: "#f1ece6", P: "#170c0a", M: "#9c603a", l: "#b9784e", k: "#8a5536" },
};

const headPaint = {
  doni: (f, i, j) => {
    const C = DONI, hair = pick(C.hair, i, j);
    if (f === "py") return hair;
    if (f === "ny") return C.skinD;
    if (f === "nz") return j < 7 ? hair : C.skinD;
    if (f === "pz") return j === 0 || (j < 3 && (i === 0 || i === 7)) ? hair : j === 4 && (i === 3 || i === 4) ? C.skinD : C.skin;
    const fromFront = f === "px" ? i : 7 - i;
    if (j < 2 || (j < 5 && fromFront > 3) || (j === 5 && fromFront > 5)) return hair;
    return (j === 4 || j === 5) && fromFront === 3 ? C.skinD : C.skin;
  },
  raka: (f, i, j) => {
    const C = RAKA, hair = pick(C.hair, i, j);
    if (f === "py") return hair;
    if (f === "ny") return C.skinD;
    if (f === "nz") return j < 6 ? hair : C.skinD;
    if (f === "pz") {
      if (j === 0 || (j === 1 && (i === 0 || i === 7))) return hair;
      if ((j === 7 && (i === 2 || i === 5)) || (j === 6 && (i === 0 || i === 7))) return C.stubble;
      return C.skin;
    }
    const fromFront = f === "px" ? i : 7 - i;
    if (j < 2 || (j < 3 && fromFront > 0) || (j < 5 && fromFront > 4)) return hair;
    if ((j === 7 && fromFront === 1) || (j === 6 && fromFront === 2)) return C.stubble;
    return (j === 3 || j === 4) && fromFront === 4 ? C.skinD : C.skin;
  },
};
const bodyPaint = {
  doni: (f, i, j) => {
    const C = DONI;
    if (f === "py") return C.shirt;
    if (f === "ny") return C.leg;
    if (f === "pz" && j === 0 && (i === 3 || i === 4)) return C.skin;
    if (f === "pz" && ((j === 0 && (i === 2 || i === 5)) || (j === 1 && (i === 3 || i === 4)))) return C.shirtD;
    return j === 3 || j === 5 ? C.stripe : j === 11 ? C.shirtD : C.shirt;
  },
  raka: (f, i, j) => {
    const C = RAKA;
    if (f === "py") return C.shirt;
    if (f === "ny") return C.leg;
    if (j === 11) return "#17141c";
    if (f === "pz") {
      if (j === 0 && (i === 3 || i === 4)) return C.skin;
      if ((j === 0 && (i === 1 || i === 2 || i === 5 || i === 6)) || (j === 1 && (i === 2 || i === 5))) return C.light;
      if (i === 4 && j > 0) return j % 2 ? C.button : C.light;
      if (i === 3 && j > 0) return C.shirtD;
    }
    return C.shirt;
  },
};
const armPaint = {
  doni: (f, i, j) => f === "py" ? DONI.shirt : f === "ny" ? DONI.skinD : j === 3 || j === 5 ? DONI.stripe : j < 6 ? DONI.shirt : DONI.skin,
  raka: (f, i, j) => f === "py" ? RAKA.shirt : f === "ny" ? RAKA.skinD : j < 4 ? RAKA.shirt : j === 4 ? RAKA.shirtD : RAKA.skin,
};
const legPaint = name => (side) => (f, i, j) => {
  const C = name === "doni" ? DONI : RAKA;
  if (f === "ny") return C.shoe;
  if (f === "py") return C.leg;
  const inner = (f === "pz" && i === (side === "L" ? 0 : 3)) || (f === "nz" && i === (side === "L" ? 3 : 0));
  return j >= 10 ? C.shoe : inner ? C.legD : C.leg;
};

// ---------- faces ----------
const DONI_EYES = {
  us: { 3: ".WP..PW." }, left: { 3: ".WP..WP." }, right: { 3: ".PW..PW." }, up: { 2: "..P..P..", 3: ".WW..WW." },
  down: { 3: ".ll..ll.", 4: ".WP..PW." }, down_left: { 3: ".ll..ll.", 4: ".WP..WP." }, closed: { 3: ".bb..bb." },
};
const DONI_FACES = {
  smile: { rows: { 1: ".bb..bb.", 5: ".M....M.", 6: "..MMMM.." } },
  big_smile: { own: true, rows: { 1: ".bb..bb.", 2: ".WP..WP.", 3: ".PP..PP.", 4: "cc....cc", 5: ".MTTTTM.", 6: "..MGGM.." } },
  hope: { rows: { 1: ".bb..bb.", 5: "..TTTT..", 6: "..MMMM.." } },
  o: { own: true, rows: { 1: ".bb..bb.", 2: ".WW..WW.", 3: ".WP..PW.", 5: "...DD...", 6: "..DDDD..", 7: "...DD..." } },
  dead: { rows: { 2: ".bb..bb.", 4: ".s....s.", 6: "..MMMM.." } },
  sad: { rows: { 1: "..b..b..", 2: "bb....bb", 4: ".t......", 5: ".t......", 6: "...MM...", 7: "..M..M.." } },
  party: { own: true, rows: { 1: ".bb..bb.", 3: ".P....P.", 4: "P.P..P.P", 5: "MTTTTTTM", 6: ".MGGGGM.", 7: "..MMMM.." } },
};
// the lid is always right over the eye, under the flat brow: bored, whichever way he looks
const RAKA_EYES = {
  us: { 3: ".ll..ll.", 4: ".WP..PW." }, left: { 3: ".ll..ll.", 4: ".WP..WP." }, right: { 3: ".ll..ll.", 4: ".PW..PW." }, up: { 3: ".lP..Pl.", 4: ".WW..WW." },
  down: { 3: ".ll..ll.", 4: ".ll..ll.", 5: ".WP..PW." }, closed: { 3: ".ll..ll.", 4: ".kk..kk." },
};
const RAKA_FACES = { flat: { rows: { 2: "bbb..bbb", 6: "...MM..." } } };

// ---------- Doni's curls: the head's second layer, half a pixel out, with uneven curl pixels ----------
const SIDE = ["HHHHHHHH", "HHHHHHHH", "H.HHHHHH", "..HH.HHH", "...H.HHH", ".....HHH", ".......H"];
const SHELL = {
  front: ["HHHHHHHH", "H......H", "H......H"],
  left: SIDE, right: SIDE.map(s => [...s].reverse().join("")),
  back: ["HHHHHHHH", "HHHHHHHH", "HHHHHHHH", "HHHHHHHH", "HHHHHHHH", "HHHHHHHH", ".H.HH.H."],
  top: Array(8).fill("HHHHHHHH"),
};
// face frames: origin = top left as seen from outside, u to the right, v down, n outward (shell half width 4.5, head centre y = 4)
const FRAME = {
  front: [[-4.5, 8.5, 4.5], [1, 0, 0], [0, -1, 0], [0, 0, 1]],
  left: [[4.5, 8.5, 4.5], [0, 0, -1], [0, -1, 0], [1, 0, 0]],
  right: [[-4.5, 8.5, -4.5], [0, 0, 1], [0, -1, 0], [-1, 0, 0]],
  back: [[4.5, 8.5, -4.5], [-1, 0, 0], [0, -1, 0], [0, 0, -1]],
  top: [[-4.5, 8.5, -4.5], [1, 0, 0], [0, 0, 1], [0, 1, 0]],
};
function curls(A) {
  const q = quads(A, "hair"), k = 9 / 8, r = seeded(31);
  Object.entries(SHELL).forEach(([face, rows], f) => {
    const [o, u, v, n] = FRAME[face], has = (i, j) => rows[j]?.[i] === "H";
    rows.forEach((line, j) => [...line].forEach((ch, i) => {
      if (ch !== "H") return;
      // a curl stands out a little more here and there, never on the rim of a side, so edges stay clean
      const up = i > 0 && i < 7 && j > 0 && j < 7 && r() < 0.3 ? 0.4 : 0;
      const col = DONI.hair[Math.floor(r() * DONI.hair.length)];
      const at = (a, b, d) => [0, 1, 2].map(x => o[x] + u[x] * a * k + v[x] * b * k + n[x] * d);
      q.add(col, at(i, j + 1, up), at(i + 1, j + 1, up), at(i + 1, j, up), at(i, j, up));
      const rim = (a, b) => q.add(DONI.hair[(i + j + f) % 5], at(a[0], a[1], -0.5), at(b[0], b[1], -0.5), at(b[0], b[1], up), at(a[0], a[1], up));
      if (up || !has(i, j + 1)) rim([i, j + 1], [i + 1, j + 1]);
      if (up || !has(i + 1, j)) rim([i + 1, j + 1], [i + 1, j]);
      if (up || !has(i, j - 1)) rim([i + 1, j], [i, j]);
      if (up || !has(i - 1, j)) rim([i, j], [i, j + 1]);
    }));
  });
  for (const [x, z, c] of [[-2.8, 1.6, 2], [0.6, 2.8, 0], [2.2, -0.6, 1], [-0.8, -2.2, 3]]) q.cube(DONI.hair[c], x, 9, z, 1.1);
  return q.mesh();
}
function dust(A, name, top, front, seed) {
  const q = quads(A, "hair_dust"), r = seeded(seed), greys = ["#8a868e", "#6f6b77", "#a8a4aa"], k = name === "doni" ? 9 / 8 : 1, half = 4 * k;
  for (let n = 0; n < 16; n++) {
    const i = Math.floor(r() * 8), j = Math.floor(r() * 8), x = -half + i * k, z = -half + j * k, col = greys[n % 3];
    q.add(col, [x, top, z + k], [x + k, top, z + k], [x + k, top, z], [x, top, z]);
  }
  for (const i of [1, 2, 5]) { const x = -half + i * k, y = name === "doni" ? 8.5 : 8; q.add(greys[i % 3], [x, y - 0.5, front], [x + 0.6, y - 0.5, front], [x + 0.6, y, front], [x, y, front]); }
  for (let n = 0; n < 5; n++) q.cube(greys[n % 3], (r() - 0.5) * 6, top + 0.25, (r() - 0.5) * 6, 0.5 + r() * 0.35);
  return q.mesh();
}
// the shirt front pulled out: four clean pixel steps, built along its own +x
function shirtPull(A) {
  const g = new THREE.Group(); g.name = "shirt_pull";
  [6, 4, 3, 2].forEach((s, i) => {
    const q = quads(A, ""), at = (x, y, z) => [x, y * s / 2, z * s / 2], col = [DONI.shirt, DONI.shirtD, DONI.stripe, DONI.shirt][i], side = [DONI.shirtD, DONI.shirt, DONI.shirtD, DONI.shirtD][i];
    q.add(col, at(i + 1, -1, 1), at(i + 1, -1, -1), at(i + 1, 1, -1), at(i + 1, 1, 1));
    q.add(side, at(i, -1, 1), at(i + 1, -1, 1), at(i + 1, 1, 1), at(i, 1, 1));
    q.add(side, at(i + 1, -1, -1), at(i, -1, -1), at(i, 1, -1), at(i + 1, 1, -1));
    q.add(col, at(i, 1, 1), at(i + 1, 1, 1), at(i + 1, 1, -1), at(i, 1, -1));
    q.add(side, at(i, -1, -1), at(i + 1, -1, -1), at(i + 1, -1, 1), at(i, -1, 1));
    g.add(q.mesh());
  });
  return g;
}

export function buildMan(name) {
  const A = atlas(name === "doni" ? 5 : 9), C = name === "doni" ? DONI : RAKA;
  const root = new THREE.Group(); root.name = name;
  root.userData = { pixel: P, height: 32 * P, width: 16 * P, headY: 28 * P, pivots: { head: [0, 24 * P, 0], arm_L: [6 * P, 22 * P, 0], arm_R: [-6 * P, 22 * P, 0], leg_L: [2 * P, 12 * P, 0], leg_R: [-2 * P, 12 * P, 0] } };

  const body = node(root, "body", 0, 12, 0), chest = skinBox(A, 8, 12, 4, bodyPaint[name]); chest.position.y = 6 * P; body.add(chest);
  const head = node(root, "head", 0, 24, 0), skull = skinBox(A, 8, 8, 8, headPaint[name]); skull.position.y = 4 * P; head.add(skull);
  for (const [side, s] of [["L", 1], ["R", -1]]) {
    const arm = node(root, "arm_" + side, 6 * s, 22, 0), a = skinBox(A, 4, 12, 4, armPaint[name]); a.position.y = -4 * P; arm.add(a);
    node(arm, "hold", 0, -10, 0);
    const leg = node(root, "leg_" + side, 2 * s, 12, 0), l = skinBox(A, 4, 12, 4, legPaint(name)(side)); l.position.y = -6 * P; leg.add(l);
  }
  for (const [look, rows] of Object.entries(name === "doni" ? DONI_EYES : RAKA_EYES)) { const m = drawn(A, "eyes_" + look, rows, C.colours, 4.03); head.add(m); if (look !== "us") hide(m); }
  for (const [face, { rows, own }] of Object.entries(name === "doni" ? DONI_FACES : RAKA_FACES)) {
    const m = drawn(A, "face_" + face, rows, C.colours, 4.015); if (own) m.userData.ownEyes = 1; head.add(m); if (face !== "smile" && face !== "flat") hide(m);
  }
  if (name === "doni") {
    head.add(curls(A)); head.add(hide(dust(A, name, 8.54, 4.53, 5)));
    const pull = shirtPull(A); pull.position.set(2 * P, 8 * P, 2 * P); pull.rotation.y = -Math.PI / 2; pull.userData = { length: 4 * P }; body.add(hide(pull));
  } else head.add(hide(dust(A, name, 8.04, 4.04, 9)));
  return root;
}
