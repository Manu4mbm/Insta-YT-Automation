import React from "react";
import { C, FONT } from "./theme";

const cl = (x: number) => Math.max(0, Math.min(1, x));
const eo = (x: number) => 1 - Math.pow(1 - cl(x), 3);
const bk = (x: number) => { const t = cl(x), c = 1.7; return 1 + (c + 1) * Math.pow(t - 1, 3) + c * Math.pow(t - 1, 2); };
const r = (lt: number, a: number, b: number) => eo((lt - a) / (b - a));
const G = ["#4285F4", "#9B72CB", "#D96570"]; // Gemini-like gradient hues (generic, no logo)
const grad = `linear-gradient(90deg, ${G[0]}, ${G[1]}, ${G[2]})`;

const Phone: React.FC<{ children: React.ReactNode; y?: number; s?: number }> = ({ children, y = 0, s = 1 }) => (
  <div style={{ position: "absolute", left: 190, top: 470 + y, width: 700, height: 1060, borderRadius: 80, background: "#0F0F14", border: "10px solid #2A2A35",
    boxShadow: "0 40px 120px rgba(0,0,0,0.6), 0 0 80px rgba(66,133,244,0.25)", overflow: "hidden", transform: `scale(${s})`, fontFamily: FONT, color: "#E8EAED" }}>
    <div style={{ height: 70, display: "flex", justifyContent: "space-between", alignItems: "center", padding: "0 46px", fontSize: 28, color: "#9AA0A6" }}><span>13:30</span><span>▮▮▮ ◔</span></div>
    {children}
  </div>
);
const Spark: React.FC<{ size: number; t: number }> = ({ size, t }) => (
  <div style={{ width: size, height: size, background: grad, transform: `rotate(${t * 40}deg)`, clipPath: "polygon(50% 0%, 61% 39%, 100% 50%, 61% 61%, 50% 100%, 39% 61%, 0% 50%, 39% 39%)" }} />
);
const Pill: React.FC<{ text: string; color: string; o: number }> = ({ text, color, o }) => (
  <div style={{ display: "inline-block", fontSize: 30, fontWeight: 800, color, border: `2px solid ${color}`, borderRadius: 30, padding: "6px 18px", opacity: o }}>{text}</div>
);

export const Flat: React.FC<{ scene: string; lt: number; t: number; labels?: string[] }> = ({ scene, lt, t }) => {
  if (scene === "locked") {
    const off = r(lt, 1.0, 1.6);
    const apps: [string, string][] = [["✉️", "Gmail"], ["🖼️", "Photos"], ["📁", "Drive"], ["🚀", "Antigravity"]];
    return <Phone>
      <div style={{ padding: "40px 46px" }}>
        <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 26 }}>
          {apps.map(([e, n], i) => <div key={n} style={{ height: 190, borderRadius: 40, background: "#1E1F24", display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center", filter: `grayscale(${off})`, opacity: 1 - off * 0.55, position: "relative" }}>
            <div style={{ fontSize: 80 }}>{e}</div><div style={{ fontSize: 32, marginTop: 8 }}>{n}</div>
            <div style={{ position: "absolute", top: 16, right: 20, fontSize: 44, opacity: off }}>🔒</div></div>)}
        </div>
        <div style={{ marginTop: 50, padding: "34px 30px", borderRadius: 34, background: "rgba(242,139,130,0.12)", border: "3px solid #F28B82", opacity: r(lt, 1.6, 2.1), transform: `scale(${0.9 + 0.1 * bk(r(lt, 1.6, 2.1))})` }}>
          <div style={{ fontSize: 46, fontWeight: 900, color: "#F28B82" }}>Account disabled</div>
          <div style={{ fontSize: 32, color: "#9AA0A6", marginTop: 10 }}>You can't sign in to this account.</div></div>
      </div></Phone>;
  }
  if (scene === "viral") {
    const likes = Math.round(48000 * r(lt, 0.3, 1.3));
    const card = (who: string, handle: string, text: string, col: string, o: number, y: number) => <div style={{ background: "#14141C", border: "2px solid rgba(255,255,255,0.14)", borderRadius: 40, padding: "34px 38px", opacity: o, transform: `translateY(${(1 - o) * 60}px)`, marginTop: y }}>
      <div style={{ display: "flex", alignItems: "center", gap: 20 }}><div style={{ width: 80, height: 80, borderRadius: 40, background: col, display: "flex", alignItems: "center", justifyContent: "center", fontSize: 40, fontWeight: 900, color: "#0B0614" }}>{who[0]}</div>
        <div><div style={{ fontSize: 40, fontWeight: 800, color: C.ink }}>{who}</div><div style={{ fontSize: 30, color: C.mute }}>{handle}</div></div></div>
      <div style={{ fontSize: 42, lineHeight: 1.35, marginTop: 22, color: C.ink }}>{text}</div></div>;
    return <div style={{ position: "absolute", left: 90, right: 90, top: 560, fontFamily: FONT }}>
      {card("Developer", "viral post · 29 Nov", "Mera poora Google account band ho gaya: Gmail, Photos, Antigravity. 😰", "#F28B82", r(lt, 0, 0.5), 0)}
      <div style={{ display: "flex", gap: 40, fontSize: 36, color: C.mute, margin: "18px 0 0 20px", opacity: r(lt, 0.3, 0.6) }}><span>🔥 viral ho gaya</span></div>
      {card("Sundar Pichai", "CEO, Google · reply (saransh)", "Ye Antigravity use se nahi hua, automated security signals ki wajah se tha.", "#8AB4F8", r(lt, 1.2, 1.8), 34)}
    </div>;
  }
  if (scene === "mistake") {
    const st = bk(r(lt, 0.6, 1.1));
    return <div style={{ position: "absolute", left: 90, right: 90, top: 600, fontFamily: FONT, textAlign: "center" }}>
      <div style={{ fontSize: 200 }}>🛡️</div>
      <div style={{ display: "inline-block", marginTop: 20, border: "8px solid #F28B82", color: "#F28B82", borderRadius: 24, padding: "14px 40px", fontSize: 110, fontWeight: 900, transform: `rotate(-6deg) scale(${st})`, letterSpacing: 4 }}>FALSE ALARM</div>
      <div style={{ marginTop: 70, display: "flex", flexDirection: "column", gap: 22, alignItems: "center" }}>
        {[["Gemini use", "✕"], ["Antigravity use", "✕"], ["Automated security", "✓"]].map(([a, b], i) => <div key={a} style={{ fontSize: 48, fontWeight: 800, color: b === "✓" ? "#81C995" : C.mute, opacity: r(lt, 1.6 + i * 0.4, 2.0 + i * 0.4) }}>{b} {a}{b === "✓" ? " ki galti" : ""}</div>)}
      </div></div>;
  }
  if (scene === "sms") {
    const code = "482913"; const n = Math.floor(cl((lt - 1.2) / 1.2) * 6); const ok = lt > 2.7;
    return <Phone>
      <div style={{ padding: "40px 46px" }}>
        <div style={{ padding: "26px 30px", borderRadius: 30, background: "#1E1F24", opacity: r(lt, 0.2, 0.6), transform: `translateY(${(1 - r(lt, 0.2, 0.6)) * -80}px)` }}>
          <div style={{ fontSize: 28, color: "#9AA0A6" }}>💬 Messages · now</div>
          <div style={{ fontSize: 38, marginTop: 8 }}><b>G-{code}</b> is your verification code.</div></div>
        <div style={{ marginTop: 70, fontSize: 40, fontWeight: 800 }}>Verify it's you</div>
        <div style={{ marginTop: 30, display: "flex", gap: 14 }}>{code.split("").map((c, i) => <div key={i} style={{ width: 86, height: 110, borderRadius: 20, border: `3px solid ${i < n ? "#8AB4F8" : "#3C4043"}`, display: "flex", alignItems: "center", justifyContent: "center", fontSize: 56, fontWeight: 800 }}>{i < n ? c : ""}</div>)}</div>
        <div style={{ marginTop: 60, padding: "30px", borderRadius: 30, background: "rgba(129,201,149,0.14)", border: "3px solid #81C995", fontSize: 44, fontWeight: 900, color: "#81C995", textAlign: "center", opacity: ok ? 1 : 0, transform: `scale(${ok ? bk(r(lt, 2.7, 3.1)) : 0.8})` }}>✓ Account wapas · seconds mein</div>
      </div></Phone>;
  }
  if (scene === "scope") {
    const warn = r(lt, 1.2, 1.7), off = r(lt, 3.2, 3.7);
    const tiles: [string, string][] = [["✉️", "Gmail"], ["🖼️", "Photos"], ["📁", "Drive"], ["🚀", "Antigravity"]];
    return <div style={{ position: "absolute", left: 90, right: 90, top: 580, fontFamily: FONT }}>
      <div style={{ border: "3px dashed rgba(255,255,255,0.3)", borderRadius: 48, padding: "36px 30px 40px" }}>
        <div style={{ fontSize: 38, color: C.mute, marginBottom: 26 }}>Aapka Google account</div>
        <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 24 }}>
          {tiles.map(([e, n]) => { const ag = n === "Antigravity"; return <div key={n} style={{ height: 200, borderRadius: 36, background: "#14141C", border: `3px solid ${ag ? (off > 0.5 ? "#F28B82" : warn > 0.5 ? "#FDD663" : "#3C4043") : "#81C995"}`, display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center", opacity: ag ? 1 - off * 0.4 : 1 }}>
            <div style={{ fontSize: 70 }}>{ag && off > 0.5 ? "⛔" : ag && warn > 0.5 ? "⚠️" : e}</div>
            <div style={{ fontSize: 34, fontWeight: 800, color: ag ? (off > 0.5 ? "#F28B82" : C.ink) : "#81C995", marginTop: 6 }}>{n}{!ag ? " ✓" : ""}</div></div>; })}
        </div></div>
      <div style={{ marginTop: 34, display: "flex", justifyContent: "space-between", fontSize: 38, fontWeight: 800 }}>
        <span style={{ color: "#FDD663", opacity: warn }}>1. Pehle warning</span><span style={{ color: "#F28B82", opacity: off }}>2. Sirf wahi service band</span></div>
    </div>;
  }
  if (scene === "models") {
    const strike = r(lt, 5.2, 6.0), q = r(lt, 2.9, 4.6);
    const ms: [string, boolean][] = [["Gemini 4 Neon", true], ["Gemini 3.8 Flash", false], ["Gemini 4 Argon", false]];
    return <Phone>
      <div style={{ padding: "40px 46px" }}>
        <div style={{ fontSize: 30, color: "#9AA0A6" }}>🚀 Antigravity · Model</div>
        <div style={{ marginTop: 30, display: "flex", flexDirection: "column", gap: 20 }}>
          {ms.map(([n, keep]) => <div key={n} style={{ display: "flex", justifyContent: "space-between", alignItems: "center", padding: "28px 30px", borderRadius: 28, fontSize: 40, fontWeight: 700, background: keep ? "rgba(138,180,248,0.14)" : "#1E1F24", border: `3px solid ${keep ? "#8AB4F8" : "transparent"}`,
            opacity: keep ? 1 : 1 - strike * 0.5, textDecoration: !keep && strike > 0.5 ? "line-through" : "none", color: keep ? "#8AB4F8" : "#E8EAED" }}>
            <span>{n}</span><span style={{ fontSize: 30, color: keep ? "#8AB4F8" : "#F28B82", opacity: keep ? 1 : strike }}>{keep ? "✓ focus" : "removed"}</span></div>)}
        </div>
        <div style={{ marginTop: 60, fontSize: 38, fontWeight: 800 }}>Gemini quota</div>
        <div style={{ marginTop: 18, height: 50, borderRadius: 25, background: "#3C4043", overflow: "hidden" }}><div style={{ width: `${8 + 92 * q}%`, height: "100%", background: grad }} /></div>
        <div style={{ marginTop: 16, fontSize: 32, color: "#81C995", opacity: r(lt, 4.4, 4.8) }}>Reset for everyone · 1 Dec</div>
      </div></Phone>;
  }
  if (scene === "secure") {
    const items = ["Phone number", "Recovery email", "2-Step Verification"];
    return <Phone>
      <div style={{ padding: "40px 46px" }}>
        <div style={{ fontSize: 30, color: "#9AA0A6" }}>⚙️ Google Account · Security</div>
        <div style={{ marginTop: 40, display: "flex", flexDirection: "column", gap: 22 }}>
          {items.map((x, i) => { const on = lt > 0.8 + i * 0.7; return <div key={x} style={{ display: "flex", justifyContent: "space-between", alignItems: "center", padding: "32px 30px", borderRadius: 28, background: "#1E1F24", fontSize: 40, fontWeight: 700 }}>
            <span>{x}</span><span style={{ width: 60, height: 60, borderRadius: 30, background: on ? "#81C995" : "#3C4043", color: "#0B0614", display: "flex", alignItems: "center", justifyContent: "center", fontSize: 38, fontWeight: 900, transform: `scale(${on ? bk(r(lt, 0.8 + i * 0.7, 1.1 + i * 0.7)) : 1})` }}>{on ? "✓" : ""}</span></div>; })}
        </div>
        <div style={{ marginTop: 50, fontSize: 34, color: "#81C995", opacity: r(lt, 2.8, 3.2) }}>Aaj hi check karo ✓</div>
      </div></Phone>;
  }
  if (scene === "intro") {
    const p = bk(r(lt, 0, 0.6));
    return <Phone y={(1 - eo(lt / 0.6)) * 300}>
      <div style={{ padding: "60px 50px" }}>
        <div style={{ display: "flex", alignItems: "center", gap: 20 }}><Spark size={64} t={t} /><span style={{ fontSize: 48, fontWeight: 800 }}>Gemini</span></div>
        <div style={{ marginTop: 80, fontSize: 40, color: "#9AA0A6" }}>New model</div>
        <div style={{ fontSize: 150, fontWeight: 900, lineHeight: 1, marginTop: 10, background: grad, WebkitBackgroundClip: "text", color: "transparent", transform: `scale(${p})`, transformOrigin: "left" }}>4 Neon</div>
        <div style={{ marginTop: 60, display: "flex", gap: 16, flexWrap: "wrap" }}>
          {["Fast", "Smart", "1M context"].map((x, i) => <Pill key={x} text={x} color={["#8AB4F8", "#C58AF9", "#F28B82"][i]} o={r(lt, 0.8 + i * 0.25, 1.2 + i * 0.25)} />)}
        </div>
        <div style={{ marginTop: 90, height: 120, borderRadius: 60, background: "#1E1F24", display: "flex", alignItems: "center", padding: "0 40px", fontSize: 36, color: "#9AA0A6" }}>Ask Gemini…</div>
      </div></Phone>;
  }
  if (scene === "five") {
    return <div style={{ position: "absolute", left: 90, right: 90, top: 560, display: "flex", flexDirection: "column", gap: 26, fontFamily: FONT }}>
      {["Carbon dimaag, Flash speed", "Lambi yaad", "4 thinking levels", "Kam galat jaankari", "Files ki samajh"].map((x, i) => { const p = r(lt, 0.15 + i * 0.35, 0.55 + i * 0.35);
        return <div key={x} style={{ display: "flex", alignItems: "center", gap: 30, background: "rgba(255,255,255,0.06)", border: "1px solid rgba(255,255,255,0.12)", borderRadius: 34, padding: "26px 34px", opacity: p, transform: `translateX(${(1 - p) * 120}px)` }}>
          <div style={{ width: 76, height: 76, borderRadius: 38, background: grad, display: "flex", alignItems: "center", justifyContent: "center", fontSize: 42, fontWeight: 900, color: "#fff" }}>{i + 1}</div>
          <div style={{ fontSize: 50, fontWeight: 800, color: C.ink }}>{x}</div></div>; })}
    </div>;
  }
  if (scene === "merge") {
    const m = r(lt, 1.3, 2.4); const card = (title: string, sub: string, col: string, x: number) =>
      <div style={{ position: "absolute", top: 700, left: 540 + x * (1 - m) - 200, width: 400, height: 460, borderRadius: 48, background: "#14141C", border: `3px solid ${col}`, opacity: 1 - m * 0.9, transform: `scale(${1 - m * 0.3})`,
        display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center", fontFamily: FONT }}>
        <div style={{ fontSize: 110 }}>{sub}</div><div style={{ fontSize: 58, fontWeight: 900, color: col, marginTop: 20 }}>{title}</div></div>;
    return <>
      {card("Carbon", "🧠", "#C58AF9", -250)}{card("Flash", "⚡", "#8AB4F8", 250)}
      <div style={{ position: "absolute", top: 640, left: 190, width: 700, height: 580, borderRadius: 60, background: "#14141C", border: "4px solid transparent", backgroundImage: `linear-gradient(#14141C,#14141C), ${grad}`, backgroundOrigin: "border-box", backgroundClip: "padding-box, border-box",
        opacity: m, transform: `scale(${0.7 + 0.3 * bk(m)})`, display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center", fontFamily: FONT, boxShadow: `0 0 ${100 * m}px rgba(155,114,203,0.5)` }}>
        <div style={{ fontSize: 110 }}>🧠⚡</div>
        <div style={{ fontSize: 110, fontWeight: 900, background: grad, WebkitBackgroundClip: "text", color: "transparent" }}>Neon</div>
        <div style={{ fontSize: 40, color: C.mute, marginTop: 10 }}>dono ek saath</div></div></>;
  }
  if (scene === "speed") {
    const rows: [string, string, string][] = [["🧠", "Carbon jaisi quality", "#C58AF9"], ["⚡", "Flash jaisi speed", "#8AB4F8"], ["₹", "Carbon se sasta", "#81C995"]];
    return <div style={{ position: "absolute", left: 90, right: 90, top: 620, fontFamily: FONT, display: "flex", flexDirection: "column", gap: 34 }}>
      {rows.map(([e, x, c], i) => { const p = r(lt, 0.3 + i * 0.6, 0.8 + i * 0.6); return <div key={x} style={{ display: "flex", alignItems: "center", gap: 32, padding: "34px 38px", borderRadius: 40, background: "#14141C", border: `3px solid ${c}`, opacity: p, transform: `scale(${0.9 + 0.1 * p})` }}>
        <div style={{ width: 100, height: 100, borderRadius: 50, background: `${c}33`, display: "flex", alignItems: "center", justifyContent: "center", fontSize: 56, fontWeight: 900, color: c }}>{e}</div>
        <div style={{ fontSize: 56, fontWeight: 900, color: C.ink }}>{x}</div></div>; })}
      <div style={{ fontSize: 34, color: C.mute, textAlign: "center", opacity: r(lt, 2.4, 2.8) }}>Google ka daava</div>
    </div>;
  }
  if (scene === "memory" || scene === "bars") {
    const rows: [string, number, string][] = [["Gemini 4 Neon", 95.2, grad], ["GPT-6.2 Sol", 80.1, "#5F6368"], ["Opus 5.5", 66.8, "#3C4043"]];
    return <div style={{ position: "absolute", left: 90, right: 90, top: 600, fontFamily: FONT }}>
      <div style={{ fontSize: 40, color: C.mute }}>Bahut lambe documents ka test</div>
      <div style={{ fontSize: 30, color: C.mute, opacity: 0.7, marginBottom: 40 }}>GraphWalks 256K–1M · Google ke figures</div>
      {rows.map(([n, v, bg], i) => { const p = r(lt, 0.3 + i * 0.35, 1.9 + i * 0.35);
        return <div key={n} style={{ marginBottom: 46 }}>
          <div style={{ display: "flex", justifyContent: "space-between", fontSize: 46, fontWeight: 800, color: i === 0 ? C.ink : C.mute, marginBottom: 14 }}><span>{n}</span><span>{(v * p).toFixed(1)}%</span></div>
          <div style={{ height: 52, borderRadius: 26, background: "rgba(255,255,255,0.08)", overflow: "hidden" }}><div style={{ width: `${v * p}%`, height: "100%", background: bg, borderRadius: 26 }} /></div></div>; })}
    </div>;
  }
  if (scene === "dial") {
    const lv = ["Low", "Medium", "High", "Extra High"]; const step = Math.min(3, Math.floor(cl((lt - 2.3) / 3.0) * 4));
    return <Phone>
      <div style={{ padding: "50px 46px" }}>
        <div style={{ fontSize: 42, fontWeight: 800 }}>Thinking level</div>
        <div style={{ fontSize: 30, color: "#9AA0A6", marginTop: 8 }}>Kitna sochna hai, aap chuniye</div>
        <div style={{ marginTop: 60, display: "flex", flexDirection: "column", gap: 22 }}>
          {lv.map((x, i) => { const on = i === step; return <div key={x} style={{ display: "flex", justifyContent: "space-between", alignItems: "center", padding: "30px 34px", borderRadius: 30, fontSize: 42, fontWeight: 700,
            background: on ? "rgba(138,180,248,0.16)" : "#1E1F24", border: `3px solid ${on ? "#8AB4F8" : "transparent"}`, color: on ? "#8AB4F8" : "#E8EAED" }}>
            <span>{x}</span><span style={{ display: "flex", gap: 8 }}>{[0, 1, 2, 3].map((k) => <span key={k} style={{ width: 16, height: 16, borderRadius: 8, background: k <= i ? (on ? "#8AB4F8" : "#9AA0A6") : "#3C4043" }} />)}</span></div>; })}
        </div>
        <div style={{ marginTop: 50, fontSize: 32, color: "#9AA0A6" }}>Low = tez jawab · Extra High = gehri soch</div>
      </div></Phone>;
  }
  if (scene === "clean") {
    const items = ["Launch date: 18 Nov", "Context: 1M tokens", "Free users ke liye", "4 thinking levels"]; const bad = 2;
    return <Phone>
      <div style={{ padding: "50px 46px" }}>
        <div style={{ display: "flex", alignItems: "center", gap: 16 }}><Spark size={44} t={t} /><span style={{ fontSize: 36, fontWeight: 700 }}>Fact check</span></div>
        <div style={{ marginTop: 50, display: "flex", flexDirection: "column", gap: 26 }}>
          {items.map((x, i) => { const p = r(lt, 0.2 + i * 0.4, 0.5 + i * 0.4); const isBad = i === bad; const gone = isBad ? r(lt, 2.4, 3.0) : 0;
            return <div key={x} style={{ display: "flex", alignItems: "center", gap: 22, fontSize: 40, padding: "24px 28px", borderRadius: 26, background: "#1E1F24", opacity: p * (1 - gone * 0.7),
              textDecoration: isBad && gone > 0.3 ? "line-through" : "none", color: isBad && gone > 0.3 ? "#F28B82" : "#E8EAED" }}>
              <span style={{ fontSize: 44 }}>{isBad && gone > 0.3 ? "✕" : "✓"}</span>{x}</div>; })}
        </div>
        <div style={{ marginTop: 50, fontSize: 32, color: "#81C995", opacity: r(lt, 3.0, 3.5) }}>Galat baat pakdi, hata di ✓</div>
      </div></Phone>;
  }
  if (scene === "files") {
    const chips: [string, string, string][] = [["📊", "sales.xlsx", "#81C995"], ["📄", "report.pdf", "#F28B82"], ["🖼️", "bill.jpg", "#FDD663"], ["✉️", "Gmail", "#8AB4F8"], ["📝", "Docs", "#8AB4F8"]];
    return <Phone>
      <div style={{ padding: "40px 40px" }}>
        <div style={{ fontSize: 26, color: "#9AA0A6", marginBottom: 18 }}>Example</div>
        <div style={{ display: "flex", flexWrap: "wrap", gap: 16 }}>
          {chips.map(([e, n, c], i) => { const p = bk(r(lt, 0.2 + i * 0.3, 0.6 + i * 0.3)); return <div key={n} style={{ display: "flex", alignItems: "center", gap: 12, fontSize: 32, padding: "14px 22px", borderRadius: 24, background: "#1E1F24", border: `2px solid ${c}`, transform: `scale(${p})` }}><span>{e}</span>{n}</div>; })}
        </div>
        <div style={{ marginTop: 40, marginLeft: 120, padding: "24px 30px", borderRadius: 34, background: "#2A2B32", fontSize: 36, opacity: r(lt, 1.8, 2.2) }}>Is mahine kharcha kitna badha?</div>
        <div style={{ marginTop: 36, display: "flex", gap: 18, opacity: r(lt, 2.6, 3.0) }}><Spark size={44} t={t} />
          <div style={{ fontSize: 36, lineHeight: 1.45 }}>Sheet, PDF aur bill dekh kar:<br /><b style={{ color: "#81C995" }}>Total ₹18,400</b> (pichhle mahine se <b>12% zyada</b>). Sabse bada kharcha: travel.</div></div>
      </div></Phone>;
  }
  return null;
};
