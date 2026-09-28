#!/usr/bin/env python3
"""Re-run the originality check on the whole dataset against the current data/raw.

  python -m scripts.gen.recheck_originality          # report only, exit 1 if anything fails
Run this whenever files are added to data/raw (units generated while it was empty were checked vacuously).
"""
from __future__ import annotations

import sys

from scripts.verify.common import QUESTIONS, load_jsonl
from scripts.verify.originality import Corpus


def main() -> int:
    c = Corpus()
    bad = 0
    total = 0
    for f in sorted(QUESTIONS.glob("*.jsonl")):
        for q in load_jsonl(f):
            if q["license_status"] != "publishable":  # private items are derived from raw text by definition (D31)
                continue
            total += 1
            r = c.check(q)
            if not r["ok"]:
                bad += 1
                print(f"x {f.stem} {q['id']} week {q.get('week')}: {r['reason']}")
    print(f"checked {total} publishable items against {c.n_files} raw files: {bad} fail")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
