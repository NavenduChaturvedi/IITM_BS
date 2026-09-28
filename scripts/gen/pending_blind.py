#!/usr/bin/env python3
"""Rebuild a unit and keep blind answers only for items the solver saw EXACTLY as they are now.

  python -m scripts.gen.pending_blind mad-1 2           # rebuild, prune resolve, write <unit>.pending.blind.jsonl
  python -m scripts.gen.pending_blind mad-1 2 --no-build  # just re-check the current blind file against the last one

An item id hashes the stem and the SORTED option texts, so a rebuild can keep the id while shuffling option letters;
comparing ids alone would carry a letter that now points at a different option. So a blind answer is kept only when
the whole blind view (stem, shared stem, options in order) is unchanged. Then blind-solve the pending file, append
its answers to <unit>.resolve.jsonl and finalize.
"""
from __future__ import annotations

import argparse
import sys

from scripts.gen import unit
from scripts.verify.common import load_jsonl, write_jsonl


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("course")
    ap.add_argument("week", type=int)
    ap.add_argument("--no-build", action="store_true")
    a = ap.parse_args(argv)
    p = unit.paths(a.course, a.week)
    snap = p["blind"].with_name(p["blind"].name.replace(".blind.", ".blind-seen."))
    seen = {b["id"]: b for b in load_jsonl(snap if snap.exists() else p["blind"])}
    if not a.no_build:
        unit.build(a.course, a.week)
    blind = load_jsonl(p["blind"])
    keep = {b["id"] for b in blind if seen.get(b["id"]) == b}
    res = [r for r in load_jsonl(p["resolve"]) if r["id"] in keep]
    have = {r["id"] for r in res}
    pending = [b for b in blind if b["id"] not in have]
    write_jsonl(p["resolve"], res)
    out = p["blind"].with_name(p["blind"].name.replace(".blind.", ".pending.blind."))
    write_jsonl(out, pending)
    write_jsonl(snap, blind)  # what the solver will have seen once the pending file is solved
    print(f"{a.course} W{a.week}: kept {len(res)} blind answers (identical view), {len(pending)} pending -> {unit.rel(out)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
