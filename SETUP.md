# SETUP (the cloud stuff)

## Repo layout
```
CLAUDE.md PLAN.md PROGRESS.md DECISIONS.md SOURCES.md
docs/EVAL.md docs/SETUP.md
prompts/tagging.md
schema/question.schema.json
taxonomy/taxonomy.seed.json   (-> taxonomy.json in P2)
data/raw/<subject>/{papers,banks,notes,syllabus}/   PRIVATE. never public.
data/interim/    page images, text dumps  (gitignored)
data/questions/<subject>.jsonl
data/review/     gold csvs, key_conflicts.csv
scripts/         pipeline (python)
app/             React + Supabase + Vercel
```
Subject folder names = taxonomy ids: `maths-1 maths-2 stats-1 stats-2 python dbms mad-1 english comp-thinking`.

## .gitignore (minimum)
```
data/interim/
*.env
.env*
node_modules/
__pycache__/
```
`data/raw/` IS committed to the **private** repo so a fresh cloud session can see it. If the code is ever open-sourced, move `data/raw/` to a separate private repo FIRST and scrub history. Do not skip this.

## Secrets
Keys live in environment variables only (cloud session secrets / Vercel / Supabase). Never in the repo, never in PROGRESS.md.

## Money: check BEFORE P3
- Which pool is the $100 in? API credits for scripts that call the API, and/or usage for the coding agent itself, may be different buckets. Verify in your account before assuming.
- Set a hard spend limit wherever the platform allows it.
- Weekly: compare the real usage page with the cost ledger in PROGRESS.md. If they diverge by more than ~30%, tell the agent to recalibrate its estimates.

## Tooling the pipeline expects
poppler-utils (pdftotext, pdfinfo, pdffonts, pdftoppm), PyMuPDF, sympy, numpy, scipy, pytest, jsonschema, Node 20+ (KaTeX, app), sql.js (SQL dojo), Pyodide (Python mode, P7).

## NV's 2-minute catch-up routine
Open PROGRESS.md. Read the newest session entry: Did / Blocked / Next. If it says CHECKPOINT, that is your task; nothing else moves until you do it.
