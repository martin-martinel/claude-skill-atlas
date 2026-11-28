# matter-js: 2D physics

Template: `templates/remotion/PhysicsDrop.tsx` (six labelled cards drop, bounce and pile up, with a pop per impact). Tested: stills, a 4 s parallel render (concurrency 4) and SFX alignment.

## Pattern

1. Build the world once: `Engine.create({ gravity: { x: 0, y: 1.4 } })`, a static floor and walls just outside the frame, your bodies with seeded start positions and angles.
2. **Bake**: loop `for f in 0..durationInFrames`, push `{x, y, angle}` for each body, then step `Engine.update(engine, 1000 / fps / SUB)` SUB times. SUB = 4 keeps stacks stable at 30 fps.
3. Render frame N from `snapshots[N]`, as DOM elements (`left/top` + `rotate(rad)`) so text, images and brand styling stay normal HTML. Use a canvas only for hundreds of bodies.
4. Wrap the bake in `useMemo` keyed on duration/fps/size. Every Remotion tab bakes the same thing because inputs and seeds are identical.

## Sound on impact

Listen to `Matter.Events.on(engine, "collisionStart", ...)` during the bake and record `{ frame, strength }` where strength is the relative speed of the pair. Skip speeds under ~4, merge hits closer than 3 frames, then place `<Sequence from={hit.frame}><Audio src={pop} volume={0.25 + strength/25}/></Sequence>`. Collision speeds in this setup run ~1–11; check yours by logging them once.

## Art direction

- Gravity 1.2–1.6, restitution 0.2–0.4 reads as "weighty UI"; restitution 0.6+ is playful/bouncy.
- `chamfer: { radius }` matches rounded-card corners so they collide on their visible shape.
- Stagger spawn heights (`-150 - i * 140`) to get a readable cascade instead of one clump.
- To end on a designed layout, run the sim, then blend the last ~15 frames toward target positions with an ease (physics in, design out).
- Constraints (`Matter.Constraint`) give hanging signs, pendulums and rope; `Composites.stack` builds grids quickly.

## HyperFrames

Load `https://cdn.jsdelivr.net/npm/matter-js@0.20.0/build/matter.min.js`. Bake at script start (fps = 30 unless the root says otherwise), then in `hf-seek` compute `f = Math.min(Math.round(e.detail.time * 30), frames - 1)` and write each body's transform to its element. Elements are written in HTML with stable ids (contract: timed elements aren't made by script). Bake SFX hits too, render them with `render-sfx.mjs`, and place them as `<audio id=... data-start=...>` at `hit.frame / 30`.
