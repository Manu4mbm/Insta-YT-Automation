import React from "react";
import { AbsoluteFill, Audio, staticFile, useCurrentFrame } from "remotion";
import { C, FONT } from "./theme";
import { clamp, ramp, eo, bk, hash, Rich } from "./fx";
import { Card, Tile, Window, Check, Bar, CaptionPill } from "./scenes";
import { Neon3D } from "./Neon3D";
import { Flat } from "./Flat";
import { Kit } from "./Kit";
import { Mascot, Mood } from "./Mascot";
import { Pixel, Vhs, Grain, nearCut, vhsJitter, TransKind, Slab, Iris } from "./Transitions";
import { PopBg, PopHead, punch, POPS, INK } from "./Pop";
import { KT } from "./Kit";
import { CAP } from "./scenes";

export type Shot = { a: number; b: number; kind: "stack" | "checks" | "type" | "compare" | "chat" | "progress" | "cta" | "follow" | "term" | "backup" | "meter" | "lock" | "warn" | "addon" | "three" | "picker" | "save" | "flat" | "kit"; head?: string; sub?: string; bot?: Mood; botSay?: string; botX?: number; botY?: number; botSize?: number; items?: string[]; pairs?: [string, string][]; text?: string; reply?: string; lines?: string[]; title?: string; scene?: string; labels?: string[] };
export type Spec = { theme?: "pop" | "classic"; trans?: TransKind[]; grain?: boolean; mascot?: boolean; endStyle?: "follow" | "save"; slug: string; voice: string; voiceEnd: number; endCard: number; handle: string; keyword: string;
  captions: [number, string][]; shots: Shot[] };

export const Reel: React.FC<{ spec: Spec }> = ({ spec }) => {
  const f = useCurrentFrame(), t = f / 30;
  const pop = (spec.theme ?? "pop") === "pop"; // pop is the default since 14 Dec 2026; "classic" = old dark look
  CAP.pop = pop;
  Object.assign(KT, pop ? { panel: "#17112B", solid: "#17112B", border: `5px solid ${INK}`, shadow: `10px 10px 0 ${INK}`, text: `4px 4px 0 ${INK}` } : { panel: "rgba(255,255,255,0.07)", solid: "#14141C", border: "2px solid rgba(255,255,255,0.16)", shadow: "none", text: "none" });
  const idx = spec.shots.findIndex((s) => t >= s.a && t < s.b);
  const sh = spec.shots[idx];
  const lt = sh ? t - sh.a : 0;
  const headP = eo(ramp(lt, 0, 0.3));
  const pulse = 1 + 0.03 * Math.sin(t * 6);

  let cap = "", cs = 0;
  for (const [st, txt] of spec.captions) if (t >= st) { cap = txt; cs = st; }
  const capOn = t < spec.voiceEnd + 0.2 && cap !== "";

  const typed = sh?.kind === "type" ? "/ mera-writing-style".slice(0, Math.floor(clamp((lt - 0.4) / 2.2) * 20)) : "";
  const chipOn = sh?.kind === "type" && lt > 2.8;

  let body: React.ReactNode = null;
  if (t >= spec.voiceEnd) {
    const p = eo(ramp(t, spec.voiceEnd, spec.voiceEnd + 0.4));
    body = spec.endStyle === "save" ? <div style={{ position: "absolute", inset: 0, display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center", fontFamily: FONT, color: C.ink, textAlign: "center" }}>
      <div style={{ fontSize: 260, transform: `rotate(${Math.sin(t * 3) * 4}deg)` }}>🔖</div>
      <div style={{ fontSize: 170, fontWeight: 900, lineHeight: 1 }}>Save<br /><span style={{ color: C.key }}>kar lo</span></div>
      <div style={{ fontSize: 60, color: C.key, fontWeight: 800, letterSpacing: 4, marginTop: 40 }}>{spec.handle}</div>
    </div> : <div style={{ position: "absolute", inset: 0, display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center", opacity: p, fontFamily: FONT, color: C.ink }}>
      <div style={{ fontSize: 60, color: C.key, fontWeight: 800, letterSpacing: 4 }}>{spec.handle}</div>
      <div style={{ fontSize: 220, fontWeight: 900, lineHeight: 1, transform: `scale(${pulse})` }}>Follow</div>
      <div style={{ fontSize: 56, marginTop: 30 }}>comment <span style={{ color: C.key, fontWeight: 900 }}>{spec.keyword}</span> → guide DM mein</div>
    </div>;
  } else if (sh) {
    switch (sh.kind) {
      case "stack":
        body = <>
          <Card x={260} y={1020} rot={-12} s={0.95}><Tile i={0} glyph="sun" /></Card>
          <Card x={820} y={1020} rot={10} s={0.95} shadow={C.cyan}><Tile i={1} glyph="star" /></Card>
          <Card x={540} y={1280} rot={-2} s={1.02} shadow={C.key}><Tile i={2} glyph="slash" /></Card>
        </>; break;
      case "checks":
        body = <div style={{ position: "absolute", left: 90, right: 90, top: 720 }}>
          <Window title="Gemini · Skills" y={0} w={900} x={450}>
            <Check text="Slash se turant" at={0.2} lt={lt} /><Check text="Ek baar banao" at={0.9} lt={lt} color={C.cyan} /><Check text="Baar baar use karo" at={1.6} lt={lt} color={C.key} />
            <Bar lt={lt} at={0.2} to={1} />
          </Window></div>; break;
      case "type":
        body = <div style={{ position: "absolute", left: 90, right: 90, top: 740 }}>
          <Window title="Gemini · prompt" y={0} w={900} x={450}>
            <div style={{ background: "#21173A", border: `3px solid ${C.cyan}`, borderRadius: 30, padding: 34, fontSize: 52, color: C.ink, minHeight: 110 }}>
              {typed}<span style={{ opacity: Math.floor(t * 2) % 2 ? 1 : 0, color: C.cyan }}>|</span></div>
            {chipOn && <div style={{ marginTop: 30, display: "inline-block", background: C.key, color: "#0B0614", borderRadius: 26, padding: "22px 34px", fontSize: 46, fontWeight: 900 }}>mera-writing-style</div>}
          </Window></div>; break;
      case "compare":
        body = <div style={{ position: "absolute", left: 60, right: 60, top: 740, display: "flex", gap: 30, justifyContent: "space-between" }}>
          <div style={{ width: 430, opacity: 0.75, background: C.glass, borderRadius: 36, padding: 40, boxSizing: "border-box", border: `2px solid ${C.glassLine}`, color: C.mute, fontFamily: FONT }}><div style={{ fontSize: 60, fontWeight: 900 }}>Gems</div><div style={{ fontSize: 44, marginTop: 30 }}>purana tareeka</div><div style={{ fontSize: 44, marginTop: 20 }}>alag screen</div></div>
          <div style={{ width: 430, background: C.panel, borderRadius: 36, padding: 40, boxSizing: "border-box", border: `3px solid ${C.cyan}`, boxShadow: `0 0 70px ${C.cyan}55`, color: C.ink, fontFamily: FONT }}><div style={{ fontSize: 60, fontWeight: 900, color: C.cyan }}>Skills</div><div style={{ fontSize: 44, marginTop: 30 }}>slash se turant</div><div style={{ fontSize: 44, marginTop: 20 }}>ek baar banao</div></div>
        </div>; break;
      case "chat":
        body = <div style={{ position: "absolute", left: 90, right: 90, top: 740 }}>
          <Window title="Gemini · chat" y={0} w={900} x={450}>
            <div style={{ alignSelf: "flex-end", background: C.key, color: "#0B0614", borderRadius: 30, padding: "24px 30px", fontSize: 44, fontWeight: 800, display: "inline-block", opacity: eo(ramp(lt, 0.2, 0.6)) }}>/mera-writing-style</div>
            <div style={{ marginTop: 30, background: "#21173A", borderRadius: 30, padding: "26px 30px", fontSize: 44, color: C.ink, opacity: eo(ramp(lt, 1.2, 1.7)) }}>Aapke style mein, ek line mein.</div>
          </Window></div>; break;
      case "progress":
        body = <div style={{ position: "absolute", left: 90, right: 90, top: 740 }}><Window title="Skills · status" y={0} w={900} x={450}>
          <Check text="Gemini chat mein available" at={0.2} lt={lt} /><Check text="Free users ke liye bhi" at={1.0} lt={lt} color={C.cyan} /><Check text="Style ek skill mein save" at={1.8} lt={lt} color={C.key} />
          <Bar lt={lt} at={0.2} to={1} /></Window></div>; break;
      case "cta": {
        const p = eo(ramp(lt, 0.3, 0.9));
        const typedKey = spec.keyword.slice(0, Math.floor(clamp(lt / 0.9) * spec.keyword.length));
        body = <div style={{ position: "absolute", left: 80, right: 80, top: 740, opacity: p }}><Window title="Instagram · DM" y={0} w={880} x={440}>
          <div style={{ display: "flex", justifyContent: "space-between", fontSize: 50, fontWeight: 800 }}><span>{typedKey}<span style={{ color: C.cyan }}>|</span></span><span style={{ color: C.cyan }}>Post</span></div>
          <div style={{ marginTop: 34, background: "rgba(255,255,255,0.08)", borderRadius: 30, padding: 30, fontSize: 46 }}>Guide aa gayi! <br /><span style={{ color: C.mute, fontSize: 34 }}>DM · {spec.handle}</span></div>
          <div style={{ marginTop: 34, background: C.lime, color: "#0B0614", borderRadius: 30, padding: "24px 0", textAlign: "center", fontSize: 50, fontWeight: 900 }}>Following ✓</div>
        </Window></div>; break;
      }
      case "term": {
        const full = sh.text ?? ""; const n = Math.floor(clamp((lt - 0.3) / Math.max(1.2, full.length / 26)) * full.length);
        const done = n >= full.length;
        body = <div style={{ position: "absolute", left: 90, right: 90, top: 700 }}>
          <Window title={sh.title ?? "Claude Code"} y={0} w={900} x={450}>
            <div style={{ fontFamily: "monospace", fontSize: 44, lineHeight: 1.35, color: C.ink, minHeight: 200 }}>
              <span style={{ color: C.magenta, fontWeight: 900 }}>&gt; </span>{full.slice(0, n)}<span style={{ opacity: Math.floor(t * 2) % 2 ? 1 : 0, color: C.cyan }}>▌</span></div>
            {done && sh.reply && <div style={{ marginTop: 26, display: "flex", alignItems: "center", gap: 18, background: "rgba(163,230,53,0.12)", border: `2px solid ${C.lime}`, borderRadius: 24, padding: "20px 26px", fontSize: 42, fontWeight: 800, color: C.lime, opacity: eo(ramp(lt, 0.3 + Math.max(1.2, full.length / 26), 0.6 + Math.max(1.2, full.length / 26))) }}>✓ {sh.reply}</div>}
          </Window></div>; break;
      }
      case "addon":
        body = <div style={{ position: "absolute", left: 0, right: 0, top: 760, display: "flex", justifyContent: "center", gap: 34 }}>
          {(sh.lines ?? []).map((l, i) => { const p = bk(ramp(lt, 0.2 + i * 0.35, 0.65 + i * 0.35)); const col = [C.cyan, C.magenta, C.lime, C.key][i % 4];
            return <div key={i} style={{ width: 290, height: 330, borderRadius: 46, background: C.panel, border: `3px solid ${col}`, boxShadow: `0 0 60px ${col}55`, transform: `scale(${p}) rotate(${(i - 1) * 5}deg)`, display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center", color: C.ink, fontFamily: FONT }}>
              <div style={{ fontSize: 120 }}>{["🧩", "🎛️", "🔒", "✨"][i % 4]}</div><div style={{ fontSize: 44, fontWeight: 900, marginTop: 14, color: col }}>{l}</div></div>; })}
        </div>; break;
      case "backup": {
        const files = ["photo-1.jpg", "photo-2.jpg", "notes.txt"]; const del = lt > 1.0; const card = eo(ramp(lt, 1.6, 2.1));
        body = <div style={{ position: "absolute", left: 90, right: 90, top: 680 }}>
          <Window title="Claude Code · undo" y={0} w={900} x={450}>
            {files.map((fn, i) => <div key={fn} style={{ fontSize: 42, padding: "12px 0", color: del ? C.mute : C.ink, textDecoration: del ? "line-through" : "none", opacity: del ? 0.45 : 1, fontFamily: "monospace" }}>📄 {fn}</div>)}
            <div style={{ marginTop: 22, background: "#21173A", border: `3px solid ${C.lime}`, borderRadius: 28, padding: 26, opacity: card, transform: `translateY(${(1 - card) * 40}px)`, display: "flex", justifyContent: "space-between", alignItems: "center" }}>
              <div style={{ fontSize: 40, fontWeight: 800, color: C.lime }}>Backup saved ✓<br /><span style={{ fontSize: 32, color: C.mute, fontWeight: 600 }}>3 files</span></div>
              <div style={{ background: C.key, color: "#0B0614", borderRadius: 22, padding: "20px 30px", fontSize: 42, fontWeight: 900, transform: `scale(${lt > 2.4 ? 1 + 0.05 * Math.sin(t * 8) : 1})` }}>Restore</div>
            </div>
          </Window></div>; break;
      }
      case "meter": {
        const pct = Math.round(eo(ramp(lt, 0.3, 2.2)) * 62); const col = pct > 50 ? C.key : C.cyan;
        const rows: [string, number, string][] = [["Files", 34, C.cyan], ["Chat", 18, C.magenta], ["Tools", 10, C.lime]];
        body = <div style={{ position: "absolute", left: 90, right: 90, top: 680 }}>
          <Window title="Memory meter" y={0} w={900} x={450}>
            <div style={{ fontSize: 130, fontWeight: 900, color: col, lineHeight: 1 }}>{pct}%<span style={{ fontSize: 44, color: C.mute, fontWeight: 600 }}> bhara</span></div>
            <div style={{ marginTop: 20, height: 40, borderRadius: 20, background: "rgba(255,255,255,0.08)", overflow: "hidden" }}><div style={{ width: `${pct}%`, height: "100%", background: `linear-gradient(90deg, ${C.cyan}, ${C.key})` }} /></div>
            {rows.map(([k, v, c], i) => <div key={k} style={{ display: "flex", justifyContent: "space-between", fontSize: 40, marginTop: 22, opacity: eo(ramp(lt, 1.2 + i * 0.3, 1.6 + i * 0.3)) }}><span>{k}</span><span style={{ color: c, fontWeight: 900 }}>{v}%</span></div>)}
          </Window></div>; break;
      }
      case "lock": {
        const hit = lt > 1.1; const p = bk(ramp(lt, 1.1, 1.5));
        body = <div style={{ position: "absolute", left: 90, right: 90, top: 680 }}>
          <Window title="Claude Code" y={0} w={900} x={450}>
            <div style={{ fontFamily: "monospace", fontSize: 44, color: C.ink }}>Read <span style={{ color: C.key }}>.env</span></div>
            <div style={{ marginTop: 16, fontFamily: "monospace", fontSize: 34, color: C.mute, opacity: hit ? 0.35 : 1 }}>API_KEY=••••••••••••</div>
            <div style={{ marginTop: 30, display: "flex", alignItems: "center", gap: 24, background: "rgba(255,61,139,0.14)", border: `3px solid ${C.magenta}`, borderRadius: 28, padding: 28, transform: `scale(${hit ? p : 0})` }}>
              <div style={{ fontSize: 100 }}>🔒</div><div style={{ fontSize: 48, fontWeight: 900, color: C.magenta }}>BLOCKED<br /><span style={{ fontSize: 34, color: C.ink, fontWeight: 600 }}>Secret file. Mod ne roka.</span></div>
            </div>
          </Window></div>; break;
      }
      case "warn":
        body = <div style={{ position: "absolute", left: 90, right: 90, top: 700 }}>
          <Window title="Dhyan rahe" y={0} w={900} x={450}>
            <div style={{ fontSize: 120, textAlign: "center", transform: `scale(${bk(ramp(lt, 0, 0.4))})` }}>🛡️</div>
            {(sh.lines ?? []).map((l, i) => <Check key={l} text={l} at={0.5 + i * 0.8} lt={lt} color={[C.key, C.cyan, C.lime][i % 3]} />)}
          </Window></div>; break;
      case "kit":
        body = <Kit sh={sh as any} lt={lt} t={t} />; break;
      case "flat":
        body = <Flat scene={sh.scene ?? "intro"} lt={lt} t={t} labels={sh.labels} />; break;
      case "three":
        body = <>
          <div style={{ position: "absolute", left: 140, top: 560, width: 800, height: 800, borderRadius: 400, background: "radial-gradient(circle, rgba(34,211,238,0.40) 0%, rgba(255,61,139,0.16) 40%, transparent 70%)", filter: "blur(30px)" }} />
          <Neon3D scene={sh.scene ?? "core"} lt={lt} t={t} />
          {(sh.labels ?? []).length > 0 && <div style={{ position: "absolute", left: 0, right: 0, top: 1330, display: "flex", justifyContent: "center", gap: 26 }}>
            {(sh.labels ?? []).map((l, i) => <div key={l} style={{ fontFamily: FONT, fontWeight: 900, fontSize: 44, color: [C.cyan, C.magenta, C.lime, C.key][i % 4], background: "rgba(11,6,20,0.7)", border: `2px solid ${[C.cyan, C.magenta, C.lime, C.key][i % 4]}`, borderRadius: 22, padding: "10px 22px", opacity: eo(ramp(lt, 0.4 + i * 0.3, 0.8 + i * 0.3)) }}>{l}</div>)}
          </div>}
        </>; break;
      case "picker": {
        const opts: [string, string][] = [["Auto", ""], ["Everyday help", "Hydrogen"], ["Deeper analysis", "Neon"], ["Code & complex work", "Carbon"]];
        const sel = lt > 3.0;
        body = <div style={{ position: "absolute", left: 90, right: 90, top: 640 }}>
          <Window title="Gemini · model" y={0} w={900} x={450}>
            {opts.map(([a, b], i) => { const on = sel && i === 2; return <div key={a} style={{ display: "flex", justifyContent: "space-between", alignItems: "center", fontSize: 44, padding: "22px 24px", marginTop: 10, borderRadius: 22, background: on ? "rgba(34,211,238,0.16)" : "transparent", border: `3px solid ${on ? C.cyan : "transparent"}`, opacity: eo(ramp(lt, 0.1 + i * 0.15, 0.4 + i * 0.15)) }}>
              <span style={{ fontWeight: 800, color: on ? C.cyan : C.ink }}>{a}{b && <span style={{ color: C.mute, fontWeight: 600 }}> · {b}</span>}</span>{on && <span style={{ color: C.cyan, fontWeight: 900 }}>✓</span>}</div>; })}
            <div style={{ marginTop: 26, fontSize: 36, color: C.key, fontWeight: 800, opacity: eo(ramp(lt, 4.6, 5.1)) }}>Sirf Google AI Pro · Ultra</div>
          </Window></div>; break;
      }
      case "save":
        body = <div style={{ position: "absolute", left: 0, right: 0, top: 640, textAlign: "center", fontFamily: FONT }}>
          <div style={{ fontSize: 260, transform: `scale(${bk(ramp(lt, 0, 0.45))}) rotate(${Math.sin(t * 3) * 4}deg)` }}>🔖</div>
          <div style={{ fontSize: 170, fontWeight: 900, color: C.ink, lineHeight: 1 }}>Save<br /><span style={{ color: C.key }}>kar lo</span></div>
        </div>; break;
      case "follow":
        body = <div style={{ position: "absolute", inset: 0, display: "flex", alignItems: "center", justifyContent: "center" }}>
          <div style={{ fontFamily: FONT, fontSize: 190, fontWeight: 900, color: C.ink, textAlign: "center", lineHeight: 1, transform: `scale(${0.6 + 0.4 * eo(lt * 3)})` }}>Follow<br /><span style={{ color: C.key }}>karo</span></div></div>; break;
    }
  }

  return <AbsoluteFill style={{ background: C.bg, overflow: "hidden" }}>
    <Audio src={staticFile(spec.voice)} />
    {pop ? <PopBg t={t} i={t >= spec.voiceEnd ? spec.shots.length : Math.max(0, idx)} /> : <>
    <AbsoluteFill style={{ background: `linear-gradient(170deg, #120A2E 0%, #0B0614 55%, #06040D 100%)` }} />
    <div style={{ position: "absolute", width: 900, height: 900, left: -300 + Math.sin(t * 0.6) * 80, top: 180 + Math.cos(t * 0.5) * 60, borderRadius: 450, background: `radial-gradient(circle, ${C.cyan}66 0%, transparent 65%)`, filter: "blur(40px)" }} />
    <div style={{ position: "absolute", width: 980, height: 980, right: -380 + Math.cos(t * 0.45) * 70, top: 900 + Math.sin(t * 0.55) * 80, borderRadius: 490, background: `radial-gradient(circle, ${C.magenta}59 0%, transparent 65%)`, filter: "blur(50px)" }} />
    <div style={{ position: "absolute", width: 700, height: 700, left: 190, top: 1300 + Math.sin(t * 0.4) * 50, borderRadius: 350, background: `radial-gradient(circle, ${C.lime}2E 0%, transparent 65%)`, filter: "blur(50px)" }} />
    <AbsoluteFill style={{ backgroundImage: `linear-gradient(${C.glassLine} 1px, transparent 1px), linear-gradient(90deg, ${C.glassLine} 1px, transparent 1px)`, backgroundSize: "90px 90px", opacity: 0.35, maskImage: "radial-gradient(circle at 50% 40%, #000 0%, transparent 75%)" }} />
    {Array.from({ length: 30 }).map((_, i) => { const tw = 0.35 + 0.65 * Math.abs(Math.sin(t * 2.4 + i * 1.7));
      return <div key={i} style={{ position: "absolute", left: hash("x" + i) * 1080, top: hash("y" + i) * 1920, width: 10, height: 10, borderRadius: 5, background: "#FFF3C4", opacity: tw * 0.8, boxShadow: `0 0 14px ${C.key}` }} />; })}
    </>}
    <div style={{ position: "absolute", top: 70, width: "100%", textAlign: "center", color: pop ? INK : C.key, fontFamily: FONT, fontSize: 40, fontWeight: 800, letterSpacing: 3 }}>{spec.handle}</div>
    {pop && sh?.head && t < spec.voiceEnd && <PopHead head={sh.head} lt={lt} />}
    {!pop && sh?.head && t < spec.voiceEnd && <div style={{ position: "absolute", top: 150, width: "100%", textAlign: "center", fontFamily: FONT, fontSize: (sh.head.replace(/\*/g, "").length > 18 ? 100 : 120), padding: "0 50px", boxSizing: "border-box", fontWeight: 900, lineHeight: 1.05, color: C.ink, opacity: headP, transform: `scale(${0.9 + 0.1 * headP})` }}><Rich s={sh.head} kc={C.key} /></div>}
    {(() => {
      const cuts = spec.shots.map((x) => x.a).filter((a) => a > 0).concat([spec.voiceEnd]);
      const trans = spec.trans ?? (pop ? (["slab", "iris", "slab", "vhs"] as TransKind[]) : []);
      const nc = trans.length ? nearCut(t, cuts, trans) : null;
      const j = nc && nc.kind === "vhs" ? vhsJitter(nc.p, f) : null;
      const endP = eo(ramp(t, spec.voiceEnd, spec.voiceEnd + 0.5));
      const pu = pop && sh && t < spec.voiceEnd ? punch(lt) : { s: 1, r: 0 };
      const nextCol = nc ? POPS[(nc.i + 1) % POPS.length] : POPS[0];
      return <>
        <AbsoluteFill style={j ? { transform: `translateX(${j.x}px) skewX(${j.skew}deg)`, filter: `hue-rotate(${j.hue}deg) saturate(1.3)` } : { transform: `scale(${pu.s}) rotate(${pu.r}deg)` }}>{body}</AbsoluteFill>
        {(spec.mascot ?? pop) && sh && t < spec.voiceEnd && <Mascot t={t} mood={sh.bot ?? "happy"} say={lt > 0.3 && lt < 2.6 ? sh.botSay : undefined} x={sh.botX ?? 905} y={sh.botY ?? 1430} size={sh.botSize ?? 260} enter={(t - sh.a) / 0.35 + (idx > 0 ? 1 : 0)} flip={(sh.botX ?? 905) < 540} />}
        {(spec.mascot ?? pop) && t >= spec.voiceEnd && <Mascot t={t} mood="wink" x={540} y={1500} size={300} enter={endP} />}
        {nc && nc.kind === "vhs" && <Vhs p={nc.p} f={f} />}
        {nc && nc.kind === "pixel" && <Pixel p={nc.p} seed={nc.i + 1} />}
        {nc && nc.kind === "slab" && <Slab p={nc.p} color={nextCol[0]} color2={nextCol[1]} />}
        {nc && nc.kind === "iris" && <Iris p={nc.p} color={nextCol[0]} />}
        {spec.grain && <Grain f={f} />}
      </>;
    })()}
    {capOn && <CaptionPill text={cap} start={cs} t={t} keyword={spec.keyword} />}
  </AbsoluteFill>;
};
