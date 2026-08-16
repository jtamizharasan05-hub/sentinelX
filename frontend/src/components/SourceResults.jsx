const SOURCE_META = {
  abuseipdb: { label: "AbuseIPDB", icon: "◈" },
  alienvault_otx: { label: "AlienVault OTX", icon: "◉" },
  urlhaus: { label: "URLHaus", icon: "◆" },
  ip_api: { label: "IP-API", icon: "◇" },
};

const STATUS_STYLE = {
  ok: { text: "text-pulse", bg: "bg-pulse/10", border: "border-pulse/30", label: "OK" },
  skipped: { text: "text-ink-faint", bg: "bg-line/30", border: "border-line", label: "SKIPPED" },
  error: { text: "text-sev-high", bg: "bg-sev-high/10", border: "border-sev-high/30", label: "ERROR" },
  timeout: { text: "text-sev-medium", bg: "bg-sev-medium/10", border: "border-sev-medium/30", label: "TIMEOUT" },
};

export default function SourceResults({ sources = [] }) {
  if (sources.length === 0) {
    return (
      <div className="text-sm text-ink-faint font-mono">
        No OSINT sources apply to this indicator type.
      </div>
    );
  }

  return (
    <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
      {sources.map((s) => {
        const meta = SOURCE_META[s.source] || { label: s.source, icon: "○" };
        const style = STATUS_STYLE[s.status] || STATUS_STYLE.error;
        let data = {};
        try {
          data = s.raw_json ? JSON.parse(s.raw_json) : {};
        } catch {
          data = {};
        }
        return (
          <div key={s.source} className="card p-3.5">
            <div className="flex items-center justify-between mb-2">
              <div className="flex items-center gap-1.5 font-mono text-sm text-ink font-medium">
                <span className="text-pulse">{meta.icon}</span>
                {meta.label}
              </div>
              <span
                className={`text-[10px] font-mono font-semibold tracking-wider px-1.5 py-0.5 rounded border ${style.text} ${style.bg} ${style.border}`}
              >
                {style.label}
              </span>
            </div>
            <p className="text-xs text-ink-dim leading-relaxed">{s.summary || "No summary available."}</p>
            {Object.keys(data).length > 0 && (
              <div className="mt-2 pt-2 border-t border-line/70 flex flex-wrap gap-x-3 gap-y-1">
                {Object.entries(data).map(([k, v]) => (
                  <span key={k} className="text-[10px] font-mono text-ink-faint">
                    {k}: <span className="text-ink-dim">{String(v)}</span>
                  </span>
                ))}
              </div>
            )}
          </div>
        );
      })}
    </div>
  );
}
