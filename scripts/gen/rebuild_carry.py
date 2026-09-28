#!/usr/bin/env python3
"""Rebuild a unit after a wording-only generator fix and carry the blind answers forward by position.

  python -m scripts.gen.rebuild_carry maths-2 10 m2w10-ascent-msq m2w10-steepest-up ...

Refuses unless the rebuilt unit has the same length, the same archetype at every position, identical answers
(option ids / values), and stem/option changes only in the listed archetypes. Use it only when the generator's
random draws are unchanged; otherwise run a fresh blind pass.
"""
from __future__ import annotations

import json
import sys

from scripts.gen import unit
from scripts.verify.common import load_jsonl, write_jsonl


def main(course: str, week: int, allowed: set[str]) -> int:
    p = unit.paths(course, week)
    old, res = load_jsonl(p["candidates"]), load_jsonl(p["resolve"])
    old_blind = load_jsonl(p["blind"])
    unit.build(course, week)
    new, new_blind = load_jsonl(p["candidates"]), load_jsonl(p["blind"])
    assert len(old) == len(new) and len(old_blind) == len(new_blind) == len(res), "unit size changed: run a fresh blind pass"
    changed = []
    for a, b in zip(old, new):
        assert a["archetype"] == b["archetype"], f"archetype drift at {a['archetype']} -> {b['archetype']}: rng changed, run a fresh blind pass"
        assert a["answer"] == b["answer"], f"answer changed for {a['archetype']}"
        same = a["stem_md"] == b["stem_md"] and [o["text_md"] for o in a.get("options") or []] == [o["text_md"] for o in b.get("options") or []]
        if not same:
            assert a["archetype"] in allowed, f"unexpected wording change in {a['archetype']}"
            changed.append(b["archetype"])
    out = []
    for ob, nb, r in zip(old_blind, new_blind, res):
        assert r["id"] == ob["id"]
        out.append({**r, "id": nb["id"], **({"note": (r.get("note") or "") + " [carried: wording-only fix]"} if nb["id"] != ob["id"] else {})})
    write_jsonl(p["resolve"], out)
    print(f"{course} W{week}: wording changed in {len(changed)} item(s) {sorted(set(changed))}; blind answers carried by position")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1], int(sys.argv[2]), set(sys.argv[3:])))
