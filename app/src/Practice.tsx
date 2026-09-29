import { useEffect, useMemo, useRef, useState } from "react";
import { Icon, MapDrawer, MapGrid, PageHead, Shortcuts, TopBar, type Cell } from "./Chrome";
import { toUnits } from "./grade";
import { fmtTime, useElapsed, useJson, useKeys, useStore, useWide } from "./hooks";
import { Md } from "./Md";
import { useItems } from "./items";
import { Question } from "./Question";
import { isDue } from "./srs";
import { store, streak, today, type State } from "./store";
import { unitName, type Course, type Item, type Unit } from "./types";

type Filter = "all" | "unsolved" | "incorrect" | "flagged";
const LEGEND: [Cell["status"] | "flagged", string][] = [["unvisited", "Not seen"], ["seen", "Seen"], ["right", "Solved"], ["wrong", "Incorrect"], ["flagged", "Bookmarked"]];
const FILTERS: [Filter, string][] = [["all", "All"], ["unsolved", "Unsolved"], ["incorrect", "Incorrect"], ["flagged", "Bookmarked"]];

function matches(u: Unit, f: Filter, s: State) {
  if (f === "all") return true;
  if (f === "flagged") return u.items.some((q) => s.flags[q.id]);
  if (f === "unsolved") return u.items.some((q) => !s.attempts[q.id]?.correct);
  return u.items.some((q) => (s.attempts[q.id]?.wrong ?? 0) > 0 && !s.attempts[q.id]?.correct);
}

export function unitStatus(u: Unit, s: State, seen: boolean): Cell["status"] {
  if (u.items.every((q) => s.attempts[q.id]?.correct)) return "right";
  if (u.items.some((q) => (s.attempts[q.id]?.wrong ?? 0) > 0)) return "wrong";
  return seen ? "seen" : "unvisited";
}

export function Practice({ course, week }: { course: Course; week: number | "all" | "due" }) {
  const s = useStore();
  const { data: items, error } = useItems(course.id);
  // "due" is a snapshot taken when the page opens, so a question does not vanish the moment it is answered
  const units = useMemo(() => {
    const all = toUnits((items ?? []).filter((q) => week === "all" || week === "due" || q.week === week));
    if (week !== "due") return all;
    const st = store.get(), d = today();
    return all.filter((u) => u.items.some((q) => isDue(st.attempts[q.id], d)));
  }, [items, week]);
  const [filter, setFilter] = useState<Filter>("all");
  // the filtered list is a snapshot taken when the filter is chosen, so solving a question does not yank it away
  const [list, setList] = useState<number[] | null>(null);
  const [i, setI] = useState(0);
  const [mapOpen, setMapOpen] = useState(false);
  const [seen, setSeen] = useState<Set<number>>(new Set());
  const started = useRef(Date.now()).current;
  const shownAt = useRef(Date.now());
  const elapsed = useElapsed(started);
  const wide = useWide();

  // Reset position only when the set of questions or the filter really changes (compare ids, not array identity).
  const unitsKey = units.map((u) => u.items[0].id).join(",");
  useEffect(() => {
    if (items) setList(units.map((u, k) => (matches(u, filter, store.get()) ? k : -1)).filter((k) => k >= 0));
    setI(0);
  }, [!!items, unitsKey, filter]); // eslint-disable-line react-hooks/exhaustive-deps

  const cur = list?.[Math.min(i, (list?.length ?? 1) - 1)];
  useEffect(() => {
    if (cur === undefined) return;
    shownAt.current = Date.now();
    setSeen((prev) => (prev.has(cur) ? prev : new Set(prev).add(cur)));
  }, [cur]);

  const last = (list?.length ?? 1) - 1;
  useKeys({ ArrowRight: () => setI((k) => Math.min(k + 1, last)), ArrowLeft: () => setI((k) => Math.max(k - 1, 0)), m: () => !wide && setMapOpen(true) });

  const weekTitle = week === "all" ? `All ${unitName(course).toLowerCase()}s` : week === "due" ? "Due for review" : `${unitName(course)} ${week}`;
  const crumbs = [{ href: `#/c/${course.id}`, label: course.name }, { href: location.hash, label: weekTitle }];
  if (error) return <><TopBar crumbs={crumbs} streak={streak(s.days)} /><main className="page"><p className="error">{error}</p></main></>;

  const total = units.reduce((n, u) => n + u.items.length, 0);
  const done = units.reduce((n, u) => n + u.items.filter((q) => s.attempts[q.id]?.correct).length, 0);
  const unit = cur === undefined ? undefined : units[cur];
  const subtitle = week === "all" ? null : week === "due" ? "Questions you got wrong or last solved a while ago, spaced out so they stick." : course.weeks.find((w) => w.week === week)?.title;
  const cells: Cell[] = (list ?? []).map((k, j) => ({
    n: j + 1, status: unitStatus(units[k], s, seen.has(k)), flagged: units[k].items.some((q) => s.flags[q.id]), current: j === i,
  }));

  return (
    <>
      <TopBar crumbs={crumbs} streak={streak(s.days)}
        session={{ pct: total ? (100 * done) / total : 0, done, total, elapsed }} />
      <main className="page wide">
        <PageHead title={weekTitle} sub={subtitle ?? `${course.name} · every week, in order`} />
        <div className="layout">
          <div className="main-col">
            <div className="toolbar">
              <div className="seg" role="tablist" aria-label="Filter questions">
                {FILTERS.map(([f, label]) => (
                  <button key={f} role="tab" aria-selected={filter === f} className={filter === f ? "on" : ""} onClick={() => setFilter(f)}>{label}</button>
                ))}
              </div>
              {!wide && <button className="btn outline small" onClick={() => setMapOpen(true)} disabled={!list?.length} data-testid="open-map">{Icon.grid} Map</button>}
            </div>
            {!items || !list ? (
              <div className="skeleton" aria-busy="true" />
            ) : !unit ? (
              <div className="empty panel">
                <p>{week === "due" && filter === "all" ? "Nothing due. Come back tomorrow, or practise a week." : filter === "all" ? "No questions here." : `Nothing in “${FILTERS.find((f) => f[0] === filter)![1]}”.`}</p>
                {filter !== "all" && <button className="btn outline" onClick={() => setFilter("all")}>Show all</button>}
              </div>
            ) : (
              <>
                <p className="muted small counter">Question {Math.min(i, list.length - 1) + 1} of {list.length}</p>
                <article className="unit" key={unit.items[0].id} tabIndex={-1} ref={focusOnMount} aria-label="Question">
                  {unit.parent && <Md src={unit.parent.stem_md} className="shared panel" />}
                  {unit.items.map((q, k) => (
                    <Question key={q.id} q={q} mode="practice" label={unit.parent ? `Part ${k + 1}` : null} solvedBefore={!!s.attempts[q.id]?.correct}
                      flagged={!!s.flags[q.id]} onFlag={() => store.toggleFlag(q.id)} keys={unit.items.length === 1}
                      onGraded={(ok) => { store.record(q.id, ok, Date.now() - shownAt.current); shownAt.current = Date.now(); }} />
                  ))}
                </article>
                <nav className="pager">
                  <button className="btn outline" disabled={i === 0} onClick={() => setI(i - 1)}>← Previous</button>
                  <button className="btn primary" disabled={i >= list.length - 1} onClick={() => setI(i + 1)} data-testid="next">Next →</button>
                </nav>
              </>
            )}
          </div>
          {wide && (
            <aside className="side" aria-label="Session">
              <div className="panel side-card">
                <div className="side-stats">
                  <div><span className="stat-n">{total ? Math.round((100 * done) / total) : 0}%</span><span className="muted small">complete</span></div>
                  <div><span className="stat-n">{done}<span className="muted">/{total}</span></span><span className="muted small">solved</span></div>
                  <div><span className="stat-n mono">{fmtTime(elapsed)}</span><span className="muted small">this session</span></div>
                </div>
                <MapGrid cells={cells} onJump={setI} compact legend={LEGEND} />
                <Shortcuts />
              </div>
            </aside>
          )}
        </div>
      </main>
      <MapDrawer open={mapOpen} onClose={() => setMapOpen(false)} cells={cells} onJump={setI}
        legend={LEGEND} />
    </>
  );
}

/** Move keyboard focus to a newly shown question, so Enter checks it instead of re-pressing the Next button. */
function focusOnMount(el: HTMLElement | null) {
  if (el && document.activeElement?.closest?.(".pager, .cells, .side")) el.focus({ preventScroll: true });
}
