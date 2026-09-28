/** Where a course's questions come from: the public static files, or the private pack loaded after sign-in. */
import { useCloud } from "./cloud";
import { useJson } from "./hooks";
import type { Course, Item } from "./types";

/** OPPE bank sections shown as "weeks" of the private Python course (the bank has no week numbers). */
export const PY_SECTIONS: { topic: string; title: string }[] = [
  { topic: "oppe-basics", title: "Data types, expressions and basics" },
  { topic: "oppe-data-processing", title: "Data processing" },
];

function pythonItems(raw: Item[]): Item[] {
  return raw.map((q) => ({ ...q, week: PY_SECTIONS.findIndex((s) => q.topic_ids.includes(s.topic)) + 1 || 1 }));
}

export function privateCourses(priv: Record<string, Item[]>): Course[] {
  const raw = priv.python;
  if (!raw?.length) return [];
  const items = pythonItems(raw);
  return [{
    id: "python", name: "Programming in Python (OPPE bank, private)", level: "foundation", count: items.length, unweeked: 0,
    weeks: PY_SECTIONS.map((s, i) => ({ week: i + 1, title: s.title, count: items.filter((q) => q.week === i + 1).length })),
    topics: Object.fromEntries(PY_SECTIONS.map((s) => [s.topic, s.title])),
  }];
}

export function useItems(courseId: string): { data: Item[] | null; error: string | null } {
  const cloud = useCloud();
  const isPrivate = courseId === "python";
  const pub = useJson<Item[]>(isPrivate ? null : `./data/${courseId}.json`);
  if (!isPrivate) return pub;
  const raw = cloud.privateItems.python;
  return raw ? { data: pythonItems(raw), error: null } : { data: null, error: cloud.user ? null : "Sign in to open this course." };
}
