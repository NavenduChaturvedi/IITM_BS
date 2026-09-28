"""Stats 2 Week 6: Refresher (revision of Weeks 1-5) (taxonomy week title).

The course uses week 6 for revision, so this unit is a mixed set: fresh instances (new random numbers) of the
week 1-5 archetypes, weighted towards patterns seen in papers, plus one comprehension group. No P/Q statements
(they would repeat earlier weeks' statements). Items keep their original topic tags; week is 6 and archetypes are
prefixed "s2w6-rev-". Answers are computed by the same code as in weeks 1-5.
"""
from __future__ import annotations

import random

from scripts.gen.stats2 import w01, w02, w03, w04, w05
from scripts.verify.common import QUESTIONS, load_jsonl, make_id
from scripts.verify.dedupe import find_duplicates

W = 6


def relabel(items: list[dict]) -> list[dict]:
    ids = {}
    for q in items:
        suffix = q["archetype"].split("-", 1)[1]
        q["week"] = W
        q["archetype"] = f"s2w6-rev-{suffix}"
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
    for mod in (w01, w02, w03, w04, w05):
        mod.wk.used.clear()
    items = [
        w01.conditional(rng, "medium"), w01.event(rng, "medium"), w01.missing(rng, "easy"),
        w02.sum_pmf(rng, "medium"), w02.maxmin(rng, "hard"), w02.poisson_sum(rng, "medium"),
        w03.lin_var(rng, "medium"), w03.cov_affine(rng, "medium"), w03.chebyshev(rng, "hard"), w03.diff_means(rng, "hard"), w03.table_cov(rng, "medium"),
        w04.prob_interval(rng, "medium"), w04.exponential(rng, "medium"), w04.exponential(rng, "hard"), w04.uniform_q(rng, "easy"),
        w05.standardize(rng, "easy"), w05.clt_model(rng, "medium"), w05.clt_threshold(rng, "hard"), w05.mixture(rng, "medium"), w05.marginal_region(rng, "medium"),
    ]
    items += w01.comp_group(rng)
    items = relabel(items)
    # drop fresh instances that coincide with an item already stored for weeks 1-5 (small case tables can repeat)
    earlier = [q for q in load_jsonl(QUESTIONS / "stats-2.jsonl") if q["week"] != W and q["kind"] != "comprehension_parent"]
    dup = find_duplicates([q for q in items if q["kind"] != "comprehension_parent"], earlier)
    bad_parents = {q["parent_id"] for q in items if q["id"] in dup and q.get("parent_id")}
    return [q for q in items if q["id"] not in dup and q["id"] not in bad_parents and q.get("parent_id") not in bad_parents]
