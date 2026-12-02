import React, { useMemo } from "react";
import { ThreeCanvas } from "@remotion/three";
import { useVideoConfig } from "remotion";
import * as THREE from "three";

const cl = (x: number) => Math.max(0, Math.min(1, x));
const eo = (x: number) => 1 - Math.pow(1 - cl(x), 3);
const r = (lt: number, a: number, b: number) => eo((lt - a) / (b - a));
const rnd = (i: number, k: number) => { const v = Math.sin(i * 12.9898 + k * 78.233) * 43758.5453; return v - Math.floor(v); };

const Core: React.FC<{ t: number; s?: number; color?: string }> = ({ t, s = 1, color = "#0E7490" }) => (
  <group rotation={[t * 0.4, t * 0.7, 0]} scale={s}>
    <mesh><icosahedronGeometry args={[1.25, 1]} />
      <meshPhysicalMaterial color={color} emissive="#22D3EE" emissiveIntensity={0.35} metalness={0.9} roughness={0.18} clearcoat={1} flatShading /></mesh>
    <mesh scale={1.5}><icosahedronGeometry args={[1.25, 1]} /><meshBasicMaterial color="#FF3D8B" wireframe transparent opacity={0.35} /></mesh>
  </group>
);
const Ring: React.FC<{ rad: number; tilt: number; t: number; color: string; speed: number }> = ({ rad, tilt, t, color, speed }) => (
  <group rotation={[tilt, 0, t * speed]}>
    <mesh><torusGeometry args={[rad, 0.018, 12, 200]} /><meshBasicMaterial color={color} /></mesh>
    <mesh position={[rad, 0, 0]}><sphereGeometry args={[0.09, 20, 20]} /><meshBasicMaterial color={color} /></mesh>
  </group>
);
const Stars: React.FC<{ t: number }> = ({ t }) => {
  const g = useMemo(() => { const n = 500, p = new Float32Array(n * 3);
    for (let i = 0; i < n; i++) { p[i * 3] = (rnd(i, 1) - 0.5) * 18; p[i * 3 + 1] = (rnd(i, 2) - 0.5) * 30; p[i * 3 + 2] = (rnd(i, 3) - 0.5) * 8 - 2; }
    const geo = new THREE.BufferGeometry(); geo.setAttribute("position", new THREE.BufferAttribute(p, 3)); return geo; }, []);
  return <points geometry={g} rotation={[0, t * 0.04, 0]}><pointsMaterial color="#FFD23F" size={0.035} transparent opacity={0.7} /></points>;
};
const Lights = () => (<><ambientLight intensity={0.35} /><pointLight position={[4, 5, 6]} intensity={140} /><pointLight position={[-4, -2, 3]} intensity={40} color="#FF3D8B" /><pointLight position={[0, -5, 2]} intensity={50} color="#22D3EE" /></>);

const Box: React.FC<{ x: number; h: number; color: string; t: number }> = ({ x, h, color, t }) => (
  <mesh position={[x, -2.6 + h / 2, 0]} rotation={[0.25, t * 0.25 + 0.5, 0]}>
    <boxGeometry args={[1.1, Math.max(0.01, h), 1.1]} />
    <meshPhysicalMaterial color={color} emissive={color} emissiveIntensity={0.25} metalness={0.6} roughness={0.25} clearcoat={1} /></mesh>
);
const Card3: React.FC<{ i: number; n: number; lt: number; t: number; color: string }> = ({ i, n, lt, t, color }) => {
  const a = (i / n) * Math.PI * 2 + t * 0.8; const pull = r(lt, 3.2 + i * 0.4, 4.6 + i * 0.4); const rad = 3.6 * (1 - pull) + 0.2;
  return <mesh position={[Math.cos(a) * rad, Math.sin(a) * rad * 0.55, Math.sin(a) * 1.2]} rotation={[0.2, a, 0.1]} scale={1 - pull * 0.85}>
    <boxGeometry args={[1.3, 1.7, 0.06]} /><meshPhysicalMaterial color={color} emissive={color} emissiveIntensity={0.3} metalness={0.3} roughness={0.3} /></mesh>;
};

export const Neon3D: React.FC<{ scene: string; lt: number; t: number }> = ({ scene, lt, t }) => {
  const { width, height } = useVideoConfig();
  let inner: React.ReactNode = null;
  if (scene === "core") {
    const p = r(lt, 0, 0.9);
    inner = <group scale={0.2 + 0.8 * p} position={[0, 0.2, 0]} rotation={[0, (1 - p) * 3, 0]}>
      <Core t={t} /><Ring rad={2.3} tilt={1.2} t={t} color="#22D3EE" speed={0.9} /><Ring rad={2.8} tilt={-1.0} t={t} color="#A3E635" speed={-0.6} /><Ring rad={3.0} tilt={1.45} t={t} color="#FFD23F" speed={0.45} /></group>;
  } else if (scene === "merge") {
    const m = r(lt, 1.4, 3.0);
    inner = <>
      <group position={[-2.2 * (1 - m), 0.3, 0]} scale={1 - m * 0.4}><mesh rotation={[t * 0.3, t * 0.5, 0]}><torusKnotGeometry args={[0.85, 0.28, 160, 24]} />
        <meshPhysicalMaterial color="#FF3D8B" emissive="#FF3D8B" emissiveIntensity={0.3} metalness={0.7} roughness={0.2} /></mesh></group>
      <group position={[2.2 * (1 - m), 0.3, 0]} rotation={[0, 0, -0.6]}>{[0, 1, 2, 3, 4].map((k) =>
        <mesh key={k} position={[0, ((t * 6 + k * 0.7) % 3.5) - 1.75, 0]}><boxGeometry args={[0.08, 0.9, 0.08]} /><meshBasicMaterial color="#22D3EE" transparent opacity={1 - m} /></mesh>)}</group>
      <group scale={m} position={[0, 0.3, 0]}><Core t={t} s={0.8} /><Ring rad={2.0} tilt={1.2} t={t} color="#FFD23F" speed={1.2} /></group></>;
  } else if (scene === "bars") {
    inner = <group position={[0, 0.2, 0]}>
      <Box x={-1.6} h={4.6 * 0.952 * r(lt, 0.4, 2.0)} color="#22D3EE" t={t} />
      <Box x={0} h={4.6 * 0.801 * r(lt, 0.7, 2.3)} color="#FF3D8B" t={t} />
      <Box x={1.6} h={4.6 * 0.668 * r(lt, 1.0, 2.6)} color="#A3E635" t={t} />
      <mesh position={[0, -2.62, 0]} rotation={[-Math.PI / 2, 0, 0]}><planeGeometry args={[7, 3]} /><meshBasicMaterial color="#1B1240" /></mesh></group>;
  } else if (scene === "dial") {
    const step = Math.min(3, Math.floor(cl((lt - 2.3) / 3.0) * 4)); const ang = 2.1 - step * 1.4 - 0.15 * Math.sin(t * 8) * (lt < 3.2 ? 1 : 0) * 0;
    const cols = ["#A3E635", "#22D3EE", "#FFD23F", "#FF3D8B"];
    inner = <group position={[0, 0.3, 0]} rotation={[0.35, 0, 0]}>
      <mesh rotation={[Math.PI / 2, 0, 0]}><cylinderGeometry args={[2.0, 2.0, 0.4, 64]} /><meshPhysicalMaterial color="#2A1F55" emissive="#22D3EE" emissiveIntensity={0.12} metalness={0.7} roughness={0.3} clearcoat={1} /></mesh>
      {cols.map((c, k) => { const a = 2.1 - k * 1.4; return <mesh key={k} position={[Math.cos(a) * 2.35, Math.sin(a) * 2.35, 0]}><sphereGeometry args={[k <= step ? 0.26 : 0.16, 24, 24]} /><meshBasicMaterial color={k <= step ? c : "#3B3355"} /></mesh>; })}
      <group rotation={[0, 0, ang - Math.PI / 2]}><mesh position={[0, 0.9, 0.3]}><boxGeometry args={[0.2, 1.6, 0.18]} /><meshBasicMaterial color={cols[step]} /></mesh></group>
      <mesh position={[0, 0, 0.32]}><sphereGeometry args={[0.35, 24, 24]} /><meshPhysicalMaterial color="#FFD23F" metalness={0.9} roughness={0.2} /></mesh></group>;
  } else if (scene === "clean") {
    const fall = r(lt, 0.8, 3.0);
    inner = <group position={[0, 0.3, 0]}><Core t={t} s={0.85} />
      {Array.from({ length: 26 }).map((_, i) => { const a = rnd(i, 4) * Math.PI * 2, rad = 2 + rnd(i, 5) * 1.6;
        return <mesh key={i} position={[Math.cos(a + t * 0.5) * rad, Math.sin(a + t * 0.5) * rad * 0.7 - fall * fall * (4 + rnd(i, 6) * 4), Math.sin(a) * 1.2]} rotation={[t * 2, t * 1.5, 0]}>
          <tetrahedronGeometry args={[0.16]} /><meshBasicMaterial color="#FF3D8B" transparent opacity={1 - fall} /></mesh>; })}
      <mesh scale={1 + fall * 0.15}><torusGeometry args={[1.9, 0.02, 12, 200]} /><meshBasicMaterial color="#A3E635" transparent opacity={fall} /></mesh></group>;
  } else if (scene === "files") {
    const cols = ["#22C55E", "#EF4444", "#F59E0B", "#3B82F6", "#22C55E", "#EF4444"];
    inner = <group position={[0, 0.3, 0]}><Core t={t} s={0.7 + 0.15 * r(lt, 2.6, 3.4)} />{cols.map((c, i) => <Card3 key={i} i={i} n={cols.length} lt={lt} t={t} color={c} />)}</group>;
  }
  return <ThreeCanvas width={width} height={height} camera={{ position: [0, 0.6, 11], fov: 45 }} style={{ position: "absolute", inset: 0 }}>
    <Lights /><Stars t={t} /><group position={[0, -0.55, 0]} scale={0.8}>{inner}</group></ThreeCanvas>;
};
