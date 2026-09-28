import { useEffect, useMemo, useRef, useState } from "react";
import { Icon, MapDrawer, TopBar, type Cell } from "./Chrome";
import { toUnits } from "./grade";
import { useElapsed, useJson, useStore } from "./hooks";
import { Md } from "./Md";
import { Question } from "./Question";
import { store, streak, type State } from "./store";
import type { Course, Item, Unit } from "./types";

type Filter = "all" | "unsolved" | "incorrect" | "flagged";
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

export function Practice({ course, week }: { course: Course; week: number | "all" }) {
  const s = useStore();
  const { data: items, error } = useJson<Item[]>(`./data/${course.id}.json`);
  const units = useMemo(() => toUnits((items ?? []).filter((q) => week === "all" || q.week === week)), [items, week]);
  const [filter, setFilter] = useState<Filter>("all");
  // the filtered list is a snapshot taken when the filter is chosen, so solving a question does not yank it away
  const [list, setList] = useState<number[] | null>(null);
  const [i, setI] = useState(0);
  const [mapOpen, setMapOpen] = useState(false);
  const [seen, setSeen] = useState<Set<number>>(new Set());
  const started = useRef(Date.now()).current;
  const shownAt = useRef(Date.now());
  const elapsed = useElapsed(started);

  useEffect(() => {
    if (items) setList(units.map((u, k) => (matches(u, filter, store.get()) ? k : -1)).filter((k) => k >= 0));
    setI(0);
  }, [items, units, filter]);

  const cur = list?.[Math.min(i, (list?.length ?? 1) - 1)];
  useEffect(() => {
    if (cur === undefined) return;
    shownAt.current = Date.now();
    setSeen((prev) => (prev.has(cur) ? prev : new Set(prev).add(cur)));
  }, [cur]);

  const weekTitle = week === "all" ? "All weeks" : `Week ${week}`;
  const crumbs = [{ href: `#/c/${course.id}`, label: course.name }];
  if (error) return <><TopBar crumbs={crumbs} streak={streak(s.days)} /><main className="page"><p className="error">{error}</p></main></>;

  const total = units.reduce((n, u) => n + u.items.length, 0);
  const done = units.reduce((n, u) => n + u.items.filter((q) => s.attempts[q.id]?.correct).length, 0);
  const unit = cur === undefined ? undefined : units[cur];
  const subtitle = week === "all" ? null : course.weeks.find((w) => w.week === week)?.title;
  const cells: Cell[] = (list ?? []).map((k, j) => ({
    n: j + 1, status: unitStatus(units[k], s, seen.has(k)), flagged: units[k].items.some((q) => s.flags[q.id]), current: j === i,
  }));

  return (
    <>
      <TopBar crumbs={crumbs} streak={streak(s.days)}
        session={{ title: weekTitle, pct: total ? (100 * done) / total : 0, done, total, elapsed, tags: subtitle ? [subtitle] : ["practice"] }} />
      <main className="page">
        <div className="toolbar">
          <div className="tabs" role="tablist" aria-label="Filter questions">
            {FILTERS.map(([f, label]) => (
              <button key={f} role="tab" aria-selected={filter === f} className={`tab ${filter === f ? "on" : ""}`} onClick={() => setFilter(f)}>{label}</button>
            ))}
          </div>
          <button className="btn ghost small" onClick={() => setMapOpen(true)} disabled={!list?.length} data-testid="open-map">{Icon.grid} Map</button>
        </div>
        {!items || !list ? (
          <div className="skeleton" aria-busy="true" />
        ) : !unit ? (
          <div className="empty glass-card">
            <p>{filter === "all" ? "No questions here." : `Nothing in “${FILTERS.find((f) => f[0] === filter)![1]}”.`}</p>
            {filter !== "all" && <button className="btn ghost" onClick={() => setFilter("all")}>Show all</button>}
          </div>
        ) : (
          <>
            <p className="muted small counter">Question {Math.min(i, list.length - 1) + 1} of {list.length}</p>
            <article className="unit" key={unit.items[0].id}>
              {unit.parent && <Md src={unit.parent.stem_md} className="shared glass-card" />}
              {unit.items.map((q, k) => (
                <Question key={q.id} q={q} mode="practice" label={unit.parent ? `Part ${k + 1}` : null} solvedBefore={!!s.attempts[q.id]?.correct}
                  flagged={!!s.flags[q.id]} onFlag={() => store.toggleFlag(q.id)}
                  onGraded={(ok) => { store.record(q.id, ok, Date.now() - shownAt.current); shownAt.current = Date.now(); }} />
              ))}
            </article>
            <nav className="pager">
              <button className="btn ghost" disabled={i === 0} onClick={() => setI(i - 1)}>← Previous</button>
              <button className="btn primary" disabled={i >= list.length - 1} onClick={() => setI(i + 1)} data-testid="next">Next →</button>
            </nav>
          </>
        )}
      </main>
      <MapDrawer open={mapOpen} onClose={() => setMapOpen(false)} cells={cells} onJump={setI}
        legend={[["unvisited", "Not seen"], ["seen", "Seen"], ["right", "Solved"], ["wrong", "Incorrect"], ["flagged", "Bookmarked"]]} />
    </>
  );
}
