import { useEffect, useState } from "react";
import { useSearchParams } from "react-router-dom";
import { getSearch, lookupIOC, reportDownloadUrl } from "../api/client";
import IOCSearchBar from "../components/IOCSearchBar";
import RiskGauge from "../components/RiskGauge";
import ScoreBreakdown from "../components/ScoreBreakdown";
import SourceResults from "../components/SourceResults";

export default function Investigate() {
  const [searchParams, setSearchParams] = useSearchParams();
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  // Deep-link support: /investigate?search=<id> (used by dashboard table links)
  useEffect(() => {
    const id = searchParams.get("search");
    if (id && (!result || result.id !== id)) {
      getSearch(id).then(setResult).catch(() => {});
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [searchParams]);

  async function handleSearch(value) {
    setLoading(true);
    setError(null);
    try {
      const data = await lookupIOC(value);
      setResult(data);
      setSearchParams({ search: data.id });
    } catch (err) {
      const detail = err?.response?.data?.detail;
      setError(detail || "Lookup failed. The indicator may be malformed, or the API may be unreachable.");
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="mx-auto max-w-5xl px-6 py-8 space-y-6">
      <div>
        <h1 className="font-mono text-xl font-semibold text-ink">Investigate an Indicator</h1>
        <p className="text-sm text-ink-faint mt-1">
          IPv4 addresses, domains, URLs, and MD5 / SHA1 / SHA256 hashes are auto-classified and
          enriched against live threat intelligence sources.
        </p>
      </div>

      <IOCSearchBar onSearch={handleSearch} loading={loading} error={error} />

      {result && (
        <div className="space-y-4 animate-[fadeIn_0.25s_ease-in]">
          <div className="card p-6 grid grid-cols-1 md:grid-cols-[220px_1fr] gap-6 items-center">
            <RiskGauge score={result.risk_score} verdict={result.verdict} />
            <div className="space-y-3">
              <div>
                <div className="label mb-1">Indicator</div>
                <div className="font-mono text-ink text-sm break-all">{result.value}</div>
              </div>
              <div className="flex gap-6">
                <div>
                  <div className="label mb-1">Type</div>
                  <div className="font-mono text-ink-dim text-sm uppercase">{result.ioc_type}</div>
                </div>
                <div>
                  <div className="label mb-1">Analyzed</div>
                  <div className="font-mono text-ink-dim text-sm">
                    {new Date(result.created_at + "Z").toLocaleString()}
                  </div>
                </div>
              </div>
              <a
                href={reportDownloadUrl(result.id)}
                className="inline-flex items-center gap-1.5 mt-1 px-3 py-1.5 rounded-md border border-line text-ink-dim text-xs font-mono hover:border-pulse/40 hover:text-pulse transition-colors"
              >
                ↓ Download PDF Report
              </a>
            </div>
          </div>

          <div className="card p-5">
            <div className="label mb-3">Score Breakdown — Explainable Reasoning</div>
            <ScoreBreakdown factors={result.score_factors} />
          </div>

          <div>
            <div className="label mb-3 px-1">OSINT Source Results</div>
            <SourceResults sources={result.sources} />
          </div>
        </div>
      )}

      {!result && !loading && (
        <div className="py-16 text-center text-sm text-ink-faint font-mono">
          Awaiting input. Try an IP like <span className="text-ink-dim">8.8.8.8</span> or a domain
          like <span className="text-ink-dim">example.com</span>.
        </div>
      )}
    </div>
  );
}
