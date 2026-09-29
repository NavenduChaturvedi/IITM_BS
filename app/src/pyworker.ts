/// <reference lib="webworker" />
// Python runner in a Web Worker: a runaway loop can be killed without freezing the page.
import harness from "./pyharness.py?raw";

type PyodideAPI = { runPython: (code: string) => unknown; globals: { get: (name: string) => (...a: unknown[]) => string } };
let py: Promise<PyodideAPI> | null = null;

function load(): Promise<PyodideAPI> {
  const indexURL = new URL("../pyodide/", self.location.href).href;
  py ??= import(/* @vite-ignore */ `${indexURL}pyodide.mjs`).then(async (m) => {
    const p = (await m.loadPyodide({ indexURL })) as PyodideAPI;
    p.runPython(harness);
    return p;
  });
  return py;
}

self.onmessage = async (e: MessageEvent<{ id: number; code: string; tests: unknown[] }>) => {
  const { id, code, tests } = e.data;
  try {
    const p = await load();
    const io = tests.length > 0 && typeof (tests[0] as { stdin?: unknown }).stdin === "string";
    const out = p.globals.get(io ? "run_io" : "run_tests")(code, JSON.stringify(tests));
    self.postMessage({ id, results: JSON.parse(out) });
  } catch (err) {
    self.postMessage({ id, error: String((err as Error)?.message ?? err) });
  }
};
