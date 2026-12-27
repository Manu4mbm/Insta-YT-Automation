import React from "react";
// "Aaj Ka AI" identity (Dec 2026): signal yellow + ink + the red live dot. One family, two widths.
export const N = { yellow: "#FFDD00", ink: "#0C0C0E", white: "#FFFFFF", red: "#FF2F1F", blue: "#1B45FF", green: "#00B868", violet: "#7B2CFF", grey: "#E9E9EC", mute: "#6B6B73" };
export const F = "Archivo, Inter, sans-serif";
export const HEAD: React.CSSProperties = { fontFamily: F, fontWeight: 900, fontStretch: "70%", textTransform: "uppercase", letterSpacing: "-0.008em", wordSpacing: "0.1em", lineHeight: 0.9 };
export const TEXT: React.CSSProperties = { fontFamily: F, fontWeight: 750 as any, fontStretch: "92%", lineHeight: 1.15 };
// category → tag label and colour. The colour is also the reel's second colour.
export const CATS: Record<string, { label: string; color: string; on: string }> = {
  badi: { label: "Badi khabar", color: N.red, on: N.white },
  tool: { label: "Naya tool", color: N.blue, on: N.white },
  alert: { label: "Alert", color: N.red, on: N.white },
  trick: { label: "Kaam ki trick", color: N.green, on: N.ink },
  saal: { label: "2025 vs 2026", color: N.violet, on: N.white },
  ajab: { label: "Ajab AI", color: N.violet, on: N.white },
};
export const GROUNDS: Record<string, { bg: string; fg: string; tone: string }> = {
  yellow: { bg: N.yellow, fg: N.ink, tone: "#FFE94D" }, white: { bg: N.white, fg: N.ink, tone: "#F1F1F3" },
  ink: { bg: N.ink, fg: N.white, tone: "#1B1B20" }, red: { bg: N.red, fg: N.white, tone: "#FF4A38" },
  blue: { bg: N.blue, fg: N.white, tone: "#3459FF" }, green: { bg: N.green, fg: N.ink, tone: "#16CB7B" }, violet: { bg: N.violet, fg: N.white, tone: "#8D49FF" },
};
export const cl = (x: number, a = 0, b = 1) => Math.min(b, Math.max(a, x));
export const rp = (t: number, a: number, b: number) => cl((t - a) / (b - a));
export const xo = (x: number) => (x >= 1 ? 1 : 1 - Math.pow(2, -10 * cl(x)));           // fast out, long settle
export const bk = (x: number, c = 1.9) => { const y = cl(x) - 1; return 1 + (c + 1) * y * y * y + c * y * y; };
export const io = (x: number) => { const y = cl(x); return y < 0.5 ? 4 * y * y * y : 1 - Math.pow(-2 * y + 2, 3) / 2; };

/** Devu, redrawn as the "i" of Ai: an ink stem with eyes, and the red live dot floating above it. */
export type Mood = "calm" | "wow" | "doubt" | "wink" | "read";
export const Devu: React.FC<{ t: number; size: number; body?: string; eye?: string; dot?: string; mood?: Mood; talk?: boolean; still?: boolean }> = ({ t, size, body = N.ink, eye = N.white, dot = N.red, mood = "calm", talk, still }) => {
  const b = still ? 0 : Math.sin(t * 3.2); const blink = !still && t % 2.9 > 2.78 ? 0.1 : 1; const lk = still ? 0 : Math.sin(t * 0.8) * 5;
  const pup = body; const m = talk && !still ? Math.abs(Math.sin(t * 11)) : 0;
  const E = (x: number, kind: string) => kind === "arc" ? <path d={`M ${x - 13} 128 Q ${x} 108 ${x + 13} 128`} stroke={eye} strokeWidth={8} fill="none" strokeLinecap="round" />
    : kind === "flat" ? <rect x={x - 14} y={118} width={28} height={9} rx={4.5} fill={eye} />
    : <g transform={`translate(${x} 122) scale(1 ${blink})`}><ellipse rx={mood === "wow" ? 17 : 14} ry={mood === "wow" ? 21 : 17} fill={eye} /><circle cx={lk} cy={mood === "read" ? 6 : 1} r={mood === "wow" ? 6 : 7} fill={pup} /></g>;
  return <svg viewBox="0 0 120 270" width={size} height={size * 2.25} style={{ overflow: "visible", display: "block" }}>
    <circle cx={60} cy={34 + b * 5} r={27} fill={dot} />
    <rect x={12} y={78} width={96} height={180} rx={14} fill={body} />
    {E(40, mood === "wink" ? "arc" : "eye")}{E(80, mood === "doubt" ? "flat" : "eye")}
    {mood === "wow" ? <ellipse cx={60} cy={164} rx={9} ry={11} fill={eye} /> : <rect x={46} y={158 - m * 5} width={28} height={7 + m * 11} rx={3.5 + m * 4} fill={eye} />}
  </svg>;
};
/** The mark: "A" + Devu as the i. */
export const Mark: React.FC<{ h: number; color?: string; eye?: string; t?: number; still?: boolean; dot?: string }> = ({ h, color = N.ink, eye = N.yellow, t = 0, still = true, dot = N.red }) =>
  <div style={{ display: "flex", alignItems: "flex-end", gap: h * 0.045, height: h }}>
    <svg viewBox="0 0 200 180" height={h * 0.667} style={{ display: "block", overflow: "visible" }}><path d="M 0 180 L 62 0 L 138 0 L 200 180 L 144 180 L 134 146 L 66 146 L 56 180 Z M 80 102 L 120 102 L 100 36 Z" fillRule="evenodd" fill={color} /></svg>
    <div style={{ marginBottom: -h * 0.0445 }}><Devu t={t} size={h * 0.4444} body={color} eye={eye} still={still} dot={dot} /></div>
  </div>;

/** Largest size (≤ want) at which every headline line fits in `max` px. Measured in the real font. */
const memo: Record<string, number> = {};
export const fit = (lines: string[], want: number, max: number): number => { const k = lines.join("|") + want + ":" + max; if (memo[k]) return memo[k]; let out = want;
  if (typeof document !== "undefined") { const e = document.createElement("div"); e.style.cssText = `position:absolute;left:-9999px;top:0;white-space:nowrap;font-family:${F};font-weight:900;font-stretch:70%;text-transform:uppercase;letter-spacing:-0.008em;word-spacing:0.1em;font-size:200px;line-height:1`; document.body.appendChild(e);
    for (const l of lines) { const hl = l.startsWith("*"); e.textContent = hl ? l.slice(1) : l; const w = e.getBoundingClientRect().width / (e.offsetWidth ? e.getBoundingClientRect().width / e.offsetWidth : 1) / 200 + (hl ? 0.2 : 0); out = Math.min(out, max / w); } document.body.removeChild(e); }
  return (memo[k] = Math.floor(out)); };
