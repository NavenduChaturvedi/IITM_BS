import { readFileSync, readdirSync } from "node:fs";
import { join } from "node:path";
import initSqlJs from "sql.js";
import { describe, expect, it } from "vitest";
import { gradeNumeric, gradeOptions, parseNumber, sameResult, toUnits } from "./grade";
import { renderMd } from "./render";
import { runOn } from "./sql";
import type { Course, Item } from "./types";

const DATA = join(__dirname, "..", "public", "data");
const courses: Course[] = JSON.parse(readFileSync(join(DATA, "courses.json"), "utf8"));
const all: Item[] = courses.flatMap((c) => JSON.parse(readFileSync(join(DATA, `${c.id}.json`), "utf8")));

describe("parseNumber", () => {
  it("reads integers, decimals, fractions, thousands separators", () => {
    expect(parseNumber("12")).toBe(12);
    expect(parseNumber(" -0.25 ")).toBe(-0.25);
    expect(parseNumber("3/4")).toBe(0.75);
    expect(parseNumber("1,200")).toBe(1200);
    expect(parseNumber("−3")).toBe(-3);
    expect(parseNumber("abc")).toBeNaN();
    expect(parseNumber("")).toBeNaN();
  });
});

describe("every exported item is graded correct by its own key", () => {
  it("has data", () => expect(all.length).toBeGreaterThan(800));
  it("options and numeric", () => {
    const bad: string[] = [];
    for (const q of all) {
      if (q.answer.type === "options") {
        if (!gradeOptions(q, [...q.answer.option_ids])) bad.push(q.id);
        const wrong = q.options!.map((o) => o.id).filter((id) => !(q.answer as { option_ids: string[] }).option_ids.includes(id));
        if (wrong.length && gradeOptions(q, [wrong[0]])) bad.push(`${q.id} accepts a wrong option`);
      } else if (q.answer.type === "numeric") {
        if (!gradeNumeric(q, String(q.answer.value))) bad.push(q.id);
        if (gradeNumeric(q, String(q.answer.value + 1 + (q.answer.tolerance ?? 0) * 2))) bad.push(`${q.id} accepts value+1`);
      }
    }
    expect(bad).toEqual([]);
  });
  it("sql: reference query matches itself and a wrong query does not", async () => {
    const SQL = await initSqlJs();
    const sqlItems = all.filter((q) => q.answer.type === "sql");
    expect(sqlItems.length).toBeGreaterThan(0);
    for (const q of sqlItems) {
      if (q.answer.type !== "sql") continue;
      const schema = readFileSync(join(__dirname, "..", "public", "sql", `${q.answer.schema_id}.sql`), "utf8");
      const ref = runOn(SQL, schema, q.answer.reference_query);
      expect(ref.rows.length).toBeGreaterThan(0);
      expect(sameResult(ref.rows, runOn(SQL, schema, q.answer.reference_query).rows, q.answer.order_matters)).toBe(true);
      expect(sameResult(ref.rows, runOn(SQL, schema, "SELECT 1").rows)).toBe(false);
    }
  });
  it("no private items in the public export", () => {
    expect(all.some((q) => q.kind === "code_python")).toBe(false);
  });
});

describe("rendering", () => {
  it("every stem, option and explanation renders without KaTeX errors", () => {
    const bad: string[] = [];
    for (const q of all) {
      const texts = [q.stem_md, q.hint_md, q.explanation_md, ...(q.options ?? []).map((o) => o.text_md)].filter(Boolean) as string[];
      for (const t of texts) if (renderMd(t).includes("katex-error")) bad.push(q.id);
    }
    expect(bad).toEqual([]);
  });
  it("keeps $ inside code literal and renders math outside it", () => {
    const html = renderMd("Cost is $x^2$ and `echo $HOME`");
    expect(html).toContain("katex");
    expect(html).toContain("echo $HOME");
  });
});

describe("units", () => {
  it("every child sits under its parent and every item lands in exactly one unit", () => {
    for (const c of courses) {
      const items: Item[] = JSON.parse(readFileSync(join(DATA, `${c.id}.json`), "utf8"));
      const units = toUnits(items);
      const placed = units.flatMap((u) => u.items.map((q) => q.id));
      const answerable = items.filter((q) => q.kind !== "comprehension_parent").map((q) => q.id);
      expect(new Set(placed).size).toBe(placed.length);
      expect(placed.sort()).toEqual(answerable.sort());
      expect(answerable.length).toBe(c.count);
    }
  });
});
