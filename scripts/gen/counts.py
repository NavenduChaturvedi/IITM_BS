#!/usr/bin/env python3
"""Refresh the 'Dataset counts' table in PROGRESS.md from data/questions and data/review/unit_log.csv.

  python -m scripts.gen.counts
"""
from __future__ import annotations

import csv
import re
from collections import defaultdict

from scripts.verify.common import QUESTIONS, REVIEW, ROOT, load_jsonl

TARGETS = {"maths-1": ("BSMA1001", 12 * 15), "pdsa": ("BSCS2002", 12 * 15), "maths-2": ("BSMA1003", 11 * 15), "dbms": ("BSCS2001", 12 * 15), "mad-1": ("BSCS2003", 12 * 15), "stats-2": ("BSMA1004", 12 * 15), "sql": ("DBMS companion", 64)}  # 15 per week (D20)
BEGIN, END = "<!-- COUNTS:BEGIN (scripts/gen/counts.py) -->", "<!-- COUNTS:END -->"


def table() -> str:
    gen = defaultdict(int)
    rej = defaultdict(int)
    weeks = defaultdict(set)
    log = REVIEW / "unit_log.csv"
    if log.exists():
        last = {}
        for r in csv.DictReader(log.open()):
            if r["appended"] == "True":
                last[(r["course"], r["week"])] = r
        for (c, w), r in last.items():
            gen[c] += int(r["generated"])
            rej[c] += int(r["generated"]) - int(r["accepted"])
            weeks[c].add(int(w))
    rows = ["| Course | Target | Done (answerable) | Verified | Rejected | Weeks done |", "|---|---|---|---|---|---|"]
    courses = sorted(set(TARGETS) | {p.stem for p in QUESTIONS.glob("*.jsonl")})
    for c in courses:
        items = [q for q in load_jsonl(QUESTIONS / f"{c}.jsonl") if q["kind"] != "comprehension_parent"]
        ver = sum(q["answer_verified"] in ("computed_match", "independent_solve_match", "official", "manual") for q in items)
        code, tgt = TARGETS.get(c, ("?", "?"))
        rows.append(f"| {c} ({code}) | {tgt} | {len(items)} | {ver} | {rej[c]} | {','.join(map(str, sorted(weeks[c]))) or '-'} |")
    return "\n".join(rows)


def main() -> int:
    p = ROOT / "PROGRESS.md"
    text = p.read_text(encoding="utf-8")
    body = f"{BEGIN}\n{table()}\n{END}"
    if BEGIN in text:
        text = re.sub(re.escape(BEGIN) + ".*?" + re.escape(END), lambda _: body, text, flags=re.S)
    else:
        text = text.replace("## Dataset counts (update every unit)\n| Course | Target | Done | Verified | Rejected |\n|---|---|---|---|---|\n",
                            f"## Dataset counts (update every unit)\n{body}\n")
    p.write_text(text, encoding="utf-8")
    print(table())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
