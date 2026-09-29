"""Turn verified bank problems into code_python items: data/questions/python.jsonl.

Only function problems whose bank solution reproduces the statement's own example are used (verify_bank.py).
All of them are third-party text: license_status private_reference_only, answer_source third_party_key.
"""
from __future__ import annotations

import ast
import json
from datetime import date
from pathlib import Path

from scripts.verify.common import QUESTIONS, load_jsonl, make_id
from scripts.verify.dedupe import find_duplicates

SRC = Path("data/interim/python_bank_checked.jsonl")
TOPIC = {"Data Types & Basics": "oppe-basics", "Data Types & Expressions": "oppe-basics", "Data Processing": "oppe-data-processing"}
FILES = {"oppe1": "data/raw/python/banks/OPPE1_top200_unknowniitians.pdf", "oppe2": "data/raw/python/banks/OPPE2_top200_unknowniitians.pdf"}


def signature(code: str, fn: str) -> str:
    for node in ast.parse(code).body:
        if isinstance(node, ast.FunctionDef) and node.name == fn:
            return code.splitlines()[node.lineno - 1].rstrip()
    raise KeyError(fn)


def item(r: dict) -> dict:
    fn = r["check_info"]["fn"]
    stem = f"**{r['title']}**\n\n{r['statement']}\n\nImplement the function (no input/output handling):\n\n```python\n{signature(r['code'], fn)}\n    ...\n```"
    arch = f"py-{r['bank']}-{TOPIC[r['section']]}"
    return {
        "id": make_id("python", stem, arch), "subject": "python", "level": "foundation", "kind": "code_python", "parent_id": None, "order_in_parent": None,
        "stem_md": stem, "answer": {"type": "code", "reference_solution": r["code"], "tests": [dict(t, function=fn) for t in r["check_info"]["tests"]]},
        "answer_source": "third_party_key", "answer_verified": "computed_match", "marks": None, "topic_ids": [TOPIC[r["section"]]], "week": None, "methods": [],
        "difficulty": r["difficulty"], "confidence": None, "tagger_rationale": "bank marks it [PYQ]" if r["pyq"] else None, "hint_md": None,
        "explanation_md": r["note"] or None,
        "source": {"type": "third_party_bank", "file": FILES[r["bank"]], "page": r["page"], "publisher": "Unknown IITians", "term": None,
                   "official_question_id": f"{r['bank'].upper()} Q{r['q']}", "parent_seed_id": None},
        "license_status": "private_reference_only", "extraction": {"method": "text", "model": None, "cost_usd_est": None}, "status": "verified",
        "created_at": date.today().isoformat(), "syllabus_confidence": "inferred", "sub_topic": r["section"], "trap": None, "archetype": arch,
    }


def main():
    rows = [json.loads(l) for l in SRC.open()]
    out = []
    for q in (item(r) for r in rows if r["check"] == "ok"):
        if not find_duplicates([q], out):  # the two banks repeat some problems; keep the first copy
            out.append(q)
    path = QUESTIONS / "python.jsonl"
    io = [q for q in load_jsonl(path) if q.get("answer", {}).get("mode") == "io"] if path.exists() else []  # I/O half: io_build.py (D44)
    with path.open("w") as fh:
        for q in out + io:
            fh.write(json.dumps(q, ensure_ascii=False) + "\n")
    print(f"wrote {len(out)} items -> {QUESTIONS / 'python.jsonl'}")


if __name__ == "__main__":
    main()
