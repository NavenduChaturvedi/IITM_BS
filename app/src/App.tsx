import { useEffect, useMemo, useState } from "react";
import type { Course, Item, Unit } from "./types";
import { gradeNumeric, gradeOptions, sameResult, toUnits } from "./grade";
import { renderMd } from "./render";
import { loadProgress, recordAttempt, resetProgress, type Attempt } from "./progress";
import type { QueryResult } from "./sql";

// sql.js (~1 MB wasm) loads only when a SQL question is run
const runQuery = (schema: string, query: string) => import("./sql").then((m) => m.runQuery(schema, query));

type Route = { course?: string; week?: number | "all" };

function parseHash(): Route {
  const m = location.hash.match(/^#\/c\/([\w-]+)(?:\/w\/(\d+|all))?/);
  if (!m) return {};
  return { course: m[1], week: m[2] === undefined ? undefined : m[2] === "all" ? "all" : Number(m[2]) };
}

function useRoute(): Route {
  const [r, setR] = useState(parseHash);
  useEffect(() => {
    const on = () => setR(parseHash());
    addEventListener("hashchange", on);
    return () => removeEventListener("hashchange", on);
  }, []);
  return r;
}

function useJson<T>(url: string | null): { data: T | null; error: string | null } {
  const [state, set] = useState<{ data: T | null; error: string | null }>({ data: null, error: null });
  useEffect(() => {
    if (!url) return;
    let live = true;
    set({ data: null, error: null });
    fetch(url)
      .then((r) => (r.ok ? r.json() : Promise.reject(new Error(`${r.status} ${url}`))))
      .then((d) => live && set({ data: d, error: null }))
      .catch((e) => live && set({ data: null, error: String(e.message ?? e) }));
    return () => {
      live = false;
    };
  }, [url]);
  return state;
}

const Md = ({ src, className }: { src: string; className?: string }) => (
  <div className={`md ${className ?? ""}`} dangerouslySetInnerHTML={{ __html: renderMd(src) }} />
);

export default function App() {
  const route = useRoute();
  const { data: courses, error } = useJson<Course[]>("./data/courses.json");
  const [progress, setProgress] = useState<Record<string, Attempt>>(loadProgress);
  const course = courses?.find((c) => c.id === route.course);

  return (
    <div className="shell">
      <header className="top">
        <a href="#/" className="brand">IITM Practice</a>
        {course && <a href={`#/c/${course.id}`} className="crumb">{course.name}</a>}
      </header>
      <main>
        {error && <p className="error">Could not load questions: {error}</p>}
        {!courses && !error && <p className="muted">Loading…</p>}
        {courses && !route.course && <Home courses={courses} progress={progress} />}
        {courses && route.course && !course && <p className="error">Unknown course “{route.course}”. <a href="#/">All courses</a></p>}
        {course && route.week === undefined && <CourseView course={course} progress={progress} />}
        {course && route.week !== undefined && (
          <Practice key={`${course.id}/${route.week}`} course={course} week={route.week} progress={progress} onAttempt={(id, ok) => setProgress(recordAttempt(id, ok))}
            onReset={(ids) => { resetProgress(ids); setProgress(loadProgress()); }} />
        )}
      </main>
    </div>
  );
}

function Home({ courses, progress }: { courses: Course[]; progress: Record<string, Attempt> }) {
  const solved = Object.values(progress).filter((a) => a.correct).length;
  return (
    <section>
      <h1>Pick a course</h1>
      <p className="muted">Original practice questions, 15 per week, weighted towards what shows up in exams. {solved > 0 && `You have solved ${solved} so far.`}</p>
      <ul className="cards">
        {courses.map((c) => (
          <li key={c.id}>
            <a className="card" href={`#/c/${c.id}`} data-testid={`course-${c.id}`}>
              <span className="card-title">{c.name}</span>
              <span className="muted">{c.level} · {c.count} questions · {c.weeks.length} weeks</span>
            </a>
          </li>
        ))}
      </ul>
    </section>
  );
}

function CourseView({ course, progress }: { course: Course; progress: Record<string, Attempt> }) {
  const { data: items } = useJson<Item[]>(`./data/${course.id}.json`);
  const doneByWeek = useMemo(() => {
    const m = new Map<number, number>();
    for (const q of items ?? []) if (q.week != null && progress[q.id]?.correct) m.set(q.week, (m.get(q.week) ?? 0) + 1);
    return m;
  }, [items, progress]);
  return (
    <section>
      <h1>{course.name}</h1>
      <p><a className="button" href={`#/c/${course.id}/w/all`}>Practise all weeks</a></p>
      <ul className="weeks">
        {course.weeks.map((w) => {
          const done = doneByWeek.get(w.week) ?? 0;
          return (
            <li key={w.week}>
              <a className="week" href={`#/c/${course.id}/w/${w.week}`} data-testid={`week-${w.week}`}>
                <span className="wk">W{w.week}</span>
                <span className="week-title">{w.title}</span>
                <span className="meter" aria-label={`${done} of ${w.count} solved`}>
                  <span style={{ width: `${(100 * done) / w.count}%` }} />
                </span>
                <span className="muted small">{done}/{w.count}</span>
              </a>
            </li>
          );
        })}
      </ul>
    </section>
  );
}

function Practice({ course, week, progress, onAttempt, onReset }: {
  course: Course; week: number | "all"; progress: Record<string, Attempt>;
  onAttempt: (id: string, ok: boolean) => void; onReset: (ids: string[]) => void;
}) {
  const { data: items, error } = useJson<Item[]>(`./data/${course.id}.json`);
  const [onlyUnsolved, setOnlyUnsolved] = useState(false);
  const [i, setI] = useState(0);
  const units = useMemo(() => {
    const inWeek = (items ?? []).filter((q) => week === "all" || q.week === week);
    return toUnits(inWeek);
  }, [items, week]);
  const shown = useMemo(() => (onlyUnsolved ? units.filter((u) => u.items.some((q) => !progress[q.id]?.correct)) : units), [units, onlyUnsolved]); // eslint-disable-line react-hooks/exhaustive-deps
  useEffect(() => setI(0), [onlyUnsolved]); // course/week changes remount via key
  if (error) return <p className="error">{error}</p>;
  if (!items) return <p className="muted">Loading…</p>;
  const total = units.reduce((n, u) => n + u.items.length, 0);
  const solved = units.reduce((n, u) => n + u.items.filter((q) => progress[q.id]?.correct).length, 0);
  const unit = shown[Math.min(i, shown.length - 1)];
  const title = week === "all" ? "All weeks" : `Week ${week}: ${course.weeks.find((w) => w.week === week)?.title ?? ""}`;
  return (
    <section>
      <h1>{title}</h1>
      <div className="toolbar">
        <span data-testid="score">{solved}/{total} solved</span>
        <label className="toggle"><input type="checkbox" checked={onlyUnsolved} onChange={(e) => setOnlyUnsolved(e.target.checked)} /> Only unsolved</label>
        <button className="link" onClick={() => confirm("Clear your progress for these questions?") && onReset(units.flatMap((u) => u.items.map((q) => q.id)))}>Reset</button>
      </div>
      {!unit ? (
        <p className="done">All solved here. <a href={`#/c/${course.id}`}>Pick another week</a></p>
      ) : (
        <>
          <p className="muted small">Question {Math.min(i, shown.length - 1) + 1} of {shown.length}</p>
          <UnitView key={unit.items[0].id} unit={unit} progress={progress} onAttempt={onAttempt} />
          <nav className="pager">
            <button disabled={i === 0} onClick={() => setI(i - 1)}>← Previous</button>
            <button disabled={i >= shown.length - 1} onClick={() => setI(i + 1)} data-testid="next">Next →</button>
          </nav>
        </>
      )}
    </section>
  );
}

function UnitView({ unit, progress, onAttempt }: { unit: Unit; progress: Record<string, Attempt>; onAttempt: (id: string, ok: boolean) => void }) {
  return (
    <article className="unit">
      {unit.parent && <Md src={unit.parent.stem_md} className="shared" />}
      {unit.items.map((q, k) => (
        <QuestionView key={q.id} q={q} label={unit.parent ? `Part ${k + 1}` : null} solvedBefore={!!progress[q.id]?.correct} onAttempt={onAttempt} />
      ))}
    </article>
  );
}

type Verdict = "right" | "wrong" | null;

function QuestionView({ q, label, solvedBefore, onAttempt }: { q: Item; label: string | null; solvedBefore: boolean; onAttempt: (id: string, ok: boolean) => void }) {
  const [sel, setSel] = useState<string[]>([]);
  const [text, setText] = useState("");
  const [verdict, setVerdict] = useState<Verdict>(null);
  const [showHint, setShowHint] = useState(false);
  const [reveal, setReveal] = useState(false);
  const [sqlOut, setSqlOut] = useState<QueryResult | string | null>(null);
  const [busy, setBusy] = useState(false);
  const locked = verdict === "right" || reveal;

  async function check() {
    let ok = false;
    if (q.answer.type === "options") ok = gradeOptions(q, sel);
    else if (q.answer.type === "numeric") ok = gradeNumeric(q, text);
    else if (q.answer.type === "sql") {
      setBusy(true);
      try {
        const [mine, ref] = await Promise.all([runQuery(q.answer.schema_id, text), runQuery(q.answer.schema_id, q.answer.reference_query)]);
        setSqlOut(mine);
        ok = sameResult(mine.rows, ref.rows, q.answer.order_matters ?? false);
      } catch (e) {
        setSqlOut(String((e as Error).message ?? e));
      } finally {
        setBusy(false);
      }
    }
    setVerdict(ok ? "right" : "wrong");
    onAttempt(q.id, ok);
  }

  async function runSql() {
    if (q.answer.type !== "sql") return;
    setBusy(true);
    try {
      setSqlOut(await runQuery(q.answer.schema_id, text));
    } catch (e) {
      setSqlOut(String((e as Error).message ?? e));
    } finally {
      setBusy(false);
    }
  }

  const empty = q.answer.type === "options" ? sel.length === 0 : text.trim() === "";
  const key = q.answer.type === "options" ? new Set(q.answer.option_ids) : null;

  return (
    <div className={`question ${verdict ?? ""}`} data-testid={`q-${q.kind}`} data-qid={q.id}>
      <div className="qhead">
        {label && <strong>{label}</strong>}
        <span className={`tag ${q.difficulty ?? ""}`}>{q.difficulty}</span>
        <span className="tag">{q.kind === "msq" ? "select all that apply" : q.kind === "nat" ? "numeric answer" : q.kind === "sql" ? "write a query" : "one answer"}</span>
        {solvedBefore && <span className="tag ok">solved before</span>}
      </div>
      <Md src={q.stem_md} />

      {q.options && (
        <div className="options" role={q.kind === "msq" ? "group" : "radiogroup"}>
          {q.options.map((o) => {
            const on = sel.includes(o.id);
            const mark = reveal && key ? (key.has(o.id) ? "key" : on ? "miss" : "") : "";
            return (
              <label key={o.id} className={`option ${on ? "on" : ""} ${mark}`}>
                <input type={q.kind === "msq" ? "checkbox" : "radio"} name={q.id} checked={on} disabled={locked}
                  onChange={() => { setVerdict(null); setSel(q.kind === "msq" ? (on ? sel.filter((s) => s !== o.id) : [...sel, o.id]) : [o.id]); }} />
                <Md src={o.text_md} className="opt-text" />
              </label>
            );
          })}
        </div>
      )}

      {q.answer.type === "numeric" && (
        <input className="num" inputMode="decimal" placeholder="Your answer" value={text} disabled={locked} aria-label="Numeric answer"
          onChange={(e) => { setVerdict(null); setText(e.target.value); }} onKeyDown={(e) => e.key === "Enter" && !empty && check()} />
      )}

      {q.answer.type === "sql" && (
        <>
          <textarea className="sql" rows={5} spellCheck={false} placeholder="SELECT …" value={text} disabled={locked} aria-label="SQL query"
            onChange={(e) => { setVerdict(null); setText(e.target.value); }} />
          <button className="secondary" onClick={runSql} disabled={busy || empty}>Run</button>
          {sqlOut && <SqlTable out={sqlOut} />}
        </>
      )}

      <div className="actions">
        {!locked && <button onClick={check} disabled={empty || busy} data-testid="check">Check</button>}
        {q.hint_md && !locked && <button className="secondary" onClick={() => setShowHint(!showHint)}>{showHint ? "Hide hint" : "Hint"}</button>}
        {verdict === "wrong" && !reveal && <button className="secondary" onClick={() => setReveal(true)} data-testid="reveal">Show solution</button>}
      </div>
      {showHint && q.hint_md && !locked && <Md src={q.hint_md} className="hint" />}
      {verdict && <p className={`verdict ${verdict}`} data-testid="verdict">{verdict === "right" ? "Correct" : reveal ? "Solution" : "Not quite. Try again, take a hint, or see the solution."}</p>}
      {(verdict === "right" || reveal) && (
        <div className="solution">
          {q.answer.type === "numeric" && <p><strong>Answer:</strong> {q.answer.value}</p>}
          {q.answer.type === "sql" && <p><strong>One correct query:</strong> <code>{q.answer.reference_query}</code></p>}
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
        <tbody>{out.rows.slice(0, 50).map((r, i) => <tr key={i}>{r.map((v, j) => <td key={j}>{v === null ? "NULL" : String(v)}</td>)}</tr>)}</tbody>
      </table>
    </div>
  );
}
