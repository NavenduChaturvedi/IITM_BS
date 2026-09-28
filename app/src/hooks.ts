import { useEffect, useState, useSyncExternalStore } from "react";
import { store } from "./store";

export type Route =
  | { page: "home" }
  | { page: "course"; course: string }
  | { page: "practice"; course: string; week: number | "all" | "due" }
  | { page: "quiz"; course: string; scope: number | "all"; n: number; seed: number };

export function parseHash(h = location.hash): Route {
  let m = h.match(/^#\/c\/([\w-]+)\/quiz\/(\d+|all)\/(\d+)\/(\d+)/);
  if (m) return { page: "quiz", course: m[1], scope: m[2] === "all" ? "all" : Number(m[2]), n: Number(m[3]), seed: Number(m[4]) };
  m = h.match(/^#\/c\/([\w-]+)\/w\/(\d+|all|due)/);
  if (m) return { page: "practice", course: m[1], week: m[2] === "all" || m[2] === "due" ? m[2] : Number(m[2]) };
  m = h.match(/^#\/c\/([\w-]+)/);
  if (m) return { page: "course", course: m[1] };
  return { page: "home" };
}

export function useRoute(): Route {
  const [r, setR] = useState(parseHash);
  useEffect(() => {
    const on = () => {
      setR(parseHash());
      window.scrollTo(0, 0);
    };
    addEventListener("hashchange", on);
    return () => removeEventListener("hashchange", on);
  }, []);
  return r;
}

const cache = new Map<string, Promise<unknown>>();

/** Fetch JSON once per URL for the whole session. */
export function useJson<T>(url: string | null): { data: T | null; error: string | null } {
  const [state, set] = useState<{ data: T | null; error: string | null }>({ data: null, error: null });
  useEffect(() => {
    if (!url) return;
    let live = true;
    if (!cache.has(url)) cache.set(url, fetch(url).then((r) => (r.ok ? r.json() : Promise.reject(new Error(`${r.status} ${url}`)))));
    cache.get(url)!.then(
      (d) => live && set({ data: d as T, error: null }),
      (e) => { cache.delete(url); if (live) set({ data: null, error: String(e.message ?? e) }); },
    );
    return () => { live = false; };
  }, [url]);
  return state;
}

export const useStore = () => useSyncExternalStore(store.subscribe, store.get);

/** Milliseconds since `start`, ticking every second; frozen once `stopAt` is set. */
export function useElapsed(start: number, stopAt: number | null = null): number {
  const [now, setNow] = useState(Date.now());
  useEffect(() => {
    if (stopAt) return;
    const t = setInterval(() => setNow(Date.now()), 1000);
    return () => clearInterval(t);
  }, [stopAt]);
  return (stopAt ?? now) - start;
}

export function fmtTime(ms: number): string {
  const s = Math.max(0, Math.round(ms / 1000));
  const h = Math.floor(s / 3600), m = Math.floor((s % 3600) / 60), sec = s % 60;
  return h ? `${h}:${String(m).padStart(2, "0")}:${String(sec).padStart(2, "0")}` : `${m}:${String(sec).padStart(2, "0")}`;
}

/** Deterministic shuffle (mulberry32) so a quiz URL always means the same questions. */
export function seededShuffle<T>(arr: T[], seed: number): T[] {
  let a = seed >>> 0;
  const rnd = () => {
    a = (a + 0x6d2b79f5) >>> 0;
    let t = a;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
  const out = arr.slice();
  for (let i = out.length - 1; i > 0; i--) {
    const j = Math.floor(rnd() * (i + 1));
    [out[i], out[j]] = [out[j], out[i]];
  }
  return out;
}

/** True on screens wide enough for the two-column layout (PC / laptop / landscape tablet). */
export function useWide(query = "(min-width: 1024px)"): boolean {
  const get = () => typeof matchMedia === "function" && matchMedia(query).matches;
  const [wide, setWide] = useState(get);
  useEffect(() => {
    if (typeof matchMedia !== "function") return;
    const m = matchMedia(query);
    const on = () => setWide(m.matches);
    m.addEventListener("change", on);
    return () => m.removeEventListener("change", on);
  }, [query]);
  return wide;
}

/** Ignore shortcuts while typing in a field. */
export const typing = (e: KeyboardEvent) => {
  const t = e.target as HTMLElement | null;
  return !!t && (t.tagName === "INPUT" || t.tagName === "TEXTAREA" || t.tagName === "SELECT" || t.isContentEditable) && (t as HTMLInputElement).type !== "radio" && (t as HTMLInputElement).type !== "checkbox";
};

/** Global keyboard shortcuts (skipped while typing or when a modifier key is held). */
export function useKeys(map: Record<string, () => void>, enabled = true) {
  useEffect(() => {
    if (!enabled) return;
    const on = (e: KeyboardEvent) => {
      if (e.ctrlKey || e.metaKey || e.altKey || typing(e)) return;
      const tag = (e.target as HTMLElement | null)?.tagName;
      if ((e.key === "Enter" || e.key === " ") && (tag === "BUTTON" || tag === "A" || tag === "SUMMARY")) return; // native activation
      const f = map[e.key] ?? map[e.key.toLowerCase()];
      if (f) {
        e.preventDefault();
        f();
      }
    };
    addEventListener("keydown", on);
    return () => removeEventListener("keydown", on);
  });
}
