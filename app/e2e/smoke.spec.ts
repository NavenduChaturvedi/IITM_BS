import { expect, test, type Page } from "@playwright/test";
import { readFileSync } from "node:fs";

type Item = { id: string; kind: string; week: number | null; parent_id: string | null; answer: any; options: { id: string }[] | null };
const items = (c: string): Item[] => JSON.parse(readFileSync(`public/data/${c}.json`, "utf8"));

/** No sideways scrolling at the current viewport (phone or desktop). */
const fitsPhone = async (page: Page) => {
  const w = page.viewportSize()!.width;
  return page.evaluate((vw) => document.documentElement.scrollWidth <= vw + 1, w);
};
const openMap = async (page: Page) => {
  if (await page.getByTestId("open-map").count()) await page.getByTestId("open-map").click();
};

async function openQuestion(page: Page, course: string, week: number, id: string) {
  await page.goto(`./#/c/${course}/w/${week}`);
  await expect(page.getByText("Question 1 of")).toBeVisible();
  for (let i = 0; i < 40; i++) {
    expect(await fitsPhone(page), `page wider than the phone on question ${i + 1}`).toBe(true);
    if (await page.locator(`[data-qid="${id}"]`).count()) return page.locator(`[data-qid="${id}"]`);
    await page.getByTestId("next").click();
    await expect(page.getByText(`Question ${i + 2} of`)).toBeVisible();
  }
  throw new Error(`question ${id} not reached`);
}

test("home lists courses and a week page loads", async ({ page }) => {
  await page.goto("./");
  await expect(page.getByTestId("course-dbms")).toBeVisible();
  await page.getByTestId("course-pdsa").click();
  await page.getByTestId("week-4").click();
  await expect(page.getByTestId("score")).toContainText("/15 solved");
  expect(await fitsPhone(page)).toBe(true);
});

test("mcq: right answer is accepted and counted", async ({ page }) => {
  const q = items("stats-2").find((x) => x.kind === "mcq" && !x.parent_id && x.week === 1)!;
  const box = await openQuestion(page, "stats-2", 1, q.id);
  const idx = q.options!.findIndex((o) => o.id === q.answer.option_ids[0]);
  await box.locator("label.option").nth(idx).click();
  await box.getByTestId("check").click();
  await expect(box.getByTestId("verdict")).toHaveText("Correct");
  await expect(page.getByTestId("score")).toContainText("1/");
});

test("nat: wrong then solution shown", async ({ page }) => {
  const q = items("maths-2").find((x) => x.kind === "nat" && !x.parent_id && x.week === 2)!;
  const box = await openQuestion(page, "maths-2", 2, q.id);
  await box.getByLabel("Numeric answer").fill(String(q.answer.value + 1000));
  await box.getByTestId("check").click();
  await expect(box.getByTestId("verdict")).toContainText("Not quite");
  await box.getByTestId("reveal").click();
  await expect(box).toContainText(`Answer: ${q.answer.value}`);
});

test("msq: exact set required", async ({ page }) => {
  const q = items("maths-2").find((x) => x.kind === "msq" && !x.parent_id && x.week !== null)!;
  const box = await openQuestion(page, "maths-2", q.week!, q.id);
  for (const id of q.answer.option_ids) await box.locator("label.option").nth(q.options!.findIndex((o) => o.id === id)).click();
  await box.getByTestId("check").click();
  await expect(box.getByTestId("verdict")).toHaveText("Correct");
});

test("comprehension group renders shared stem and parts", async ({ page }) => {
  const child = items("pdsa").find((x) => x.parent_id && x.week === 9)!;
  const box = await openQuestion(page, "pdsa", 9, child.id);
  await expect(page.locator(".shared")).toBeVisible();
  await expect(page.locator(".qcard")).toHaveCount(3);
  await expect(box).toBeVisible();
});

test("sql: reference query graded correct in the browser", async ({ page }) => {
  const q = items("dbms").find((x) => x.kind === "sql")!;
  const box = await openQuestion(page, "dbms", q.week!, q.id);
  await box.getByLabel("SQL query").fill(q.answer.reference_query);
  await box.getByTestId("check").click();
  await expect(box.getByTestId("verdict")).toHaveText("Correct", { timeout: 15_000 });
  await expect(box.locator("table")).toBeVisible();
});

test("no question in any week causes sideways scrolling", async ({ page }) => {
  test.setTimeout(240_000);
  const courses = JSON.parse(readFileSync("public/data/courses.json", "utf8")) as { id: string; weeks: { week: number }[] }[];
  const wide: string[] = [];
  for (const c of courses) {
    await page.goto(`./#/c/${c.id}/w/all`);
    await expect(page.getByText("Question 1 of")).toBeVisible();
    const n = Number((await page.getByText(/Question 1 of \d+/).textContent())!.match(/of (\d+)/)![1]);
    for (let i = 0; i < n; i++) {
      if (!(await fitsPhone(page))) wide.push(`${c.id} #${i + 1} ${await page.locator("[data-qid]").first().getAttribute("data-qid")}`);
      if (i < n - 1) {
        await page.getByTestId("next").click();
        await expect(page.getByText(`Question ${i + 2} of`)).toBeVisible();
      }
    }
  }
  expect(wide).toEqual([]);
});

test("question map jumps and shows status", async ({ page }) => {
  await page.goto("./#/c/pdsa/w/5");
  await expect(page.getByText("Question 1 of")).toBeVisible();
  await openMap(page);
  await expect(page.getByTestId("map").locator(".cell")).toHaveCount(13);
  await page.getByRole("button", { name: /^Question 7,/ }).click();
  await expect(page.getByText("Question 7 of")).toBeVisible();
  await page.locator(".flag").first().click();
  await openMap(page);
  await expect(page.getByRole("button", { name: /^Question 7, .*bookmarked/ })).toBeVisible();
});

test("timed quiz: answer, submit, dashboard with topics and review", async ({ page }) => {
  await page.goto("./#/c/stats-2");
  await page.getByTestId("start-quiz").click();
  await expect(page.getByText("Question 1 of")).toBeVisible();
  await expect(page.getByTestId("timer")).toBeVisible();
  const first = page.locator("[data-qid]").first();
  if (await first.locator("label.option").count()) await first.locator("label.option").first().click();
  else await first.getByLabel("Numeric answer").fill("1");
  await expect(first.getByTestId("verdict")).toHaveCount(0); // no feedback during a quiz
  page.once("dialog", (d) => d.accept());
  await page.getByTestId("submit").click();
  await expect(page.getByTestId("results")).toBeVisible();
  await expect(page.getByText("Accuracy by topic")).toBeVisible();
  await expect(page.getByText("Time per question")).toBeVisible();
  await expect(page.locator(".qcard").first()).toBeVisible(); // "Incorrect only" review lists at least the unanswered ones
  expect(await fitsPhone(page)).toBe(true);
});

test("keyboard: pick an option with a letter, check with Enter, next with the arrow key", async ({ page }, info) => {
  test.skip(info.project.name !== "desktop", "keyboard shortcuts are a PC feature");
  const q = items("stats-2").find((x) => x.kind === "mcq" && !x.parent_id && x.week === 1)!;
  const box = await openQuestion(page, "stats-2", 1, q.id);
  const idx = q.options!.findIndex((o) => o.id === q.answer.option_ids[0]);
  await page.keyboard.press("ABCD"[idx]);
  await page.keyboard.press("Enter");
  await expect(box.getByTestId("verdict")).toHaveText("Correct");
  const before = await page.locator(".counter").textContent();
  await page.keyboard.press("ArrowRight");
  await expect(page.locator(".counter")).not.toHaveText(before!);
});

test("desktop shows the map in a sidebar next to the question", async ({ page }, info) => {
  test.skip(info.project.name !== "desktop", "desktop layout");
  await page.goto("./#/c/dbms/w/1");
  await expect(page.getByText("Question 1 of")).toBeVisible();
  const side = page.locator("aside.side");
  await expect(side).toBeVisible();
  await expect(side.getByTestId("map")).toBeVisible();
  const q = await page.locator(".qcard").first().boundingBox();
  const s = await side.boundingBox();
  expect(s!.x).toBeGreaterThan(q!.x + q!.width - 1); // side by side, not stacked
});

test("review queue shows questions that are due today", async ({ page }) => {
  const q = items("pdsa").find((x) => x.kind === "nat" && !x.parent_id)!;
  const d = new Date();
  const today = `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}-${String(d.getDate()).padStart(2, "0")}`;
  await page.addInitScript(([id, day]) => {
    localStorage.setItem("iitm-practice:v2", JSON.stringify({
      attempts: { [id]: { correct: false, tries: 1, wrong: 1, at: Date.now() - 86_400_000, ms: 0, reps: 0, interval: 1, ease: 2.3, due: day } }, flags: {}, days: [day],
    }));
  }, [q.id, today]);
  await page.goto("./#/c/pdsa");
  await expect(page.getByTestId("review-due")).toHaveText("Review 1 due");
  await page.getByTestId("review-due").click();
  await expect(page.getByText("Question 1 of 1")).toBeVisible();
  await expect(page.locator(`[data-qid="${q.id}"]`)).toBeVisible();
});

test("without Firebase config the app is local-only (no sign-in button)", async ({ page }, info) => {
  test.skip(info.project.name !== "desktop", "sidebar is desktop");
  await page.goto("./");
  await expect(page.getByText("Progress is saved in this browser.")).toBeVisible();
  await expect(page.getByTestId("sign-in")).toHaveCount(0);
});

test("python runner: self-hosted Pyodide grades code in a worker", async ({ page }, info) => {
  test.skip(info.project.name !== "desktop", "one browser is enough");
  test.setTimeout(120_000);
  const { readdirSync } = await import("node:fs");
  const worker = readdirSync("dist/assets").find((f) => f.startsWith("pyworker") && f.endsWith(".js"))!;
  await page.goto("./");
  const out = await page.evaluate(async (src) => {
    const run = (code: string) => new Promise<unknown>((resolve) => {
      const w = new Worker(src, { type: "module" });
      w.onmessage = (e) => { resolve(e.data); w.terminate(); };
      w.postMessage({ id: 1, code, tests: [{ function: "f", args: "(2,)", expected: "4", compare: "return" }, { function: "f", args: "([1],)", expected: "[1, 1]", compare: "return" }] });
    });
    return { good: await run("def f(x):\n    return x * 2"), bad: await run("def f(x):\n    return x + 1") };
  }, `./assets/${worker}`);
  expect((out.good as { results: { ok: boolean }[] }).results.map((r) => r.ok)).toEqual([true, true]);
  expect((out.bad as { results: { ok: boolean }[] }).results.map((r) => r.ok)).toEqual([false, false]);
});

test("python runner: stdin/stdout problems read input() and compare printed output", async ({ page }, info) => {
  test.skip(info.project.name !== "desktop", "one browser is enough");
  test.setTimeout(120_000);
  const { readdirSync } = await import("node:fs");
  const worker = readdirSync("dist/assets").find((f) => f.startsWith("pyworker") && f.endsWith(".js"))!;
  await page.goto("./");
  const out = await page.evaluate(async (src) => {
    const tests = [{ stdin: "3\n1 2 3\n", expected: "6" }, { stdin: "1\n-4\n", expected: "-4" }];
    const run = (code: string) => new Promise<{ results: { ok: boolean; got?: string; error?: string }[] }>((resolve) => {
      const w = new Worker(src, { type: "module" });
      w.onmessage = (e) => { resolve(e.data); w.terminate(); };
      w.postMessage({ id: 1, code, tests });
    });
    return {
      good: await run("n = int(input())\nprint(sum(map(int, input().split())))  "),
      bad: await run("n = int(input())\nprint(max(map(int, input().split())))"),
      eof: await run("input()\ninput()\ninput()"),
    };
  }, `./assets/${worker}`);
  expect(out.good.results.map((r) => r.ok)).toEqual([true, true]);
  expect(out.bad.results.map((r) => r.ok)).toEqual([false, true]);
  expect(out.bad.results[0].got).toBe("3");
  expect(out.eof.results[0].error).toContain("end of the input");
});

test("practice: bookmark the first question, then Next still moves on", async ({ page }) => {
  await page.goto("./#/c/pdsa/w/2");
  await expect(page.getByText("Question 1 of")).toBeVisible();
  await page.locator(".flag").first().click();
  await expect(page.locator(".flag.on").first()).toBeVisible();
  await page.getByTestId("next").click();
  await expect(page.getByText("Question 2 of")).toBeVisible();
  await page.getByTestId("next").click();
  await expect(page.getByText("Question 3 of")).toBeVisible();
});

test("SQL practice: sets, not weeks; a correct query is graded right in the browser", async ({ page }, info) => {
  test.setTimeout(60_000);
  const { readFileSync } = await import("node:fs");
  const items = JSON.parse(readFileSync("public/data/sql.json", "utf8")) as { id: string; answer: { reference_query: string } }[];
  await page.goto("./#/c/sql");
  await expect(page.getByRole("heading", { name: "Sets" })).toBeVisible();
  await expect(page.getByTestId("week-1")).toContainText("S1");
  await page.getByTestId("week-1").click();
  await expect(page.getByText("Question 1 of 8")).toBeVisible();
  const card = page.locator(".qcard").first();
  const qid = await card.getAttribute("data-qid");
  const ref = items.find((q) => q.id === qid)!.answer.reference_query;
  await card.getByLabel("SQL query").fill("SELECT name FROM staff");  // wrong on purpose first
  await card.getByTestId("check").click();
  await expect(card).toHaveClass(/wrong/);
  await card.getByLabel("SQL query").fill(ref);
  await card.getByTestId("check").click();
  await expect(card).toHaveClass(/right/);
  if (info.project.name === "desktop") await page.screenshot({ path: "test-results/sql-practice.png", fullPage: true });
});
