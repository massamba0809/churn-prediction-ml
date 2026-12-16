import { motion } from "motion/react";
import { AnimatedNumber } from "./ui";
import { RISK, riskKey } from "../lib/format";

const R = 92;
const CX = 120;
const CY = 118;

function polar(t: number, r = R) {
  // t de 0 à 1, de gauche (180°) à droite (0°)
  const a = Math.PI * (1 - t);
  return { x: CX + r * Math.cos(a), y: CY - r * Math.sin(a) };
}

const ARC = `M ${CX - R} ${CY} A ${R} ${R} 0 0 1 ${CX + R} ${CY}`;
const formatScore = (v: number) => Math.round(v * 100).toString();

/** Jauge demi-cercle : indice de risque, seuil de décision et niveau. */
export function Gauge({ score, threshold }: { score: number; threshold: number }) {
  const risk = riskKey(score, threshold);
  const color = RISK[risk].hex;
  const tick = polar(threshold, R + 14);
  const tickIn = polar(threshold, R - 14);

  return (
    <div className="relative mx-auto w-full max-w-[300px]">
      <svg viewBox="0 0 240 140" className="w-full overflow-visible">
        <defs>
          <linearGradient id="gauge-track" x1="0" x2="1">
            <stop offset="0" stopColor="#10b981" stopOpacity="0.18" />
            <stop offset="0.5" stopColor="#f59e0b" stopOpacity="0.18" />
            <stop offset="1" stopColor="#e11d48" stopOpacity="0.18" />
          </linearGradient>
          <filter id="gauge-glow" x="-20%" y="-20%" width="140%" height="140%">
            <feGaussianBlur stdDeviation="4" />
          </filter>
        </defs>
        <path d={ARC} fill="none" stroke="url(#gauge-track)" strokeWidth={18} strokeLinecap="round" />
        <motion.path
          d={ARC}
          fill="none"
          strokeWidth={18}
          strokeLinecap="round"
          filter="url(#gauge-glow)"
          initial={{ pathLength: 0 }}
          animate={{ pathLength: Math.max(score, 0.001), stroke: color }}
          transition={{ type: "spring", stiffness: 60, damping: 16 }}
          opacity={0.35}
        />
        <motion.path
          d={ARC}
          fill="none"
          strokeWidth={18}
          strokeLinecap="round"
          initial={{ pathLength: 0 }}
          animate={{ pathLength: Math.max(score, 0.001), stroke: color }}
          transition={{ type: "spring", stiffness: 60, damping: 16 }}
        />
        <line x1={tickIn.x} y1={tickIn.y} x2={tick.x} y2={tick.y} stroke="#0f172a" strokeWidth={2.5} strokeLinecap="round" />
        <text x={tick.x} y={tick.y - 6} textAnchor="middle" className="fill-slate-500 text-[10px] font-medium">
          seuil {Math.round(threshold * 100)}
        </text>
        <text x={CX - R} y={CY + 18} textAnchor="middle" className="fill-slate-400 text-[10px]">0</text>
        <text x={CX + R} y={CY + 18} textAnchor="middle" className="fill-slate-400 text-[10px]">100</text>
      </svg>
      <div className="absolute inset-x-0 bottom-1 flex flex-col items-center">
        <span className="text-5xl font-semibold tracking-tight text-slate-900">
          <AnimatedNumber value={score} format={formatScore} />
        </span>
        <span className="text-xs font-medium uppercase tracking-wider text-slate-400">indice de risque</span>
      </div>
    </div>
  );
}
