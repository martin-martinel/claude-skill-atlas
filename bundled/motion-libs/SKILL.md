---
name: motion-libs
description: Frame-exact recipes for using matter-js (2D physics), PixiJS (particles/FX), p5.js (generative visuals), D3 (animated charts) and Tone.js (synthesized sound effects rendered to WAV) inside Remotion or HyperFrames videos. Use when a motion piece needs things that drop, bounce, stack or collide; bursts of sparks, confetti, dust or thousands of particles; flow fields or generative backgrounds; data-driven charts; or custom whooshes, risers, impacts, pops, ticks and chimes timed to the animation. Also use when someone mentions any of these libraries for a video.
---

# Motion libs

Five browser libraries that add what GSAP, Remotion `spring()` and CSS can't do well on their own. Each one has a tested pattern that keeps renders **frame-exact**: every frame is a pure function of time, so Remotion's parallel tabs and HyperFrames' seek-per-frame renderer produce the same picture every time.

| Need | Library | Pattern | Reference |
| --- | --- | --- | --- |
| Things fall, bounce, pile up, collide | matter-js | Bake the whole sim once at a fixed step, read frame N | `references/matter.md` |
| 500–10,000 particles, glows, sparks | PixiJS v8 | Closed-form particle motion from `t`, Pixi only draws | `references/pixi.md` |
| Flow fields, generative textures, noise art | p5.js | Instance mode + `noLoop()`, redraw from `t` with fixed seeds | `references/p5.md` |
| Bar/line/area charts, maps, data stories | D3 v7 | D3 for scales/shapes/interpolators only, render SVG from `t` | `references/d3.md` |
| Whooshes, risers, impacts, pops, ticks, chimes | Tone.js | Render offline to WAV with `scripts/render-sfx.mjs`, then place as audio | `references/tone.md` |

Don't reach for these when the simpler tool does it: GSAP or Remotion `interpolate`/`spring` for UI-style moves, the HyperFrames registry for named effects, ElevenLabs for voice and music, Blender MCP for real 3D.

## The four rules (all libraries)

1. **Time is the only input.** Never use `requestAnimationFrame`, a library's own ticker/loop, `Date.now()`, timers, or `d3.transition()`. Compute the frame from `frame / fps` (Remotion) or `e.detail.time` (HyperFrames `hf-seek`).
2. **Seed everything.** Use `mulberry32(seed)` (in every template) instead of `Math.random()`; p5 gets `noiseSeed()` + `randomSeed()` at the top of every draw.
3. **Stateful simulations are baked, not stepped live.** Physics, trails and anything that depends on the previous frame are computed from 0 to the end once (in `useMemo` / at load) and indexed by frame. Re-integrating from 0 each frame is fine when it's cheap (p5 trails).
4. **Wait for async setup.** Pixi `app.init()` and p5 `setup()` are async-ish. Remotion: `delayRender()` per mount and per frame, `continueRender()` after drawing. HyperFrames: register `window.__hf.buildReady["<key>"]` and draw synchronously inside `hf-seek`.

## Starting a Remotion project with these libs

Tested template scenes live in `templates/remotion/` (PhysicsDrop, PixiSparks, P5Flow, D3Bars, plus a Root). Copy the ones you need into `src/` and install only the libraries you use:

```bash
npm install matter-js@0.20.0 pixi.js@8.6.6 p5@1.11.3 d3@7.9.0
npm install -D @types/matter-js @types/p5 @types/d3
```

`templates/remotion/package.example.json` has the exact versions the templates were tested with (Remotion 4.0.543, React 18.3.1). Render Pixi/WebGL scenes with `--gl=angle`. On this Mac, if the project sits on the Expansion drive, pass `--browser-executable` pointing at a copy of `node_modules/.remotion/chrome-headless-shell/...` on the internal disk (Chrome crashes when run from the external volume).

## HyperFrames

Same patterns, different clock: draw inside `window.addEventListener("hf-seek", e => renderAt(e.detail.time))`, load libraries with pinned CDN `<script>` tags, and set `data-duration` on the root. Each reference has a HyperFrames section. These were written against the HyperFrames runtime contract but not render-tested (the pinned CLI version wasn't on npm at the time); run `npx hyperframes check --json` and a snapshot before trusting them.

## Sound effects (Tone.js)

```bash
cd <this skill>/scripts && npm install   # once
node render-sfx.mjs sfx/whoosh.js out/whoosh.wav --duration 1.2
```

Presets in `scripts/sfx/`: `whoosh` (1.2 s, peak at 40%), `riser` (ends exactly at `--duration`, so set it to the time-to-hit), `impact` (sub boom + crack, hit at 0), `pop` (0.3 s UI pop), `ticks` (accelerating counter clicks, pair with number count-ups), `chime` (logo resolve). Output is normalized to -1 dBFS, seeded and byte-identical between runs; `--seed N` gives a variation. Write new recipes the same way (see `references/tone.md`). Master the final mix as usual (loudnorm I=-14 TP=-1).

## Checking your work

- Render stills at 3–4 frames that matter (start, mid-motion, settle) and look at them before a full render.
- After the MP4: extract a 2×2 contact sheet with ffmpeg and look; for SFX, `ffmpeg -i out.mp4 -af silencedetect=n=-40dB:d=0.05 -vn -f null -` lists when sound plays, which should line up with the hits you scheduled.
- A blank white frame from p5 or Pixi means the screenshot happened before setup finished: check the `delayRender` wiring.
