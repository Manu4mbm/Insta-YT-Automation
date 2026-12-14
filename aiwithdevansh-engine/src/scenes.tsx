import React from "react";
import { C, FONT, TILES } from "./theme";
import { clamp, ramp, eo, bk } from "./fx";

// Illustration tile: gradient art with a simple vector glyph (no copied artwork)
export const Tile: React.FC<{ i: number; glyph?: "sun" | "slash" | "star" | "wave" }> = ({ i, glyph = "sun" }) => {
  const [a, b] = TILES[i % TILES.length];
  return <div style={{ width: "100%", height: "100%", borderRadius: 44, background: `linear-gradient(170deg, ${a}, ${b})`, position: "relative", overflow: "hidden" }}>
    <svg viewBox="0 0 100 100" style={{ position: "absolute", inset: "18%", width: "64%", height: "64%" }}>
      {glyph === "sun" && <><circle cx="50" cy="50" r="22" fill="#FFF7E0" /><path d="M50 4 V18 M50 82 V96 M4 50 H18 M82 50 H96" stroke="#FFF7E0" strokeWidth="5" strokeLinecap="round" /></>}
      {glyph === "slash" && <text x="50" y="72" textAnchor="middle" fontSize="110" fontWeight="900" fill="#1B0B2E" fontFamily={FONT}>/</text>}
      {glyph === "star" && <path d="M50 6 L61 38 L95 38 L67 58 L78 92 L50 72 L22 92 L33 58 L5 38 L39 38 Z" fill="#FFF7E0" />}
      {glyph === "wave" && <path d="M4 60 Q25 30 46 60 T88 60" stroke="#FFF7E0" strokeWidth="9" fill="none" strokeLinecap="round" />}
    </svg></div>;
};

// Tilted card in a stack
export const Card: React.FC<{ x: number; y: number; rot: number; s: number; w?: number; h?: number; children?: React.ReactNode; shadow?: string }> = ({ x, y, rot, s, w = 420, h = 760, children, shadow = C.magenta }) => (
  <div style={{ position: "absolute", left: x - w / 2, top: y - h / 2, width: w, height: h, borderRadius: 60, background: "#0E0A1C",
    border: "4px solid rgba(255,255,255,0.9)", boxShadow: `0 40px 90px rgba(0,0,0,0.6), 0 0 70px ${shadow}`,
    transform: `rotate(${rot}deg) scale(${s})`, overflow: "hidden", padding: 26, boxSizing: "border-box" }}>{children}</div>
);

// Fake app window (illustrative mock, drawn in code, not a real screenshot)
export const Window: React.FC<{ title: string; x?: number; y: number; w?: number; children: React.ReactNode; rot?: number; s?: number }> = ({ title, x = 540, y, w = 900, children, rot = 0, s = 1 }) => (
  <div style={{ position: "absolute", left: x - w / 2, top: y, width: w, background: C.panel, borderRadius: 34, border: `2px solid ${C.panelLine}`,
    boxShadow: `0 30px 80px rgba(0,0,0,0.55), 0 0 50px rgba(34,211,238,0.18)`, transform: `rotate(${rot}deg) scale(${s})`, fontFamily: FONT, color: C.ink, overflow: "hidden" }}>
    <div style={{ display: "flex", alignItems: "center", gap: 12, padding: "18px 26px", borderBottom: `2px solid ${C.glassLine}` }}>
      <span style={{ width: 16, height: 16, borderRadius: 8, background: "#FF5F57" }} /><span style={{ width: 16, height: 16, borderRadius: 8, background: "#FEBC2E" }} /><span style={{ width: 16, height: 16, borderRadius: 8, background: "#28C840" }} />
      <span style={{ marginLeft: 18, fontSize: 30, color: C.mute }}>{title}</span></div>
    <div style={{ padding: 34 }}>{children}</div></div>
);

// Checklist row with a pop-in tick and a coloured progress bar
export const Check: React.FC<{ text: string; at: number; lt: number; color?: string }> = ({ text, at, lt, color = C.lime }) => {
  const p = eo(ramp(lt, at, at + 0.35));
  return <div style={{ display: "flex", alignItems: "center", gap: 24, fontSize: 52, fontWeight: 800, opacity: p, transform: `translateX(${(1 - p) * 60}px)`, margin: "22px 0", color: C.ink }}>
    <div style={{ width: 62, height: 62, borderRadius: 31, background: color, display: "flex", alignItems: "center", justifyContent: "center", fontSize: 38, color: "#0B0614", fontWeight: 900, transform: `scale(${bk(clamp((lt - at) / 0.3))})` }}>✓</div>
    <span>{text}</span></div>;
};

export const Bar: React.FC<{ lt: number; at: number; to: number }> = ({ lt, at, to }) => (
  <div style={{ height: 18, borderRadius: 9, background: "rgba(255,255,255,0.12)", marginTop: 26, overflow: "hidden" }}>
    <div style={{ height: "100%", width: `${to * eo(ramp(lt, at, at + 1.2)) * 100}%`, background: `linear-gradient(90deg, ${C.cyan}, ${C.lime})`, borderRadius: 9 }} /></div>
);

// Caption pill, word by word; keyword in key colour
export const CAP = { pop: false };
export const CaptionPill: React.FC<{ text: string; start: number; t: number; keyword: string }> = ({ text, start, t, keyword }) => {
  const words = text.split(" ");
  return <div style={{ position: "absolute", left: 0, right: 0, top: 1600, display: "flex", justifyContent: "center" }}>
    <div style={CAP.pop ? { background: "#FFFFFF", borderRadius: 26, padding: "22px 44px", fontFamily: FONT, fontSize: 62, fontWeight: 900, color: "#0B0614", textAlign: "center", maxWidth: 940, border: "6px solid #0B0614", boxShadow: "10px 10px 0 #0B0614" } : { background: "rgba(10,6,20,0.85)", borderRadius: 60, padding: "26px 48px", fontFamily: FONT, fontSize: 60, fontWeight: 800, color: C.ink, textAlign: "center", maxWidth: 940, boxShadow: `0 0 40px ${C.magenta}55` }}>
      {words.map((w, i) => { const pop = clamp((t - start - i * 0.12) / 0.12);
        const isKey = w.replace(/[^A-Za-z]/g, "") === keyword;
        return <span key={i} style={{ display: "inline-block", marginRight: 14, opacity: pop, transform: `scale(${0.7 + 0.3 * bk(pop)})`, color: isKey ? (CAP.pop ? "#E0157A" : C.key) : (CAP.pop ? "#0B0614" : C.ink) }}>{w}</span>; })}
    </div></div>;
};
