import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { getDashboardStats } from "../api/client";
import StatCard from "../components/StatCard";
import TrendChart from "../components/TrendChart";
import TypeBreakdownChart from "../components/TypeBreakdownChart";
import RecentSearchesTable from "../components/RecentSearchesTable";

export default function Dashboard() {
  const [stats, setStats] = useState(null);
  const [error, setError] = useState(null);

  useEffect(() => {
    let cancelled = false;
    getDashboardStats()
      .then((data) => !cancelled && setStats(data))
      .catch(() => !cancelled && setError("Could not reach the SentinelX API. Is the backend running on :8000?"));
    return () => {
      cancelled = true;
    };
  }, []);

  return (
    <div className="mx-auto max-w-7xl px-6 py-8 space-y-6">
      <div className="flex items-end justify-between flex-wrap gap-3">
        <div>
          <h1 className="font-mono text-xl font-semibold text-ink">Operations Overview</h1>
          <p className="text-sm text-ink-faint mt-1">
            Aggregate view of every indicator SentinelX has analyzed.
          </p>
        </div>
        <Link
          to="/investigate"
          className="px-4 py-2 rounded-md bg-pulse/10 border border-pulse/40 text-pulse text-xs font-mono font-semibold tracking-wide hover:bg-pulse/20 transition-colors"
        >
          + NEW INVESTIGATION
        </Link>
      </div>

      {error && (
        <div className="card p-4 text-sm text-sev-high font-mono">{error}</div>
      )}

      {stats && (
        <>
          <div className="grid grid-cols-2 md:grid-cols-5 gap-3">
            <StatCard label="Total Searches" value={stats.total_searches} accent="#2dd98a" />
            <StatCard label="Critical" value={stats.critical_count} accent="#ff4d5e" />
            <StatCard label="High" value={stats.high_count} accent="#ff9a3d" />
            <StatCard label="Medium" value={stats.medium_count} accent="#f3c94b" />
            <StatCard label="Low" value={stats.low_count} accent="#2dd98a" />
          </div>

          <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
            <div className="card p-5">
              <div className="label mb-2">Risk Score Trend</div>
              <TrendChart data={stats.score_trend} />
            </div>
            <div className="card p-5">
              <div className="label mb-2">Indicators by Type</div>
              <TypeBreakdownChart byType={stats.by_type} />
            </div>
          </div>

          <div className="card p-5">
            <div className="label mb-3">Recent Investigations</div>
            <RecentSearchesTable items={stats.recent} />
          </div>
        </>
      )}

      {!stats && !error && (
        <div className="py-24 text-center text-sm text-ink-faint font-mono animate-blink">
          Loading operations data…
        </div>
      )}
    </div>
  );
}
