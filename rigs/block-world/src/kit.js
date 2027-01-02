// Shared stage helpers: shift-lens camera so plane units match the picture, seeded random, small canvases.
import * as THREE from "three";
export const W = 1080, H = 1920;
export function lens(fov, lift) {   // looks straight ahead from height `lift`; plane z=0 still fills the frame
  const D = 5 / Math.tan(THREE.MathUtils.degToRad(fov / 2));
  const cam = new THREE.PerspectiveCamera(fov, W / H, 0.5, 400);
  cam.position.set(0, lift, D); cam.updateProjectionMatrix();
  cam.projectionMatrix.elements[9] = -cam.projectionMatrix.elements[5] * lift / D;
  cam.projectionMatrixInverse.copy(cam.projectionMatrix).invert();
  return { cam, D, lift };
}
// a group whose local x,y are picture-plane units although it stands at depth z
export function depth(L, z, parent) {
  const g = new THREE.Group(), k = (L.D - z) / L.D;
  g.position.set(0, L.lift * (1 - k), z); g.scale.setScalar(k); parent.add(g); return g;
}
export function seeded(s = 7) { return () => ((s = (s * 16807) % 2147483647) / 2147483647); }
export function canvas(w, h = w) { const c = document.createElement("canvas"); c.width = w; c.height = h; return [c, c.getContext("2d")]; }
export function blob(alpha = 0.45) {   // soft contact shadow
  const [c, x] = canvas(128); const g = x.createRadialGradient(64, 64, 0, 64, 64, 64);
  g.addColorStop(0, `rgba(0,0,0,${alpha})`); g.addColorStop(0.6, `rgba(0,0,0,${alpha * 0.55})`); g.addColorStop(1, "rgba(0,0,0,0)");
  x.fillStyle = g; x.fillRect(0, 0, 128, 128);
  return new THREE.MeshBasicMaterial({ map: new THREE.CanvasTexture(c), transparent: true, depthWrite: false });
}
export function contact(parent, m, x, y, z, w, d) {
  const p = new THREE.Mesh(new THREE.PlaneGeometry(w, d), m); p.rotation.x = -Math.PI / 2; p.position.set(x, y + 0.012, z); parent.add(p); return p;
}
// stretch a unit-height object (its axis = +y, centred) from a to b
export function span(o, a, b, extra = 0) {
  const A = new THREE.Vector3(...a), B = new THREE.Vector3(...b), d = B.clone().sub(A), len = d.length();
  o.position.copy(A).add(B).multiplyScalar(0.5); o.scale.y = len + extra;
  o.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), d.normalize());
}
// a small slow camera move: slides sideways and comes a little closer; plane z=0 stays centred
export function move(L, t, amp = 0.55) {
  const k = Math.max(0, Math.min(1, t / 4)), e = k * 0.6 + 0.4 * k * k * (3 - 2 * k), x = -amp + 2 * amp * e, d = L.D - 0.7 * e, p = L.cam.projectionMatrix.elements;
  L.cam.position.set(x, L.lift, d); p[8] = -p[0] * x / d; p[9] = -p[5] * L.lift / d;
  L.cam.projectionMatrixInverse.copy(L.cam.projectionMatrix).invert();
  return { x, d };
}
// put the falling cup nearer the camera (in front of the desk) while it covers the same spot of the picture
export function front(o, c, L, z0, dz) { const z = z0 + c.front * dz, k = (L.D - z) / (L.D - z0); o.position.set(c.x * k, L.lift + (c.y - L.lift) * k, z); o.scale.setScalar(k); o.rotation.z = c.a; }
// making-step pictures: ?step=1..4 (4 = finished); step 1 looks at the scene from the side
export const STEPNO = +(new URLSearchParams(location.search).get("step") || 4);
export function side(L, az = 0.55, el = 0.3, dist = 1.04) {
  const c = L.cam, d = L.D * dist, y = -0.3;
  c.position.set(Math.sin(az) * Math.cos(el) * d, y + Math.sin(el) * d, Math.cos(az) * Math.cos(el) * d); c.lookAt(0, y, -0.4); c.updateProjectionMatrix();
}
