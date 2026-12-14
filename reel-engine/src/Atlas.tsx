// "Atlas" map-explainer composition (vintage atlas / Vox-style map story), 1080x1920.
// Spec: specs/atlas-<slug>.json  — see docs/ATLAS.md for the element list.
import React, { useMemo } from "react";
import { AbsoluteFill, Audio, Img, staticFile, useCurrentFrame, continueRender, delayRender } from "remotion";
import { geoMercator, geoPath, geoGraticule, geoInterpolate } from "d3-geo";
import land from "./engine/atlas-land.json";
import countries from "./engine/atlas-countries.json";

const W = 1080, H = 1920, FPS = 30;
const INK = "#2a2620", INK2 = "#8f887a", PAPER = "#f1ece0", GOLD = "#d6a21e", GOLD2 = "#9c7410";
const SERIF = "Lora, serif", TYPE = "SpecialElite, TiroHi, monospace", HAND = "Marker, KalamHi, sans-serif", HI = "TiroHi, serif";

let fontsReady = false;
const loadFonts = () => {
  if (fontsReady || typeof document === "undefined") return;
  fontsReady = true;
  const h = delayRender("atlas-fonts");
  const fs = [
    new FontFace("Lora", `url(${staticFile("atlas/Lora.ttf")})`),
    new FontFace("SpecialElite", `url(${staticFile("atlas/SpecialElite-Regular.ttf")})`),
    new FontFace("Marker", `url(${staticFile("atlas/PermanentMarker-Regular.ttf")})`),
    new FontFace("KalamHi", `url(${staticFile("atlas/Kalam-Bold.ttf")})`),
    new FontFace("TiroHi", `url(${staticFile("atlas/TiroDevanagariHindi-Regular.ttf")})`),
    new FontFace("NotoDev", `url(${staticFile("noto-serif-devanagari-devanagari-800-normal.woff2")})`, { weight: "800" }),
    new FontFace("Inter", `url(${staticFile("inter-latin-800-normal.woff2")})`, { weight: "800" }),
  ];
  Promise.all(fs.map((f) => f.load().then((ff) => (document as any).fonts.add(ff)))).then(() => continueRender(h)).catch(() => continueRender(h));
};

const clamp = (x: number, a = 0, b = 1) => Math.max(a, Math.min(b, x));
const eio = (x: number) => (x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2);
const eo = (x: number) => 1 - Math.pow(1 - x, 3);
const back = (x: number) => { const c = 1.9; return 1 + (c + 1) * Math.pow(x - 1, 3) + c * Math.pow(x - 1, 2); };
const rnd = (s: number) => { const x = Math.sin(s * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };
const segs = (s: string) => { let a: string[]; try { a = Array.from(new (Intl as any).Segmenter("hi", { granularity: "grapheme" }).segment(s), (x: any) => x.segment); } catch { a = Array.from(s); }
  const o: string[] = []; for (const g of a) { if (o.length && o[o.length - 1].endsWith("\u094D")) o[o.length - 1] += g; else o.push(g); } return o; };
const vis = (t: number, e: any) => t >= e.t && (e.out === undefined || t < e.out + 0.35);
const fadeOut = (t: number, e: any) => (e.out === undefined ? 1 : 1 - clamp((t - e.out) / 0.35));

type Cam = { t: number; c: [number, number]; z: number; d?: number };
function camAt(cams: Cam[], t: number) {
  let c = cams[0].c, z = cams[0].z;
  for (let i = 1; i < cams.length; i++) {
    const k = cams[i]; if (t < k.t) break;
    const p = eio(clamp((t - k.t) / (k.d ?? 1.4)));
    const ip = geoInterpolate(c, k.c)(p) as [number, number];
    z = Math.exp(Math.log(z) + (Math.log(k.z) - Math.log(z)) * p); c = ip;
  }
  return { c, z };
}

const Ransom: React.FC<{ t: number; e: any }> = ({ t, e }) => {
  const g = segs(e.text); const size = e.size ?? 120; const st = e.stagger ?? 0.09;
  const fonts = ["Inter", SERIF, "SpecialElite", "Marker", "NotoDev"];
  return <div style={{ position: "absolute", left: e.xy[0], top: e.xy[1], transform: "translate(-50%,-50%)", display: "flex", flexWrap: "wrap", justifyContent: "center", width: e.w ?? 1000, opacity: fadeOut(t, e), rowGap: 10 }}>
    {g.map((ch, i) => {
      const lt = t - e.t - i * st; if (lt < 0) return <span key={i} style={{ width: ch === " " ? size * 0.35 : size * 0.75 }} />;
      if (ch === " ") return <span key={i} style={{ width: size * 0.35 }} />;
      const r = rnd(i + (e.seed ?? 1) * 17), r2 = rnd(i * 3.1 + 5), p = back(clamp(lt / 0.22));
      const bg = r < 0.4 ? "#141414" : r < 0.72 ? "#f6f1e4" : GOLD; const fg = bg === "#141414" ? (r2 < 0.5 ? "#fff" : GOLD) : "#141414";
      const dev = /[ऀ-ॿ]/.test(ch);
      return <span key={i} style={{ display: "inline-block", margin: "0 4px", padding: dev ? "22px 14px 14px" : "4px 12px", background: bg, color: fg,
        fontFamily: dev ? (r2 < 0.5 ? "NotoDev" : "KalamHi") : fonts[Math.floor(r2 * 4)], fontWeight: 800, fontSize: size * (0.82 + 0.3 * r2), lineHeight: 1.15,
        transform: `rotate(${(r - 0.5) * 14}deg) translateY(${(r2 - 0.5) * 18}px) scale(${p})`, boxShadow: "3px 5px 0 rgba(0,0,0,.28)",
        clipPath: `polygon(${2 + r * 4}% 0, 100% ${r2 * 6}%, ${97 - r2 * 4}% 100%, 0 ${95 - r * 5}%)` }}>{ch}</span>;
    })}
  </div>;
};

const Card: React.FC<{ t: number; cards: any[] }> = ({ t, cards }) => {
  let i = -1; cards.forEach((c, k) => { if (t >= c.t) i = k; });
  if (i < 0) return null;
  const c = cards[i], lt = t - c.t, g = segs(c.text), n = Math.floor(clamp(lt / (c.type ?? 0.035 * g.length + 0.2)) * g.length);
  return <div style={{ position: "absolute", left: 56, top: 190, width: 700 }}>
    <div style={{ position: "relative", padding: "64px 44px 40px", backgroundImage: `url(${staticFile("atlas/card.jpg")})`, backgroundSize: "cover", boxShadow: "0 10px 24px rgba(0,0,0,.22)",
      clipPath: "polygon(0 2%, 8% 0, 22% 1.5%, 40% 0, 63% 1.2%, 85% 0, 100% 1.8%, 99% 30%, 100% 62%, 99% 98%, 80% 100%, 55% 98.5%, 30% 100%, 10% 98.8%, 0 100%, 1% 60%)" }}>
      <div style={{ position: "absolute", left: 30, top: 20, background: GOLD, padding: "2px 12px", fontFamily: TYPE, fontSize: 26, color: "#1b1406" }}>FIG. {String(i + 1).padStart(2, "0")}</div>
      <div style={{ fontFamily: HI, fontSize: 64, lineHeight: 1.32, color: "#1d1a15", minHeight: 84, whiteSpace: "pre-wrap" }}>{g.slice(0, n).join("")}<span style={{ opacity: n < g.length && Math.floor(lt * 6) % 2 ? 1 : 0 }}>|</span></div>
    </div>
  </div>;
};

export const Atlas: React.FC<{ spec: any }> = (props: any) => {
  loadFonts();
  const spec = props.cams ? props : props.spec; const f = useCurrentFrame(); const t = f / FPS;
  const { c, z } = camAt(spec.cams, t);
  const proj = useMemo(() => geoMercator(), []);
  proj.scale(z).center(c).translate([W / 2, spec.camY ?? H / 2]).clipExtent([[-80, -80], [W + 80, H + 80]]);
  const path = geoPath(proj);
  const P = (ll: [number, number]) => proj(ll) as [number, number];
  const landD = path(land as any) ?? "";
  const step = z > 9000 ? 1 : z > 2500 ? 5 : z > 900 ? 10 : 20;
  const grat = path(geoGraticule().step([step, step])() as any) ?? "";
  const borders = path(countries as any) ?? "";
  const rings = [64, 48, 34, 22, 12];
  const els = spec.els ?? [];
  const countryGeo = (name: string) => (countries as any).features.find((ft: any) => ft.properties.name === name);

  return <AbsoluteFill style={{ background: PAPER, overflow: "hidden" }}>
    {spec.voice && <Audio src={staticFile(spec.voice)} />}
    <svg width={W} height={H} style={{ position: "absolute", inset: 0 }}>
      <defs>
        <pattern id="sea" width="10" height="11" patternUnits="userSpaceOnUse"><line x1="0" y1="5" x2="10" y2="5" stroke="#bdb39c" strokeWidth="1.3" /></pattern>
        <pattern id="hatch" width="9" height="9" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><line x1="0" y1="0" x2="0" y2="9" stroke="#a79f8c" strokeWidth="1" /><line x1="0" y1="0" x2="9" y2="0" stroke="#a79f8c" strokeWidth="1" /></pattern>
        <pattern id="gold" width="7" height="7" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><rect width="7" height="7" fill={GOLD} /><line x1="0" y1="0" x2="0" y2="7" stroke={GOLD2} strokeWidth="1.6" /></pattern>
      </defs>
      <rect width={W} height={H} fill="url(#sea)" />
      {rings.map((w, i) => <g key={i}><path d={landD} fill="none" stroke={INK2} strokeWidth={w} strokeLinejoin="round" opacity={0.55} /><path d={landD} fill="none" stroke={PAPER} strokeWidth={w - 2.6} strokeLinejoin="round" /></g>)}
      <path d={landD} fill={PAPER} />
      <path d={landD} fill="url(#hatch)" opacity={0.55} />
      <path d={grat} fill="none" stroke="#6d665a" strokeWidth={1.4} strokeDasharray="10 8" opacity={0.6} />
      <path d={borders} fill="none" stroke="#4a443a" strokeWidth={1.6} strokeDasharray="7 6" opacity={0.7} />
      {els.filter((e: any) => e.k === "fill" && vis(t, e)).map((e: any, i: number) => {
        const geo = e.country ? countryGeo(e.country) : { type: "Feature", geometry: { type: "Polygon", coordinates: [e.poly] } };
        const d = path(geo) ?? ""; const b = path.bounds(geo); const p = eio(clamp((t - e.t) / (e.d ?? 0.8)));
        const id = `clip${i}`;
        return <g key={i} opacity={fadeOut(t, e)}><clipPath id={id}><rect x={b[0][0] - 4} y={b[0][1] - 4} width={(b[1][0] - b[0][0] + 8) * p} height={b[1][1] - b[0][1] + 8} /></clipPath>
          <path d={d} fill="url(#gold)" clipPath={`url(#${id})`} /><path d={d} fill="none" stroke={INK} strokeWidth={2.2} clipPath={`url(#${id})`} /></g>;
      })}
      <path d={landD} fill="none" stroke={INK} strokeWidth={2.8} strokeLinejoin="round" />
      {els.filter((e: any) => e.k === "outline" && vis(t, e)).map((e: any, i: number) => <path key={i} d={path(countryGeo(e.country)) ?? ""} fill="none" stroke={INK} strokeWidth={e.w ?? 4} strokeLinejoin="round" opacity={clamp((t - e.t) / 0.5) * fadeOut(t, e)} />)}
      {els.filter((e: any) => e.k === "label" && vis(t, e)).map((e: any, i: number) => {
        const [x, y] = P(e.at); const o = clamp((t - e.t) / 0.5) * fadeOut(t, e);
        return <g key={i} opacity={o}>{e.dot && <circle cx={x} cy={y} r={9} fill={INK} />}
          <text x={x + (e.dx ?? 0)} y={y + (e.dy ?? 0)} textAnchor="middle" fontFamily={SERIF} fontSize={e.size ?? 44} letterSpacing={(e.size ?? 44) * 0.32} fill={INK} fontStyle={e.italic ? "italic" : "normal"} opacity={0.85}>{e.text}</text></g>;
      })}
      {els.filter((e: any) => e.k === "route" && vis(t, e)).map((e: any, i: number) => {
        const pts = e.pts.map(P); const d = "M" + pts.map((p: number[]) => p.join(",")).join(" L");
        const p = eio(clamp((t - e.t) / (e.d ?? 1.2))); const id = `rm${i}`; const last = pts[pts.length - 1], prev = pts[pts.length - 2];
        const ang = Math.atan2(last[1] - prev[1], last[0] - prev[0]) * 180 / Math.PI;
        return <g key={i} opacity={fadeOut(t, e)}><mask id={id}><path d={d} pathLength={1} stroke="#fff" strokeWidth={20} fill="none" strokeDasharray={`${p} 1`} /></mask>
          <path d={d} fill="none" stroke={INK} strokeWidth={5} strokeDasharray="18 12" strokeLinecap="round" mask={`url(#${id})`} />
          {p > 0.98 && e.arrow !== false && <path d="M0,0 L-30,-15 L-22,0 L-30,15 Z" fill={INK} transform={`translate(${last[0]},${last[1]}) rotate(${ang})`} />}</g>;
      })}
      {els.filter((e: any) => e.k === "circle" && vis(t, e)).map((e: any, i: number) => {
        const [x, y] = e.at ? P(e.at) : e.xy; const r = e.r ?? 70; const p = eo(clamp((t - e.t) / 0.6));
        const d = `M${x + r},${y} C${x + r},${y + r * 0.62} ${x - r * 1.05},${y + r * 0.7} ${x - r},${y} S${x + r * 0.9},${y - r * 0.8} ${x + r * 1.1},${y + r * 0.15}`;
        return <path key={i} d={d} pathLength={1} fill="none" stroke={INK} strokeWidth={5} strokeLinecap="round" strokeDasharray={`${p} 1`} opacity={fadeOut(t, e)} />;
      })}
    </svg>
    {els.filter((e: any) => e.k === "icon" && vis(t, e)).map((e: any, i: number) => {
      const [x, y] = e.at ? P(e.at) : e.xy; const lt = t - e.t; const p = back(clamp(lt / 0.35)); const s = e.size ?? 300;
      let mx = 0, my = 0; if (e.move) { const q = eio(clamp((t - e.move.t) / e.move.d)); const pts = e.move.pts.map(P); const k = q * (pts.length - 1), j = Math.min(pts.length - 2, Math.floor(k)), fr = k - j; mx = pts[j][0] + (pts[j + 1][0] - pts[j][0]) * fr - x; my = pts[j][1] + (pts[j + 1][1] - pts[j][1]) * fr - y; }
      return <Img key={i} src={staticFile(e.src)} style={{ position: "absolute", left: x + mx - s / 2, top: y + my - s / 2 + Math.sin(lt * 2.2) * 6, width: s, height: s, objectFit: "contain",
        transform: `scale(${p}) rotate(${(e.rot ?? 0) + Math.sin(lt * 1.7) * 1.5}deg)`, opacity: fadeOut(t, e), filter: "drop-shadow(4px 8px 6px rgba(0,0,0,.3))" }} />;
    })}
    {els.filter((e: any) => e.k === "tape" && vis(t, e)).map((e: any, i: number) => {
      const [x, y] = e.at ? P(e.at) : e.xy; const p = eo(clamp((t - e.t) / 0.3));
      return <div key={i} style={{ position: "absolute", left: x + (e.dx ?? 0), top: y + (e.dy ?? 0), transform: `translate(-50%,-50%) rotate(${e.rot ?? -2}deg) scaleX(${p})`, background: GOLD, padding: "4px 18px 2px",
        fontFamily: TYPE, fontSize: e.size ?? 38, color: "#1b1406", whiteSpace: "nowrap", opacity: fadeOut(t, e), boxShadow: "2px 3px 0 rgba(0,0,0,.18)" }}>{e.text}</div>;
    })}
    {els.filter((e: any) => e.k === "scribble" && vis(t, e)).map((e: any, i: number) => {
      const p = clamp((t - e.t) / (e.d ?? 0.5));
      return <div key={i} style={{ position: "absolute", left: e.xy[0], top: e.xy[1], transform: `translate(-50%,-50%) rotate(${e.rot ?? -6}deg)`, fontFamily: HAND, fontSize: e.size ?? 80, color: e.color ?? "#1a1712",
        clipPath: `inset(0 ${100 - p * 100}% 0 0)`, opacity: fadeOut(t, e), whiteSpace: "nowrap" }}>{e.text}</div>;
    })}
    {els.filter((e: any) => e.k === "counter" && vis(t, e)).map((e: any, i: number) => {
      const v = Math.round(e.from + (e.to - e.from) * eio(clamp((t - e.t) / (e.d ?? 1.5))));
      return <Ransom key={i} t={t} e={{ ...e, t: e.t - 5, text: (e.pre ?? "") + v.toLocaleString("en-IN") + (e.post ?? ""), stagger: 0 }} />;
    })}
    {els.filter((e: any) => e.k === "ransom" && vis(t, e)).map((e: any, i: number) => <Ransom key={i} t={t} e={e} />)}
    <Img src={staticFile("atlas/paper.jpg")} style={{ position: "absolute", inset: 0, width: W, height: H, mixBlendMode: "multiply", opacity: 0.6 }} />
    <Card t={t} cards={spec.cards ?? []} />
    {spec.handle !== false && <div style={{ position: "absolute", right: 46, top: 120, fontFamily: TYPE, fontSize: 30, color: "#3a342a", opacity: 0.75 }}>@INDIABYBHARAT</div>}
  </AbsoluteFill>;
};
