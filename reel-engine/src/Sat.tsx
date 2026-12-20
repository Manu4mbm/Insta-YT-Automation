// "Sat" satellite map-story composition (hazem/Halifax style): satellite tiles + country tints + 3D icons + stat badges
// + bold word captions. 1080x1920. Tiles: tools/sat_tiles.py (EOX Sentinel-2 cloudless 2016, CC BY 4.0). Docs: docs/SAT.md
import React from "react";
import { AbsoluteFill, Audio, Img, staticFile, useCurrentFrame } from "remotion";
import { geoMercator, geoPath } from "d3-geo";
import sea from "./engine/sea-countries.json";
import extra from "./engine/sat-extra.json";
const countries = { features: [...(extra as any).features, ...(sea as any).features] };

const W = 1080, H = 1920, FPS = 30;
const clamp = (x: number, a = 0, b = 1) => Math.max(a, Math.min(b, x));
const eio = (x: number) => (x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2);
const eo = (x: number) => 1 - Math.pow(1 - x, 3);
const back = (x: number) => { const c = 1.7; return 1 + (c + 1) * Math.pow(x - 1, 3) + c * Math.pow(x - 1, 2); };
const wx = (lon: number) => (lon + 180) / 360;
const wy = (lat: number) => { const s = Math.sin((lat * Math.PI) / 180); return 0.5 - Math.log((1 + s) / (1 - s)) / (4 * Math.PI); };
const vis = (t: number, e: any) => t >= e.t && (e.out === undefined || t < e.out + 0.3);
const fo = (t: number, e: any) => (e.out === undefined ? 1 : 1 - clamp((t - e.out) / 0.3));
const FONT = "Poppins, 'Noto Color Emoji', sans-serif";
const COL: any = { red: ["rgba(214,48,49,0.58)", "rgba(255,200,200,0.95)"], blue: ["rgba(45,110,240,0.5)", "rgba(190,215,255,0.95)"], grey: ["rgba(110,110,110,0.62)", "rgba(220,220,220,0.9)"], yellow: ["rgba(255,205,40,0.55)", "rgba(255,235,140,1)"], green: ["rgba(40,190,110,0.5)", "rgba(170,255,200,0.95)"], orange: ["rgba(255,140,40,0.5)", "rgba(255,210,160,0.95)"] };

function camAt(cs: any[], t: number) {
  let x = wx(cs[0].c[0]), y = wy(cs[0].c[1]), z = cs[0].z;
  for (let i = 1; i < cs.length; i++) {
    const k = cs[i]; if (t < k.t) break;
    const p = eio(clamp((t - k.t) / (k.d ?? 1.4)));
    x += (wx(k.c[0]) - x) * p; y += (wy(k.c[1]) - y) * p; z += (k.z - z) * p;
  }
  return { x, y, z };
}

const Badge: React.FC<{ e: any; x: number; y: number; t: number }> = ({ e, x, y, t }) => {
  const p = back(clamp((t - e.t) / 0.35)); const bx = x + (e.dx ?? 0), by = y + (e.dy ?? 0);
  return <>
    {e.at && <svg width={W} height={H} style={{ position: "absolute", inset: 0, opacity: fo(t, e) * clamp((t - e.t) / 0.3) }}>
      <line x1={x} y1={y} x2={bx} y2={by + 60} stroke="#fff" strokeWidth={3} opacity={0.85} /><circle cx={x} cy={y} r={9} fill="#fff" /></svg>}
    <div style={{ position: "absolute", left: bx, top: by, transform: `translate(-50%,-50%) scale(${p})`, opacity: fo(t, e), display: "flex", alignItems: "center", gap: 18,
      background: "rgba(22,22,24,0.88)", border: "2px solid rgba(255,255,255,0.35)", borderRadius: 18, padding: "14px 26px 12px 20px", boxShadow: "0 8px 24px rgba(0,0,0,.45)", fontFamily: FONT, whiteSpace: "nowrap" }}>
      <div style={{ fontSize: 54, lineHeight: 1, paddingRight: 18, borderRight: "2px solid rgba(255,255,255,.35)" }}>{e.icon}</div>
      <div><div style={{ fontSize: 60, fontWeight: 800, color: "#fff", lineHeight: 1.05 }}>{e.num}</div>
        <div style={{ fontSize: 24, fontWeight: 600, color: "#cfcfcf", letterSpacing: 1 }}>{e.label}</div></div>
    </div></>;
};

export const Sat: React.FC<any> = (props) => {
  const spec = props.cams ? props : props.spec; const f = useCurrentFrame(); const t = f / FPS;
  const { x, y, z } = camAt(spec.cams, t); const maxL = spec.maxLevel ?? 13;
  const L = Math.max(2, Math.min(maxL, Math.round(z))); const s = Math.pow(2, z - L); const n = Math.pow(2, L);
  const px = x * n * 256, py = y * n * 256, hw = W / 2 / s + 256, hh = H / 2 / s + 256;
  const tiles: any[] = [];
  for (let tx = Math.floor((px - hw) / 256); tx <= Math.floor((px + hw) / 256); tx++)
    for (let ty = Math.max(0, Math.floor((py - hh) / 256)); ty <= Math.min(n - 1, Math.floor((py + hh) / 256)); ty++)
      tiles.push(<Img key={`${L}-${tx}-${ty}`} src={staticFile(`${spec.tiles}/${L}/${((tx % n) + n) % n}/${ty}.jpg`)}
        style={{ position: "absolute", left: W / 2 + (tx * 256 - px) * s, top: H / 2 + (ty * 256 - py) * s, width: 256 * s + 1, height: 256 * s + 1 }} />);
  const ws = 256 * Math.pow(2, z);
  const proj = geoMercator().scale(ws / (2 * Math.PI)).translate([W / 2 - (x - 0.5) * ws, H / 2 - (y - 0.5) * ws]).clipExtent([[-50, -50], [W + 50, H + 50]]);
  const path = geoPath(proj); const P = (ll: number[]) => [W / 2 + (wx(ll[0]) - x) * ws, H / 2 + (wy(ll[1]) - y) * ws];
  const geo = (name: string) => (countries as any).features.find((ft: any) => ft.properties.name === name);
  const els = spec.els ?? []; const fz = clamp((9.6 - z) / 3, 0.18, 1);
  // captions
  let ci = -1; (spec.caps ?? []).forEach((c: any, k: number) => { if (t >= c.t) ci = k; });
  const cap = ci >= 0 ? spec.caps[ci] : null; const capEnd = ci >= 0 && ci + 1 < spec.caps.length ? spec.caps[ci + 1].t : spec.voiceEnd + 0.4;
  return <AbsoluteFill style={{ background: "#0b2236", overflow: "hidden" }}>
    {spec.voice && <Audio src={staticFile(spec.voice)} />}
    <AbsoluteFill style={{ filter: "saturate(1.18) contrast(1.06) brightness(0.98)" }}>{tiles}</AbsoluteFill>
    <svg width={W} height={H} style={{ position: "absolute", inset: 0 }}>
      {els.filter((e: any) => e.k === "fill" && vis(t, e)).map((e: any, i: number) => {
        const g = geo(e.country); if (!g) return null; const d = path(g) ?? "";
        const sw = e.until !== undefined && t >= e.until; const c = COL[sw ? e.thenColor : e.color]; const a = clamp((t - e.t) / 0.5) * fo(t, e);
        const flash = sw ? 1 - clamp((t - e.until) / 0.4) : (e.pulse ? 0.5 + 0.5 * Math.sin((t - e.t) * 5) : 0);
        return <g key={i} opacity={a}><path d={d} fill={c[0]} opacity={fz} /><path d={d} fill="none" stroke={c[1]} strokeWidth={2.5 + flash * 6} strokeLinejoin="round" opacity={Math.max(fz, 0.6)} /></g>;
      })}
      {els.filter((e: any) => e.k === "route" && vis(t, e)).map((e: any, i: number) => {
        const pts = e.pts.map(P); const d = "M" + pts.map((p: number[]) => p.join(",")).join(" L"); const p = eio(clamp((t - e.t) / (e.d ?? 1.5)));
        return <g key={i} opacity={fo(t, e)}><mask id={`m${i}`}><path d={d} pathLength={1} stroke="#fff" strokeWidth={16} fill="none" strokeDasharray={`${p} 1`} /></mask>
          <path d={d} fill="none" stroke="#fff" strokeWidth={4} strokeDasharray="14 10" strokeDashoffset={-t * 40} strokeLinecap="round" mask={`url(#m${i})`} opacity={0.92} /></g>;
      })}
      {els.filter((e: any) => e.k === "ring" && vis(t, e)).map((e: any, i: number) => {
        const [cx, cy] = P(e.at); const lt = t - e.t; const p = eo(clamp(lt / 0.5)); const pulse = (lt * 0.9) % 1;
        return <g key={i} opacity={fo(t, e)}><circle cx={cx} cy={cy} r={e.r * p} fill="none" stroke={e.color} strokeWidth={6} />
          <circle cx={cx} cy={cy} r={e.r * (1 + pulse * 0.5)} fill="none" stroke={e.color} strokeWidth={3} opacity={(1 - pulse) * 0.8} />
          <circle cx={cx} cy={cy} r={e.r * p} fill={e.color} opacity={0.14} /></g>;
      })}
      {els.filter((e: any) => e.k === "ruler" && vis(t, e)).map((e: any, i: number) => {
        const [ax, ay] = P(e.a), [bx, by] = P(e.b); const p = eo(clamp((t - e.t) / (e.d ?? 0.9)));
        const ex = ax + (bx - ax) * p, ey = ay + (by - ay) * p; const L = Math.hypot(bx - ax, by - ay) || 1; const nx = -(by - ay) / L * 26, ny = (bx - ax) / L * 26;
        return <g key={i} opacity={fo(t, e)}><line x1={ax} y1={ay} x2={ex} y2={ey} stroke="#111" strokeWidth={14} strokeLinecap="round" opacity={0.5} />
          <line x1={ax} y1={ay} x2={ex} y2={ey} stroke="#ffd23a" strokeWidth={8} strokeLinecap="round" />
          <line x1={ax - nx} y1={ay - ny} x2={ax + nx} y2={ay + ny} stroke="#ffd23a" strokeWidth={8} strokeLinecap="round" />
          {p > 0.98 && <line x1={bx - nx} y1={by - ny} x2={bx + nx} y2={by + ny} stroke="#ffd23a" strokeWidth={8} strokeLinecap="round" />}</g>;
      })}
    </svg>
    {els.filter((e: any) => e.k === "night" && vis(t, e)).map((e: any, i: number) => {
      const q = clamp((t - (e.mt ?? e.t)) / (e.d ?? 10)); let lon = e.from + (e.to - e.from) * q;
      if (e.keys) { const K = e.keys; lon = K[0][1]; for (let k = 0; k < K.length - 1; k++) if (t >= K[k][0]) lon = t >= K[k + 1][0] ? K[k + 1][1] : K[k][1] + (K[k + 1][1] - K[k][1]) * ((t - K[k][0]) / (K[k + 1][0] - K[k][0])); }
      const latAt = (yv: number) => (Math.atan(Math.sinh(Math.PI * (1 - 2 * yv))) * 180) / Math.PI;
      const lt = latAt(y - H / 2 / ws), lb = latAt(y + H / 2 / ws), kk = e.slope ?? 0.45, rl = e.lat ?? 23;
      const xT = P([lon + kk * (lt - rl), 0])[0], xB = P([lon + kk * (lb - rl), 0])[0], xm = (xT + xB) / 2;
      const a = (e.op ?? 0.74) * fo(t, e) * clamp((t - e.t) / 0.4); const moving = e.keys ? t < e.keys[e.keys.length - 1][0] : q < 1;
      return <svg key={"n" + i} width={W} height={H} style={{ position: "absolute", inset: 0 }}>
        <defs><linearGradient id={"ng" + i} gradientUnits="userSpaceOnUse" x1={xm - 170} x2={xm + 8} y1={0} y2={0}><stop offset="0" stopColor="#040920" stopOpacity={a} /><stop offset="1" stopColor="#040920" stopOpacity={0} /></linearGradient>
        <filter id={"nb" + i}><feGaussianBlur stdDeviation="14" /></filter></defs>
        <polygon points={`-30000,0 ${xT + 8},0 ${xB + 8},${H} -30000,${H}`} fill={`url(#ng${i})`} />
        {moving && <line x1={xT} y1={0} x2={xB} y2={H} stroke="#ffc54a" strokeWidth={26} opacity={0.5 * fo(t, e)} filter={`url(#nb${i})`} />}
        {moving && <line x1={xT} y1={0} x2={xB} y2={H} stroke="#ffe08a" strokeWidth={4} opacity={0.85 * fo(t, e)} />}
      </svg>;
    })}
    {els.filter((e: any) => e.k === "clock" && vis(t, e)).map((e: any, i: number) => {
      const tm = (s: string) => { const [h, m] = s.split(":").map(Number); return h * 60 + m; };
      const q = eio(clamp((t - (e.mt ?? e.t)) / (e.d ?? 1.5))); const mins = tm(e.from) + (tm(e.to ?? e.from) - tm(e.from)) * q;
      const hh = Math.floor(mins / 60), mm = Math.floor(mins % 60); const a = clamp((t - e.t) / 0.35) * fo(t, e); const sc = 0.7 + 0.3 * eo(clamp((t - e.t) / 0.45));
      const day = e.day !== undefined ? (e.day === true ? 1 : clamp((t - e.day) / 0.8)) : 1; const R = e.r ?? 120;
      const ha = ((hh % 12) + mm / 60) * 30, ma = mm * 6;
      return <div key={"c" + i} style={{ position: "absolute", left: e.xy[0], top: e.xy[1], transform: `translate(-50%,-50%) scale(${sc})`, opacity: a, textAlign: "center" }}>
        <div style={{ width: R * 2, height: R * 2, borderRadius: "50%", position: "relative", margin: "0 auto",
          background: `radial-gradient(circle at 50% 35%, rgba(${255 - 200 * (1 - day)},${236 - 196 * (1 - day)},${170 - 110 * (1 - day)},1), rgba(${250 - 225 * (1 - day)},${170 - 140 * (1 - day)},${60 - 10 * (1 - day)},1))`,
          border: "8px solid #fff", boxShadow: `0 10px 40px rgba(0,0,0,.6), 0 0 ${60 * day}px rgba(255,190,60,${0.8 * day})` }}>
          {[...Array(12)].map((_, k) => <div key={k} style={{ position: "absolute", left: "50%", top: "50%", width: 6, height: k % 3 ? 14 : 26, background: day > 0.5 ? "#3a2400" : "#cfd8ff", transform: `translate(-50%,-50%) rotate(${k * 30}deg) translateY(${-R + 26}px)`, borderRadius: 3 }} />)}
          <div style={{ position: "absolute", left: "50%", top: "50%", width: 12, height: R * 0.52, background: day > 0.5 ? "#2a1a00" : "#fff", borderRadius: 6, transformOrigin: "50% 100%", transform: `translate(-50%,-100%) rotate(${ha}deg)` }} />
          <div style={{ position: "absolute", left: "50%", top: "50%", width: 8, height: R * 0.78, background: day > 0.5 ? "#2a1a00" : "#fff", borderRadius: 4, transformOrigin: "50% 100%", transform: `translate(-50%,-100%) rotate(${ma}deg)` }} />
          <div style={{ position: "absolute", left: "50%", top: "50%", width: 24, height: 24, borderRadius: "50%", background: "#d2342c", transform: "translate(-50%,-50%)" }} />
          <div style={{ position: "absolute", left: "50%", top: -R * 0.5, transform: "translateX(-50%)", fontSize: R * 0.55 }}>{day > 0.5 ? "☀️" : "🌙"}</div>
        </div>
        <div style={{ marginTop: 18, fontFamily: FONT, fontWeight: 900, fontSize: R * 0.62, color: "#fff", textShadow: "0 4px 14px rgba(0,0,0,.9)" }}>{`${hh}:${String(mm).padStart(2, "0")}`}</div>
        {e.label && <div style={{ fontFamily: FONT, fontWeight: 800, fontSize: R * 0.3, color: "#ffd23a", textShadow: "0 3px 10px rgba(0,0,0,.9)" }}>{e.label}</div>}
      </div>;
    })}
    {els.filter((e: any) => e.k === "ghost" && vis(t, e)).map((e: any, i: number) => {
      const g = geo(e.shape); if (!g) return null; const q = eio(clamp((t - (e.mt ?? e.t)) / (e.d ?? 2.5)));
      const clat = e.from[1] + (e.to[1] - e.from[1]) * q, clon = e.from[0] + (e.to[0] - e.from[0]) * q; const lift = Math.sin(Math.PI * q);
      const conv = (r: number[][]) => r.map(([dx, dy]) => { const la = clat + dy / 110.574; return [clon + dx / (111.32 * Math.cos((la * Math.PI) / 180)), la]; });
      const gm = g.geometry; const coords = gm.type === "Polygon" ? gm.coordinates.map(conv) : gm.coordinates.map((pp: any) => pp.map(conv));
      const d = path({ type: "Feature", properties: {}, geometry: { type: gm.type, coordinates: coords } } as any) ?? "";
      const c = COL[e.color ?? "red"]; const a = clamp((t - e.t + 0.3) / 0.3) * fo(t, e); const [lx, ly] = P([clon, clat]);
      return <React.Fragment key={"g" + i}><svg width={W} height={H} style={{ position: "absolute", inset: 0, opacity: a }}>
        <path d={d} fill="#000" opacity={0.35 * lift} transform={`translate(${lift * 22},${lift * 34})`} />
        <path d={d} fill={c[0]} transform={`translate(0,${-lift * 10})`} /><path d={d} fill="none" stroke={c[1]} strokeWidth={4} strokeLinejoin="round" transform={`translate(0,${-lift * 10})`} /></svg>
        {e.label && <div style={{ position: "absolute", left: lx, top: ly - lift * 10, transform: "translate(-50%,-50%)", opacity: a, background: "rgba(20,20,22,.85)", color: "#fff",
          fontFamily: FONT, fontWeight: 800, fontSize: 36, padding: "6px 20px", borderRadius: 30, border: `2px solid ${c[1]}`, whiteSpace: "nowrap" }}>{e.label}</div>}</React.Fragment>;
    })}
    {els.filter((e: any) => e.k === "icon" && vis(t, e)).map((e: any, i: number) => {
      let [ix, iy] = e.at ? P(e.at) : e.xy; const lt = t - e.t; const sz = e.size ?? 300;
      if (e.move) { const q = eio(clamp((t - e.move.t) / e.move.d)); const pts = e.move.pts.map(P); const k = q * (pts.length - 1), j = Math.min(pts.length - 2, Math.floor(k)), fr = k - j;
        ix = pts[j][0] + (pts[j + 1][0] - pts[j][0]) * fr; iy = pts[j][1] + (pts[j + 1][1] - pts[j][1]) * fr; }
      return <Img key={i} src={staticFile(e.src)} style={{ position: "absolute", left: ix - sz / 2, top: iy - sz / 2 + Math.sin(lt * 2.4) * 7, width: sz, height: sz,
        transform: `scale(${back(clamp(lt / 0.35))})`, opacity: fo(t, e), filter: "drop-shadow(0 14px 12px rgba(0,0,0,.45))" }} />;
    })}
    {els.filter((e: any) => e.k === "pill" && vis(t, e)).map((e: any, i: number) => {
      const [px2, py2] = P(e.at); const p = back(clamp((t - e.t) / 0.3));
      return <div key={i} style={{ position: "absolute", left: px2, top: py2, transform: `translate(-50%,-50%) scale(${p})`, opacity: fo(t, e), background: "#fff", color: "#141414",
        fontFamily: FONT, fontWeight: 700, fontSize: 34, padding: "6px 20px", borderRadius: 40, boxShadow: "0 6px 16px rgba(0,0,0,.4)", whiteSpace: "nowrap" }}>{e.text}</div>;
    })}
    {els.filter((e: any) => e.k === "stamp" && vis(t, e)).map((e: any, i: number) => {
      const [sx, sy] = P(e.at); const p = clamp((t - e.t) / 0.25); const sc = 1.8 - 0.8 * eo(p);
      return <div key={i} style={{ position: "absolute", left: sx, top: sy, transform: `translate(-50%,-50%) rotate(-12deg) scale(${sc})`, opacity: p * fo(t, e), border: "7px solid #ff3b30",
        color: "#ff3b30", background: "rgba(255,255,255,.82)", fontFamily: FONT, fontWeight: 800, fontSize: 64, padding: "2px 22px", borderRadius: 12, letterSpacing: 2, whiteSpace: "nowrap" }}>{e.text}</div>;
    })}
    {els.filter((e: any) => e.k === "badge" && vis(t, e)).map((e: any, i: number) => { const [bx, by] = e.at ? P(e.at) : e.xy; return <Badge key={i} e={e} x={bx} y={by} t={t} />; })}
    {cap && t < capEnd && (() => {
      const lt = t - cap.t; const hl = cap.hl || ""; const k = hl ? cap.text.indexOf(hl) : -1;
      const parts = k >= 0 ? [[cap.text.slice(0, k), "#fff"], [hl, "#ffd23a"], [cap.text.slice(k + hl.length), "#fff"]] : [[cap.text, "#fff"]];
      return <div style={{ position: "absolute", left: 60, right: 60, top: 1240, textAlign: "center", fontFamily: FONT, fontWeight: 800, fontSize: 76, lineHeight: 1.25,
        transform: `scale(${0.86 + 0.14 * back(clamp(lt / 0.18))})`, textShadow: "0 4px 14px rgba(0,0,0,.85), 0 0 3px rgba(0,0,0,.9)" }}>
        {parts.map(([s2, c], j) => <span key={j} style={{ color: c as string }}>{s2}</span>)}</div>;
    })()}
    <div style={{ position: "absolute", left: 0, right: 0, top: 0, height: 520, background: "linear-gradient(180deg, rgba(5,18,32,.92), rgba(5,18,32,.55) 45%, rgba(5,18,32,0))" }} />
    <div style={{ position: "absolute", left: 0, right: 0, bottom: 0, height: 420, background: "linear-gradient(180deg, rgba(0,0,0,0), rgba(0,0,0,.35))" }} />
    {spec.credit && <div style={{ position: "absolute", left: 0, right: 0, bottom: 34, textAlign: "center", fontFamily: FONT, fontSize: 19, color: "rgba(255,255,255,.7)" }}>{spec.credit}</div>}
    <div style={{ position: "absolute", right: 40, top: 110, fontFamily: FONT, fontWeight: 700, fontSize: 28, color: "rgba(255,255,255,.8)", textShadow: "0 2px 6px rgba(0,0,0,.7)" }}>@indiabybharat</div>
  </AbsoluteFill>;
};
