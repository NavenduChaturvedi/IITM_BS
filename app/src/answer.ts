import { gradeNumeric, gradeOptions, sameResult } from "./grade";
import type { Item, Response } from "./types";

// sql.js (~1 MB wasm) loads only when a SQL question is run
export const runQuery = (schema: string, query: string) => import("./sql").then((m) => m.runQuery(schema, query));

export const isEmpty = (q: Item, r: Response) => (q.answer.type === "options" ? r.sel.length === 0 : r.text.trim() === "");

export async function gradeResponse(q: Item, r: Response): Promise<boolean> {
  if (isEmpty(q, r)) return false;
  switch (q.answer.type) {
    case "options":
      return gradeOptions(q, r.sel);
    case "numeric":
      return gradeNumeric(q, r.text);
    case "sql": {
      try {
        const [mine, ref] = await Promise.all([runQuery(q.answer.schema_id, r.text), runQuery(q.answer.schema_id, q.answer.reference_query)]);
        return sameResult(mine.rows, ref.rows, q.answer.order_matters ?? false);
      } catch {
        return false;
      }
    }
    default:
      return false;
  }
}

export const LETTERS = "ABCDEFGH";
