import React from "react";
import { AbsoluteFill, Audio, OffthreadVideo, Loop, Sequence, staticFile, useCurrentFrame } from "remotion";
import { FONT } from "./theme";
import { bk, eo, clamp, ramp } from "./fx";
import { CaptionPill, CAP } from "./scenes";
import { Mascot, Mood } from "./Mascot";
import { PopBg, PopHead, INK } from "./Pop";
import { Slab } from "./Transitions";
import { POPS } from "./Pop";

// A reel playing inside a phone frame on the left, with an explainer card on the right.
export type FxSeg = { a: number; b: number; head: string; num?: string; icon?: string; title?: string; items?: string[]; tag?: string; bot?: Mood; botSay?: string; full?: boolean };
export type FxSpec = { slug: string; voice: string; voiceEnd: number; endCard: number; handle: string; keyword: string; video: string; videoLen: number; videoVol?: number; segs: FxSeg[]; captions: [number, string][]; steps?: number };

const MONO = "'JetBrains Mono', 'DejaVu Sans Mono', monospace";

export const FrameExplain: React.FC<{ spec: FxSpec }> = ({ spec }) => {
  const f = useCurrentFrame(); const t = f / 30;
  CAP.pop = true;
  const idx = spec.segs.findIndex((s) => t >= s.a && t < s.b);
  const sg = idx >= 0 ? spec.segs[idx] : undefined; const lt = sg ? t - sg.a : 0;
  const end = t >= spec.voiceEnd;
  // phone geometry: full screen during "full" segments, otherwise a frame on the left
  const fullSeg = spec.segs[0]?.full ? spec.segs[0] : undefined;
  const shrink = fullSeg ? eo(ramp(t, fullSeg.b - 0.45, fullSeg.b + 0.15)) : 1;
  const endP = eo(ramp(t, spec.voiceEnd, spec.voiceEnd + 0.5));
  const PW = 470, PH = 836, PX = 54, PY = 330;
  const lerp = (a: number, b: number, u: number) => a + (b - a) * u;
  const w = lerp(1080, PW, shrink), h = lerp(1920, PH, shrink), x = lerp(0, PX, shrink), y = lerp(0, PY, shrink);
  const rad = lerp(0, 52, shrink), bez = lerp(0, 14, shrink);
  const fw = end ? lerp(w, 0, endP) : w;
  const caps = spec.captions; let cap = "", cs = 0;
  for (const [s, tx] of caps) if (t >= s) { cap = tx; cs = s; }
  const steps = spec.steps ?? 5;
  const curStep = sg?.num ? parseInt(sg.num) : (idx > 0 && idx > steps ? steps + 1 : 0);
  const cuts = spec.segs.map((s) => s.a).filter((a) => a > 0);
  let slab: { p: number; i: number } | null = null;
  cuts.forEach((c, i) => { const p = (t - (c - 0.28)) / 0.56; if (p >= 0 && p <= 1) slab = { p, i }; });

  return <AbsoluteFill style={{ overflow: "hidden", background: "#0B0614" }}>
    <Audio src={staticFile(spec.voice)} />
    <PopBg t={t} i={end ? spec.segs.length : Math.max(0, idx)} />
    <div style={{ position: "absolute", top: 70, width: "100%", textAlign: "center", color: INK, fontFamily: FONT, fontSize: 40, fontWeight: 800, letterSpacing: 3 }}>{spec.handle}</div>
    {sg && !end && !sg.full && shrink > 0.95 && <PopHead head={sg.head} lt={lt} />}

    {/* explainer card */}
    {sg && !end && shrink > 0.9 && <Card sg={sg} lt={lt} t={t} />}

    {/* step dots under the phone */}
    {!end && shrink > 0.9 && <div style={{ position: "absolute", left: PX, width: PW, top: PY + PH + 30, display: "flex", justifyContent: "center", gap: 16 }}>
      {Array.from({ length: steps }).map((_, i) => { const on = curStep >= i + 1; const cur = curStep === i + 1;
        return <div key={i} style={{ width: cur ? 70 : 44, height: 44, borderRadius: 22, background: on ? "#0B0614" : "rgba(255,255,255,0.55)", border: "4px solid #0B0614", color: on ? "#FFD23F" : "#0B0614", fontFamily: FONT, fontWeight: 900, fontSize: 26, display: "flex", alignItems: "center", justifyContent: "center", transition: "none" }}>{i + 1}</div>; })}
    </div>}

    {/* the reel itself, in a phone frame */}
    {fw > 2 && <div style={{ position: "absolute", left: end ? lerp(x, 540, endP) : x, top: y, width: fw, height: h, borderRadius: rad, background: "#0B0614", padding: bez, boxSizing: "border-box", boxShadow: shrink > 0.5 ? "14px 14px 0 #0B0614, 0 30px 80px rgba(0,0,0,0.35)" : "none", transform: `rotate(${shrink * -2}deg)`, opacity: end ? 1 - endP : 1 }}>
      <div style={{ width: "100%", height: "100%", borderRadius: Math.max(0, rad - bez), overflow: "hidden", position: "relative" }}>
        <Loop durationInFrames={Math.round(spec.videoLen * 30)}>
          <OffthreadVideo src={staticFile(spec.video)} volume={spec.videoVol ?? 0.12} style={{ width: "100%", height: "100%", objectFit: "cover" }} />
        </Loop>
        {shrink > 0.5 && <div style={{ position: "absolute", top: 18, left: 18, padding: "6px 16px", borderRadius: 16, background: "rgba(11,6,20,0.75)", color: "#fff", fontFamily: FONT, fontSize: 22, fontWeight: 800 }}>▶ India by Bharat</div>}
      </div>
      {shrink > 0.8 && <div style={{ position: "absolute", right: -30, top: -26, padding: "10px 20px", borderRadius: 18, background: "#FFD23F", border: "4px solid #0B0614", boxShadow: "5px 5px 0 #0B0614", fontFamily: FONT, fontWeight: 900, fontSize: 30, color: "#0B0614", transform: `rotate(6deg) scale(${0.95 + 0.05 * Math.sin(t * 4)})` }}>100% code</div>}
    </div>}

    {/* hook overlay while the reel is full screen */}
    {fullSeg && t < fullSeg.b && <div style={{ position: "absolute", left: 0, right: 0, top: 260, textAlign: "center", opacity: clamp(1 - shrink * 2.5) }}>
      <span style={{ display: "inline-block", fontFamily: FONT, fontSize: 96, fontWeight: 900, color: "#fff", background: "#0B0614", padding: "10px 34px", borderRadius: 24, transform: `rotate(-2deg) scale(${bk(clamp(t / 0.35))})` }}>{fullSeg.head.replace(/\*/g, "")}</span>
    </div>}

    {sg && !end && shrink > 0.9 && <Mascot t={t} mood={sg.bot ?? "happy"} say={lt > 0.3 && lt < 2.4 ? sg.botSay : undefined} x={930} y={1440} size={230} enter={(t - sg.a) / 0.35 + 1} />}

    {/* end card */}
    {end && <div style={{ position: "absolute", left: 0, right: 0, top: 620, textAlign: "center", fontFamily: FONT }}>
      <div style={{ fontSize: 240, transform: `scale(${bk(ramp(t, spec.voiceEnd, spec.voiceEnd + 0.45))}) rotate(${Math.sin(t * 3) * 4}deg)` }}>🔖</div>
      <div style={{ fontSize: 160, fontWeight: 900, color: "#0B0614", lineHeight: 1, opacity: endP }}>Save<br /><span style={{ color: "#fff", textShadow: "6px 6px 0 #0B0614" }}>kar lo</span></div>
      <div style={{ fontSize: 44, fontWeight: 800, color: "#0B0614", marginTop: 26, opacity: endP }}>{spec.handle}</div>
    </div>}
    {end && <Mascot t={t} mood="wink" x={540} y={1530} size={280} enter={endP} />}

    {slab && <Slab p={(slab as any).p} color={POPS[((slab as any).i + 1) % POPS.length][0]} color2={POPS[((slab as any).i + 1) % POPS.length][1]} />}
    {!end && cap && <CaptionPill text={cap} start={cs} t={t} keyword={spec.keyword} />}
  </AbsoluteFill>;
};

const Card: React.FC<{ sg: FxSeg; lt: number; t: number }> = ({ sg, lt, t }) => {
  const p = bk(clamp(lt / 0.4));
  const items = sg.items ?? [];
  return <div style={{ position: "absolute", left: 568, width: 460, top: 360, fontFamily: FONT, transform: `translateX(${(1 - p) * 120}px)`, opacity: clamp(lt / 0.2) }}>
    {sg.num && <div style={{ fontSize: 210, fontWeight: 900, lineHeight: 0.9, color: "rgba(255,255,255,0.3)", WebkitTextStroke: "7px #0B0614" }}>{sg.num.padStart(2, "0")}</div>}
    {sg.icon && <div style={{ fontSize: sg.num ? 110 : 130, marginTop: sg.num ? -40 : 0, transform: `rotate(${Math.sin(t * 2.5) * 5}deg)` }}>{sg.icon}</div>}
    {sg.title && <div style={{ fontSize: 58, fontWeight: 900, color: "#0B0614", lineHeight: 1.05, marginTop: 6 }}>{sg.title}</div>}
    <div style={{ marginTop: 22, display: "flex", flexDirection: "column", gap: 20 }}>
      {items.map((x, i) => { const q = clamp((lt - 0.5 - i * 0.45) / 0.3); const mono = x.startsWith("`");
        return <div key={i} style={{ padding: "16px 20px", borderRadius: 20, background: "#FFFDF5", border: "4px solid #0B0614", boxShadow: "6px 6px 0 #0B0614", fontSize: mono ? 30 : 36, fontFamily: mono ? MONO : FONT, fontWeight: 800, color: "#0B0614", lineHeight: 1.2, opacity: q, transform: `translateY(${(1 - q) * 30}px) scale(${0.92 + 0.08 * bk(q)})` }}>{mono ? x.replace(/`/g, "") : x}</div>; })}
    </div>
    {sg.tag && <div style={{ marginTop: 18, fontSize: 24, fontWeight: 800, color: "#0B0614", opacity: clamp((lt - 1.2) / 0.4) }}>Source: {sg.tag}</div>}
  </div>;
};
