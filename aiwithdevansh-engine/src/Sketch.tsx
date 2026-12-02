import React, { useMemo } from "react";
import { AbsoluteFill, useCurrentFrame, useVideoConfig, interpolate, Easing } from "remotion";
import { ThreeCanvas } from "@remotion/three";
import { useThree } from "@react-three/fiber";
import * as THREE from "three";

export const INK = "#2A2E9E", RED = "#D2332F", PAPER = "#F6F0E1";
const cl = (x: number) => Math.max(0, Math.min(1, x));
const eio = (x: number) => { const t = cl(x); return t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2; };

// ---------- paper texture: lines, margin, faint maths, stamp title, sticky note ----------
const MATHS = ["x₁ = 1,  x₂ = ½", "f(x) = x² − 4x + 4", "Σ k = n(n+1)/2", "∫ g(x) dx = ½", "a² + b² = c²", "y = mx + c", "sin²θ + cos²θ = 1", "V = ⁴⁄₃πr³", "E = mc²", "3x + 2y = 12"];
export function usePaper(title: string, sub: string, url: string, seed = 1) {
  return useMemo(() => {
    const W = 1400, H = 1900, c = document.createElement("canvas"); c.width = W; c.height = H; const g = c.getContext("2d")!;
    g.fillStyle = PAPER; g.fillRect(0, 0, W, H);
    for (let i = 0; i < 2600; i++) { g.fillStyle = `rgba(120,100,60,${Math.random() * 0.05})`; g.fillRect(Math.random() * W, Math.random() * H, 2, 2); }
    g.strokeStyle = "rgba(90,130,200,0.35)"; g.lineWidth = 2; for (let y = 120; y < H; y += 56) { g.beginPath(); g.moveTo(0, y); g.lineTo(W, y); g.stroke(); }
    g.strokeStyle = "rgba(210,60,60,0.55)"; g.lineWidth = 3; g.beginPath(); g.moveTo(150, 0); g.lineTo(150, H); g.stroke();
    g.fillStyle = "rgba(42,46,158,0.22)"; g.font = "700 46px Caveat";
    for (let i = 0; i < 16; i++) { const m = MATHS[(i * 7 + seed) % MATHS.length]; g.save(); g.translate(180 + ((i * 397 + seed * 131) % 900), 200 + i * 108); g.rotate(-0.04 + ((i % 3) - 1) * 0.02); g.fillText(m, 0, 0); g.restore(); }
    // stamp title (outlined, lavender fill)
    g.save(); g.translate(W / 2, 1300); g.rotate(-0.06); g.textAlign = "center";
    const fs = Math.min(170, 1350 / Math.max(6, title.length)); g.font = `400 ${fs}px Bungee`;
    g.lineJoin = "round"; g.lineWidth = 16; g.strokeStyle = INK; g.strokeText(title, 0, 0); g.fillStyle = "#B9B6F0"; g.fillText(title, 0, 0);
    g.lineWidth = 3; g.strokeStyle = "rgba(255,255,255,0.6)"; g.strokeText(title, -3, -3); g.restore();
    // handwritten subtitle
    g.save(); g.translate(W / 2 + 60, 1420); g.rotate(-0.06); g.textAlign = "center"; g.fillStyle = INK; g.font = "700 76px Caveat"; g.fillText(sub, 0, 0); g.restore();
    // yellow sticky with url
    g.save(); g.translate(230, 1560); g.rotate(-0.05); g.fillStyle = "#F7D84A"; g.shadowColor = "rgba(0,0,0,0.25)"; g.shadowBlur = 14; g.shadowOffsetY = 6;
    g.font = "500 40px 'JetBrains Mono'"; const tw = g.measureText(url).width; g.fillRect(-24, -54, tw + 48, 78); g.shadowBlur = 0; g.fillStyle = "#3A2F05"; g.fillText(url, 0, 0); g.restore();
    const tex = new THREE.CanvasTexture(c); tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 8; return tex;
  }, [title, sub, url, seed]);
}

// ---------- wire helpers ----------
export const Wire: React.FC<{ pts: [number, number, number][]; r?: number; color?: string; closed?: boolean; smooth?: boolean }> = ({ pts, r = 0.032, color = INK, closed = false, smooth = false }) => {
  const geo = useMemo(() => {
    const wob = (p: number[], i: number) => p.map((x, k) => x + Math.sin(i * 12.9898 + k * 78.233 + x * 3) * 0.018);
    const v = pts.map((p, i) => new THREE.Vector3(...(wob(p, i) as [number, number, number])));
    const curve = smooth ? new THREE.CatmullRomCurve3(v, closed, "catmullrom", 0.5) : (() => { const cp = new THREE.CurvePath<THREE.Vector3>(); const vv = closed ? [...v, v[0]] : v; for (let i = 0; i < vv.length - 1; i++) cp.add(new THREE.LineCurve3(vv[i], vv[i + 1])); return cp; })();
    return new THREE.TubeGeometry(curve as any, smooth ? 120 : Math.max(8, pts.length * 12), r, 10, false);
  }, [JSON.stringify(pts), r, closed, smooth]);
  return <mesh geometry={geo} castShadow><meshStandardMaterial color={color} metalness={0.35} roughness={0.35} /></mesh>;
};
export const ring = (rad: number, y: number, n = 24): [number, number, number][] => Array.from({ length: n }, (_, i) => [Math.cos((i / n) * Math.PI * 2) * rad, y, Math.sin((i / n) * Math.PI * 2) * rad]);

export const WireRocket: React.FC<{ t: number }> = ({ t }) => {
  const prof: [number, number][] = [[0, 2.4], [0.35, 1.9], [0.55, 1.2], [0.6, 0.2], [0.5, -0.5]];
  return <group rotation={[0, t * 0.6, 0]}>
    {[1.9, 1.2, 0.2, -0.5].map((y, i) => <Wire key={i} pts={ring(prof[i + 1][0], y)} closed smooth />)}
    {[0, 1, 2, 3, 4, 5].map((k) => { const a = (k / 6) * Math.PI * 2; return <Wire key={k} smooth pts={prof.map(([r, y]) => [Math.cos(a) * r, y, Math.sin(a) * r] as [number, number, number])} />; })}
    <Wire pts={ring(0.2, 1.0, 20).map(([x, y, z]) => [x, y + z * 0, 0.6] as [number, number, number])} closed smooth color={RED} />
    {[0, 1, 2].map((k) => { const a = (k / 3) * Math.PI * 2; const c = Math.cos(a), s = Math.sin(a); return <Wire key={k} pts={[[c * 0.5, -0.2, s * 0.5], [c * 1.0, -0.9, s * 1.0], [c * 0.55, -0.6, s * 0.55]]} />; })}
    <Wire smooth color={RED} r={0.035} pts={[[0, -0.55, 0], [0.12, -0.9, 0.05], [0, -1.25, 0], [-0.12, -0.9, -0.05], [0, -0.55, 0]]} />
  </group>;
};

// ---------- scene: page on a desk, warm light, wire object ----------
const CamRig: React.FC<{ pos: [number, number, number]; look: [number, number, number] }> = ({ pos, look }) => {
  const { camera } = useThree(); camera.position.set(...pos); camera.lookAt(...look); camera.updateProjectionMatrix(); return null;
};
export const PageScene: React.FC<{ lt: number; title: string; sub: string; url: string; seed?: number; children: React.ReactNode }> = ({ lt, title, sub, url, seed, children }) => {
  const { width, height } = useVideoConfig(); const tex = usePaper(title, sub, url, seed);
  const cam = interpolate(lt, [0, 2.2], [0, 1], { easing: Easing.inOut(Easing.cubic), extrapolateRight: "clamp" });
  return <ThreeCanvas width={width} height={height} shadows camera={{ fov: 38 }} style={{ position: "absolute", inset: 0 }}>
    <CamRig pos={[0.9 - cam * 1.1, 12.8 - cam * 0.8, 9.6 - cam * 0.6]} look={[-0.1, 0.2, 0.7]} />
    <color attach="background" args={["#2A1A0E"]} />
    <ambientLight intensity={0.55} color="#FFE6C2" />
    <directionalLight position={[-6, 9, 4]} intensity={2.4} color="#FFD9A0" castShadow shadow-mapSize-width={1536} shadow-mapSize-height={1536} shadow-camera-left={-6} shadow-camera-right={6} shadow-camera-top={6} shadow-camera-bottom={-6} shadow-radius={6} />
    <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, -0.01, 0]} receiveShadow><planeGeometry args={[40, 40]} /><meshStandardMaterial color="#4A2C14" roughness={0.85} /></mesh>
    <mesh rotation={[-Math.PI / 2, 0, -0.08]} position={[0, 0, 0.6]} receiveShadow><planeGeometry args={[7, 9.5]} /><meshStandardMaterial map={tex} roughness={0.9} /></mesh>
    <group position={[0.2, 1.3, -0.9]} scale={0.8}>{children}</group>
  </ThreeCanvas>;
};

export const Beams: React.FC<{ t: number }> = ({ t }) => <AbsoluteFill style={{ pointerEvents: "none", mixBlendMode: "soft-light",
  background: `repeating-linear-gradient(${118 + Math.sin(t * 0.3) * 2}deg, rgba(255,230,180,0) 0px, rgba(255,230,180,0) 140px, rgba(255,225,170,0.55) 190px, rgba(255,230,180,0) 260px)` }} />;

export const SketchTest: React.FC = () => {
  const f = useCurrentFrame(), { fps } = useVideoConfig(), t = f / fps;
  return <AbsoluteFill>
    <PageScene lt={t} title="REMOTION" sub="React code into real MP4s" url="remotion-dev/remotion"><WireRocket t={t} /></PageScene>
    <Beams t={t} />
    <AbsoluteFill style={{ background: "radial-gradient(circle at 50% 45%, transparent 55%, rgba(0,0,0,0.55) 100%)" }} />
  </AbsoluteFill>;
};
