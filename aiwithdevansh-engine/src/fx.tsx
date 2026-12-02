import React from "react";
export const clamp = (v: number, a = 0, b = 1) => Math.min(b, Math.max(a, v));
export const ramp = (t: number, a: number, b: number) => clamp((t - a) / (b - a));
export const eo = (x: number) => 1 - Math.pow(1 - clamp(x), 3);
export const bk = (x: number) => { const c = 1.70158 * 1.2, y = clamp(x) - 1; return 1 + (c + 1) * y * y * y + c * y * y; };
export const hash = (s: string) => { let h = 2166136261; for (let i = 0; i < s.length; i++) h = Math.imul(h ^ s.charCodeAt(i), 16777619); return (h >>> 0) / 4294967295; };
// *key*  -> key word colour (same markup as the reference headlines)
export const Rich: React.FC<{ s: string; kc: string }> = ({ s, kc }) => {
  const parts = s.split(/(\*[^*]+\*)/g).filter(Boolean);
  return <>{parts.map((p, i) => p.startsWith("*")
    ? <span key={i} style={{ color: kc }}>{p.slice(1, -1)}</span>
    : <span key={i}>{p}</span>)}</>;
};
