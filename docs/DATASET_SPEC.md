# DATASET SPEC: the original question database (this is job #1)

Goal: 15 ORIGINAL, verified, exam-relevant questions per course-week (D20), stored as JSONL against `schema/question.schema.json`, tagged to the official syllabus. Everything is generated. Nothing is extracted from PDFs at runtime. Papers in data/raw are used only to learn style (docs/QUESTION_STYLES.md), never copied.

## Targets (per course; REVISED 2026-09-28 by NV: 15 per week, see D20; the numbers below are the old pre-D20 targets)
| Course | Code | Weeks | Target | Notes |
|---|---|---|---|---|
| Maths 1 | BSMA1001 | 12 | 350 | numeric-heavy; graph algorithms traced by code |
| Stats 1 | BSMA1002 | 12 | 350 | counting/probability computed by code |
| Computational Thinking | BSCS1001 | 12 | 300 | pseudocode traces run by a mini interpreter or Python |
| English I | BSHS1001 | 12 | 200 | original passages; speaking/listening weeks via text scenarios |
| Maths 2 | BSMA1003 | 11 | 350 | sympy/numpy |
| Stats 2 | BSMA1004 | 12 | 350 | scipy; weeks 7-11 sub-topics inferred |
| Python | BSCS1002 | 12 | 250 theory + 100 code tasks | code tasks with tests |
| English II | BSHS1002 | 12 | 200 | original passages |
| DBMS | BSCS2001 | 12 | 250 theory + 150 SQL tasks | sqlite verification |
| PDSA | BSCS2002 | 12 | 250 theory + 100 code tasks | traces run in Python |
| MAD I | BSCS2003 | 12 | 250 | Flask/HTML/CSS/REST; run snippets where possible |
| Java | BSCS2005 | 12 | 250 theory + 80 code tasks | compile/run if a JDK exists, else mark unverified and reject |
| MAD II | BSCS2006 | 12 (W12 = project) | 220 | JS/Vue; run JS snippets with node |
| System Commands | BSSE2001 | 8 | 200 | run every command in a sandbox to get output |
| MLF | BSCS2004 | 12 | 300 | numpy/sympy |
| BDM | BSMS2001 | 12 | 250 | ratio/elasticity computed by code |
| MLT | BSCS2007 | 12 | 300 | hand-computable examples verified with numpy/sklearn |
| MLP | BSCS2008 | 12 | 200 | code-reading; run with sklearn |
| Business Analytics | BSMS2002 | 8 | 150 | scipy/statsmodels outputs |
| Intro DL and GenAI | BSDA2001 | 12 | 250 | shape/param arithmetic by code |
| Tools in Data Science | BSSE2002 | 8 modules | 100 (LOW priority) | conceptual only |
Total is roughly 5,000 theory questions plus about 500 code/SQL tasks. Projects (BSCS2003P, BSCS2006P, BSCS2008P, BSMS2001P, BSDA2001P) have no bank. Quality beats count: stop a unit early if verification pass rate falls below 85% and report.

## Unit of work
One unit = (course, week). Generate a pool of about 30, keep the 15 most exam-relevant (scripts/gen/select.py), blind-verify those 15, then commit. Never hold more than one unit unsaved.

## Per-unit recipe
1. Read the week's official title and outcomes from `syllabus/official_syllabus.json`. Expand into 6-10 concrete sub-topics (mark `syllabus_confidence: "official" | "inferred"`).
2. Choose archetypes from docs/QUESTION_STYLES.md for that course; spread across sub-topics.
3. Apply the mixes: difficulty 35/45/20, format 40 MCQ / 20 MSQ / 30 NAT / 10 comprehension child, trap in about 1 of 3.
4. Generate with fresh numbers, contexts, wording.
5. **Answer by code** wherever possible (sympy, numpy, scipy, python for traces, sqlite for SQL, run Java/bash if available). The model must not "eyeball" numeric answers.
6. **Blind re-solve:** a second pass sees only the stem and options (not the answer) and solves. Disagreement -> fix or drop. Log the rate.
7. Write explanation (2-4 lines, names the method) and hint (one line, no answer). Hints for Maths 2 reuse the "Exam pattern" idea: name the trap, not the answer.
8. **Originality check:** compute n-gram overlap and numeric-signature match against every file text under data/raw; reject items with high overlap (start at more than 30% 5-gram overlap or identical numbers plus identical structure). Log rejects.
9. Validate against the schema; dedupe within the dataset (normalized-stem hash plus near-duplicate check).
10. Tag: subject, week, topic_ids, methods, difficulty, `source.type = generated`, `license_status = publishable`, `answer_source = computed | independent_solve_match`, `answer_verified` accordingly.
11. Append to `data/questions/<course>.jsonl`; update PROGRESS.md counts.

## Quality gates
- Per unit: schema 100%; verification pass at least 85%; originality rejects logged.
- Per course (CHECKPOINT D, NV, ~15 min on phone): review 20 random items (review.html). Need at least 90% acceptable (correct answer, clear stem, right topic). Fail -> fix generator instructions for that course, regenerate, max 3 loops.
- Sentinel/edge items (limits, DNE, non-differentiable) get extra scrutiny: each needs a computed or proved justification in the explanation.

## Course order (REVISED 2026-09-28, D21)
1. BSMA1003 Maths 2 (done), then BSCS2001 DBMS (+ SQL tasks), BSCS2003 MAD I.
2. BSMA1004 Stats 2, BSCS2002 PDSA.
3. BSMA1001 Maths 1, BSMA1002 Stats 1, BSCS1002 Python, BSCS1001 Computational Thinking.
4. BSCS2005 Java, BSSE2001 System Commands, BSCS2004 MLF, BSCS2007 MLT, BSCS2008 MLP.
5. BSCS2006 MAD II, BSMS2001 BDM, BSMS2002 Business Analytics, BSDA2001 Intro DL and GenAI.
6. BSHS1001 / BSHS1002 English, then BSSE2002 TDS (lowest priority).

## Session hygiene (usage is metered, not unlimited)
- NV's credits are Claude Code usage, not an API key. Do all generation in-session.
- One course per session where possible. After every unit: write file, update PROGRESS.md, commit. If usage is about to run out, stop on a clean unit boundary and write the next step.
- Record how many units and questions each session produced; that is the real cost ledger.
