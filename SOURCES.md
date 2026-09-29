# SOURCES (what NV has, as eyeballed in a quick first pass)

Tiers: **A** clean-text third-party bank | **B** official IITM exam export | **C** notes / formula sheets | **S** screenshot-style export.
"Unverified" = not checked yet. P1 will regenerate this table from real inventory.

## Sampled (uploaded to the planning chat)
| File | Pages | Tier | Text layer | Math | Answers | Notes |
|---|---|---|---|---|---|---|
| Sem2_Maths2.pdf, _(1), _(2), _(3) | (3) = 21 | B | skeleton only | **images** | correct options shown by tick/cross icons; short-answer values in text | Fragments: may start mid-question. Different sittings (seen section ids 64065338304, 64065364118, 64065375502). Boilerplate 0-mark first item per paper. Gold source: official key. |
| 20+ Maths 2 End Term Sample Paper | 116 | A | yes | ASCII (x^2) | blanks on page 4; solutions location unverified | (c) Unknown IITians |
| 20+ Statistics 2 End Term Sample Paper | 163 | A | yes | mostly readable text | blanks on page 4; solutions location unverified | (c) Unknown IITians |
| Mathematics2_Quiz1_MIQs | 51 | A | yes | Unicode | unverified | "Top 100 Most Important Questions", all rights reserved |
| Statistics2_Quiz1_MIQs | 25 | A | yes | Unicode math italics (NFKC needed) | unverified | all rights reserved |
| Stats_2_Quiz_2_Mock | 22 questions | S | web-UI screenshot style | rendered | **none** | Good example of "which framework?" questions |
| 20+ Sample Practice Paper Mathematics 1 Quiz 2 | 80 | A | yes | unverified | unverified | |
| 20+ Sample Practice Paper Statistics 1 Quiz 2 | 79 | A | yes | unverified | unverified | |
| Top 200+ OPPE 2 Imp Questions | 53 | A (code) | yes | n/a | solutions inline (code) | Footer says "Page 54 of 107": likely the OPPE-2 half of a 400-question book |
| Differentiability & Derivatives (Maths 1) | 8 | A | yes | readable | inline; 20 MCQ + 30 NAT | spot-checked, no error found |
| Limits & Continuity (Maths 1) | 10 | A | yes | readable | inline; 20 MCQ + 30 NAT | **Q16 key is wrong** (x^2 sin(1/x) is differentiable at 0). Q19 is ambiguous. |
| Maths2_PYQ_Revision_Notes | short | C (own) | yes | readable | verified by author | "Exam pattern" lines = ready-made hint text |
| M2_Handwritten_Formula_Sheet | 11 | C | yes | some inner-product brackets show as boxes | n/a | Weeks 1-11 skeleton for the maths-2 taxonomy |

## Drive folder (top level listed only; subfolders not opened)
Subfolders: `Statistics-1`, `Maths-1`, `English`, `Copmutational thinking`, `New folder`.
Loose PDFs: Statistics 2 W1-W12 Extra Practice Questions; Top 200+ OPPE 1 Imp Questions; Top 200+ OPPE 2 Imp Questions (duplicate of sampled); 20+ Sample Practice Paper Maths 1 / Stats 1 Quiz 2 (duplicates); Differentiability & Derivatives (dup); Limits & Continuity (dup); Limits for a function of one Variable; Solving Exp & Log Function; Logarithmic Function & Prop.; Vertical and horizantal Line Tests; Straight lines; Straight Line Fit; Set Operation & Venn Diagrams.

## Gaps (important)
- **No DBMS or MAD-1 material at all.** Those are NV's next-term courses. The SQL dojo is built from generated problems, not PDFs. NV to source DBMS/MAD-1 PYQs and syllabus when available.
- No official syllabus PDFs yet (needed for P2).
- No answer key for the Stats 2 Quiz 2 mock.
- Solutions inside the big sample-paper PDFs are not confirmed to exist.

## 2026-09-29: search for Java (BSCS2005), MAD II (BSCS2006), System Commands (BSSE2001)
- **Syllabus: already in `syllabus/official_syllabus.json`** (fetched 2026-09-28 from study.iitm.ac.in/ds/course_pages/<CODE>.html, status complete: Java 12 weeks, MAD II 12 (W12 = project), System Commands 8). Re-checked against 2026-09-29 web-search snippets of the live pages: identical week titles. study.iitm.ac.in itself is blocked by this environment's egress proxy.
- **PYQs (quiz / end-term papers): not found on GitHub.** They are hosted on third-party sites: quizspace.unknowniitians.com, eduverse.study, sidbuilds.com/iitm/pyq, prasnya.com. All are blocked by the egress proxy here, and the first two are commercial. gradedassignments.github.io/iit-madras-pyq (repo gradedassignments/gradedassignments.github.io) links only Foundation qualifier/quiz Google Drive folders.
- **GitHub practice material that does exist (student repos, third-party, style reference only if used):**
  - System Commands: BriskAM/SC-E (12 `oppe-practice-N/readme.md` problem statements + VM task solutions); NebulaTris/system-commands (NPPE 1-10 problem scripts, GRPA); mynkpdr/se2001vmtasks (weekly VM lab tasks, 5.6k files); 23f2004548/quiz-iitm (`backend/questions/linux/week1-5.json`, ~100 generic Linux MCQs per week, not PYQs).
  - MAD II: RANJEET1106/mad-II and NebulaTris/mad_II_iitm (graded JS assignment solutions, lecture code); no quiz papers.
  - Java: k26rahul/java-t1-2024 (week-wise lecture code + course outline PDF); no quiz papers.
  - roshanyadav-2109/quizpractice is the QuizSpace app source; its papers live in its database, the repo holds one DBMS sample paper only.
