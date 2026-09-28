# PROGRESS

## Status
| Phase | Name | State | Gate result |
|---|---|---|---|
| P0 | NV setup | **BLOCKED on NV** | FAIL: data/raw empty; no API key in env (repo now private, D5 resolved) |
| P1 | Inventory | Code done, tested | NOT PASSED: `--check` exits 1 because data/raw is empty |
| P2 | Taxonomy | Done (maths-2, stats-2), all nodes `derived` | PASS (validator exit 0) |
| P3 | Pilot ingestion | **BLOCKED** (no files, copyright question D5, no API key). Data-free tooling built. | CHECKPOINT A not reached |
| P4 | Engine + SQL dojo MVP | TODO | CHECKPOINT B |
| P5 | Scale ingestion (packs) | TODO | per-pack gate |
| P6 | Variant generation + verification | TODO | |
| P7 | Python code mode | TODO | |
| P8 | Polish + deploy | TODO | CHECKPOINT C |

## Cost ledger (estimates, USD)
| Date | Phase | What ran | Est. cost | Running total |
|---|---|---|---|---|
| 2026-09-28 | P0-P3 | Pipeline API calls: none (0 vision pages, 0 LLM tagging calls) | $0.00 | $0.00 |
| 2026-09-28 | P0-P3 | This agent session's own usage | cannot estimate from inside the session; check the usage page | ? |

Cost per page per tier: **not measured** (nothing was ingested). The full-corpus projection is still open.

## Session log (newest first)

### 2026-09-28 / P0 check -> P1 -> P2 -> P3 (stopped: blocked before ingestion)
- **Did:**
  - P0 check: the upload held only the planning docs (flat at repo root). `data/raw/` does not exist. No syllabus PDFs. The GitHub repo `NavenduChaturvedi/IITM_BS` is **public**. There is no `ANTHROPIC_API_KEY` in the environment. The source PDFs are on NV's Google Drive (seen via Drive search, not downloaded).
  - Moved the docs into the layout SETUP.md describes (D6). Added `.gitignore`, with `data/raw/` ignored while the repo is public (D5). Added `requirements.txt`.
  - P1: `scripts/inventory.py` as PLAN.md describes (pages, text layer, tier A/B/C/S, answer-key heuristic, exact-hash + similar-title duplicates, `--check`, `--sources`). 11 tests, including a real generated PDF.
  - SOURCES.md: corrected from Drive metadata. The Sem2 Maths2 files are 4 different files. Missed files: Maths 2 Week 1-11 notes, the Stats 2 formula sheet, NV's GA docs. Two duplicate pairs. The generated-table markers are in place for the first real run.
  - P2: `taxonomy/taxonomy.json` for maths-2 (11 weeks from the seed, ids unchanged) and stats-2 (12 weeks from the third-party Stats 2 formula sheet on Drive). Every node is `taxonomy_source: "derived"`. `schema/taxonomy.schema.json` + `scripts/validate_taxonomy.py`, which also guards id stability against the seed.
  - P3 (data-free parts only): `scripts/validate_questions.py` (the EVAL.md automatic checks except KaTeX, plus a copyright guard), `scripts/sample_review.py` (30 items, seed 20260928, >=8 Tier B, >=8 NAT/MSQ), `scripts/review.html` (phone review page, loads a local sample, exports `gold_<date>.csv`). `data/review/key_conflicts.csv` now holds the Limits & Continuity Q16 conflict, sympy-verified (limit = 0).
- **Evidence:**
```
$ python -m pytest -q tests/
22 passed in 0.27s
$ python scripts/inventory.py && python scripts/inventory.py --check
wrote data/interim/INVENTORY.json: 0 files
FAIL
 - data/raw is empty or missing
exit=1
$ python scripts/validate_taxonomy.py
OK maths-2: 11 weeks, 49 topics (3 unplaced), 14 methods, source=derived
OK stats-2: 12 weeks, 27 topics (1 unplaced), 10 methods, source=derived
exit=0
$ python scripts/validate_questions.py
FAIL: no question files
exit=1
review.html headless smoke test (390px wide, ?demo): 3 items clicked through, CSV exported with all 9 EVAL.md columns, no JS errors, no horizontal scroll.
```
- **Broken / blocked / uncertain:**
  - P1 acceptance cannot pass until files exist in data/raw.
  - P3 is blocked on D5 (public repo), the missing files, and the missing API key. I did not pull files from Drive: the connector returns base64 through the agent's context (MBs per file), which is impractical. The bigger problem is that anything extracted from those files cannot be committed to a public repo.
  - Both taxonomies are derived, not official. stats-2 week order (estimation W7, then MGF W8) is unconfirmed, and maths-2 has no week 12.
  - KaTeX: not checked by validate_questions.py yet. review.html loads KaTeX from jsdelivr, which this container blocks, so math rendering was seen only as raw `$...$` here. It should render on a phone with normal internet. Not verified.
  - poppler is not installed here (apt failed). PyMuPDF is used instead (D7). Tier heuristics are untested on real IITM files.
- **Next step (specific enough to start cold):**
  1. NV answers the open questions below (at minimum Q1, Q2 and Q3).
  2. Agent: `pip install -r requirements.txt`, then `python scripts/inventory.py --sources`, then `python scripts/inventory.py --check`, and paste the output here. Fix any SOURCES.md contradictions.
  3. Agent: P3 Tier A pilot first (Maths 2 End Term Sample Paper #1, text only, $0 vision). Then ONE Tier B page by vision: record its cost, project the whole Sem2 Maths2 file and the full corpus, and check against the P3 $3 and P5 $20 caps before continuing.
  4. Agent: validate, tag, verify, run `scripts/sample_review.py`, and hand NV the sample file for `scripts/review.html` -> CHECKPOINT A.
- **Spend this session (est.):** $0 pipeline API spend. The agent's own usage cannot be estimated from inside the session.

### Template
- **Date / phase:**
- **Did:**
- **Evidence** (command + output):
- **Broken / blocked:**
- **Next step (specific enough to start cold):**
- **Spend this session (est.):**

## Open questions for NV
1. ~~RESOLVED 2026-09-28: repo made private, data/raw un-ignored (D5).~~ **The repo was PUBLIC.** SETUP.md assumes a private repo holding `data/raw/`. Pick one:
   (a) make `NavenduChaturvedi/IITM_BS` private (GitHub -> Settings -> Danger Zone -> Change visibility), then remove `data/raw/` from `.gitignore` (recommended: simplest, and matches SETUP.md);
   (b) keep it public and put `data/raw/` plus all ingested outputs (`data/questions/*.jsonl` from PDFs, review samples) in a separate private repo. Extracted stems are copyrighted text too, not just the PDFs.
   Until you answer, nothing ingested gets committed (D5).
2. **Put the files in `data/raw/<subject>/{papers,banks,notes,syllabus}/`** after Q1. The P3 pilot needs at least `maths-2/banks/20+ Maths 2 End Term Sample Paper...pdf` and one `Sem2 Maths2.pdf`. There are 4 different Sem2 Maths2 files on Drive (608 KB / 700 KB / 1.14 MB / 1.96 MB): which one is the pilot? Default if you don't say: the 21-page one from SOURCES.md.
3. **No API key in the environment.** Vision extraction and tagging need one. Add it as an environment variable named `ANTHROPIC_API_KEY` in the cloud environment settings (never in the repo or chat). Also: which credit pool is the $100 in, and is a spend cap set? (This is a P0 item.)
4. **Syllabus PDFs:** none anywhere. Save the official Maths 2 and Stats 2 course pages/PDFs into `data/raw/maths-2/syllabus/` and `data/raw/stats-2/syllabus/`. Or allow `study.iitm.ac.in` in the environment's network settings (it is blocked now) and I'll fetch them.
5. **D1** is still PROPOSED. It is treated as binding. Please accept or edit it.
6. DBMS / MAD-1 material: known missing. No action until you have it.
7. Your Drive has `Maths 2 week N GA` Google Docs. Are these your own notes, or copies of graded assignments? That decides their tier and license.
