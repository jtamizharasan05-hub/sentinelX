export default function ScoreBreakdown({ factors = [] }) {
  const meaningful = factors.filter((f) => f.points !== 0);
  const neutral = factors.filter((f) => f.points === 0);

  if (factors.length === 0) {
    return <div className="text-sm text-ink-faint font-mono">No scoring factors recorded.</div>;
  }

  return (
    <div className="space-y-1.5">
      {meaningful.map((f, i) => (
        <FactorRow key={`m-${i}`} factor={f} />
      ))}
      {neutral.length > 0 && (
        <details className="mt-2 group">
          <summary className="text-xs font-mono text-ink-faint cursor-pointer hover:text-ink-dim select-none">
            {neutral.length} source(s) contributed no signal — expand
          </summary>
          <div className="mt-1.5 space-y-1.5">
            {neutral.map((f, i) => (
              <FactorRow key={`n-${i}`} factor={f} muted />
            ))}
          </div>
        </details>
      )}
    </div>
  );
}

function FactorRow({ factor, muted }) {
  const positive = factor.points > 0;
  const negative = factor.points < 0;
  const sign = positive ? `+${factor.points}` : String(factor.points);

  return (
    <div
      className={`flex items-center justify-between gap-3 px-3 py-2 rounded-md border ${
        muted ? "border-line/60 opacity-60" : "border-line bg-panel-2/50"
      }`}
    >
      <span className="text-xs text-ink-dim font-sans leading-snug">{factor.label}</span>
      <span
        className={`shrink-0 text-xs font-mono font-semibold tabular-nums px-1.5 py-0.5 rounded ${
          positive
            ? "text-sev-high bg-sev-high/10"
            : negative
              ? "text-pulse bg-pulse/10"
              : "text-ink-faint bg-line/40"
        }`}
      >
        {sign}
      </span>
    </div>
  );
}
