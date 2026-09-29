#!/usr/bin/env python3
"""Export the question files as static JSON for the app (PLAN A1).

  python scripts/export_app_data.py                 # public: publishable items only -> app/public/data/
  python scripts/export_app_data.py --include-private --out app/.private-data   # NV's local build (never deployed)

Writes courses.json (course list with week titles and counts) and one <subject>.json per course, plus the SQL
sample databases the sql items are graded against (app/public/sql/<schema_id>.sql).
"""
from __future__ import annotations

import argparse
import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from scripts.verify.common import QUESTIONS, load_jsonl  # noqa: E402

KEEP = ("id", "kind", "parent_id", "order_in_parent", "stem_md", "options", "answer", "hint_md", "explanation_md", "trap",
        "difficulty", "week", "topic_ids", "sub_topic")


# practice packs are not week-based courses: the app calls their units "sets" (D49)
UNITS = {"sql": {"unit": "set", "note": "8 write-a-query problems each, graded by running your query on the sample databases"}}


def export(out: Path, include_private: bool) -> dict:
    tax = {s["id"]: s for s in json.loads((ROOT / "taxonomy" / "taxonomy.json").read_text())["subjects"]}
    out.mkdir(parents=True, exist_ok=True)
    courses, schemas = [], set()
    for f in sorted(QUESTIONS.glob("*.jsonl")):
        qs = [q for q in load_jsonl(f) if include_private or q["license_status"] == "publishable"]
        if not qs:
            continue
        items = []
        for q in qs:
            d = {k: q.get(k) for k in KEEP}
            if d["options"]:
                d["options"] = [{"id": o["id"], "text_md": o["text_md"]} for o in d["options"]]
            items.append(d)
            if q["answer"].get("schema_id"):
                schemas.add(q["answer"]["schema_id"])
        subj = tax.get(f.stem, {})
        weeks = []
        for w in subj.get("weeks", []):
            n = sum(1 for q in qs if q["week"] == w["week"] and q["kind"] != "comprehension_parent")
            if n:
                weeks.append({"week": w["week"], "title": w["title"], "count": n})
        loose = sum(1 for q in qs if q["week"] is None and q["kind"] != "comprehension_parent")
        used = {t for q in qs for t in q["topic_ids"]}
        topics = {t["id"]: t["name"] for w in subj.get("weeks", []) for t in w.get("topics", [])}
        topics.update({t["id"]: t["name"] for t in subj.get("unplaced_topics", [])})
        extra = UNITS.get(f.stem, {})
        courses.append({**extra, "id": f.stem, "name": subj.get("name", f.stem), "level": qs[0]["level"], "weeks": weeks, "unweeked": loose,
                        "count": sum(1 for q in qs if q["kind"] != "comprehension_parent"),
                        "topics": {t: topics.get(t, t.replace("-", " ")) for t in sorted(used)}})
        (out / f"{f.stem}.json").write_text(json.dumps(items, ensure_ascii=False, separators=(",", ":")))
    (out / "courses.json").write_text(json.dumps(courses, ensure_ascii=False, indent=1))
    sql_out = out.parent / "sql"
    sql_out.mkdir(parents=True, exist_ok=True)
    for s in sorted(schemas):
        shutil.copy(ROOT / "data" / "sql" / f"{s}.sql", sql_out / f"{s}.sql")
    return {"courses": len(courses), "items": sum(c["count"] for c in courses), "schemas": sorted(schemas)}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--include-private", action="store_true")
    ap.add_argument("--out", default=str(ROOT / "app" / "public" / "data"))
    a = ap.parse_args(argv)
    r = export(Path(a.out), a.include_private)
    print(f"exported {r['items']} answerable items in {r['courses']} courses -> {a.out}; sql schemas {r['schemas']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
