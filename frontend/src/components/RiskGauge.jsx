const SEGMENTS = [
  { from: 0, to: 15, color: "#2dd98a", label: "LOW" },
  { from: 16, to: 40, color: "#f3c94b", label: "MED" },
  { from: 41, to: 70, color: "#ff9a3d", label: "HIGH" },
  { from: 71, to: 100, color: "#ff4d5e", label: "CRIT" },
];

const VERDICT_COLOR = {
  low: "#2dd98a",
  medium: "#f3c94b",
  high: "#ff9a3d",
  critical: "#ff4d5e",
  unknown: "#4c5568",
};

// Semi-circle gauge, 180deg sweep, drawn as one arc per severity band
// plus a needle pointing at the actual score. This is SentinelX's
// signature visual: every lookup renders its explainable score here.
export default function RiskGauge({ score = 0, verdict = "unknown", size = 220 }) {
  const cx = size / 2;
  const cy = size / 2 + 6;
  const r = size / 2 - 22;
  const needleAngle = -180 + (score / 100) * 180; // -180 (left) -> 0 (right)
  const needleColor = VERDICT_COLOR[verdict] || VERDICT_COLOR.unknown;

  const rad = (deg) => (deg * Math.PI) / 180;
  const point = (angleDeg, radius) => ({
    x: cx + radius * Math.cos(rad(angleDeg)),
    y: cy + radius * Math.sin(rad(angleDeg)),
  });

  const arcPath = (fromScore, toScore) => {
    const a0 = -180 + (fromScore / 100) * 180;
    const a1 = -180 + (toScore / 100) * 180;
    const p0 = point(a0, r);
    const p1 = point(a1, r);
    const largeArc = a1 - a0 > 180 ? 1 : 0;
    return `M ${p0.x} ${p0.y} A ${r} ${r} 0 ${largeArc} 1 ${p1.x} ${p1.y}`;
  };

  const needleTip = point(needleAngle, r - 14);

  return (
    <div className="flex flex-col items-center">
      <svg width={size} height={size / 2 + 40} viewBox={`0 0 ${size} ${size / 2 + 40}`}>
        {SEGMENTS.map((seg) => (
          <path
            key={seg.label}
            d={arcPath(seg.from, seg.to)}
            stroke={seg.color}
            strokeWidth={10}
            strokeLinecap="butt"
            fill="none"
            opacity={0.85}
          />
        ))}

        {/* needle */}
        <line
          x1={cx}
          y1={cy}
          x2={needleTip.x}
          y2={needleTip.y}
          stroke={needleColor}
          strokeWidth={2.5}
          strokeLinecap="round"
          style={{ filter: `drop-shadow(0 0 5px ${needleColor})` }}
        />
        <circle cx={cx} cy={cy} r={5} fill={needleColor} />

        <text
          x={cx}
          y={cy - 22}
          textAnchor="middle"
          className="font-mono"
          fontSize="30"
          fontWeight="700"
          fill="#e6ecf5"
        >
          {score}
        </text>
        <text
          x={cx}
          y={cy - 4}
          textAnchor="middle"
          className="font-mono"
          fontSize="10"
          letterSpacing="1.5"
          fill="#4c5568"
        >
          RISK SCORE
        </text>
      </svg>
      <div
        className="mt-1 px-3 py-1 rounded-full text-xs font-mono font-semibold tracking-widest"
        style={{ color: needleColor, backgroundColor: `${needleColor}1a`, border: `1px solid ${needleColor}55` }}
      >
        {verdict.toUpperCase()}
      </div>
    </div>
  );
}
