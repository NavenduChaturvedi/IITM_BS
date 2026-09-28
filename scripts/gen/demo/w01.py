"""D2 harness demo: 5 questions, one per answer engine (sympy, numpy, sqlite, python run, sympy limit).
Not part of the dataset; used by tests/test_harness.py.
"""
from __future__ import annotations

import random

import numpy as np
import sympy as sp

from scripts.gen.lib import Meta, mat, mcq, msq, nat, pick
from scripts.verify.runners import run_python, run_sql


def M(arch, diff, topic, **kw):
    return Meta(subject="demo", week=1, topic_ids=[topic], sub_topic=topic, archetype=arch, difficulty=diff,
                hint="Name the method before computing.", explanation="Computed by code in the demo generator.", **kw)


def generate(rng: random.Random) -> list[dict]:
    out = []
    # 1. determinant (sympy)
    A = sp.Matrix(3, 3, lambda i, j: rng.randint(-3, 4))
    while A.det() == 0:
        A = sp.Matrix(3, 3, lambda i, j: rng.randint(-3, 4))
    d = A.det()
    out.append(mcq(M("demo-det", "easy", "determinant"), f"Find $\\det(A)$ for $A = {mat(A)}$.",
                   f"${d}$", pick(f"${d}$", [f"${-d}$", f"${d + 2}$", f"${2 * d}$", f"${d - 2}$", f"${d + 1}$"]), rng))
    # 2. rank (numpy)
    B = np.array([[1, 2, 3], [2, 4, 6], [rng.randint(1, 5), 0, 1]])
    r = int(np.linalg.matrix_rank(B))
    out.append(nat(M("demo-rank", "medium", "rank", trap="proportional rows"), f"What is the rank of ${mat(B.tolist())}$?", r))
    # 3. SQL result count (sqlite)
    rows = [(i, rng.choice(["CS", "DS", "EE"]), rng.randint(50, 100)) for i in range(1, 9)]
    schema = "CREATE TABLE s(id INT, dept TEXT, marks INT);" + "".join(f"INSERT INTO s VALUES({a},'{b}',{c});" for a, b, c in rows)
    cut = 70
    cnt = run_sql(schema, f"SELECT COUNT(DISTINCT dept) FROM s WHERE marks >= {cut}")[0][0]
    table = "\n".join(f"| {a} | {b} | {c} |" for a, b, c in rows)
    out.append(nat(M("demo-sql", "easy", "sql-count"),
                   f"Table `s`:\n\n| id | dept | marks |\n|---|---|---|\n{table}\n\nHow many rows does "
                   f"`SELECT DISTINCT dept FROM s WHERE marks >= {cut};` return?", cnt))
    # 4. python trace (run it)
    k = rng.randint(3, 6)
    code = f"t = 0\nfor i in range(1, {k + 1}):\n    if i % 2:\n        t += i * i\nprint(t)"
    rc, so, _ = run_python(code)
    assert rc == 0
    out.append(nat(M("demo-trace", "easy", "python-trace"), f"What does this print?\n\n```python\n{code}\n```", int(so.strip())))
    # 5. MSQ on limits (sympy)
    x = sp.symbols("x")
    cands = [(sp.sin(x) / x, 0), (sp.Abs(x) / x, 0), ((1 + x) ** (1 / x), 0), (x * sp.sin(1 / x), 0)]
    opts = []
    for f, a in cands:
        L, R = sp.limit(f, x, a, "+"), sp.limit(f, x, a, "-")
        opts.append((f"$\\lim_{{x\\to 0}} {sp.latex(f)}$ exists", bool(L == R and L.is_finite)))
    out.append(msq(M("demo-limits", "medium", "limits", trap="one-sided limits differ"), "Select all true statements.", opts, rng))
    return out
