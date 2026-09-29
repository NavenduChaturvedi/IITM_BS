"""Python OPPE bank, I/O half (D44): stdin/stdout items graded by comparing printed output.

  python -m scripts.gen.python.io_build expect [N]  # run the reference on each spec's test inputs -> batchN.blind.jsonl
  python -m scripts.gen.python.io_build finalize    # grade the blind solutions, write io items into python.jsonl

Specs (data/review/python_io/batchN.spec.jsonl) are written by an agent that saw the bank code: a restated problem,
input/output formats and 4 test inputs. Expected outputs come from running the bank's reference solution. A blind
agent then solves each problem from the stem alone (batchN.solve.jsonl); an item is kept only when the blind program
prints the same output as the reference on every test (answer_verified independent_solve_match). Disagreements and cross-bank
repeats go to data/review/python_io/conflicts.csv and the item is left out. All items stay private_reference_only (D31).
"""
from __future__ import annotations

import csv
import json
import re
import sys
from datetime import date
from pathlib import Path

from scripts.verify.common import QUESTIONS, load_jsonl, make_id, write_jsonl
from scripts.verify.runners import run_python

SRC = Path("data/interim/python_bank_checked.jsonl")
DIR = Path("data/review/python_io")
FILES = {"oppe1": "data/raw/python/banks/OPPE1_top200_unknowniitians.pdf", "oppe2": "data/raw/python/banks/OPPE2_top200_unknowniitians.pdf"}
TOPIC = "oppe-io"
# bank problems left out because the reference itself is off (spec agents' flags, checked by hand)
EXCLUDE = {
    "oppe2-q133": "reference prints n as an extra first line",
    "oppe1-q141": "title says upper half, reference prints the full diamond",
    "oppe2-q146": "title says upper half, reference prints the full diamond",
    "oppe1-q155": "title says zigzag, reference prints an X/V shape",
    "oppe2-q188": "title says zigzag, reference prints an X/V shape",
    "oppe2-q137": "file based: a function over file names, no stdin/stdout",
    "oppe2-q138": "file based: a function over file names, no stdin/stdout",
    "oppe2-q139": "file based: a function over file names, no stdin/stdout",
    # repeats the automatic check misses (same task, differently written code), found by reading the kept list
    "oppe2-q163": "cross-bank repeat of OPPE1 Q186 (harmonic sum)",
    "oppe2-q172": "cross-bank repeat of OPPE1 Q180 (perfect number)",
}


def norm(out: str) -> str:
    """OPPE-style comparison: ignore trailing spaces on each line and trailing blank lines (same rule as app/src/pyharness.py)."""
    return "\n".join(l.rstrip() for l in out.replace("\r\n", "\n").split("\n")).rstrip("\n")


def bank() -> dict[str, dict]:
    return {f"{r['bank']}-q{r['q']}": r for r in map(json.loads, SRC.open()) if r["check"] == "io_unchecked"}


def specs(only: str | None = None):
    for f in sorted(DIR.glob(f"batch{only or '*'}.spec.jsonl")):
        yield f, load_jsonl(f)


def stem(r: dict, s: dict, sample_out: str) -> str:
    return (f"**{r['title']}**\n\n{s['statement_md']}\n\n**Input format**\n\n{s['input_format_md']}\n\n**Output format**\n\n{s['output_format_md']}\n\n"
            f"**Sample input**\n\n```text\n{s['tests'][0].rstrip(chr(10))}\n```\n\n**Sample output**\n\n```text\n{sample_out}\n```\n\n"
            "Read from standard input with `input()` and print the answer.")


def expect(only: str | None = None):
    b = bank()
    for f, rows in specs(only):
        blind, bad = [], 0
        for s in rows:
            r = b[s["key"]]
            if s["key"] in EXCLUDE:
                s["expected"] = None
                continue
            outs = []
            for t in s["tests"]:
                rc, out, err = run_python(r["code"], stdin=t, timeout=10)
                if rc != 0 or not out.strip():
                    outs = None
                    break
                outs.append(norm(out))
            s["expected"] = outs
            if outs is None:
                bad += 1
                continue
            blind.append({"key": s["key"], "stem_md": stem(r, s, outs[0])})
        write_jsonl(f, rows)
        write_jsonl(f.with_name(f.name.replace(".spec.", ".blind.")), blind)
        print(f"{f.name}: {len(blind)} ready for blind solve, {bad} reference failures")


def finalize():
    b = bank()
    items, conflicts = [], []
    for f, rows in specs():
        solve_f = f.with_name(f.name.replace(".spec.", ".solve."))
        if not solve_f.exists():
            print(f"skip {f.name}: no {solve_f.name}")
            continue
        solved = {x["key"]: x for x in load_jsonl(solve_f)}
        for s in rows:
            r, x = b[s["key"]], solved.get(s["key"])
            if s["key"] in EXCLUDE or not s.get("expected") or not x or x.get("FLAG"):
                why = EXCLUDE.get(s["key"]) or ("reference failed on a test input" if not s.get("expected") else (x or {}).get("FLAG", "not solved"))
                conflicts.append((s["key"], why))
                continue
            miss = None
            for t, exp in zip(s["tests"], s["expected"]):
                rc, out, err = run_python(x["code"], stdin=t, timeout=10)
                if rc != 0 or norm(out) != exp:
                    miss = f"stdin {t!r}: reference {exp!r}, blind {norm(out) if rc == 0 else err.strip().splitlines()[-1:]!r}"
                    break
            if miss:
                conflicts.append((s["key"], miss))
                continue
            items.append(item(r, s))
    # the two banks repeat ~half their I/O problems, sometimes retitled ("... (I/O)", "... Check"): a problem is a repeat
    # when its title or its reference program (whitespace and quote style ignored) matches an earlier one; keep the first
    seen: dict[str, str] = {}
    unique = []
    for q in items:
        title = re.sub(r"\(i/o\)|[^a-z0-9]", "", q["stem_md"].split("**")[1].lower())
        code = re.sub(r"\s+", "", q["answer"]["reference_solution"]).replace('"', "'")
        hit = seen.get("t:" + title) or seen.get("c:" + code)
        if hit:
            conflicts.append((q["source"]["official_question_id"], f"cross-bank repeat of {hit}"))
        else:
            seen["t:" + title] = seen["c:" + code] = q["source"]["official_question_id"]
            unique.append(q)
    items = unique
    out = QUESTIONS / "python.jsonl"
    keep = [q for q in load_jsonl(out) if q.get("answer", {}).get("mode") != "io"]
    write_jsonl(out, keep + items)
    with (DIR / "conflicts.csv").open("w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["key", "reason"])
        w.writerows(conflicts)
    print(f"io items kept {len(items)}, left out {len(conflicts)} (see {DIR / 'conflicts.csv'}); python.jsonl now {len(keep) + len(items)}")


def item(r: dict, s: dict) -> dict:
    st = stem(r, s, s["expected"][0])
    arch = f"py-{r['bank']}-io"
    return {
        "id": make_id("python", st, arch), "subject": "python", "level": "foundation", "kind": "code_python", "parent_id": None, "order_in_parent": None,
        "stem_md": st,
        "answer": {"type": "code", "mode": "io", "reference_solution": r["code"],
                   "tests": [{"stdin": t, "expected": e} for t, e in zip(s["tests"], s["expected"])]},
        "answer_source": "third_party_key", "answer_verified": "independent_solve_match", "marks": None, "topic_ids": [TOPIC], "week": None, "methods": [],
        "difficulty": r["difficulty"], "confidence": None, "tagger_rationale": "bank marks it [PYQ]" if r["pyq"] else None, "hint_md": None,
        "explanation_md": r["note"] or None,
        "source": {"type": "third_party_bank", "file": FILES[r["bank"]], "page": r["page"], "publisher": "Unknown IITians", "term": None,
                   "official_question_id": f"{r['bank'].upper()} Q{r['q']}", "parent_seed_id": None},
        "license_status": "private_reference_only", "extraction": {"method": "text", "model": None, "cost_usd_est": None}, "status": "verified",
        "created_at": date.today().isoformat(), "syllabus_confidence": "inferred", "sub_topic": r["section"], "trap": None, "archetype": arch,
    }


if __name__ == "__main__":
    {"expect": expect, "finalize": finalize}[sys.argv[1]](*sys.argv[2:])
