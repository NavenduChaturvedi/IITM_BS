import { useMemo, useState } from "react";
import type React from "react";
import { Icon, PageHead, Sidebar, TopBar, type NavCourse } from "./Chrome";
import { useJson, useRoute, useStore } from "./hooks";
import { useCloud } from "./cloud";
import { privateCourses, useItems } from "./items";
import { Practice } from "./Practice";
import { Quiz } from "./Quiz";
import { isDue } from "./srs";
import { streak, today, type State } from "./store";
import { unitName, type Course, type Item } from "./types";

export default function App() {
  const route = useRoute();
  const s = useStore();
  const { data: publicCourses, error } = useJson<Course[]>("./data/courses.json");
  const cloud = useCloud();
  const courses = useMemo(() => (publicCourses ? [...publicCourses, ...privateCourses(cloud.privateItems)] : null), [publicCourses, cloud.privateItems]);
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
  let page: React.ReactNode;
  switch (route.page) {
    case "home":
      page = <Home courses={courses} s={s} />;
      break;
    case "course":
      page = <CourseView course={course!} s={s} />;
      break;
    case "practice":
      page = <Practice key={`${route.course}/${route.week}`} course={course!} week={route.week} />;
      break;
    case "quiz":
      page = <Quiz key={location.hash} course={course!} scope={route.scope} n={route.n} seed={route.seed} />;
      break;
  }
  return <Shell courses={courses} active={course?.id ?? null} s={s}>{page}</Shell>;
}

function Shell({ courses, active, s, children }: { courses: Course[]; active: string | null; s: State; children: React.ReactNode }) {
  const nav: NavCourse[] = courses.map((c) => ({ id: c.id, name: SHORT[c.id] ?? c.name, full: c.name, count: c.count, done: solvedIn(c.id, s) }));
  return (
    <div className="app">
      <Sidebar courses={nav} active={active} />
      <div className="app-main">{children}</div>
    </div>
  );
}

/** The names students actually use for these courses (full name shown on hover). */
const SHORT: Record<string, string> = { dbms: "DBMS", "mad-1": "MAD I", "maths-2": "Maths II", pdsa: "PDSA", "stats-2": "Stats II", python: "Python" };

/** Solved count per course, from the ids in the course file once it has been loaded this session. */
const courseIds = new Map<string, Set<string>>();
function solvedIn(course: string, s: State) {
  const ids = courseIds.get(course);
  return ids ? [...ids].filter((id) => s.attempts[id]?.correct).length : 0;
}

function useCourseItems(id: string) {
  const items = useItems(id).data;
  if (items && !courseIds.has(id)) courseIds.set(id, new Set(items.filter((q) => q.kind !== "comprehension_parent").map((q) => q.id)));
  return items;
}

function Home({ courses, s }: { courses: Course[]; s: State }) {
  const attempts = Object.values(s.attempts);
  const solved = attempts.filter((a) => a.correct).length;
  const firstTry = attempts.filter((a) => a.correct && a.wrong === 0).length;
  const due = attempts.filter((a) => isDue(a, today())).length;
  const total = courses.reduce((n, c) => n + c.count, 0);
  return (
    <>
      <TopBar crumbs={[]} streak={streak(s.days)} />
      <main className="page">
        <PageHead title="Practise what shows up in the exam" sub={`${total} original questions across ${courses.length} courses. Every answer computed and independently re-solved.`} />
        <div className="stats-row">
          <div className="stat-cell"><span className="sv">{solved}</span><span className="sk">Solved</span><span className="sd">of {total}</span></div>
          <div className="stat-cell"><span className="sv">{attempts.length ? Math.round((100 * firstTry) / attempts.length) : 0}%</span><span className="sk">First-try accuracy</span><span className="sd">{attempts.length} attempted</span></div>
          <div className="stat-cell"><span className="sv">{due}</span><span className="sk">Due today</span><span className="sd">spaced review, open a course to start</span></div>
          <div className="stat-cell"><span className="sv">{streak(s.days)}</span><span className="sk">Day streak</span><span className="sd">days in a row</span></div>
        </div>
        <div className="section-h"><h2>Courses</h2></div>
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
  const pct = Math.round((100 * done) / c.count);
  return (
    <li>
      <a className="card lift" href={`#/c/${c.id}`} data-testid={`course-${c.id}`}>
        <span className="card-top">
          <span className={`status ${c.level === "diploma" ? "neutral" : "amber"}`}><i />{c.level}</span>
          <Ring pct={pct} size={44} />
        </span>
        <span className="card-title">{c.name}</span>
        <span className="card-sub">{c.count} questions · {c.weeks.length} {unitName(c).toLowerCase()}s · {done} solved</span>
      </a>
    </li>
  );
}

export function Ring({ pct, size = 56, stroke = 5 }: { pct: number; size?: number; stroke?: number }) {
  const r = (size - stroke) / 2, c = 2 * Math.PI * r;
  return (
    <span className="mini-ring" style={{ width: size, height: size }} role="img" aria-label={`${pct}% solved`}>
      <svg width={size} height={size}>
        <circle cx={size / 2} cy={size / 2} r={r} strokeWidth={stroke} className="rt" />
        <circle cx={size / 2} cy={size / 2} r={r} strokeWidth={stroke} className="rv" strokeDasharray={c} strokeDashoffset={c - (c * Math.min(100, pct)) / 100} strokeLinecap="round" transform={`rotate(-90 ${size / 2} ${size / 2})`} />
      </svg>
      <span className="rl">{pct}%</span>
    </span>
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
  const totals = useMemo(() => {
    const t = { done: 0, wrong: 0, flagged: 0, due: 0 };
    for (const q of items ?? []) {
      if (q.kind === "comprehension_parent") continue;
      const a = s.attempts[q.id];
      if (a?.correct) t.done++;
      else if (a?.wrong) t.wrong++;
      if (s.flags[q.id]) t.flagged++;
      if (isDue(a, today())) t.due++;
    }
    return t;
  }, [items, s]);
  const available = scope === "all" ? course.count : course.weeks.find((w) => String(w.week) === scope)?.count ?? 0;

  return (
    <>
      <TopBar crumbs={[{ href: `#/c/${course.id}`, label: course.name }]} streak={streak(s.days)} />
      <main className="page">
        <PageHead title={course.name} sub={`${course.level === "diploma" ? "Diploma" : "Foundation"} · ${course.count} questions · ${course.weeks.length} ${unitName(course).toLowerCase()}s`} />
        <div className="modes">
          <section className="card mode" aria-label="Practice">
            <strong>Practice</strong>
            <span className="muted small">Instant feedback, hints and solutions. Pick a {unitName(course).toLowerCase()} below, or go through everything in order.</span>
            <div className="mini-stats">
              <span className="status sage"><i />{totals.done} solved</span>
              <span className="status coral"><i />{totals.wrong} to retry</span>
              <span className="status amber"><i />{totals.flagged} bookmarked</span>
            </div>
            <div className="setup-row">
              <a className="btn primary" href={`#/c/${course.id}/w/due`} data-testid="review-due" aria-disabled={!totals.due}>Review {totals.due} due</a>
              <a className="btn outline" href={`#/c/${course.id}/w/all`} data-testid="practice-all">Practise all {unitName(course).toLowerCase()}s →</a>
            </div>
          </section>
          <section className="card mode quiz-setup" aria-label="Timed quiz">
            <strong>{Icon.clock} Timed quiz</strong>
            <span className="muted small">No feedback until you submit. Then a breakdown by topic and time.</span>
            <div className="setup-row">
              <select className="field" value={scope} onChange={(e) => setScope(e.target.value)} aria-label="Quiz scope">
                <option value="all">All {unitName(course).toLowerCase()}s</option>
                {course.weeks.map((w) => <option key={w.week} value={w.week}>{unitName(course)} {w.week}</option>)}
              </select>
              <div className="seg" role="radiogroup" aria-label="Number of questions">
                {SIZES.map((k) => (
                  <button key={k} role="radio" aria-checked={n === k} className={n === k ? "on" : ""} onClick={() => setN(k)} disabled={k > available}>{k}</button>
                ))}
              </div>
            </div>
            <a className="btn primary" href={`#/c/${course.id}/quiz/${scope}/${Math.min(n, available)}/${seed}`} data-testid="start-quiz">Start quiz</a>
          </section>
        </div>

        <div className="section-h"><h2>{unitName(course)}s</h2><span className="muted small">{course.note ?? "15 questions each, weighted to what shows up in exams"}</span></div>
        <ul className="weeks">
          {course.weeks.map((w) => {
            const e = byWeek.get(w.week) ?? { done: 0, wrong: 0 };
            return (
              <li key={w.week}>
                <a className="week card lift" href={`#/c/${course.id}/w/${w.week}`} data-testid={`week-${w.week}`}>
                  <span className="wk mono">{unitName(course)[0]}{w.week}</span>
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
