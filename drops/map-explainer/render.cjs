#!/usr/bin/env node
/* Map explainer renderer · @fuckscales
 *
 *   node render.cjs                       -> out/video.mp4 (whole film)
 *   node render.cjs --stills 1,4,8,12     -> out/sheet.jpg (contact sheet with timestamps)
 *   node render.cjs --still 12.5          -> out/still_12.5.jpg (one full-size frame)
 *   node render.cjs --from 10 --to 16     -> out/part.mp4 (a slice, for quick checks)
 *
 * Needs: Node 18+, ffmpeg on PATH, Playwright with Chromium
 *   (npm i playwright && npx playwright install chromium)
 */
const fs = require("fs");
const path = require("path");
const { spawn } = require("child_process");

let chromium;
try { ({ chromium } = require("playwright")); }
catch (e) {
  console.error("Playwright is missing. In this folder run:\n  npm i playwright\n  npx playwright install chromium");
  process.exit(1);
}

const args = process.argv.slice(2);
const opt = (name, def) => { const i = args.indexOf("--" + name); return i > -1 ? args[i + 1] : def; };
const has = (name) => args.includes("--" + name);
const here = __dirname;
const outDir = path.join(here, "out");
fs.mkdirSync(outDir, { recursive: true });

function ffmpeg(argv) {
  const p = spawn("ffmpeg", argv, { stdio: ["pipe", "ignore", "pipe"] });
  let err = "";
  p.stderr.on("data", (d) => { err += d; if (err.length > 20000) err = err.slice(-20000); });
  p.on("error", () => { console.error("ffmpeg not found. Install it and make sure it is on the PATH."); process.exit(1); });
  p.done = new Promise((res, rej) => p.on("close", (code) => (code === 0 ? res() : rej(new Error("ffmpeg failed:\n" + err.slice(-2000))))));
  return p;
}

(async () => {
  const browser = await chromium.launch({ args: ["--disable-web-security", "--allow-file-access-from-files"] });
  const page = await browser.newPage({ viewport: { width: 1080, height: 1920 } });
  page.on("console", (m) => { if (m.type() === "warning" || m.type() === "error") console.log("[page]", m.text()); });
  page.on("pageerror", (e) => console.log("[page error]", e.message));
  await page.goto("file://" + path.join(here, "index.html") + "?render");
  await page.waitForFunction(() => window.MAP_READY && window.renderFrame, null, { timeout: 60000 });
  const info = await page.evaluate(() => window.FILM_INFO);
  const fps = Number(opt("fps", info.fps));

  if (has("stills")) {
    const times = opt("stills", "").split(",").map(Number).filter((x) => !isNaN(x));
    const data = await page.evaluate((ts) => window.renderSheet(ts), times);
    const file = path.join(outDir, "sheet.jpg");
    fs.writeFileSync(file, Buffer.from(data.split(",")[1], "base64"));
    console.log("contact sheet:", file, `(${times.length} frames)`);
    await browser.close();
    return;
  }
  if (has("still")) {
    const t = Number(opt("still", "0"));
    const data = await page.evaluate((tt) => window.renderFrame(tt, 0.95), t);
    const file = path.join(outDir, `still_${t}.jpg`);
    fs.writeFileSync(file, Buffer.from(data.split(",")[1], "base64"));
    console.log("still:", file);
    await browser.close();
    return;
  }

  const from = Number(opt("from", 0)), to = Number(opt("to", info.duration));
  const partial = has("from") || has("to");
  const out = path.resolve(opt("out", path.join(outDir, partial ? "part.mp4" : "video.mp4")));
  const frames = Math.round((to - from) * fps);
  const audio = info.audio && fs.existsSync(path.join(here, info.audio)) ? path.join(here, info.audio) : null;
  const ff = ffmpeg([
    "-y", "-loglevel", "error",
    "-f", "image2pipe", "-c:v", "mjpeg", "-framerate", String(fps), "-i", "-",
    ...(audio ? ["-ss", String(from), "-i", audio] : []),
    "-map", "0:v", ...(audio ? ["-map", "1:a", "-c:a", "aac", "-b:a", "192k", "-shortest"] : []),
    "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", "-r", String(fps),
    "-movflags", "+faststart", out,
  ]);
  const t0 = Date.now();
  for (let f = 0; f < frames; f++) {
    const t = from + f / fps;
    const data = await page.evaluate((tt) => window.renderFrame(tt), t);
    const buf = Buffer.from(data.slice(data.indexOf(",") + 1), "base64");
    if (!ff.stdin.write(buf)) await new Promise((r) => ff.stdin.once("drain", r));
    if (f % fps === 0 || f === frames - 1) {
      const done = f + 1, el = (Date.now() - t0) / 1000;
      process.stdout.write(`\r${done}/${frames} frames · ${el.toFixed(0)}s · ~${((el / done) * (frames - done)).toFixed(0)}s left   `);
    }
  }
  ff.stdin.end();
  await ff.done;
  await browser.close();
  console.log(`\nvideo: ${out}  (${(to - from).toFixed(1)} s, ${info.size[0]}x${info.size[1]}, ${fps} fps${audio ? ", with audio" : ""})`);
})().catch((e) => { console.error(e.message || e); process.exit(1); });
