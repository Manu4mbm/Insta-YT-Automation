import React from "react";

// "Devu" — @aiwithdevansh's own mascot, drawn in code (2D SVG, no 3D).
// A floating squircle with a dark visor face, a yellow spark antenna and little hover-arms. No wheels.
export type Mood = "happy" | "wow" | "think" | "wink" | "point" | "sad";
const V = "#7C5CFF", V2 = "#5B3DF0", K = "#FFD23F", CY = "#5EF0FF", FACE = "#120A24";

const Eyes: React.FC<{ mood: Mood; blink: number; look: number }> = ({ mood, blink, look }) => {
  const lx = 78 + look * 8, rx = 142 + look * 8, y = 112;
  const arc = (x: number) => <path d={`M ${x - 17} ${y + 6} Q ${x} ${y - 16} ${x + 17} ${y + 6}`} stroke={CY} strokeWidth={9} fill="none" strokeLinecap="round" />;
  const dot = (x: number, r: number) => <ellipse cx={x} cy={y} rx={r} ry={r * (1 - blink * 0.9)} fill={CY} />;
  if (mood === "happy" || mood === "point") return <>{arc(lx)}{arc(rx)}</>;
  if (mood === "wink") return <>{arc(lx)}{dot(rx, 15)}</>;
  if (mood === "wow") return <>{dot(lx, 20)}{dot(rx, 20)}<circle cx={lx + 6} cy={y - 7} r={5} fill="#fff" /><circle cx={rx + 6} cy={y - 7} r={5} fill="#fff" /></>;
  if (mood === "think") return <>{dot(lx, 14)}<rect x={rx - 17} y={y - 4} width={34} height={9} rx={4} fill={CY} /></>;
  return <>{dot(lx, 13)}{dot(rx, 13)}</>;
};
const Mouth: React.FC<{ mood: Mood; talk: number }> = ({ mood, talk }) => {
  const y = 146;
  if (mood === "wow") return <ellipse cx={110} cy={y + 2} rx={11} ry={13} fill={CY} />;
  if (mood === "sad") return <path d={`M 94 ${y + 8} Q 110 ${y - 4} 126 ${y + 8}`} stroke={CY} strokeWidth={7} fill="none" strokeLinecap="round" />;
  if (mood === "think") return <path d={`M 98 ${y + 2} L 122 ${y - 2}`} stroke={CY} strokeWidth={7} strokeLinecap="round" />;
  return <path d={`M 92 ${y - 2} Q 110 ${y + 14 + talk * 6} 128 ${y - 2}`} stroke={CY} strokeWidth={7} fill="none" strokeLinecap="round" />;
};

export const Mascot: React.FC<{ t: number; mood?: Mood; x: number; y: number; size?: number; enter?: number; say?: string; flip?: boolean }> = ({ t, mood = "happy", x, y, size = 260, enter = 1, say, flip }) => {
  const bob = Math.sin(t * 2.4) * 10;
  const blink = (t % 3.2) > 3.05 ? 1 : 0;
  const look = Math.sin(t * 0.9) * 0.6;
  const talk = Math.abs(Math.sin(t * 9));
  const tilt = Math.sin(t * 1.7) * 4 + (mood === "think" ? -8 : 0);
  const e = Math.max(0, Math.min(1, enter));
  const pop = 1 + 2.7 * Math.pow(e - 1, 3) + 1.7 * Math.pow(e - 1, 2);
  const armR = mood === "point" ? -55 + Math.sin(t * 5) * 8 : 20 + Math.sin(t * 3) * 10;
  const armL = mood === "wow" ? -40 : -20 + Math.sin(t * 3 + 1) * 10;
  return <div style={{ position: "absolute", left: x - size / 2, top: y - size / 2, width: size, height: size * 1.25, transform: `translateY(${bob}px) scale(${pop})`, transformOrigin: "50% 80%", pointerEvents: "none" }}>
    <svg viewBox="0 0 220 275" width={size} height={size * 1.25} style={{ overflow: "visible", transform: flip ? "scaleX(-1)" : undefined }}>
      <ellipse cx={110} cy={262 - bob * 0.3} rx={58 - bob * 0.6} ry={9} fill="rgba(0,0,0,0.35)" />
      <g transform={`rotate(${tilt} 110 130)`}>
        {/* antenna spark */}
        <line x1={110} y1={34} x2={110} y2={12} stroke={V2} strokeWidth={6} strokeLinecap="round" />
        <path transform={`translate(110 8) rotate(${t * 60}) scale(${1 + 0.15 * Math.sin(t * 6)})`} d="M0 -14 L4 -4 L14 0 L4 4 L0 14 L-4 4 L-14 0 L-4 -4 Z" fill={K} />
        {/* arms */}
        <rect x={6} y={150} width={36} height={18} rx={9} fill={V2} transform={`rotate(${armL} 36 159)`} />
        <rect x={178} y={150} width={36} height={18} rx={9} fill={V2} transform={`rotate(${armR} 184 159)`} />
        {/* body */}
        <rect x={30} y={34} width={160} height={190} rx={62} fill={V} />
        <rect x={30} y={34} width={160} height={190} rx={62} fill="url(#shine)" />
        {/* visor */}
        <rect x={46} y={68} width={128} height={108} rx={40} fill={FACE} />
        <rect x={52} y={72} width={60} height={14} rx={7} fill="rgba(255,255,255,0.08)" />
        <Eyes mood={mood} blink={blink} look={look} />
        <Mouth mood={mood} talk={say ? talk : 0} />
        {/* chest badge */}
        <rect x={88} y={188} width={44} height={20} rx={10} fill={K} />
        <text x={110} y={203} transform={flip ? "translate(220 0) scale(-1 1)" : undefined} textAnchor="middle" fontFamily="Inter" fontWeight={900} fontSize={14} fill={FACE}>AI</text>
        {/* cheeks */}
        {(mood === "happy" || mood === "wink" || mood === "point") && <><circle cx={62} cy={156} r={9} fill="#FF7AB6" opacity={0.6} /><circle cx={158} cy={156} r={9} fill="#FF7AB6" opacity={0.6} /></>}
      </g>
      <defs><linearGradient id="shine" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="rgba(255,255,255,0.28)" /><stop offset="0.5" stopColor="rgba(255,255,255,0)" /></linearGradient></defs>
    </svg>
    {say && <div style={{ position: "absolute", left: flip ? size * 0.7 : -size * 0.9, bottom: size * 1.05, background: "#fff", color: FACE, fontFamily: "Inter", fontWeight: 800, fontSize: size * 0.16, padding: `${size * 0.05}px ${size * 0.08}px`, borderRadius: size * 0.1, whiteSpace: "nowrap", boxShadow: "0 8px 20px rgba(0,0,0,0.3)" }}>{say}</div>}
  </div>;
};
