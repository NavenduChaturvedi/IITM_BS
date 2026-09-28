#!/usr/bin/env python3
"""Top a finalized unit back up to PER_WEEK after items were rejected (blind disagreement, dedupe, lint).

  python -m scripts.gen.topup dbms 7            # adds the next-best pool items to candidates + blind
  -> blind-solve data/review/units/<course>_wNN.topup.blind.jsonl, append the answers to <unit>.resolve.jsonl,
     then `python -m scripts.gen.unit finalize <course> <week>` as usual.

Only standalone items are added (never half a comprehension group). The pick is the same relevance ranking as
select.py, run with a larger N, keeping only items not already in the candidates. Rejected items stay in the
candidates file, so they are re-rejected and logged again: the audit trail is unchanged.
"""
from __future__ import annotations

import argparse
import sys

from scripts.gen.select import select
from scripts.gen.unit import PER_WEEK, blind_view, paths, rel
from scripts.verify.common import QUESTIONS, load_jsonl, write_jsonl


def topup(course: str, week: int) -> int:
    p = paths(course, week)
    cands = load_jsonl(p["candidates"])
    kept = [q for q in load_jsonl(QUESTIONS / f"{course}.jsonl") if q["week"] == week and q["kind"] != "comprehension_parent"]
    need = PER_WEEK - len(kept)
    if need <= 0:
        print(f"{course} W{week}: already {len(kept)} answerable, nothing to do")
        return 0
    have = {q["id"] for q in cands}
    pool = load_jsonl(p["pool"])
    extra: list[dict] = []
    for n in range(PER_WEEK + 1, PER_WEEK + 30):
        extra = [q for q in select(pool, course, n) if q["id"] not in have and q["kind"] != "comprehension_parent" and not q.get("parent_id")]
        if len(extra) >= need:
            break
    extra = extra[:need]
    if not extra:
        print(f"{course} W{week}: pool has no unused standalone item; extend the generator")
        return 1
    write_jsonl(p["candidates"], cands + extra)
    write_jsonl(p["blind"], load_jsonl(p["blind"]) + [blind_view(q, {}) for q in extra])
    out = p["blind"].with_name(p["blind"].name.replace(".blind.", ".topup.blind."))
    write_jsonl(out, [blind_view(q, {}) for q in extra])
    print(f"{course} W{week}: {len(kept)} kept, added {len(extra)} ({', '.join(q['archetype'] for q in extra)}); blind file for the new items: {rel(out)}")
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("course")
    ap.add_argument("week", type=int)
    a = ap.parse_args(argv)
    return topup(a.course, a.week)


if __name__ == "__main__":
    sys.exit(main())
