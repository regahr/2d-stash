// The film's only door to the world: load a .glb and put the plan's look back on it.
import * as THREE from "three";
import { GLTFLoader } from "./lib/GLTFLoader.js";

export const VERT = `attribute vec3 color; attribute vec3 _gn; attribute float _emit; varying vec3 vc, wn, wf, wp; varying float ve; varying vec2 vuv;
  void main(){ vc = color; ve = _emit; vuv = uv;
    vec4 w = modelMatrix * vec4(position, 1.0); wp = w.xyz;
    wf = normalize(mat3(modelMatrix) * normal);
    wn = dot(_gn, _gn) > 0.01 ? normalize(mat3(modelMatrix) * _gn) : wf;
    gl_Position = projectionMatrix * viewMatrix * w; }`;
export const FRAG = `uniform vec3 sun, sunCol, amb, pPos, pCol; uniform float pR; uniform sampler2D px; varying vec3 vc, wn, wf, wp; varying float ve; varying vec2 vuv;
  void main(){ vec3 t = vc * texture2D(px, vuv).rgb;
    vec3 f = normalize(wf);
    if (ve > 0.0) { gl_FragColor = vec4(t * ve * (0.9 + 0.1 * f.z + 0.08 * f.y), 1.0); }
    else {
      float d = max(dot(normalize(wn), sun), 0.0), df = max(dot(f, sun), 0.0);
      vec3 L = pPos - wp; float r = length(L); L /= r;
      float p = max(dot(f, L) * 0.75 + 0.25, 0.0) / (1.0 + (r / pR) * (r / pR) * (r / pR));
      vec3 c = t * (amb + sunCol * (0.75 * d + 0.25 * df)) + (t * 0.7 + 0.06) * pCol * p;
      gl_FragColor = vec4(c, 1.0);
    }
    #include <colorspace_fragment>
  }`;

// o: { sun, sunCol, sunK, amb, pLocal (point light, in the model's own units), pCol, pK, pR }
export function setLight(root, o = {}) {
  const local = new THREE.Vector3(...(o.pLocal || [0, 0, 0])), scale = new THREE.Vector3();
  root.traverse(m => {
    if (!m.userData.voxel || !m.isMesh) return;
    const u = m.material.uniforms;
    u.sun.value.set(...(o.sun || [-0.5, 0.6, 0.6])).normalize(); u.sunCol.value.set(o.sunCol || "#fff4e6").multiplyScalar(o.sunK ?? 1);
    u.amb.value.set(o.amb || "#46414e"); u.pCol.value.set(o.pCol || "#000000").multiplyScalar(o.pK ?? 1);
    m.onBeforeRender = () => { u.pPos.value.copy(local).applyMatrix4(root.matrixWorld); u.pR.value = (o.pR || 1) * root.getWorldScale(scale).x; };
  });
}

const loader = new GLTFLoader();
export async function load(url) {
  const gltf = await loader.loadAsync(url);
  const root = gltf.scene.children[0], mats = new Map();
  root.traverse(o => {
    if (o.userData.name) o.name = o.userData.name;          // the loader renames twins (left and right); put the real name back
    if (o.userData.hidden) o.visible = false;
    if (!o.isMesh) return;
    o.geometry.userData.file = url;
    const m = o.material;
    if (o.userData.voxel) {
      const a = o.geometry.attributes, n = a.position.count;
      if (!a._gn) o.geometry.setAttribute("_gn", new THREE.BufferAttribute(new Float32Array(n * 3), 3));
      if (!a._emit) o.geometry.setAttribute("_emit", new THREE.BufferAttribute(new Float32Array(n), 1));
      o.material = new THREE.ShaderMaterial({ vertexShader: VERT, fragmentShader: FRAG, uniforms: {
        sun: { value: new THREE.Vector3() }, sunCol: { value: new THREE.Color() }, amb: { value: new THREE.Color() }, pPos: { value: new THREE.Vector3() },
        pCol: { value: new THREE.Color() }, pR: { value: 1 }, px: { value: m.map } } });
      return;
    }
    let nm = mats.get(m);
    if (!nm) {
      if (m.isMeshStandardMaterial) nm = new THREE.MeshLambertMaterial({ map: m.map, color: m.color, transparent: m.transparent, opacity: m.opacity, depthWrite: !m.transparent });
      else { nm = m; nm.fog = false; if (m.userData.emit) m.color.multiplyScalar(m.userData.emit); }
      mats.set(m, nm);
    }
    o.material = nm;
    if (o.userData.shadow) o.castShadow = o.receiveShadow = true;
    else if (o.userData.receive) o.receiveShadow = true;          // floor tiles: they take a shadow and throw none
  });
  setLight(root, root.userData.light);
  return root;
}

// ---------- moving a loaded man (only turns and shows nodes, makes no shape) ----------
const V = a => new THREE.Vector3(...a);
const basisQ = (x, y, z) => new THREE.Quaternion().setFromRotationMatrix(new THREE.Matrix4().makeBasis(x, y, z));
export const node = (root, path) => path.split("/").reduce((o, n) => o && o.getObjectByName(n), root);

// put the head centre at a point: x, y, z, s (size), turn (tip in the picture plane)
export function placeHead(man, { x = 0, y = 0, z = 0, s = 1, turn = 0 }) {
  man.scale.setScalar(s); man.rotation.set(0, 0, turn);
  const h = man.userData.headY * s; man.position.set(x + Math.sin(turn) * h, y - Math.cos(turn) * h, z);
}
// head turn is measured against the man, not against his turned chest
export function turnBodyHead(man, { yaw = 0, pitch = 0, roll = 0, twist = 0, lean = 0, side = false }) {
  const body = node(man, "body"), head = node(man, "head");
  body.rotation.set(0, yaw * 0.35 + twist, lean);
  const want = new THREE.Quaternion().setFromEuler(new THREE.Euler(pitch, yaw, roll, side ? "YXZ" : "XYZ"));
  head.quaternion.copy(body.quaternion.clone().invert().multiply(want));
}
export function showHand(man, side, shape) {
  const h = node(man, "arm_" + side + "/hand");
  for (const c of h.children) if (c.name.startsWith("hand_")) c.visible = c.name === "hand_" + shape;
}
// spec from hands.json: { wrist, pole, f, n, screen } measured from the shoulder, in the man's own units
export function poseArm(man, side, spec, shape) {
  const arm = node(man, "arm_" + side), fore = node(arm, "fore"), hand = node(fore, "hand"), { upper: U, fore: F } = man.userData.arm;
  const W = V(spec.wrist), d = W.clone(); let l = d.length();
  if (l > (U + F) * 0.999) { l = (U + F) * 0.999; d.setLength(l); W.copy(d); }
  d.normalize();
  const a = (U * U - F * F + l * l) / (2 * l), h = Math.sqrt(Math.max(0, U * U - a * a));
  const q = V(spec.pole); q.addScaledVector(d, -q.dot(d)).normalize();
  const E = d.clone().multiplyScalar(a).addScaledVector(q, h);
  const limb = (dir, front) => {   // a limb hangs along -y with its front on +z
    const y = dir.clone().normalize().negate(), z = front.clone().addScaledVector(y, -front.dot(y));
    if (z.length() < 0.05) z.set(1, 0, 0).addScaledVector(y, -y.x);
    z.normalize(); return basisQ(y.clone().cross(z), y, z);
  };
  const f = V(spec.f).normalize(), n = V(spec.n).normalize(); n.addScaledVector(f, -n.dot(f)).normalize();
  const uq = limb(E, new THREE.Vector3(0, 0, 1)), fq = limb(W.clone().sub(E), n);
  let hq = basisQ(f.clone().cross(n), f, n);
  if (shape === "grip" && spec.screen) {   // the grip is turned so that the screen faces exactly where it should
    const S = V(spec.screen).normalize(), Up = new THREE.Vector3(0, 1, 0).addScaledVector(S, -S.y).normalize();
    const phone = basisQ(Up.clone().cross(S), Up, S), at = node(hand, "hand_grip/phone_at");
    hq = phone.multiply(at.quaternion.clone().invert());
  }
  arm.quaternion.copy(uq); fore.quaternion.copy(uq.clone().invert().multiply(fq)); hand.quaternion.copy(fq.clone().invert().multiply(hq));
  if (shape) showHand(man, side, shape);
}
// f: { mouth: "smile" | "o" | "dead", pupil: [dx, dy], lookUp, closed, sink }
export function setFace(man, f = {}) {
  const head = node(man, "head"), get = n => head.getObjectByName(n);
  const home = n => { const o = get(n); if (o) o.userData.home ||= o.position.clone(); return o; };
  for (const m of ["smile", "o", "dead"]) { const o = get("mouth_" + m); if (o) o.visible = (f.mouth || "smile") === m; }
  for (const s of ["L", "R"]) {
    const [px, py] = f.pupil || [0, 0], p = home("pupil_" + s);
    p.position.copy(p.userData.home); if (f.pupil) { p.position.x += px - (man.userData.pupilRest || 0); p.position.y += py; }
    for (const n of ["eye_white_", "pupil_"]) get(n + s).visible = !f.lookUp && !f.closed;
    const lid = get("lid_" + s); if (man.userData.lids) lid.visible = !f.lookUp && !f.closed;
    lid.scale.y = s === "L" && f.sink ? 1 + f.sink / 0.16 : 1;
    get("closed_" + s).visible = !!f.closed;
    const b = home("brow_" + s); b.position.y = b.userData.home.y + (f.lookUp && man.userData.lids ? 0.12 : 0);
    const up = home("pupil_up_" + s); up.position.copy(up.userData.home); if (f.pupil) up.position.x += px;
  }
  get("eyes_up").visible = !!f.lookUp;
}

// the washing line at another width (posts, rope and shirts move; the shirts grow the way the plan drew them)
export function setLineWidth(line, w) {
  const size = v => Math.min(1.25, v / 3 / 0.86), k = size(w) / size(2.4);
  node(line, "post_L").position.x = -w / 2; node(line, "post_R").position.x = w / 2; node(line, "rope").scale.x = w / 2.4;
  for (let c = 0; c < 3; c++) { const s = node(line, "shirt_" + c); s.position.x = -w / 2 + w / 3 * (c + 0.5); s.scale.setScalar(k); }
}
