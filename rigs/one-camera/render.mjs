// Deterministic render: every frame is window.seek(t) then a screenshot; ffmpeg joins them.
//   node render.mjs [page.html] [out.mp4]      needs Playwright (npm i playwright) and ffmpeg
// The page must set window.DUR (seconds) and window.seek(t). If it also sets window.cam and window.HOLD,
// the slowest camera speed before the hold is printed: a zero there means the film stops moving.
// PLAYWRIGHT_FROM=/some/project/package.json borrows Playwright from another project.
import { createRequire } from "module";
import { mkdtempSync, rmSync } from "fs";
import { spawnSync } from "child_process";
import { tmpdir } from "os";
import { join, resolve } from "path";
import { pathToFileURL } from "url";

const require = createRequire(process.env.PLAYWRIGHT_FROM || import.meta.url);
const { chromium } = require("playwright");
const page_ = process.argv[2] || new URL("example.html", import.meta.url).pathname;
const out = process.argv[3] || "film.mp4";
const FPS = 30;

const frames = mkdtempSync(join(tmpdir(), "frames-"));
const browser = await chromium.launch({ args: ["--mute-audio", "--disable-gpu", "--disable-partial-raster", "--force-color-profile=srgb"] });
try {
  const page = await browser.newPage({ viewport: { width: 1080, height: 1920 } });
  await page.goto(pathToFileURL(resolve(page_)).href + "?render=1");
  await page.waitForFunction(() => typeof window.seek === "function");
  await page.evaluate(() => document.fonts.ready.then(() => true));
  const { dur, slowest } = await page.evaluate((fps) => {
    let slowest = null;
    if (window.cam && window.HOLD)
      for (let f = 0; f < Math.round((window.HOLD - 0.5) * fps); f++) {
        const s = window.cam.speed(f / fps);
        if (!slowest || s < slowest.speed) slowest = { speed: s, t: f / fps };
      }
    return { dur: window.DUR, slowest };
  }, FPS);
  if (slowest) console.log(`slowest camera before the hold: ${slowest.speed.toFixed(1)} px/s at ${slowest.t.toFixed(2)} s`);
  const n = Math.round(dur * FPS);
  for (let f = 0; f < n; f++) {
    await page.evaluate((t) => window.seek(t), f / FPS);
    await page.screenshot({ path: join(frames, `f${String(f).padStart(5, "0")}.png`) });
  }
  const r = spawnSync("ffmpeg", ["-y", "-v", "error", "-framerate", String(FPS), "-i", join(frames, "f%05d.png"),
    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", out], { stdio: "inherit" });
  if (r.status !== 0) throw new Error("ffmpeg failed");
  console.log(`${out}: ${n} frames`);
} finally {
  await browser.close();
  rmSync(frames, { recursive: true, force: true });
}
