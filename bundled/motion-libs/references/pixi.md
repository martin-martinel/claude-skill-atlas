# PixiJS v8: particles and 2D GPU effects

Template: `templates/remotion/PixiSparks.tsx` (1,500 additive-blend sparks bursting from the centre with drag and gravity). Tested with `--gl=angle`.

## Pattern

- Give each particle fixed seeded parameters: `delay, angle, speed, life, size, colour`.
- Position is **closed-form** from `age = t - delay`: with exponential drag `k`, distance = `speed * (1 - e^(-k·age)) / k`; gravity adds `0.5 · g · age²`. Alpha = `1 - age / life`. No stepping, so any frame can be drawn in any order.
- Create the `Application` with `autoStart: false`, stop its ticker, call `app.render()` yourself after updating sprites.
- Remotion wiring (the part that broke first time): mount into a plain `<div ref>`; `delayRender` inside the init effect and `continueRender` after `appendChild`, destroy only if init finished (StrictMode double-mounts); per frame, `delayRender` → update → `app.render()` → `continueRender`.
- Additive glow: put particles in a `Container` with `blendMode = "add"`.

## Scale

`Graphics` per particle is fine up to ~3,000. Beyond that, draw one circle texture with `app.renderer.generateTexture` and use `Sprite`s (or `ParticleContainer`) sharing it; 20k+ is fine.

## Ideas

Confetti (rectangles with spin = angularSpeed·age and a sin flutter on x), dust motes (slow drift + noise), logo dissolve (sample logo pixels into particle targets, interpolate scattered → target), sparks on impact (start the burst at a matter-js hit frame).

## HyperFrames

Load `https://cdn.jsdelivr.net/npm/pixi.js@8.6.6/dist/pixi.min.js`. Wrap `app.init(...)` in a promise assigned to `window.__hf.buildReady["pixi"]`; in `hf-seek`, update sprites from `e.detail.time` and call `app.render()` synchronously.
