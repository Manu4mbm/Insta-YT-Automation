// "Trip" itinerary reel (Umesh / ElevenLabs "Europe by train" formula): miniature-diorama scenes (stills + a few AI clips),
// day chip + progress, street mini-map card with route, big place title + time, stylised train-route map legs, itinerary end card.
// 1080x1920. Maps: tools/trip_maps.py (EOX osm_3857, Data © OpenStreetMap contributors, Rendering © EOX). Docs: docs/TRIP.md
import React from "react";
import { AbsoluteFill, Audio, Img, OffthreadVideo, Sequence, staticFile, useCurrentFrame, delayRender, continueRender } from "remotion";
import { geoMercator, geoPath } from "d3-geo";
import region from "./engine/raj-region.json";

const W = 1080, H = 1920, FPS = 30;
const clamp = (x: number, a = 0, b = 1) => Math.max(a, Math.min(b, x));
const eio = (x: number) => (x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2);
const eo = (x: number) => 1 - Math.pow(1 - x, 3);
const back = (x: number) => { const c = 1.6; return 1 + (c + 1) * Math.pow(x - 1, 3) + c * Math.pow(x - 1, 2); };
const DEV = "NotoDev, TiroHi, sans-serif", LAT = "Inter, NotoDev, sans-serif", SERIF = "TiroHi, NotoDev, serif";
const YEL = "#ffd166", INK = "#2b2118", CREAM = "#f6eedc";

let fontsReady = false;
const useFonts = () => {
  const [h] = React.useState(() => (fontsReady ? null : delayRender("fonts")));
  React.useEffect(() => {
    if (fontsReady || h === null) return;
    const fs = [
      new FontFace("TiroHi", `url(${staticFile("atlas/TiroDevanagariHindi-Regular.ttf")})`),
      new FontFace("NotoDev", `url(${staticFile("noto-serif-devanagari-devanagari-800-normal.woff2")})`, { weight: "800" }),
      new FontFace("Inter", `url(${staticFile("inter-latin-800-normal.woff2")})`, { weight: "800" }),
      new FontFace("Inter", `url(${staticFile("inter-latin-600-normal.woff2")})`, { weight: "600" }),
    ];
    Promise.all(fs.map((f) => f.load().then((x) => (document as any).fonts.add(x)))).then(() => { fontsReady = true; continueRender(h); });
  }, []);
};

// ---------- background media ----------
const Media: React.FC<{ s: any; dir: string; t: number }> = ({ s, dir, t }) => {
  const d = s.end - s.t, p = clamp((t - s.t) / (d + 0.5));
  if (s.clip) return <Sequence from={Math.round((s.t - 0.15) * FPS)} layout="none">
    <OffthreadVideo src={staticFile(`${dir}/clip/${s.clip}.mp4`)} muted playbackRate={Math.min(1, 4.9 / (d + 0.65))}
      style={{ position: "absolute", width: W, height: H, objectFit: "cover", transform: `scale(${1.02 + 0.03 * p})` }} /></Sequence>;
  const k = s.kb ?? [0, 0];
  return <Img src={staticFile(`${dir}/img/${s.img}.jpg`)} style={{ position: "absolute", width: W, height: H, objectFit: "cover",
    transform: `scale(${1.05 + 0.08 * eio(p)}) translate(${k[0] * p}px, ${k[1] * p}px)` }} />;
};

// ---------- day chip ----------
const Chip: React.FC<{ s: any; dir: string; t: number; days: number }> = ({ s, dir, t, days }) => {
  const a = eo(clamp((t - s.t - 0.05) / 0.45));
  return <div style={{ position: "absolute", left: 54, top: 96, display: "flex", alignItems: "center", gap: 24, opacity: a, transform: `translateY(${(1 - a) * -20}px)` }}>
    <div style={{ width: 112, height: 112, background: "#fff", padding: 7, borderRadius: 10, transform: "rotate(-4deg)", boxShadow: "0 6px 18px rgba(0,0,0,.4)",
      backgroundImage: "radial-gradient(circle at 50% 50%, #fff 60%, #fff 61%)" }}>
      <Img src={staticFile(`${dir}/stamp/${s.stamp}.jpg`)} style={{ width: 98, height: 98, objectFit: "cover", borderRadius: 4 }} />
    </div>
    <div>
      <div style={{ fontFamily: DEV, fontWeight: 800, fontSize: 44, color: "#fff", textShadow: "0 3px 12px rgba(0,0,0,.6)", lineHeight: 1.25, whiteSpace: "nowrap" }}>
        {"दिन "}<span style={{ fontFamily: LAT, color: YEL }}>{String(s.day).padStart(2, "0")}</span>{"  ·  "}{s.city}</div>
      <div style={{ display: "flex", gap: 8, marginTop: 12 }}>
        {Array.from({ length: days }).map((_, i) => <div key={i} style={{ width: 46, height: 9, borderRadius: 5,
          background: i < s.day ? YEL : "rgba(255,255,255,.4)", boxShadow: "0 2px 6px rgba(0,0,0,.35)" }} />)}
      </div>
    </div>
  </div>;
};

// ---------- mini map card ----------
const House = ({ x, y }: any) => <g transform={`translate(${x},${y})`}>
  <circle r={22} fill={INK} stroke="#fff" strokeWidth={4} />
  <path d="M-10 2 L0 -9 L10 2 L10 10 L-10 10 Z" fill="#fff" /><rect x={-3} y={3} width={6} height={7} fill={INK} /></g>;
const MapCard: React.FC<{ s: any; dir: string; t: number; maps: any }> = ({ s, dir, t, maps }) => {
  const m = maps[s.map]; if (!m) return null;
  const a = back(clamp((t - s.t - 0.2) / 0.5)), r = clamp((t - s.t - 0.6) / 1.1);
  const [x1, y1] = m.pts.stay, [x2, y2] = m.pts.to; const mx = (x1 + x2) / 2 - (y2 - y1) * 0.18, my = (y1 + y2) / 2 + (x2 - x1) * 0.18;
  const len = Math.hypot(x2 - x1, y2 - y1) * 1.1 + 10;
  const pin = back(clamp((t - s.t - 1.4) / 0.4));
  return <div style={{ position: "absolute", left: 54, top: 250, width: 520, background: "#fff", borderRadius: 26, padding: 10,
    boxShadow: "0 14px 40px rgba(0,0,0,.45)", transformOrigin: "0 0", transform: `scale(${0.6 + 0.4 * a})`, opacity: clamp(a * 1.4) }}>
    <div style={{ position: "relative", width: 500, height: 340, borderRadius: 18, overflow: "hidden" }}>
      <Img src={staticFile(`${dir}/maps/${s.map}.jpg`)} style={{ width: 500, height: 340 }} />
      <svg width={500} height={340} style={{ position: "absolute", inset: 0 }}>
        <defs><mask id={`mk${s.map}`}><path d={`M${x1} ${y1} Q${mx} ${my} ${x2} ${y2}`} stroke="#fff" strokeWidth={14} fill="none" strokeDasharray={len} strokeDashoffset={len * (1 - eio(r))} /></mask></defs>
        <g mask={`url(#mk${s.map})`}>
          <path d={`M${x1} ${y1} Q${mx} ${my} ${x2} ${y2}`} stroke="#fff" strokeWidth={11} fill="none" strokeLinecap="round" />
          <path d={`M${x1} ${y1} Q${mx} ${my} ${x2} ${y2}`} stroke="#c2410c" strokeWidth={6} fill="none" strokeDasharray="12 10" strokeLinecap="round" />
        </g>
        <House x={x1} y={y1} />
        <g transform={`translate(${x2},${y2}) scale(${pin})`}>
          <path d="M0 0 C-14 -20 -20 -28 -20 -38 A20 20 0 1 1 20 -38 C20 -28 14 -20 0 0 Z" fill="#d62828" stroke="#fff" strokeWidth={4} />
          <circle cy={-38} r={7} fill="#fff" /></g>
      </svg>
      {s.pill && <div style={{ position: "absolute", left: clamp(x2 - 10, 6, 330), top: y2 + (y2 > 250 ? -110 : 12), opacity: pin, background: "#9a3412", color: "#fff",
        fontFamily: DEV, fontWeight: 800, fontSize: 26, padding: "4px 14px 6px", borderRadius: 10, whiteSpace: "nowrap", boxShadow: "0 3px 8px rgba(0,0,0,.3)" }}>{s.pill}</div>}
      <div style={{ position: "absolute", left: 8, bottom: 4, fontFamily: LAT, fontWeight: 600, fontSize: 13, color: "#555", background: "rgba(255,255,255,.75)", padding: "1px 6px", borderRadius: 4 }}>
        © OpenStreetMap contributors · EOX</div>
    </div>
    <div style={{ display: "flex", alignItems: "center", gap: 14, padding: "14px 8px 6px" }}>
      <svg width={40} height={30}><rect x={2} y={12} width={36} height={14} rx={3} fill="#9a3412" /><rect x={2} y={4} width={12} height={10} rx={3} fill="#9a3412" /></svg>
      <div style={{ fontFamily: DEV, fontWeight: 800, fontSize: 32, color: INK, whiteSpace: "nowrap" }}>{s.stay}</div>
    </div>
    <div style={{ fontFamily: DEV, fontWeight: 800, fontSize: 24, color: "#9a3412", padding: "0 8px 8px", whiteSpace: "nowrap" }}>{s.stayNote}</div>
  </div>;
};

// ---------- bottom title ----------
const Title: React.FC<{ s: any; t: number }> = ({ s, t }) => {
  const a = eo(clamp((t - s.t - 0.1) / 0.5)), b = eo(clamp((t - s.t - 0.45) / 0.5));
  return <>
    <div style={{ position: "absolute", left: 0, right: 0, bottom: 0, height: 620, background: "linear-gradient(to top, rgba(10,6,2,.88) 0%, rgba(10,6,2,.55) 55%, rgba(10,6,2,0) 100%)" }} />
    <div style={{ position: "absolute", left: 60, right: 50, top: 1500, opacity: a, transform: `translateY(${(1 - a) * 40}px)`, display: "flex", alignItems: "center", flexWrap: "nowrap", gap: 26 }}>
      {s.train && <svg width={70} height={70} viewBox="0 0 70 70"><rect x={12} y={6} width={46} height={46} rx={12} fill="#fff" /><rect x={19} y={14} width={32} height={16} rx={3} fill="#1d3557" />
        <circle cx={24} cy={41} r={4} fill="#1d3557" /><circle cx={46} cy={41} r={4} fill="#1d3557" /><path d="M18 64 L26 52 M52 64 L44 52" stroke="#fff" strokeWidth={5} strokeLinecap="round" /></svg>}
      <div style={{ fontFamily: DEV, fontWeight: 800, fontSize: s.titleSize ?? 92, color: "#fff", lineHeight: 1.3, whiteSpace: "nowrap", textShadow: "0 4px 16px rgba(0,0,0,.5)" }}>{s.title}</div>
      <div style={{ width: 4, height: 72, background: "rgba(255,255,255,.55)", borderRadius: 2 }} />
      <div style={{ fontFamily: LAT, fontWeight: 800, fontSize: s.timeSize ?? 66, color: YEL, whiteSpace: "nowrap", letterSpacing: 1 }}>{s.time}</div>
    </div>
    <div style={{ position: "absolute", left: 62, right: 50, top: 1650, opacity: b, fontFamily: DEV, fontWeight: 800, fontSize: 38, color: "rgba(255,255,255,.92)", whiteSpace: "nowrap" }}>{s.sub}</div>
    {s.fact && <div style={{ position: "absolute", left: 62, top: 1730, opacity: eo(clamp((t - s.t - 0.9) / 0.5)), fontFamily: DEV, fontWeight: 800, fontSize: 30, color: INK,
      background: YEL, padding: "6px 18px 8px", borderRadius: 10, whiteSpace: "nowrap" }}>{s.fact}</div>}
    <div style={{ position: "absolute", right: 46, bottom: 54, fontFamily: DEV, fontWeight: 800, fontSize: 26, color: "rgba(255,255,255,.7)" }}>समय अनुमानित</div>
  </>;
};

// ---------- stylised route map ----------
const C: any = { JP: [75.7878, 26.9196], JU: [73.023, 26.283], JSM: [70.933, 26.9] };
const RAIL = [[75.7878, 26.9196], [75.24, 26.87], [74.72, 27.04], [74.32, 26.89], [73.93, 26.7], [73.45, 26.45], [73.023, 26.283],
  [72.92, 26.72], [72.37, 27.13], [71.92, 26.92], [71.4, 26.95], [70.933, 26.9]];
const NAMES: any = { JP: "जयपुर", JU: "जोधपुर", JSM: "जैसलमेर" };
function camLerp(cs: any[], t: number) {
  let c = cs[0].c.slice(), k = cs[0].k;
  for (let i = 1; i < cs.length; i++) { const q = cs[i]; if (t < q.t) break; const p = eio(clamp((t - q.t) / (q.d ?? 1.6)));
    c = [c[0] + (q.c[0] - c[0]) * p, c[1] + (q.c[1] - c[1]) * p]; k = k + (q.k - k) * p; }
  return { c, k };
}
const RouteMap: React.FC<{ s: any; dir: string; t: number }> = ({ s, dir, t }) => {
  const { c, k } = camLerp(s.cams, t);
  const proj = geoMercator().center(c as any).scale(k).translate([W / 2, s.cy ?? 980]);
  const path = geoPath(proj); const P = (ll: number[]) => proj(ll as any) as number[];
  const feats = (region as any).features;
  // leg geometry
  const [i0, i1] = s.leg ?? [0, 0]; const pts = RAIL.slice(i0, i1 + 1).map(P);
  const seg = pts.slice(1).map((p, i) => Math.hypot(p[0] - pts[i][0], p[1] - pts[i][1])); const tot = seg.reduce((a, b) => a + b, 0) || 1;
  const lp = eio(clamp((t - s.t - (s.legDelay ?? 0.9)) / (s.legDur ?? 3.2)));
  let rem = lp * tot, j = 0; while (j < seg.length && rem > seg[j]) { rem -= seg[j]; j++; }
  const A = pts[Math.min(j, pts.length - 1)], B = pts[Math.min(j + 1, pts.length - 1)]; const f = seg[j] ? rem / seg[j] : 0;
  const head = [A[0] + (B[0] - A[0]) * f, A[1] + (B[1] - A[1]) * f]; const ang = Math.atan2(B[1] - A[1], B[0] - A[0]) * 180 / Math.PI;
  const drawn = [...pts.slice(0, j + 1), head];
  const allPath = "M" + RAIL.map(P).map((p) => p.join(" ")).join(" L");
  const legPath = drawn.length > 1 ? "M" + drawn.map((p) => p.join(" ")).join(" L") : "";
  const cities = s.cities ?? ["JP", "JU", "JSM"];
  return <AbsoluteFill style={{ background: "#efe4cc" }}>
    <svg width={W} height={H} style={{ position: "absolute", inset: 0 }}>
      <defs><pattern id="dots" width={14} height={14} patternUnits="userSpaceOnUse"><circle cx={3} cy={3} r={1.4} fill="#c89a5a" opacity={0.35} /></pattern></defs>
      {feats.map((ft: any, i: number) => { const nm = ft.properties.name; const raj = nm === "Rajasthan";
        return <path key={i} d={path(ft) ?? ""} fill={raj ? "#f3d9a4" : nm === "Pakistan" ? "#e3ddcf" : "#e9dec6"} stroke={raj ? "#a8733a" : "#c9b892"} strokeWidth={raj ? 5 : 2} />; })}
      {feats.filter((f: any) => f.properties.name === "Rajasthan").map((ft: any, i: number) => <path key={"d" + i} d={path(ft) ?? ""} fill="url(#dots)" />)}
      <path d={allPath} fill="none" stroke="#7c6a55" strokeWidth={5} strokeDasharray="4 12" strokeLinecap="round" opacity={0.6} />
      {legPath && <><path d={legPath} fill="none" stroke="#fff" strokeWidth={18} strokeLinecap="round" strokeLinejoin="round" />
        <path d={legPath} fill="none" stroke="#b5179e" strokeWidth={9} strokeLinecap="round" strokeLinejoin="round" /></>}
    </svg>
    {s.labels !== false && <div style={{ position: "absolute", left: P([71.6, 28.2])[0], top: P([71.6, 28.2])[1], transform: "translate(-50%,-50%)", fontFamily: DEV, fontWeight: 800,
      fontSize: 76, color: "rgba(140,90,40,.3)", whiteSpace: "nowrap" }}>राजस्थान</div>}
    {s.labels !== false && <div style={{ position: "absolute", left: P([69.0, 26.2])[0], top: P([69.0, 26.2])[1], transform: "translate(-50%,-50%)", fontFamily: DEV, fontWeight: 800,
      fontSize: 40, color: "rgba(90,80,60,.32)", whiteSpace: "nowrap" }}>पाकिस्तान</div>}
    {cities.map((ck: string, i: number) => { const p = P(C[ck]); const a = back(clamp((t - s.t - (s.cityT?.[i] ?? 0.2 + i * 0.25)) / 0.45));
      return <div key={ck} style={{ position: "absolute", left: p[0], top: p[1], transform: `translate(-50%,-50%) scale(${a})` }}>
        <div style={{ width: 34, height: 34, borderRadius: 17, background: "#fff", border: "8px solid #3d2c1e", boxShadow: "0 4px 10px rgba(0,0,0,.3)" }} />
        <div style={{ position: "absolute", left: "50%", top: ck === "JU" ? 46 : -86, transform: "translateX(-50%)", background: "#3d2c1e", color: "#fff", fontFamily: DEV, fontWeight: 800,
          fontSize: 40, padding: "4px 20px 8px", borderRadius: 14, whiteSpace: "nowrap", boxShadow: "0 4px 12px rgba(0,0,0,.3)" }}>{NAMES[ck]}</div></div>; })}
    {s.leg && lp > 0 && <Img src={staticFile(`${dir}/train.png`)} style={{ position: "absolute", left: head[0], top: head[1], width: 300,
      opacity: 1 - clamp((t - s.t - (s.legDelay ?? 0.9) - (s.legDur ?? 3.2) - 0.2) / 0.4),
      transform: `translate(-18%,-80%) rotate(${ang - 180}deg)`, transformOrigin: "18% 80%", filter: "drop-shadow(0 10px 10px rgba(0,0,0,.35))" }} />}
    <Img src={staticFile("atlas/paper.jpg")} style={{ position: "absolute", width: W, height: H, objectFit: "cover", mixBlendMode: "multiply", opacity: 0.35 }} />
  </AbsoluteFill>;
};

// ---------- intro title card ----------
const Intro: React.FC<{ s: any; t: number }> = ({ s, t }) => {
  const a = back(clamp((t - 0.15) / 0.55)), b = eo(clamp((t - 1.3) / 0.5));
  return <div style={{ position: "absolute", left: 70, right: 70, top: 150, background: CREAM, borderRadius: 30, padding: "34px 44px 30px", transform: `scale(${a})`, transformOrigin: "50% 0",
    boxShadow: "0 18px 40px rgba(60,40,20,.3)", border: "3px solid #d8c49c" }}>
    <div style={{ fontFamily: SERIF, fontSize: 104, color: "#7a2e0e", lineHeight: 1.2, whiteSpace: "nowrap" }}>{s.h1}</div>
    <div style={{ fontFamily: DEV, fontWeight: 800, fontSize: 44, color: INK, marginTop: 6, opacity: b, whiteSpace: "nowrap" }}>{s.h2}</div>
  </div>;
};

// ---------- itinerary end card ----------
const EndCard: React.FC<{ e: any; dir: string; t: number }> = ({ e, dir, t }) => {
  const T = t - e.t; let row = 0;
  const appear = () => { const k = row++; return eo(clamp((T - 0.25 - k * 0.09) / 0.4)); };
  return <AbsoluteFill style={{ background: CREAM, opacity: clamp(T / 0.4) }}>
    <Img src={staticFile("atlas/paper.jpg")} style={{ position: "absolute", width: W, height: H, objectFit: "cover", mixBlendMode: "multiply", opacity: 0.3 }} />
    <div style={{ position: "absolute", left: 64, top: 120, right: 64 }}>
      <div style={{ fontFamily: SERIF, fontSize: 92, color: "#7a2e0e", lineHeight: 1.15 }}>{e.h1}</div>
      <div style={{ fontFamily: DEV, fontWeight: 800, fontSize: 36, color: "#6b5a45", marginTop: 4 }}>{e.h2}</div>
      <div style={{ display: "flex", alignItems: "center", marginTop: 30, gap: 0 }}>
        {e.strip.map((c: string, i: number) => <React.Fragment key={i}>
          {i > 0 && <div style={{ flex: 1, height: 0, borderTop: "5px dashed #b5179e", margin: "0 14px" }} />}
          <div style={{ display: "flex", alignItems: "center", gap: 10 }}><div style={{ width: 22, height: 22, borderRadius: 11, border: "6px solid #3d2c1e", background: "#fff" }} />
            <div style={{ fontFamily: DEV, fontWeight: 800, fontSize: 36, color: INK }}>{c}</div></div></React.Fragment>)}
      </div>
      <div style={{ height: 3, background: "#d8c49c", margin: "28px 0 18px" }} />
      {e.blocks.map((b: any, bi: number) => {
        if (b.train) { const a = appear(); return <div key={bi} style={{ opacity: a, transform: `translateX(${(1 - a) * 40}px)`, display: "flex", alignItems: "center", gap: 18, background: "#e8dcf0",
          borderRadius: 18, padding: "14px 22px", margin: "16px 0 18px" }}>
          <div style={{ fontFamily: LAT, fontWeight: 800, fontSize: 30, color: "#6a1b5d" }}>{b.day}</div>
          <div style={{ fontFamily: DEV, fontWeight: 800, fontSize: 36, color: "#3b0f35", whiteSpace: "nowrap" }}>{b.train}</div></div>; }
        const a = appear();
        return <div key={bi} style={{ marginTop: 8 }}>
          <div style={{ opacity: a, display: "flex", alignItems: "baseline", gap: 16 }}>
            <div style={{ fontFamily: SERIF, fontSize: 68, color: b.color, lineHeight: 1.2 }}>{b.city}</div>
            <div style={{ fontFamily: DEV, fontWeight: 800, fontSize: 28, color: "#6b5a45" }}>{b.stay}</div></div>
          {b.rows.map((r: any, ri: number) => { const q = appear(); return <div key={ri} style={{ opacity: q, transform: `translateX(${(1 - q) * 40}px)`, display: "flex", alignItems: "center", gap: 22, margin: "14px 0" }}>
            <Img src={staticFile(`${dir}/stamp/${r.stamp}.jpg`)} style={{ width: 100, height: 100, objectFit: "cover", borderRadius: 8, border: "4px solid #fff", boxShadow: "0 3px 8px rgba(0,0,0,.25)" }} />
            <div><div style={{ fontFamily: LAT, fontWeight: 800, fontSize: 24, color: b.color, letterSpacing: 2 }}>{r.day}</div>
              <div style={{ fontFamily: DEV, fontWeight: 800, fontSize: 42, color: INK, lineHeight: 1.25, whiteSpace: "nowrap" }}>{r.text}</div></div></div>; })}
        </div>; })}
    </div>
    <div style={{ position: "absolute", left: 64, right: 64, bottom: 70, display: "flex", justifyContent: "space-between", fontFamily: DEV, fontWeight: 800, fontSize: 26, color: "#6b5a45",
      opacity: clamp((T - 1.2) / 0.5) }}><div>{e.foot}</div><div style={{ fontFamily: LAT }}>@indiabybharat</div></div>
    <div style={{ position: "absolute", right: 64, top: 128, fontFamily: DEV, fontWeight: 800, fontSize: 30, color: "#fff", background: "#b5179e", padding: "8px 20px 10px", borderRadius: 14,
      transform: `rotate(4deg) scale(${back(clamp((T - 1.6) / 0.4))})` }}>{e.save}</div>
  </AbsoluteFill>;
};

export const Trip: React.FC<any> = (props) => {
  const spec = props.scenes ? props : props.spec; useFonts();
  const f = useCurrentFrame(); const t = f / FPS; const dir = spec.dir;
  const sc = spec.scenes.map((s: any, i: number) => ({ ...s, end: i + 1 < spec.scenes.length ? spec.scenes[i + 1].t : spec.end.t }));
  let ci = 0; sc.forEach((s: any, i: number) => { if (t >= s.t) ci = i; });
  const show = sc.filter((s: any, i: number) => i === ci || (i === ci - 1 && t < sc[ci].t + 0.45));
  const maps = spec.mapsOut ?? {};
  return <AbsoluteFill style={{ background: "#000" }}>
    {show.map((s: any) => { const o = s === sc[ci] ? clamp((t - s.t) / 0.45) : 1; const z = s === sc[ci] ? 2 : 1;
      return <AbsoluteFill key={s.id} style={{ opacity: s === sc[0] ? 1 : o, zIndex: z }}>
        {s.type === "map" ? <RouteMap s={s} dir={dir} t={t} /> : <Media s={s} dir={dir} t={t} />}
        {s.type !== "map" && <div style={{ position: "absolute", left: 0, right: 0, top: 0, height: 760, background: "linear-gradient(to bottom, rgba(10,6,2,.62), rgba(10,6,2,0))" }} />}
        {s.type === "map" && <div style={{ position: "absolute", left: 0, right: 0, top: 0, height: 400, background: "linear-gradient(to bottom, rgba(40,25,10,.45), rgba(40,25,10,0))" }} />}
        {s.intro ? <Intro s={s} t={t} /> : <Chip s={s} dir={dir} t={t} days={spec.days} />}
        {s.map && <MapCard s={s} dir={dir} t={t} maps={maps} />}
        {s.title && <Title s={s} t={t} />}
        {!s.intro && <div style={{ position: "absolute", right: 46, top: 110, fontFamily: LAT, fontWeight: 600, fontSize: 28, color: "rgba(255,255,255,.85)", textShadow: "0 2px 8px rgba(0,0,0,.5)" }}>@indiabybharat</div>}
      </AbsoluteFill>; })}
    {t >= spec.end.t && <AbsoluteFill style={{ zIndex: 5 }}><EndCard e={spec.end} dir={dir} t={t} /></AbsoluteFill>}
    <Audio src={staticFile(spec.voice)} />
  </AbsoluteFill>;
};
