import React from "react";
import { AbsoluteFill } from "remotion";

// Code-built transitions placed on shot boundaries, plus a light film grain.
const rnd = (i: number, k: number) => { const v = Math.sin(i * 12.9898 + k * 78.233) * 43758.5453; return v - Math.floor(v); };
export type TransKind = "pixel" | "vhs" | "none";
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
