#!/usr/bin/env python3
"""Automatic checks from docs/EVAL.md for data/questions/*.jsonl (or given files).

- schema/question.schema.json validation
- MCQ exactly one is_correct; MSQ at least one; answer.option_ids agree with is_correct
- NAT answer parses as a number or a range
- comprehension children point at an existing comprehension_parent
- duplicate ids / official question ids / normalized-stem hashes
- copyright guard: ingested sources are private_reference_only; nothing unverified is published

KaTeX parsing is NOT checked here yet (needs node + katex; planned for P3 proper).
"""
from __future__ import annotations

import hashlib
import json
import re
import sys
import unicodedata
from pathlib import Path

import jsonschema

ROOT = Path(__file__).resolve().parent.parent
SCHEMA = ROOT / "schema" / "question.schema.json"
INGESTED = {"official_exam", "third_party_bank", "own_notes"}


def stem_hash(stem: str) -> str:
    s = unicodedata.normalize("NFKC", stem).lower()
    s = re.sub(r"[^a-z0-9]+", "", s)
    return hashlib.sha1(s.encode()).hexdigest()[:16]


def check_items(items: list[dict], schema: dict) -> list[str]:
    v = jsonschema.Draft7Validator(schema)
    errs: list[str] = []
    ids, oqids, stems = {}, {}, {}
    parents = {q.get("id") for q in items if q.get("kind") == "comprehension_parent"}
    parent_stems = {q.get("id"): q.get("stem_md", "") for q in items if q.get("kind") == "comprehension_parent"}
    for n, q in enumerate(items, 1):
        tag = q.get("id", f"line{n}")
        errs += [f"{tag}: schema: {e.message}" for e in v.iter_errors(q)]
        kind, ans, opts = q.get("kind"), q.get("answer", {}), q.get("options") or []
        correct = [o["id"] for o in opts if o.get("is_correct")]
        if kind == "mcq" and len(correct) != 1:
            errs.append(f"{tag}: mcq has {len(correct)} correct options")
        if kind == "msq" and len(correct) < 1:
            errs.append(f"{tag}: msq has no correct option")
        if kind in ("mcq", "msq") and ans.get("type") == "options" and sorted(ans.get("option_ids", [])) != sorted(correct):
            errs.append(f"{tag}: answer.option_ids disagree with is_correct")
        if kind == "nat":
            if ans.get("type") == "numeric" and not isinstance(ans.get("value"), (int, float)):
                try:
                    float(ans.get("value"))
                except (TypeError, ValueError):
                    errs.append(f"{tag}: nat value not numeric: {ans.get('value')!r}")
            elif ans.get("type") == "range" and not (isinstance(ans.get("min"), (int, float)) and isinstance(ans.get("max"), (int, float))):
                errs.append(f"{tag}: nat range needs numeric min/max")
            elif ans.get("type") not in ("numeric", "range", "none"):
                errs.append(f"{tag}: nat answer type {ans.get('type')!r}")
        if q.get("parent_id") and q["parent_id"] not in parents:
            errs.append(f"{tag}: parent_id {q['parent_id']} not found")
        src = q.get("source", {})
        if src.get("type") in INGESTED and q.get("license_status") != "private_reference_only":
            errs.append(f"{tag}: ingested item must be private_reference_only")
        if q.get("status") == "published" and q.get("answer_verified") == "unverified":
            errs.append(f"{tag}: published with unverified answer")
        if tag in ids:
            errs.append(f"{tag}: duplicate id (also line {ids[tag]})")
        ids[tag] = n
        oq = src.get("official_question_id")
        if oq:
            if oq in oqids:
                errs.append(f"{tag}: duplicate official_question_id {oq}")
            oqids[oq] = tag
        if kind != "comprehension_parent" and q.get("stem_md"):
            ctx = parent_stems.get(q.get("parent_id"), "")  # a child is identified by its shared stem too (D29)
            h = stem_hash(ctx + "|" + q["stem_md"] + "|" + "|".join(o.get("text_md", "") for o in opts))
            if h in stems:
                errs.append(f"{tag}: duplicate normalized stem of {stems[h]}")
            stems[h] = tag
    return errs


def load_jsonl(path: Path) -> list[dict]:
    return [json.loads(l) for l in path.read_text(encoding="utf-8").splitlines() if l.strip()]


def main(argv: list[str]) -> int:
    files = [Path(a) for a in argv] or sorted((ROOT / "data" / "questions").glob("*.jsonl"))
    if not files:
        print("FAIL: no question files")
        return 1
    schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
    bad = 0
    for f in files:
        items = load_jsonl(f)
        errs = check_items(items, schema)
        print(f"{f}: {len(items)} items, {len(errs)} errors")
        for e in errs[:50]:
            print(" -", e)
        bad += bool(errs)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
