"""Keep the N most exam-relevant items of a unit's candidate pool (default 15).

Deterministic greedy pick:
1. keep one comprehension group (parent + all children) if the pool has one (end-term papers are comprehension-heavy);
2. then fill by (relevance weight, archetype not yet used, sub-topic not yet used), respecting per-format caps
   (about 40% MCQ / 20% MSQ / 30% NAT of the answerable total) and per-difficulty caps (35/45/20);
3. relax the caps if the pool cannot fill N otherwise.
Relevance comes from scripts/gen/<course>/relevance.py (weight(archetype) -> 1..3).
"""
from __future__ import annotations

import importlib
import math

FORMAT_SHARE = {"mcq": 0.40, "msq": 0.20, "nat": 0.30}
DIFF_SHARE = {"easy": 0.35, "medium": 0.45, "hard": 0.20}


def select(pool: list[dict], course: str, n: int = 15) -> list[dict]:
    try:
        weight = importlib.import_module(f"scripts.gen.{course.replace('-', '')}.relevance").weight
    except ModuleNotFoundError:  # a course without a relevance table: all archetypes weigh the same
        weight = lambda archetype: 2
    parents = [q for q in pool if q["kind"] == "comprehension_parent"]
    chosen: list[dict] = []
    if parents:
        p = max(parents, key=lambda q: weight(q["archetype"]))
        chosen = [p] + [q for q in pool if q.get("parent_id") == p["id"]]
    answerable = lambda qs: [q for q in qs if q["kind"] != "comprehension_parent"]
    fcap = {k: math.ceil(v * n) for k, v in FORMAT_SHARE.items()}
    dcap = {k: math.ceil(v * n) for k, v in DIFF_SHARE.items()}
    rest = [q for q in pool if q["kind"] != "comprehension_parent" and not q.get("parent_id")]
    order = {id(q): i for i, q in enumerate(rest)}  # generator order breaks ties (stable, deterministic)

    def count(key, val):
        return sum(1 for q in answerable(chosen) if (("child" if q.get("parent_id") else q["kind"]) if key == "fmt" else q["difficulty"]) == val)

    for relax in (False, True):
        while len(answerable(chosen)) < n:
            used_arch = {q["archetype"] for q in chosen}
            used_sub = {q.get("sub_topic") for q in chosen}
            cands = [q for q in rest if q not in chosen and (relax or (count("fmt", q["kind"]) < fcap.get(q["kind"], n) and count("diff", q["difficulty"]) < dcap[q["difficulty"]]))]
            if not cands:
                break
            best = max(cands, key=lambda q: (weight(q["archetype"]), q["archetype"] not in used_arch, q.get("sub_topic") not in used_sub, -order[id(q)]))
            chosen.append(best)
    pos = {id(q): i for i, q in enumerate(pool)}
    return sorted(chosen, key=lambda q: pos[id(q)])
