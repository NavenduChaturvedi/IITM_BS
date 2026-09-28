#!/usr/bin/env python3
"""One unit = (course, week). DATASET_SPEC per-unit recipe as three commands.

  python -m scripts.gen.unit build    maths-2 3   # run generator, write candidates + blind file
  (blind re-solve: a separate pass reads ONLY the blind file and writes the .resolve.jsonl)
  python -m scripts.gen.unit finalize maths-2 3   # compare, validate, originality, dedupe, KaTeX, append

Files (data/review/units/, committed): <course>_wNN.candidates.jsonl, .blind.jsonl, .resolve.jsonl
Outputs: data/questions/<course>.jsonl (accepted), data/review/rejects.csv, data/review/unit_log.csv
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import importlib
import json
import random
import re
import sys
from collections import Counter
from pathlib import Path

from scripts.gen.select import select
from scripts.verify.common import INTERIM, QUESTIONS, REVIEW, SCHEMA, load_jsonl, write_jsonl
from scripts.verify.dedupe import find_duplicates, in_context
from scripts.verify.originality import Corpus
from scripts.verify.runners import katex_check

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from validate_questions import check_items  # noqa: E402

UNITS = REVIEW / "units"
PER_WEEK = 15  # answerable items kept per unit after relevance selection (NV, 2026-09-28)  # committed: candidates, blind view and re-solve answers are the audit trail
PASS_MIN = 0.85
TARGET_FORMAT = {"mcq": 0.40, "msq": 0.20, "nat": 0.30, "child": 0.10}
TARGET_DIFF = {"easy": 0.35, "medium": 0.45, "hard": 0.20}


def rel(p: Path) -> str:
    try:
        return str(p.relative_to(INTERIM.parent.parent))
    except ValueError:
        return str(p)


def paths(course: str, week: int) -> dict[str, Path]:
    stem = f"{course}_w{week:02d}"
    return {k: UNITS / f"{stem}.{k}.jsonl" for k in ("pool", "candidates", "blind", "resolve")}


def mix(items: list[dict]) -> tuple[dict, dict, int]:
    answerable = [q for q in items if q["kind"] != "comprehension_parent"]
    n = len(answerable) or 1
    fmt = Counter("child" if q.get("parent_id") else q["kind"] for q in answerable)
    diff = Counter(q["difficulty"] for q in answerable)
    traps = sum(1 for q in answerable if q.get("trap"))
    return ({k: round(fmt[k] / n, 2) for k in TARGET_FORMAT}, {k: round(diff[k] / n, 2) for k in TARGET_DIFF}, traps)


def blind_view(q: dict, parents: dict) -> dict:
    v = {"id": q["id"], "kind": q["kind"], "stem_md": q["stem_md"]}
    if q.get("parent_id"):
        v["shared_stem_md"] = parents[q["parent_id"]]["stem_md"]
    if q.get("options"):
        v["options"] = [{"id": o["id"], "text_md": o["text_md"]} for o in q["options"]]
    return v


def build(course: str, week: int, seed: int | None = None, n: int = PER_WEEK) -> int:
    mod = importlib.import_module(f"scripts.gen.{course.replace('-', '')}.w{week:02d}")
    rng = random.Random(seed if seed is not None else f"{course}:{week}")
    pool, seen = [], set()
    for q in mod.generate(rng):  # identical generated items share an id: keep the first (they would skew selection)
        if q["id"] not in seen:
            pool.append(q)
            seen.add(q["id"])
    p = paths(course, week)
    write_jsonl(p["pool"], pool)
    items = select(pool, course, n) if n else pool  # keep the n most exam-relevant (D20)
    write_jsonl(p["candidates"], items)
    parents = {q["id"]: q for q in items if q["kind"] == "comprehension_parent"}
    blind = [blind_view(q, parents) for q in items if q["kind"] != "comprehension_parent"]
    write_jsonl(p["blind"], blind)
    fmt, diff, traps = mix(items)
    print(f"built pool of {len(pool)}; kept {len(items)} items ({len(blind)} answerable) -> {rel(p['candidates'])}")
    print(f"format {fmt} target {TARGET_FORMAT}")
    print(f"difficulty {diff} target {TARGET_DIFF}")
    print(f"traps {traps}/{len(blind)} (target ~1/3)")
    print(f"blind file for re-solve: {rel(p['blind'])}")
    ids = [q["id"] for q in items]
    dups = sorted({i for i in ids if ids.count(i) > 1})
    if dups:
        print(f"WARNING: {len(dups)} duplicate item id(s) {dups}: change the generator before the blind pass")
    return 0


def agrees(q: dict, got) -> bool:
    a = q["answer"]
    if got is None:
        return False
    if a["type"] == "sql":  # compare result sets on the sample database
        from scripts.gen.dbms.schemas import SCHEMAS
        from scripts.verify.runners import run_sql, same_result
        try:
            return same_result(run_sql(SCHEMAS[a["schema_id"]], str(got)), run_sql(SCHEMAS[a["schema_id"]], a["reference_query"]), a.get("order_matters", False))
        except Exception:
            return False
    if a["type"] == "options":
        g = got if isinstance(got, list) else [got]
        return sorted(map(str, g)) == sorted(a["option_ids"])
    try:
        x = float(got)
    except (TypeError, ValueError):
        return False
    if a["type"] == "numeric":
        tol = max(a.get("tolerance") or 0.0, 1e-6 * max(1.0, abs(a["value"])))
        return abs(x - a["value"]) <= tol
    if a["type"] == "range":
        return a["min"] <= x <= a["max"]
    return False


def markup_lint(q: dict) -> str | None:
    """Catch '$..$$..$' adjacency (opens display math by accident), unbalanced $, and LaTeX commands outside math."""
    texts = [q.get("stem_md") or "", q.get("explanation_md") or "", q.get("hint_md") or ""] + [o["text_md"] for o in q.get("options") or []]
    for t in texts:
        for m in re.finditer(r"\$\$", t):
            b, a = t[:m.start()], t[m.end():]
            if b and not b.endswith("\n") and a and not a.startswith("\n"):
                return f"markup: adjacent $$ in {t[max(0, m.start() - 20):m.end() + 20]!r}"
        if (t.count("$") - 2 * t.count("$$")) % 2:
            return "markup: unbalanced $"
        bare = re.sub(r"```.*?```|`[^`]*`|\$\$.*?\$\$|\$[^$]*\$", " ", t, flags=re.S)  # drop code, display and inline math
        cmd = re.search(r"\\(frac|sqrt|mu|sigma|lambda|theta|alpha|beta|le|ge|ne|cdot|times|sum|int|bar|hat|text|left|right)\b", bare)
        if cmd:
            return f"markup: LaTeX command outside math: {bare[max(0, cmd.start() - 20):cmd.end() + 10]!r}"
    return None


def option_clash(q: dict) -> str | None:
    """MCQ/MSQ options that say the same thing but carry different keys:
    identical text (whitespace-insensitive), or the same unordered pair written '$a$ and $b$' / '$b$ and $a$'."""
    pair = re.compile(r"^\$([^$]+)\$ and \$([^$]+)\$$")

    def canon(t: str):
        t = re.sub(r"\s+", "", t)
        m = pair.match(re.sub(r"\$and\$", "$ and $", t))
        return ("pair", frozenset(m.groups())) if m else ("text", t)

    opts = q.get("options") or []
    for i in range(len(opts)):
        for j in range(i + 1, len(opts)):
            if canon(opts[i]["text_md"]) == canon(opts[j]["text_md"]) and bool(opts[i].get("is_correct")) != bool(opts[j].get("is_correct")):
                return f"options {opts[i]['id']} and {opts[j]['id']} say the same thing but have different keys"
    return None


def sql_check(q: dict) -> str | None:
    """A write-a-query item's reference query must run and return at least one row."""
    if q.get("kind") != "sql":
        return None
    from scripts.gen.dbms.schemas import SCHEMAS
    from scripts.verify.runners import run_sql
    try:
        rows = run_sql(SCHEMAS[q["answer"]["schema_id"]], q["answer"]["reference_query"])
    except Exception as e:  # noqa: BLE001
        return f"sql: reference query fails: {e}"
    return None if rows else "sql: reference query returns no rows (a wrong query could match by accident)"


def log_rows(path: Path, header: list[str], rows: list[list]) -> None:
    new = not path.exists()
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        if new:
            w.writerow(header)
        w.writerows(rows)


def finalize(course: str, week: int, force: bool = False) -> int:
    p = paths(course, week)
    items = load_jsonl(p["candidates"])
    seen_ids, dup_items, unique = set(), [], []
    for q in items:  # identical generated items share an id: keep the first, log the rest
        (dup_items if q["id"] in seen_ids else unique).append(q)
        seen_ids.add(q["id"])
    items = unique
    resolve: dict = {}
    for r in load_jsonl(p["resolve"]):  # first occurrence wins, matching the kept copy of a duplicated item
        resolve.setdefault(r["id"], r.get("answer"))
    if not resolve:
        print(f"FAIL: no blind re-solve file {p['resolve']}")
        return 1
    answerable = [q for q in items if q["kind"] != "comprehension_parent"]
    reasons: dict[str, str] = {}
    n_generated = len(answerable) + len([d for d in dup_items if d["kind"] != "comprehension_parent"])

    # 6. blind re-solve
    for q in answerable:
        if not agrees(q, resolve.get(q["id"])):
            reasons[q["id"]] = f"blind re-solve disagrees: got {resolve.get(q['id'])!r}, computed {q['answer'].get('option_ids', q['answer'].get('value', q['answer']))!r}"
    blind_agree = 1 - len(reasons) / max(1, len(answerable))

    # 9. schema + structural checks (per item)
    schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
    for e in check_items(items, schema):
        qid = e.split(":", 1)[0]
        reasons.setdefault(qid, f"validation: {e.split(':', 1)[1].strip()}")

    for q in items:
        why = markup_lint(q) or option_clash(q) or sql_check(q)
        if why:
            reasons.setdefault(q["id"], why)

    # KaTeX
    kx = katex_check(items)
    for qid, d in kx.items():
        if d["errors"]:
            reasons.setdefault(qid, f"katex: {d['errors'][0]['message']}")
    katex_blocks = sum(d["blocks"] for d in kx.values())
    katex_fail = sum(len(d["errors"]) for d in kx.values())

    # 8. originality
    corpus = Corpus()
    orig_rejects = 0
    for q in items:
        r = corpus.check(q)
        if not r["ok"]:
            orig_rejects += 1
            reasons.setdefault(q["id"], f"originality: {r['reason']}")

    # 9. dedupe against the dataset
    out = QUESTIONS / f"{course}.jsonl"
    existing = load_jsonl(out)
    others = [q for q in existing if q.get("week") != week]  # a re-run replaces this week's rows
    for qid, why in find_duplicates(in_context(items), in_context(others)).items():
        reasons.setdefault(qid, f"dedupe: {why}")

    # comprehension groups live or die together
    for q in items:
        if q.get("parent_id") and q["id"] in reasons:
            reasons.setdefault(q["parent_id"], "comprehension child rejected")
    for q in items:
        if q.get("parent_id") and q["parent_id"] in reasons:
            reasons.setdefault(q["id"], "comprehension group rejected")

    accepted = [q for q in items if q["id"] not in reasons]
    acc_ans = [q for q in accepted if q["kind"] != "comprehension_parent"]
    pass_rate = len(acc_ans) / max(1, n_generated)
    for q in accepted:
        q["status"] = "verified"
        if q["kind"] != "comprehension_parent":
            q["answer_verified"] = "computed_match" if q["answer_source"] == "computed" else "independent_solve_match"

    stamp = dt.datetime.now().isoformat(timespec="seconds")
    log_rows(REVIEW / "rejects.csv", ["logged_at", "course", "week", "id", "archetype", "reason"],
             [[stamp, course, week, q["id"], q.get("archetype"), reasons[q["id"]]] for q in items if q["id"] in reasons]
             + [[stamp, course, week, d["id"], d.get("archetype"), "dedupe: identical to an earlier item in this unit"] for d in dup_items])
    fmt, diff, traps = mix(accepted)
    print(f"blind re-solve agreement: {blind_agree:.1%} ({len(answerable)} answerable)")
    print(f"KaTeX: {katex_blocks - katex_fail}/{katex_blocks} blocks parse")
    print(f"originality: {orig_rejects} rejects; corpus files = {corpus.n_files}" + ("  (WARNING: data/raw empty, check proves nothing)" if corpus.n_files == 0 else ""))
    print(f"rejected {len(reasons) + len(dup_items)}; accepted {len(acc_ans)}/{n_generated} answerable = pass {pass_rate:.1%}")
    for d in dup_items:
        print(f"  x {d['id']} (second copy): dedupe: identical to an earlier item in this unit")
    for qid, why in reasons.items():
        print(f"  x {qid}: {why}")
    print(f"accepted mix: format {fmt}, difficulty {diff}, traps {traps}")
    if pass_rate < PASS_MIN and not force:
        print(f"FAIL: pass rate below {PASS_MIN:.0%}; nothing appended. Fix the generator and rebuild.")
        log_rows(REVIEW / "unit_log.csv", ["logged_at", "course", "week", "generated", "accepted", "pass_rate", "blind_agree", "katex_fail", "originality_rejects", "corpus_files", "appended"],
                 [[stamp, course, week, n_generated, len(acc_ans), round(pass_rate, 3), round(blind_agree, 3), katex_fail, orig_rejects, corpus.n_files, False]])
        return 1
    # replace this unit's earlier rows (re-runs), then append
    write_jsonl(out, others + accepted)
    log_rows(REVIEW / "unit_log.csv", ["logged_at", "course", "week", "generated", "accepted", "pass_rate", "blind_agree", "katex_fail", "originality_rejects", "corpus_files", "appended"],
             [[stamp, course, week, n_generated, len(acc_ans), round(pass_rate, 3), round(blind_agree, 3), katex_fail, orig_rejects, corpus.n_files, True]])
    print(f"wrote {rel(out)}: {len(others) + len(accepted)} items total")
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["build", "finalize"])
    ap.add_argument("course")
    ap.add_argument("week", type=int)
    ap.add_argument("--seed", type=int)
    ap.add_argument("--n", type=int, default=PER_WEEK, help="answerable items to keep (0 = keep the whole pool)")
    ap.add_argument("--force", action="store_true", help="append even below the 85%% pass gate (log why in PROGRESS.md)")
    a = ap.parse_args(argv)
    return build(a.course, a.week, a.seed, a.n) if a.cmd == "build" else finalize(a.course, a.week, a.force)


if __name__ == "__main__":
    sys.exit(main())
