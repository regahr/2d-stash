// Own post-processing on three.js render targets: MSAA HDR buffer, mip-chain bloom, screen-space rim light,
// depth-of-field style blur of the backdrop, highlight roll-off, vignette, colour grade, shake blur.
import * as THREE from "three";
import { W, H } from "./kit.js";

const quadCam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1);
const quad = new THREE.Mesh(new THREE.PlaneGeometry(2, 2));
const quadScene = new THREE.Scene(); quadScene.add(quad);
const VS = `varying vec2 v; void main(){ v = uv; gl_Position = vec4(position.xy, 0.0, 1.0); }`;
const sh = (fs, uniforms) => new THREE.ShaderMaterial({ vertexShader: VS, fragmentShader: "varying vec2 v;\n" + fs, uniforms, depthTest: false, depthWrite: false });
// targets are made once and used again for every picture (the film draws hundreds in one page)
let frameNo = 0; const pool = new Map();
const rt = (w, h, o = {}) => { const key = w + "x" + h + ":" + (o.samples || 0); let p = pool.get(key); if (!p) pool.set(key, p = { list: [], n: 0, f: -1 });
  if (p.f !== frameNo) { p.f = frameNo; p.n = 0; } return p.list[p.n++] ||= new THREE.WebGLRenderTarget(w, h, { type: THREE.HalfFloatType, ...o }); };
const white = new THREE.MeshBasicMaterial({ color: "#ffffff", fog: false });
const black = new THREE.MeshBasicMaterial({ color: "#000000", fog: false });
let comp = null;
// shadows on the floor: the men flattened along the sun onto it (soft), and a tight dark patch under each foot
const flatM = new THREE.MeshBasicMaterial({ color: "#000000", fog: false, side: THREE.DoubleSide });
let footM = null; const footG = new THREE.PlaneGeometry(1, 1), footScene = new THREE.Scene(), feet = [];
const shadeM = sh(`uniform sampler2D s, f; uniform float shCast, shFoot;
  void main(){ float a = (1.0 - texture2D(s, v).r) * shCast, b = (1.0 - texture2D(f, v).r) * shFoot; float k = 1.0 - (1.0 - a) * (1.0 - b);
    gl_FragColor = vec4(mix(vec3(1.0), vec3(0.10, 0.05, 0.16), k), 1.0); }`, { s: { value: null }, f: { value: null }, shCast: { value: 0 }, shFoot: { value: 0 } });
shadeM.blending = THREE.CustomBlending; shadeM.blendSrc = THREE.DstColorFactor; shadeM.blendDst = THREE.ZeroFactor;
function floorShadows(r, o, cam, W, H, main) {
  const { floor, dir: [lx, ly, lz], cast, foot } = o.shadow, h = floor + 0.02, K = W / 1080;
  const P = new THREE.Matrix4().set(1, -lx / ly, 0, h * lx / ly, 0, 0, 0, h, 0, -lz / ly, 1, h * lz / ly, 0, 0, 0, 1);
  const white0 = r.getClearColor(new THREE.Color()), a0 = r.getClearAlpha(); r.setClearColor("#ffffff", 1);
  const s = rt(W / 2, H / 2); r.setRenderTarget(s); r.clear();
  for (const sc of o.chars) {
    sc.updateMatrixWorld(true); sc.matrixAutoUpdate = false; sc.matrix.copy(P); sc.updateMatrixWorld(true);
    sc.overrideMaterial = flatM; r.render(sc, cam); sc.overrideMaterial = null;
    sc.matrix.identity(); sc.matrixAutoUpdate = true; sc.updateMatrixWorld(true);
  }
  const soft = blur(r, s.texture, W / 4, H / 4, 2);
  if (!footM) { const c = document.createElement("canvas"); c.width = c.height = 128; const x = c.getContext("2d"), g = x.createRadialGradient(64, 64, 0, 64, 64, 64);
    g.addColorStop(0, "rgba(0,0,0,1)"); g.addColorStop(0.45, "rgba(0,0,0,0.75)"); g.addColorStop(1, "rgba(0,0,0,0)"); x.fillStyle = g; x.fillRect(0, 0, 128, 128);
    footM = new THREE.CanvasTexture(c); }
  const men = []; for (const sc of o.chars) sc.traverseVisible(m => { if (m.userData.kind) men.push(m); });
  let n = 0; const box3 = new THREE.Box3(), mid = new THREE.Vector3(), size = new THREE.Vector3();
  for (const man of men) for (const name of ["leg_L", "leg_R"]) {
    const leg = man.getObjectByName(name); if (!leg) continue; box3.setFromObject(leg); box3.getCenter(mid); box3.getSize(size);
    const k = 1 - Math.max(0, box3.min.y - floor) / 1.6; if (k <= 0) continue;
    let p = feet[n]; if (!p) { p = new THREE.Mesh(footG, new THREE.MeshBasicMaterial({ map: footM, transparent: true, depthWrite: false, depthTest: false, fog: false })); p.rotation.x = -Math.PI / 2; feet.push(p); footScene.add(p); }
    p.visible = true; p.material.opacity = k; p.position.set(mid.x, h, mid.z); const d = size.x * ((o.shadow.size || 1.9) + (1 - k)); p.scale.set(d, d * (o.shadow.deep || 1.25), 1); n++;
  }
  for (let i = n; i < feet.length; i++) feet[i].visible = false;
  const f = rt(W / 2, H / 2); r.setRenderTarget(f); r.clear(); r.render(footScene, cam);
  r.setClearColor(white0, a0);
  shadeM.uniforms.s.value = soft; shadeM.uniforms.f.value = f.texture; shadeM.uniforms.shCast.value = cast; shadeM.uniforms.shFoot.value = foot;
  r.setRenderTarget(main); pass(r, shadeM, main);
}
function pass(r, mat, target) { quad.material = mat; r.setRenderTarget(target); r.render(quadScene, quadCam); }

const blurM = sh(`uniform sampler2D t; uniform vec2 d;
  void main(){ vec3 c = texture2D(t, v).rgb * 0.227; 
    c += (texture2D(t, v + d*1.385).rgb + texture2D(t, v - d*1.385).rgb) * 0.316;
    c += (texture2D(t, v + d*3.231).rgb + texture2D(t, v - d*3.231).rgb) * 0.0705;
    gl_FragColor = vec4(c, 1.0); }`, { t: { value: null }, d: { value: new THREE.Vector2() } });
const copyM = sh(`uniform sampler2D t; void main(){ gl_FragColor = vec4(texture2D(t, v).rgb, 1.0); }`, { t: { value: null } });
const brightM = sh(`uniform sampler2D t; uniform float th;
  void main(){ vec3 c = texture2D(t, v).rgb; float m = max(c.r, max(c.g, c.b));
    gl_FragColor = vec4(c * max(0.0, m - th) / max(m, 0.001), 1.0); }`, { t: { value: null }, th: { value: 1.0 } });

let BK = 1;
function blur(r, src, w, h, radius) {
  const a = rt(w, h), b = rt(w, h);
  copyM.uniforms.t.value = src; pass(r, copyM, a);
  for (const k of [BK, radius * BK]) {
    blurM.uniforms.t.value = a.texture; blurM.uniforms.d.value.set(k / w, 0); pass(r, blurM, b);
    blurM.uniforms.t.value = b.texture; blurM.uniforms.d.value.set(0, k / h); pass(r, blurM, a);
  }
  return a.texture;
}

// o: { back: [scene], backBlur, scenes: [scene], chars: [scene], cam, bloom, th, rim, rimCol, red, shake, vig }
export function draw(r, o) {
  const cam = o.cam, W = o.w || 1080, H = o.h || 1920, K = W / 1080; frameNo++;
  r.autoClear = false; BK = K;
  const back = rt(W, H, { samples: 4 });
  r.setRenderTarget(back); r.clear();
  for (const s of o.back || []) r.render(s, cam);
  let backTex = back.texture;
  if (o.backBlur) { BK = K * (o.backStep ?? 1); backTex = blur(r, back.texture, W / 2, H / 2, o.backBlur); BK = K; }          // backStep < 1: a tighter, sharper blur
  const main = rt(W, H, { samples: 4 });
  r.setRenderTarget(main); r.clear();
  copyM.uniforms.t.value = backTex; pass(r, copyM, main);
  r.setRenderTarget(main); r.clearDepth();
  for (const s of o.scenes || []) r.render(s, cam);
  if (o.shadow) floorShadows(r, o, cam, W, H, main);
  r.setRenderTarget(main);
  for (const s of o.chars || []) r.render(s, cam);

  if (o.front) { r.setRenderTarget(main); r.clearDepth(); for (const s of o.front) r.render(s, cam); }   // what passes in front of everything
  const mask = rt(W, H, { samples: 2 });
  r.setRenderTarget(mask); r.clear();
  for (const s of o.occ || []) { s.overrideMaterial = black; r.render(s, cam); s.overrideMaterial = null; }
  for (const s of o.chars || []) { s.overrideMaterial = white; r.render(s, cam); s.overrideMaterial = null; }

  for (const s of o.front || []) { s.overrideMaterial = black; r.render(s, cam); s.overrideMaterial = null; }
  brightM.uniforms.t.value = main.texture; brightM.uniforms.th.value = o.th ?? 0.92;
  const br = rt(W / 2, H / 2); pass(r, brightM, br);
  const levels = []; let src = br.texture;
  for (let i = 0, w = W / 4, h = H / 4; i < 5; i++, w = Math.round(w / 2), h = Math.round(h / 2)) { src = blur(r, src, w, h, 2); levels.push(src); }

  comp ||= sh(`uniform sampler2D t, m, b0, b1, b2, b3, b4; uniform float bloom, rim, red, shake, vig; uniform vec3 rimCol;
    vec3 roll(vec3 c){ return mix(c, 0.78 + 0.22 * (1.0 - exp(-(c - 0.78) / 0.34)), step(vec3(0.78), c)); }
    void main(){
      vec2 px = vec2(1.0/1080.0, 1.0/1920.0);
      vec3 c = texture2D(t, v).rgb; float mk = texture2D(m, v).r;
      if (shake > 0.0) {
        vec3 s = vec3(0.0); for (int i = 0; i < 9; i++) { float k = float(i) / 8.0 - 0.5; s += texture2D(t, v + vec2(k * 34.0, k * 20.0) * px).rgb; }
        c = mix(c, s / 9.0, shake * (1.0 - mk) + 0.12 * shake);
      }
      if (rim > 0.0 && mk > 0.0) {          // gold light that spills over the edge of hair, shoulders and arms, strongest from above
        float e = 0.0;
        for (int i = 0; i < 11; i++) {
          float a = -0.5 + 4.14159 * float(i) / 10.0; vec2 d = vec2(cos(a), sin(a)) * px;
          float k = 0.0;
          for (int j = 1; j <= 10; j++) { float r = float(j) * 3.0; k += (1.0 - texture2D(m, v + d * r).r) * (11.0 - float(j)) / 55.0; }
          e = max(e, min(1.0, k * 1.15) * (0.38 + 0.62 * max(0.0, sin(a))));
        }
        c += rimCol * rim * mk * e * e * (c * 2.4 + 0.16);
      }
      vec3 bl = texture2D(b0, v).rgb * 0.9 + texture2D(b1, v).rgb * 0.8 + texture2D(b2, v).rgb * 0.75 + texture2D(b3, v).rgb * 0.65 + texture2D(b4, v).rgb * 0.5;
      c += bl * bloom * (1.0 - 0.65 * mk);
      if (red > 0.0) {
        float l = dot(c, vec3(0.3, 0.55, 0.15));
        vec3 rc = vec3(c.r * 1.12 + l * 0.35, c.g * 0.5, c.b * 0.45);
        c = mix(c, rc, red * (1.0 - 0.6 * mk));
      }
      vec2 q = (v - 0.5) * vec2(0.9, 1.15);
      float lum = dot(c, vec3(0.3, 0.55, 0.15));
      c = mix(c * vec3(0.9, 0.92, 1.12), c * vec3(1.03, 1.0, 0.97), smoothstep(0.02, 0.3, lum));          // shade leans cool, light warm
      c *= mix(vec3(1.0), vec3(0.4, 0.4, 0.62), min(1.0, vig * 1.5) * smoothstep(0.14, 0.6, dot(q, q) * 1.5));
      gl_FragColor = vec4(roll(c), 1.0);
      #include <colorspace_fragment>
      gl_FragColor.rgb += (fract(sin(dot(v, vec2(12.9898, 78.233))) * 43758.5453) - 0.5) / 255.0;
    }`, { t: { value: null }, m: { value: null }, b0: { value: null }, b1: { value: null }, b2: { value: null }, b3: { value: null }, b4: { value: null },
    bloom: { value: 0 }, rim: { value: 0 }, rimCol: { value: new THREE.Color() }, red: { value: 0 }, shake: { value: 0 }, vig: { value: 0 } });
  const u = comp.uniforms; u.t.value = main.texture; u.m.value = mask.texture; levels.forEach((l, i) => u["b" + i].value = l);
  u.bloom.value = o.bloom ?? 0.35; u.rim.value = o.rim ?? 0; u.rimCol.value.set(o.rimCol || "#ffb43a"); u.red.value = o.red ?? 0; u.shake.value = o.shake ?? 0; u.vig.value = o.vig ?? 0.35;
  pass(r, comp, null);
}
