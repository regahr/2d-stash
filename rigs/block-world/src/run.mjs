// node src/run.mjs stills [width]        the nine stills into stills/ (or work/small/ when width < 1080)
// node src/run.mjs at <t,t,...> [width]  single moments into work/at/
// node src/run.mjs frames <from> <to>    film pictures into work/frames/
// node src/run.mjs check                 men through each other, and margins
import fs from "fs";
import path from "path";
import { fileURLToPath } from "url";
import { chromium } from "playwright";
const src = path.dirname(fileURLToPath(import.meta.url)), top = path.dirname(src), run = path.dirname(top);
const types = { ".html": "text/html", ".js": "text/javascript", ".json": "application/json", ".svg": "image/svg+xml", ".glb": "model/gltf-binary" };
export const STILLS = [1.0, 4.4, 7.4, 10.6, 14.2, 16.6, 20.95, 23.2, 27.0];
const [mode = "stills", a, b] = process.argv.slice(2);
let w = 1080, jobs = [], out;
if (mode === "stills") { w = +(a || 1080); out = w === 1080 ? "stills" : "work/small"; jobs = STILLS.map((t, i) => [t, "s" + (i + 1) + ".png"]); if (b) { const pick = b.split(",").map(Number); jobs = pick.map(i => jobs[i - 1]); } }
if (mode === "at") { w = +(b || 540); out = "work/at"; jobs = a.split(",").map(t => [+t, "t" + (+t).toFixed(2) + ".png"]); }
// test: chosen film pictures into another folder, in the order given: node src/run.mjs test <n,n,...> [folder]
if (mode === "test") { out = b || "work/test"; for (const i of a.split(",").map(Number)) jobs.push([i / 30, "f" + String(i).padStart(4, "0") + ".png"]); }
if (mode === "frames") { out = "work/frames"; for (let i = +a; i < +b; i++) jobs.push([i / 30, "f" + String(i).padStart(4, "0") + ".png"]); }
// resume: only the film pictures that are not there yet, for at most 100 s; run again until "0 left"
if (mode === "resume") { out = "work/frames"; for (let i = 0; i < 846; i++) { const name = "f" + String(i).padStart(4, "0") + ".png"; if (!fs.existsSync(path.join(top, out, name))) jobs.push([i / 30, name]); } }
const todo = jobs.length;
if (out) fs.mkdirSync(path.join(top, out), { recursive: true });
const pages = Math.max(1, Math.min(3, Math.ceil(jobs.length / 3))), t0 = Date.now(), each = [];
const browser = await chromium.launch({ headless: true, args: ["--use-angle=metal", "--enable-gpu", "--ignore-gpu-blocklist"] });
async function open() {
  const page = await browser.newPage({ viewport: { width: w, height: Math.round(w * 16 / 9) } });
  page.on("pageerror", e => { console.log("page error:", e.stack || e.message); process.exitCode = 1; });
  page.on("console", m => { if (m.type() === "error") console.log("page:", m.text().slice(0, 600)); });
  await page.route("http://app.local/**", r => {
    const p = decodeURIComponent(new URL(r.request().url()).pathname);
    let f = path.join(src, p);
    if (p.startsWith("/glb/")) f = [top, ...["world3", "world2", "world"].map(d => path.join(run, d))].map(d => path.join(d, p)).find(g => fs.existsSync(g)) || f;
    if (!f.startsWith(run) || !fs.existsSync(f)) return r.fulfill({ status: 404, body: "" });
    r.fulfill({ body: fs.readFileSync(f), contentType: types[path.extname(f)] || "application/octet-stream" });
  });
  await page.goto("http://app.local/index.html?w=" + w);
  await page.waitForFunction(() => window.film, null, { timeout: 60000 });
  return page;
}
if (mode === "shapes") {          // make the film's own shapes and save them in glb/
  const page = await open(); fs.mkdirSync(path.join(top, "glb"), { recursive: true });
  const files = await page.evaluate(() => import("./job-shapes.js").then(m => m.build()));
  for (const [name, data] of Object.entries(files)) { fs.writeFileSync(path.join(top, "glb", name + ".glb"), Buffer.from(data, "base64")); console.log(name, Buffer.from(data, "base64").length, "bytes"); }
} else if (mode === "used") {          // every shape drawn in the whole film that did not come from a file, and every file loaded
  const page = await open(), files = new Set(); page.on("request", r => { if (r.url().includes("/glb/")) files.add(r.url()); });
  const times = []; for (let i = 0; i < 282; i++) times.push(i / 10);
  const made = await page.evaluate(ts => window.film.shapes(ts), times);
  const glb = (await page.evaluate(() => performance.getEntriesByType("resource").map(e => e.name))).concat([...files]).filter(u => u.includes("/glb/"));
  console.log(JSON.stringify({ made, glb: [...new Set(glb.map(u => u.split("/glb/")[1]))].sort().map(n => n + " <- " + [top, ...["world3", "world2", "world"].map(d => path.join(run, d))].find(d => fs.existsSync(path.join(d, "glb", n))).split("/").pop()) }, null, 1));
} else if (mode === "same") {
  const page = await open(); fs.mkdirSync(path.join(top, "work", "same"), { recursive: true });
  for (const [i, t] of STILLS.entries()) { if (i === 5) continue; const r = await page.evaluate(([t, l]) => window.film.cut(t, l), [t, String(i + 1)]);
    for (const [who, url] of Object.entries(r)) fs.writeFileSync(path.join(top, "work", "same", who + (i + 1) + ".png"), Buffer.from(url.split(",")[1], "base64")); }
} else if (mode === "check") {
  fs.mkdirSync(path.join(top, "work"), { recursive: true });
  const page = await open();
  fs.writeFileSync(path.join(top, "work", "overlap.json"), JSON.stringify(await page.evaluate(() => window.film.check())));
  const times = []; for (let i = 0; i < 56; i++) times.push(i / 10); for (let i = 88; i < 116; i++) times.push(i / 10); for (let i = 117; i < 148; i++) times.push(i / 10); for (let i = 188; i < 282; i++) times.push(i / 10);
  fs.writeFileSync(path.join(top, "work", "edges.json"), JSON.stringify(await page.evaluate(ts => window.film.edges(ts), times)));
} else {
  await Promise.all(Array.from({ length: pages }, async (_, k) => {
    const part = mode === "frames" || mode === "resume" ? jobs.slice(Math.floor(k * jobs.length / pages), Math.floor((k + 1) * jobs.length / pages)) : jobs.filter((_, i) => i % pages === k);
    if (!part.length) return;
    const page = await open();
    for (const [t, name] of part) {
      if (mode === "resume" && Date.now() - t0 > 100000) break;
      const s = Date.now(), res = await page.evaluate(n => window.film.draw(n, true), t);
      const file = path.join(top, out, name); fs.writeFileSync(file + ".part", Buffer.from(res.url.split(",")[1], "base64")); fs.renameSync(file + ".part", file);          // a stop never leaves half a picture
      each.push([name, Date.now() - s]);
    }
    await page.close();
  }));
}
await browser.close();
console.log(each.length, "pictures in", ((Date.now() - t0) / 1000).toFixed(1), "s on", pages, "pages;", todo - each.length, "left");
