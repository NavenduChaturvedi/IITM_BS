#!/usr/bin/env node
// Parse every $...$ / $$...$$ block of every text field with the vendored KaTeX.
// stdin: JSONL questions. stdout: one JSON line per item {id, blocks, errors:[{field, tex, message}]}.
const katex = require("../vendor/katex/katex.min.js");
const fs = require("fs");

const FIELDS = ["stem_md", "hint_md", "explanation_md"];
const RE = /\$\$([\s\S]+?)\$\$|\$([^$\n]+?)\$/g;

function blocks(text) {
  const out = [];
  if (!text) return out;
  let m;
  RE.lastIndex = 0;
  while ((m = RE.exec(text))) out.push({ tex: m[1] ?? m[2], display: m[1] !== undefined });
  return out;
}

const lines = fs.readFileSync(0, "utf8").split("\n").filter((l) => l.trim());
for (const line of lines) {
  const q = JSON.parse(line);
  const texts = FIELDS.map((f) => [f, q[f]]);
  for (const o of q.options || []) texts.push([`option:${o.id}`, o.text_md]);
  let n = 0;
  const errors = [];
  for (const [field, text] of texts) {
    for (const b of blocks(text)) {
      n++;
      try {
        katex.renderToString(b.tex, { throwOnError: true, displayMode: b.display, strict: "ignore" });
      } catch (e) {
        errors.push({ field, tex: b.tex, message: String(e.message).slice(0, 160) });
      }
    }
  }
  process.stdout.write(JSON.stringify({ id: q.id, blocks: n, errors }) + "\n");
}
