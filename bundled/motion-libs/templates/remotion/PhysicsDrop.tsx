// matter-js recipe: bake the whole simulation once at a fixed step, then each frame reads its slot.
import Matter from "matter-js";
import { useMemo } from "react";
import { AbsoluteFill, Audio, Sequence, staticFile, useCurrentFrame, useVideoConfig } from "remotion";

type Snap = { x: number; y: number; a: number }[];
const CARDS = ["Leads", "Calls", "Booked", "Closed", "Revenue", "ROI"];
const W = 220, H = 90;

function mulberry32(seed: number) {
  return () => { seed |= 0; seed = (seed + 0x6d2b79f5) | 0; let t = Math.imul(seed ^ (seed >>> 15), 1 | seed);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
}

function bake(frames: number, fps: number, width: number, height: number) {
  const rnd = mulberry32(7);
  const engine = Matter.Engine.create({ gravity: { x: 0, y: 1.4 } });
  const floor = Matter.Bodies.rectangle(width / 2, height + 40, width * 2, 100, { isStatic: true });
  const walls = [Matter.Bodies.rectangle(-50, height / 2, 100, height * 3, { isStatic: true }),
                 Matter.Bodies.rectangle(width + 50, height / 2, 100, height * 3, { isStatic: true })];
  const bodies = CARDS.map((_, i) =>
    Matter.Bodies.rectangle(width / 2 + (rnd() - 0.5) * 500, -150 - i * 140, W, H, {
      angle: (rnd() - 0.5) * 0.8, restitution: 0.35, friction: 0.4, chamfer: { radius: 18 } }));
  Matter.Composite.add(engine.world, [floor, ...walls, ...bodies]);
  const SUB = 4, dt = 1000 / fps / SUB; // 4 substeps per frame = stable stacking
  const out: Snap[] = [];
  // Impacts for SFX: collisionStart with enough closing speed, max one per 3 frames.
  const hits: { frame: number; strength: number }[] = [];
  let f = 0;
  Matter.Events.on(engine, "collisionStart", (e) => {
    for (const p of e.pairs) {
      const vA = p.bodyA.velocity, vB = p.bodyB.velocity;
      const speed = Math.hypot(vA.x - vB.x, vA.y - vB.y);
      if (speed < 4) continue;
      const last = hits[hits.length - 1];
      if (last && f - last.frame < 3) { last.strength = Math.max(last.strength, speed); continue; }
      hits.push({ frame: f, strength: speed });
    }
  });
  for (f = 0; f < frames; f++) {
    out.push(bodies.map((b) => ({ x: b.position.x, y: b.position.y, a: b.angle })));
    for (let s = 0; s < SUB; s++) Matter.Engine.update(engine, dt);
  }
  return { out, hits };
}

export const PhysicsDrop = () => {
  const frame = useCurrentFrame();
  const { fps, width, height, durationInFrames } = useVideoConfig();
  const { out, hits } = useMemo(() => bake(durationInFrames, fps, width, height), [durationInFrames, fps, width, height]);
  const snap = out[Math.min(frame, out.length - 1)];
  return (
    <AbsoluteFill style={{ background: "#0e0f13" }}>
      {snap.map((s, i) => (
        <div key={i} style={{ position: "absolute", width: W, height: H, left: s.x - W / 2, top: s.y - H / 2,
          transform: `rotate(${s.a}rad)`, borderRadius: 18, background: i === 5 ? "#ffb547" : "#f3f1ea",
          display: "flex", alignItems: "center", justifyContent: "center", font: "600 32px Inter, sans-serif", color: "#111" }}>
          {CARDS[i]}
        </div>
      ))}
      {hits.map((h, i) => (
        <Sequence key={i} from={h.frame} durationInFrames={20}>
          <Audio src={staticFile("pop.wav")} volume={Math.min(1, 0.25 + h.strength / 25)} />
        </Sequence>
      ))}
    </AbsoluteFill>
  );
};
