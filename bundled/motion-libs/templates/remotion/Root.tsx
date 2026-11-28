import { Composition } from "remotion";
import { PhysicsDrop } from "./PhysicsDrop";
import { PixiSparks } from "./PixiSparks";
import { P5Flow } from "./P5Flow";
import { D3Bars } from "./D3Bars";
const base = { fps: 30, width: 1280, height: 720 } as const;
export const Root = () => (
  <>
    <Composition id="PhysicsDrop" component={PhysicsDrop} durationInFrames={120} {...base} />
    <Composition id="PixiSparks" component={PixiSparks} durationInFrames={90} {...base} />
    <Composition id="P5Flow" component={P5Flow} durationInFrames={90} {...base} />
    <Composition id="D3Bars" component={D3Bars} durationInFrames={90} {...base} />
  </>
);
