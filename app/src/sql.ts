import initSqlJs, { type Database, type SqlJsStatic } from "sql.js";
import wasmUrl from "sql.js/dist/sql-wasm.wasm?url";

let SQL: Promise<SqlJsStatic> | null = null;
const schemas = new Map<string, Promise<string>>();

export function sqlEngine(): Promise<SqlJsStatic> {
  SQL ??= initSqlJs({ locateFile: () => wasmUrl });
  return SQL;
}

function schemaText(id: string): Promise<string> {
  if (!schemas.has(id)) schemas.set(id, fetch(`./sql/${id}.sql`).then((r) => { if (!r.ok) throw new Error(`schema ${id} not found`); return r.text(); }));
  return schemas.get(id)!;
}

export type QueryResult = { columns: string[]; rows: unknown[][] };

/** Run one query on a fresh copy of the sample database (student queries cannot damage later runs). */
export function runOn(SQLs: SqlJsStatic, schema: string, query: string): QueryResult {
  const db: Database = new SQLs.Database();
  try {
    db.run(schema);
    const res = db.exec(query);
    const last = res[res.length - 1];
    return last ? { columns: last.columns, rows: last.values } : { columns: [], rows: [] };
  } finally {
    db.close();
  }
}

export async function runQuery(schemaId: string, query: string): Promise<QueryResult> {
  const [SQLs, schema] = await Promise.all([sqlEngine(), schemaText(schemaId)]);
  return runOn(SQLs, schema, query);
}
