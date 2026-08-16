import { useState } from "react";

export default function IOCSearchBar({ onSearch, loading, error }) {
  const [value, setValue] = useState("");

  function handleSubmit(e) {
    e.preventDefault();
    if (!value.trim() || loading) return;
    onSearch(value.trim());
  }

  return (
    <form onSubmit={handleSubmit} className="w-full">
      <div className="relative card overflow-hidden">
        {loading && (
          <div className="absolute inset-x-0 top-0 h-[2px] bg-line overflow-hidden">
            <div className="h-full w-1/3 bg-pulse animate-sweep shadow-glow" />
          </div>
        )}
        <div className="flex items-center gap-3 px-4 py-3.5">
          <PromptGlyph loading={loading} />
          <input
            value={value}
            onChange={(e) => setValue(e.target.value)}
            placeholder="Enter an IP, domain, URL, or file hash (MD5 / SHA1 / SHA256)..."
            spellCheck={false}
            className="flex-1 bg-transparent outline-none font-mono text-sm text-ink placeholder:text-ink-faint"
          />
          <button
            type="submit"
            disabled={loading || !value.trim()}
            className="shrink-0 px-4 py-1.5 rounded-md bg-pulse/10 border border-pulse/40 text-pulse text-xs font-mono font-semibold tracking-wide hover:bg-pulse/20 transition-colors disabled:opacity-40 disabled:cursor-not-allowed"
          >
            {loading ? "SCANNING…" : "ANALYZE"}
          </button>
        </div>
      </div>
      {error && (
        <div className="mt-2 text-xs font-mono text-sev-critical/90 px-1">{error}</div>
      )}
    </form>
  );
}

function PromptGlyph({ loading }) {
  return (
    <span
      className={`font-mono text-pulse text-sm ${loading ? "animate-blink" : ""}`}
      aria-hidden="true"
    >
      ▸
    </span>
  );
}
