# PROGRESS

## Status
| Phase | Name | State | Gate |
|---|---|---|---|
| D0 | Prereqs (NV) | Repo private: done. data/raw has PDSA notes + Python banks only; no papers yet for maths-2, stats-2, dbms, mad-1 (see docs/READINESS.md) | |
| D1 | Syllabus completion | DONE (21/21 complete; re-fetch blocked by network, nothing pending) | |
| D2 | Generation harness | DONE (tests pass, 5-question demo end to end) | |
| D3 | Generate per course | maths-2 DONE (165, CHECKPOINT D passed loop 2). DBMS DONE (180, CHECKPOINT D 19/20). MAD I DONE (180, CHECKPOINT D 18/20). stats-2 DONE (180, CHECKPOINT D 18/20). PDSA DONE (180, CHECKPOINT D 20/20). maths-1 DONE (180, CHECKPOINT D 19/20). sql practice pack DONE (64, CHECKPOINT D 18/20, D49). Python: 245 private bank items (169 function D32 + 76 stdin/stdout D44) | CHECKPOINT D per course |
| D4 | Merge + readiness report | DONE: data/index.json + docs/READINESS.md, publish check PASS (`python scripts/build_index.py`) | |
| A1 | Static practice engine (app/) | DONE: vitest 8, Playwright 7 (phone width, every question swept) | |
| A2 | Accounts, sync, spaced repetition, private Python pack | LIVE: NV signed in on iitm-bs-five.vercel.app 2026-09-28 20:05 UTC (magic link, PKCE, pulls + private pack 200 in Supabase edge logs). Write path (answer -> row) still to confirm | |
| A3 | Deploy | DONE by NV (Vercel project iitm-bs) | |
| A4-A5 | Explain my mistake, contributions | A4 DEFERRED by NV (API cost out of budget, D46); A5 report button LIVE (D47) | CHECKPOINT |

## NV to-do (things only NV can do; read this out when NV asks "anything left on my end?")
- [ ] Live sync test: answer a question on PC, sign in on phone, see it synced (confirms the attempts write path; Claude then checks the DB).
- [ ] Python course, section 3 "I/O based problem solving": solve one problem on the live site (first live run of the stdin/stdout grader), and confirm Next works in the Python course.
- [ ] SQL practice: solve one problem on the live site.
- [ ] Only before inviting classmates: custom SMTP for Supabase sign-in emails (the built-in sender allows a few emails per hour).

## Dataset counts (update every unit)
<!-- COUNTS:BEGIN (scripts/gen/counts.py) -->
| Course | Target | Done (answerable) | Verified | Rejected | Weeks done |
|---|---|---|---|---|---|
| dbms (BSCS2001) | 180 | 180 | 180 | 2 | 1,2,3,4,5,6,7,8,9,10,11,12 |
| mad-1 (BSCS2003) | 180 | 180 | 180 | 0 | 1,2,3,4,5,6,7,8,9,10,11,12 |
| maths-1 (BSMA1001) | 180 | 180 | 180 | 0 | 1,2,3,4,5,6,7,8,9,10,11,12 |
| maths-2 (BSMA1003) | 165 | 165 | 165 | 0 | 1,2,3,4,5,6,7,8,9,10,11 |
| pdsa (BSCS2002) | 180 | 180 | 180 | 1 | 1,2,3,4,5,6,7,8,9,10,11,12 |
| python (?) | ? | 245 | 245 | 0 | - |
| sql (DBMS companion) | 64 | 64 | 64 | 0 | 1,2,3,4,5,6,7,8 |
| stats-2 (BSMA1004) | 180 | 180 | 180 | 0 | 1,2,3,4,5,6,7,8,9,10,11,12 |
<!-- COUNTS:END -->

## Cost ledger (estimates, USD)
| Date | Phase | What ran | Est. cost | Running total |
|---|---|---|---|---|
| 2026-09-28 | D2+D3 | Claude Code usage only (no API key). 11 units, 352 answerable generated, 349 accepted; 11 blind re-solve subagent runs (~70-80k tokens each) | cannot estimate in USD from inside the session; check the usage page | ? |
| 2026-09-28 | D3 (cont.) | PDSA 12 units + Python bank ingest: 3 blind runs (~85-100k tokens each), 1 opus reviewer (~70k) | USD not estimable in-session | ? |
| 2026-09-28 | D3 (cont.) | DBMS 12 units + MAD I 12 units + stats-2 12 units = 36 units, 540 answerable accepted (about 1 blind run per unit, 2 top-ups, 3 opus reviewer runs) | ~45 subagent runs x ~65-90k tokens; USD not estimable in-session | ? |

## Session log (newest first)
### 2026-10-16 / CI fix: `ping` job in Supabase keep-alive
- **Did:**
  - Investigated Actions run `38704511796`, job `ping` (`116320469143`) via MCP logs.
  - Root cause: runner DNS resolution failure for the Supabase hostname (`curl: (6) Could not resolve host ...supabase.co`), leading to `HTTP 000` and hard failure.
  - Patched `.github/workflows/supabase-keepalive.yml` so unresolved DNS / `HTTP 000` is treated as a warning + skip for that run, while real API-side non-200 responses still fail.
  - Added a small safety fix to only print `body.txt` when it exists.
- **Evidence:**
```
$ github actions logs (job 116320469143)
  -> curl: (6) Could not resolve host: xvmautbrrhlymlkjzhlf.supabase.co
  -> attempt 1/2/3: HTTP 000
  -> Process completed with exit code 1

$ git diff -- .github/workflows/supabase-keepalive.yml
  -> added DNS pre-check via getent; added HTTP 000 warning-skip path; guarded body.txt cat

$ local shell validation
  scenario1 (unresolvable host): exits 0 via skip path
```
- **Cost:** negligible (workflow-only fix, no model/API batch usage).
- **Next step:** let the scheduled keep-alive run once; if DNS recovers, normal 200 path continues; if DNS fails again, run is non-blocking and emits warning.

### 2026-09-29 (cont.) / SQL practice pack (D48, D49)
- **Did:**
  - Told NV plainly that the "SQL dojo" was a plan name and was never built: only 3 SQL items exist, in DBMS W2-W3.
  - Built it: `scripts/gen/sql/problems.py` has 64 hand-written tasks, each with a reference query, 8 per set. The data has deliberate NULL traps, e.g. NOT IN with a NULL winner, COUNT(*) vs COUNT(col), AVG skipping NULLs.
  - Every reference was run and checked against a hand-worked answer.
  - A blind sonnet agent wrote its own query for all 64: 100% agreement. Two Set 8 items were near-duplicates of Set 5 ones and were replaced (each re-solved blind).
  - App: the course shows "Sets" / "S1..S8" instead of weeks, and the private Python course shows "Sections". A new e2e test types a wrong query and then the right one on the first problem, and checks the grading in the browser.
- **CHECKPOINT D (delegated, D22):**
  - Opus reviewer: **18/20**. Rows: `data/review/qa_agent_sql_2026-09-29.csv`.
  - Both rejects were stems where a LEFT JOIN answer would add a zero row ("each outlet city", "each team_id"). Both were reworded to "... that has at least one ..." and re-solved blind (agree).
  - Also fixed: a trap note that called the NULL-winner match a draw.
  - Left as is: explanations only state the grading rule (the app shows the reference query and the trap next to them); two traps that this data does not actually trigger.
- **Evidence:**
```
$ python -m scripts.gen.unit finalize sql <1..8>    -> every set 8/8, blind agreement 100%
$ python -m scripts.gen.counts                      -> sql (DBMS companion) | 64 | 64 | 64 | 0 | 1..8
$ python scripts/validate_questions.py              -> sql.jsonl: 64 items, 0 errors
$ python -m scripts.gen.recheck_originality sql     -> checked 1199 publishable items: 0 fail
$ python scripts/export_app_data.py                 -> 1129 answerable items in 7 courses
$ python -m pytest -q                               -> 46 passed
$ cd app && npx vitest run                          -> 17 passed
$ npm run build && npx playwright test              -> 29 passed, 5 skipped (new: SQL practice grading in the browser)
```
- **Cost:** 1 blind run (~80k tokens), 3 one-item re-solves, 1 opus reviewer (~78k).
- **Next step:** NV's choice. The parked live tests remain (sync write path, Python I/O and SQL on the live site).

### 2026-09-29 (cont.) / A5 report-a-problem button
- **Did:**
  - Migration `20260929120000_a5_question_reports.sql` applied to the live project: an insert-only `reports` table.
  - App: a flag icon next to the bookmark. It opens a box with 4 reason chips, an optional note, Send and Cancel, then shows a thank-you. It is hidden when the app has no Supabase config and in quiz review mode.
  - Answered NV about the "SQL dojo" (D48): it was never built as its own section.
- **Evidence:**
```
$ cd app && npx tsc --noEmit && npx vitest run    -> Tests 17 passed
one-off Playwright run on a build with fake Supabase config, network intercepted (desktop + Pixel 7): 2 passed;
  POST /rest/v1/reports body = {item_id, subject:"pdsa", reason:"wrong_answer", note:"I get 12, not 10"}
live DB, SET ROLE anon: insert succeeds, select count = 0 (rolled back, nothing left behind)
Supabase security advisor: no new lints (only 'leaked password protection', n/a: magic-link sign-in only)
```
- **NV, how to read reports:** Supabase dashboard -> Table editor -> `reports`, or ask Claude to "triage reports". Claude then reads them via SQL, fixes items, and sets `status`.
- **Next step:** NV's choice. Options: SQL practice section (D48); the parked live tests.

### 2026-09-29 (cont.) / Python OPPE bank, I/O half (D44)
- **Did:**
  - All 140 I/O problems in the bank read like "n lines: swap pairs, then reverse odd ones". There's no input format, and only 11 have any example, so they can't be graded as they stand.
  - Pipeline (`scripts/gen/python/io_prep.py`, `io_build.py`):
    1. A spec agent that saw the bank code restates each problem in its own words, with input and output formats and 4 test inputs.
    2. The bank's reference program is run on those inputs to get the expected outputs.
    3. A blind agent solves each problem from the stem alone.
    4. An item is kept only if the blind program prints the reference's output on all 4 tests. Grading ignores trailing spaces and blank lines, as OPPE does.
  - Result: 132/132 agreed. Of the 140:
    - 8 left out because the bank itself is off: 3 need files, 1 prints an extra line, and 4 have titles that contradict the code ("upper half" diamonds that print the full diamond, "zigzags" that draw an X).
    - 56 left out as cross-bank repeats.
    - **76 unique items kept.** Reasons for every exclusion are in `data/review/python_io/conflicts.csv`.
  - App: `run_io` in the Pyodide harness swaps stdin and stdout per test. The test list shows input, expected output and your output side by side. The badge now reads "read input, print output", and there is a third Python section, "I/O based problem solving".
  - Supabase: 76 rows upserted into `private_items` (245 total). MD5 digest over id, stem, reference and tests is identical to the local file: `f922fb9971d22bec9d10795a6116bf37`.
- **Evidence:**
```
$ python -m scripts.gen.python.io_build finalize   -> io items kept 76, left out 64; python.jsonl now 245
$ python scripts/validate_questions.py             -> python.jsonl: 245 items, 0 errors
$ python -m pytest -q                              -> 46 passed (incl. every I/O reference prints its expected output; harness io mode)
$ cd app && npx vitest run                         -> Tests 17 passed
$ npm run build && npx playwright test             -> 27 passed, 5 skipped (new: Pyodide worker reads input() and compares printed output)
$ python scripts/export_app_data.py                -> public export unchanged: 1065 items, no private items
```
- **Cost:** 4 spec runs + 4 blind runs (sonnet, ~65-70k tokens each, ~540k total), plus ~160 KB of SQL through the Supabase connector.
- **Mistake, owned:** I did not dedupe before the agent runs. The two banks repeat about half their I/O problems, so about 40% of that spend went on duplicates. Future bank ingests dedupe by title and code first (D45).
- **Next step:** A4 deferred by NV (D46). Open options: another course pack, A5 (report-a-problem button, free), or the parked live tests (sync write path, Python I/O on the live site).

### 2026-09-29 / Maths 1 (BSMA1001) complete + CHECKPOINT D (delegated); Supabase keep-alive
- **Did:**
  - Maths 1 W1-W12 generated from sympy-computed generators (`scripts/gen/maths1/`). NV's 9 practice sheets are a style guide only and sit in `data/raw/maths-1/sheets/` (private, originality corpus) (D43).
  - W10/W11 (graph algorithms) re-home PDSA graph generators as maths-1 items, plus new adjacency-matrix and transitive-closure items. W12 is a revision mix.
  - First finalize of W7/W8/W9/W12 rejected 7 items for raw LaTeX in explanations: wrapped them in `$...$` and rebuilt. The blind answers carried over because the views were identical.
  - Keep-alive workflow `.github/workflows/supabase-keepalive.yml` (D42), committed earlier this session.
- **CHECKPOINT D (D22):**
  - Independent opus reviewer, 20 random items (`review_maths-1_2026-09-29.jsonl`): **19/20 acceptable (95%)**, all 20 stored answers recomputed correct. Rows: `data/review/qa_agent_maths-1_2026-09-29.csv`.
  - The one reject was an unbased `\log 2` in an integral limit (ln vs log10 ambiguity). Fixed: `ln_notation` in W8/W9 stems, and that item was re-solved blind (answer 1, agrees).
  - Also fixed: the wrong seq-limit explanation (it used the typed leading coefficient, not the combined one), "− -4" / "+ -1" sign glitches, and the sum-product trap text for the 1/α+1/β variant.
  - Left as is: bare-number explanations on relabelled PDSA graph items, W12 items keep their original topic tag, one number-systems item tagged sets-venn.
- **Evidence:**
```
$ python -m scripts.gen.unit finalize maths-1 <w>   -> every week 15/15 answerable, blind agreement 100%, 0 originality rejects
$ python -m scripts.gen.counts                      -> maths-1 (BSMA1001) | 180 | 180 | 180 | 0 | 1..12
$ python scripts/validate_questions.py              -> maths-1.jsonl: 192 items, 0 errors
$ python -m scripts.gen.recheck_originality maths-1 -> checked 1135 publishable items against 15 raw files: 0 fail
$ python scripts/build_index.py                     -> index 1304 records; publish check PASS
$ python scripts/export_app_data.py                 -> 1065 answerable items in 6 courses (maths-1 added)
$ python -m pytest -q                               -> 44 passed
$ cd app && npx vitest run                          -> Tests 17 passed
$ npm run build && npx playwright test              -> 26 passed, 4 skipped
```
- **Cost:** 2 sonnet blind runs (~90k tokens each), 1 tiny sonnet re-solve, 1 opus reviewer (~75k). USD not estimable in-session.
- **Keep-alive:** NV added the secrets `SUPABASE_URL` and `SUPABASE_PUBLISHABLE_KEY`. A manual run (workflow_dispatch, run 36532494241, 2026-09-29 06:42 UTC) succeeded: the REST query returned 200. From now on it runs on the cron.
- **Still deferred by NV:**
  - Live write-path test (answer -> attempts row -> phone sync).
  - Python Next-button check on the live site.
- **Next step:** Python I/O half or A4 (explain my mistake), NV's pick. A4 is behind a CHECKPOINT in PLAN.md.

### 2026-09-28 (cont.) / A2 on Supabase + Python pack in the app
- **Did:** Firebase attempt reverted (D40). Supabase project `iitm-practice` (Mumbai) with RLS-protected progress tables and an email allowlist for the private pack (D41, migration in supabase/migrations/). 169 Python bank items uploaded to `private_items`; NV's email allowlisted. App: email magic-link sign-in in the sidebar, merge of this device with the cloud, batched sync, spaced repetition with a "Due for review" queue per course, Python course (2 OPPE sections) visible only to allowlisted accounts, code editor with "Run tests" on self-hosted Pyodide in a Web Worker (20 s kill switch).
- **Evidence:**
```
$ cd app && npx vitest run                 -> Tests 17 passed (incl. SRS schedule + device/cloud merge)
$ npm run build && npx playwright test     -> 24 passed, 4 skipped (desktop-only tests in the phone run); incl. due-review queue and Pyodide grading code in a real browser worker
$ python -m pytest -q                      -> 44 passed (incl. every Python reference solution passes the in-browser harness)
Supabase security advisor                  -> 0 lints
```
- **Live check (2026-09-28 20:05 UTC, Supabase edge logs):** OTP sent -> verify -> PKCE token -> attempts/flags/activity_days/private_items all 200; 1 user, email on allowlist. Found and fixed: the initial sync ran twice (INITIAL_SESSION + SIGNED_IN). Still to confirm: an answered question appears as an attempts row.
- **Previously not verified here (sandbox cannot reach supabase.co):** the live sign-in and sync round trip. Verify after NV's setup: sign in on PC, answer a question, sign in on phone, see it synced.
- **NV to do (A2 goes live after this):**
  1. Vercel -> iitm-bs -> Settings -> Environment Variables (Production + Preview): `VITE_SUPABASE_URL` = https://xvmautbrrhlymlkjzhlf.supabase.co, `VITE_SUPABASE_PUBLISHABLE_KEY` = the `sb_publishable_...` key (Supabase -> Project Settings -> API Keys). Redeploy.
  2. Supabase -> Authentication -> URL Configuration: Site URL = the Vercel URL; add it to Redirect URLs.
  3. Optional: Supabase's built-in email sender allows only a few emails per hour; add custom SMTP before inviting other students.
  4. Delete nothing: `iitm-practice` is the live project now.

### 2026-09-28 (cont.) / A1 UI: PC-first + Smartmap theme
- **Did:** NV: PC is the main study device, and the theme must follow Smartmap (matte off-white, charcoal), not the earlier dark spec. Read Smartmap and IBM-BOB 2.0 source (both NV's public repos; the live sites are blocked by this sandbox's egress policy) and rebuilt the UI from their tokens and components (D39): charcoal sidebar with courses, white header with breadcrumbs, light page titles, stats row, pill segmented controls, uppercase status pills, charcoal buttons; two-column practice/quiz with sticky map sidebar; keyboard shortcuts; focus moves to the new question after navigation (fixes Enter re-pressing Next).
- **Evidence:**
```
$ cd app && npx vitest run                 -> Tests 8 passed
$ npm run build && npx playwright test     -> 20 passed, 2 skipped (desktop 1440px + Pixel 7: all types, map, bookmarks, quiz dashboard, keyboard, sidebar layout, no sideways scroll on any question at either size; the 2 skips are desktop-only tests in the phone run)
$ python -m pytest -q                      -> 42 passed
```

### 2026-09-28 (cont.) / A1 UI redesign per NV spec
- **Did:** deep-dark theme from NV's tokens (Inter, glass top bar, glow accents), option tiles with A/B/C/D badges, bookmarks, filters (all/unsolved/incorrect/bookmarked), question map bottom sheet with status badges and jump box, top progress bar + streak + timer pills, timed quiz mode (no feedback until submit) with results dashboard (score ring, accuracy by topic, time per question, "incorrect only" review). Local store v2 migrates v1 progress. Deviations logged as D38.
- **Evidence:**
```
$ cd app && npx vitest run                 -> Tests 8 passed
$ npm run build && npx playwright test     -> 9 passed (incl. map jump/bookmark, quiz submit + dashboard, all 885 questions fit phone width)
$ python -m pytest -q                      -> 42 passed
```

### 2026-09-28 (cont.) / A1 static practice engine
- **Did:**
  - Re-planned the app as A1-A5 (PLAN.md, D37). NV declined adding papers for other courses (D36).
  - `scripts/export_app_data.py` -> app/public/data (publishable only; test keeps it in sync and checks no private items).
  - app/ (Vite + React + TS): course -> week -> question player; mcq, msq, nat (tolerance, fractions), comprehension groups, SQL graded in the browser with sql.js (lazy-loaded); Markdown + KaTeX; hint, solution, trap; per-device progress; light/dark.
  - Bugs caught by the phone sweep and fixed: grid children widening the page (code blocks/tables), long inline math and option labels overflowing on phones (now scroll in their own box), question position not reset when switching course.
- **Evidence:**
```
$ cd app && npx vitest run                 -> Test Files 1 passed, Tests 8 passed (every exported key grades correct, no KaTeX errors, units cover every item)
$ npm run build && npx playwright test     -> 7 passed (mcq/msq/nat/comprehension/sql in a Pixel 7 viewport; all 885 questions fit the phone width)
$ python -m pytest -q                      -> 42 passed
```
- **Next:** CHECKPOINT A3: NV connects the repo to Vercel (root dir `app`, framework Vite) to use it on the phone. A2 (Supabase accounts/sync, private Python pack) needs NV to create a Supabase project.

### 2026-09-28 (cont.) / D4 merge + readiness report
- **Did:**
  - `scripts/build_index.py` merges all question files into `data/index.json` and writes `docs/READINESS.md`: per-course counts, answer provenance, format/difficulty mix, topic coverage with gaps and thin topics, publish check, originality evidence. Exits 1 if the publish check fails; test added.
  - Found while merging: PDSA W3 had 14 answerable (an originality reject I missed). Added a spare item at the end of the W3 generator (earlier items byte-identical), blind-solved it plus the probe-table item the reviewer fix changed; W3 back to 15.
  - `recheck_originality` now checks publishable items only (private bank items match their own source by definition, D35).
- **Evidence:**
```
$ python scripts/build_index.py            -> index 1112 records; publish check PASS
$ python -m scripts.gen.recheck_originality -> checked 943 publishable items against 6 raw files: 0 fail
$ python -m pytest -q                      -> 40 passed
```
- **Readiness in one line:** 1054 answerable (885 public across maths-2/stats-2/dbms/mad-1/pdsa, 169 private Python). Public set is verified and passes the publish check.
- **Before any public release (NV):** originality for maths-2, stats-2, dbms and mad-1 was only checked against the PDSA/Python corpus: put their past papers/notes in data/raw/<course>/ and re-run `python -m scripts.gen.recheck_originality`. Topic gaps are listed in READINESS.md (e.g. maths-2 change-of-basis, eigenvalues-2x2; stats-2 lln).
- **Next:** App phase (PLAN: re-plan engine + SQL dojo now that the dataset exists). CHECKPOINT: NV to confirm starting the app.

### 2026-09-28 (cont.) / PDSA complete + CHECKPOINT D; Python bank pack
- **Did:**
  - PDSA W1-W12 (scripts/gen/pdsa/), relevance from the "Exam radar" in NV's course notes (D31). Answers come from running the algorithms (hashing, quicksort, BFS/DFS/topo, Dijkstra/Bellman-Ford/Floyd/Prim/Kruskal, heaps, union-find, BST/AVL, Huffman, intervals, master theorem, DP tables, KMP/Rabin-Karp, vertex cover, LP corners, Edmonds-Karp). W12 is a revision mix of W2-W11 (no cross-week duplicates). 180/180 blind-verified.
  - Originality check now has a real corpus (notes + banks, 6 files): 9 textbook-shaped stems were reworded until they passed.
  - Prim items are tie-free (D33) after a tie-sensitive item.
  - CHECKPOINT D (delegated): 20 items (seed 20261003), opus reviewer **20/20 -> PASS**, all keys recomputed. Findings fixed: 6 bare-number explanations rewritten in place (explanation only), 1 topic tag added, 1 trap reworded; generators updated to emit the same detail (cut edges, loop counts, example subsequence/block) and to ask probe-table questions about a key that actually probed.
  - Python: scripts/gen/python/{parse_banks,verify_bank,build_bank}.py. Bank PDFs parsed with indentation rebuilt from x positions; each solution run against its own statement example: 177/260 function problems pass, 2 key conflicts logged, 8 cross-bank repeats dropped -> 169 code_python items, all private_reference_only / third_party_key (D31, D32). New test runs every reference solution against its tests.
- **Evidence:**
```
$ python -m pytest -q                      -> 38 passed
$ python scripts/validate_questions.py     -> pdsa 191 items (180 answerable), python 169 items: 0 errors
data/review/qa_agent_pdsa_2026-09-28.csv   -> 20/20 acceptable: PASS
```
- **Next:** (1) NV decided: skip verifying the remaining ~220 Python bank problems (D34); they stay out of python.jsonl. (2) Python has no per-week generated set; if wanted, generate 15/week against the official BSCS1002 week titles already in the taxonomy. (3) D4 merge + readiness report.

### 2026-09-28 (cont.) / stats-2 complete + CHECKPOINT D (delegated); session stops here (one course per session, DATASET_SPEC)
- **Did:**
  - stats-2 W1-W12 (scripts/gen/stats2/): exact fractions, sympy integrals/MGFs, scipy for normal/t/chi-square/F quantiles (critical values printed in stems). W6 is a revision week: fresh instances of W1-W5 archetypes, filtered against stored items. Relevance from the [seen] Stats 2 list (D28). 180/180 blind-verified.
  - Caught before shipping: a double-keyed MCQ (F_Z(-z) = 1 - F_Z(z) offered as a distractor), a Geometric(1/2) distractor equal to the key, unparenthesised densities (c 4 - x^2), near-certain normal tails, unbalanced reject/not-reject keys.
  - Harness: children compared in context and siblings exempt in dedupe (D29) and in the validator; markup lint now flags LaTeX outside math (D30; swept all courses: fixed 1 published maths-2 explanation in place + 3 stats-2 texts).
  - CHECKPOINT D (delegated): 20 random items (seed 20261002), independent opus reviewer **18/20 = 90% -> PASS**, all keys correct. Both rejects (raw LaTeX in a stem, a broken "are Cov(X,Y) = 2" fragment) fixed; all other findings fixed (concrete independence counterexamples, working shown for chi-square/CLT/sample variance, trap texts matched to the variant, 4 distinct options in the unbiasedness multi-select, difficulty labels). Changed items re-blind-checked; the rest carried by identical view.
- **Evidence:**
```
$ python -m pytest -q                      -> 37 passed
$ python scripts/validate_questions.py     -> dbms 192, mad-1 192, maths-2 176, stats-2 191 items: 0 errors
data/review/qa_agent_stats-2_2026-09-28.csv -> 18/20 acceptable (>= 90%): PASS
Totals: maths-2 165, dbms 180, mad-1 180, stats-2 180 = 705 answerable, all verified
```
- **Broken / uncertain:** originality check still vacuous (data/raw empty). DBMS/MAD I relevance is inferred (no [seen] lists). Blind agreement is ~100% everywhere, so the reviewer pass is the stronger gate. Formats are NAT-heavy in stats-2 by design (D28).
- **Next step (start cold):** PDSA (BSCS2002) per D21: draft taxonomy (12 official titles), scripts/gen/pdsa/wNN.py computing answers by running the algorithms (traces, Big-O by construction), relevance from QUESTION_STYLES, then build -> precheck -> blind -> finalize per week and CHECKPOINT D via `python -m scripts.gen.review_sample pdsa --seed ...`.
### 2026-09-28 (cont.) / MAD I complete + CHECKPOINT D (delegated), stats-2 started
- **Did:**
  - MAD I W1-W12 (scripts/gen/mad1/): answers computed by running the real stack: Flask test client (routes, status codes, sessions, REST sequences), Flask-SQLAlchemy on per-item random data, Jinja2 with autoescape, soupsieve for CSS selectors, Node for JavaScript, pytest runs and line tracing for coverage, Werkzeug for password hashing. 180/180 blind-verified.
  - Caught before shipping: Jinja precedence (`i + j is even`), whitespace-only distractors, maxlength semantics (browsers stop typing), a contestable coverage statement (dropped), one-long-app stems that read as duplicates (per-item small apps / random data).
  - Harness: pending_blind.py (reuse blind answers only for byte-identical views, D26), precheck.py, review_sample.py; normalize keeps relations (D27).
  - CHECKPOINT D (delegated): 20 random items (seed 20261001), independent opus reviewer **18/20 = 90% -> PASS**, all keys correct. Rejects fixed: ambiguous coverage stem (now names `grade()`), jumbled FLASK_DEBUG/gunicorn item (rewritten with per-command hint). Also fixed: explanations now show rows/trace/reason (ORM rows, LRU trace, routing reason, specificity breakdown, failing test names), trap texts matched to cases. 3 changed items re-blind-checked 3/3; all other answers carried by identical view.
  - stats-2: relevance from the [seen] list (D28); W1 (joint PMFs) and W2 (independence, functions, sums) 15/15 each.
- **Evidence:**
```
$ python -m pytest -q                      -> 36 passed
$ python scripts/validate_questions.py     -> maths-2 176, dbms 192, mad-1 192, stats-2 items: 0 errors
data/review/qa_agent_mad-1_2026-09-28.csv  -> 18/20 acceptable (>= 90%): PASS
```
- **Next step:** stats-2 W3..W12 (W6 is a refresher: mixed W1-W5), then CHECKPOINT D for stats-2.
### 2026-09-28 (cont.) / DBMS complete + CHECKPOINT D (delegated), MAD I started
- **Did:**
  - DBMS W1-W12 generators (scripts/gen/dbms/w01..w12.py, relevance.py). Every computed answer comes from code: sqlite on 4 original sample DBs (NULL traps real), a set-semantics relational-algebra evaluator, FD algorithms (closure, keys, canonical-cover tests, NF, tableau chase cross-checked vs the binary test on 3000 random cases), schedule analysis, extendible-hashing and recovery-log simulators, textbook cost formulas with conventions stated in stems. Knowledge items (P/Q, classifications) are independent_solve_match.
  - 12 units: 180 answerable, 15 per week, all blind-verified. Rejected on the way: 2 (W7: one blind disagreement where the solver mis-summed -> dropped per D10; one near-duplicate), both replaced via the new scripts/gen/topup.py.
  - Harness: select.py ranks by weight minus repeats and drops difficulty caps before format caps (D24); near-duplicate check uses token-sequence similarity (D25, fixed false positives on FD/schedule items); topup.py, pending_blind.py (keep blind answers for unchanged ids after a rebuild), precheck.py (dedupe before the blind pass).
  - CHECKPOINT D (delegated, D22): 20 random items (seed 20260930), independent opus reviewer: **19/20 = 95% -> PASS**, all 20 keys correct. The reject was a real bug: W11 checkpoint records omitted started-but-uncommitted transactions (fixed; W11 regenerated and re-blind-checked 15/15). All other findings fixed too: bare-number explanations (W8, W9, W10, W12 now show the working), dependency-preservation explanation now lists all of F, garbled W4 P statement reworded, per-statement topic tags for W4/W11 P/Q, a prepared-statement overclaim, an ambiguous "height + 1" wording. Wording-only stem fixes carried blind answers by position (rebuild_carry); explanation-only fixes keep ids.
  - MAD I: taxonomy drafted (12 official titles, derived sub-topics). W1 (web/HTTP) 15/15, W2 (HTML/CSS; selector matches computed with soupsieve) 14 + 1 pending. W3 (Jinja, rendered with Jinja2 autoescape on) in blind pass. Caught a Jinja precedence trap (`i + j is even` = `i + (j is even)`) before it shipped.
- **Evidence:**
```
$ python -m pytest -q                      -> 36 passed
$ python scripts/validate_questions.py     -> dbms.jsonl: 192 items, 0 errors (180 answerable + 12 parents); mad-1.jsonl ok
data/review/unit_log.csv                   -> DBMS blind agreement 100% in 11/12 units (W7 94%: 1 solver slip, dropped)
data/review/qa_agent_dbms_2026-09-28.csv   -> 19/20 acceptable (>= 90%): PASS
```
- **Broken / uncertain:** originality still vacuous (data/raw empty). DBMS/MAD I relevance weights are inferred (QUESTION_STYLES lines are [inferred], no [seen] lists). Blind agreement near 100% means the solver rarely disagrees; the reviewer pass is the stronger check.
- **Next step:** MAD I W3..W12 the same way (build -> precheck -> blind -> finalize), then CHECKPOINT D for MAD I, then stats-2.
- **Spend (est.):** ~14 blind-solver runs (~70-90k tokens each) + 1 reviewer run. USD not estimable in-session.
### 2026-09-28 (cont.) / maths-2 CHECKPOINT D (delegated) + 15-per-week trim
- **Did:** NV delegated the 20-item review (D22) and changed scope: 15 most exam-relevant questions per week (D20), DBMS and MAD I next (D21).
  - Review loop 1: Claude 19/20, independent reviewer (opus, fresh context) 15/20 -> FAIL. Causes: P/Q items tagged with one fixed topic per week (now tagged per statement, 17 items retagged), degenerate b = (0, 0, c) in W2, ambiguous "minimum rate" + unreadable unit vectors in W10, generic explanations (W4, W6, W11).
  - Selection: scripts/gen/select.py + maths2/relevance.py keep 15 of each ~32 pool; maths-2 trimmed 349 -> 165. W2 and W10 regenerated with the fixes and re-blind-checked (15/15 each).
  - Review loop 2 (new sample, seed 20260929): independent reviewer 18/20 = 90% -> PASS. All 20 keys correct. Its findings were fixed anyway (sloppy det Q = +-1 option, Lagrange week tag -> W11 derived topic, three hints that gave too much away, explanations that named options not shown, a stray method/trap tag).
  - build now dedupes identical items before selection (found when W8/W9 selection drifted).
- **Evidence:**
```
$ python -m pytest -q tests                      -> 34 passed
$ python scripts/validate_questions.py           -> data/questions/maths-2.jsonl: 176 items, 0 errors (165 answerable + 11 parents)
data/review/qa_agent_maths-2_2026-09-28.csv      -> loop 1: 15/20 acceptable (fail)
data/review/qa_agent_maths-2_loop2.csv           -> loop 2: 18/20 acceptable (pass, >= 90%)
data/review/gold_2026-09-28.csv                  -> Claude's own loop-1 marks (19/20)
```
- **Broken / uncertain:** wording-only fixes after the blind pass carried blind answers by position (scripts/gen/rebuild_carry.py refuses if any draw or answer changed). Originality still vacuous (data/raw empty).
- **Next step:** DBMS (BSCS2001) W1..W12: taxonomy drafted (12 official titles, derived sub-topics), SQL sample DBs in scripts/gen/dbms/schemas.py. Write scripts/gen/dbms/wNN.py + relevance.py, build -> blind -> finalize per week, then delegated CHECKPOINT D.
- **Spend (est.):** 2 reviewer runs + 1 blind run (~80k tokens each). USD not estimable in-session.
### 2026-09-28 / D1 check, D2 harness, D3 maths-2 -> stopped at CHECKPOINT D
- **Did:**
  - D1: all 21 courses already `complete` in syllabus/official_syllabus.json; nothing to fill. The optional spot-check re-fetch of study.iitm.ac.in is blocked by the network policy (403) (D8).
  - Layout: moved NV's new docs to docs/ and syllabus/ (D14).
  - D2: scripts/verify (originality: 5-gram overlap + numeric signature vs data/raw; dedupe; sqlite/python/KaTeX runners), scripts/gen/unit.py (build -> blind file -> finalize, 85% gate), scripts/gen/lib.py (builders), review.html with vendored KaTeX 0.16.11 + build_review.py (self-contained page), counts.py, recheck_originality.py. Schema additions (D9).
  - D3 maths-2: taxonomy uses official week titles (D15). 11 generator modules scripts/gen/maths2/w01..w11.py, ~20 archetypes each, every numeric/structural answer computed by sympy/numpy; theory P/Q items marked independent_solve_match (D17). Each unit: 32 answerable, blind re-solve by a separate agent that saw only the blind file (D10, D18).
  - Bugs caught and fixed on the way (each became a permanent guard, D19): accidental `$$` markup; an MCQ with two correct options ("3 and 4" / "4 and 3"); identical items with colliding ids (W8, W9); an ambiguous "for which k is rank 3" stem (reworded, W4).
  - CHECKPOINT D page: 20 random items (seed 20260928), published as a private artifact with a `db` store: https://claude.ai/artifact/34Eg8EYarsvRu7EZU9PBf8 . Marks save to its `marks` collection (checked: store reachable, empty). Local copy: data/review/checkpoint_maths-2_2026-09-28.html.
- **Evidence:**
```
$ python -m pytest -q tests
33 passed
$ python scripts/validate_questions.py
data/questions/maths-2.jsonl: 360 items, 0 errors          (349 answerable + 11 comprehension parents)
$ python -m scripts.gen.recheck_originality
checked 360 items against 0 raw files: 0 fail              (VACUOUS: data/raw is empty)
data/review/unit_log.csv (last run per week): blind agreement 100% in all 11 units; KaTeX 100% of blocks parse;
accepted 31,32,32,32,32,32,32,31,31,32,32 of 32 = 349/352 (99.1%); rejects: 1 near-duplicate (W1), 2 identical duplicates (W8, W9)
mix (all 349): about 38% MCQ / 19% MSQ / 34% NAT / 9% comprehension children; difficulty about 34/45/21; traps about 1 in 3
```
- **Broken / uncertain:**
  - Originality check proves nothing yet: data/raw is empty. Run `python -m scripts.gen.recheck_originality` once the papers are in data/raw.
  - 349 answerable vs target 350 (3 rejects). Not topped up.
  - Blind agreement was 100% everywhere, so the blind pass catches wrong keys and ambiguity (it did flag 3 real problems) but is not a proof: the 20-item human review is the real gate.
  - One W11 item is Lagrange (not in the official weeks), tagged `syllabus_confidence: inferred`, topic `constrained-optimization-lagrange`.
- **Next step (specific enough to start cold):** NV does CHECKPOINT D. Then: read marks with ArtifactData `list` on collection `marks` of the artifact above (or a pasted CSV), compute acceptable % (topic OK + answer OK, not broken). >= 90%: mark maths-2 passed and start stats-2 W1 the same way (`scripts/gen/stats2/w01.py`, `python -m scripts.gen.unit build stats-2 1`, blind pass, `finalize`). < 90%: fix the generators for the failing archetypes, rebuild those weeks, re-review (max 3 loops).
- **Spend this session (est.):** 11 units / 349 accepted questions. USD not estimable from inside the session.
### Template
- **Date / phase:**
- **Did:**
- **Evidence** (command + output):
- **Broken / blocked:**
- **Next step (specific enough to start cold):**
- **Spend this session (est.):**

## Open questions for NV
1. (Resolved: CHECKPOINT D delegated to an independent reviewer agent, D22.)
2. Put the sample papers into data/raw/<subject>/ (they can stay uncommitted if you prefer) so the originality check means something.
3. Optional: allow study.iitm.ac.in in the environment's network settings so syllabi can be re-checked before each course.
