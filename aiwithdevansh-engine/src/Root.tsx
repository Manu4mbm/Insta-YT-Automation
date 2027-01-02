import { Test3D } from "./Test3D";
import { SketchTest } from "./Sketch";
import { SketchReel } from "./SketchReel";
import { RepoTV } from "./RepoTV";
import { BrandDP, BrandBanner } from "./Brand";
import React from "react";
import { FrameExplain } from "./FrameExplain";
import { News, NewsDP, NewsBanner, Cover } from "./news/News";
import { Howto, HowtoCover } from "./howto/Howto";
import { Composition, continueRender, delayRender, staticFile } from "remotion";
import { Reel, Spec } from "./Reel";
import demo from "../specs/gemini-skills-devansh.json";
const fh = typeof window !== "undefined" ? delayRender("fonts") : 0;
if (typeof window !== "undefined") {
  const ffs = [...["600", "800"].map((w) => new FontFace("Inter", `url(${staticFile(`fonts/inter-latin-${w}-normal.woff2`)})`, { weight: w })),
    new FontFace("Archivo", `url(${staticFile("fonts/archivo-var.woff2")})`, { weight: "100 900", stretch: "62% 125%" }),
    new FontFace("Caveat", `url(${staticFile("fonts/caveat-latin-700-normal.woff2")})`, { weight: "700" }),
    new FontFace("JetBrains Mono", `url(${staticFile("fonts/jetbrains-mono-latin-500-normal.woff2")})`, { weight: "500" }),
    new FontFace("Bungee", `url(${staticFile("fonts/bungee-latin-400-normal.woff2")})`, { weight: "400" })];
  Promise.all(ffs.map((ff) => ff.load().then((x) => (document as any).fonts.add(x)))).then(() => continueRender(fh));
}
export const Root: React.FC = () => (
  <>
    <Composition id="Reel" component={Reel as any} fps={30} width={1080} height={1920} durationInFrames={900}
      defaultProps={{ spec: demo as unknown as Spec }}
      calculateMetadata={({ props }: any) => ({ durationInFrames: Math.ceil(((props.spec.voiceEnd ?? 27.6) + (props.spec.endCard ?? 3)) * 30) })} />
    <Composition id="FrameExplain" component={FrameExplain as any} fps={30} width={1080} height={1920} durationInFrames={900}
      defaultProps={{ spec: { voice: "", voiceEnd: 1, endCard: 0, captions: [], segs: [], video: "", videoLen: 1, handle: "", keyword: "", slug: "" } }}
      calculateMetadata={({ props }: any) => ({ durationInFrames: Math.ceil(((props.spec.voiceEnd ?? 40) + (props.spec.endCard ?? 3)) * 30) })} />
    <Composition id="News" component={News as any} fps={30} width={1080} height={1920} durationInFrames={900}
      defaultProps={{ spec: { slug: "", date: "", cat: "badi", voiceEnd: 1, endCard: 0, captions: [], shots: [{ a: 0, b: 1, scene: "head" }], sources: [] } }}
      calculateMetadata={({ props }: any) => ({ durationInFrames: Math.ceil((props.spec.voiceEnd + (props.spec.endCard ?? 2.5)) * 30) })} />
    <Composition id="Howto" component={Howto as any} fps={30} width={1080} height={1920} durationInFrames={900}
      defaultProps={{ spec: { slug: "", tool: "", end: 1, endCard: 1, shots: [{ a: 0, b: 1, scene: "note" }], sources: [] } }}
      calculateMetadata={({ props }: any) => ({ durationInFrames: Math.round((props.spec.end + props.spec.endCard) * 30) })} />
    <Composition id="HowtoCover" component={HowtoCover as any} fps={30} width={1080} height={1920} durationInFrames={1} defaultProps={{ c: { image: "", tool: "", lines: ["AI"] } }} />
    <Composition id="NewsDP" component={NewsDP} fps={30} width={800} height={800} durationInFrames={1} />
    <Composition id="NewsBanner" component={NewsBanner} fps={30} width={2048} height={1152} durationInFrames={1} />
    <Composition id="NewsCover" component={Cover as any} fps={30} width={1080} height={1920} durationInFrames={1} defaultProps={{ c: { date: "25 DEC", cat: "badi", ground: "yellow", lines: ["AI"] } }} />
    <Composition id="BrandDP" component={BrandDP} fps={30} width={800} height={800} durationInFrames={1} />
    <Composition id="BrandBanner" component={BrandBanner} fps={30} width={2048} height={1152} durationInFrames={1} />
    <Composition id="RepoTV" component={RepoTV as any} fps={30} width={1080} height={1920} durationInFrames={900}
      defaultProps={{ spec: { voice: "", voiceEnd: 1, endCard: 0, captions: [], chans: [] } }}
      calculateMetadata={({ props }: any) => ({ durationInFrames: Math.ceil(((props.spec.voiceEnd ?? 40) + (props.spec.endCard ?? 3)) * 30) })} />
    <Composition id="SketchReel" component={SketchReel as any} fps={30} width={1080} height={1920} durationInFrames={900}
      defaultProps={{ spec: { voice: "", voiceEnd: 1, endCard: 0, captions: [], beats: [] } }}
      calculateMetadata={({ props }: any) => ({ durationInFrames: Math.ceil(((props.spec.voiceEnd ?? 27.6) + (props.spec.endCard ?? 3)) * 30) })} />
    <Composition id="SketchTest" component={SketchTest} width={1080} height={1920} fps={30} durationInFrames={120} />
    <Composition id="Test3D" component={Test3D} width={1080} height={1920} fps={30} durationInFrames={150} />
  </>
);
