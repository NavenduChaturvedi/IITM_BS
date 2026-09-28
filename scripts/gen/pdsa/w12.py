"""PDSA Week 12: Revision (the course's final week).

A mixed set: fresh instances (new random numbers) of the week 2-11 archetypes that the notes' exam radar marks
as recurring, plus one comprehension group. No P/Q statements (they would repeat earlier weeks). Items keep their
original topic tags; week is 12 and archetypes are prefixed "p12-rev-". Answers come from the same code as weeks 2-11.
"""
from __future__ import annotations

import random

from scripts.gen.pdsa import w02, w03, w04, w05, w06, w07, w08, w09, w10, w11
from scripts.verify.common import QUESTIONS, load_jsonl, make_id
from scripts.verify.dedupe import find_duplicates, in_context

W = 12


def relabel(items: list[dict]) -> list[dict]:
    ids = {}
    for q in items:
        suffix = q["archetype"].split("-", 1)[1]
        q["week"] = W
        q["archetype"] = f"p12-rev-{suffix}"
        q["sub_topic"] = f"revision: {q['sub_topic']}"
        key = q["stem_md"] + "|" + "|".join(sorted(o["text_md"] for o in q.get("options") or []))
        new = make_id(q["subject"], key, q["archetype"])
        ids[q["id"]] = new
        q["id"] = new
    for q in items:
        if q.get("parent_id"):
            q["parent_id"] = ids[q["parent_id"]]
    return items


def generate(rng: random.Random) -> list[dict]:
    for mod in (w02, w03, w04, w05, w06, w07, w08, w09, w10, w11):
        mod.wk.used.clear()
    items = [
        w02.growth(rng, "medium"), w02.sort_counts(rng, "medium", "insertion"), w03.probe_orders(rng, "hard"), w03.qs_pivot(rng, "medium"),
        w04.bfs_q(rng, "medium", "order"), w04.topo(rng, "hard", "count"), w05.dij_q(rng, "medium", "order"), w05.mst(rng, "medium"),
        w06.heap_ops(rng, "medium"), w06.bst_depth(rng, "medium"), w07.avl_count(rng, "medium"), w07.huffman(rng, "medium"),
        w08.master(rng, "medium"), w09.grid_paths(rng, "hard"), w10.kmp_cell(rng, "medium"), w11.vc_plain(rng, "easy"), w11.lp_constraint(rng, "easy"),
    ]
    items += w07.comp_group(rng)
    items = relabel(items)
    earlier = [q for q in load_jsonl(QUESTIONS / "pdsa.jsonl") if q["week"] != W]
    dup = find_duplicates(in_context(items), in_context(earlier))
    bad_parents = {q["parent_id"] for q in items if q["id"] in dup and q.get("parent_id")}
    return [q for q in items if q["id"] not in dup and q["id"] not in bad_parents and q.get("parent_id") not in bad_parents]
