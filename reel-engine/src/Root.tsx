import React from "react";
import { Composition } from "remotion";
import { Reel, Spec } from "./Reel";
import demo from "../specs/_demo.json";
import { Atlas } from "./Atlas";
import { Sat } from "./Sat";
import { Trip } from "./Trip";
export const Root: React.FC = () => (<>
  <Composition id="Reel" component={Reel as any} fps={30} width={1080} height={1920} durationInFrames={300}
    defaultProps={{ spec: demo as unknown as Spec }}
    calculateMetadata={({ props }: any) => ({ durationInFrames: Math.ceil((((props.slug ? props : props.spec).voiceEnd ?? 10) + ((props.slug ? props : props.spec).endCard ?? 3)) * 30) })} />
  <Composition id="Atlas" component={Atlas as any} fps={30} width={1080} height={1920} durationInFrames={300}
    defaultProps={{ cams: [{ t: 0, c: [73, 19], z: 2000 }] }}
    calculateMetadata={({ props }: any) => ({ durationInFrames: Math.ceil((((props.cams ? props : props.spec).voiceEnd ?? 10) + ((props.cams ? props : props.spec).endCard ?? 1.5)) * 30) })} />
  <Composition id="Sat" component={Sat as any} fps={30} width={1080} height={1920} durationInFrames={300}
    defaultProps={{ cams: [{ t: 0, c: [103.8, 1.35], z: 9 }], tiles: "sat/tiles" }}
    calculateMetadata={({ props }: any) => ({ durationInFrames: Math.ceil((((props.cams ? props : props.spec).voiceEnd ?? 10) + ((props.cams ? props : props.spec).endCard ?? 1.5)) * 30) })} />
  <Composition id="Trip" component={Trip as any} fps={30} width={1080} height={1920} durationInFrames={300}
    defaultProps={{ scenes: [], end: { t: 1 }, dir: "trip/raj", voice: "trip/raj/voice.wav", days: 7 }}
    calculateMetadata={({ props }: any) => ({ durationInFrames: Math.ceil((((props.scenes ? props : props.spec).voiceEnd ?? 10) + ((props.scenes ? props : props.spec).endCard ?? 3)) * 30) })} />
</>);
