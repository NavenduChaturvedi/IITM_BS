# PROGRESS

## Status
| Phase | Name | State | Gate |
|---|---|---|---|
| D0 | Prereqs (NV) | Repo private: done. data/raw still EMPTY (originality check is vacuous until filled) | |
| D1 | Syllabus completion | DONE (21/21 complete; re-fetch blocked by network, nothing pending) | |
| D2 | Generation harness | DONE (tests pass, 5-question demo end to end) | |
| D3 | Generate per course | maths-2 generated (11/11 units); **CHECKPOINT D waiting on NV** | CHECKPOINT D per course |
| D4 | Merge + readiness report | TODO | |
| App | Engine, SQL dojo, deploy | WAITING for D4 | |

## Dataset counts (update every unit)
<!-- COUNTS:BEGIN (scripts/gen/counts.py) -->
| Course | Target | Done (answerable) | Verified | Rejected | Weeks done |
|---|---|---|---|---|---|
| dbms (BSCS2001) | 180 | 0 | 0 | 0 | - |
| mad-1 (BSCS2003) | 180 | 0 | 0 | 0 | - |
| maths-2 (BSMA1003) | 165 | 165 | 165 | 0 | 1,2,3,4,5,6,7,8,9,10,11 |
| stats-2 (BSMA1004) | 180 | 0 | 0 | 0 | - |
<!-- COUNTS:END -->

## Cost ledger (estimates, USD)
| Date | Phase | What ran | Est. cost | Running total |
|---|---|---|---|---|
| 2026-09-28 | D2+D3 | Claude Code usage only (no API key). 11 units, 352 answerable generated, 349 accepted; 11 blind re-solve subagent runs (~70-80k tokens each) | cannot estimate in USD from inside the session; check the usage page | ? |

## Session log (newest first)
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
1. CHECKPOINT D: review the 20 items at https://claude.ai/artifact/34Eg8EYarsvRu7EZU9PBf8 (~15 min, phone OK). Need >= 90% acceptable.
2. Put the sample papers into data/raw/<subject>/ (they can stay uncommitted if you prefer) so the originality check means something.
3. Optional: allow study.iitm.ac.in in the environment's network settings so syllabi can be re-checked before each course.
