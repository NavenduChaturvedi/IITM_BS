# PLAN

Phases run in order. Each has acceptance tests and a gate. CHECKPOINT = stop for NV.

## Budget (starting hypothesis for the $100; re-plan after the P3 pilot measures real cost)
| Bucket | Cap |
|---|---|
| P3 pilot | $3 |
| P5 scale ingestion (text + vision) | $20 |
| P6 variant generation + verification | $30 |
| App / engine build (only if agent usage draws from the same pool; NV to confirm) | $25 |
| Untouchable reserve | $20 |
Agent logs estimated spend every session (PROGRESS.md). NV checks the real usage/billing page weekly. Nothing here is verified against how NV's credits are actually metered.

---
## P0. NV setup (30-60 min, no thinking required)
- Create a **private** repo; add these docs at the root.
- Put files under `data/raw/<subject>/{papers,banks,notes,syllabus}/` (layout in docs/SETUP.md).
- Download the official syllabus PDF for each course you have material for into `data/raw/<subject>/syllabus/`.
- Confirm which credit pool the $100 is in and set a spend cap there.
- **Gate:** repo exists, `CLAUDE.md` at root, `data/raw/` populated.

## P1. Inventory (agent)
- `scripts/inventory.py`: for every PDF: page count, text layer yes/no (pdffonts), tier guess (A clean-text bank / B official exam export / C notes / S screenshot-style), answer-key presence heuristic, duplicate detection (file hash + title similarity).
- Output `data/interim/INVENTORY.json` and refresh the table in SOURCES.md.
- **Accept:** `python scripts/inventory.py --check` exits 0; every file under data/raw appears exactly once; duplicates listed.

## P2. Taxonomy (agent)
- Turn `taxonomy/taxonomy.seed.json` into `taxonomy/taxonomy.json` for **maths-2** and **stats-2** first, using official syllabus PDFs plus the material. Other subjects stay `todo` until their gate.
- **Accept:** JSON validates; every syllabus week has at least one topic; ids are kebab-case and stable; derived nodes flagged `taxonomy_source: "derived"`.

## P3. Pilot ingestion (agent) -> CHECKPOINT A
Scope is deliberately tiny:
- Tier A pilot: **Maths 2 End Term Sample Paper #1 only**.
- Tier B pilot: **one** official exam export (`Sem2_Maths2` file), whole file.
- Tier B method: text layer gives question number/id, type, marks, short-answer values, option ids. Rendered page images (pdftoppm, ~150-200 dpi) give stems, math, options, and the correct/incorrect marks. Join on official question id. Drop boilerplate items (the "ARE YOU SURE YOU HAVE TO WRITE EXAM FOR THIS SUBJECT" 0-mark item). Files can start mid-question and sittings overlap: dedupe on official question id, then normalized-stem hash.
- Tier A method: pdftotext, NFKC-normalize (Stats files use Unicode math italics), split into questions, keep comprehension parent/child links.
- Then: schema-validate, tag (prompts/tagging.md), verify answers (docs/EVAL.md), write `data/questions/*.jsonl`.
- **Report:** cost per page for each tier, defect types, projected cost of the full corpus.
- **Accept (automatic):** schema 100%; KaTeX parses >= 98% of math; each MCQ has exactly one correct option; numeric answers verified by code where possible.
- **CHECKPOINT A (NV, ~20 min):** review 30 random items with the review page (docs/EVAL.md). Need topic >= 90% and method >= 80%. Below that: fix prompt, rerun, max 3 loops, then escalate.
- **Cost gate:** if the projected full-corpus ingestion is over the P5 cap, stop and re-plan (skip vision for low-value files, sample instead of everything).

## P4. Engine + SQL dojo MVP (agent) -> CHECKPOINT B
- Engine: session flow (see question, commit to an approach or answer, get feedback), mistake log, simple spaced repetition (Leitner-style boxes), static JSON content, KaTeX, Supabase auth.
- SQL dojo: SQLite-in-browser (sql.js), 3-4 original sample schemas, original generated problems, auto-check by comparing result sets against a reference query. **Needs no PDFs.**
- "Explain my mistake": server-side, rate-limited, daily cap per user.
- **Accept:** unit tests for the scheduler; e2e test completes a 10-question session; build passes; deploy preview URL works.
- **CHECKPOINT B (NV):** use it for a day on real DBMS practice. If it feels bad, say why; fix before scaling.

## P5. Scale ingestion, one pack at a time (agent)
Order: maths-2, stats-2 (we have real material), then maths-1, stats-1, then others as files arrive. Each pack passes the CHECKPOINT A metrics on its own 30-item sample before it is enabled. Key conflicts logged, never silently overwritten.

## P6. Variant generation + verification (agent)
- From each verified seed question, generate N **new** problems (new numbers, contexts, wording), with answers **computed by code** (sympy/numpy/scipy). A second independent solve must agree; mismatches are rejected and logged.
- Distractors come from a per-topic list of common mistakes (seeded from the PYQ notes' "Exam pattern" lines).
- Provenance: `source.type = generated`, `parent_seed_id` set, `license_status = publishable`.
- **Accept:** 100% of published items have `answer_verified` in {official, computed_match, independent_solve_match, manual}.

## P7. Python code mode (agent)
- In-browser Pyodide runner. Test cases generated per problem, then validated: reference solution must pass all tests, and at least one deliberately buggy variant must fail.
- Source: OPPE banks as private reference; public items generated.

## P8. Polish + deploy -> CHECKPOINT C
- Contributions flow (students submit questions), moderation queue, analytics that respect privacy.
- **CHECKPOINT C (NV):** decide what is public. Re-read DECISIONS.md D1. Confirm `data/raw/` is not in the deployed artifact or repo history if the repo is ever made public.
