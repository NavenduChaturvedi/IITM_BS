#!/usr/bin/env python3
"""After a rebuild, keep blind answers for items whose id did not change and list the items that still need one.

  python -m scripts.gen.pending_blind mad-1 2     # prunes <unit>.resolve.jsonl to current ids, writes <unit>.pending.blind.jsonl
Then blind-solve the pending file, append its answers to <unit>.resolve.jsonl and finalize. An item id is a hash of
its stem and options, so an unchanged id means the solver saw exactly this question.
"""
from __future__ import annotations

import sys

from scripts.gen.unit import paths, rel
from scripts.verify.common import load_jsonl, write_jsonl


def main(course: str, week: int) -> int:
    p = paths(course, week)
    blind = load_jsonl(p["blind"])
    ids = {b["id"] for b in blind}
    res = [r for r in load_jsonl(p["resolve"]) if r["id"] in ids]
    have = {r["id"] for r in res}
    pending = [b for b in blind if b["id"] not in have]
    write_jsonl(p["resolve"], res)
    out = p["blind"].with_name(p["blind"].name.replace(".blind.", ".pending.blind."))
    write_jsonl(out, pending)
    print(f"{course} W{week}: kept {len(res)} blind answers, {len(pending)} item(s) pending -> {rel(out)}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1], int(sys.argv[2])))
