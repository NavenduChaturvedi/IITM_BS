# DECISIONS
Format: `D#. [status] decision. why.` Status: PROPOSED (needs NV) / ACCEPTED / REVERSED.

D1. [PROPOSED, needs NV OK] Ingested papers and banks (official IITM exports, "Unknown IITians" material) are private reference only. The public app serves original generated variants with code-verified answers, plus user contributions. Why: sources are copyrighted (the MIQ files carry an all-rights-reserved notice), and their answer keys contain errors. Not legal advice; NV to double-check before any public launch.
D2. [ACCEPTED] Three modes (mcq/msq/nat, code_python, sql). Why: Python OPPE and SQL need executable checking, not option picking.
D3. [ACCEPTED] Answer trust order: official_key > computed > independent_solve_match > third_party_key > llm_solved.
D4. [ACCEPTED] Content is pre-generated and static; live LLM only for a rate-limited "explain my mistake" button. Why: protects the credit budget.
D5. [PROPOSED, needs NV] The GitHub repo is PUBLIC (checked 2026-09-28), but SETUP.md assumes a private repo holding data/raw. Until NV decides: data/raw/ and review samples are gitignored, and nothing ingested (raw PDFs, extracted stems, question JSONL from them) is committed. Why: committing them would publish copyrighted material (CLAUDE.md rules 7, 8). Options in PROGRESS.md.
D6. [ACCEPTED, agent] Moved docs from the repo root into docs/ prompts/ schema/ taxonomy/ as SETUP.md describes. Why: the upload flattened them; scripts expect the documented paths.
D7. [ACCEPTED, agent] inventory.py uses PyMuPDF, and poppler only when installed (it is not in this container). Why: same data, no system package needed.
D8. [ACCEPTED, agent] Files with similar titles but different bytes are reported as `similar_title`, never auto-marked duplicate. Why: the four Sem2 Maths2 files share a name but are different sittings.
D9. [ACCEPTED, agent] stats-2 weeks come from the third-party "Statistics 2 Handwritten Formula Sheet W1-12"; every node is `derived`. Week 6 there is a refresher, so the taxonomy marks it `kind: revision` (exempt from "at least one topic") instead of inventing topics for it.
D10. [ACCEPTED, agent] review.html embeds no questions; it loads a local sample file picked on the phone. Why: the repo is public and samples are private_reference_only.
