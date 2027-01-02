// How the two men act. Arms and legs turn only at shoulder and hip, as stiff boxes. Nothing else bends.
// "man" is a loaded doni.glb or raka.glb. L = the man's own left.
import * as THREE from "three";

const V = a => Array.isArray(a) ? new THREE.Vector3(...a) : a.clone();
const DOWN = new THREE.Vector3(0, -1, 0);
const part = (man, name) => man.getObjectByName(name);

// the arm's free end goes along "direction" (in the man's own space: x = his left, y = up, z = his front); roll = turn about itself
export function pointArm(man, side, direction, roll = 0) {
  const d = V(direction).normalize();
  part(man, "arm_" + side).quaternion.setFromUnitVectors(DOWN, d).premultiply(new THREE.Quaternion().setFromAxisAngle(d, roll));
}
// the same, but "direction" is given in the world (the man's turn and lean are taken out)
export function pointArmAt(man, side, worldDirection, roll = 0) {
  man.updateWorldMatrix(true, false);
  pointArm(man, side, V(worldDirection).applyQuaternion(man.getWorldQuaternion(new THREE.Quaternion()).invert()), roll);
}
// where the flat end of an arm is, in the world
export function armEnd(man, side) { man.updateMatrixWorld(true); return part(man, "arm_" + side).getObjectByName("hold").getWorldPosition(new THREE.Vector3()); }
export function pointLeg(man, side, forward = 0, out = 0) { part(man, "leg_" + side).rotation.set(-forward, 0, side === "L" ? out : -out); }

function eyes(man) {
  const head = part(man, "head"), face = head.children.find(c => c.name.startsWith("face_") && c.visible);
  const look = man.userData.blink ? "closed" : man.userData.look || "us";
  for (const c of head.children) if (c.name.startsWith("eyes_")) c.visible = c.name === "eyes_" + look && (man.userData.blink || !face?.userData.ownEyes);
}
// Doni: smile, big_smile, hope, o, dead, sad, party. Raka: flat. Every look is swapped hard.
export function setFace(man, name) {
  for (const c of part(man, "head").children) if (c.name.startsWith("face_")) c.visible = c.name === "face_" + name;
  eyes(man);
}
// us, left, right, up, down (the man's own left and right); Doni also down_left
export function look(man, direction) { man.userData.look = direction; eyes(man); }
// for smile, hope, dead, sad and flat; big_smile, o and party have eyes drawn into the look, so blink with smile first
export function blink(man, shut = true) { man.userData.blink = shut; eyes(man); }
export function turnHead(man, yaw = 0, pitch = 0, roll = 0) { part(man, "head").rotation.set(pitch, yaw, roll, "YXZ"); }
// an item sits at the end of the arm box. toward = world turn of the item (its front stays readable), lift = from the arm's end, in the world
export function holdItem(man, side, item, { scale = 1, toward = [0, 0, 0], lift = [0, 0.5, 0.2] } = {}) {
  man.updateMatrixWorld(true);
  const hold = part(man, "arm_" + side).getObjectByName("hold"), end = hold.getWorldPosition(new THREE.Vector3()), k = man.getWorldScale(new THREE.Vector3()).x;
  hold.add(item);
  item.position.copy(hold.worldToLocal(end.addScaledVector(V(lift), k)));
  item.quaternion.copy(hold.getWorldQuaternion(new THREE.Quaternion()).invert().multiply(new THREE.Quaternion().setFromEuler(new THREE.Euler(...toward))));
  item.scale.setScalar(scale);
}
