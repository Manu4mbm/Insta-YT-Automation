import React from "react";
import { AbsoluteFill, Audio, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { PageScene, Beams, INK, RED, PAPER } from "./Sketch";
import { OBJ } from "./WireObjs";
import { CaptionPill } from "./scenes";

type Beat = { a: number; b: number; kind: "terminal" | "page" | "index"; obj?: string; title?: string; sub?: string; url?: string; tab?: string; step?: string; seed?: number; prompt?: string; lines?: string[]; items?: string[] };
export type SketchSpec = { voice: string; voiceEnd: number; endCard: number; captions: [number, string][]; beats: Beat[] };
const cl = (x: number) => Math.max(0, Math.min(1, x));
const eo = (x: number) => 1 - Math.pow(1 - cl(x), 3);
const bk = (x: number) => { const t = cl(x), c = 1.7; return 1 + (c + 1) * Math.pow(t - 1, 3) + c * Math.pow(t - 1, 2); };
const rnd = (i: number, k: number) => { const v = Math.sin(i * 12.9898 + k * 78.233) * 43758.5453; return v - Math.floor(v); };
const GLYPHS = "{}<>/=;()[]const=>fn01";

// code characters that rain in and converge on the object (first ~1 s of a page beat)
const CodeRain: React.FC<{ lt: number; tx?: number; ty?: number }> = ({ lt, tx = 560, ty = 640 }) => {
  if (lt > 1.3) return null;
  return <AbsoluteFill style={{ pointerEvents: "none", fontFamily: "'JetBrains Mono'", fontWeight: 500 }}>
    {Array.from({ length: 90 }).map((_, i) => { const sx = rnd(i, 1) * 1080, sy = -200 - rnd(i, 2) * 700; const d = 0.15 + rnd(i, 3) * 0.35;
      const p = eo((lt - d * 0.6) / 0.8); const x = sx + (tx - sx) * p, y = sy + (ty - sy) * p; const o = lt < 0.05 ? 0 : (1 - cl((lt - 0.9) / 0.4)) * (0.5 + 0.5 * rnd(i, 4));
      return <span key={i} style={{ position: "absolute", left: x, top: y, fontSize: 26 + rnd(i, 5) * 22, color: i % 9 === 0 ? "#FF8A7A" : "#9FB0FF", opacity: o, textShadow: "0 0 12px rgba(140,160,255,0.9)" }}>{GLYPHS[i % GLYPHS.length]}</span>; })}
  </AbsoluteFill>;
};

const Terminal: React.FC<{ lt: number; prompt: string; lines: string[]; dur: number }> = ({ lt, prompt, lines, dur }) => {
  const n = Math.floor(cl((lt - 0.3) / 1.6) * prompt.length); const lift = cl((lt - (dur - 0.9)) / 0.9);
  return <AbsoluteFill style={{ background: "radial-gradient(circle at 50% 40%, #141A33 0%, #05060C 75%)" }}>
    <div style={{ position: "absolute", left: 70, right: 70, top: 380, borderRadius: 36, background: "#0D1020", border: "2px solid #2B3157", boxShadow: "0 40px 120px rgba(0,0,0,0.7), 0 0 80px rgba(110,130,255,0.15)", overflow: "hidden", transform: `translateY(${lift * -80}px) scale(${1 - lift * 0.06})`, opacity: 1 - lift * 0.6 }}>
      <div style={{ height: 70, background: "#151935", display: "flex", alignItems: "center", gap: 14, padding: "0 30px" }}>{["#FF5F57", "#FEBC2E", "#28C840"].map((c) => <span key={c} style={{ width: 20, height: 20, borderRadius: 10, background: c }} />)}
        <span style={{ marginLeft: 20, color: "#8D95C6", fontFamily: "'JetBrains Mono'", fontSize: 28 }}>claude — ~/aiwithdevansh</span></div>
      <div style={{ padding: "40px 44px", fontFamily: "'JetBrains Mono'", fontSize: 38, lineHeight: 1.6, color: "#E6E9FF", minHeight: 760 }}>
        <div><span style={{ color: "#FF8A7A" }}>✻ </span><span style={{ color: "#9FB0FF" }}>Claude Code</span></div>
        <div style={{ marginTop: 24 }}><span style={{ color: "#7CE3A1" }}>&gt; </span>{prompt.slice(0, n)}<span style={{ opacity: Math.floor(lt * 2.5) % 2 ? 1 : 0 }}>▌</span></div>
        {lines.map((l, i) => <div key={i} style={{ marginTop: 14, color: "#AEB5DD", fontSize: 32, opacity: eo((lt - 2.0 - i * 0.35) / 0.3) }}><span style={{ color: "#7CE3A1" }}>✓ </span>{l}</div>)}
      </div></div>
    {lift > 0 && <AbsoluteFill style={{ fontFamily: "'JetBrains Mono'" }}>{Array.from({ length: 120 }).map((_, i) => { const x0 = 110 + rnd(i, 1) * 860, y0 = 500 + rnd(i, 2) * 650; const y = y0 + lift * lift * (900 + rnd(i, 3) * 600);
      return <span key={i} style={{ position: "absolute", left: x0 + Math.sin(i + lift * 6) * 30, top: y, fontSize: 30, color: "#9FB0FF", opacity: lift * (1 - lift * 0.5), textShadow: "0 0 14px rgba(140,160,255,1)" }}>{GLYPHS[i % GLYPHS.length]}</span>; })}</AbsoluteFill>}
  </AbsoluteFill>;
};

const TAPES = ["#F28B82", "#8AB4F8", "#81C995", "#FDD663", "#C58AF9", "#78D9EC"];
const Tape: React.FC<{ label: string; i: number; lt: number }> = ({ label, i, lt }) => <div style={{ position: "absolute", right: -20, top: 150, transform: `rotate(6deg) translateX(${(1 - eo(lt / 0.4)) * 300}px)`, background: TAPES[i % TAPES.length], opacity: 0.92, padding: "16px 60px 16px 34px", fontFamily: "Caveat", fontWeight: 700, fontSize: 64, color: "#1E1A3A", boxShadow: "0 6px 16px rgba(0,0,0,0.35)" }}>{label}</div>;

const IndexPage: React.FC<{ lt: number; items: string[]; t: number; title?: string }> = ({ lt, items, t, title }) => <AbsoluteFill style={{ background: "radial-gradient(circle at 50% 45%, #5A3518 0%, #2A170A 80%)" }}>
  <div style={{ position: "absolute", left: 80, right: 80, top: 230, height: 1360, background: PAPER, borderRadius: 10, transform: `rotate(-2deg) translateY(${(1 - eo(lt / 0.6)) * 400}px)`, boxShadow: "0 40px 100px rgba(0,0,0,0.6)",
    backgroundImage: "repeating-linear-gradient(transparent 0 66px, rgba(90,130,200,0.35) 66px 68px)", backgroundPosition: "0 40px" }}>
    <div style={{ position: "absolute", left: 120, top: 0, bottom: 0, width: 3, background: "rgba(210,60,60,0.55)" }} />
    <div style={{ position: "absolute", left: 170, top: 70, fontFamily: "Bungee", fontSize: 92, color: "#B9B6F0", WebkitTextStroke: `5px ${INK}`, lineHeight: 1.05, transform: "rotate(-3deg)", whiteSpace: "pre-line" }}>{title ?? "5 STEPS.\n1 PROMPT."}</div>
    <div style={{ position: "absolute", left: 175, top: 380 }}>{items.map((x, i) => <div key={x} style={{ fontFamily: "Caveat", fontWeight: 700, fontSize: 70, lineHeight: "68px", height: 68, color: INK, opacity: eo((lt - 0.4 - i * 0.22) / 0.3) }}><span style={{ color: RED }}>0{i + 1}</span>&nbsp; {x}</div>)}</div>
    <div style={{ position: "absolute", right: 70, bottom: 110, background: "#F7D84A", padding: "22px 34px", transform: `rotate(-4deg) scale(${bk(cl((lt - 1.9) / 0.4))})`, fontFamily: "Caveat", fontWeight: 700, fontSize: 76, color: "#3A2F05", boxShadow: "0 10px 24px rgba(0,0,0,0.3)" }}>Save kar lo 🔖</div>
    <div style={{ position: "absolute", left: 175, bottom: 120, fontFamily: "'JetBrains Mono'", fontSize: 34, color: INK, opacity: 0.8 }}>@aiwithdevansh</div>
  </div></AbsoluteFill>;

export const SketchReel: React.FC<{ spec: SketchSpec }> = ({ spec }) => {
  const f = useCurrentFrame(), { fps } = useVideoConfig(), t = f / fps;
  const bi = spec.beats.findIndex((b) => t >= b.a && t < b.b); const bt = spec.beats[bi >= 0 ? bi : spec.beats.length - 1]; const lt = t - bt.a;
  let cap = "", cs = 0; for (const [st, txt] of spec.captions) if (t >= st) { cap = txt; cs = st; }
  const O = bt.obj ? OBJ[bt.obj] : null;
  return <AbsoluteFill style={{ background: "#120A05" }}>
    {bt.kind === "terminal" && <Terminal lt={lt} prompt={bt.prompt ?? ""} lines={bt.lines ?? []} dur={bt.b - bt.a} />}
    {bt.kind === "page" && <>
      <PageScene lt={lt} title={bt.title ?? ""} sub={bt.sub ?? ""} url={bt.url ?? ""} seed={bt.seed}>
        <group scale={bk(cl((lt - 0.7) / 0.5))}>{O && <O t={t} />}</group></PageScene>
      <Beams t={t} />
      <AbsoluteFill style={{ background: "radial-gradient(circle at 50% 42%, transparent 55%, rgba(0,0,0,0.6) 100%)" }} />
      <CodeRain lt={lt} />
      {bt.step && <Tape label={bt.step} i={bi} lt={lt} />}
    </>}
    {bt.kind === "index" && <IndexPage lt={lt} items={bt.items ?? []} t={t} title={bt.title} />}
    {t < spec.voiceEnd + 0.2 && cap && <CaptionPill text={cap} start={cs} t={t} keyword="" />}
    <Audio src={staticFile(spec.voice)} />
  </AbsoluteFill>;
};
