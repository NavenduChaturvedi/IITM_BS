# DECISIONS
Format: `D#. [status] decision. why.` Status: PROPOSED (needs NV) / ACCEPTED / REVERSED.

D1. [PROPOSED, needs NV OK] Ingested papers and banks (official IITM exports, "Unknown IITians" material) are private reference only. The public app serves original generated variants with code-verified answers, plus user contributions. Why: sources are copyrighted (the MIQ files carry an all-rights-reserved notice), and their answer keys contain errors. Not legal advice; NV to double-check before any public launch.
D2. [ACCEPTED] Three modes (mcq/msq/nat, code_python, sql). Why: Python OPPE and SQL need executable checking, not option picking.
D3. [ACCEPTED] Answer trust order: official_key > computed > independent_solve_match > third_party_key > llm_solved.
D4. [ACCEPTED] Content is pre-generated and static; live LLM only for a rate-limited "explain my mistake" button. Why: protects the credit budget.

D5. [ACCEPTED by NV, 2026-09-28] Build a large ORIGINAL generated question database FIRST (hundreds per course, all courses, Foundation + Diploma). Not extracted from PDFs at runtime. Supersedes the extraction pilot. Copyright risk is handled by originality checks, not by hiding sources.
D6. [ACCEPTED] Credit pool = Claude Code usage. No API key. Work is unit-based with a clean stop point.
D7. [DONE] All 21 non-project course syllabi filled from official pages on 2026-09-28. Known soft spots: Stats 2 weeks 7-11 and Business Analytics week titles are headings only; Maths 2 has no Lagrange multipliers in its official weeks but exams use them; BDM and MLT pages were updated vs older snippets; TDS is challenge-based and low priority.
D8. [ACCEPTED, agent] D1 re-check: all 21 courses in syllabus/official_syllabus.json are `complete`; nothing pending. The optional spot-check re-fetch of study.iitm.ac.in is blocked by the container's network policy (403), so Maths 2 weeks were used as committed on 2026-09-28.
D9. [ACCEPTED, agent] Schema additions (optional fields): `syllabus_confidence`, `sub_topic`, `trap`, `archetype`; `answer_verified` gains `not_applicable` for comprehension parents only (they carry no answer). Why: DATASET_SPEC asks for these tags and the schema had additionalProperties=false.
D10. [ACCEPTED, agent] Blind re-solve = a separate subagent pass that sees only data/review/units/<course>_wNN.blind.jsonl (stem, options, shared stem), never the candidates. Disagreement -> item dropped (not silently fixed); unit refuses to append below 85% pass.
D11. [ACCEPTED, agent] Generation is template code per archetype: answers computed by sympy/numpy inside the generator, distractors from named mistakes. Same template with different numbers counts as a variant (allowed); same template AND same numbers, or >= 0.9 token Jaccard with the same numbers, is a duplicate.
D12. [ACCEPTED, agent] Unit files (candidates, blind view, re-solve answers) are committed under data/review/units/ as the audit trail; the repo is private and all of it is original content.
D13. [ACCEPTED, agent] Originality check runs against whatever is in data/raw; today data/raw is EMPTY, so the check passes vacuously and every unit log records corpus_files=0. Re-run `python -m scripts.gen.recheck_originality` when files arrive and before publishing.
D14. [ACCEPTED, agent] Moved NV's new flat uploads to docs/ and syllabus/; removed root copies that were byte-identical to docs/ prompts/ schema/ taxonomy/.
