/** Where a course's questions come from: the public static files, or the private pack loaded after sign-in. */
import { useMemo } from "react";
import { useCloud } from "./cloud";
import { useJson } from "./hooks";
import type { Course, Item } from "./types";

/** OPPE bank sections shown as "weeks" of the private Python course (the bank has no week numbers). */
export const PY_SECTIONS: { topic: string; title: string }[] = [
  { topic: "oppe-basics", title: "Data types, expressions and basics" },
  { topic: "oppe-data-processing", title: "Data processing" },
  { topic: "oppe-io", title: "I/O based problem solving" },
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
    unit: "section", note: "Problems from the OPPE practice banks, graded by running your code",
  }];
}

export function useItems(courseId: string): { data: Item[] | null; error: string | null } {
  const cloud = useCloud();
  const isPrivate = courseId === "python";
  const pub = useJson<Item[]>(isPrivate ? null : `./data/${courseId}.json`);
  const raw = cloud.privateItems.python;
  // build once per loaded pack: a new array on every render made Practice think the list changed and jump to question 1
  const data = useMemo(() => (raw ? pythonItems(raw) : null), [raw]);
  if (!isPrivate) return pub;
  return data ? { data, error: null } : { data: null, error: cloud.user ? null : "Sign in to open this course." };
}
