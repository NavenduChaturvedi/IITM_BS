#!/usr/bin/env python3
"""Draw the CHECKPOINT A gold-review sample (docs/EVAL.md).

30 items with status=tagged, fixed seed, stratified: >= 8 from Tier B (official_exam)
and >= 8 NAT/MSQ. Writes data/review/sample_<date>.jsonl, which scripts/review.html loads.

The sample holds ingested (private_reference_only) text: keep it out of the public repo
(data/review/sample_*.jsonl is gitignored).
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def draw(items: list[dict], n: int = 30, seed: int = 20260928, min_b: int = 8, min_natmsq: int = 8) -> list[dict]:
    pool = sorted((q for q in items if q.get("status") == "tagged"), key=lambda q: q["id"])
    rng = random.Random(seed)
    rng.shuffle(pool)
    picked: list[dict] = []

    def take(pred, k):
        for q in pool:
            if len([p for p in picked if pred(p)]) >= k or len(picked) >= n:
                return
            if pred(q) and q not in picked:
                picked.append(q)

    take(lambda q: q.get("source", {}).get("type") == "official_exam", min_b)
    take(lambda q: q.get("kind") in ("nat", "msq"), min_natmsq)
    take(lambda q: True, n)
    return picked


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=30)
    ap.add_argument("--seed", type=int, default=20260928)
    args = ap.parse_args()
    items = []
    for f in sorted((ROOT / "data" / "questions").glob("*.jsonl")):
        items += [json.loads(l) for l in f.read_text(encoding="utf-8").splitlines() if l.strip()]
    s = draw(items, args.n, args.seed)
    out = ROOT / "data" / "review" / f"sample_{dt.date.today():%Y-%m-%d}.jsonl"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("".join(json.dumps(q, ensure_ascii=False) + "\n" for q in s), encoding="utf-8")
    nb = sum(q.get("source", {}).get("type") == "official_exam" for q in s)
    nm = sum(q.get("kind") in ("nat", "msq") for q in s)
    print(f"wrote {out.relative_to(ROOT)}: {len(s)} items ({nb} Tier B, {nm} NAT/MSQ)")
    ok = len(s) == args.n and nb >= 8 and nm >= 8
    if not ok:
        print("WARNING: stratification targets not met (not enough tagged items)")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
