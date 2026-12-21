import React from "react";
import { C, FONT } from "./theme";

// Reusable app-style scenes for weekly reels. Data comes from the shot: text, sub, items, pairs.
const cl = (x: number) => Math.max(0, Math.min(1, x));
const eo = (x: number) => 1 - Math.pow(1 - cl(x), 3);
const bk = (x: number) => { const t = cl(x), c = 1.7; return 1 + (c + 1) * Math.pow(t - 1, 3) + c * Math.pow(t - 1, 2); };
const r = (lt: number, a: number, b: number) => eo((lt - a) / (b - a));
const G = "linear-gradient(90deg,#4285F4,#9B72CB,#D96570)";
const MONO = "'JetBrains Mono'";

export const KT = { panel: "rgba(255,255,255,0.07)", solid: "#14141C", border: "2px solid rgba(255,255,255,0.16)", shadow: "none" as string, text: "none" as string };
export type KitShot = { scene?: string; text?: string; sub?: string; items?: string[]; pairs?: [string, string][]; delay?: number; pace?: number };

const Phone: React.FC<{ children: React.ReactNode; top?: number }> = ({ children, top = 470 }) => (
  <div style={{ position: "absolute", left: 190, top, width: 700, height: 1040, borderRadius: 80, background: "#0F0F14", border: "10px solid #2A2A35",
    boxShadow: "0 40px 120px rgba(0,0,0,0.6), 0 0 80px rgba(66,133,244,0.25)", overflow: "hidden", fontFamily: FONT, color: "#E8EAED" }}>
    <div style={{ height: 70, display: "flex", justifyContent: "space-between", alignItems: "center", padding: "0 46px", fontSize: 28, color: "#9AA0A6" }}><span>13:30</span><span>▮▮▮ ◔</span></div>
    {children}
  </div>);
const Box: React.FC<{ children: React.ReactNode; top?: number }> = ({ children, top = 560 }) => <div style={{ position: "absolute", left: 90, right: 90, top, fontFamily: FONT, color: C.ink, textShadow: KT.text }}>{children}</div>;
const Spark: React.FC<{ size: number; t: number }> = ({ size, t }) => <div style={{ width: size, height: size, background: G, transform: `rotate(${t * 40}deg)`, clipPath: "polygon(50% 0%, 61% 39%, 100% 50%, 61% 61%, 50% 100%, 39% 61%, 0% 50%, 39% 39%)" }} />;
const checker = { backgroundColor: "#fff", backgroundImage: "linear-gradient(45deg,#ddd 25%,transparent 25%,transparent 75%,#ddd 75%),linear-gradient(45deg,#ddd 25%,transparent 25%,transparent 75%,#ddd 75%)", backgroundSize: "40px 40px", backgroundPosition: "0 0,20px 20px" };

// a little poster: sky, sun, hills, a rocket object and a text line
const Sky: React.FC = () => <div style={{ position: "absolute", inset: 0, background: "linear-gradient(#FF9A5A,#FF5E7E 55%,#6B3FA0)" }}>
  <div style={{ position: "absolute", left: 300, top: 120, width: 160, height: 160, borderRadius: 80, background: "#FFE38A" }} />
  <div style={{ position: "absolute", left: -60, right: -60, bottom: -120, height: 300, borderRadius: "50%", background: "#3B1F6E" }} /></div>;
const Obj: React.FC<{ hue?: string }> = ({ hue = "#22D3EE" }) => <div style={{ position: "absolute", left: 230, top: 230, fontSize: 210, filter: `drop-shadow(0 10px 20px rgba(0,0,0,0.35))` }}><span style={{ display: "inline-block", width: 220, height: 220, borderRadius: 60, background: hue, boxShadow: "inset -20px -20px 0 rgba(0,0,0,0.15)" }} /></div>;
const Txt: React.FC = () => <div style={{ position: "absolute", left: 0, right: 0, top: 40, textAlign: "center", fontWeight: 900, fontSize: 84, color: "#fff", letterSpacing: 4, textShadow: "0 4px 0 rgba(0,0,0,0.25)" }}>SALE</div>;

export const Kit: React.FC<{ sh: KitShot; lt: number; t: number }> = ({ sh, lt, t }) => {
  const s = sh.scene ?? "";
  const items = sh.items ?? [];

  if (s === "layers") { // one picture splits into stacked layers
    const sp = r(lt, 1.0, 2.2), lab = r(lt, 2.0, 2.6);
    const names = ["Background", "Object", "Text"];
    return <Box top={600}>
      {[0, 1, 2].map((i) => <div key={i} style={{ position: "absolute", left: 40, top: 60, width: 600, height: 600, borderRadius: 30, overflow: "hidden",
        transform: `perspective(1600px) rotateX(${sp * 52}deg) rotateZ(${-sp * 18}deg) translateY(${(1 - i) * sp * 230}px)`, transformOrigin: "50% 50%",
        boxShadow: "0 30px 60px rgba(0,0,0,0.45)", ...(i === 0 ? {} : { background: sp > 0.05 ? "rgba(255,255,255,0.06)" : "transparent", border: sp > 0.05 ? "3px dashed rgba(255,255,255,0.5)" : "none" }) }}>
        {i === 0 && <Sky />}{i === 1 && <Obj />}{i === 2 && <Txt />}</div>)}
      {names.map((n, i) => <div key={n} style={{ position: "absolute", left: 690, top: 330 + (1 - i) * 175 * sp - 40, fontSize: 38, fontWeight: 800, color: [C.cyan, C.key, C.magenta][i], opacity: lab }}>← {n}</div>)}
    </Box>;
  }
  if (s === "fill") { // hidden area gets filled in
    const p = r(lt, 0.8, 2.0);
    return <Box top={640}><div style={{ position: "relative", width: 900, height: 620, borderRadius: 30, overflow: "hidden" }}>
      <Sky />
      <div style={{ position: "absolute", left: 230, top: 230, width: 220, height: 220, borderRadius: 60, border: "6px dashed #fff", background: `rgba(15,15,20,${0.85 * (1 - p)})` }} />
      <div style={{ position: "absolute", left: 470, top: 300, fontSize: 44, fontWeight: 800, color: "#fff", opacity: r(lt, 0.3, 0.6) }}>{p < 0.95 ? "khaali jagah…" : "✓ khud bhar diya"}</div>
    </div></Box>;
  }
  if (s === "sticker") { // transparent background
    const p = r(lt, 0.8, 1.6);
    return <Box top={620}><div style={{ position: "relative", width: 900, height: 700, borderRadius: 40, overflow: "hidden", ...checker }}>
      <div style={{ position: "absolute", inset: 0, opacity: 1 - p }}><Sky /></div>
      <div style={{ position: "absolute", left: 310, top: 180, width: 280, height: 280, borderRadius: 70, background: "#22D3EE", transform: `scale(${1 + 0.06 * Math.sin(t * 4)})`, boxShadow: "inset -24px -24px 0 rgba(0,0,0,0.15)" }} />
      <div style={{ position: "absolute", right: 30, bottom: 30, background: "#0B0614", color: C.key, fontWeight: 900, fontSize: 46, padding: "12px 28px", borderRadius: 20, opacity: p, transform: `scale(${bk(p)})` }}>PNG · transparent</div>
    </div></Box>;
  }
  if (s === "edit") { // change one thing only
    const p = r(lt, 1.0, 1.8);
    const hue = p < 0.5 ? "#22D3EE" : "#A3E635";
    return <Box top={640}><div style={{ position: "relative", width: 900, height: 620, borderRadius: 30, overflow: "hidden" }}>
      <Sky /><Obj hue={hue} /><Txt />
      <div style={{ position: "absolute", left: 210, top: 210, width: 260, height: 260, borderRadius: 70, border: `6px solid ${C.key}`, opacity: r(lt, 0.3, 0.7) }} />
    </div>
      <div style={{ display: "flex", gap: 30, marginTop: 40, fontSize: 42, fontWeight: 800 }}>
        <span style={{ color: C.lime, opacity: r(lt, 1.8, 2.2) }}>✓ sirf ye badla</span><span style={{ color: C.mute, opacity: r(lt, 2.2, 2.6) }}>baaki sab same</span></div></Box>;
  }
  if (s === "where") { // where it is available: app chips
    return <Box top={640}><div style={{ display: "flex", flexDirection: "column", gap: 34, alignItems: "center" }}>
      {items.map((x, i) => { const p = r(lt, 0.2 + i * 0.35, 0.6 + i * 0.35);
        return <div key={x} style={{ width: 760, padding: "38px 44px", borderRadius: 40, background: KT.panel, border: KT.border, boxShadow: KT.shadow, display: "flex", alignItems: "center", gap: 30, opacity: p, transform: `translateX(${(1 - p) * 200}px)` }}>
          <Spark size={70} t={t + i} /><span style={{ fontSize: 56, fontWeight: 800 }}>{x}</span><span style={{ marginLeft: "auto", fontSize: 50, color: C.lime }}>✓</span></div>; })}
      {sh.sub && <div style={{ fontSize: 44, color: C.key, fontWeight: 800, marginTop: 20, opacity: r(lt, 1.6, 2.0) }}>{sh.sub}</div>}
    </div></Box>;
  }
  if (s === "date") { // calendar page
    const [d, m] = (sh.text ?? "15 DEC").split(" ");
    const p = bk(r(lt, 0.1, 0.6));
    return <Box top={600}><div style={{ textAlign: "center" }}>
      <div style={{ display: "inline-block", width: 520, borderRadius: 50, overflow: "hidden", background: "#fff", transform: `scale(${p}) rotate(-4deg)`, boxShadow: "0 30px 80px rgba(0,0,0,0.5)" }}>
        <div style={{ background: "#EA4335", color: "#fff", fontSize: 70, fontWeight: 900, padding: "18px 0", letterSpacing: 6 }}>{m}</div>
        <div style={{ color: "#1F1F1F", fontSize: 290, fontWeight: 900, lineHeight: 1.1 }}>{d}</div></div>
      {sh.sub && <div style={{ marginTop: 60, fontSize: 58, fontWeight: 800, color: C.key, opacity: r(lt, 0.8, 1.2) }}>{sh.sub}</div>}
    </div></Box>;
  }
  if (s === "speaker") { // assistant -> Gemini on a speaker
    const sw = r(lt, 1.6, 2.2);
    return <Box top={620}><div style={{ position: "relative", height: 820, textAlign: "center" }}>
      {[0, 1, 2].map((i) => { const ph = ((t * 0.8 + i / 3) % 1); return <div key={i} style={{ position: "absolute", left: 450 - 160 - ph * 220, top: 330 - 160 - ph * 220, width: 320 + ph * 440, height: 320 + ph * 440, borderRadius: "50%", border: `4px solid ${sw > 0.5 ? "#9B72CB" : "#4285F4"}`, opacity: (1 - ph) * 0.6 }} />; })}
      <div style={{ position: "absolute", left: 290, top: 170, width: 320, height: 320, borderRadius: 160, background: "linear-gradient(#ECEAE6,#C9C5BE)", boxShadow: "0 30px 60px rgba(0,0,0,0.5)", display: "flex", alignItems: "center", justifyContent: "center" }}>
        <div style={{ opacity: 1 - sw, position: "absolute", display: "flex", gap: 14 }}>{["#4285F4", "#EA4335", "#FBBC05", "#34A853"].map((c) => <span key={c} style={{ width: 26, height: 26, borderRadius: 13, background: c }} />)}</div>
        <div style={{ opacity: sw, transform: `scale(${bk(sw)})` }}><Spark size={150} t={t} /></div></div>
      <div style={{ position: "absolute", left: 0, right: 0, top: 620, fontSize: 58, fontWeight: 900 }}>
        <span style={{ color: C.mute, textDecoration: sw > 0.5 ? "line-through" : "none" }}>Google Assistant</span><span style={{ color: C.key, opacity: sw }}>  →  Gemini</span></div>
    </div></Box>;
  }
  if (s === "path") { // settings path, step by step, ends with a request button
    const n = items.length; const d0 = sh.delay ?? 0.3, pc = sh.pace ?? 1.2; const step = lt < d0 ? 0 : Math.min(n + 1, Math.floor((lt - d0) / pc) + 1);
    return <Phone>
      <div style={{ padding: "30px 44px" }}>
        <div style={{ display: "flex", alignItems: "center", gap: 20, fontSize: 40, fontWeight: 800 }}><span style={{ fontSize: 56 }}>{sh.sub ? "⚙️" : "🏠"}</span>{sh.sub ?? "Google Home"}</div>
        {items.map((x, i) => { const on = step > i; const cur = step === i + 1;
          return <div key={x} style={{ marginTop: 26, padding: "30px 32px", borderRadius: 30, background: cur ? "rgba(138,180,248,0.16)" : "#1E1F24", border: `3px solid ${cur ? "#8AB4F8" : "transparent"}`, display: "flex", alignItems: "center", gap: 22, fontSize: 40, opacity: 0.35 + 0.65 * (on ? 1 : 0) }}>
            <span style={{ width: 54, height: 54, borderRadius: 27, background: on ? "#8AB4F8" : "#3C4043", color: "#0F0F14", fontWeight: 900, display: "flex", alignItems: "center", justifyContent: "center", fontSize: 32 }}>{i + 1}</span>{x}
            {cur && <span style={{ marginLeft: "auto", fontSize: 44 }}>👆</span>}</div>; })}
        <div style={{ marginTop: 40, padding: "30px", borderRadius: 40, background: step > n ? "#8AB4F8" : "#3C4043", color: "#0F0F14", fontSize: 42, fontWeight: 900, textAlign: "center", transform: `scale(${step > n ? bk(r(lt, d0 + n * pc, d0 + 0.4 + n * pc)) : 1})` }}>{sh.text ?? "Request early access"}</div>
      </div></Phone>;
  }
  if (s === "lang") { // language list with a missing item
    return <Box top={620}><div style={{ background: KT.solid, border: KT.border, boxShadow: KT.shadow, borderRadius: 40, padding: "34px 40px" }}>
      <div style={{ fontSize: 36, color: C.mute, marginBottom: 20 }}>{sh.sub ?? "Languages"}</div>
      <div style={{ display: "flex", flexWrap: "wrap", gap: 18 }}>{items.map((x, i) => <span key={x} style={{ fontSize: 40, padding: "12px 24px", borderRadius: 24, background: "rgba(255,255,255,0.08)", opacity: r(lt, 0.1 + i * 0.08, 0.3 + i * 0.08) }}>{x}</span>)}</div>
      <div style={{ marginTop: 40, fontSize: 60, fontWeight: 900, color: "#F28B82", opacity: r(lt, 1.4, 1.8), transform: `scale(${bk(r(lt, 1.4, 1.8))})`, transformOrigin: "left" }}>{sh.text ?? "Hindi ✕ abhi nahi"}</div>
    </div></Box>;
  }
  if (s === "retire") { // old items stamped RETIRED, new one slides in
    const st = bk(r(lt, sh.delay ?? 0.9, (sh.delay ?? 0.9) + 0.4)), nw = r(lt, 2.0, 2.6);
    return <Box top={600}>
      {items.map((x, i) => <div key={x} style={{ position: "relative", padding: "40px 44px", borderRadius: 36, background: KT.solid, marginTop: i ? 26 : 0, fontSize: 52, fontWeight: 800, color: C.mute, opacity: 1 - nw * 0.5 }}>🎙️ {x}
        <div style={{ position: "absolute", right: 30, top: 26, border: "6px solid #F28B82", color: "#F28B82", borderRadius: 14, padding: "4px 20px", fontSize: 44, fontWeight: 900, transform: `rotate(-8deg) scale(${st})`, opacity: st > 0.05 ? 1 : 0 }}>RETIRED</div></div>)}
      {sh.text && <div style={{ marginTop: 50, padding: "44px", borderRadius: 40, background: "linear-gradient(120deg,#10A37F,#22D3EE)", fontSize: 64, fontWeight: 900, color: "#06140F", opacity: nw, transform: `translateY(${(1 - nw) * 120}px)` }}>✨ {sh.text ?? "New"}{sh.sub && <div style={{ fontSize: 38, fontWeight: 700, marginTop: 8 }}>{sh.sub}</div>}</div>}
    </Box>;
  }
  if (s === "orb") { // voice orb with live waveform
    return <Box top={600}><div style={{ textAlign: "center" }}>
      <div style={{ display: "inline-block", width: 460, height: 460, borderRadius: 230, background: "radial-gradient(circle at 35% 30%, #E0F7FF, #22D3EE 45%, #3B5BDB 80%)", transform: `scale(${1 + 0.05 * Math.sin(t * 5)})`, boxShadow: "0 0 120px rgba(34,211,238,0.55)" }} />
      <div style={{ display: "flex", justifyContent: "center", alignItems: "center", gap: 12, height: 200, marginTop: 50 }}>{Array.from({ length: 26 }).map((_, i) => <div key={i} style={{ width: 14, borderRadius: 7, background: C.ink, height: 30 + 140 * Math.abs(Math.sin(t * 7 + i * 0.7)) * (0.4 + 0.6 * Math.abs(Math.sin(i * 1.3))) }} />)}</div>
      {sh.text && <div style={{ fontSize: 52, fontWeight: 800, color: C.key, marginTop: 30, opacity: r(lt, 0.5, 0.9) }}>{sh.text}</div>}
    </div></Box>;
  }
  if (s === "button") { // tap the voice button
    const tap = r(lt, 1.0, 1.3), ring = ((lt - 1.0) % 1.2) / 1.2;
    return <Phone>
      <div style={{ padding: "40px 44px" }}>
        <div style={{ fontSize: 44, fontWeight: 800 }}>ChatGPT</div>
        <div style={{ marginTop: 40, background: "#1E1F24", borderRadius: 30, padding: "26px 30px", fontSize: 36, color: "#9AA0A6" }}>Message…</div>
        <div style={{ position: "absolute", left: 0, right: 0, bottom: 150, textAlign: "center" }}>
          {lt > 1.0 && <div style={{ position: "absolute", left: 350 - 90 - ring * 120, top: -ring * 120, width: 180 + ring * 240, height: 180 + ring * 240, borderRadius: "50%", border: "4px solid #10A37F", opacity: 1 - ring }} />}
          <div style={{ display: "inline-flex", width: 180, height: 180, borderRadius: 90, background: tap > 0.5 ? "#10A37F" : "#2A2A35", alignItems: "center", justifyContent: "center", fontSize: 90, transform: `scale(${1 - 0.1 * Math.sin(Math.PI * tap)})` }}>🎙️</div>
          <div style={{ fontSize: 40, marginTop: 30, color: tap > 0.5 ? "#10A37F" : "#9AA0A6", fontWeight: 800 }}>{tap > 0.5 ? "Listening…" : "Tap to talk"}</div></div>
      </div></Phone>;
  }
  if (s === "money") { // revenue streams with on/off
    return <Box top={600}>
      <div style={{ padding: "36px 40px", borderRadius: 40, background: KT.solid, border: KT.border, boxShadow: KT.shadow, display: "flex", alignItems: "center", gap: 30 }}>
        <div style={{ width: 150, height: 150, borderRadius: 24, background: "linear-gradient(135deg,#FF3D8B,#7C3AED)", display: "flex", alignItems: "center", justifyContent: "center", fontSize: 80 }}>🎵</div>
        <div><div style={{ fontSize: 50, fontWeight: 900 }}>{sh.text ?? "AI Song"}</div><div style={{ fontSize: 34, color: C.mute }}>{sh.sub ?? "100% AI-generated"}</div></div></div>
      {(sh.pairs ?? []).map(([a, b], i) => { const dd = sh.delay ?? 0.8, pp = sh.pace ?? 0.9; const p = r(lt, dd + i * pp, dd + 0.4 + i * pp); const ok = b === "✓";
        return <div key={a} style={{ marginTop: 34, padding: "34px 40px", borderRadius: 34, display: "flex", alignItems: "center", fontSize: 50, fontWeight: 800, background: KT.solid, boxShadow: KT.shadow, border: `3px solid ${ok ? C.lime : "#F28B82"}`, opacity: p, transform: `translateX(${(1 - p) * -160}px)` }}>
          <span>{a}</span><span style={{ marginLeft: "auto", fontSize: 64, color: ok ? C.lime : "#F28B82" }}>{b}</span></div>; })}
    </Box>;
  }
  if (s === "stat") { // big number
    const p = bk(r(lt, 0.2, 0.7));
    return <Box top={680}><div style={{ textAlign: "center" }}>
      <div style={{ fontSize: 240, fontWeight: 900, lineHeight: 1, color: C.key, transform: `scale(${p})` }}>{sh.text}</div>
      <div style={{ fontSize: 56, fontWeight: 800, marginTop: 30, opacity: r(lt, 0.7, 1.1) }}>{sh.sub}</div>
      {items.map((x, i) => <div key={x} style={{ fontSize: 42, color: C.mute, marginTop: 24, opacity: r(lt, 1.3 + i * 0.4, 1.7 + i * 0.4) }}>{x}</div>)}
    </div></Box>;
  }
  if (s === "pairs") { // list of ✓ / ✕ rows
    return <Box top={640}>{(sh.pairs ?? []).map(([a, b], i) => { const p = r(lt, 0.3 + i * 0.7, 0.7 + i * 0.7); const ok = b === "✓";
      return <div key={a} style={{ marginTop: i ? 34 : 0, padding: "40px 44px", borderRadius: 36, display: "flex", alignItems: "center", gap: 24, fontSize: 52, fontWeight: 800, background: KT.panel, border: `3px solid ${ok ? C.lime : "#F28B82"}`, opacity: p, transform: `scale(${0.9 + 0.1 * bk(p)})` }}>
        <span style={{ fontSize: 70, color: ok ? C.lime : "#F28B82" }}>{b}</span>{a}</div>; })}</Box>;
  }
  if (s === "prompt") { // typing a prompt in a chat box
    const txt = sh.text ?? ""; const n = Math.floor(cl((lt - 0.3) / 1.8) * txt.length);
    return <Phone>
      <div style={{ padding: "40px 44px" }}>
        <div style={{ display: "flex", alignItems: "center", gap: 18, fontSize: 44, fontWeight: 800 }}><Spark size={56} t={t} />Gemini</div>
        <div style={{ marginTop: 300, fontSize: 60, fontWeight: 800, background: G, WebkitBackgroundClip: "text", color: "transparent", opacity: 1 - r(lt, 2.2, 2.6) }}>Kya samajhna hai?</div>
        {lt > 2.3 && <div style={{ marginTop: -60, marginLeft: 80, padding: "26px 32px", borderRadius: "34px 34px 8px 34px", background: "#303134", fontSize: 40, opacity: r(lt, 2.3, 2.6) }}>{txt}</div>}
        <div style={{ position: "absolute", left: 44, right: 44, bottom: 60, padding: "28px 30px", borderRadius: 50, background: "#1E1F24", border: "2px solid #3C4043", fontSize: 38, minHeight: 50 }}>
          {lt < 2.3 ? <>{txt.slice(0, n)}<span style={{ opacity: Math.floor(t * 3) % 2 }}>▌</span></> : <span style={{ color: "#9AA0A6" }}>Ask Gemini</span>}</div>
      </div></Phone>;
  }
  if (s === "sim") { // pendulum simulation with a slider that changes length
    const sl = 0.3 + 0.55 * (0.5 - 0.5 * Math.cos(cl((lt - 1.0) / 3) * Math.PI));
    const L = 180 + 300 * sl; const w = Math.sqrt(9.8 / (L / 100)); const th = 0.55 * Math.cos(w * t);
    const bx = 350 + Math.sin(th) * L, by = 140 + Math.cos(th) * L;
    return <Phone>
      <div style={{ padding: "26px 40px" }}>
        <div style={{ display: "flex", alignItems: "center", gap: 18, fontSize: 38, fontWeight: 800 }}><Spark size={48} t={t} />Interactive model</div>
        <div style={{ marginTop: 20, height: 640, borderRadius: 30, background: "#14161C", position: "relative", overflow: "hidden" }}>
          <svg width={620} height={640} style={{ position: "absolute", left: 0, top: 0 }}>
            <line x1={240} y1={140} x2={380} y2={140} stroke="#5F6368" strokeWidth={8} />
            <line x1={310} y1={140} x2={bx - 40} y2={by} stroke="#E8EAED" strokeWidth={4} />
            <circle cx={bx - 40} cy={by} r={36} fill="#8AB4F8" />
          </svg>
          <div style={{ position: "absolute", left: 24, bottom: 20, fontSize: 30, color: "#9AA0A6", fontFamily: MONO }}>T = {(2 * Math.PI / w).toFixed(2)} s</div></div>
        <div style={{ marginTop: 40, fontSize: 32, color: "#9AA0A6" }}>Length</div>
        <div style={{ position: "relative", marginTop: 26, height: 12, borderRadius: 6, background: "#3C4043" }}>
          <div style={{ width: `${sl * 100}%`, height: "100%", borderRadius: 6, background: "#8AB4F8" }} />
          <div style={{ position: "absolute", left: `calc(${sl * 100}% - 26px)`, top: -20, width: 52, height: 52, borderRadius: 26, background: "#fff", boxShadow: "0 4px 12px rgba(0,0,0,0.5)" }} /></div>
      </div></Phone>;
  }
  if (s === "grid") { // tiles of examples
    const icons = ["🌊", "🔦", "🪐", "🕰️", "🧲", "🧬"];
    return <Box top={620}><div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 30 }}>
      {items.map((x, i) => { const p = r(lt, 0.2 + i * 0.3, 0.6 + i * 0.3); return <div key={x} style={{ height: 300, borderRadius: 40, background: KT.panel, border: KT.border, boxShadow: KT.shadow, display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center", opacity: p, transform: `scale(${0.85 + 0.15 * bk(p)})` }}>
        <div style={{ fontSize: 120, transform: `rotate(${Math.sin(t * 2 + i) * 8}deg)` }}>{icons[i % icons.length]}</div><div style={{ fontSize: 46, fontWeight: 800, marginTop: 10 }}>{x}</div></div>; })}</div></Box>;
  }
  if (s === "note") { // simple highlighted note card
    const p = r(lt, 0.2, 0.6);
    return <Box top={700}><div style={{ padding: "50px 50px", borderRadius: 44, background: KT.solid, border: `4px solid ${C.key}`, boxShadow: KT.shadow, opacity: p, transform: `scale(${0.9 + 0.1 * bk(p)})` }}>
      <div style={{ fontSize: 110 }}>{items[0] ?? "💡"}</div>
      <div style={{ fontSize: 64, fontWeight: 900, marginTop: 20, lineHeight: 1.15 }}>{sh.text}</div>
      {sh.sub && <div style={{ fontSize: 42, color: C.mute, marginTop: 20 }}>{sh.sub}</div>}</div></Box>;
  }
  if (s === "chapter") { // big faded number + title (numbered list chapters)
    const p = bk(r(lt, 0.05, 0.45)), q = r(lt, 0.3, 0.7);
    return <Box top={560}><div style={{ position: "relative", height: 900 }}>
      <div style={{ position: "absolute", left: -20, top: -40, fontSize: 560, fontWeight: 900, lineHeight: 1, color: "rgba(255,255,255,0.22)", WebkitTextStroke: "8px #0B0614", opacity: 0.85 + 0.1 * Math.sin(t * 2), transform: `scale(${p})`, transformOrigin: "left top" }}>{sh.text}</div>
      <div style={{ position: "absolute", left: 0, right: 0, top: 470, opacity: q, transform: `translateY(${(1 - q) * 80}px)` }}>
        <div style={{ fontSize: 130 }}>{items[0] ?? "✨"}</div>
        <div style={{ fontSize: 76, fontWeight: 900, lineHeight: 1.1, marginTop: 10 }}>{sh.sub}</div>
        {items.slice(1).length > 0 && <div style={{ display: "flex", flexWrap: "wrap", gap: 16, marginTop: 30 }}>{items.slice(1).map((x, i) => <span key={x} style={{ fontSize: 40, fontWeight: 800, padding: "12px 26px", borderRadius: 30, background: KT.solid, border: KT.border, boxShadow: KT.shadow, opacity: r(lt, 0.7 + i * 0.25, 1.0 + i * 0.25) }}>{x}</span>)}</div>}
      </div></div></Box>;
  }
  if (s === "chat") { // messenger chat: items, ">" = me; sub = approval card
    const d0 = sh.delay ?? 0.3, pc = sh.pace ?? 0.9;
    return <Phone top={500}>
      <div style={{ height: 110, background: "#1F2C34", display: "flex", alignItems: "center", gap: 22, padding: "0 30px" }}>
        <div style={{ width: 70, height: 70, borderRadius: 35, background: "linear-gradient(135deg,#7C5CFF,#22D3EE)", display: "flex", alignItems: "center", justifyContent: "center", fontSize: 38 }}>✦</div>
        <div><div style={{ fontSize: 38, fontWeight: 800 }}>{sh.text ?? "Muse"}</div><div style={{ fontSize: 26, color: "#8696A0" }}>online</div></div></div>
      <div style={{ padding: "26px 28px", background: "#0B141A", height: 860 }}>
        {items.map((x, i) => { const me = x.startsWith(">"); const p = r(lt, d0 + i * pc, d0 + 0.3 + i * pc);
          return <div key={i} style={{ display: "flex", justifyContent: me ? "flex-end" : "flex-start", marginTop: 18, opacity: p, transform: `translateY(${(1 - p) * 30}px)` }}>
            <div style={{ maxWidth: 520, padding: "20px 26px", borderRadius: 26, background: me ? "#005C4B" : "#202C33", fontSize: 34, lineHeight: 1.3 }}>{me ? x.slice(1).trim() : x}</div></div>; })}
        {sh.sub && (() => { const p = bk(r(lt, d0 + items.length * pc, d0 + 0.4 + items.length * pc)); return <div style={{ marginTop: 26, padding: "26px", borderRadius: 26, background: "#202C33", border: `3px solid ${C.key}`, transform: `scale(${p})`, opacity: p > 0.02 ? 1 : 0 }}>
          <div style={{ fontSize: 32, fontWeight: 800 }}>🔒 {sh.sub}</div>
          <div style={{ display: "flex", gap: 20, marginTop: 20 }}><span style={{ flex: 1, textAlign: "center", padding: "16px", borderRadius: 20, background: "#00A884", color: "#0B141A", fontSize: 32, fontWeight: 900 }}>Allow</span><span style={{ flex: 1, textAlign: "center", padding: "16px", borderRadius: 20, background: "#3B4A54", fontSize: 32, fontWeight: 800 }}>Deny</span></div></div>; })()}
      </div></Phone>;
  }
  if (s === "toggle") { // settings rows, the "*" row switches off
    const off = r(lt, sh.delay ?? 1.4, (sh.delay ?? 1.4) + 0.35);
    return <Phone top={500}><div style={{ padding: "30px 40px" }}>
      <div style={{ fontSize: 46, fontWeight: 900 }}>⚙️ {sh.text ?? "Settings"}</div>
      {items.map((x, i) => { const star = x.startsWith("*"); const on = star ? 1 - off : 1;
        return <div key={i} style={{ marginTop: 26, padding: "30px 28px", borderRadius: 28, background: "#1E1F24", border: `3px solid ${star ? C.key : "transparent"}`, display: "flex", alignItems: "center", gap: 20, fontSize: 36, opacity: r(lt, 0.1 + i * 0.2, 0.4 + i * 0.2) }}>
          <span style={{ flex: 1, lineHeight: 1.25 }}>{star ? x.slice(1) : x}</span>
          <div style={{ width: 110, height: 62, borderRadius: 31, background: on > 0.5 ? "#34C759" : "#4A4A55", position: "relative", flexShrink: 0 }}>
            <div style={{ position: "absolute", top: 6, left: 6 + 48 * on, width: 50, height: 50, borderRadius: 25, background: "#fff" }} /></div>
          {star && lt > (sh.delay ?? 1.4) && <span style={{ position: "absolute", right: 60, marginTop: 120, fontSize: 70 }}>👆</span>}</div>; })}
      {sh.sub && <div style={{ marginTop: 40, fontSize: 36, color: C.lime, fontWeight: 800, opacity: off }}>✓ {sh.sub}</div>}
    </div></Phone>;
  }
  if (s === "versus") { // pairs[0] = names, rest = rows
    const ps = sh.pairs ?? []; const [h, ...rows] = ps; const d0 = sh.delay ?? 0.5, pc = sh.pace ?? 0.8;
    const cols = ["#10A37F", "#4285F4"];
    return <Box top={600}>
      <div style={{ display: "flex", gap: 24 }}>{(h ?? ["A", "B"]).map((x, i) => <div key={x} style={{ flex: 1, textAlign: "center", padding: "30px 10px", borderRadius: 34, background: cols[i], color: "#fff", fontSize: 54, fontWeight: 900, transform: `translateY(${(1 - bk(r(lt, i * 0.15, 0.4 + i * 0.15))) * -200}px)` }}>{x}</div>)}</div>
      <div style={{ textAlign: "center", fontSize: 60, fontWeight: 900, color: C.key, margin: "-20px 0 0", position: "relative" }}>VS</div>
      {rows.map(([a, b], i) => { const p = r(lt, d0 + i * pc, d0 + 0.35 + i * pc);
        return <div key={i} style={{ display: "flex", gap: 24, marginTop: 22, opacity: p, transform: `scale(${0.9 + 0.1 * bk(p)})` }}>
          {[a, b].map((x, j) => <div key={j} style={{ flex: 1, padding: "28px 24px", borderRadius: 28, background: KT.solid, border: `3px solid ${x.startsWith("✓") ? C.lime : x.startsWith("✕") ? "#F28B82" : "rgba(255,255,255,0.18)"}`, boxShadow: KT.shadow, fontSize: 38, fontWeight: 800, lineHeight: 1.2, textAlign: "center" }}>{x}</div>)}</div>; })}
    </Box>;
  }
  if (s === "desktop") { // a laptop screen where the cursor moves by itself
    const pts = [[160, 520], [520, 300], [700, 560], [300, 380], [160, 520]];
    const k = (lt * 0.6) % (pts.length - 1); const i0 = Math.floor(k), f = eo(k - i0);
    const cx = pts[i0][0] + (pts[i0 + 1][0] - pts[i0][0]) * f, cy = pts[i0][1] + (pts[i0 + 1][1] - pts[i0][1]) * f;
    const click = f > 0.92;
    return <Box top={640}><div style={{ position: "relative", width: 900, height: 620, borderRadius: 30, background: "linear-gradient(135deg,#2B1B5A,#0E2A47)", border: "10px solid #2A2A35", overflow: "hidden", boxShadow: "0 30px 80px rgba(0,0,0,0.5)" }}>
      <div style={{ height: 40, background: "rgba(0,0,0,0.35)", display: "flex", alignItems: "center", gap: 12, padding: "0 20px" }}>{["#FF5F57", "#FEBC2E", "#28C840"].map((c) => <span key={c} style={{ width: 16, height: 16, borderRadius: 8, background: c }} />)}<span style={{ marginLeft: 20, fontSize: 22, color: "#bbb" }}>{sh.sub ?? ""}</span></div>
      <div style={{ position: "absolute", left: 80, top: 110, width: 320, height: 200, borderRadius: 18, background: "rgba(255,255,255,0.9)", padding: 20, fontSize: 24, color: "#222" }}>✉️ Mail<div style={{ height: 14, background: "#ddd", borderRadius: 7, marginTop: 18, width: `${40 + 50 * cl(lt / 3)}%` }} /><div style={{ height: 14, background: "#ddd", borderRadius: 7, marginTop: 12, width: "60%" }} /></div>
      <div style={{ position: "absolute", left: 460, top: 230, width: 360, height: 230, borderRadius: 18, background: "rgba(255,255,255,0.9)", padding: 20, fontSize: 24, color: "#222" }}>📊 Sheet<div style={{ display: "grid", gridTemplateColumns: "1fr 1fr 1fr", gap: 6, marginTop: 14 }}>{Array.from({ length: 9 }).map((_, j) => <div key={j} style={{ height: 30, background: j < Math.floor(lt * 2) % 10 ? "#A3E635" : "#e5e5e5", borderRadius: 4 }} />)}</div></div>
      <div style={{ position: "absolute", left: 0, right: 0, bottom: 14, display: "flex", justifyContent: "center", gap: 18 }}>{["📁", "🌐", "✉️", "📊", "🎵"].map((e) => <span key={e} style={{ width: 64, height: 64, borderRadius: 16, background: "rgba(255,255,255,0.15)", display: "flex", alignItems: "center", justifyContent: "center", fontSize: 38 }}>{e}</span>)}</div>
      {click && <div style={{ position: "absolute", left: cx - 30, top: cy - 30, width: 60, height: 60, borderRadius: 30, border: `4px solid ${C.key}` }} />}
      <div style={{ position: "absolute", left: cx, top: cy, fontSize: 60, transform: "rotate(-10deg)", filter: "drop-shadow(0 4px 6px rgba(0,0,0,0.6))" }}>➤</div>
      {sh.text && <div style={{ position: "absolute", right: 20, top: 60, padding: "10px 24px", borderRadius: 20, background: C.key, color: "#0B0614", fontWeight: 900, fontSize: 32 }}>{sh.text}</div>}
    </div>
      {items.length > 0 && <div style={{ display: "flex", gap: 18, marginTop: 34, flexWrap: "wrap" }}>{items.map((x, i) => <span key={x} style={{ fontSize: 40, fontWeight: 800, padding: "14px 28px", borderRadius: 30, background: KT.solid, border: KT.border, boxShadow: KT.shadow, opacity: r(lt, 0.6 + i * 0.4, 0.9 + i * 0.4) }}>{x}</span>)}</div>}
    </Box>;
  }
  if (s === "tasks") { // tasks running in parallel with progress bars
    const sp = [1.0, 1.5, 2.2, 1.8];
    return <Box top={600}>
      <div style={{ display: "flex", alignItems: "center", gap: 24, marginBottom: 30 }}>
        <div style={{ width: 90, height: 90, borderRadius: 45, background: "radial-gradient(circle at 35% 30%,#E0F7FF,#4285F4 50%,#9B72CB)", transform: `scale(${1 + 0.08 * Math.sin(t * 6)})`, boxShadow: "0 0 50px rgba(66,133,244,0.7)" }} />
        <div style={{ fontSize: 52, fontWeight: 900 }}>{sh.text ?? "Gemini Live"}</div>
        {sh.sub && <span style={{ marginLeft: "auto", fontSize: 32, padding: "8px 20px", borderRadius: 20, background: "#F28B82", color: "#0B0614", fontWeight: 900, opacity: r(lt, 1.2, 1.5) }}>{sh.sub}</span>}</div>
      {items.map((x, i) => { const p = cl((lt - 0.3 - i * 0.25) / (sp[i % 4] + 2.6)); const done = p >= 1;
        return <div key={x} style={{ marginTop: 24, padding: "28px 30px", borderRadius: 30, background: KT.solid, border: `3px solid ${done ? C.lime : "rgba(255,255,255,0.16)"}`, boxShadow: KT.shadow, opacity: r(lt, 0.1 + i * 0.25, 0.4 + i * 0.25) }}>
          <div style={{ display: "flex", fontSize: 42, fontWeight: 800 }}><span>{x}</span><span style={{ marginLeft: "auto", color: done ? C.lime : C.mute }}>{done ? "✓" : `${Math.round(p * 100)}%`}</span></div>
          <div style={{ height: 14, borderRadius: 7, background: "rgba(255,255,255,0.12)", marginTop: 16 }}><div style={{ width: `${p * 100}%`, height: "100%", borderRadius: 7, background: done ? C.lime : "linear-gradient(90deg,#4285F4,#9B72CB)" }} /></div></div>; })}
    </Box>;
  }
  if (s === "bubbles") { // greetings in many scripts
    const pos = [[40, 0], [470, 60], [120, 250], [520, 300], [60, 500], [460, 560], [250, 760]];
    const cols = ["#FF3D8B", "#22D3EE", "#A3E635", "#FFD23F", "#7C5CFF", "#FF8A3D", "#14B8A6"];
    return <Box top={600}><div style={{ position: "relative", height: 980 }}>
      {items.map((x, i) => { const [x0, y0] = pos[i % pos.length]; const p = bk(r(lt, 0.15 + i * 0.28, 0.5 + i * 0.28)); const [w, l] = x.split("|");
        return <div key={i} style={{ position: "absolute", left: x0, top: y0 + 8 * Math.sin(t * 2 + i), padding: "26px 36px", borderRadius: "40px 40px 40px 10px", background: cols[i % cols.length], color: "#0B0614", transform: `scale(${p})`, opacity: p > 0.02 ? 1 : 0, boxShadow: "6px 6px 0 #0B0614", border: "4px solid #0B0614" }}>
          <div style={{ fontSize: 60, fontWeight: 900 }}>{w}</div>{l && <div style={{ fontSize: 28, fontWeight: 800 }}>{l}</div>}</div>; })}
    </div></Box>;
  }
  if (s === "recap") { // all points listed, then they fly into one folder
    const n = items.length; const fly = r(lt, sh.delay ?? 2.2, (sh.delay ?? 2.2) + 0.8);
    return <Box top={580}><div style={{ position: "relative", height: 1000 }}>
      {items.map((x, i) => { const p = r(lt, 0.1 + i * 0.22, 0.4 + i * 0.22);
        return <div key={x} style={{ position: "absolute", left: 0, right: 0, top: i * 120 * (1 - fly) + fly * 760, padding: "24px 30px", borderRadius: 26, background: KT.solid, border: KT.border, boxShadow: KT.shadow, fontSize: 40, fontWeight: 800, opacity: p * (1 - fly), transform: `scale(${1 - fly * 0.6}) translateX(${(1 - p) * 150}px)` }}>
          <span style={{ color: C.key, marginRight: 18 }}>{String(i + 1).padStart(2, "0")}</span>{x}</div>; })}
      <div style={{ position: "absolute", left: 300, top: 640, width: 300, textAlign: "center", opacity: r(lt, (sh.delay ?? 2.2) - 0.3, sh.delay ?? 2.2), transform: `scale(${1 + 0.15 * Math.sin(Math.PI * fly)})` }}>
        <div style={{ fontSize: 230 }}>📁</div><div style={{ fontSize: 44, fontWeight: 900, color: C.key }}>{sh.text ?? `${n} kaam, ek jagah`}</div></div>
    </div></Box>;
  }
  if (s === "fireworks") { // New Year photo look drawn in code: sub = rooftop | flip | film
    const st = sh.sub ?? "rooftop";
    const sky = st === "film" ? "linear-gradient(#5B3A29,#C08552)" : st === "flip" ? "linear-gradient(#1A0B2E,#7A1E3A)" : "linear-gradient(#0B1A3A,#2B1B5A)";
    const bursts = [[200, 200, "#FFD23F"], [640, 160, "#FF3D8B"], [420, 90, "#22D3EE"], [740, 330, "#A3E635"]];
    return <Box top={620}><div style={{ position: "relative", width: 900, height: 880, borderRadius: 40, overflow: "hidden", background: sky, border: "8px solid #fff", boxShadow: "0 30px 80px rgba(0,0,0,0.5)", filter: st === "film" ? "sepia(0.45) contrast(1.1)" : "none" }}>
      {st !== "film" && bursts.map(([x, y, c], i) => { const ph = ((t * 0.7 + i * 0.27) % 1); return <div key={i} style={{ position: "absolute", left: (x as number) - 130 * ph, top: (y as number) - 130 * ph, width: 260 * ph, height: 260 * ph, borderRadius: "50%", border: `6px dotted ${c}`, opacity: 1 - ph }} />; })}
      {st === "rooftop" && <div style={{ position: "absolute", left: 0, right: 0, bottom: 0, height: 260, display: "flex", alignItems: "flex-end", gap: 8 }}>{[180, 240, 140, 260, 200, 160, 230].map((h, i) => <div key={i} style={{ flex: 1, height: h, background: "#120A24", backgroundImage: "radial-gradient(#FFD23F 2px, transparent 3px)", backgroundSize: "26px 30px" }} />)}</div>}
      {st === "flip" && <><div style={{ position: "absolute", left: 60, bottom: 260, fontSize: 150, fontWeight: 900, color: "#FF8A3D", opacity: 0.85 - 0.5 * cl(lt / 3), textShadow: "0 0 30px #FF4D2E" }}>2026🔥</div><div style={{ position: "absolute", right: 50, top: 120, fontSize: 170, fontWeight: 900, color: C.key, opacity: r(lt, 0.8, 1.6), textShadow: "0 0 40px #FFD23F" }}>{sh.text ?? "2027"}</div></>}
      <div style={{ position: "absolute", left: 330, bottom: 80, width: 240, height: 360 }}>
        <div style={{ width: 130, height: 130, borderRadius: 65, background: "#0B0614", margin: "0 auto" }} /><div style={{ width: 240, height: 230, borderRadius: "110px 110px 20px 20px", background: "#0B0614", marginTop: 10 }} /></div>
      {st !== "flip" && <div style={{ position: "absolute", left: 0, right: 0, top: st === "film" ? 60 : 380, textAlign: "center", fontSize: 120, fontWeight: 900, color: "#fff", opacity: r(lt, 0.6, 1.2), textShadow: "0 6px 0 rgba(0,0,0,0.3)" }}>{sh.text ?? "2027"}</div>}
      {st === "film" && <div style={{ position: "absolute", inset: 0, backgroundImage: "radial-gradient(rgba(0,0,0,0.25) 1px, transparent 1px)", backgroundSize: "6px 6px", opacity: 0.6 }} />}
      {st === "film" && <div style={{ position: "absolute", right: 30, bottom: 26, fontFamily: MONO, fontSize: 34, color: "#FF9A3D" }}>'99 12 31</div>}
    </div></Box>;
  }
  if (s === "promptcard") { // a big readable prompt to copy
    const p = r(lt, 0.2, 0.6); const n = Math.floor(cl((lt - 0.4) / 1.6) * (sh.text ?? "").length);
    return <Box top={640}><div style={{ padding: "44px 44px", borderRadius: 40, background: "#FFFDF5", color: "#1A1033", border: "5px solid #0B0614", boxShadow: "10px 10px 0 #0B0614", opacity: p, transform: `rotate(-1.5deg) scale(${0.9 + 0.1 * bk(p)})` }}>
      <div style={{ display: "flex", alignItems: "center", fontSize: 34, fontWeight: 900, color: "#7C3AED" }}>{sh.sub ?? "PROMPT"}<span style={{ marginLeft: "auto", padding: "8px 22px", borderRadius: 20, background: "#0B0614", color: C.key, fontSize: 30, opacity: r(lt, 2.0, 2.4) }}>📋 Copy</span></div>
      <div style={{ fontFamily: MONO, fontSize: 44, lineHeight: 1.35, marginTop: 24, fontWeight: 700 }}>{(sh.text ?? "").slice(0, n)}<span style={{ opacity: n < (sh.text ?? "").length ? Math.floor(t * 3) % 2 : 0 }}>▌</span></div>
    </div></Box>;
  }
  return null;
};
