/** Spaced repetition (SM-2 style, simplified) and merging two progress states (this device vs the cloud). */
import type { Attempt, State } from "./store";

export const DAY = 86_400_000;
export const isoDay = (t: number) => {
  const d = new Date(t);
  return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}-${String(d.getDate()).padStart(2, "0")}`;
};

/**
 * After a check: wrong -> see it again tomorrow and lower the ease; right -> 1, 3, then interval x ease days.
 * A question solved first time (no earlier wrong answer) starts one step further, at 3 days.
 */
export function schedule(prev: Attempt | undefined, correct: boolean, now: number): Pick<Attempt, "reps" | "interval" | "ease" | "due"> {
  const ease0 = prev?.ease ?? 2.5;
  if (!correct) return { reps: 0, interval: 1, ease: Math.max(1.3, +(ease0 - 0.2).toFixed(2)), due: isoDay(now + DAY) };
  const reps = (prev?.reps ?? 0) + 1 + (!prev ? 1 : 0);
  const interval = reps === 1 ? 1 : reps === 2 ? 3 : Math.round((prev?.interval || 3) * ease0);
  return { reps, interval, ease: Math.min(2.8, +(ease0 + 0.05).toFixed(2)), due: isoDay(now + interval * DAY) };
}

export const isDue = (a: Attempt | undefined, today: string) => !!a?.due && a.due <= today;

/** Per question: counts take the max, solved is sticky, the schedule comes from the more recent attempt. Flags and days: union. */
export function merge(a: State, b: State): State {
  const attempts: Record<string, Attempt> = { ...a.attempts };
  for (const [id, y] of Object.entries(b.attempts)) {
    const x = attempts[id];
    if (!x) { attempts[id] = y; continue; }
    const newer = (y.at ?? 0) > (x.at ?? 0) ? y : x;
    attempts[id] = {
      ...newer,
      correct: x.correct || y.correct,
      tries: Math.max(x.tries, y.tries),
      wrong: Math.max(x.wrong, y.wrong),
      ms: Math.max(x.ms, y.ms),
      at: Math.max(x.at ?? 0, y.at ?? 0),
    };
  }
  return {
    attempts,
    flags: { ...a.flags, ...b.flags },
    days: [...new Set([...a.days, ...b.days])].sort().slice(-400),
  };
}
