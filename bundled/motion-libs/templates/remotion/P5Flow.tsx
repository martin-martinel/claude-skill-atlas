// p5 recipe: instance mode + noLoop; each frame redraws from t alone (trails are re-integrated from 0).
import p5 from "p5";
import { useEffect, useRef, useState } from "react";
import { AbsoluteFill, continueRender, delayRender, useCurrentFrame, useVideoConfig } from "remotion";

export const P5Flow = () => {
  const frame = useCurrentFrame();
  const { fps, width, height } = useVideoConfig();
  const host = useRef<HTMLDivElement>(null);
  const [inst, setInst] = useState<{ p: p5; draw: (t: number) => void } | null>(null);

  useEffect(() => {
    const handle = delayRender("p5 setup");
    let draw: (t: number) => void = () => {};
    let p: p5;
    p = new p5((s: p5) => {
      s.setup = () => {
        s.createCanvas(width, height); s.pixelDensity(1); s.noLoop();
        setInst({ p, draw: (t) => draw(t) }); continueRender(handle);
      };
      s.draw = () => {}; // we draw on demand, never from p5's loop
      draw = (t: number) => {
        s.noiseSeed(3); s.randomSeed(3);
        s.background(14, 15, 19);
        s.strokeWeight(1.4); s.noFill();
        const steps = Math.floor(t * 60); // trail length grows with time
        for (let i = 0; i < 700; i++) {
          let x = s.random(width), y = s.random(height);
          s.stroke(255, 181, 71, 40 + (i % 5) * 25);
          s.beginShape();
          for (let k = 0; k < Math.min(steps, 120); k++) {
            const a = s.noise(x * 0.0022, y * 0.0022, t * 0.15) * Math.PI * 4;
            x += Math.cos(a) * 3; y += Math.sin(a) * 3;
            s.vertex(x, y);
          }
          s.endShape();
        }
      };
    }, host.current!);
    return () => { p.remove(); setInst(null); };
  }, [width, height]);

  useEffect(() => {
    if (!inst) return;
    const h = delayRender("p5 frame");
    inst.draw(frame / fps);
    continueRender(h);
  }, [frame, fps, inst]);
  return <AbsoluteFill><div ref={host} style={{ width, height }} /></AbsoluteFill>;
};
