import { useEffect, useRef, useState } from "react";
import { fmtTime } from "./hooks";

export const Icon = {
  flame: <svg viewBox="0 0 24 24" width="15" height="15" aria-hidden="true"><path d="M12 2c1 4 5 5.5 5 10a5 5 0 0 1-10 0c0-2 1-3.5 2-4.5.3 1.6 1.2 2.5 2 2.5 0-3 .5-5.5 1-8z" fill="currentColor" /></svg>,
  clock: <svg viewBox="0 0 24 24" width="15" height="15" aria-hidden="true"><circle cx="12" cy="12" r="9" fill="none" stroke="currentColor" strokeWidth="2" /><path d="M12 7v5l3 2" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" /></svg>,
  grid: <svg viewBox="0 0 24 24" width="16" height="16" aria-hidden="true"><path d="M4 4h6v6H4zM14 4h6v6h-6zM4 14h6v6H4zM14 14h6v6h-6z" fill="none" stroke="currentColor" strokeWidth="1.8" /></svg>,
  flag: <svg viewBox="0 0 24 24" width="11" height="11" aria-hidden="true"><path d="M6 3h12v18l-6-4-6 4z" fill="currentColor" /></svg>,
};

export type Session = { title: string; pct: number; done: number; total: number; elapsed: number | null; tags?: string[] };

export function TopBar({ crumbs, streak, session }: { crumbs: { href: string; label: string }[]; streak: number; session?: Session }) {
  return (
    <header className="topbar">
      <div className="topbar-row">
        <a href="#/" className="brand"><span className="logo" aria-hidden="true" />IITM Practice</a>
        <nav className="crumbs" aria-label="Breadcrumb">
          {crumbs.map((c) => <a key={c.href} href={c.href}>{c.label}</a>)}
        </nav>
        <span className="pill glow-cyan" title="Days in a row with practice" data-testid="streak">{Icon.flame}{streak}d</span>
      </div>
      {session && (
        <div className="session">
          <div className="session-row">
            <strong className="session-title">{session.title}</strong>
            {session.tags?.map((t) => <span key={t} className="pill">{t}</span>)}
            <span className="grow" />
            <span className="pill" data-testid="score">{session.done}/{session.total} solved</span>
            {session.elapsed !== null && <span className="pill mono" data-testid="timer">{Icon.clock}{fmtTime(session.elapsed)}</span>}
          </div>
          <div className="bar" role="progressbar" aria-valuenow={Math.round(session.pct)} aria-valuemin={0} aria-valuemax={100} aria-label="Progress">
            <span style={{ width: `${session.pct}%` }} />
          </div>
        </div>
      )}
    </header>
  );
}

export type Cell = { n: number; status: "unvisited" | "seen" | "answered" | "right" | "wrong"; flagged: boolean; current: boolean };

/** Question map: a bottom sheet with one badge per question, and a jump box. */
export function MapDrawer({ open, onClose, cells, onJump, legend }: {
  open: boolean; onClose: () => void; cells: Cell[]; onJump: (i: number) => void; legend: [Cell["status"] | "flagged", string][];
}) {
  const [jump, setJump] = useState("");
  const ref = useRef<HTMLDivElement>(null);
  useEffect(() => {
    if (!open) return;
    const esc = (e: KeyboardEvent) => e.key === "Escape" && onClose();
    addEventListener("keydown", esc);
    ref.current?.querySelector<HTMLElement>(".cell.current")?.scrollIntoView({ block: "center" });
    return () => removeEventListener("keydown", esc);
  }, [open, onClose]);
  if (!open) return null;
  const go = (i: number) => { onJump(i); onClose(); };
  return (
    <div className="scrim" onClick={onClose}>
      <div className="sheet glass" role="dialog" aria-modal="true" aria-label="Question map" onClick={(e) => e.stopPropagation()} ref={ref}>
        <div className="sheet-head">
          <strong>Question map</strong>
          <form className="jump" onSubmit={(e) => { e.preventDefault(); const n = Number(jump); if (n >= 1 && n <= cells.length) go(n - 1); }}>
            <input className="field" inputMode="numeric" placeholder={`1–${cells.length}`} value={jump} onChange={(e) => setJump(e.target.value)} aria-label="Go to question number" />
            <button className="btn primary small">Go</button>
          </form>
          <button className="btn ghost small" onClick={onClose} aria-label="Close map">Close</button>
        </div>
        <div className="legend">
          {legend.map(([s, label]) => <span key={s}><i className={`dot ${s}`} />{label}</span>)}
        </div>
        <div className="cells" data-testid="map">
          {cells.map((c, i) => (
            <button key={i} className={`cell ${c.status} ${c.current ? "current" : ""}`} onClick={() => go(i)} aria-label={`Question ${c.n}, ${c.status}${c.flagged ? ", bookmarked" : ""}`}>
              {c.n}{c.flagged && <span className="cell-flag">{Icon.flag}</span>}
            </button>
          ))}
        </div>
      </div>
    </div>
  );
}
