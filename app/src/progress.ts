/** Per-device progress in localStorage (A1). Every access is guarded: storage can be missing or blocked. */
export type Attempt = { correct: boolean; tries: number; at: number };
const KEY = "iitm-practice:progress:v1";

export function loadProgress(): Record<string, Attempt> {
  try {
    return JSON.parse(localStorage.getItem(KEY) ?? "{}");
  } catch {
    return {};
  }
}

export function recordAttempt(id: string, correct: boolean): Record<string, Attempt> {
  const p = loadProgress();
  const prev = p[id];
  // once solved stays solved; tries counts every check
  p[id] = { correct: correct || (prev?.correct ?? false), tries: (prev?.tries ?? 0) + 1, at: Date.now() };
  try {
    localStorage.setItem(KEY, JSON.stringify(p));
  } catch {
    /* private mode: progress lives for this page only */
  }
  return p;
}

export function resetProgress(ids: string[]): void {
  const p = loadProgress();
  for (const id of ids) delete p[id];
  try {
    localStorage.setItem(KEY, JSON.stringify(p));
  } catch {
    /* ignore */
  }
}
