#!/usr/bin/env node
// Render a Tone.js sound recipe offline to a WAV file, using headless Chrome.
//
//   node render-sfx.mjs <recipe.js> <out.wav> [--duration 2] [--rate 48000] [--channels 2] [--peak 0.89] [--seed 1]
//
// Output is normalized to --peak (default 0.89 = -1 dBFS); --peak 0 keeps raw levels.
//
// <recipe.js> is the BODY of an async function that receives `Tone` and `dur`
// and schedules sounds between 0 and dur inside Tone.Offline. Rules:
//   - route to the output with `.toDestination()` or `Tone.getDestination()`,
//     never the `Tone.Destination` constant (it belongs to the live context);
//   - `await reverb.generate()` before using a Tone.Reverb;
//   - Math.random is seeded (--seed, default 1), so the same recipe + seed gives the same WAV;
//     change --seed for a variation of a noisy sound.
// Presets live in ./sfx/*.js. First run: `npm install` in this folder.

import { readFileSync, writeFileSync, existsSync, readdirSync } from "node:fs";
import { join, dirname, resolve } from "node:path";
import { homedir } from "node:os";
import { fileURLToPath } from "node:url";
import puppeteer from "puppeteer-core";

const here = dirname(fileURLToPath(import.meta.url));
const args = process.argv.slice(2);
const flag = (name, def) => {
  const i = args.indexOf(`--${name}`);
  if (i === -1) return def;
  const v = args[i + 1];
  args.splice(i, 2);
  return v;
};
const duration = Number(flag("duration", "2"));
const seed = Number(flag("seed", "1")); // seeds Math.random (Tone noise uses it)
const normalize = Number(flag("peak", "0.89")); // target peak (0.89 = -1 dBFS); 0 = leave levels alone
const rate = Number(flag("rate", "48000"));
const channels = Number(flag("channels", "2"));
const [recipePath, outPath] = args;
if (!recipePath || !outPath) {
  console.error("usage: node render-sfx.mjs <recipe.js> <out.wav> [--duration 2] [--rate 48000] [--channels 2]");
  process.exit(1);
}

function findChrome() {
  const hfDir = join(homedir(), ".cache/hyperframes/chrome/chrome-headless-shell");
  const hf = [];
  if (existsSync(hfDir)) {
    for (const v of readdirSync(hfDir)) {
      for (const sub of existsSync(join(hfDir, v)) ? readdirSync(join(hfDir, v)) : []) {
        hf.push(join(hfDir, v, sub, "chrome-headless-shell"));
      }
    }
  }
  return [
    process.env.CHROME_PATH,
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/Applications/Chromium.app/Contents/MacOS/Chromium",
    ...hf,
    "/usr/bin/google-chrome",
    "/usr/bin/chromium",
  ].find((p) => p && existsSync(p));
}
const executablePath = findChrome();
if (!executablePath) {
  console.error("No Chrome found. Set CHROME_PATH.");
  process.exit(1);
}

const recipe = readFileSync(recipePath, "utf8");
const tone = readFileSync(join(here, "vendor", "Tone.js"), "utf8");

const browser = await puppeteer.launch({
  executablePath,
  headless: true,
  args: ["--autoplay-policy=no-user-gesture-required", "--no-first-run"],
});
try {
  const page = await browser.newPage();
  await page.setContent("<!doctype html><meta charset=utf-8><body></body>");
  await page.addScriptTag({ content: tone });
  const result = await page.evaluate(
    async (recipe, dur, ch, sr, target, seed) => {
      let a = seed >>> 0;
      Math.random = () => { a |= 0; a = (a + 0x6d2b79f5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a);
        t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
      const AsyncFn = Object.getPrototypeOf(async function () {}).constructor;
      const fn = new AsyncFn("Tone", "dur", recipe);
      const tb = await Tone.Offline(async () => { await fn(Tone, dur); }, dur, ch, sr);
      const buf = tb.get();
      const len = buf.length, n = buf.numberOfChannels;
      const bytes = 44 + len * n * 2, ab = new ArrayBuffer(bytes), v = new DataView(ab);
      const w = (o, s) => { for (let i = 0; i < s.length; i++) v.setUint8(o + i, s.charCodeAt(i)); };
      w(0, "RIFF"); v.setUint32(4, bytes - 8, true); w(8, "WAVE"); w(12, "fmt ");
      v.setUint32(16, 16, true); v.setUint16(20, 1, true); v.setUint16(22, n, true);
      v.setUint32(24, sr, true); v.setUint32(28, sr * n * 2, true); v.setUint16(32, n * 2, true);
      v.setUint16(34, 16, true); w(36, "data"); v.setUint32(40, len * n * 2, true);
      const data = []; for (let c = 0; c < n; c++) data.push(buf.getChannelData(c));
      let raw = 0;
      for (const d of data) for (let i = 0; i < len; i++) raw = Math.max(raw, Math.abs(d[i]));
      const gain = target > 0 && raw > 0 ? target / raw : 1;
      let o = 44, peak = 0;
      for (let i = 0; i < len; i++) for (let c = 0; c < n; c++) {
        const s = Math.max(-1, Math.min(1, data[c][i] * gain)); peak = Math.max(peak, Math.abs(s));
        v.setInt16(o, s < 0 ? s * 0x8000 : s * 0x7fff, true); o += 2;
      }
      let bin = ""; const u8 = new Uint8Array(ab);
      for (let i = 0; i < u8.length; i += 0x8000) bin += String.fromCharCode.apply(null, u8.subarray(i, i + 0x8000));
      return { b64: btoa(bin), peak, raw };
    },
    recipe, duration, channels, rate, normalize, seed
  );
  writeFileSync(resolve(outPath), Buffer.from(result.b64, "base64"));
  console.log(JSON.stringify({
    out: resolve(outPath), duration, rate, channels,
    peak: Number(result.peak.toFixed(4)),
    rawPeak: Number(result.raw.toFixed(4)),
    silent: result.raw < 0.001,
    clipping: normalize === 0 && result.raw >= 0.999,
  }));
} catch (e) {
  console.error("Render failed:", e.message || e);
  process.exitCode = 1;
} finally {
  await browser.close();
}
