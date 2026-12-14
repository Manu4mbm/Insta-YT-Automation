import React from "react";
import { AbsoluteFill } from "remotion";

// "Pop" theme: bright saturated grounds, crisp black keylines, hard shadows, energetic motion.
// Motion language (from iart-ai/motion-skills "Energetic" preset): 100–250 ms moves, expo-out, 15–30 % overshoot, fast cuts.
export const POPS: [string, string][] = [
  ["#FF2E88", "#FF8A00"], // hot pink → orange
  ["#2B6BFF", "#8A2BFF"], // electric blue → violet
  ["#00C2A8", "#B8F000"], // teal → lime
  ["#FFB800", "#FF4D2E"], // amber → red-orange
  ["#00B4FF", "#00E0C6"], // sky → aqua
  ["#8A2BFF", "#FF2E88"], // violet → pink
];
export const INK = "#0B0614";
const cl = (x: number) => Math.max(0, Math.min(1, x));
export const expo = (x: number) => (x >= 1 ? 1 : 1 - Math.pow(2, -10 * cl(x)));
export const back = (x: number, c = 2.2) => { const t = cl(x); return 1 + (c + 1) * Math.pow(t - 1, 3) + c * Math.pow(t - 1, 2); };

export const PopBg: React.FC<{ t: number; i: number }> = ({ t, i }) => {
  const [a, b] = POPS[((i % POPS.length) + POPS.length) % POPS.length];
  const shapes = [
    { x: 120, y: 520, s: 150, k: "ring" }, { x: 930, y: 640, s: 110, k: "tri" }, { x: 160, y: 1380, s: 120, k: "zig" },
    { x: 960, y: 1300, s: 160, k: "ring" }, { x: 540, y: 1840, s: 90, k: "plus" }, { x: 860, y: 420, s: 70, k: "plus" },
  ];
  return <AbsoluteFill>
    <AbsoluteFill style={{ background: `linear-gradient(160deg, ${a} 0%, ${b} 100%)` }} />
    {/* moving diagonal stripes */}
    <AbsoluteFill style={{ backgroundImage: "repeating-linear-gradient(135deg, rgba(255,255,255,0.10) 0 26px, transparent 26px 70px)", backgroundPosition: `${(t * 60) % 99}px 0`, opacity: 0.9 }} />
    {/* halftone dots, bottom */}
    <AbsoluteFill style={{ backgroundImage: "radial-gradient(rgba(11,6,20,0.22) 22%, transparent 24%)", backgroundSize: "34px 34px", maskImage: "linear-gradient(transparent 55%, #000 100%)" }} />
    {shapes.map((s, k) => {
      const dx = Math.sin(t * 1.3 + k) * 18, dy = Math.cos(t * 1.1 + k * 2) * 22, rot = t * (k % 2 ? 40 : -30);
      const st: React.CSSProperties = { position: "absolute", left: s.x - s.s / 2 + dx, top: s.y - s.s / 2 + dy, width: s.s, height: s.s, transform: `rotate(${rot}deg)` };
      if (s.k === "ring") return <div key={k} style={{ ...st, borderRadius: "50%", border: `14px solid ${k % 2 ? "#fff" : INK}` }} />;
      if (s.k === "tri") return <svg key={k} style={st} viewBox="0 0 100 100"><polygon points="50,6 96,92 4,92" fill="none" stroke="#fff" strokeWidth={12} strokeLinejoin="round" /></svg>;
      if (s.k === "zig") return <svg key={k} style={st} viewBox="0 0 100 60"><polyline points="4,50 24,10 44,50 64,10 84,50 96,26" fill="none" stroke={INK} strokeWidth={10} strokeLinejoin="round" strokeLinecap="round" /></svg>;
      return <svg key={k} style={st} viewBox="0 0 100 100"><path d="M50 10 V90 M10 50 H90" stroke="#fff" strokeWidth={16} strokeLinecap="round" /></svg>;
    })}
  </AbsoluteFill>;
};

// headline: words slam in one by one with overshoot; *key* words sit on a black sticker
export const PopHead: React.FC<{ head: string; lt: number }> = ({ head, lt }) => {
  const parts: { w: string; key: boolean }[] = [];
  head.split(/(\*[^*]+\*)/).forEach((seg) => { const key = seg.startsWith("*"); seg.replace(/\*/g, "").split(" ").filter(Boolean).forEach((w) => parts.push({ w, key })); });
  const len = head.replace(/\*/g, "").length; const fs = len > 18 ? 96 : 118;
  return <div style={{ position: "absolute", top: 140, left: 40, right: 40, display: "flex", flexWrap: "wrap", justifyContent: "center", gap: "6px 22px", fontFamily: "Inter", fontWeight: 900, fontSize: fs, lineHeight: 1.08 }}>
    {parts.map((p, i) => { const q = cl((lt - i * 0.07) / 0.22); const s = back(q);
      return <span key={i} style={{ display: "inline-block", opacity: q > 0 ? 1 : 0, transform: `translateY(${(1 - s) * 90}px) scale(${0.6 + 0.4 * s}) rotate(${p.key ? -3 : 0}deg)`,
        color: p.key ? "#FFE14D" : "#FFFFFF", background: p.key ? INK : "transparent", padding: p.key ? "0 18px 6px" : 0, borderRadius: p.key ? 14 : 0,
        textShadow: p.key ? "none" : `5px 5px 0 ${INK}`, WebkitTextStroke: p.key ? "0" : `3px ${INK}`, boxShadow: p.key ? "8px 8px 0 rgba(255,255,255,0.9)" : "none" }}>{p.w}</span>; })}
  </div>;
};

// crash-zoom punch at the start of a shot (6 frames in, small overshoot settle), per video-shotcraft "crash-zoom-punch"
export const punch = (lt: number) => { if (lt > 0.5) return { s: 1, r: 0 }; const q = expo(lt / 0.2); const settle = lt > 0.2 ? Math.sin((lt - 0.2) / 0.3 * Math.PI) * 0.025 * (1 - (lt - 0.2) / 0.3) : 0; return { s: 1.16 - 0.16 * q - settle, r: (1 - q) * -2.5 }; };
