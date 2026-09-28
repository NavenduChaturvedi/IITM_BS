/**
 * Per-device state in localStorage (A1): attempts, flags, active days (streak), time spent.
 * Every access is guarded: storage can be missing, full or blocked (private mode); the app then works for the page only.
 */
import { schedule } from "./srs";

export type Attempt = { correct: boolean; tries: number; wrong: number; at: number; ms: number; reps?: number; interval?: number; ease?: number; due?: string | null };
export type State = { attempts: Record<string, Attempt>; flags: Record<string, true>; days: string[] };

const KEY = "iitm-practice:v2";
const OLD = "iitm-practice:progress:v1";

function read(): State {
  const empty: State = { attempts: {}, flags: {}, days: [] };
  try {
    const raw = localStorage.getItem(KEY);
    if (raw) return { ...empty, ...JSON.parse(raw) };
    const old = localStorage.getItem(OLD); // migrate A1 v1 progress
    if (old) {
      const v1 = JSON.parse(old) as Record<string, { correct: boolean; tries: number; at: number }>;
      for (const [id, a] of Object.entries(v1)) empty.attempts[id] = { ...a, wrong: a.correct ? 0 : a.tries, ms: 0 };
    }
  } catch {
    /* fall through */
  }
  return empty;
}

let state: State = read();
const listeners = new Set<() => void>();

/** What changed, for the cloud sync (null = everything, e.g. after a merge). */
export type Change = { kind: "attempt" | "flag" | "day"; id: string } | null;
const changeListeners = new Set<(c: Change) => void>();
const emit = (c: Change) => { for (const l of changeListeners) l(c); };

function save() {
  try {
    localStorage.setItem(KEY, JSON.stringify(state));
  } catch {
    /* page-only */
  }
  for (const l of listeners) l();
}

export const today = (d = new Date()) => `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}-${String(d.getDate()).padStart(2, "0")}`;

export const store = {
  get: () => state,
  subscribe(fn: () => void) {
    listeners.add(fn);
    return () => listeners.delete(fn);
  },
  onChange(fn: (c: Change) => void) {
    changeListeners.add(fn);
    return () => changeListeners.delete(fn);
  },
  /** Replace everything (after merging with the cloud copy). Does not emit a change, so it is not pushed back. */
  replace(next: State) {
    state = next;
    save();
  },
  record(id: string, correct: boolean, ms = 0) {
    const prev = state.attempts[id];
    const now = Date.now();
    const a: Attempt = {
      ...schedule(prev, correct, now),
      correct: correct || (prev?.correct ?? false), // once solved stays solved
      tries: (prev?.tries ?? 0) + 1,
      wrong: (prev?.wrong ?? 0) + (correct ? 0 : 1),
      at: now,
      ms: (prev?.ms ?? 0) + Math.round(ms),
    };
    const d = today();
    const newDay = !state.days.includes(d);
    state = { ...state, attempts: { ...state.attempts, [id]: a }, days: newDay ? [...state.days, d].slice(-400) : state.days };
    save();
    emit({ kind: "attempt", id });
    if (newDay) emit({ kind: "day", id: d });
  },
  toggleFlag(id: string) {
    const flags = { ...state.flags };
    if (flags[id]) delete flags[id];
    else flags[id] = true;
    state = { ...state, flags };
    save();
    emit({ kind: "flag", id });
  },
  reset(ids: string[]) {
    const attempts = { ...state.attempts };
    for (const id of ids) delete attempts[id];
    state = { ...state, attempts };
    save();
    for (const id of ids) emit({ kind: "attempt", id });
  },
};

/** Consecutive days with at least one attempt, ending today (or yesterday, so a streak survives until you practise today). */
export function streak(days: string[], now = new Date()): number {
  const set = new Set(days);
  const d = new Date(now);
  if (!set.has(today(d))) d.setDate(d.getDate() - 1);
  let n = 0;
  while (set.has(today(d))) {
    n++;
    d.setDate(d.getDate() - 1);
  }
  return n;
}
