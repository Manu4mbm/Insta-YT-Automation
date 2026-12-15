import React from "react";
import { AbsoluteFill } from "remotion";
import { Mascot } from "./Mascot";
import { PopBg, INK } from "./Pop";

// Channel art for AI with Devansh (YouTube): profile picture 800x800, banner 2048x1152 (safe area 1235x338 centred).
export const BrandDP: React.FC = () => <AbsoluteFill style={{ overflow: "hidden", borderRadius: 0 }}>
  <AbsoluteFill style={{ background: "linear-gradient(150deg, #FF2E88 0%, #8A2BFF 60%, #2B6BFF 100%)" }} />
  <AbsoluteFill style={{ backgroundImage: "repeating-linear-gradient(135deg, rgba(255,255,255,0.10) 0 18px, transparent 18px 48px)" }} />
  <div style={{ position: "absolute", left: 400 - 300, top: 400 - 300, width: 600, height: 600, borderRadius: "50%", border: `16px solid ${INK}`, opacity: 0.25 }} />
  <Mascot t={0.6} mood="happy" x={400} y={345} size={420} />
  <div style={{ position: "absolute", left: 0, right: 0, bottom: 110, textAlign: "center" }}>
    <span style={{ fontFamily: "Inter", fontWeight: 900, fontSize: 56, color: "#FFE14D", background: INK, padding: "6px 24px 10px", borderRadius: 16, letterSpacing: 1 }}>AI · Devansh</span>
  </div>
</AbsoluteFill>;

export const BrandBanner: React.FC = () => <AbsoluteFill style={{ overflow: "hidden" }}>
  <AbsoluteFill style={{ background: "linear-gradient(120deg, #FF2E88 0%, #FF8A00 32%, #8A2BFF 68%, #2B6BFF 100%)" }} />
  <AbsoluteFill style={{ backgroundImage: "repeating-linear-gradient(135deg, rgba(255,255,255,0.10) 0 26px, transparent 26px 70px)" }} />
  <AbsoluteFill style={{ backgroundImage: "radial-gradient(rgba(11,6,20,0.20) 22%, transparent 24%)", backgroundSize: "34px 34px", maskImage: "linear-gradient(90deg, #000 0%, transparent 30%, transparent 70%, #000 100%)" }} />
  {/* decorative shapes outside the safe area */}
  {[[180, 260, 140], [1880, 300, 120], [260, 900, 110], [1800, 880, 150]].map(([x, y, s], i) => <div key={i} style={{ position: "absolute", left: x - s / 2, top: y - s / 2, width: s, height: s, borderRadius: "50%", border: `16px solid ${i % 2 ? "#fff" : INK}` }} />)}
  {/* safe area 1235x338 centred at (1024,576): left 406 .. 1641, top 407 .. 745 */}
  <Mascot t={0.6} mood="happy" x={540} y={560} size={230} />
  <div style={{ position: "absolute", left: 670, top: 455, width: 980, whiteSpace: "nowrap" }}>
    <div style={{ fontFamily: "Inter", fontWeight: 900, fontSize: 100, lineHeight: 1, color: "#fff", textShadow: `6px 6px 0 ${INK}` }}>AI with <span style={{ color: "#FFE14D", background: INK, padding: "0 18px 8px", borderRadius: 16, textShadow: "none" }}>Devansh</span></div>
    <div style={{ marginTop: 26, fontFamily: "Inter", fontWeight: 800, fontSize: 40, color: INK }}>AI tips · tools · news — Hinglish mein</div>
  </div>
</AbsoluteFill>;
