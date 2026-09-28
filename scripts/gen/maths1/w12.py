"""Maths 1 Week 12: Revision (the course's final week).

A mixed set: fresh instances (new random numbers) of the week 1-11 archetypes that recur in exams, plus one comprehension
group. No P/Q statements. Items keep their original topic tags; week is 12 and archetypes are prefixed "m1-rev-".
Answers come from the same code as weeks 1-11; items that coincide with a stored week 1-11 item are dropped."""
from __future__ import annotations

import random

from scripts.gen.maths1 import w01, w02, w03, w04, w05, w06, w07, w08, w09, w10, w11
from scripts.gen.maths1._util import relabel
from scripts.gen.pdsa import w04 as g4
from scripts.gen.pdsa import w05 as g5
from scripts.verify.common import QUESTIONS, load_jsonl
from scripts.verify.dedupe import find_duplicates, in_context

W = 12


def generate(rng: random.Random) -> list[dict]:
    for mod in (w01, w02, w03, w04, w05, w06, w07, w08, w09, w10, w11, g4, g5):
        mod.wk.used.clear()
    items = [
        w01.venn3(rng, "medium"), w01.function_count(rng, "medium"), w02.perp_parallel(rng, "medium"), w02.line_fit(rng, "medium"),
        w03.extremum(rng, "medium"), w04.multiplicity(rng, "medium"), w05.composite(rng, "medium"), w05.inverse_at(rng, "medium"),
        w06.log_solve(rng, "medium"), w06.exp_sub(rng, "medium"), w07.limit_eval(rng, "medium"), w07.piecewise_k(rng, "medium"),
        w08.deriv_at(rng, "medium"), w08.critical(rng, "medium"), w09.between_curves(rng, "medium"),
    ]
    items += relabel([g4.bfs_q(rng, "medium", "order"), g5.dij_q(rng, "medium", "dist"), g5.mst(rng, "medium")], W)
    items += w02.comp_group(rng)
    for q in items:  # re-home as revision items
        q["week"] = W
        if not q["archetype"].startswith("m1-rev-"):
            q["archetype"] = "m1-rev-" + q["archetype"].split("-", 1)[1]
            q["sub_topic"] = f"revision: {q['sub_topic']}"
    items = relabel(items, W)
    earlier = [q for q in load_jsonl(QUESTIONS / "maths-1.jsonl") if q["week"] != W] if (QUESTIONS / "maths-1.jsonl").exists() else []
    dup = find_duplicates(in_context(items), in_context(earlier))
    bad_parents = {q["parent_id"] for q in items if q["id"] in dup and q.get("parent_id")}
    return [q for q in items if q["id"] not in dup and q["id"] not in bad_parents and q.get("parent_id") not in bad_parents]
