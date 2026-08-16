import { NavLink } from "react-router-dom";

const linkBase =
  "px-3 py-1.5 text-sm font-mono tracking-tight rounded-md transition-colors";

export default function NavBar() {
  return (
    <header className="sticky top-0 z-30 border-b border-line bg-void/90 backdrop-blur">
      <div className="mx-auto max-w-7xl px-6 h-16 flex items-center justify-between">
        <div className="flex items-center gap-3">
          <LogoMark />
          <div className="leading-tight">
            <div className="font-mono font-semibold text-[15px] text-ink tracking-tight">
              SENTINEL<span className="text-pulse">X</span>
            </div>
            <div className="text-[10px] text-ink-faint font-mono tracking-[0.18em]">
              THREAT INTELLIGENCE
            </div>
          </div>
        </div>

        <nav className="flex items-center gap-1">
          <NavLink
            to="/"
            end
            className={({ isActive }) =>
              `${linkBase} ${isActive ? "bg-panel-2 text-pulse" : "text-ink-dim hover:text-ink"}`
            }
          >
            Dashboard
          </NavLink>
          <NavLink
            to="/investigate"
            className={({ isActive }) =>
              `${linkBase} ${isActive ? "bg-panel-2 text-pulse" : "text-ink-dim hover:text-ink"}`
            }
          >
            Investigate
          </NavLink>
        </nav>

        <div className="flex items-center gap-2 text-xs font-mono text-ink-faint">
          <span className="relative flex h-2 w-2">
            <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-pulse opacity-60" />
            <span className="relative inline-flex rounded-full h-2 w-2 bg-pulse" />
          </span>
          SYSTEM ONLINE
        </div>
      </div>
    </header>
  );
}

function LogoMark() {
  return (
    <svg width="30" height="30" viewBox="0 0 30 30" fill="none" aria-hidden="true">
      <path d="M15 2 L26 7 V15 C26 21.5 21 26.5 15 28 C9 26.5 4 21.5 4 15 V7 Z"
        stroke="#2dd98a" strokeWidth="1.4" fill="rgba(45,217,138,0.06)" />
      <path d="M10.5 15.5 L13 18 L19.5 11" stroke="#2dd98a" strokeWidth="1.8"
        strokeLinecap="round" strokeLinejoin="round" fill="none" />
    </svg>
  );
}
