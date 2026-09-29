export type Option = { id: string; text_md: string };

export type Answer =
  | { type: "options"; option_ids: string[] }
  | { type: "numeric"; value: number; tolerance?: number | null }
  | { type: "sql"; reference_query: string; schema_id: string; order_matters?: boolean }
  | { type: "code"; mode?: "io"; reference_solution: string; tests: unknown[] }
  | { type: "none" };

export type Item = {
  id: string;
  kind: "mcq" | "msq" | "nat" | "comprehension_parent" | "sql" | "code_python";
  parent_id: string | null;
  order_in_parent: number | null;
  stem_md: string;
  options: Option[] | null;
  answer: Answer;
  hint_md: string | null;
  explanation_md: string | null;
  trap: string | null;
  difficulty: "easy" | "medium" | "hard" | null;
  week: number | null;
  topic_ids: string[];
  sub_topic: string | null;
};

export type Course = {
  id: string;
  name: string;
  level: string;
  count: number;
  unweeked: number;
  weeks: { week: number; title: string; count: number }[];
  topics: Record<string, string>;
  /** what a "week" is called in this course: official courses have weeks, practice packs have sets, the OPPE bank has sections */
  unit?: "week" | "set" | "section";
  /** one line under the list of weeks/sets */
  note?: string;
};

/** "Week" / "Set" / "Section" for a course (capitalised; lower-case with .toLowerCase()) */
export const unitName = (c: Pick<Course, "unit">) => (c.unit === "set" ? "Set" : c.unit === "section" ? "Section" : "Week");

/** One screen: a standalone question, or a comprehension parent with its children. */
export type Unit = { parent: Item | null; items: Item[] };

/** What a student entered for one item. */
export type Response = { sel: string[]; text: string };
export const emptyResponse = (): Response => ({ sel: [], text: "" });
