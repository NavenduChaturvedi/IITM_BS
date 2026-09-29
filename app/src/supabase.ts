/** Supabase calls, in their own chunk (loaded by cloud.ts only when the app is configured). */
import { createClient, type SupabaseClient } from "@supabase/supabase-js";
import type { CloudUser } from "./cloud";
import type { Attempt, State } from "./store";
import type { Item } from "./types";

let db: SupabaseClient;

export function init(url: string, key: string) {
  // PKCE puts ?code= in the query string, so it never collides with the app's #/ hash routes
  db = createClient(url, key, { auth: { flowType: "pkce", detectSessionInUrl: true, persistSession: true } });
}

export function onUser(cb: (u: CloudUser | null) => void) {
  const { data } = db.auth.onAuthStateChange((_event, session) => {
    if (session && new URLSearchParams(location.search).has("code")) history.replaceState(null, "", location.pathname + location.hash);
    cb(session ? { id: session.user.id, email: session.user.email ?? null } : null);
  });
  return () => data.subscription.unsubscribe();
}

export async function sendLink(email: string) {
  const { error } = await db.auth.signInWithOtp({ email, options: { emailRedirectTo: location.origin + location.pathname } });
  if (error) throw error;
}

export async function signOut() {
  const { error } = await db.auth.signOut();
  if (error) throw error;
}

type Row = { item_id: string; correct: boolean; tries: number; wrong: number; ms: number; at: number; reps: number; interval_days: number; ease: number; due: string | null };

const toRow = (id: string, a: Attempt): Row => ({
  item_id: id, correct: a.correct, tries: a.tries, wrong: a.wrong, ms: Math.round(a.ms), at: Math.round(a.at ?? 0),
  reps: a.reps ?? 0, interval_days: a.interval ?? 0, ease: a.ease ?? 2.5, due: a.due ?? null,
});
const fromRow = (r: Row): Attempt => ({
  correct: r.correct, tries: r.tries, wrong: r.wrong, ms: Number(r.ms), at: Number(r.at), reps: r.reps, interval: r.interval_days, ease: r.ease, due: r.due,
});

/** Supabase caps a response at 1000 rows: page through. */
async function all<T>(table: string, cols: string): Promise<T[]> {
  const out: T[] = [];
  for (let from = 0; ; from += 1000) {
    const { data, error } = await db.from(table).select(cols).range(from, from + 999);
    if (error) throw error;
    out.push(...((data ?? []) as T[]));
    if (!data || data.length < 1000) return out;
  }
}

export async function pull(): Promise<State> {
  const [rows, flags, days] = await Promise.all([
    all<Row>("attempts", "item_id,correct,tries,wrong,ms,at,reps,interval_days,ease,due"),
    all<{ item_id: string }>("flags", "item_id"),
    all<{ day: string }>("activity_days", "day"),
  ]);
  return {
    attempts: Object.fromEntries(rows.map((r) => [r.item_id, fromRow(r)])),
    flags: Object.fromEntries(flags.map((f) => [f.item_id, true as const])),
    days: days.map((d) => d.day),
  };
}

async function upsert(table: string, rows: object[], onConflict: string, ignoreDuplicates = false) {
  for (let i = 0; i < rows.length; i += 500) {
    const { error } = await db.from(table).upsert(rows.slice(i, i + 500), { onConflict, ignoreDuplicates });
    if (error) throw error;
  }
}

export async function pushAll(s: State) {
  await upsert("attempts", Object.entries(s.attempts).map(([id, a]) => toRow(id, a)), "user_id,item_id");
  await upsert("flags", Object.keys(s.flags).map((item_id) => ({ item_id })), "user_id,item_id", true);
  await upsert("activity_days", s.days.map((day) => ({ day })), "user_id,day", true);
}

export async function pushSome(s: State, b: { attempts: string[]; flags: string[]; days: string[] }) {
  const rows = b.attempts.filter((id) => s.attempts[id]).map((id) => toRow(id, s.attempts[id]));
  const gone = b.attempts.filter((id) => !s.attempts[id]);
  if (rows.length) await upsert("attempts", rows, "user_id,item_id");
  if (gone.length) { const { error } = await db.from("attempts").delete().in("item_id", gone); if (error) throw error; }
  const on = b.flags.filter((id) => s.flags[id]);
  const off = b.flags.filter((id) => !s.flags[id]);
  if (on.length) await upsert("flags", on.map((item_id) => ({ item_id })), "user_id,item_id", true);
  if (off.length) { const { error } = await db.from("flags").delete().in("item_id", off); if (error) throw error; }
  if (b.days.length) await upsert("activity_days", b.days.map((day) => ({ day })), "user_id,day", true);
}

/** Empty unless this account's email is on the private allowlist (row-level security decides). */
export async function pullPrivate(subject: string): Promise<Item[]> {
  const rows = await all<{ payload: Item }>("private_items", "payload");
  return rows.map((r) => r.payload).filter((q) => q && (subject === "python" ? q.kind === "code_python" : true));
}

export type Report = { item_id: string; subject: string; reason: "wrong_answer" | "unclear" | "display" | "other"; note: string | null };

/** Insert-only table (D47): the API can file a report but never read one back. */
export async function report(r: Report) {
  const { error } = await db.from("reports").insert(r);
  if (error) throw error;
}
