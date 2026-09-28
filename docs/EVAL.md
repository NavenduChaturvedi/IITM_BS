# EVAL: how we know the tagging and answers are good enough

## Automatic checks (no NV needed; run on every ingestion)
- JSON schema validation: 100%.
- KaTeX parse of every `$...$` block: >= 98% (failures go to `needs_review`).
- MCQ has exactly one `is_correct`; MSQ has at least one; option count matches the source.
- NAT answer parses as a number or range.
- Comprehension children all point at an existing `comprehension_parent`.
- Dedupe: official question id first, normalized-stem hash second.
- **Answer verification (Maths/Stats numeric):** recompute with sympy/numpy/scipy where the problem can be coded. Match -> `computed_match`. Mismatch -> log to `data/review/key_conflicts.csv`, do NOT overwrite the official key silently. Official-exam keys outrank third-party keys.
- Code questions: reference solution passes all tests; at least one deliberately buggy variant fails.
- SQL questions: reference query runs on the sample schema; result sets compared with/without ORDER BY as declared.

## Gold review (CHECKPOINT A, and once per new subject pack)
1. Sample 30 items with `status=tagged`, fixed random seed, stratified: at least 8 from Tier B (official) and at least 8 that are NAT/MSQ.
2. Agent builds `scripts/review.html`: a static page, ONE question per screen, big buttons **Topic OK / Fix topic / Broken**, then **Answer OK / Wrong**. Works on a phone. Exports `data/review/gold_<date>.csv`.
3. Columns: id, stem_preview, model_topic, model_methods, model_answer, topic_ok, methods_ok, answer_ok, notes.

## Pass thresholds
| Metric | Need |
|---|---|
| topic correct | >= 90% |
| methods correct | >= 80% |
| answer_ok on items with an official key | >= 95% |
| extraction defects (broken math, missing/extra option) | <= 5% |

## If it fails
Agent proposes ONE prompt or extraction change, reruns on the same 30 plus 30 new items. Max 3 loops. Still failing: stop, write findings in PROGRESS.md, wait for NV. Do not scale a failing pipeline.

## Why the strictness
Third-party answer keys have errors (example logged in CLAUDE.md rule 6). A wrong tag or wrong answer teaches other students the wrong thing. That is worse than having fewer questions.
