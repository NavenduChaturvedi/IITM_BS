# DECISIONS
Format: `D#. [status] decision. why.` Status: PROPOSED (needs NV) / ACCEPTED / REVERSED.

D1. [PROPOSED, needs NV OK] Ingested papers and banks (official IITM exports, "Unknown IITians" material) are private reference only. The public app serves original generated variants with code-verified answers, plus user contributions. Why: sources are copyrighted (the MIQ files carry an all-rights-reserved notice), and their answer keys contain errors. Not legal advice; NV to double-check before any public launch.
D2. [ACCEPTED] Three modes (mcq/msq/nat, code_python, sql). Why: Python OPPE and SQL need executable checking, not option picking.
D3. [ACCEPTED] Answer trust order: official_key > computed > independent_solve_match > third_party_key > llm_solved.
D4. [ACCEPTED] Content is pre-generated and static; live LLM only for a rate-limited "explain my mistake" button. Why: protects the credit budget.

D5. [ACCEPTED by NV, 2026-09-28] Build a large ORIGINAL generated question database FIRST (hundreds per course, all courses, Foundation + Diploma). Not extracted from PDFs at runtime. Supersedes the extraction pilot. Copyright risk is handled by originality checks, not by hiding sources.
D6. [ACCEPTED] Credit pool = Claude Code usage. No API key. Work is unit-based with a clean stop point.
D7. [DONE] All 21 non-project course syllabi filled from official pages on 2026-09-28. Known soft spots: Stats 2 weeks 7-11 and Business Analytics week titles are headings only; Maths 2 has no Lagrange multipliers in its official weeks but exams use them; BDM and MLT pages were updated vs older snippets; TDS is challenge-based and low priority.
