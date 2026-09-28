import { describe, expect, it } from "vitest";
import { DAY, isDue, isoDay, merge, schedule } from "./srs";
import type { Attempt, State } from "./store";

const t0 = new Date(2026, 8, 28, 10).getTime();
const at = (p: Partial<Attempt>): Attempt => ({ correct: false, tries: 1, wrong: 0, at: t0, ms: 0, ...p });

describe("schedule", () => {
  it("wrong answer: due tomorrow, ease drops (floor 1.3)", () => {
    const s = schedule(undefined, false, t0);
    expect(s).toMatchObject({ reps: 0, interval: 1, ease: 2.3, due: isoDay(t0 + DAY) });
    expect(schedule(at({ ease: 1.35 }), false, t0).ease).toBe(1.3);
  });
  it("solved first time: skips ahead to 3 days", () => {
    expect(schedule(undefined, true, t0)).toMatchObject({ reps: 2, interval: 3, due: isoDay(t0 + 3 * DAY) });
  });
  it("right after a wrong: 1 day, then 3, then grows by ease", () => {
    const a = schedule(at({ reps: 0, interval: 1, ease: 2.3 }), true, t0);
    expect(a).toMatchObject({ reps: 1, interval: 1 });
    const b = schedule(at({ ...a }), true, t0);
    expect(b).toMatchObject({ reps: 2, interval: 3 });
    const c = schedule(at({ ...b }), true, t0);
    expect(c.interval).toBe(Math.round(3 * b.ease));
  });
  it("isDue compares calendar days", () => {
    expect(isDue(at({ due: "2026-09-28" }), "2026-09-28")).toBe(true);
    expect(isDue(at({ due: "2026-09-29" }), "2026-09-28")).toBe(false);
    expect(isDue(at({}), "2026-09-28")).toBe(false);
  });
});

describe("merge (this device + cloud)", () => {
  const A: State = { attempts: { x: at({ correct: false, tries: 3, wrong: 3, at: t0 + 5, due: "2026-09-29" }), y: at({ tries: 1 }) }, flags: { x: true }, days: ["2026-09-27"] };
  const B: State = { attempts: { x: at({ correct: true, tries: 2, wrong: 1, at: t0, due: "2026-10-05" }), z: at({ correct: true }) }, flags: { z: true }, days: ["2026-09-28", "2026-09-27"] };
  const m = merge(A, B);
  it("keeps every question from both sides", () => expect(Object.keys(m.attempts).sort()).toEqual(["x", "y", "z"]));
  it("solved is sticky, counts take the max", () => expect(m.attempts.x).toMatchObject({ correct: true, tries: 3, wrong: 3 }));
  it("schedule comes from the more recent attempt", () => expect(m.attempts.x.due).toBe("2026-09-29"));
  it("flags and days are unions", () => {
    expect(m.flags).toEqual({ x: true, z: true });
    expect(m.days).toEqual(["2026-09-27", "2026-09-28"]);
  });
  it("is symmetric for counts", () => expect(merge(B, A).attempts.x).toMatchObject({ correct: true, tries: 3, wrong: 3, due: "2026-09-29" }));
});
