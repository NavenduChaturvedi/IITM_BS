#!/usr/bin/env python3
"""One-off (2026-09-28): apply the 15-per-week relevance selection to units that were already built and
blind-checked at 32 items. The old candidates become the pool; the kept items reuse their blind answers.

  python -m scripts.gen.trim_units maths-2 1 3 4 5 6 7 8 9 11
"""
from __future__ import annotations

import sys

from scripts.gen import unit
from scripts.gen.select import select
from scripts.verify.common import load_jsonl, write_jsonl


def trim(course: str, week: int, n: int = unit.PER_WEEK) -> None:
    p = unit.paths(course, week)
    pool, seen = [], set()
    for q in load_jsonl(p["candidates"]):  # identical duplicates keep the first copy
        if q["id"] not in seen:
            pool.append(q)
            seen.add(q["id"])
    res = {}
    for r in load_jsonl(p["resolve"]):
        res.setdefault(r["id"], r)
    kept = select(pool, course, n)
    parents = {q["id"]: q for q in kept if q["kind"] == "comprehension_parent"}
    write_jsonl(p["pool"], pool)
    write_jsonl(p["candidates"], kept)
    blind = [unit.blind_view(q, parents) for q in kept if q["kind"] != "comprehension_parent"]
    write_jsonl(p["blind"], blind)
    write_jsonl(p["resolve"], [res[b["id"]] for b in blind])
    print(f"{course} W{week}: pool {len(pool)} -> kept {len(blind)} answerable")


if __name__ == "__main__":
    for w in sys.argv[2:]:
        trim(sys.argv[1], int(w))
