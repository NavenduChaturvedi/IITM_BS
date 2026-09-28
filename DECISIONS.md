# DECISIONS
Format: `D#. [status] decision. why.` Status: PROPOSED (needs NV) / ACCEPTED / REVERSED.

D1. [PROPOSED, needs NV OK] Ingested papers and banks (official IITM exports, "Unknown IITians" material) are private reference only. The public app serves original generated variants with code-verified answers, plus user contributions. Why: sources are copyrighted (the MIQ files carry an all-rights-reserved notice), and their answer keys contain errors. Not legal advice; NV to double-check before any public launch.
D2. [ACCEPTED] Three modes (mcq/msq/nat, code_python, sql). Why: Python OPPE and SQL need executable checking, not option picking.
D3. [ACCEPTED] Answer trust order: official_key > computed > independent_solve_match > third_party_key > llm_solved.
D4. [ACCEPTED] Content is pre-generated and static; live LLM only for a rate-limited "explain my mistake" button. Why: protects the credit budget.
