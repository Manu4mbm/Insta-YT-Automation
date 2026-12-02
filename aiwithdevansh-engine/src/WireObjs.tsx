import React from "react";
import { Wire, ring, INK, RED } from "./Sketch";
type V = [number, number, number];
const box = (w: number, h: number, d: number, c: V = [0, 0, 0]): V[][] => {
  const [x, y, z] = c, a = w / 2, b = h / 2, e = d / 2;
  const P = (i: number, j: number, k: number): V => [x + i * a, y + j * b, z + k * e];
  return [[P(-1,-1,-1),P(1,-1,-1),P(1,1,-1),P(-1,1,-1),P(-1,-1,-1)],[P(-1,-1,1),P(1,-1,1),P(1,1,1),P(-1,1,1),P(-1,-1,1)],
    [P(-1,-1,-1),P(-1,-1,1)],[P(1,-1,-1),P(1,-1,1)],[P(1,1,-1),P(1,1,1)],[P(-1,1,-1),P(-1,1,1)]];
};
const Lines: React.FC<{ ls: V[][]; color?: string; r?: number }> = ({ ls, color, r }) => <>{ls.map((p, i) => <Wire key={i} pts={p} color={color} r={r} />)}</>;
const arc = (rad: number, a0: number, a1: number, c: V, n = 20, plane: "xy" | "xz" = "xy"): V[] => Array.from({ length: n + 1 }, (_, i) => { const a = a0 + (a1 - a0) * (i / n);
  return plane === "xy" ? [c[0] + Math.cos(a) * rad, c[1] + Math.sin(a) * rad, c[2]] : [c[0] + Math.cos(a) * rad, c[1], c[2] + Math.sin(a) * rad]; });

export const Laptop: React.FC = () => <group rotation={[0, -0.35, 0]}>
  <Lines ls={box(2.6, 0.12, 1.7, [0, -0.9, 0.4])} />
  <group position={[0, -0.84, -0.45]} rotation={[-0.25, 0, 0]}><Lines ls={box(2.6, 1.7, 0.1, [0, 0.85, 0])} />
    {[0.35, 0.65, 0.95, 1.25].map((y, i) => <Wire key={i} color={i === 0 ? RED : INK} r={0.025} pts={[[-1.05, y + 0.1, 0.07], [-1.05 + [0.9, 1.6, 1.2, 0.7][i], y + 0.1, 0.07]]} />)}
    <Wire color={RED} r={0.03} pts={[[-1.12, 1.45, 0.07], [-1.0, 1.38, 0.07], [-1.12, 1.31, 0.07]]} /></group>
</group>;
export const Mic: React.FC = () => <group>
  {[-0.5, -0.1, 0.3].map((y, i) => <Wire key={i} smooth closed pts={ring(Math.sqrt(0.55 * 0.55 - (y - (-0.1)) ** 2 * 0.6), y + 0.9, 22)} />)}
  {[0, 1, 2, 3].map((k) => { const a = (k / 4) * Math.PI; return <Wire key={k} smooth pts={arc(0.55, -Math.PI / 2, Math.PI / 2, [0, 0.8, 0], 16).map(([x, y]) => [Math.cos(a) * (x), y, Math.sin(a) * x] as V)} />; })}
  <Wire smooth color={RED} pts={arc(0.75, Math.PI * 1.1, Math.PI * 1.9, [0, 0.5, 0], 16)} />
  <Wire pts={[[0, -0.25, 0], [0, -1.1, 0]]} /><Wire smooth closed pts={ring(0.55, -1.1, 22)} />
</group>;
export const Clapper: React.FC<{ t: number }> = ({ t }) => { const open = 0.35 + Math.max(0, Math.sin(t * 3)) * 0.25;
  return <group rotation={[0, 0.3, 0]}><Lines ls={box(2.2, 1.5, 0.12, [0, -0.3, 0])} />
    {[-0.6, -0.15, 0.3].map((y, i) => <Wire key={i} r={0.022} pts={[[-0.9, y - 0.3, 0.07], [0.9, y - 0.3, 0.07]]} />)}
    <group position={[-1.1, 0.5, 0]} rotation={[0, 0, open]}><Lines ls={box(2.2, 0.35, 0.12, [1.1, 0.175, 0])} />
      {[0.2, 0.75, 1.3, 1.85].map((x, i) => <Wire key={i} color={RED} r={0.03} pts={[[x, 0.02, 0.07], [x + 0.3, 0.33, 0.07]]} />)}</group></group>; };
export const Reel3: React.FC<{ t: number }> = ({ t }) => <group rotation={[0.2, 0.4, t * 0.8]}>
  <Wire smooth closed pts={ring(1.1, 0, 32).map(([x, , z]) => [x, z, 0] as V)} /><Wire smooth closed pts={ring(1.1, 0, 32).map(([x, , z]) => [x, z, 0.35] as V)} />
  {[0, 1, 2, 3, 4].map((k) => { const a = (k / 5) * Math.PI * 2; return <group key={k}><Wire smooth closed color={k === 0 ? RED : INK} pts={ring(0.25, 0, 16).map(([x, , z]) => [x + Math.cos(a) * 0.6, z + Math.sin(a) * 0.6, 0.18] as V)} /></group>; })}
  <Wire smooth closed color={RED} pts={ring(0.12, 0, 12).map(([x, , z]) => [x, z, 0.18] as V)} />
</group>;
export const PhoneClock: React.FC<{ t: number }> = ({ t }) => <group rotation={[0, -0.3, 0]}>
  <Lines ls={box(1.3, 2.5, 0.12)} /><Wire pts={[[-0.2, 1.08, 0.07], [0.2, 1.08, 0.07]]} r={0.022} />
  <Wire smooth closed color={RED} pts={ring(0.45, 0, 24).map(([x, , z]) => [x, z + 0.2, 0.08] as V)} />
  <Wire pts={[[0, 0.2, 0.09], [Math.sin(t * 2) * 0.32, 0.2 + Math.cos(t * 2) * 0.32, 0.09]]} r={0.025} />
  <Wire pts={[[0, 0.2, 0.09], [0.2, 0.32, 0.09]]} r={0.025} />
  <group position={[1.35, 1.1, 0]}><Wire smooth closed pts={[[-0.6, 0, 0], [-0.45, 0.35, 0], [-0.05, 0.42, 0], [0.2, 0.62, 0], [0.55, 0.45, 0], [0.65, 0.1, 0], [0.3, -0.12, 0], [-0.3, -0.12, 0]]} />
    <Wire color={RED} pts={[[0, -0.15, 0], [0, -0.8, 0], [-0.15, -0.62, 0]]} /></group>
</group>;
export const Bulb: React.FC<{ t: number }> = ({ t }) => { const prof: [number, number][] = [[0.3, -0.9], [0.32, -0.45], [0.7, 0.1], [0.75, 0.6], [0.45, 1.05], [0, 1.2]];
  return <group rotation={[0, t * 0.5, 0]}>
    {[-0.9, -0.75, -0.6, -0.45].map((y, i) => <Wire key={i} smooth closed pts={ring(0.3, y, 18)} />)}
    {[0.1, 0.6].map((y, i) => <Wire key={"r" + i} smooth closed pts={ring(prof[i + 2][0], y, 26)} />)}
    {[0, 1, 2, 3, 4, 5].map((k) => { const a = (k / 6) * Math.PI * 2; return <Wire key={k} smooth pts={prof.map(([r, y]) => [Math.cos(a) * r, y, Math.sin(a) * r] as V)} />; })}
    <Wire smooth color={RED} pts={[[-0.15, -0.4, 0], [-0.15, 0.15, 0], [-0.08, 0.3, 0], [0, 0.18, 0], [0.08, 0.3, 0], [0.15, 0.15, 0], [0.15, -0.4, 0]]} />
  </group>; };
export const OBJ: Record<string, React.FC<{ t: number }>> = { laptop: Laptop as any, mic: Mic as any, clapper: Clapper, reel: Reel3, phone: PhoneClock, bulb: Bulb };
