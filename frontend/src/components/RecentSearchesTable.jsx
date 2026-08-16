import { Link } from "react-router-dom";

const VERDICT_STYLE = {
  critical: "text-sev-critical bg-sev-critical/10 border-sev-critical/30",
  high: "text-sev-high bg-sev-high/10 border-sev-high/30",
  medium: "text-sev-medium bg-sev-medium/10 border-sev-medium/30",
  low: "text-sev-low bg-sev-low/10 border-sev-low/30",
  unknown: "text-ink-faint bg-line/30 border-line",
};

export default function RecentSearchesTable({ items = [] }) {
  if (items.length === 0) {
    return (
      <div className="py-10 text-center text-sm text-ink-faint font-mono">
        No investigations yet — run your first lookup to populate this feed.
      </div>
    );
  }

  return (
    <div className="overflow-x-auto">
      <table className="w-full text-sm">
        <thead>
          <tr className="text-left label border-b border-line">
            <th className="py-2 pr-4 font-normal">Indicator</th>
            <th className="py-2 pr-4 font-normal">Type</th>
            <th className="py-2 pr-4 font-normal">Score</th>
            <th className="py-2 pr-4 font-normal">Verdict</th>
            <th className="py-2 pr-0 font-normal text-right">Searched</th>
          </tr>
        </thead>
        <tbody>
          {items.map((item) => (
            <tr key={item.id} className="border-b border-line/60 last:border-0 hover:bg-panel-2/40 transition-colors">
              <td className="py-2.5 pr-4">
                <Link
                  to={`/investigate?search=${item.id}`}
                  className="font-mono text-ink hover:text-pulse transition-colors truncate block max-w-[260px]"
                  title={item.value}
                >
                  {item.value}
                </Link>
              </td>
              <td className="py-2.5 pr-4 font-mono text-ink-dim uppercase text-xs">{item.ioc_type}</td>
              <td className="py-2.5 pr-4 font-mono text-ink tabular-nums">{item.risk_score}</td>
              <td className="py-2.5 pr-4">
                <span
                  className={`text-[10px] font-mono font-semibold tracking-wider px-1.5 py-0.5 rounded border ${VERDICT_STYLE[item.verdict] || VERDICT_STYLE.unknown}`}
                >
                  {item.verdict.toUpperCase()}
                </span>
              </td>
              <td className="py-2.5 pr-0 font-mono text-ink-faint text-xs text-right">
                {formatRelative(item.created_at)}
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

function formatRelative(isoString) {
  const then = new Date(isoString + (isoString.endsWith("Z") ? "" : "Z"));
  const diffMs = Date.now() - then.getTime();
  const mins = Math.round(diffMs / 60000);
  if (mins < 1) return "just now";
  if (mins < 60) return `${mins}m ago`;
  const hours = Math.round(mins / 60);
  if (hours < 24) return `${hours}h ago`;
  const days = Math.round(hours / 24);
  return `${days}d ago`;
}
