"""Split the bank's I/O problems (verify_bank check == io_unchecked) into batches for the spec agent.

Each batch row: key, title, statement, reference code. The spec agent (sees the code) writes the input/output format
and test inputs; io_build.py runs the reference on them; a blind agent then solves from the stem alone (D44).
"""
from __future__ import annotations

import json
from pathlib import Path

SRC = Path("data/interim/python_bank_checked.jsonl")
OUT = Path("data/interim/io")
BATCH = 35


def main():
    rows = [json.loads(l) for l in SRC.open() if json.loads(l)["check"] == "io_unchecked"]
    OUT.mkdir(parents=True, exist_ok=True)
    for k in range(0, len(rows), BATCH):
        with (OUT / f"batch{k // BATCH + 1}.src.jsonl").open("w") as fh:
            for r in rows[k:k + BATCH]:
                fh.write(json.dumps({"key": f"{r['bank']}-q{r['q']}", "title": r["title"], "statement": r["statement"], "code": r["code"]}, ensure_ascii=False) + "\n")
    print(f"{len(rows)} I/O problems -> {(len(rows) + BATCH - 1) // BATCH} batches in {OUT}")


if __name__ == "__main__":
    main()
