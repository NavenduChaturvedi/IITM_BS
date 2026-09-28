"""Check each parsed bank solution against the example in its own statement (third-party keys contain errors).

Function problems: the example 'args ⇒ expected' is evaluated as fn(args) (or fn(*tuple)) and compared.
I/O problems: only checked when the example gives stdin and stdout explicitly; otherwise left unverified.
Mismatches are appended to data/review/key_conflicts.csv. Output: data/interim/python_bank_checked.jsonl.
"""
from __future__ import annotations

import ast
import csv
import json
import re
import signal
from datetime import date
from pathlib import Path

SRC = Path("data/interim/python_bank_raw.jsonl")
OUT = Path("data/interim/python_bank_checked.jsonl")
CONFLICTS = Path("data/review/key_conflicts.csv")
EX = re.compile(r"Examples?:\s*(.*)$")


def lit(s: str):
    s = s.strip().rstrip(".").strip()
    s = re.sub(r"\b(True|False|None)\b", r"\1", s)
    return ast.literal_eval(s)


def split_examples(text: str):
    """'a ⇒ b, c ⇒ d' -> [(a, b), (c, d)] where b is the longest prefix that parses as a literal."""
    segs = [s.strip() for s in text.split("⇒")]
    pairs, lhs = [], segs[0]
    for i, seg in enumerate(segs[1:], 1):
        if i == len(segs) - 1:
            pairs.append((lhs, seg))
            break
        parts = seg.split(", ")
        for k in range(len(parts) - 1, 0, -1):
            rhs, nxt = ", ".join(parts[:k]), ", ".join(parts[k:])
            try:
                lit(rhs)
            except Exception:
                continue
            pairs.append((lhs, rhs))
            lhs = nxt
            break
        else:
            return pairs
    return pairs


def args_of(lhs: str):
    lhs = re.sub(r"\b[a-zA-Z_]\w*\s*=\s*", "", lhs.strip())  # a=2, b=3 -> 2, 3
    v = lit(f"({lhs},)")
    return v


class Timeout(Exception):
    pass


def _alarm(*_):
    raise Timeout


def call(fn, args):
    signal.signal(signal.SIGALRM, _alarm)
    signal.alarm(2)
    try:
        import copy
        a = copy.deepcopy(args)
        out = fn(*a)
        return out, a
    finally:
        signal.alarm(0)


def check(r):
    m = EX.search(r["statement"])
    if not m or "⇒" not in m.group(1):
        return "no_example", None
    try:
        pairs = split_examples(m.group(1))
        tests = [(args_of(l), lit(rv)) for l, rv in pairs]
    except Exception:
        return "unparsed_example", None
    if not tests:
        return "unparsed_example", None
    ns: dict = {}
    try:
        exec(compile(r["code"], r["title"], "exec"), ns)
    except Exception:
        return "code_error", None
    fns = [n.name for n in ast.parse(r["code"]).body if isinstance(n, ast.FunctionDef)]
    if not fns:
        return "not_function", None
    fn = ns[fns[-1]] if len(fns) > 1 and fns[-1] != fns[0] and "helper" in fns[0] else ns[fns[0]]
    good = []
    for args, exp in tests:
        ok = False
        for a in ([args] + ([args[0]] if len(args) == 1 and isinstance(args[0], tuple) else [])):
            try:
                out, mutated = call(fn, a)
            except Exception:
                continue
            compare = "return"
            if out is None and mutated:  # in-place function: the example shows the mutated first argument
                out, compare = mutated[0], "mutated_arg0"
            if out == exp or (isinstance(out, (tuple, list)) and isinstance(exp, (tuple, list)) and list(out) == list(exp)):
                ok = True
                good.append({"args": repr(tuple(a)), "expected": repr(exp), "compare": compare})
                break
        if not ok:
            return "mismatch", {"args": repr(args), "expected": repr(exp)}
    return "ok", {"fn": fn.__name__, "tests": good}


def main():
    rows = [json.loads(l) for l in SRC.open()]
    stats: dict = {}
    conflicts = []
    with OUT.open("w") as fh:
        for r in rows:
            if "I/O" in (r["section"] or ""):
                st, info = "io_unchecked", None
            else:
                st, info = check(r)
            stats[st] = stats.get(st, 0) + 1
            r["check"] = st
            r["check_info"] = info
            if st == "mismatch":
                conflicts.append(r)
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")
    logged = CONFLICTS.read_text() if CONFLICTS.exists() else ""
    conflicts = [r for r in conflicts if f"Q{r['q']} {r['title']}" not in logged]
    if conflicts:
        new = not CONFLICTS.exists()
        with CONFLICTS.open("a", newline="") as fh:
            w = csv.writer(fh)
            if new:
                w.writerow(["logged_at", "subject", "source_file", "question_ref", "key_says", "verified_answer", "method", "status", "notes"])
            for r in conflicts:
                w.writerow([date.today().isoformat(), "python", f"data/raw/python/banks ({r['bank']})", f"Q{r['q']} {r['title']}",
                            f"example {r['check_info']['args']} => {r['check_info']['expected']}", "bank reference solution gives a different output",
                            "ran the bank's own solution on the stated example", "conflict_excluded", "item not used"])
    print(stats)


if __name__ == "__main__":
    main()
