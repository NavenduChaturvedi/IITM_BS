#!/usr/bin/env python3
"""P2 acceptance check for taxonomy/taxonomy.json.

- JSON validates against schema/taxonomy.schema.json
- every week of an active subject has >= 1 topic (weeks with kind=revision are exempt
  but must name the weeks they revise)
- ids are kebab-case and unique within a subject (topics and methods separately)
- every node of a derived subject carries taxonomy_source "derived"
- stability: every topic/method id in taxonomy.seed.json for an active subject still exists
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import jsonschema

ROOT = Path(__file__).resolve().parent.parent
TAX = ROOT / "taxonomy" / "taxonomy.json"
SEED = ROOT / "taxonomy" / "taxonomy.seed.json"
SCHEMA = ROOT / "schema" / "taxonomy.schema.json"
KEBAB = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
ACTIVE = {"maths-1", "maths-2", "stats-2", "dbms", "mad-1", "pdsa", "python", "sql"}


def all_topics(subj: dict) -> list[dict]:
    out = [t for w in subj.get("weeks", []) for t in w.get("topics", [])]
    return out + subj.get("unplaced_topics", [])


def validate(tax: dict, seed: dict, schema: dict) -> list[str]:
    errs = [f"schema: {e.message} at {list(e.absolute_path)}"
            for e in jsonschema.Draft7Validator(schema).iter_errors(tax)]
    subjects = {s["id"]: s for s in tax.get("subjects", [])}
    for sid in ACTIVE:
        if sid not in subjects:
            errs.append(f"missing active subject {sid}")
    for sid, s in subjects.items():
        if sid not in ACTIVE:
            continue
        if not s.get("weeks"):
            errs.append(f"{sid}: no weeks")
        nums = [w["week"] for w in s.get("weeks", [])]
        if len(nums) != len(set(nums)):
            errs.append(f"{sid}: duplicate week numbers")
        for w in s.get("weeks", []):
            if w.get("kind") == "revision":
                if not w.get("revises_weeks"):
                    errs.append(f"{sid} week {w['week']}: revision week without revises_weeks")
            elif not w.get("topics"):
                errs.append(f"{sid} week {w['week']}: no topics")
        for kind, items in (("topic", all_topics(s)), ("method", s.get("methods", []))):
            ids = [x["id"] for x in items]
            for i in ids:
                if not KEBAB.match(i):
                    errs.append(f"{sid}: {kind} id not kebab-case: {i}")
            dups = sorted({i for i in ids if ids.count(i) > 1})
            if dups:
                errs.append(f"{sid}: duplicate {kind} ids {dups}")
        if s.get("taxonomy_source") == "derived":
            for t in all_topics(s):
                if t.get("taxonomy_source") != "derived":
                    errs.append(f"{sid}: topic {t['id']} not flagged derived")
            for w in s.get("weeks", []):
                if w.get("taxonomy_source") != "derived":
                    errs.append(f"{sid}: week {w['week']} not flagged derived")
    seed_subj = {s["id"]: s for s in seed.get("subjects", [])}
    for sid in ACTIVE & set(seed_subj) & set(subjects):
        have_t = {t["id"] for t in all_topics(subjects[sid])}
        have_m = {m["id"] for m in subjects[sid].get("methods", [])}
        for t in all_topics(seed_subj[sid]):
            if t["id"] not in have_t:
                errs.append(f"{sid}: seed topic id dropped: {t['id']}")
        for m in seed_subj[sid].get("methods", []):
            if m["id"] not in have_m:
                errs.append(f"{sid}: seed method id dropped: {m['id']}")
    return errs


def main() -> int:
    tax = json.loads(TAX.read_text(encoding="utf-8"))
    errs = validate(tax, json.loads(SEED.read_text(encoding="utf-8")), json.loads(SCHEMA.read_text(encoding="utf-8")))
    if errs:
        print("FAIL")
        for e in errs:
            print(" -", e)
        return 1
    for s in tax["subjects"]:
        if s["id"] in ACTIVE:
            weeks = s["weeks"]
            print(f"OK {s['id']}: {len(weeks)} weeks, {len(all_topics(s))} topics "
                  f"({len(s.get('unplaced_topics', []))} unplaced), {len(s['methods'])} methods, "
                  f"source={s['taxonomy_source']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
