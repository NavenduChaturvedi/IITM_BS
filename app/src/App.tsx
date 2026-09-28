import { useMemo, useState } from "react";
import { Icon, TopBar } from "./Chrome";
import { useJson, useRoute, useStore } from "./hooks";
import { Practice } from "./Practice";
import { Quiz } from "./Quiz";
import { streak, type State } from "./store";
import type { Course, Item } from "./types";

export default function App() {
  const route = useRoute();
  const s = useStore();
  const { data: courses, error } = useJson<Course[]>("./data/courses.json");
  const course = "course" in route ? courses?.find((c) => c.id === route.course) : undefined;

  if (error || !courses) {
    return (
      <>
        <TopBar crumbs={[]} streak={streak(s.days)} />
        <main className="page">{error ? <p className="error">Could not load questions: {error}</p> : <div className="skeleton" aria-busy="true" />}</main>
      </>
    );
  }
  if (route.page !== "home" && !course) {
    return (
      <>
        <TopBar crumbs={[]} streak={streak(s.days)} />
        <main className="page"><p className="error">Unknown course. <a href="#/">All courses</a></p></main>
      </>
    );
  }
  switch (route.page) {
    case "home":
      return <Home courses={courses} s={s} />;
    case "course":
      return <CourseView course={course!} s={s} />;
    case "practice":
      return <Practice key={`${route.course}/${route.week}`} course={course!} week={route.week} />;
    case "quiz":
      return <Quiz key={location.hash} course={course!} scope={route.scope} n={route.n} seed={route.seed} />;
  }
}

function useCourseItems(id: string) {
  return useJson<Item[]>(`./data/${id}.json`).data;
}

function Home({ courses, s }: { courses: Course[]; s: State }) {
  const attempts = Object.values(s.attempts);
  const solved = attempts.filter((a) => a.correct).length;
  const firstTry = attempts.filter((a) => a.correct && a.wrong === 0).length;
  return (
    <>
      <TopBar crumbs={[]} streak={streak(s.days)} />
      <main className="page">
        <section className="hero">
          <h1>Practise what shows up in the exam.</h1>
          <p className="muted">Original questions for the IIT Madras BS, 15 per week, every answer computed and independently re-solved.</p>
          <div className="stats">
            <div className="stat glass-card"><span className="stat-n">{solved}</span><span className="muted small">solved</span></div>
            <div className="stat glass-card"><span className="stat-n">{attempts.length ? Math.round((100 * firstTry) / attempts.length) : 0}%</span><span className="muted small">first-try accuracy</span></div>
            <div className="stat glass-card"><span className="stat-n">{streak(s.days)}</span><span className="muted small">day streak</span></div>
          </div>
        </section>
        <ul className="cards">
          {courses.map((c) => <CourseCard key={c.id} c={c} s={s} />)}
        </ul>
      </main>
    </>
  );
}

function CourseCard({ c, s }: { c: Course; s: State }) {
  const items = useCourseItems(c.id);
  const done = items ? items.filter((q) => s.attempts[q.id]?.correct).length : 0;
  return (
    <li>
      <a className="card glass-card lift" href={`#/c/${c.id}`} data-testid={`course-${c.id}`}>
        <span className="card-top">
          <span className="card-title">{c.name}</span>
          <span className="pill">{c.level}</span>
        </span>
        <span className="muted small">{c.count} questions · {c.weeks.length} weeks</span>
        <span className="bar small"><span style={{ width: `${(100 * done) / c.count}%` }} /></span>
        <span className="muted small">{done} solved</span>
      </a>
    </li>
  );
}

const SIZES = [10, 20, 30];

function CourseView({ course, s }: { course: Course; s: State }) {
  const items = useCourseItems(course.id);
  const [scope, setScope] = useState<string>("all");
  const [n, setN] = useState(10);
  const [seed] = useState(() => Math.floor(Math.random() * 1_000_000));
  const byWeek = useMemo(() => {
    const m = new Map<number, { done: number; wrong: number }>();
    for (const q of items ?? []) {
      if (q.week == null || q.kind === "comprehension_parent") continue;
      const e = m.get(q.week) ?? { done: 0, wrong: 0 };
      const a = s.attempts[q.id];
      if (a?.correct) e.done++;
      else if (a?.wrong) e.wrong++;
      m.set(q.week, e);
    }
    return m;
  }, [items, s]);
  const available = scope === "all" ? course.count : course.weeks.find((w) => String(w.week) === scope)?.count ?? 0;

  return (
    <>
      <TopBar crumbs={[{ href: `#/c/${course.id}`, label: course.name }]} streak={streak(s.days)} />
      <main className="page">
        <h1>{course.name}</h1>
        <div className="modes">
          <a className="glass-card lift mode" href={`#/c/${course.id}/w/all`}>
            <strong>Practice</strong>
            <span className="muted small">Instant feedback, hints and solutions. All weeks in order.</span>
          </a>
          <section className="glass-card mode quiz-setup" aria-label="Timed quiz">
            <strong>{Icon.clock} Timed quiz</strong>
            <span className="muted small">No feedback until you submit. Then a breakdown by topic and time.</span>
            <div className="setup-row">
              <select className="field" value={scope} onChange={(e) => setScope(e.target.value)} aria-label="Quiz scope">
                <option value="all">All weeks</option>
                {course.weeks.map((w) => <option key={w.week} value={w.week}>Week {w.week}</option>)}
              </select>
              <div className="seg" role="radiogroup" aria-label="Number of questions">
                {SIZES.map((k) => (
                  <button key={k} role="radio" aria-checked={n === k} className={`seg-b ${n === k ? "on" : ""}`} onClick={() => setN(k)} disabled={k > available}>{k}</button>
                ))}
              </div>
            </div>
            <a className="btn primary" href={`#/c/${course.id}/quiz/${scope}/${Math.min(n, available)}/${seed}`} data-testid="start-quiz">Start quiz</a>
          </section>
        </div>

        <h2>Weeks</h2>
        <ul className="weeks">
          {course.weeks.map((w) => {
            const e = byWeek.get(w.week) ?? { done: 0, wrong: 0 };
            return (
              <li key={w.week}>
                <a className="week glass-card lift" href={`#/c/${course.id}/w/${w.week}`} data-testid={`week-${w.week}`}>
                  <span className="wk mono">W{w.week}</span>
                  <span className="week-title">{w.title}</span>
                  <span className="bar tiny" aria-label={`${e.done} of ${w.count} solved`}><span style={{ width: `${(100 * e.done) / w.count}%` }} /></span>
                  <span className="muted small mono">{e.done}/{w.count}</span>
                </a>
              </li>
            );
          })}
        </ul>
      </main>
    </>
  );
}
