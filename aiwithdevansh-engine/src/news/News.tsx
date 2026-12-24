import React from "react";
import { AbsoluteFill, Audio, Sequence, staticFile, useCurrentFrame } from "remotion";
import { N, F, HEAD, TEXT, CATS, GROUNDS, Devu, Mark, Mood, cl, rp, xo, bk, io, fit } from "./base";
import { Scene, NShot } from "./scenes";
export type NSpec = { slug: string; date: string; day?: string; cat: string; voice?: string; voiceEnd: number; endCard: number; bed?: string; bedVol?: number; captions: [number, string][]; shots: NShot[]; sources: [number, string][]; time?: string; handle?: string };
const STAGE = 330;

export const Header: React.FC<{ date: string; cat: string; fg: string; bg: string; t: number; p?: number }> = ({ date, cat, fg, bg, t, p = 0 }) => { const k = CATS[cat] ?? CATS.badi; const tagBg = bg === k.color ? N.ink : k.color; const tagFg = bg === k.color ? N.white : k.on;
  return <div style={{ position: "absolute", left: 60, right: 60, top: 196 }}>
    <div style={{ display: "flex", alignItems: "center", height: 74 }}>
      <div style={{ width: 34, height: 34, borderRadius: 17, background: bg === N.red ? N.white : N.red, transform: `scale(${1 + 0.18 * Math.max(0, Math.sin(t * 5))})`, marginRight: 18 }} />
      <span style={{ ...HEAD, fontSize: 62, color: fg }}>Aaj Ka AI</span>
      <span style={{ ...HEAD, fontSize: 62, color: fg, opacity: 0.45, marginLeft: 22 }}>{date}</span>
      <span style={{ ...TEXT, fontWeight: 850 as any, fontSize: 34, marginLeft: "auto", background: tagBg, color: tagFg, padding: "12px 20px" }}>{k.label}</span></div>
    <div style={{ height: 6, marginTop: 14, background: fg, opacity: 0.18 }} /><div style={{ height: 6, marginTop: -6, width: `${p * 100}%`, background: fg }} />
  </div>; };

const Caption: React.FC<{ s: string; lt: number; fg: string; bg: string }> = ({ s, lt, fg, bg }) => { const dark = bg !== N.ink; const pl = dark ? N.ink : N.white, tx = dark ? N.white : N.ink; const ws = s.split(" ");
  return <div style={{ position: "absolute", left: 60, top: 1300, width: 900 }}>
    <span style={{ ...TEXT, fontWeight: 800 as any, fontSize: 62, lineHeight: 1.36, color: tx, background: pl, WebkitBoxDecorationBreak: "clone" as any, boxDecorationBreak: "clone", padding: "0.1em 0.26em" }}>
      {ws.map((w, i) => { const hl = w.startsWith("*"); const v = w.replace(/\*/g, ""); const on = lt > (i - 1) * 0.08; return <span key={i} style={{ color: hl ? (dark ? N.yellow : N.red) : tx, opacity: on ? 1 : 0.001 }}>{v}{i < ws.length - 1 ? " " : ""}</span>; })}</span></div>; };

export const News: React.FC<{ spec: NSpec }> = ({ spec }) => {
  const f = useCurrentFrame(), t = f / 30; const cat = CATS[spec.cat] ?? CATS.badi; const end = t >= spec.voiceEnd;
  const i = Math.max(0, spec.shots.findIndex((s) => t >= s.a && t < s.b)); const sh = spec.shots[i]; const lt = t - sh.a + (i === 0 ? 0.75 : 0); // frame 0 already reads, for the feed and the loop
  const G = end ? GROUNDS.yellow : GROUNDS[sh.ground ?? "yellow"]; const split = sh.scene === "vote" && !end;
  let cap = "", cs = 0; for (const [a, x] of spec.captions) if (t >= a) { cap = x; cs = a; }
  let src = ""; for (const [a, x] of spec.sources) if (t >= a) src = x;
  // the live dot opens up into the next shot's ground
  const nextA = end ? 1e9 : (spec.shots[i + 1]?.a ?? spec.voiceEnd); const nG = spec.shots[i + 1] ? GROUNDS[spec.shots[i + 1].ground ?? "yellow"] : GROUNDS.yellow; const w = rp(t, nextA - 0.2, nextA);
  const el = t - spec.voiceEnd; const pr = cl(t / spec.voiceEnd);
  const inn = end ? 1 : 1 + 0.035 * (1 - xo(rp(lt, 0, 0.5)));
  return <AbsoluteFill style={{ background: G.bg, overflow: "hidden" }}>
    {spec.voice && <Audio src={staticFile(spec.voice)} />}
    {spec.bed && <Audio src={staticFile(spec.bed)} volume={spec.bedVol ?? 0.16} />}
    {!split && <div style={{ position: "absolute", width: 1500, height: 1500, borderRadius: 750, background: G.tone, left: 260 + 70 * Math.sin(t * 0.7 + i), top: 520 + 60 * Math.cos(t * 0.6 + i) }} />}
    {!end && <div style={{ position: "absolute", left: 0, top: STAGE, width: 1080, height: 940, transform: `scale(${inn})`, transformOrigin: "60px 200px" }}><Scene sh={sh} lt={lt} t={t} cat={cat} /></div>}
    {!end && <Header date={spec.date} cat={spec.cat} fg={split ? N.white : G.fg} bg={split ? N.red : G.bg} t={t} p={pr} />}
    {!end && !sh.hideDevu && <div style={{ position: "absolute", right: 60, top: 1140 - 270 * 0.55 + (1 - bk(rp(lt, 0.05, 0.4))) * 60 }}><Devu t={t} size={132} mood={(sh.mood as Mood) ?? "calm"} talk body={sh.ground === "ink" ? N.white : N.ink} eye={sh.ground === "ink" ? N.ink : N.white} dot={sh.ground === "red" || split ? N.yellow : N.red} /></div>}
    {!end && cap && <Caption s={cap} lt={t - cs} fg={G.fg} bg={split ? N.white : G.bg} />}
    {!end && src && <div style={{ ...TEXT, position: "absolute", left: 60, top: 1510, fontSize: 32, color: split ? N.white : G.fg, opacity: 0.78 }}>Source: {src}</div>}
    {w > 0 && <div style={{ position: "absolute", left: 77, top: 233, width: 2, height: 2 }}><div style={{ position: "absolute", left: -2100, top: -2100, width: 4200, height: 4200, borderRadius: 2100, background: nG.bg, transform: `scale(${Math.pow(w, 2.2)})` }} /></div>}
    {end && <AbsoluteFill>
      <div style={{ position: "absolute", left: 60, top: 420, transform: `translateY(${(1 - xo(rp(el, 0, 0.5))) * 200}px)` }}><Mark h={430} t={t} still={false} /></div>
      <div style={{ position: "absolute", left: 60, top: 930 }}>{["Aaj Ka AI", spec.time ?? "Roz 1:30 baje"].map((l, k) => <div key={l} style={{ overflow: "hidden" }}><div style={{ ...HEAD, fontSize: k ? 150 : 230, color: N.ink, transform: `translateY(${(1 - xo(rp(el, 0.12 + k * 0.1, 0.65 + k * 0.1))) * 110}%)` }}>{l}</div></div>)}
        <div style={{ ...TEXT, fontSize: 48, color: N.ink, marginTop: 34, opacity: rp(el, 0.5, 0.8) }}>Ek khabar. Poora sach. Source ke saath.</div>
        <div style={{ ...TEXT, fontSize: 44, color: N.ink, marginTop: 16, opacity: rp(el, 0.6, 0.9) * 0.7 }}>{spec.handle ?? "@aiwithdevansh"}</div></div>
    </AbsoluteFill>}
  </AbsoluteFill>;
};

// ---------- brand pieces ----------
export const NewsDP: React.FC = () => <AbsoluteFill style={{ background: N.yellow, alignItems: "center", justifyContent: "center" }}><div style={{ marginTop: -24 }}><Mark h={410} eye={N.yellow} /></div></AbsoluteFill>;
export const NewsBanner: React.FC = () => <AbsoluteFill style={{ background: N.yellow, overflow: "hidden" }}>
  <div style={{ position: "absolute", width: 1500, height: 1500, borderRadius: 750, background: GROUNDS.yellow.tone, left: 1120, top: -120 }} />
  <div style={{ position: "absolute", left: 420, top: 424, display: "flex", alignItems: "flex-end", gap: 44 }}><Mark h={228} />
    <div><div style={{ ...HEAD, fontSize: 158, color: N.ink }}>Aaj Ka AI</div><div style={{ ...TEXT, fontSize: 41, color: N.ink, marginTop: 12 }}>Roz ek AI khabar. Poora sach, Hinglish mein.</div></div></div>
  <div style={{ ...TEXT, position: "absolute", left: 420, top: 684, fontSize: 30, color: N.white, background: N.ink, padding: "8px 16px" }}>Roz 1:30 baje · AI with Devansh</div>
</AbsoluteFill>;
/** Reel cover / grid tile. Everything important sits inside the 3:4 grid crop (y 240–1680). */
export type CoverP = { date: string; cat: string; ground: string; lines: string[]; size?: number; sub?: string; mood?: string };
export const Cover: React.FC<{ c: CoverP }> = ({ c }) => { const G = GROUNDS[c.ground]; const plate = c.ground === "yellow" ? N.ink : N.yellow, pf = c.ground === "yellow" ? N.yellow : N.ink; const [d, m] = c.date.split(" ");
  return <AbsoluteFill style={{ background: G.bg, overflow: "hidden" }}>
    <div style={{ position: "absolute", width: 1500, height: 1500, borderRadius: 750, background: G.tone, left: 330, top: 620 }} />
    <div style={{ position: "absolute", left: 70, top: 300, display: "flex", alignItems: "center", right: 70 }}><div style={{ width: 40, height: 40, borderRadius: 20, background: c.ground === "red" ? N.white : N.red, marginRight: 18 }} /><span style={{ ...HEAD, fontSize: 70, color: G.fg }}>Aaj Ka AI</span><span style={{ ...HEAD, fontSize: 70, color: G.fg, marginLeft: "auto" }}>{d} {m}</span></div>
    <div style={{ position: "absolute", left: 70, top: 470 }}>{c.lines.map((l, i) => { const hl = l.startsWith("*"); return <div key={i} style={{ marginBottom: hl ? 16 : 4 }}><span style={{ ...HEAD, fontSize: fit(c.lines, c.size ?? 270, 940), color: hl ? pf : G.fg, background: hl ? plate : undefined, padding: hl ? "0.045em 0.1em 0.03em" : 0, display: "inline-block", whiteSpace: "nowrap" }}>{hl ? l.slice(1) : l}</span></div>; })}</div>
    <div style={{ position: "absolute", left: 70, bottom: 300, ...TEXT, fontSize: 52, color: G.fg, maxWidth: 680, textWrap: "balance" as any }}>{c.sub}</div>
    <div style={{ position: "absolute", right: 80, bottom: 270 }}><Devu t={0} size={190} still mood={(c.mood as Mood) ?? "calm"} body={c.ground === "ink" ? N.white : N.ink} eye={c.ground === "ink" ? N.ink : N.white} dot={c.ground === "red" ? N.yellow : N.red} /></div>
  </AbsoluteFill>; };
