// D3 recipe: d3 for scales/shapes/interpolators only; React renders SVG from frame. No d3.transition().
import * as d3 from "d3";
import { AbsoluteFill, interpolate, useCurrentFrame, useVideoConfig, Easing } from "remotion";

const DATA = [{ k: "Jan", v: 12 }, { k: "Feb", v: 19 }, { k: "Mar", v: 27 }, { k: "Apr", v: 41 }, { k: "May", v: 58 }, { k: "Jun", v: 83 }];
export const D3Bars = () => {
  const frame = useCurrentFrame();
  const { width, height, fps } = useVideoConfig();
  const m = { t: 80, r: 80, b: 90, l: 80 };
  const x = d3.scaleBand().domain(DATA.map((d) => d.k)).range([m.l, width - m.r]).padding(0.28);
  const y = d3.scaleLinear().domain([0, 90]).range([height - m.b, m.t]);
  const line = d3.line<{ k: string; v: number }>().x((d) => x(d.k)! + x.bandwidth() / 2).y((d) => y(d.v)).curve(d3.curveMonotoneX);
  const path = line(DATA)!;
  const stagger = 4; // frames between bars
  const lineP = interpolate(frame, [35, 75], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.inOut(Easing.cubic) });
  const total = DATA[DATA.length - 1].v;
  const counter = Math.round(interpolate(frame, [0, 45], [0, total], { extrapolateRight: "clamp", easing: Easing.out(Easing.cubic) }));
  return (
    <AbsoluteFill style={{ background: "#0e0f13" }}>
      <svg width={width} height={height}>
        {y.ticks(4).map((t) => <line key={t} x1={m.l} x2={width - m.r} y1={y(t)} y2={y(t)} stroke="#ffffff18" />)}
        {DATA.map((d, i) => {
          const p = interpolate(frame, [i * stagger, i * stagger + 24], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.out(Easing.back(1.4)) });
          const h = (y(0) - y(d.v)) * p;
          return (<g key={d.k}>
            <rect x={x(d.k)} y={y(0) - h} width={x.bandwidth()} height={Math.max(0, h)} rx={8} fill={i === DATA.length - 1 ? "#ffb547" : "#3a3d47"} />
            <text x={x(d.k)! + x.bandwidth() / 2} y={height - m.b + 40} fill="#9aa0ad" fontSize={24} textAnchor="middle" fontFamily="Inter, sans-serif">{d.k}</text>
          </g>);
        })}
        <path d={path} fill="none" stroke="#ffffff" strokeWidth={4} pathLength={1} strokeDasharray="1 1" strokeDashoffset={1 - lineP} />
        <text x={m.l} y={60} fill="#f3f1ea" fontSize={44} fontWeight={700} fontFamily="Inter, sans-serif">{counter}k bookings</text>
      </svg>
    </AbsoluteFill>
  );
};
