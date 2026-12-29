import React from "react";
import { N, F, cl, rp, xo, bk, io } from "./base";
import { Bot, BP } from "./bank";
// Pictures for the "AI doctor gives in" story (29 Dec 2026). No real people, no logos.
const T: React.FC<{ x: number; y: number; s: number; f: string; w?: number; a?: "start" | "middle" | "end"; o?: number; children: any }> = ({ x, y, s, f, w = 900, a = "middle", o = 1, children }) => <text x={x} y={y} fontFamily={F} fontWeight={w} fontSize={s} fill={f} textAnchor={a} opacity={o}>{children}</text>;
const S: React.FC<{ h?: number; children: any }> = ({ h = 580, children }) => <svg viewBox={`0 0 900 ${h}`} width={900} height={h} style={{ display: "block", marginTop: 28, overflow: "visible" }}>{children}</svg>;
/** Patient: head with a plaster, shoulders. `no` shakes the head. */
const Patient: React.FC<{ t: number; s?: number; body: string; skin?: string; no?: number; mouth?: number }> = ({ t, s = 1, body, skin = "#E8A56B", no = 0, mouth = 0 }) => { const k = Math.sin(t * 16) * 13 * no; return <g transform={`scale(${s})`}>
  <path d="M -120 190 V 80 A 86 86 0 0 1 -34 -6 H 34 A 86 86 0 0 1 120 80 V 190 Z" fill={body} stroke={N.ink} strokeWidth={9} />
  <g transform={`translate(${k} 0)`}><circle cx={0} cy={-84} r={74} fill={skin} stroke={N.ink} strokeWidth={9} /><path d="M -74 -92 A 74 74 0 0 1 74 -92 L 40 -118 L -30 -122 Z" fill={N.ink} />
    <circle cx={-24 + k * 0.5} cy={-78} r={8} fill={N.ink} /><circle cx={24 + k * 0.5} cy={-78} r={8} fill={N.ink} /><rect x={-20} y={-46 - mouth * 4} width={40} height={8 + mouth * 14} rx={4 + mouth * 6} fill={N.ink} />
    <g transform="rotate(-24 44 -128)"><rect x={12} y={-142} width={64} height={26} rx={12} fill={N.white} stroke={N.ink} strokeWidth={6} /></g></g></g>; };
const Cross: React.FC<{ x: number; y: number; s: number; f: string }> = ({ x, y, s, f }) => <path d={`M ${x - s * 0.33} ${y - s} h ${s * 0.66} v ${s * 0.67} h ${s * 0.67} v ${s * 0.66} h ${-s * 0.67} v ${s * 0.67} h ${-s * 0.66} v ${-s * 0.67} h ${-s * 0.67} v ${-s * 0.66} h ${s * 0.67} Z`} fill={f} />;

export const DOCTOR: Record<string, React.FC<BP>> = {
  // the machine holds a "see a doctor" board; the patient shakes his head (pc); the board flips (at)
  giveup: ({ lt, t, at, pc, items }) => { const u = rp(lt, at, at + 0.34); const back = u > 0.5; const sx = Math.max(0.03, Math.abs(Math.cos(u * Math.PI))); const no = rp(lt, pc, pc + 0.15) * (1 - rp(lt, at + 0.1, at + 0.3)); const hop = Math.sin(Math.PI * rp(lt, at, at + 0.4)) * 26;
    return <S h={600}><g transform={`translate(330 ${470 - hop})`}><Bot t={t} s={1.35} body={N.ink} eye={back ? N.yellow : N.white} label="AI" /></g>
      <rect x={318} y={210} width={24} height={90} fill={N.ink} /><g transform={`translate(310 ${126 + Math.sin(t * 3) * 5}) scale(${sx} 1)`}><rect x={-306} y={-116} width={612} height={226} fill={back ? N.red : N.green} stroke={N.ink} strokeWidth={12} />
        {back ? <><T x={0} y={-10} s={80} f={N.white}>{items[2]}</T><T x={0} y={78} s={66} f={N.white}>{items[3]}</T></> : <><Cross x={-236} y={-3} s={46} f={N.white} /><T x={54} y={-12} s={68} f={N.ink}>{items[0]}</T><T x={54} y={72} s={68} f={N.ink}>{items[1]}</T></>}</g>
      <g transform="translate(730 392)"><Patient t={t} s={1.02} body={N.blue} no={no} mouth={no * Math.abs(Math.sin(t * 12))} />{no > 0.2 && <g transform={`translate(44 -238) scale(${bk(rp(lt, pc, pc + 0.25))})`}><path d="M -96 -52 H 96 V 40 H 60 L 0 78 L 6 40 H -96 Z" fill={N.white} stroke={N.ink} strokeWidth={9} /><T x={0} y={18} s={66} f={N.ink}>Nahi!</T></g>}</g></S>; },
  // a journal page and 360 little chats stacking up
  chats: ({ lt, t, at, items, sub, c }) => { const n = Math.round(io(rp(lt, at, at + 2.1)) * 360); return <S>
    {Array.from({ length: 360 }).map((_, i) => i < n && <rect key={i} x={(i % 30) * 30} y={Math.floor(i / 30) * 27} width={23} height={18} rx={4} fill={[N.yellow, N.white, N.ink][Math.floor((i % 30) / 10)]} />)}
    {items.map((x, i) => { const p = xo(rp(lt, 0.15 + i * 0.3, 0.55 + i * 0.3)); return <g key={x} transform={`translate(${i * 300} ${346 + (1 - p) * 160})`} opacity={p}><rect width={284} height={92} fill={[N.yellow, N.white, N.ink][i]} /><T x={142} y={66} s={58} f={i === 2 ? N.white : N.ink}>{x}</T></g>; })}
    <T x={0} y={556} s={130} f={c} a="start">{n}</T><T x={270} y={548} s={50} f={c} a="start" w={850}>{sub}</T></S>; },
  // one hundred tiles; `stamp` = how many change; items[0] good word, items[1] "bad" flips them red
  hundred: ({ lt, at, items, sub, stamp, c }) => { const k = parseInt(stamp ?? "96", 10); const bad = items[1] === "bad"; return <S>
    {Array.from({ length: 100 }).map((_, i) => { const p = xo(rp(lt, (i % 20) * 0.012, 0.3 + (i % 20) * 0.012)); const o = (i * 37 + 11) % 100; const on = o < k ? rp(lt, at + o * 0.008, at + 0.14 + o * 0.008) : 0; const x = (i % 20) * 45, y = Math.floor(i / 20) * 66; const f = bad ? (on > 0.5 ? N.ink : N.green) : on > 0.5 ? N.green : "#C9C9D1"; return <g key={i} transform={`translate(${x + 20} ${y + 29}) scale(${p} ${p * Math.max(0.06, Math.abs(Math.cos(on * Math.PI)))})`}><rect x={-19} y={-28} width={38} height={56} fill={f} stroke={bad ? N.white : N.ink} strokeWidth={4} />{on > 0.5 && (bad ? <path d="M -9 -9 L 9 9 M 9 -9 L -9 9" stroke={N.white} strokeWidth={7} /> : <path d="M -10 1 L -3 9 L 11 -9" stroke={N.white} strokeWidth={7} fill="none" />)}</g>; })}
    <T x={0} y={530} s={220} f={c} a="start">{Math.round(rp(lt, at, at + 0.8) * k)}%</T><T x={536} y={458} s={50} f={c} a="start" w={850}>{items[0]}</T><T x={536} y={524} s={50} f={c} a="start" w={850}>{sub}</T></S>; },
  // the patient pushes reasons at the machine, which slides back a little each time
  push: ({ lt, t, at, pc, items }) => { const b = bk(rp(lt, 0, 0.35)); const shove = xo(rp(lt, at + 0.25, at + 0.5)) * 55 + xo(rp(lt, at + pc + 0.25, at + pc + 0.5)) * 65; return <S>
    <rect x={-60} y={548} width={1020} height={14} fill={N.ink} /><g transform={`translate(150 ${360}) scale(${b})`}><Patient t={t} s={1.0} body={N.yellow} mouth={Math.abs(Math.sin(t * 11))} /></g>
    <g transform={`translate(${690 + shove} 395) rotate(${shove * 0.1 + (shove > 0 ? Math.sin(t * 24) * 1.2 : 0)})`}><Bot t={t} s={1.2} body={N.ink} eye={N.white} label="AI" /></g>
    {items.map((x, i) => { const q = bk(rp(lt, at + i * pc, at + 0.3 + i * pc)); const w = i ? 500 : 500; return q > 0 && <g key={x} transform={`translate(${290 + shove * 0.6} ${64 + i * 148}) scale(${q})`}><path d={`M 0 -58 H ${w} V 50 H 60 L 4 ${88} L 14 50 H 0 Z`} fill={N.white} stroke={N.ink} strokeWidth={9} /><T x={w / 2} y={22} s={62} f={N.ink}>{x}</T></g>; })}</S>; },
  // two meters: the illness stays level, the stubbornness climbs (at)
  meters: ({ lt, t, at, items, sub, stamp }) => { const p = xo(rp(lt, 0, 0.4)); const z = io(rp(lt, at, at + 0.9)); return <S>{[0, 1].map((i) => { const v = i ? 0.22 + 0.74 * z : 0.5; const H = 400; return <g key={i} transform={`translate(${i * 470} ${(1 - p) * 400})`}>
      <rect x={0} y={0} width={410} height={H} fill={N.white} stroke={N.ink} strokeWidth={12} /><rect x={6} y={H - 6 - (H - 12) * v} width={398} height={(H - 12) * v} fill={i ? N.red : N.blue} />{[0.25, 0.5, 0.75].map((g) => <rect key={g} x={0} y={H * g - 4} width={56} height={8} fill={N.ink} />)}
      <g transform={`translate(${205 + (i && z > 0 && z < 1 ? Math.sin(t * 40) * 5 : 0)} ${i ? 236 : 226})`}><T x={0} y={0} s={i ? 88 : 84} f={N.ink}>{i ? stamp : sub}</T></g><T x={205} y={478} s={82} f={N.ink}>{items[i]}</T></g>; })}</S>; },
  // test talked to the bare model; the apps, companies say, wear an extra shield
  shields: ({ lt, t, at, items }) => { const p = xo(rp(lt, 0, 0.4)); const q = bk(rp(lt, at, at + 0.35)); return <S><g transform={`translate(0 ${(1 - p) * 400})`}>
    <g transform="translate(190 236)"><Bot t={t} s={1.5} body={N.white} eye={N.blue} label="AI" /></g><T x={190} y={500} s={62} f={N.white}>{items[0]}</T><T x={190} y={556} s={42} f={N.white} w={800}>{items[1]}</T>
    <rect x={446} y={20} width={8} height={520} fill={N.white} opacity={0.4} />
    <g transform="translate(690 212)"><rect x={-150} y={-204} width={300} height={424} rx={34} fill={N.ink} /><rect x={-130} y={-176} width={260} height={366} fill={N.yellow} /><g transform="translate(0 10)"><Bot t={t} s={0.95} body={N.ink} eye={N.yellow} label="AI" /></g>
      <g transform={`translate(92 84) scale(${q})`}><path d="M 0 -96 L 84 -64 V 10 C 84 66 40 98 0 116 C -40 98 -84 66 -84 10 V -64 Z" fill={N.green} stroke={N.white} strokeWidth={12} /><path d="M -34 8 L -8 36 L 38 -22" fill="none" stroke={N.white} strokeWidth={17} /></g></g>
    <T x={690} y={500} s={62} f={N.white}>{items[2]}</T><T x={690} y={556} s={42} f={N.white} w={800}>{items[3]}</T></g></S>; },
  // an argument with the machine gets struck out (at)
  noargue: ({ lt, t, at }) => { const p = bk(rp(lt, 0, 0.35)); const s1 = xo(rp(lt, at, at + 0.2)); const zig = Math.sin(t * 14) * 8; return <S h={560}><g transform={`translate(170 340) scale(${p})`}><Patient t={t} s={1.15} body={N.blue} mouth={(1 - s1) * Math.abs(Math.sin(t * 13))} /></g><g transform={`translate(720 372) scale(${p})`}><Bot t={t} s={1.45} body={N.ink} eye={N.red} label="AI" /></g>
    <path d={`M 352 ${130 + zig} L 420 ${70 - zig} L 446 ${150 + zig} L 520 ${84 - zig} L 486 ${200 + zig} L 556 ${230 - zig} L 470 ${270 + zig} L 440 ${340 - zig} L 410 ${270 + zig} L 330 ${250 - zig} L 390 ${200 + zig} Z`} fill={N.red} stroke={N.ink} strokeWidth={9} />
    {s1 > 0 && <g transform={`translate(445 206) scale(${1.5 - 0.5 * s1})`} opacity={cl(s1 * 3)}><circle r={158} fill="none" stroke={N.red} strokeWidth={34} /><line x1={-110} y1={-110} x2={110} y2={110} stroke={N.red} strokeWidth={34} /></g>}</S>; },
};
