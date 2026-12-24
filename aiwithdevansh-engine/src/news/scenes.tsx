import React from "react";
import { N, F, HEAD, TEXT, GROUNDS, cl, rp, xo, bk, io, fit } from "./base";
export type NShot = { a: number; b: number; scene: string; ground?: string; lines?: string[]; text?: string; sub?: string; stamp?: string; items?: string[]; pairs?: [string, string][]; marks?: number[]; mood?: string; hideDevu?: boolean; at?: number; pace?: number; n?: number; size?: number };
const W = 960; // stage width, left edge 60
type P = { sh: NShot; lt: number; t: number; cat: { color: string; on: string } };
const fg = (sh: NShot) => GROUNDS[sh.ground ?? "yellow"].fg;

/** Big stacked headline. *word* = sits on an ink/yellow plate. Each line rises out of its own mask. */
const Lines: React.FC<{ lines: string[]; lt: number; size: number; color: string; plate: string; plateFg: string; at?: number; gap?: number; max?: number }> = ({ lines, lt, size: want, color, plate, plateFg, at = 0, gap = 0.09, max = 958 }) => { const size = fit(lines, want, max); return <div>
  {lines.map((l, i) => { const p = xo(rp(lt, at + i * gap, at + 0.55 + i * gap)); const hl = l.startsWith("*"); const s = hl ? l.slice(1) : l;
    return <div key={i} style={{ overflow: "hidden", padding: "0.03em 0", marginBottom: hl ? size * 0.05 : 0 }}><div style={{ ...HEAD, fontSize: size, color: hl ? plateFg : color, display: "inline-block", background: hl ? plate : undefined, padding: hl ? "0.045em 0.1em 0.03em" : 0, marginLeft: hl ? "-0.02em" : 0, transform: `translateY(${(1 - p) * 110}%)`, whiteSpace: "nowrap" }}>{s}</div></div>; })}
</div>; };
const Stamp: React.FC<{ s: string; lt: number; at: number; bg: string; color: string; size?: number; rot?: number }> = ({ s, lt, at, bg, color, size = 120, rot = -7 }) => { const q = rp(lt, at, at + 0.16); if (q <= 0) return null; const k = 2.4 - 1.4 * (1 - Math.pow(1 - q, 3));
  return <div style={{ ...HEAD, fontSize: size, display: "inline-block", background: bg, color, padding: "0.12em 0.2em 0.08em", transform: `rotate(${rot}deg) scale(${k})`, opacity: cl(q * 3) }}>{s}</div>; };

// torn-edge polygon for the right side of a card
const tear = (n = 14, amp = 3.2, seed = 1) => { const r = (i: number) => { const x = Math.sin(i * 91.7 + seed * 13.1) * 43758.5; return x - Math.floor(x); };
  const pts = Array.from({ length: n + 1 }, (_, i) => [amp * r(i) , (i / n) * 100]); return pts; };

export const Scene: React.FC<P> = ({ sh, lt, t, cat }) => {
  const c = fg(sh); const items = sh.items ?? []; const at = sh.at ?? 0.6, pc = sh.pace ?? 0.6;
  const onInk = sh.ground === "ink"; const plate = sh.ground === "yellow" ? N.ink : sh.ground === "white" ? N.yellow : N.yellow; const plateFg = sh.ground === "yellow" ? N.yellow : N.ink;
  switch (sh.scene) {
    case "head": return <div style={{ position: "absolute", left: 60, top: 0, width: W }}>
      <Lines lines={sh.lines ?? []} lt={lt} size={sh.size ?? 210} color={c} plate={plate} plateFg={plateFg} />
      {sh.sub && <div style={{ ...TEXT, fontSize: 50, color: c, marginTop: 26, maxWidth: 820, opacity: rp(lt, 0.5, 0.8) }}>{sh.sub}</div>}
      {sh.stamp && <div style={{ marginTop: 26, marginLeft: 20 }}><Stamp s={sh.stamp} lt={lt} at={at} bg={cat.color} color={cat.on} size={150} /></div>}
    </div>;

    case "torn": { // a viral line on a card whose right part is missing, then slides back in with a highlighter sweep
      const full = rp(lt, at, at + 0.55); const j = xo(full); const sweep = io(rp(lt, at + 0.55, at + 1.35)); const pts = tear();
      const lp = `polygon(0 0, ${pts.map(([x, y]) => `${100 - x}% ${y}%`).join(", ")}, 0 100%)`;
      const inP = xo(rp(lt, 0, 0.5));
      return <div style={{ position: "absolute", left: 60, top: 10, width: W }}>
        <div style={{ filter: "drop-shadow(0 18px 0 rgba(0,0,0,0.16))", transform: `translateY(${(1 - inP) * 900}px) rotate(${-2 + full * 2}deg)` }}>
          <div style={{ background: N.white, padding: "46px 50px 40px", width: 900, boxSizing: "border-box", clipPath: lp }}>
            <div style={{ ...TEXT, fontSize: 34, color: N.mute, display: "flex", justifyContent: "space-between", paddingRight: 30 }}><span>{sh.sub}</span></div>
            <div style={{ ...TEXT, fontWeight: 850 as any, fontSize: 88, lineHeight: 1.02, color: N.ink, marginTop: 24, letterSpacing: "-0.02em" }}>{sh.text}</div>
          </div></div>
        <div style={{ position: "absolute", left: 60, top: 432, width: 860, height: 250, boxSizing: "border-box", border: `7px dashed ${c}`, opacity: rp(lt, 1.5, 1.7) * (1 - full) * (0.55 + 0.45 * Math.abs(Math.sin(t * 5))), display: "flex", alignItems: "center", justifyContent: "center", ...HEAD, fontSize: 110, color: c }}>Yahan kya tha?</div>
        <div style={{ marginTop: 6, marginLeft: 60, transform: `translateX(${(1 - j) * 1100}px) rotate(${(1 - j) * 9 + 1.5}deg)`, filter: "drop-shadow(0 18px 0 rgba(0,0,0,0.16))" }}>
          <div style={{ background: N.white, padding: "34px 46px 40px", width: 860, boxSizing: "border-box", position: "relative" }}>
            <span style={{ ...TEXT, fontWeight: 850 as any, fontSize: 88, lineHeight: 1.02, letterSpacing: "-0.02em", color: N.ink, backgroundImage: `linear-gradient(${N.yellow}, ${N.yellow})`, backgroundRepeat: "no-repeat", backgroundSize: `${sweep * 100}% 78%`, backgroundPosition: "0 60%", WebkitBoxDecorationBreak: "clone" as any, padding: "0 8px" }}>{sh.stamp}</span>
          </div></div>
      </div>; }

    case "neq": { // KUCH ≠ SAB : a grid where only some cells fill
      const n = 40, k = sh.n ?? 9; const pick = (i: number) => ((i * 27 + 7) % n) < k;
      return <div style={{ position: "absolute", left: 60, top: 0, width: W }}>
        <Lines lines={sh.lines ?? []} lt={lt} size={sh.size ?? 230} color={c} plate={plate} plateFg={plateFg} />
        <div style={{ display: "grid", gridTemplateColumns: "repeat(10, 64px)", gap: 15, marginTop: 40 }}>{Array.from({ length: n }).map((_, i) => { const p = xo(rp(lt, 0.25 + (i % 10) * 0.02 + Math.floor(i / 10) * 0.04, 0.6 + i * 0.012)); const f = pick(i) ? bk(rp(lt, at + (i % 7) * 0.07, at + 0.3 + (i % 7) * 0.07)) : 0;
          return <div key={i} style={{ width: 64, height: 64, borderRadius: 32, border: `6px solid ${c}`, boxSizing: "border-box", transform: `scale(${p})`, position: "relative" }}><div style={{ position: "absolute", inset: -6, borderRadius: 32, background: cat.color, transform: `scale(${f})` }} /></div>; })}</div>
      </div>; }

    case "watch": { // towers of different heights; a watch line comes down and tags only the tallest
      const hs = [120, 190, 520, 150, 230, 610, 140, 480, 170]; const lineY = 420; const ln = io(rp(lt, at, at + 0.8));
      return <div style={{ position: "absolute", left: 60, top: 0, width: W }}>
        <Lines lines={sh.lines ?? []} lt={lt} size={sh.size ?? 150} color={c} plate={plate} plateFg={plateFg} />
        <div style={{ position: "relative", height: 640, marginTop: 26 }}>
          {hs.map((h, i) => { const p = xo(rp(lt, 0.15 + i * 0.05, 0.8 + i * 0.05)); const top = h > lineY; const tag = top ? rp(lt, at + 0.8, at + 1.0) : 0;
            return <div key={i} style={{ position: "absolute", left: i * 90, bottom: 0, width: 74, height: h * p, background: tag > 0 ? N.yellow : c, opacity: top ? 1 : 0.28 }}>
              {top && <div style={{ position: "absolute", left: 17, top: 18, width: 40, height: 40, borderRadius: 20, background: N.red, transform: `scale(${bk(tag) * (1 + 0.12 * Math.sin(t * 8))})`, opacity: tag > 0 ? 1 : 0 }} />}</div>; })}
          <div style={{ position: "absolute", left: 0, width: 800 * ln, bottom: lineY, height: 10, background: N.red }} />
          <div style={{ ...TEXT, position: "absolute", left: 0, bottom: lineY + 24, fontSize: 40, color: N.ink, background: N.yellow, padding: "6px 14px", opacity: rp(lt, at + 0.7, at + 0.9), whiteSpace: "nowrap" }}>{sh.sub}</div>
        </div></div>; }

    case "limit": { // gauge with a limit post: the needle climbs and is stopped
      const a0 = -200, a1 = 20; const lim = 0.68; const u = lt < at ? 0.12 * io(rp(lt, 0.2, at)) : cl(0.12 + (lim - 0.12) * bk(rp(lt, at, at + 0.9), 1.2), 0, lim + 0.015) + (lt > at + 0.9 ? 0.006 * Math.sin(t * 26) : 0);
      const pt = (v: number, r: number) => { const g = (a0 + (a1 - a0) * v) * Math.PI / 180; return [450 + r * Math.cos(g), 430 + r * Math.sin(g)]; };
      const arc = (v0: number, v1: number, r: number) => { const [x0, y0] = pt(v0, r), [x1, y1] = pt(v1, r); return `M ${x0} ${y0} A ${r} ${r} 0 ${(v1 - v0) * 220 > 180 ? 1 : 0} 1 ${x1} ${y1}`; };
      const [nx, ny] = pt(u, 285); const [lx, ly] = pt(lim, 300), [mx, my] = pt(lim, 430); const lp = bk(rp(lt, at + 0.1, at + 0.4));
      return <div style={{ position: "absolute", left: 60, top: 0, width: W }}>
        <Lines lines={sh.lines ?? []} lt={lt} size={sh.size ?? 170} color={c} plate={plate} plateFg={plateFg} />
        <svg viewBox="0 0 900 560" width={820} height={510} style={{ display: "block", marginTop: 30, marginLeft: -20, overflow: "visible" }}>
          <path d={arc(0, xo(rp(lt, 0.1, 0.9)), 360)} stroke={c} strokeWidth={64} fill="none" opacity={0.22} />
          <path d={arc(0, Math.max(0.001, u), 360)} stroke={N.yellow} strokeWidth={64} fill="none" />
          {rp(lt, at + 0.9, at + 1.1) > 0 && <path d={arc(lim, 1, 360)} stroke={N.ink} strokeWidth={64} fill="none" opacity={rp(lt, at + 0.9, at + 1.1)} />}
          <line x1={lx} y1={ly} x2={lx + (mx - lx) * lp} y2={ly + (my - ly) * lp} stroke={N.white} strokeWidth={16} />
          <line x1={450} y1={430} x2={nx} y2={ny} stroke={c} strokeWidth={22} strokeLinecap="butt" /><circle cx={450} cy={430} r={42} fill={c} /><circle cx={450} cy={430} r={16} fill={GROUNDS[sh.ground ?? "red"].bg} />
          <text x={450} y={552} textAnchor="middle" fontFamily={F} fontWeight={800} fontSize={46} fill={c}>{items[0]}</text>
          <text x={mx + 14} y={my - 16} fontFamily={F} fontWeight={900} fontSize={46} fill={c} opacity={lp}>{items[1]}</text>
        </svg></div>; }

    case "track": { // where the thing really stands: done / waiting
      return <div style={{ position: "absolute", left: 60, top: 0, width: W }}>
        <Lines lines={sh.lines ?? []} lt={lt} size={sh.size ?? 170} color={c} plate={plate} plateFg={plateFg} />
        <div style={{ position: "relative", marginTop: 44 }}>
          <div style={{ position: "absolute", left: 40, top: 50, width: 12, height: (items.length - 1) * 170, background: c, opacity: 0.15 }} />
          {items.map((x, i) => { const done = x.startsWith("+"); const p = xo(rp(lt, at + i * pc, at + 0.45 + i * pc)); const pulse = !done && i === items.findIndex((z) => !z.startsWith("+")) ? 1 + 0.1 * Math.sin(t * 7) : 1; const [a, b] = x.slice(1).split("|");
            return <div key={i} style={{ height: 170, display: "flex", alignItems: "center", gap: 40, opacity: cl(p * 1.4), transform: `translateX(${(1 - p) * 160}px)` }}>
              <svg width={92} height={92} viewBox="0 0 92 92" style={{ flexShrink: 0, transform: `scale(${pulse})` }}><circle cx={46} cy={46} r={40} fill={done ? N.green : N.white} stroke={done ? N.green : i === items.findIndex((z) => !z.startsWith("+")) ? N.red : "#B9B9C2"} strokeWidth={11} />{done && <path d="M 26 47 L 41 62 L 67 33" stroke={N.white} strokeWidth={11} fill="none" />}</svg>
              <div><div style={{ ...HEAD, fontSize: 84, color: c, opacity: done ? 1 : 0.92 }}>{a}</div>{b && <div style={{ ...TEXT, fontSize: 38, color: N.mute, marginTop: 8 }}>{b}</div>}</div></div>; })}
        </div></div>; }

    case "list": { // numbered facts: "what it means for you"
      return <div style={{ position: "absolute", left: 60, top: 0, width: W }}>
        <Lines lines={sh.lines ?? []} lt={lt} size={sh.size ?? 170} color={c} plate={plate} plateFg={plateFg} />
        <div style={{ marginTop: 34 }}>{items.map((x, i) => { const p = xo(rp(lt, at + i * pc, at + 0.45 + i * pc)); return <div key={i} style={{ display: "flex", gap: 34, alignItems: "baseline", borderTop: `6px solid ${c}`, padding: "26px 0 30px", opacity: cl(p * 1.5), transform: `translateY(${(1 - p) * 60}px)`, width: 900 }}>
          <span style={{ ...HEAD, fontSize: 96, color: sh.ground === "white" ? cat.color : c, width: 60 }}>{i + 1}</span><span style={{ ...TEXT, fontSize: 56, color: c, flex: 1 }}>{x}</span></div>; })}</div></div>; }

    case "vote": { // full-bleed split question
      const p = xo(rp(lt, 0, 0.5)); const w = 540 + 26 * Math.sin(t * 2.2);
      return <div style={{ position: "absolute", left: 0, top: -330, width: 1080, height: 1920 }}>
        <div style={{ position: "absolute", left: 0, top: 0, width: w, height: 1920, background: N.green, transform: `translateY(${(1 - p) * -100}%)` }} />
        <div style={{ position: "absolute", left: w, right: 0, top: 0, height: 1920, background: N.red, transform: `translateY(${(1 - p) * 100}%)` }} />
        <div style={{ position: "absolute", left: 60, top: 350 }}><Lines lines={sh.lines ?? []} lt={lt} size={sh.size ?? 170} color={N.white} plate={N.ink} plateFg={N.white} at={0.15} /></div>
        {(sh.pairs?.[0] ?? ["HAAN", "NAHI"]).map((x, i) => { const q = bk(rp(lt, 0.5 + i * 0.18, 0.95 + i * 0.18)); return <div key={x} style={{ ...HEAD, position: "absolute", left: i ? 580 : 60, top: 735, fontSize: i ? 210 : 196, color: i ? N.white : N.ink, transform: `scale(${q})`, transformOrigin: "left bottom", opacity: cl(q * 2) }}>{x}</div>; })}
      </div>; }

    case "msgs": { // messages between agents (for Ajab AI stories). ">" = right side
      return <div style={{ position: "absolute", left: 60, top: 0, width: 900 }}>
        {(sh.lines ?? []).length > 0 && <Lines lines={sh.lines ?? []} lt={lt} size={sh.size ?? 150} color={c} plate={plate} plateFg={plateFg} />}
        <div style={{ marginTop: 34 }}>{items.map((x, i) => { const me = x.startsWith(">"); const p = bk(rp(lt, at + i * pc, at + 0.35 + i * pc)); return <div key={i} style={{ display: "flex", justifyContent: me ? "flex-end" : "flex-start", marginTop: 22, transform: `scale(${p})`, transformOrigin: me ? "right bottom" : "left bottom", opacity: cl(p * 2) }}><div style={{ ...TEXT, fontSize: 50, padding: "26px 34px", maxWidth: 700, background: me ? cat.color : onInk ? "#2A2A31" : N.white, color: me ? cat.on : onInk ? N.white : N.ink, borderRadius: me ? "34px 34px 6px 34px" : "34px 34px 34px 6px" }}>{me ? x.slice(1) : x}</div></div>; })}</div></div>; }

    case "big": return <div style={{ position: "absolute", left: 60, top: 0, width: W }}>
      <div style={{ ...HEAD, fontSize: sh.size ?? 420, color: c, transform: `scale(${1.25 - 0.25 * xo(rp(lt, 0, 0.45))})`, transformOrigin: "left top" }}>{sh.text}</div>
      {sh.lines && <Lines lines={sh.lines} lt={lt} at={0.35} size={150} color={c} plate={plate} plateFg={plateFg} />}
      {sh.sub && <div style={{ ...TEXT, fontSize: 50, color: c, marginTop: 24, opacity: rp(lt, 0.6, 0.9) }}>{sh.sub}</div>}</div>;
  }
  return null;
};
