// PixiJS recipe: particles are a closed-form function of time (no stepping), Pixi only draws.
import { Application, Graphics, Container } from "pixi.js";
import { useEffect, useRef, useState } from "react";
import { AbsoluteFill, continueRender, delayRender, useCurrentFrame, useVideoConfig } from "remotion";

const N = 1500;
function mulberry32(seed: number) {
  return () => { seed |= 0; seed = (seed + 0x6d2b79f5) | 0; let t = Math.imul(seed ^ (seed >>> 15), 1 | seed);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
}
const rnd = mulberry32(42);
const P = Array.from({ length: N }, () => ({
  delay: rnd() * 0.6, angle: rnd() * Math.PI * 2, speed: 200 + rnd() * 700, life: 0.8 + rnd() * 1.4,
  size: 1.5 + rnd() * 3.5, hue: rnd() < 0.8 ? 0xffb547 : 0xffffff,
}));

export const PixiSparks = () => {
  const frame = useCurrentFrame();
  const { fps, width, height } = useVideoConfig();
  const host = useRef<HTMLDivElement>(null);
  const [scene, setScene] = useState<{ app: Application; dots: Graphics[] } | null>(null);

  useEffect(() => {
    const handle = delayRender("pixi init");
    let cancelled = false, ready = false;
    const app = new Application();
    app.init({ width, height, background: 0x0e0f13, antialias: true, autoStart: false, preference: "webgl" }).then(() => {
      ready = true;
      if (cancelled || !host.current) { app.destroy(true); continueRender(handle); return; }
      app.ticker.stop();
      host.current.appendChild(app.canvas);
      const layer = new Container();
      layer.blendMode = "add";
      app.stage.addChild(layer);
      const dots = P.map((p) => { const g = new Graphics().circle(0, 0, p.size).fill(p.hue); layer.addChild(g); return g; });
      setScene({ app, dots });
      continueRender(handle);
    });
    return () => { cancelled = true; if (ready) app.destroy(true); setScene(null); };
  }, [width, height]);

  useEffect(() => {
    if (!scene) return;
    const h = delayRender("pixi frame");
    const t = frame / fps;
    const g = 500; // px/s^2
    P.forEach((p, i) => {
      const age = t - p.delay;
      const d = scene.dots[i];
      if (age < 0 || age > p.life) { d.visible = false; return; }
      const drag = (1 - Math.exp(-2.2 * age)) / 2.2; // integrated exponential drag
      d.visible = true;
      d.x = width / 2 + Math.cos(p.angle) * p.speed * drag;
      d.y = height / 2 + Math.sin(p.angle) * p.speed * drag + 0.5 * g * age * age;
      d.alpha = 1 - age / p.life;
    });
    scene.app.render();
    continueRender(h);
  }, [frame, fps, scene, width, height]);

  return <AbsoluteFill><div ref={host} style={{ width, height }} /></AbsoluteFill>;
};
