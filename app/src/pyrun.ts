/** Run code questions in the Python worker, with a timeout that kills runaway code. */
export type TestResult = { ok: boolean; args?: string; stdin?: string; expected?: string; got?: string; error?: string };

let worker: Worker | null = null;
let seq = 0;
const newWorker = () => new Worker(new URL("./pyworker.ts", import.meta.url), { type: "module" });

export function runPython(code: string, tests: unknown[], timeoutMs = 20_000): Promise<TestResult[]> {
  worker ??= newWorker();
  const w = worker;
  const id = ++seq;
  return new Promise((resolve) => {
    const timer = setTimeout(() => {
      w.terminate();          // infinite loop or very slow code: throw the interpreter away
      if (worker === w) worker = null;
      resolve([{ ok: false, error: `Stopped after ${timeoutMs / 1000}s (infinite loop?)` }]);
    }, timeoutMs);
    const on = (e: MessageEvent<{ id: number; results?: TestResult[]; error?: string }>) => {
      if (e.data.id !== id) return;
      clearTimeout(timer);
      w.removeEventListener("message", on);
      resolve(e.data.results ?? [{ ok: false, error: e.data.error ?? "Python failed to start" }]);
    };
    w.addEventListener("message", on);
    w.postMessage({ id, code, tests });
  });
}
