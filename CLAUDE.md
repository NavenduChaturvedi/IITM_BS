# CLAUDE.md

Project: **IITM Practice Platform**, a practice app for IIT Madras BS students (Foundation + Diploma).
Owner: Navendu (NV). He cannot watch every step. Your job: make progress safely, leave a paper trail, stop at gates.
Assume nothing survives between sessions except what is committed to this repo.

## Read order (every session)
1. `PROGRESS.md` (where we are)  2. `PLAN.md` (current phase + gate)  3. `DECISIONS.md`  4. `SOURCES.md`

## Hard rules
1. **One phase at a time.** Never start a phase before the previous gate passes. A gate marked CHECKPOINT needs NV: stop, write the handoff in PROGRESS.md, end the session.
2. **Done means tests pass.** Paste the command and its output into PROGRESS.md. No output, not done.
3. **Job #1 is the ORIGINAL question dataset** (docs/DATASET_SPEC.md). App work waits until it exists.
4. **Log every session** in PROGRESS.md before ending (template at top of that file), including estimated spend.
4. **Spend guard.** Before any batch of more than 20 vision pages or more than 50 LLM calls: run ONE unit, record its cost, project the total, and proceed only if the projection fits that phase's budget in PLAN.md. Over budget: stop, write it up, wait for NV.
5. **Answers have provenance.** Every question carries `answer_source` and `answer_verified`.
   Trust order: `official_key` > `computed` (sympy/numpy/scipy) > `independent_solve_match` > `third_party_key` > `llm_solved`.
   Never publish anything with `answer_verified = unverified`.
6. **Third-party answer keys contain errors.** Known example: "Limits & Continuity" Q16 says x^2 sin(1/x) is NOT differentiable at 0. It is (f'(0) = 0). Treat third-party keys as hints; verify by computation. Log every disagreement to `data/review/key_conflicts.csv`.
7. **Originality.** Generated questions must be original. `data/raw/` papers are style references only; never copy or closely paraphrase them; run the originality check in DATASET_SPEC step 8. Generated items are `license_status = publishable`; anything derived from raw text stays `private_reference_only`.
8. **No secrets in the repo.** Keys via environment only. NV's credits are Claude Code usage: generate in-session, no API key. `data/raw/` never becomes public (see docs/SETUP.md).
9. **Do not invent syllabus.** If a taxonomy node is not from an official syllabus, mark `taxonomy_source: "derived"`.
10. **Ask vs decide.** Irreversible, or costs more than $2, or touches the copyright rule: ask (write the question in PROGRESS.md and stop). Reversible and cheap: decide, log one line in DECISIONS.md.

## Conventions
- Pipeline: Python 3.11 in `scripts/`, tests with pytest. App: React + Supabase + Vercel. Math: KaTeX.
- Questions: JSONL, one file per subject in `data/questions/`, validated against `schema/question.schema.json`.
- Content is pre-generated and served static. Live LLM calls only for the "explain my mistake" button: server-side, rate-limited, per-user daily cap.
- Three question modes: `mcq/msq/nat` (pick approach / solve), `code_python`, `sql`. The engine is subject-agnostic; subjects are data packs.
- Small commits. Message says what and why.

## A good session
Start: read PROGRESS.md. Work: one gate's worth. End: PROGRESS.md updated, tests green, next step written so a fresh session (or NV) can catch up in 2 minutes.
