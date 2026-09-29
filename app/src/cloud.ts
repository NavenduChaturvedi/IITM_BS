/**
 * A2 cloud sync on Supabase (D41): email magic-link sign-in, per-user progress rows, private pack for allowlisted accounts.
 * Tables and row-level security: see supabase/migrations. Without VITE_SUPABASE_* config the app stays local-only and
 * the Supabase client is never downloaded.
 */
import { useSyncExternalStore } from "react";
import { merge } from "./srs";
import { store, type Change } from "./store";
import type { Item } from "./types";

const url = import.meta.env.VITE_SUPABASE_URL as string | undefined;
const key = import.meta.env.VITE_SUPABASE_PUBLISHABLE_KEY as string | undefined;
export const cloudEnabled = !!(url && key);

export type CloudUser = { id: string; email: string | null };
export type CloudStatus = {
  enabled: boolean; ready: boolean; user: CloudUser | null;
  sync: "idle" | "syncing" | "synced" | "error"; error: string | null;
  /** private packs this account can read, loaded after sign-in */
  privateItems: Record<string, Item[]>;
};

let status: CloudStatus = { enabled: cloudEnabled, ready: !cloudEnabled, user: null, sync: "idle", error: null, privateItems: {} };
const subs = new Set<() => void>();
const set = (p: Partial<CloudStatus>) => { status = { ...status, ...p }; for (const f of subs) f(); };
export const useCloud = () => useSyncExternalStore((f) => { subs.add(f); return () => subs.delete(f); }, () => status);
export const cloudStatus = () => status;

type SB = typeof import("./supabase");
let sb: Promise<SB> | null = null;
const load = () => (sb ??= import("./supabase").then((m) => { m.init(url!, key!); return m; }));

let unsubChanges: (() => void) | null = null;
let syncedFor: string | null | undefined; // user id the current sync belongs to (undefined = nothing yet)
const dirty = { attempts: new Set<string>(), flags: new Set<string>(), days: new Set<string>() };
let timer: ReturnType<typeof setTimeout> | null = null;

export function startCloud() {
  if (!cloudEnabled) return;
  load().then((m) =>
    m.onUser(async (u) => {
      // Supabase reports INITIAL_SESSION and SIGNED_IN (and token refreshes) for the same user: sync once per user
      if ((u?.id ?? null) === syncedFor) return;
      syncedFor = u?.id ?? null;
      unsubChanges?.();
      unsubChanges = null;
      if (!u) return set({ ready: true, user: null, sync: "idle", error: null, privateItems: {} });
      set({ ready: true, user: u, sync: "syncing", error: null });
      try {
        const remote = await m.pull();
        const merged = merge(store.get(), remote);
        store.replace(merged);
        await m.pushAll(merged);
        unsubChanges = store.onChange(onLocalChange);
        set({ sync: "synced" });
      } catch (e) {
        set({ sync: "error", error: msg(e) });
      }
      m.pullPrivate("python").then((items) => items?.length && set({ privateItems: { ...status.privateItems, python: items } })).catch(() => {});
    }),
  ).catch((e) => set({ ready: true, sync: "error", error: msg(e) }));
  addEventListener("pagehide", () => { void flush(); });
}

function onLocalChange(c: Change) {
  if (!c) return;
  (c.kind === "attempt" ? dirty.attempts : c.kind === "flag" ? dirty.flags : dirty.days).add(c.id);
  if (timer) clearTimeout(timer);
  timer = setTimeout(() => { void flush(); }, 1500); // one round-trip for a burst of answers
}

async function flush() {
  timer = null;
  if (!status.user || (!dirty.attempts.size && !dirty.flags.size && !dirty.days.size)) return;
  const batch = { attempts: [...dirty.attempts], flags: [...dirty.flags], days: [...dirty.days] };
  dirty.attempts.clear(); dirty.flags.clear(); dirty.days.clear();
  set({ sync: "syncing" });
  try {
    await (await load()).pushSome(store.get(), batch);
    set({ sync: "synced", error: null });
  } catch (e) {
    batch.attempts.forEach((id) => dirty.attempts.add(id)); // retried with the next change
    batch.flags.forEach((id) => dirty.flags.add(id));
    batch.days.forEach((d) => dirty.days.add(d));
    set({ sync: "error", error: msg(e) });
  }
}

/** Sends a one-time sign-in link. Resolves with an error message, or null on success. */
export async function signIn(email: string): Promise<string | null> {
  try {
    await (await load()).sendLink(email.trim());
    return null;
  } catch (e) {
    return msg(e);
  }
}

/** Files a "report a problem" row (works signed out too). Resolves with an error message, or null on success. */
export async function fileReport(r: import("./supabase").Report): Promise<string | null> {
  if (!cloudEnabled) return "Reporting needs the online version of the app.";
  try {
    await (await load()).report(r);
    return null;
  } catch (e) {
    return msg(e);
  }
}

export async function signOut() {
  await flush();
  await (await load()).signOut();
}

function msg(e: unknown): string {
  return String((e as { message?: string })?.message ?? e);
}
