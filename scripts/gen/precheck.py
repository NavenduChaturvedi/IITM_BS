#!/usr/bin/env python3
"""Run the finalize-time dedupe on a unit's candidates BEFORE the blind pass, so near-duplicates are fixed in the
generator instead of costing a blind run.   python -m scripts.gen.precheck mad-1 3"""
from __future__ import annotations

import sys

from scripts.gen.unit import paths
from scripts.verify.common import QUESTIONS, load_jsonl
from scripts.verify.dedupe import find_duplicates


def main(course: str, week: int) -> int:
    cands = [q for q in load_jsonl(paths(course, week)["candidates"]) if q["kind"] != "comprehension_parent"]
    others = [q for q in load_jsonl(QUESTIONS / f"{course}.jsonl") if q["week"] != week and q["kind"] != "comprehension_parent"]
    d = find_duplicates(cands, others)
    arch = {q["id"]: q["archetype"] for q in cands}
    for k, v in d.items():
        print(f"DUP {arch[k]} {k}: {v}")
    print(f"{course} W{week}: {len(d)} duplicate(s) among {len(cands)} candidates")
    return 1 if d else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1], int(sys.argv[2])))
