import { useEffect, useMemo, useRef, useState } from "react";
import { gradeResponse, isEmpty } from "./answer";
import { Icon, MapDrawer, MapGrid, PageHead, Shortcuts, TopBar, type Cell } from "./Chrome";
import { toUnits } from "./grade";
import { fmtTime, seededShuffle, useElapsed, useJson, useKeys, useStore, useWide } from "./hooks";
import { Md } from "./Md";
import { useItems } from "./items";
import { Question } from "./Question";
import { store, streak } from "./store";
import { emptyResponse, unitName, type Course, type Item, type Response, type Unit } from "./types";

/** Pick whole units (a comprehension group counts as its parts) until at least n questions. */
export function pickUnits(all: Unit[], n: number, seed: number): Unit[] {
  const out: Unit[] = [];
  let count = 0;
  for (const u of seededShuffle(all, seed)) {
    if (count >= n) break;
    out.push(u);
    count += u.items.length;
  }
  return out;
}

export function Quiz({ course, scope, n, seed }: { course: Course; scope: number | "all"; n: number; seed: number }) {
  const s = useStore();
  const { data: items, error } = useItems(course.id);
  const units = useMemo(() => pickUnits(toUnits((items ?? []).filter((q) => scope === "all" || q.week === scope)), n, seed), [items, scope, n, seed]);
  const qs = useMemo(() => units.flatMap((u) => u.items), [units]);
  const [responses, setResponses] = useState<Record<string, Response>>({});
  const [i, setI] = useState(0);
  const [visited, setVisited] = useState<Set<number>>(new Set([0]));
  const [times, setTimes] = useState<number[]>([]);
  const [results, setResults] = useState<Record<string, boolean> | null>(null);
  const [grading, setGrading] = useState(false);
  const [mapOpen, setMapOpen] = useState(false);
  const started = useRef(Date.now());
  const enteredAt = useRef(Date.now());
  const [endedAt, setEndedAt] = useState<number | null>(null);
  const elapsed = useElapsed(started.current, endedAt);
  const wide = useWide();

  useEffect(() => { started.current = Date.now(); enteredAt.current = Date.now(); }, [items]);

  function leave(from: number): number[] {
    const t = times.slice();
    t[from] = (t[from] ?? 0) + (Date.now() - enteredAt.current);
    enteredAt.current = Date.now();
    setTimes(t);
    return t;
  }
  function go(to: number) {
    if (to === i || to < 0 || to >= units.length) return;
    leave(i);
    setI(to);
    setVisited((v) => new Set(v).add(to));
  }

  useKeys({ ArrowRight: () => go(i + 1), ArrowLeft: () => go(i - 1), m: () => !wide && setMapOpen(true) }, !results);

  const answered = (u: Unit) => u.items.every((q) => !isEmpty(q, responses[q.id] ?? emptyResponse()));
  const unanswered = qs.filter((q) => isEmpty(q, responses[q.id] ?? emptyResponse())).length;

  async function submit() {
    if (unanswered && !confirm(`${unanswered} question${unanswered > 1 ? "s are" : " is"} unanswered. Submit anyway?`)) return;
    const t = leave(i);
    setGrading(true);
    const graded: Record<string, boolean> = {};
    for (const q of qs) graded[q.id] = await gradeResponse(q, responses[q.id] ?? emptyResponse());
    units.forEach((u, k) => {
      for (const q of u.items) if (!isEmpty(q, responses[q.id] ?? emptyResponse())) store.record(q.id, graded[q.id], (t[k] ?? 0) / u.items.length);
    });
    setEndedAt(Date.now());
    setResults(graded);
    setGrading(false);
    window.scrollTo(0, 0);
  }

  const scopeLabel = scope === "all" ? `All ${unitName(course).toLowerCase()}s` : `${unitName(course)} ${scope}`;
  const crumbs = [{ href: `#/c/${course.id}`, label: course.name }, { href: location.hash, label: results ? "Quiz results" : "Timed quiz" }];
  if (error) return <><TopBar crumbs={crumbs} streak={streak(s.days)} /><main className="page"><p className="error">{error}</p></main></>;
  if (!items) return <><TopBar crumbs={crumbs} streak={streak(s.days)} /><main className="page"><div className="skeleton" /></main></>;

  const doneCount = results ? qs.filter((q) => results[q.id]).length : qs.length - unanswered;
  const session = { pct: qs.length ? (100 * doneCount) / qs.length : 0, done: doneCount, total: qs.length, elapsed };

  if (results) {
    return (
      <>
        <TopBar crumbs={crumbs} streak={streak(s.days)} session={{ ...session, doneLabel: "correct" }} />
        <Results course={course} units={units} responses={responses} results={results} times={times} total={endedAt! - started.current}
          again={`#/c/${course.id}/quiz/${scope}/${n}/${(seed * 7 + 13) % 1_000_003}`} flags={s.flags} />
      </>
    );
  }

  const unit = units[i];
  const cells: Cell[] = units.map((u, k) => ({
    n: k + 1, status: answered(u) ? "answered" : visited.has(k) ? "seen" : "unvisited", flagged: u.items.some((q) => s.flags[q.id]), current: k === i,
  }));
  return (
    <>
      <TopBar crumbs={crumbs} streak={streak(s.days)} session={{ ...session, done: qs.length - unanswered, doneLabel: "answered" }} />
      <main className="page wide">
        <PageHead title="Timed quiz" sub={`${course.name} · ${scopeLabel} · ${qs.length} questions · no feedback until you submit`} />
        <div className="layout">
          <div className="main-col">
            <div className="toolbar">
              <span className="muted small counter">Question {i + 1} of {units.length}</span>
              <span className="grow" />
              {!wide && <button className="btn outline small" onClick={() => setMapOpen(true)} data-testid="open-map">{Icon.grid} Map</button>}
              {!wide && <button className="btn primary small" onClick={submit} disabled={grading} data-testid="submit">{grading ? "Grading…" : "Submit"}</button>}
            </div>
            {unit && (
              <article className="unit" key={unit.items[0].id} tabIndex={-1} ref={focusOnMount} aria-label="Question">
                {unit.parent && <Md src={unit.parent.stem_md} className="shared panel" />}
                {unit.items.map((q, k) => (
                  <Question key={q.id} q={q} mode="quiz" label={unit.parent ? `Part ${k + 1}` : null} flagged={!!s.flags[q.id]} onFlag={() => store.toggleFlag(q.id)}
                    keys={unit.items.length === 1} response={responses[q.id]} onResponse={(r) => setResponses((m) => ({ ...m, [q.id]: r }))} />
                ))}
              </article>
            )}
            <nav className="pager">
              <button className="btn outline" disabled={i === 0} onClick={() => go(i - 1)}>← Previous</button>
              {i < units.length - 1
                ? <button className="btn primary" onClick={() => go(i + 1)} data-testid="next">Next →</button>
                : <button className="btn primary" onClick={submit} disabled={grading}>Finish</button>}
            </nav>
          </div>
          {wide && (
            <aside className="side" aria-label="Quiz">
              <div className="panel side-card">
                <div className="side-stats">
                  <div><span className="stat-n mono">{fmtTime(elapsed)}</span><span className="muted small">elapsed</span></div>
                  <div><span className="stat-n">{qs.length - unanswered}<span className="muted">/{qs.length}</span></span><span className="muted small">answered</span></div>
                </div>
                <button className="btn primary block" onClick={submit} disabled={grading} data-testid="submit">{grading ? "Grading…" : "Submit quiz"}</button>
                <MapGrid cells={cells} onJump={go} compact legend={QLEGEND} />
                <Shortcuts quiz />
              </div>
            </aside>
          )}
        </div>
      </main>
      <MapDrawer open={mapOpen} onClose={() => setMapOpen(false)} cells={cells} onJump={go}
        legend={QLEGEND} />
    </>
  );
}

const QLEGEND: [Cell["status"] | "flagged", string][] = [["unvisited", "Not seen"], ["seen", "Seen"], ["answered", "Answered"], ["flagged", "Bookmarked"]];

type Review = "all" | "incorrect" | "flagged";

function Results({ course, units, responses, results, times, total, again, flags }: {
  course: Course; units: Unit[]; responses: Record<string, Response>; results: Record<string, boolean>; times: number[]; total: number; again: string; flags: Record<string, true>;
}) {
  const [review, setReview] = useState<Review>("incorrect");
  const qs = units.flatMap((u) => u.items);
  const right = qs.filter((q) => results[q.id]).length;
  const pct = qs.length ? Math.round((100 * right) / qs.length) : 0;

  const byTopic = useMemo(() => {
    const m = new Map<string, { right: number; total: number }>();
    for (const q of qs) for (const t of q.topic_ids.slice(0, 1)) {
      const e = m.get(t) ?? { right: 0, total: 0 };
      e.total++;
      if (results[q.id]) e.right++;
      m.set(t, e);
    }
    return [...m.entries()].sort((a, b) => a[1].right / a[1].total - b[1].right / b[1].total || b[1].total - a[1].total);
  }, [qs, results]);
  const maxT = Math.max(1, ...times.filter(Boolean));

  const shown = units.map((u, k) => ({ u, k })).filter(({ u }) =>
    review === "all" ? true : review === "flagged" ? u.items.some((q) => flags[q.id]) : u.items.some((q) => !results[q.id]));

  return (
    <main className="page results">
      <PageHead title="Quiz results" sub={`${course.name} · ${units.length} screens, ${qs.length} questions`} />
      <section className="panel summary" data-testid="results">
        <Ring pct={pct} />
        <div className="summary-stats">
          <p className="big">{right} <span className="muted">of {qs.length} correct</span></p>
          <p className="muted">{Icon.clock} {fmtTime(total)} total · {fmtTime(total / Math.max(1, units.length))} per question</p>
          <div className="actions">
            <a className="btn primary" href={again}>New quiz</a>
            <a className="btn outline" href={`#/c/${course.id}`}>Back to course</a>
          </div>
        </div>
      </section>

      <div className="dash">
      <section className="panel">
        <h2>Accuracy by topic</h2>
        <ul className="topics">
          {byTopic.map(([t, e]) => {
            const p = Math.round((100 * e.right) / e.total);
            return (
              <li key={t}>
                <span className="topic-name">{course.topics[t] ?? t}</span>
                <span className="bar small"><span className={p >= 70 ? "good" : p >= 40 ? "mid" : "bad"} style={{ width: `${Math.max(p, 3)}%` }} /></span>
                <span className="muted small mono">{e.right}/{e.total}</span>
              </li>
            );
          })}
        </ul>
      </section>

      <section className="panel">
        <h2>Time per question</h2>
        <ul className="times">
          {units.map((u, k) => {
            const ok = u.items.every((q) => results[q.id]);
            return (
              <li key={k}>
                <span className="mono small">Q{k + 1}</span>
                <span className="bar small"><span className={ok ? "good" : "bad"} style={{ width: `${Math.max(3, (100 * (times[k] ?? 0)) / maxT)}%` }} /></span>
                <span className="muted small mono">{fmtTime(times[k] ?? 0)}</span>
              </li>
            );
          })}
        </ul>
      </section>
      </div>

      <section>
        <div className="toolbar">
          <h2 className="grow">Review</h2>
          <div className="seg" role="tablist" aria-label="Review filter">
            {([["incorrect", "Incorrect only"], ["all", "All"], ["flagged", "Bookmarked"]] as [Review, string][]).map(([f, l]) => (
              <button key={f} role="tab" aria-selected={review === f} className={review === f ? "on" : ""} onClick={() => setReview(f)}>{l}</button>
            ))}
          </div>
        </div>
        {shown.length === 0 && <p className="muted">{review === "incorrect" ? "Nothing wrong. Clean sweep." : "Nothing here."}</p>}
        {shown.map(({ u, k }) => (
          <article className="unit review" key={u.items[0].id}>
            <p className="muted small">Question {k + 1}</p>
            {u.parent && <Md src={u.parent.stem_md} className="shared panel" />}
            {u.items.map((q, j) => (
              <Question key={q.id} q={q} mode="review" label={u.parent ? `Part ${j + 1}` : null} flagged={!!flags[q.id]} onFlag={() => store.toggleFlag(q.id)}
                response={responses[q.id]} correct={results[q.id]} />
            ))}
          </article>
        ))}
      </section>
    </main>
  );
}

function Ring({ pct }: { pct: number }) {
  const r = 42, c = 2 * Math.PI * r;
  return (
    <svg className="ring" viewBox="0 0 100 100" role="img" aria-label={`${pct}% correct`}>
      <circle cx="50" cy="50" r={r} className="ring-track" />
      <circle cx="50" cy="50" r={r} className={`ring-val ${pct >= 70 ? "good" : pct >= 40 ? "mid" : "bad"}`} strokeDasharray={`${(c * pct) / 100} ${c}`} transform="rotate(-90 50 50)" />
      <text x="50" y="56" textAnchor="middle" className="ring-text">{pct}%</text>
    </svg>
  );
}

/** Move keyboard focus to a newly shown question, so Enter checks it instead of re-pressing the Next button. */
function focusOnMount(el: HTMLElement | null) {
  if (el && document.activeElement?.closest?.(".pager, .cells, .side")) el.focus({ preventScroll: true });
}
