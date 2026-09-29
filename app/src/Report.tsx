/** "Report a problem" on a question (A5, D47): reason + optional note, sent to the insert-only reports table. */
import { useState } from "react";
import { cloudEnabled, fileReport } from "./cloud";
import type { Report as R } from "./supabase";
import type { Item } from "./types";

const REASONS: { id: R["reason"]; label: string }[] = [
  { id: "wrong_answer", label: "Answer is wrong" },
  { id: "unclear", label: "Question is unclear" },
  { id: "display", label: "Looks broken" },
  { id: "other", label: "Something else" },
];
const KEY = "iitm.reported";
/** the course is in the route (#/c/<course>/...); item ids are unique across courses anyway */
const courseFromUrl = () => location.hash.match(/^#\/c\/([\w-]+)/)?.[1] ?? "unknown";

function reported(): Set<string> {
  try { return new Set(JSON.parse(localStorage.getItem(KEY) ?? "[]") as string[]); } catch { return new Set(); }
}
function remember(id: string) {
  try { localStorage.setItem(KEY, JSON.stringify([...reported().add(id)].slice(-500))); } catch { /* private mode: fine */ }
}

export function ReportButton({ open, onToggle, done }: { open: boolean; onToggle: () => void; done: boolean }) {
  if (!cloudEnabled) return null;
  return (
    <button className={`flag report ${open ? "on" : ""}`} onClick={onToggle} aria-expanded={open} aria-label="Report a problem with this question"
      title={done ? "You reported this question" : "Report a problem"} data-testid="report-toggle">
      <svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true">
        <path d="M5 21V4M5 4h11l-2 4 2 4H5" fill={done ? "currentColor" : "none"} stroke="currentColor" strokeWidth="1.8" strokeLinejoin="round" strokeLinecap="round" />
      </svg>
    </button>
  );
}

export function useReported(id: string) {
  const [done, setDone] = useState(() => reported().has(id));
  return { done, mark: () => { remember(id); setDone(true); } };
}

export function ReportBox({ q, onClose, onSent }: { q: Item; onClose: () => void; onSent: () => void }) {
  const [reason, setReason] = useState<R["reason"] | null>(null);
  const [note, setNote] = useState("");
  const [state, setState] = useState<"idle" | "sending" | "sent">("idle");
  const [err, setErr] = useState<string | null>(null);

  async function send() {
    if (!reason) return;
    setState("sending");
    setErr(null);
    const e = await fileReport({ item_id: q.id, subject: courseFromUrl(), reason, note: note.trim().slice(0, 1000) || null });
    if (e) { setErr(e); setState("idle"); return; }
    setState("sent");
    onSent();
  }

  if (state === "sent") {
    return (
      <div className="report-box" role="status" data-testid="report-sent">
        <p className="report-thanks">Thanks, reported. It gets checked and the question fixed or removed.</p>
        <button className="btn outline small" onClick={onClose}>Close</button>
      </div>
    );
  }
  return (
    <div className="report-box" data-testid="report-box">
      <p className="report-title">What's wrong with this question?</p>
      <div className="seg report-reasons" role="radiogroup" aria-label="Problem type">
        {REASONS.map((r) => (
          <button key={r.id} role="radio" aria-checked={reason === r.id} className={reason === r.id ? "on" : ""} onClick={() => setReason(r.id)}>{r.label}</button>
        ))}
      </div>
      <textarea className="field" rows={2} maxLength={1000} value={note} onChange={(e) => setNote(e.target.value)}
        placeholder={reason === "wrong_answer" ? "What answer do you get, and how? (optional)" : "Details (optional)"} aria-label="Details" />
      {err && <p className="terr">Could not send: {err}</p>}
      <div className="report-actions">
        <button className="btn primary small" onClick={send} disabled={!reason || state === "sending"} data-testid="report-send">{state === "sending" ? "Sending…" : "Send report"}</button>
        <button className="btn outline small" onClick={onClose}>Cancel</button>
      </div>
    </div>
  );
}
