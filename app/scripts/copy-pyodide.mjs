// Self-host Pyodide (Python in the browser) under public/pyodide so code questions need no third-party CDN.
import { copyFileSync, mkdirSync } from "node:fs";
import { dirname, join } from "node:path";
import { createRequire } from "node:module";

const require = createRequire(import.meta.url);
const src = dirname(require.resolve("pyodide/package.json"));
const out = join(dirname(new URL(import.meta.url).pathname), "..", "public", "pyodide");
mkdirSync(out, { recursive: true });
for (const f of ["pyodide.mjs", "pyodide.asm.js", "pyodide.asm.wasm", "python_stdlib.zip", "pyodide-lock.json"]) copyFileSync(join(src, f), join(out, f));
console.log(`pyodide -> ${out}`);
