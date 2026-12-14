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
        <div style={{ display: "flex", alignItems: "center", gap: 20, fontSize: 40, fontWeight: 800 }}><span style={{ fontSize: 56 }}>🏠</span>Google Home</div>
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
  return null;
};
