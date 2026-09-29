import { useState } from "react";
import { codeStub, gradeResponse, isEmpty, LETTERS, runQuery } from "./answer";
import type { TestResult } from "./pyrun";
import { useKeys } from "./hooks";
import { Md } from "./Md";
import { ReportBox, ReportButton, useReported } from "./Report";
import type { QueryResult } from "./sql";
import { emptyResponse, type Item, type Response } from "./types";

export type Mode = "practice" | "quiz" | "review";

type Props = {
  q: Item;
  label: string | null;
  mode: Mode;
  flagged: boolean;
  onFlag: () => void;
  /** practice: called after each check */
  onGraded?: (ok: boolean) => void;
  solvedBefore?: boolean;
  /** quiz / review: controlled response */
  response?: Response;
  onResponse?: (r: Response) => void;
  /** review: result of grading */
  correct?: boolean;
  /** this card owns the keyboard shortcuts (only one card per screen should) */
  keys?: boolean;
};

const KIND_LABEL: Record<string, string> = { mcq: "single choice", msq: "select all that apply", nat: "numeric answer", sql: "write a query", code_python: "write a function" };

export function Question({ q, label, mode, flagged, onFlag, onGraded, solvedBefore, response, onResponse, correct, keys }: Props) {
  const isCode = q.answer.type === "code";
  const [own, setOwn] = useState<Response>(() => (isCode ? { sel: [], text: codeStub(q) } : emptyResponse()));
  const r0 = mode === "practice" ? own : (response ?? emptyResponse());
  const r = isCode && !r0.text ? { ...r0, text: codeStub(q) } : r0;
  const [runOut, setRunOut] = useState<TestResult[] | null>(null);
  const setR = (next: Response) => (mode === "practice" ? setOwn(next) : onResponse?.(next));

  const [verdict, setVerdict] = useState<"right" | "wrong" | null>(null);
  const [reveal, setReveal] = useState(false);
  const [hint, setHint] = useState(false);
  const [busy, setBusy] = useState(false);
  const [sqlOut, setSqlOut] = useState<QueryResult | string | null>(null);
  const [reporting, setReporting] = useState(false);
  const rep = useReported(q.id);

  const shownVerdict = mode === "review" ? (correct ? "right" : "wrong") : verdict;
  const showSolution = mode === "review" || verdict === "right" || reveal;
  const locked = mode === "review" || (mode === "practice" && showSolution);
  const key = q.answer.type === "options" ? new Set(q.answer.option_ids) : null;

  const pick = (i: number) => {
    const o = q.options?.[i];
    if (!o) return;
    const on = r.sel.includes(o.id);
    edit({ ...r, sel: q.kind === "msq" ? (on ? r.sel.filter((x) => x !== o.id) : [...r.sel, o.id]) : [o.id] });
  };
  const km: Record<string, () => void> = { f: onFlag };
  if (q.options && !locked) q.options.forEach((_, i) => { km[LETTERS[i].toLowerCase()] = () => pick(i); km[String(i + 1)] = () => pick(i); });
  if (mode === "practice" && !locked) {
    km.Enter = () => { if (!isEmpty(q, r) && !busy) check(); };
    if (q.hint_md) km.h = () => setHint((h) => !h);
  }
  useKeys(km, !!keys && mode !== "review");

  function edit(next: Response) {
    if (locked) return;
    if (mode === "practice") setVerdict(null);
    setR(next);
  }

  async function runCode() {
    if (q.answer.type !== "code") return;
    setBusy(true);
    const { runPython } = await import("./pyrun");
    setRunOut(await runPython(r.text, q.answer.tests));
    setBusy(false);
  }

  async function check() {
    setBusy(true);
    if (q.answer.type === "code") {
      const { runPython } = await import("./pyrun");
      const res = await runPython(r.text, q.answer.tests);
      setRunOut(res);
      setBusy(false);
      const ok = res.length > 0 && res.every((t) => t.ok);
      setVerdict(ok ? "right" : "wrong");
      onGraded?.(ok);
      return;
    }
    const ok = await gradeResponse(q, r);
    if (q.answer.type === "sql") await runSql();
    setBusy(false);
    setVerdict(ok ? "right" : "wrong");
    onGraded?.(ok);
  }

  async function runSql() {
    if (q.answer.type !== "sql") return;
    try {
      setSqlOut(await runQuery(q.answer.schema_id, r.text));
    } catch (e) {
      setSqlOut(String((e as Error).message ?? e));
    }
  }

  return (
    <div className={`qcard ${shownVerdict ?? ""}`} data-testid={`q-${q.kind}`} data-qid={q.id}>
      <div className="qhead">
        {label && <span className="part">{label}</span>}
        <span className={`status ${q.difficulty === "easy" ? "sage" : q.difficulty === "hard" ? "coral" : "amber"}`}><i />{q.difficulty}</span>
        <span className="status neutral">{q.answer.type === "code" && q.answer.mode === "io" ? "read input, print output" : KIND_LABEL[q.kind] ?? q.kind}</span>
        {solvedBefore && mode === "practice" && <span className="status sage"><i />solved before</span>}
        <button className={`flag ${flagged ? "on" : ""}`} onClick={onFlag} aria-pressed={flagged} aria-label={flagged ? "Remove bookmark" : "Bookmark question"} title="Bookmark">
          <svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true"><path d="M6 3h12v18l-6-4-6 4z" fill={flagged ? "currentColor" : "none"} stroke="currentColor" strokeWidth="1.8" strokeLinejoin="round" /></svg>
        </button>
        {mode !== "review" && <ReportButton open={reporting} onToggle={() => setReporting((v) => !v)} done={rep.done} />}
      </div>
      {reporting && <ReportBox q={q} onClose={() => setReporting(false)} onSent={rep.mark} />}
      <Md src={q.stem_md} />

      {q.options && (
        <div className="options" role={q.kind === "msq" ? "group" : "radiogroup"}>
          {q.options.map((o, i) => {
            const on = r.sel.includes(o.id);
            const mark = showSolution && key ? (key.has(o.id) ? "key" : on ? "miss" : "") : "";
            return (
              <label key={o.id} className={`option ${on ? "on" : ""} ${mark} ${locked ? "locked" : ""}`}>
                <input className="sr" type={q.kind === "msq" ? "checkbox" : "radio"} name={`${mode}-${q.id}`} checked={on} disabled={locked}
                  onChange={() => pick(i)} />
                <span className={`letter ${q.kind === "msq" ? "square" : ""}`} aria-hidden="true">{LETTERS[i]}</span>
                <Md src={o.text_md} className="opt-text" />
              </label>
            );
          })}
        </div>
      )}

      {q.answer.type === "numeric" && (
        <input className="field num" inputMode="decimal" placeholder="Your answer" value={r.text} disabled={locked} aria-label="Numeric answer"
          onChange={(e) => edit({ ...r, text: e.target.value })} onKeyDown={(e) => e.key === "Enter" && mode === "practice" && !isEmpty(q, r) && check()} />
      )}

      {q.answer.type === "sql" && (
        <>
          <textarea className="field sql" rows={5} spellCheck={false} placeholder="SELECT …" value={r.text} disabled={locked} aria-label="SQL query"
            onChange={(e) => edit({ ...r, text: e.target.value })} />
          {!locked && <button className="btn outline small" onClick={runSql} disabled={isEmpty(q, r)}>Run query</button>}
          {sqlOut && <SqlTable out={sqlOut} />}
        </>
      )}

      {isCode && (
        <>
          <textarea className="field code" rows={Math.max(8, r.text.split("\n").length + 2)} spellCheck={false} value={r.text} disabled={locked}
            aria-label="Python code" data-testid="code-editor"
            onChange={(e) => edit({ ...r, text: e.target.value })}
            onKeyDown={(e) => {
              if (e.key !== "Tab" || e.shiftKey) return;
              e.preventDefault(); // Tab indents instead of leaving the editor
              const t = e.currentTarget, a = t.selectionStart, b = t.selectionEnd;
              const next = r.text.slice(0, a) + "    " + r.text.slice(b);
              edit({ ...r, text: next });
              requestAnimationFrame(() => { t.selectionStart = t.selectionEnd = a + 4; });
            }} />
          {!locked && mode !== "practice" && <button className="btn outline small" onClick={runCode} disabled={busy}>{busy ? "Running…" : "Run tests"}</button>}
          {runOut && <TestList results={runOut} />}
          {busy && !runOut && <p className="muted small">Starting Python (first run downloads about 12 MB)…</p>}
        </>
      )}

      {mode === "practice" && (
        <div className="actions">
          {!locked && <button className="btn primary" onClick={check} disabled={isEmpty(q, r) || busy} data-testid="check">{busy ? (isCode ? "Running…" : "Checking…") : isCode ? "Run tests" : "Check"}</button>}
          {q.hint_md && !locked && <button className="btn outline" onClick={() => setHint(!hint)}>{hint ? "Hide hint" : "Hint"}</button>}
          {verdict === "wrong" && !reveal && <button className="btn outline" onClick={() => setReveal(true)} data-testid="reveal">Show solution</button>}
        </div>
      )}
      {hint && q.hint_md && !locked && <Md src={q.hint_md} className="hint" />}

      {shownVerdict && (
        <p className={`verdict ${shownVerdict}`} data-testid="verdict">
          {shownVerdict === "right" ? "Correct" : mode === "review" ? (isEmpty(q, r) ? "Not answered" : "Incorrect") : reveal ? "Solution" : "Not quite. Try again, take a hint, or see the solution."}
        </p>
      )}
      {showSolution && (
        <div className="solution">
          {mode === "review" && q.answer.type !== "options" && q.answer.type !== "code" && !isEmpty(q, r) && <p className="muted"><strong>Your answer:</strong> <code>{r.text}</code></p>}
          {q.answer.type === "numeric" && <p><strong>Answer:</strong> {q.answer.value}</p>}
          {q.answer.type === "sql" && <p><strong>One correct query:</strong> <code>{q.answer.reference_query}</code></p>}
          {q.answer.type === "code" && <><p><strong>Reference solution</strong> (from the bank; yours can differ):</p><pre className="code-block"><code>{q.answer.reference_solution}</code></pre></>}
          {q.explanation_md && <Md src={q.explanation_md} />}
          {q.trap && <p className="trap"><strong>Common trap:</strong> {q.trap}</p>}
        </div>
      )}
    </div>
  );
}

function SqlTable({ out }: { out: QueryResult | string }) {
  if (typeof out === "string") return <p className="error small">{out}</p>;
  if (!out.columns.length) return <p className="muted small">No rows.</p>;
  return (
    <div className="table-wrap">
      <table>
        <thead><tr>{out.columns.map((c, i) => <th key={i}>{c}</th>)}</tr></thead>
        <tbody>{out.rows.slice(0, 50).map((row, i) => <tr key={i}>{row.map((v, j) => <td key={j}>{v === null ? "NULL" : String(v)}</td>)}</tr>)}</tbody>
      </table>
    </div>
  );
}

function TestList({ results }: { results: TestResult[] }) {
  const passed = results.filter((t) => t.ok).length;
  return (
    <div className="tests" data-testid="test-results">
      <p className={`tests-head ${passed === results.length ? "ok" : "bad"}`}>{passed}/{results.length} tests passed</p>
      <ul>
        {results.map((t, i) => t.stdin !== undefined ? (
          <li key={i} className={`io ${t.ok ? "ok" : "bad"}`}>
            <span className="tmark">{t.ok ? "✓" : "✗"}</span>
            <div className="io-grid">
              <div><span className="io-label">Input</span><pre>{t.stdin.replace(/\n$/, "")}</pre></div>
              <div><span className="io-label">Expected</span><pre>{t.expected}</pre></div>
              {!t.ok && <div><span className="io-label">Your output</span><pre>{t.got || "(nothing printed)"}</pre></div>}
              {t.error && <span className="terr">{t.error}</span>}
            </div>
          </li>
        ) : (
          <li key={i} className={t.ok ? "ok" : "bad"}>
            <span className="tmark">{t.ok ? "✓" : "✗"}</span>
            <span className="mono small">
              {t.args !== undefined && <>f{t.args.endsWith(",)") ? t.args.replace(/,\)$/, ")") : t.args}</>}
              {t.expected !== undefined && <> → expected <b>{t.expected}</b></>}
              {t.got !== undefined && !t.ok && <>, got <b>{t.got}</b></>}
              {t.error && <span className="terr">{t.error}</span>}
            </span>
          </li>
        ))}
      </ul>
    </div>
  );
}
