# PLAN (revised: dataset first)

NEW ORDER (NV's decision): build the ORIGINAL question dataset FIRST. App work starts after it exists.
Old P3 (PDF extraction pilot) is retired: nothing is extracted from PDFs at runtime. PDFs in data/raw are style references only.

## Phase D0. Prereqs (NV, short)
- Repo private (done). Claude Code usage is the credit pool (no API key needed).
- Optional: allow network access to study.iitm.ac.in so the agent can re-check syllabi before each course.
- Put the sample papers under data/raw/<subject>/ (style reference only; may stay uncommitted).

## Phase D1. Syllabus completion: DONE in planning chat (2026-09-28)
- All 21 non-project courses are filled from the official course pages: see docs/SYLLABUS.md and syllabus/official_syllabus.json.
- Agent task now: spot-check any course before its generation run (course pages change between terms). If the network allows, re-fetch the course's `source_url` and diff weeks; log changes in DECISIONS.md.

## Phase D2. Generation harness (agent)
- scripts/verify/: helpers for computed answers (sympy/numpy), SQL runner (sqlite), Python runner, originality checker vs data/raw, schema validator, dedupe.
- scripts/review.html (one question per screen; phone friendly; KaTeX vendored locally).
- Accept: unit tests pass; harness demo generates and verifies 5 sample questions end to end.

## Phase D3. Generate, course by course (agent) with CHECKPOINT D per course
Follow docs/DATASET_SPEC.md exactly. Order and targets are in that file. After each course: NV reviews 20 items (>= 90% acceptable) before the next course starts.

## Phase D4. Merge + publish-readiness (agent)
- Combined index, per-topic counts, gaps report, difficulty and format distribution report.
- Confirm every published item has license_status publishable and a verified answer.

## App phases (re-planned 2026-09-28 after D4; stack per CLAUDE.md: React + Supabase + Vercel, KaTeX)
Data contract: `scripts/export_app_data.py` turns data/questions/*.jsonl into static JSON the app loads. Public builds get
publishable items only; private items (Python bank) never enter a public bundle.

### A1. Practice engine, static, no backend (agent)
- app/ (Vite + React + TypeScript). Course -> week -> question player. Modes: mcq, msq, nat (tolerance), comprehension groups,
  sql (graded in the browser with sql.js against data/sql/<schema>.sql, result sets compared, order only if order_matters).
- Markdown + KaTeX + code blocks; hint, explanation and trap after checking; per-session score; progress in localStorage.
- Phone first (IITM students practise on phones).
- Accept: grading unit tests (vitest) pass incl. every stored item graded correct by its own key; `npm run build` passes;
  Playwright smoke test answers one item of each kind in the built app. Output pasted in PROGRESS.md.

### A2. Accounts, progress sync, spaced repetition, private pack (built 2026-09-28; waiting on NV: Supabase auth URLs + Vercel env vars)
- Supabase auth (email magic link, PKCE), attempts table, per-question schedule (SM-2 style) and a "due today" queue.
- Private pack (Python bank, code_python): served only to NV's account (RLS), graded in the browser with Pyodide.

### A3. Deploy (CHECKPOINT: NV connects the repo to Vercel)
- Vercel static deploy of app/, env vars for Supabase, preview deploys per push.

### A4. "Explain my mistake" (CHECKPOINT: needs an LLM API key and a daily cap decision by NV)
- Server-side function, rate-limited, per-user daily cap. Nothing else calls an LLM live.

### A5. Contributions and reports (later)
- "Report a problem" on each question -> review queue. DONE 2026-09-29 (D47): insert-only `reports` table, triage via dashboard/SQL.

## Budget
Credits are Claude Code usage. Unit-based ledger: record units and questions per session in PROGRESS.md. There is no per-page cost anymore. Stop on a unit boundary when usage runs low.
