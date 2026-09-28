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

## Then: app phases (unchanged, start only after D4)
Engine + SQL dojo, spaced repetition, explain-my-mistake button, deploy, contributions. See the old P4-P8 descriptions in git history if needed; re-plan them after the dataset exists.

## Budget
Credits are Claude Code usage. Unit-based ledger: record units and questions per session in PROGRESS.md. There is no per-page cost anymore. Stop on a unit boundary when usage runs low.
