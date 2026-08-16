export default function StatCard({ label, value, accent = "#2dd98a", suffix }) {
  return (
    <div className="card p-4 relative overflow-hidden">
      <div
        className="absolute top-0 left-0 w-full h-[2px]"
        style={{ backgroundColor: accent, opacity: 0.7 }}
      />
      <div className="label mb-1.5">{label}</div>
      <div className="font-mono text-2xl font-semibold text-ink tabular-nums">
        {value}
        {suffix && <span className="text-sm text-ink-faint ml-1">{suffix}</span>}
      </div>
    </div>
  );
}
