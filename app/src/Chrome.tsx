import { useEffect, useRef, useState } from "react";
import type React from "react";
import { fmtTime } from "./hooks";
import { signIn, signOut, useCloud } from "./cloud";

const sv = (d: React.ReactNode, size = 16) => <svg viewBox="0 0 24 24" width={size} height={size} fill="none" stroke="currentColor" strokeWidth="1.75" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">{d}</svg>;

export const Icon = {
  menu: sv(<path d="M4 6h16M4 12h16M4 18h16" />, 20),
  x: sv(<path d="M6 6l12 12M18 6L6 18" />, 18),
  chevron: sv(<path d="M9 6l6 6-6 6" />, 13),
  home: sv(<><path d="M4 11l8-7 8 7" /><path d="M6 10v10h12V10" /></>, 18),
  logout: sv(<><path d="M15 4h3a2 2 0 0 1 2 2v12a2 2 0 0 1-2 2h-3" /><path d="M10 17l-5-5 5-5M5 12h11" /></>, 17),
  book: sv(<><path d="M5 4h10a4 4 0 0 1 4 4v12H9a4 4 0 0 1-4-4z" /><path d="M5 16a4 4 0 0 1 4-4h10" /></>, 18),
  flame: sv(<path d="M12 3c1 3.5 5 5 5 9.5a5 5 0 0 1-10 0c0-2 1-3.4 2-4.4.3 1.4 1.1 2.4 2 2.4 0-2.8.4-5 1-7.5z" />, 14),
  clock: sv(<><circle cx="12" cy="12" r="8.5" /><path d="M12 7.5V12l3 2" /></>, 14),
  grid: sv(<path d="M4 4h6v6H4zM14 4h6v6h-6zM4 14h6v6H4zM14 14h6v6h-6z" />, 15),
  flag: <svg viewBox="0 0 24 24" width="11" height="11" aria-hidden="true"><path d="M6 3h12v18l-6-4-6 4z" fill="currentColor" /></svg>,
};

export type Session = { pct: number; done: number; total: number; elapsed: number | null; doneLabel?: string };

const openNav = () => dispatchEvent(new Event("open-nav"));

/** White header (Smartmap TopHeader): menu button on phones, breadcrumbs, session pills, streak; thin progress line underneath. */
export function TopBar({ crumbs, streak, session }: { crumbs: { href: string; label: string }[]; streak: number; session?: Session }) {
  return (
    <header className="topbar">
      <div className="topbar-row">
        <button className="icon-btn menu-btn" onClick={openNav} aria-label="Open navigation">{Icon.menu}</button>
        <nav className="crumbs" aria-label="Breadcrumb">
          <ol>
            <li><a href="#/">Home</a></li>
            {crumbs.map((c, i) => (
              <li key={c.href}>{Icon.chevron}{i === crumbs.length - 1 ? <span aria-current="page">{c.label}</span> : <a href={c.href}>{c.label}</a>}</li>
            ))}
          </ol>
        </nav>
        <div className="top-right">
          {session && <span className="chip" data-testid="score"><b>{session.done}</b>/{session.total} {session.doneLabel ?? "solved"}</span>}
          {session && session.elapsed !== null && <span className="chip mono" data-testid="timer">{Icon.clock}{fmtTime(session.elapsed)}</span>}
          <span className="chip" title="Days in a row with practice" data-testid="streak">{Icon.flame}{streak} day{streak === 1 ? "" : "s"}</span>
        </div>
      </div>
      {session && <div className="topline" role="progressbar" aria-valuenow={Math.round(session.pct)} aria-valuemin={0} aria-valuemax={100} aria-label="Progress"><span style={{ width: `${session.pct}%` }} /></div>}
    </header>
  );
}

/** Large light page title (IBM-BOB page-head). */
export function PageHead({ title, sub, children }: { title: string; sub?: string | null; children?: React.ReactNode }) {
  return (
    <div className="page-head">
      <div className="grow">
        <h1>{title}</h1>
        {sub && <p>{sub}</p>}
      </div>
      {children}
    </div>
  );
}

export type NavCourse = { id: string; name: string; full: string; done: number; count: number };

/** Charcoal sidebar (Smartmap surface-dark) with IBM-BOB's labelled nav; a slide-in drawer on phones. */
export function Sidebar({ courses, active }: { courses: NavCourse[]; active: string | null }) {
  const [open, setOpen] = useState(false);
  useEffect(() => {
    const on = () => setOpen(true);
    const close = () => setOpen(false);
    addEventListener("open-nav", on);
    addEventListener("hashchange", close);
    return () => { removeEventListener("open-nav", on); removeEventListener("hashchange", close); };
  }, []);
  useEffect(() => {
    if (!open) return;
    const esc = (e: KeyboardEvent) => e.key === "Escape" && setOpen(false);
    addEventListener("keydown", esc);
    return () => removeEventListener("keydown", esc);
  }, [open]);
  const body = (
    <>
      <a href="#/" className="logo"><span className="logo-mark" aria-hidden="true">IP</span><span>IITM Practice</span></a>
      <nav className="nav" aria-label="Courses">
        <a href="#/" className={`nav-item ${active === null ? "active" : ""}`}>{Icon.home}<span>Overview</span></a>
        <p className="nav-section">Courses</p>
        {courses.map((c) => (
          <a key={c.id} href={`#/c/${c.id}`} className={`nav-item ${active === c.id ? "active" : ""}`} title={c.full}>
            {Icon.book}<span className="nav-label">{c.name}</span>
            <span className="badge">{Math.round((100 * c.done) / Math.max(1, c.count))}%</span>
          </a>
        ))}
      </nav>
      <div className="side-spacer" />
      <Account />
      <p className="side-foot">Original questions · answers computed and independently re-solved.</p>
    </>
  );
  return (
    <>
      <aside className="sidebar" aria-label="Navigation">{body}</aside>
      {open && (
        <div className="drawer-wrap" role="dialog" aria-modal="true" aria-label="Navigation">
          <div className="drawer-scrim" onClick={() => setOpen(false)} />
          <div className="drawer">
            <button className="icon-btn on-dark close-nav" onClick={() => setOpen(false)} aria-label="Close navigation">{Icon.x}</button>
            {body}
          </div>
        </div>
      )}
    </>
  );
}

export type Cell = { n: number; status: "unvisited" | "seen" | "answered" | "right" | "wrong"; flagged: boolean; current: boolean };

/** Status grid + legend + jump box; used inline in the desktop sidebar and inside the phone drawer. */
export function MapGrid({ cells, onJump, legend, compact }: {
  cells: Cell[]; onJump: (i: number) => void; legend: [Cell["status"] | "flagged", string][]; compact?: boolean;
}) {
  const [jump, setJump] = useState("");
  const ref = useRef<HTMLDivElement>(null);
  const cur = cells.findIndex((c) => c.current);
  useEffect(() => {
    const el = ref.current?.querySelector<HTMLElement>(".cell.current");
    const box = ref.current;
    if (el && box && box.scrollHeight > box.clientHeight) box.scrollTop = el.offsetTop - box.clientHeight / 2;
  }, [cur]);
  return (
    <div className={`mapgrid ${compact ? "compact" : ""}`}>
      <form className="jump" onSubmit={(e) => { e.preventDefault(); const n = Number(jump); if (n >= 1 && n <= cells.length) { onJump(n - 1); setJump(""); } }}>
        <input className="field" inputMode="numeric" placeholder={`Go to 1–${cells.length}`} value={jump} onChange={(e) => setJump(e.target.value)} aria-label="Go to question number" />
        <button className="btn outline small">Go</button>
      </form>
      <div className="legend">
        {legend.map(([st, label]) => <span key={st}><i className={`dot ${st}`} />{label}</span>)}
      </div>
      <div className="cells" data-testid="map" ref={ref}>
        {cells.map((c, i) => (
          <button key={i} className={`cell ${c.status} ${c.current ? "current" : ""}`} onClick={() => onJump(i)} aria-current={c.current || undefined}
            aria-label={`Question ${c.n}, ${c.status}${c.flagged ? ", bookmarked" : ""}`}>
            {c.n}{c.flagged && <span className="cell-flag">{Icon.flag}</span>}
          </button>
        ))}
      </div>
    </div>
  );
}

/** Phone: the map as a bottom sheet. */
export function MapDrawer({ open, onClose, cells, onJump, legend }: {
  open: boolean; onClose: () => void; cells: Cell[]; onJump: (i: number) => void; legend: [Cell["status"] | "flagged", string][];
}) {
  useEffect(() => {
    if (!open) return;
    const esc = (e: KeyboardEvent) => e.key === "Escape" && onClose();
    addEventListener("keydown", esc);
    return () => removeEventListener("keydown", esc);
  }, [open, onClose]);
  if (!open) return null;
  return (
    <div className="scrim" onClick={onClose}>
      <div className="sheet glass" role="dialog" aria-modal="true" aria-label="Question map" onClick={(e) => e.stopPropagation()}>
        <div className="sheet-head">
          <strong>Question map</strong>
          <button className="btn outline small" onClick={onClose} aria-label="Close map">Close</button>
        </div>
        <MapGrid cells={cells} legend={legend} onJump={(i) => { onJump(i); onClose(); }} />
      </div>
    </div>
  );
}

export function Shortcuts({ quiz }: { quiz?: boolean }) {
  const rows: [string, string][] = [["A–D / 1–4", "choose option"], ...(quiz ? [] : [["Enter", "check"], ["H", "hint"]] as [string, string][]), ["← →", "previous / next"], ["F", "bookmark (flag)"]];
  return (
    <details className="shortcuts">
      <summary>Keyboard shortcuts</summary>
      <dl>{rows.map(([k, v]) => <div key={k}><dt><kbd>{k}</kbd></dt><dd>{v}</dd></div>)}</dl>
    </details>
  );
}

/** Sidebar account box: email sign-in link and sync state (a plain note when Supabase is not configured). */
function Account() {
  const c = useCloud();
  const [email, setEmail] = useState("");
  const [sent, setSent] = useState<string | null>(null);
  const [err, setErr] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);
  if (!c.enabled) return <p className="account-note">Progress is saved in this browser.</p>;
  if (!c.ready) return <div className="account"><span className="muted-dark">Loading account…</span></div>;
  if (!c.user) {
    if (sent) {
      return (
        <div className="account">
          <span className="acc-name">Check your email</span>
          <span className="muted-dark">We sent a sign-in link to {sent}. Open it in this browser.</span>
          <button className="link-dark" onClick={() => setSent(null)}>Use a different email</button>
        </div>
      );
    }
    return (
      <form className="account" onSubmit={async (e) => {
        e.preventDefault();
        setBusy(true);
        setErr(null);
        const error = await signIn(email);
        setBusy(false);
        if (error) setErr(error); else setSent(email.trim());
      }}>
        <span className="acc-name">Sync your progress</span>
        <input className="field dark" type="email" required placeholder="you@ds.study.iitm.ac.in" value={email} onChange={(e) => setEmail(e.target.value)} aria-label="Email" />
        <button className="btn google block" disabled={busy} data-testid="sign-in">{busy ? "Sending…" : "Email me a sign-in link"}</button>
        {err && <span className="acc-error">{err}</span>}
      </form>
    );
  }
  const label = { idle: "Signed in", syncing: "Syncing…", synced: "Synced", error: "Sync failed, will retry" }[c.sync];
  return (
    <div className="account signed">
      <span className="avatar" aria-hidden="true">{(c.user.email ?? "?")[0].toUpperCase()}</span>
      <span className="acc-text">
        <span className="acc-name" title={c.user.email ?? ""}>{c.user.email}</span>
        <span className={`acc-sync ${c.sync}`} title={c.error ?? ""}><i />{label}</span>
      </span>
      <button className="icon-btn on-dark" onClick={() => signOut()} aria-label="Sign out" title="Sign out">{Icon.logout}</button>
    </div>
  );
}
