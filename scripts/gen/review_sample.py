#!/usr/bin/env python3
"""Draw the CHECKPOINT D sample for a course: N random answerable items with everything a reviewer needs.

  python -m scripts.gen.review_sample mad-1 --seed 20261001      -> data/review/review_<course>_<date>.jsonl
"""
from __future__ import annotations

import argparse
import datetime
import json
import random

from scripts.verify.common import QUESTIONS, REVIEW, load_jsonl

KEYS = ("id", "week", "kind", "topic_ids", "sub_topic", "difficulty", "stem_md", "options", "answer", "hint_md", "explanation_md", "answer_source", "trap")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("course")
    ap.add_argument("--n", type=int, default=20)
    ap.add_argument("--seed", type=int, required=True)
    a = ap.parse_args(argv)
    qs = load_jsonl(QUESTIONS / f"{a.course}.jsonl")
    parents = {q["id"]: q for q in qs if q["kind"] == "comprehension_parent"}
    sample = random.Random(a.seed).sample([q for q in qs if q["kind"] != "comprehension_parent"], a.n)
    out = REVIEW / f"review_{a.course}_{datetime.date.today().isoformat()}.jsonl"
    with out.open("w", encoding="utf-8") as f:
        for q in sample:
            r = {k: q.get(k) for k in KEYS}
            if q.get("parent_id"):
                r["shared_stem_md"] = parents[q["parent_id"]]["stem_md"]
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(f"{out}: {a.n} items, weeks {sorted(q['week'] for q in sample)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
