import React, { useEffect, useRef } from "react";
import { AbsoluteFill, Audio, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { ThreeCanvas } from "@remotion/three";
import { CaptionPill } from "./scenes";

// "Repo TV" — a CRT you channel-surf; every channel is drawn in the look of one repo.
type Ch = { a: number; b: number; kind: string; ch?: string; repo?: string; tag?: string; emoji?: string; title?: string; sub?: string; bg?: string };
export type TVSpec = { tvTitle?: string; tvSub?: string; guideTitle?: string; voice: string; voiceEnd: number; endCard: number; captions: [number, string][]; chans: Ch[] };

const cl = (x: number) => Math.max(0, Math.min(1, x));
const eo = (x: number) => 1 - Math.pow(1 - cl(x), 3);
const bk = (x: number) => { const t = cl(x), c = 1.7; return 1 + (c + 1) * Math.pow(t - 1, 3) + c * Math.pow(t - 1, 2); };
const rnd = (i: number, k: number) => { const v = Math.sin(i * 12.9898 + k * 78.233) * 43758.5453; return v - Math.floor(v); };
const SW = 840, SH = 640; // screen size
const MONO = "'JetBrains Mono'", SANS = "Inter";

// ---------- channels ----------
const Remotion: React.FC<{ lt: number }> = ({ lt }) => {
  const words = ["React", "code", "→", "VIDEO"]; const cols = ["#0B84F3", "#FFFFFF", "#9AA7B8", "#0B84F3"];
  return <AbsoluteFill style={{ background: "#0F1420", alignItems: "center", justifyContent: "center", fontFamily: SANS }}>
    {[0, 1, 2, 3, 4].map((i) => <div key={i} style={{ position: "absolute", width: 120 + i * 140, height: 120 + i * 140, borderRadius: 30 + i * 16, border: "4px solid #0B84F3", opacity: 0.12 + 0.05 * i, transform: `rotate(${lt * (20 + i * 9) + i * 14}deg) scale(${eo(lt * 1.5 - i * 0.12)})` }} />)}
    <div style={{ display: "flex", gap: 22, alignItems: "baseline", flexWrap: "wrap", justifyContent: "center", width: 700 }}>
      {words.map((w, i) => { const p = cl((lt - 0.2 - i * 0.28) / 0.3);
        return <span key={w} style={{ fontSize: i === 3 ? 140 : 84, fontWeight: 800, color: cols[i], opacity: p, transform: `translateY(${(1 - bk(p)) * 80}px) scale(${0.6 + 0.4 * bk(p)})`, display: "inline-block" }}>{w}</span>; })}
    </div>
    <div style={{ position: "absolute", bottom: 70, fontFamily: MONO, fontSize: 30, color: "#7F8BA3", opacity: cl(lt - 1) }}>{"<Composition fps={30} />"}</div>
  </AbsoluteFill>;
};

const Hyper: React.FC<{ lt: number }> = ({ lt }) => {
  const code = ['<div class="scene">', '  <h1 data-start="0">', "    Hello video", "  </h1>", "</div>"]; const m = eo((lt - 1.6) / 0.8);
  return <AbsoluteFill style={{ background: "#F3F1EC", fontFamily: SANS }}>
    <div style={{ position: "absolute", left: 50, top: 50, right: 50, bottom: 50, background: "#fff", borderRadius: 18, boxShadow: "0 10px 30px rgba(0,0,0,0.15)", overflow: "hidden" }}>
      <div style={{ height: 52, background: "#E6E2DA", display: "flex", alignItems: "center", gap: 10, padding: "0 20px" }}>{["#FF5F57", "#FEBC2E", "#28C840"].map((c) => <span key={c} style={{ width: 14, height: 14, borderRadius: 7, background: c }} />)}
        <span style={{ marginLeft: 16, background: "#fff", borderRadius: 8, padding: "4px 16px", fontFamily: MONO, fontSize: 20, color: "#555" }}>index.html</span></div>
      <div style={{ padding: "26px 34px", fontFamily: MONO, fontSize: 30, lineHeight: 1.5, color: "#3B3B3B", opacity: 1 - m }}>
        {code.map((l, i) => <div key={i} style={{ opacity: cl((lt - i * 0.22) / 0.2), whiteSpace: "pre" }}><span style={{ color: l.includes("<") ? "#C2410C" : "#1F2937" }}>{l}</span></div>)}</div>
      <div style={{ position: "absolute", inset: "52px 0 0 0", background: "linear-gradient(135deg,#FF6A3D,#FFB547)", opacity: m, display: "flex", alignItems: "center", justifyContent: "center", flexDirection: "column" }}>
        <div style={{ fontSize: 96, fontWeight: 800, color: "#fff", transform: `scale(${0.7 + 0.3 * bk(m)})` }}>Hello video</div>
        <div style={{ position: "absolute", bottom: 30, left: 40, right: 40, height: 10, borderRadius: 5, background: "rgba(255,255,255,0.4)" }}>
          <div style={{ width: `${cl((lt - 2) / 2) * 100}%`, height: "100%", borderRadius: 5, background: "#fff" }} /></div>
        <div style={{ position: "absolute", bottom: 52, left: 40, fontSize: 30, color: "#fff" }}>▶</div>
      </div></div>
  </AbsoluteFill>;
};

const Manim: React.FC<{ lt: number }> = ({ lt }) => {
  const ax = eo(lt / 0.7), cv = cl((lt - 0.6) / 1.6); const N = 120;
  const pts = Array.from({ length: N + 1 }, (_, i) => { const x = -3.2 + (6.4 * i) / N; return [420 + x * 110, 330 - Math.sin(x * 1.3) * 140]; });
  const shown = pts.slice(0, Math.max(2, Math.floor(cv * N)));
  const last = shown[shown.length - 1];
  return <AbsoluteFill style={{ background: "#000" }}>
    <svg width={SW} height={SH}>
      <line x1={420 - 360 * ax} y1={330} x2={420 + 360 * ax} y2={330} stroke="#fff" strokeWidth={3} />
      <line x1={420} y1={330 + 230 * ax} x2={420} y2={330 - 230 * ax} stroke="#fff" strokeWidth={3} />
      {[-3, -2, -1, 1, 2, 3].map((k) => <line key={k} x1={420 + k * 110} y1={322} x2={420 + k * 110} y2={338} stroke="#fff" strokeWidth={2} opacity={ax} />)}
      <polyline points={shown.map((p) => p.join(",")).join(" ")} fill="none" stroke="#58C4DD" strokeWidth={6} strokeLinecap="round" />
      {cv > 0 && cv < 1 && <circle cx={last[0]} cy={last[1]} r={10} fill="#FFFF00" />}
    </svg>
    <div style={{ position: "absolute", left: 60, top: 40, fontFamily: "Georgia, serif", fontStyle: "italic", fontSize: 58, color: "#fff", opacity: cl((lt - 1.8) / 0.5) }}>y = sin(1.3x)</div>
  </AbsoluteFill>;
};

const Knot: React.FC<{ t: number }> = ({ t }) => <mesh rotation={[t * 0.6, t * 0.9, 0]}>
  <torusKnotGeometry args={[1.1, 0.36, 180, 24]} /><meshStandardMaterial color="#F2994A" roughness={0.35} metalness={0.2} /></mesh>;
const Three: React.FC<{ lt: number; t: number }> = ({ lt, t }) => <AbsoluteFill style={{ background: "radial-gradient(circle at 50% 45%, #2C3E50 0%, #111820 80%)" }}>
  <ThreeCanvas width={SW} height={SH} camera={{ position: [0, 0, 5.2], fov: 45 }}>
    <ambientLight intensity={0.5} /><directionalLight position={[3, 4, 5]} intensity={2.2} /><pointLight position={[-4, -2, 2]} intensity={20} color="#56CCF2" />
    <group scale={bk(lt / 0.6)}><Knot t={t} /></group>
    <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, -1.9, 0]}><circleGeometry args={[2.4, 48]} /><meshStandardMaterial color="#1C2733" /></mesh>
  </ThreeCanvas>
  <div style={{ position: "absolute", left: 40, bottom: 34, fontFamily: MONO, fontSize: 26, color: "#9FB3C8" }}>new THREE.TorusKnotGeometry()</div>
</AbsoluteFill>;

// pixel art: draw at tiny resolution on a canvas, show it scaled up with hard edges
const Pixel: React.FC<{ lt: number }> = ({ lt }) => {
  const ref = useRef<HTMLCanvasElement>(null); const W = 105, H = 80;
  useEffect(() => { const g = ref.current!.getContext("2d")!; g.imageSmoothingEnabled = false;
    g.fillStyle = "#1A1C2C"; g.fillRect(0, 0, W, H);
    for (let i = 0; i < 40; i++) { const x = Math.floor(rnd(i, 1) * W), y = Math.floor((rnd(i, 2) * H + lt * 20 * (1 + rnd(i, 3))) % H); g.fillStyle = i % 5 ? "#566C86" : "#F4F4F4"; g.fillRect(x, y, 1, 1); }
    const rx = 18 + Math.floor(cl(lt / 3) * 60), ry = 40 + Math.round(Math.sin(lt * 6) * 2);
    const ship = ["..##....", ".####...", "######..", "########", "######..", ".####...", "..##...."];
    ship.forEach((row, yy) => [...row].forEach((c, xx) => { if (c === "#") { g.fillStyle = xx > 5 ? "#FFCD75" : "#41A6F6"; g.fillRect(rx + xx, ry + yy - 3, 1, 1); } }));
    for (let k = 1; k < 5; k++) { g.fillStyle = k % 2 ? "#EF7D57" : "#FFCD75"; g.fillRect(rx - k * 2 - (Math.floor(lt * 12) % 2), ry, 2, 1); }
    g.font = "bold 12px monospace"; g.fillStyle = "#A7F070"; g.textBaseline = "top";
    const txt = "PIXEL FX"; g.fillText(txt.slice(0, Math.floor(cl((lt - 0.4) / 1.2) * txt.length)), 22, 10);
    g.fillStyle = "#38B764"; g.fillRect(0, H - 8, W, 8); g.fillStyle = "#257179"; for (let x = 0; x < W; x += 4) g.fillRect(x + (Math.floor(lt * 8) % 4), H - 8, 2, 2);
  });
  return <AbsoluteFill style={{ background: "#1A1C2C" }}><canvas ref={ref} width={W} height={H} style={{ width: SW, height: SH, imageRendering: "pixelated" }} /></AbsoluteFill>;
};

const FF: React.FC<{ lt: number }> = ({ lt }) => {
  const ph = 60 + cl(lt / 3.6) * 680; const cut = lt > 1.4; const gap = eo((lt - 1.4) / 0.4) * 30;
  const cmd = "ffmpeg -i reel.mov -vf subtitles=hi.srt out.mp4"; const n = Math.floor(cl(lt / 1.2) * cmd.length);
  return <AbsoluteFill style={{ background: "#16181D", fontFamily: SANS }}>
    <div style={{ position: "absolute", left: 40, top: 96, right: 40, fontFamily: MONO, fontSize: 25, color: "#7CE3A1" }}>$ {cmd.slice(0, n)}</div>
    {[["VIDEO", "#5B8DEF", 0], ["AUDIO", "#3FB68B", 1], ["CAPTION", "#F2C94C", 2]].map(([lab, col, r]: any) => <div key={lab} style={{ position: "absolute", left: 40, right: 40, top: 150 + r * 130, height: 100 }}>
      <div style={{ position: "absolute", left: 0, top: 30, fontSize: 22, color: "#8A90A0", fontWeight: 600 }}>{lab}</div>
      <div style={{ position: "absolute", left: 130, width: 300, top: 0, height: 100, borderRadius: 12, background: col, opacity: 0.9 }} />
      <div style={{ position: "absolute", left: 430 + (cut ? gap : 0), right: 0, top: 0, height: 100, borderRadius: 12, background: col, opacity: 0.9 }} />
      {r === 2 && ["Cutting", "captions", "MP4"].map((w, i) => <span key={w} style={{ position: "absolute", left: [150, 450, 620][i] + (i ? gap : 0), top: 30, fontSize: 30, fontWeight: 800, color: "#16181D", opacity: cl((lt - 1.8 - i * 0.3) / 0.2) }}>{w}</span>)}
    </div>)}
    {cut && <div style={{ position: "absolute", left: 470, top: 120, fontSize: 60, opacity: 1 - cl((lt - 1.8) / 0.4), transform: `rotate(${-20 + (lt - 1.4) * 80}deg)` }}>✂️</div>}
    <div style={{ position: "absolute", top: 130, bottom: 120, left: ph, width: 4, background: "#FF4D4D" }} />
    <div style={{ position: "absolute", bottom: 44, right: 40, fontSize: 30, fontWeight: 800, color: "#fff", opacity: cl((lt - 3) / 0.4), background: "#FF4D4D", padding: "8px 22px", borderRadius: 10 }}>out.mp4 ✓</div>
  </AbsoluteFill>;
};

const Bonus: React.FC<{ lt: number }> = ({ lt }) => {
  const n = Math.floor(cl((lt - 0.3) / 3) * 180); const cats = ["Remotion", "HyperFrames", "Manim", "3D", "Captions", "Editing"];
  return <AbsoluteFill style={{ background: "#FBF7EE", fontFamily: SANS }}>
    <div style={{ position: "absolute", left: 40, top: 30, fontFamily: MONO, fontSize: 24, color: "#6B6457" }}>zhuyansen/awesome-claude-video-skills</div>
    <div style={{ position: "absolute", left: 40, top: 80, width: 470, display: "flex", flexWrap: "wrap", gap: 6 }}>
      {Array.from({ length: 180 }).map((_, i) => <div key={i} style={{ width: 20, height: 20, borderRadius: 4, background: ["#E76F51", "#2A9D8F", "#264653", "#E9C46A", "#8AB17D", "#6D597A"][i % 6], opacity: i < n ? 1 : 0.08 }} />)}</div>
    <div style={{ position: "absolute", right: 40, top: 110, textAlign: "right" }}>
      <div style={{ fontSize: 30, color: "#6B6457", fontWeight: 600 }}>lagbhag</div>
      <div style={{ fontSize: 150, fontWeight: 800, color: "#264653", lineHeight: 1 }}>{n}</div>
      <div style={{ fontSize: 40, color: "#264653", fontWeight: 800 }}>video repos</div></div>
    <div style={{ position: "absolute", right: 40, bottom: 40, display: "flex", flexWrap: "wrap", gap: 10, width: 330, justifyContent: "flex-end" }}>
      {cats.map((c, i) => <span key={c} style={{ fontSize: 22, padding: "6px 14px", borderRadius: 20, background: "#264653", color: "#fff", opacity: cl((lt - 1.5 - i * 0.15) / 0.2) }}>{c}</span>)}</div>
  </AbsoluteFill>;
};

const Guide: React.FC<{ lt: number; list: Ch[]; title?: string }> = ({ lt, list, title }) => <AbsoluteFill style={{ background: "#1B2A6B", fontFamily: SANS, padding: "34px 46px" }}>
  <div style={{ fontSize: 42, fontWeight: 800, color: "#FFD23F", letterSpacing: 2 }}>{title ?? "TV GUIDE · CLAUDE CODE"}</div>
  {list.map((c, i) => <div key={i} style={{ marginTop: 12, display: "flex", gap: 20, fontSize: 31, color: "#fff", opacity: cl((lt - 0.2 - i * 0.14) / 0.2), background: i % 2 ? "transparent" : "rgba(255,255,255,0.07)", padding: "6px 12px", borderRadius: 8 }}>
    <span style={{ color: "#FFD23F", fontFamily: MONO, width: 70 }}>{c.ch}</span><span style={{ fontFamily: MONO, fontSize: 27 }}>{c.repo}</span></div>)}
  <div style={{ position: "absolute", right: 40, bottom: 34, background: "#FFD23F", color: "#1B2A6B", fontWeight: 800, fontSize: 40, padding: "10px 26px", borderRadius: 14, transform: `rotate(-4deg) scale(${bk(cl((lt - 1.4) / 0.4))})` }}>Save kar lo 🔖</div>
</AbsoluteFill>;

const OnLine: React.FC<{ lt: number; title?: string; sub?: string }> = ({ lt, title, sub }) => { const p = cl(lt / 0.5); const h = p < 0.5 ? 4 : 4 + (SH - 4) * eo((p - 0.5) * 2);
  return <AbsoluteFill style={{ background: "#050505", alignItems: "center", justifyContent: "center" }}>
    <div style={{ width: SW * eo(p * 2), height: h, background: p < 1 ? "#E8F4FF" : "transparent", boxShadow: "0 0 40px #CFE8FF" }} />
    {lt > 0.6 && <div style={{ position: "absolute", fontFamily: SANS, fontWeight: 800, fontSize: 92, color: "#fff", textAlign: "center", opacity: cl((lt - 0.6) / 0.3) }}>{title ?? "REPO TV"}<div style={{ fontSize: 34, fontWeight: 600, color: "#9AA7B8", marginTop: 10 }}>{sub ?? "video banane wale repos"}</div></div>}
  </AbsoluteFill>; };

const Static: React.FC<{ f: number; o: number }> = ({ f, o }) => o <= 0 ? null : <svg width={SW} height={SH} style={{ position: "absolute", inset: 0, opacity: o }}>
  <filter id={`n${f}`}><feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves={2} seed={f} /><feColorMatrix type="saturate" values="0" /></filter>
  <rect width={SW} height={SH} filter={`url(#n${f})`} /></svg>;

const Card: React.FC<{ lt: number; c: Ch }> = ({ lt, c }) => <AbsoluteFill style={{ background: c.bg ?? "linear-gradient(135deg,#1B2A6B,#3B1F6E)", alignItems: "center", justifyContent: "center", fontFamily: SANS, textAlign: "center", padding: 40 }}>
  <div style={{ fontSize: 150, transform: `scale(${bk(lt / 0.5)})` }}>{c.emoji}</div>
  <div style={{ fontSize: 66, fontWeight: 800, color: "#fff", marginTop: 10, lineHeight: 1.1, opacity: cl((lt - 0.3) / 0.3) }}>{c.title}</div>
  <div style={{ fontSize: 36, color: "#FFD23F", marginTop: 18, fontWeight: 600, opacity: cl((lt - 0.7) / 0.3) }}>{c.sub}</div>
</AbsoluteFill>;

// ---------- the TV ----------
export const RepoTV: React.FC<{ spec: TVSpec }> = ({ spec }) => {
  const f = useCurrentFrame(), { fps } = useVideoConfig(), t = f / fps;
  const ci = Math.max(0, spec.chans.findIndex((c) => t >= c.a && t < c.b)); const c = spec.chans[ci >= 0 ? ci : spec.chans.length - 1]; const lt = t - c.a;
  const sinceSwitch = lt, staticO = ci > 0 ? 1 - cl(sinceSwitch / 0.28) : 0;
  const knob = spec.chans.slice(0, ci + 1).reduce((s, _, i) => s + (i ? 1 : 0), 0) * 40 + 40 * eo(lt / 0.25) - 40;
  let cap = "", cs = 0; for (const [st, txt] of spec.captions) if (t >= st) { cap = txt; cs = st; }
  const chList = spec.chans.filter((x) => x.repo);
  const body = c.kind === "on" ? <OnLine lt={lt} title={c.title} sub={c.sub} /> : c.kind === "remotion" ? <Remotion lt={lt} /> : c.kind === "hyper" ? <Hyper lt={lt} /> : c.kind === "manim" ? <Manim lt={lt} />
    : c.kind === "three" ? <Three lt={lt} t={t} /> : c.kind === "pixel" ? <Pixel lt={lt} /> : c.kind === "ffmpeg" ? <FF lt={lt} /> : c.kind === "bonus" ? <Bonus lt={lt} /> : c.kind === "card" ? <Card lt={lt} c={c} /> : <Guide lt={lt} list={chList} title={spec.guideTitle} />;
  const wob = staticO > 0 ? Math.sin(f * 3) * 6 * staticO : 0;
  return <AbsoluteFill style={{ background: "radial-gradient(ellipse at 50% 38%, #4A3424 0%, #1E140D 70%, #120B07 100%)" }}>
    {/* wall + shelf */}
    <div style={{ position: "absolute", left: 0, right: 0, top: 1330, height: 600, background: "linear-gradient(#5B3A22, #2B1A0E)" }} />
    <div style={{ position: "absolute", left: 0, right: 0, top: 1318, height: 18, background: "#7A5132" }} />
    <div style={{ position: "absolute", top: 170, left: 0, right: 0, textAlign: "center", fontFamily: SANS, fontWeight: 800, fontSize: 64, color: "#F5E6C8", letterSpacing: 6 }}>{spec.tvTitle ?? "REPO TV"}</div>
    <div style={{ position: "absolute", top: 255, left: 0, right: 0, textAlign: "center", fontFamily: MONO, fontSize: 30, color: "#C9AD86" }}>{spec.tvSub ?? "Claude Code ke video channels"}</div>
    {/* antenna */}
    <svg width={1080} height={420} style={{ position: "absolute", top: 0 }}><line x1={540} y1={400} x2={380} y2={330} stroke="#999" strokeWidth={6} /><line x1={540} y1={400} x2={700} y2={320} stroke="#999" strokeWidth={6} /></svg>
    {/* cabinet */}
    <div style={{ position: "absolute", left: 60, top: 390, width: 960, height: 930, borderRadius: 60, background: "linear-gradient(160deg,#8C5A33,#5A3519)", boxShadow: "0 40px 80px rgba(0,0,0,0.6), inset 0 4px 0 rgba(255,255,255,0.15)" }}>
      <div style={{ position: "absolute", left: 40, top: 40, width: 880, height: 680, borderRadius: 50, background: "#111", boxShadow: "inset 0 0 30px #000" }} />
      <div style={{ position: "absolute", left: 60, top: 60, width: SW, height: SH, borderRadius: 40, overflow: "hidden", transform: `translateX(${wob}px)` }}>
        {body}
        <Static f={f} o={staticO} />
        {/* scanlines + glass */}
        <div style={{ position: "absolute", inset: 0, background: "repeating-linear-gradient(rgba(0,0,0,0.13) 0 2px, transparent 2px 5px)", pointerEvents: "none" }} />
        <div style={{ position: "absolute", inset: 0, background: "radial-gradient(ellipse at 50% 50%, transparent 60%, rgba(0,0,0,0.55) 100%), linear-gradient(160deg, rgba(255,255,255,0.12), transparent 40%)", pointerEvents: "none" }} />
        {c.ch && <div style={{ position: "absolute", right: 34, top: 24, fontFamily: MONO, fontWeight: 500, fontSize: 46, color: "#7CFF8A", textShadow: "0 0 10px #3F3", opacity: lt < 2.2 ? 1 : 0.0 }}>CH {c.ch}</div>}
        {c.repo && <div style={{ position: "absolute", left: 30, bottom: 26, background: "rgba(0,0,0,0.72)", padding: "10px 20px", borderRadius: 10, fontFamily: MONO, fontSize: 30, color: "#fff", transform: `translateX(${(1 - eo((lt - 0.3) / 0.4)) * -700}px)` }}>{c.repo}</div>}
      </div>
      {/* control panel */}
      <div style={{ position: "absolute", left: 60, right: 60, top: 760, height: 130, display: "flex", alignItems: "center", gap: 40 }}>
        <div style={{ flex: 1, height: 100, borderRadius: 16, background: "repeating-linear-gradient(90deg,#3A2412 0 8px,#24160A 8px 14px)" }} />
        {[knob, 0].map((r, i) => <div key={i} style={{ width: 110, height: 110, borderRadius: 55, background: "radial-gradient(circle at 35% 30%,#E8DCC8,#9C8C74)", boxShadow: "0 6px 12px rgba(0,0,0,0.5)", transform: `rotate(${r}deg)` }}>
          <div style={{ position: "absolute", left: 50, top: 8, width: 10, height: 36, borderRadius: 5, background: "#3A2A1A" }} /></div>)}
        <div style={{ width: 22, height: 22, borderRadius: 11, background: t > 0.3 ? "#FF4D3D" : "#401010", boxShadow: t > 0.3 ? "0 0 14px #F43" : "none" }} />
      </div>
    </div>
    {t < spec.voiceEnd + 0.2 && cap && <CaptionPill text={cap} start={cs} t={t} keyword="" />}
    <Audio src={staticFile(spec.voice)} />
  </AbsoluteFill>;
};
