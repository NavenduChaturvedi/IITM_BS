import type { Item, Unit } from "./types";

/** Parse a numeric answer typed by a student: "12", "-0.25", "3/4", "1,200". Returns NaN if unreadable. */
export function parseNumber(raw: string): number {
  const s = raw.trim().replace(/,/g, "").replace(/−/g, "-");
  if (!s) return NaN;
  const frac = s.match(/^(-?\d+(?:\.\d+)?)\s*\/\s*(-?\d+(?:\.\d+)?)$/);
  if (frac) return Number(frac[1]) / Number(frac[2]);
  return /^-?(\d+\.?\d*|\.\d+)(e-?\d+)?$/i.test(s) ? Number(s) : NaN;
}

export function gradeNumeric(item: Item, raw: string): boolean {
  if (item.answer.type !== "numeric") throw new Error("not numeric");
  const x = parseNumber(raw);
  if (Number.isNaN(x)) return false;
  const v = item.answer.value;
  const tol = Math.max(item.answer.tolerance ?? 0, 1e-9 * Math.max(1, Math.abs(v)));
  return Math.abs(x - v) <= tol;
}

export function gradeOptions(item: Item, selected: string[]): boolean {
  if (item.answer.type !== "options") throw new Error("not options");
  const key = new Set(item.answer.option_ids);
  return selected.length === key.size && selected.every((s) => key.has(s));
}

/** Rows as returned by sql.js exec: arrays of cell values. Column names are ignored, like the Python grader. */
export function sameResult(a: unknown[][], b: unknown[][], orderMatters = false): boolean {
  const ka = a.map((r) => JSON.stringify(r));
  const kb = b.map((r) => JSON.stringify(r));
  if (!orderMatters) {
    ka.sort();
    kb.sort();
  }
  return ka.length === kb.length && ka.every((r, i) => r === kb[i]);
}

/** Group a course's items into screens: comprehension parents carry their children, in order. */
export function toUnits(items: Item[]): Unit[] {
  const kids = new Map<string, Item[]>();
  for (const q of items) {
    if (q.parent_id) kids.set(q.parent_id, [...(kids.get(q.parent_id) ?? []), q]);
  }
  const units: Unit[] = [];
  for (const q of items) {
    if (q.parent_id) continue;
    if (q.kind === "comprehension_parent") {
      const ch = (kids.get(q.id) ?? []).sort((x, y) => (x.order_in_parent ?? 0) - (y.order_in_parent ?? 0));
      if (ch.length) units.push({ parent: q, items: ch });
    } else {
      units.push({ parent: null, items: [q] });
    }
  }
  return units;
}
