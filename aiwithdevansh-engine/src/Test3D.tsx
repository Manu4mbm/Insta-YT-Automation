import React, { useMemo } from "react";
import { AbsoluteFill, useCurrentFrame, useVideoConfig, interpolate } from "remotion";
import { ThreeCanvas } from "@remotion/three";
import * as THREE from "three";

const Core: React.FC<{ t: number }> = ({ t }) => (
  <group rotation={[t * 0.4, t * 0.7, 0]}>
    <mesh>
      <icosahedronGeometry args={[1.25, 1]} />
      <meshPhysicalMaterial color="#0E7490" emissive="#22D3EE" emissiveIntensity={0.35} metalness={0.9} roughness={0.18} clearcoat={1} flatShading />
    </mesh>
    <mesh scale={1.55}>
      <icosahedronGeometry args={[1.25, 1]} />
      <meshBasicMaterial color="#FF3D8B" wireframe transparent opacity={0.35} />
    </mesh>
  </group>
);

const Ring: React.FC<{ r: number; tilt: number; t: number; color: string; speed: number }> = ({ r, tilt, t, color, speed }) => (
  <group rotation={[tilt, 0, t * speed]}>
    <mesh>
      <torusGeometry args={[r, 0.018, 12, 200]} />
      <meshBasicMaterial color={color} />
    </mesh>
    <mesh position={[r, 0, 0]}>
      <sphereGeometry args={[0.09, 24, 24]} />
      <meshBasicMaterial color={color} />
    </mesh>
  </group>
);

const Particles: React.FC<{ t: number }> = ({ t }) => {
  const geo = useMemo(() => {
    const g = new THREE.BufferGeometry(); const n = 600; const p = new Float32Array(n * 3);
    for (let i = 0; i < n; i++) { const a = Math.sin(i * 12.9898) * 43758.5453; const f = (k: number) => ((Math.sin(a * (k + 1)) * 10000) % 1);
      p[i * 3] = f(1) * 9; p[i * 3 + 1] = f(2) * 14; p[i * 3 + 2] = f(3) * 6 - 3; }
    g.setAttribute("position", new THREE.BufferAttribute(p, 3)); return g;
  }, []);
  return <points geometry={geo} rotation={[0, t * 0.05, 0]}><pointsMaterial color="#FFD23F" size={0.035} transparent opacity={0.7} sizeAttenuation /></points>;
};

export const Test3D: React.FC = () => {
  const frame = useCurrentFrame(); const { width, height, fps } = useVideoConfig(); const t = frame / fps;
  const pop = interpolate(frame, [0, 20], [0.2, 1], { extrapolateRight: "clamp" });
  return (
    <AbsoluteFill style={{ background: "radial-gradient(circle at 50% 45%, #1B1240 0%, #0B0614 70%)" }}>
      <div style={{ position: "absolute", left: 140, top: 560, width: 800, height: 800, borderRadius: 400, background: "radial-gradient(circle, rgba(34,211,238,0.45) 0%, rgba(255,61,139,0.18) 40%, transparent 70%)", filter: "blur(30px)" }} />
      <ThreeCanvas width={width} height={height} camera={{ position: [0, 0.6, 11], fov: 45 }}>
        <ambientLight intensity={0.35} />
        <pointLight position={[4, 5, 6]} intensity={140} color="#ffffff" /><pointLight position={[0, -5, 2]} intensity={50} color="#22D3EE" />
        <pointLight position={[-4, -2, 3]} intensity={40} color="#FF3D8B" />
        <group scale={pop} position={[0, 0.3, 0]}>
          <Core t={t} />
          <Ring r={2.3} tilt={1.2} t={t} color="#22D3EE" speed={0.9} />
          <Ring r={2.8} tilt={-1.0} t={t} color="#A3E635" speed={-0.6} />
          <Ring r={3.3} tilt={0.4} t={t} color="#FFD23F" speed={0.45} />
        </group>
        <Particles t={t} />
      </ThreeCanvas>
      <div style={{ position: "absolute", top: 150, width: "100%", textAlign: "center", fontFamily: "Inter, sans-serif", fontWeight: 900, fontSize: 118, color: "#fff", lineHeight: 1.05 }}>
        Gemini 4 <span style={{ color: "#FFD23F" }}>Neon</span></div>
    </AbsoluteFill>
  );
};
