import React from "react";
import { AbsoluteFill } from "remotion";

// Code-built transitions placed on shot boundaries, plus a light film grain.
const rnd = (i: number, k: number) => { const v = Math.sin(i * 12.9898 + k * 78.233) * 43758.5453; return v - Math.floor(v); };
export type TransKind = "pixel" | "vhs" | "slab" | "iris" | "none";
export const HALF = 0.28; // seconds before/after a cut

// p runs 0 → 1 across the cut; 0.5 is the cut itself
export const Pixel: React.FC<{ p: number; seed: number }> = ({ p, seed }) => {
  const C = 9, R = 16, w = 1080 / C, h = 1920 / R;
  const cols = ["#7C5CFF", "#FFD23F", "#5EF0FF", "#FF5FA2", "#0B0614"];
  return <AbsoluteFill style={{ pointerEvents: "none" }}>
    {Array.from({ length: C * R }).map((_, i) => {
      const cx = i % C, cy = Math.floor(i / C);
      const d = (rnd(i, seed) * 0.35 + (cx + cy) / (C + R) * 0.4);
      const inP = Math.max(0, Math.min(1, (p - d * 0.5) / 0.25)); // grow in
      const outP = Math.max(0, Math.min(1, (p - 0.5 - d * 0.5) / 0.25)); // shrink out
      const s = inP * (1 - outP);
      if (s <= 0.001) return null;
      return <div key={i} style={{ position: "absolute", left: cx * w, top: cy * h, width: w + 1, height: h + 1, background: cols[Math.floor(rnd(i, seed + 3) * cols.length)], transform: `scale(${s})`, borderRadius: 6 * (1 - s) }} />;
    })}
  </AbsoluteFill>;
};

export const Vhs: React.FC<{ p: number; f: number }> = ({ p, f }) => {
  const k = 1 - Math.abs(p - 0.5) * 2; // 0 → 1 at the cut → 0
  if (k <= 0) return null;
  return <AbsoluteFill style={{ pointerEvents: "none", mixBlendMode: "screen" }}>
    {Array.from({ length: 7 }).map((_, i) => {
      const y = rnd(i, f) * 1920, hh = 20 + rnd(i, f + 1) * 120;
      return <div key={i} style={{ position: "absolute", left: 0, right: 0, top: y, height: hh * k, background: i % 2 ? `rgba(255,40,120,${0.35 * k})` : `rgba(40,220,255,${0.35 * k})`, transform: `translateX(${(rnd(i, f + 2) - 0.5) * 200 * k}px)` }} />;
    })}
    <div style={{ position: "absolute", inset: 0, background: "repeating-linear-gradient(rgba(255,255,255,0.08) 0 2px, transparent 2px 6px)", opacity: k }} />
    <div style={{ position: "absolute", left: 40, top: 60, fontFamily: "'JetBrains Mono'", fontSize: 44, color: "#fff", opacity: k, textShadow: "3px 0 #ff2a7a, -3px 0 #2ad8ff" }}>▶ PLAY</div>
  </AbsoluteFill>;
};

// jitter to apply to the content layer during a VHS cut
export const vhsJitter = (p: number, f: number) => { const k = Math.max(0, 1 - Math.abs(p - 0.5) * 2); return { x: (rnd(f, 9) - 0.5) * 40 * k, skew: (rnd(f, 7) - 0.5) * 6 * k, hue: 40 * k * (rnd(f, 5) - 0.5) }; };

export const Grain: React.FC<{ f: number; o?: number }> = ({ f, o = 0.07 }) => <svg width={1080} height={1920} style={{ position: "absolute", inset: 0, opacity: o, mixBlendMode: "overlay", pointerEvents: "none" }}>
  <filter id={`g${f % 6}`}><feTurbulence type="fractalNoise" baseFrequency="0.85" numOctaves={2} seed={f % 6} /><feColorMatrix type="saturate" values="0" /></filter>
  <rect width={1080} height={1920} filter={`url(#g${f % 6})`} />
</svg>;

// which cut (if any) are we near? returns kind, progress and index
export const nearCut = (t: number, cuts: number[], kinds: TransKind[]) => {
  for (let i = 0; i < cuts.length; i++) { const c = cuts[i]; if (t > c - HALF && t < c + HALF) return { kind: kinds[i % kinds.length], p: (t - (c - HALF)) / (2 * HALF), i }; }
  return null;
};

const io = (x: number) => { const c = Math.max(0, Math.min(1, x)); return c < 0.5 ? 16 * c ** 5 : 1 - Math.pow(-2 * c + 2, 5) / 2; };
// diagonal colour slab with a black leading edge: sweeps in, covers the cut, sweeps out the other side
export const Slab: React.FC<{ p: number; color: string; color2: string }> = ({ p, color, color2 }) => {
  const x = -1700 + io(p) * 3400;
  return <AbsoluteFill style={{ pointerEvents: "none", overflow: "hidden" }}>
    <div style={{ position: "absolute", top: -600, height: 3100, width: 1500, left: x - 200, transform: "rotate(18deg)", background: "#0B0614" }} />
    <div style={{ position: "absolute", top: -600, height: 3100, width: 1300, left: x - 100, transform: "rotate(18deg)", background: color }} />
    <div style={{ position: "absolute", top: -600, height: 3100, width: 260, left: x + 1000, transform: "rotate(18deg)", background: color2 }} />
    {Array.from({ length: 10 }).map((_, i) => <div key={i} style={{ position: "absolute", left: x + 1300 + rnd(i, 4) * 300, top: rnd(i, 5) * 1920, width: 180 + rnd(i, 6) * 260, height: 10, borderRadius: 5, background: "#0B0614", opacity: 1 - Math.abs(p - 0.5) * 2 }} />)}
  </AbsoluteFill>;
};
// circle iris in the next shot's colour: opens from the centre, then opens onward to reveal
export const Iris: React.FC<{ p: number; color: string }> = ({ p, color }) => {
  const r1 = io(Math.min(1, p * 2)) * 1300; // fill circle grows to cover
  const r2 = p < 0.5 ? 0 : io((p - 0.5) * 2) * 1300; // hole grows to reveal
  if (p >= 1) return null;
  return <AbsoluteFill style={{ pointerEvents: "none" }}>
    <svg width={1080} height={1920} style={{ position: "absolute", inset: 0 }}>
      <defs><mask id="irisM"><rect width={1080} height={1920} fill="#fff" /><circle cx={540} cy={960} r={r2} fill="#000" /></mask></defs>
      <circle cx={540} cy={960} r={r1} fill={color} stroke="#0B0614" strokeWidth={18} mask="url(#irisM)" />
    </svg></AbsoluteFill>;
};
