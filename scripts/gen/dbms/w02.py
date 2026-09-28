"""DBMS Week 2: Relational model and basic SQL (official title).

Derived sub-topics: relational model and NULL | keys (super, candidate, primary, foreign) | SELECT-FROM-WHERE,
DISTINCT, ORDER BY, set operations | aggregates, GROUP BY, HAVING.
Every query answer is computed by running it on sqlite against the original sample databases (schemas.py).
"""
from __future__ import annotations

import itertools
import random
import sqlite3

from scripts.gen.lib import comprehension, mcq, msq, nat, pick, sql_task
from scripts.gen.dbms._util import meta, schema_line, sql, table_md
from scripts.gen.dbms.schemas import SCHEMAS

W = 2
NUMERIC = [("cafe", "staff", "salary", "role"), ("cafe", "orders", "amount", "payment_mode"), ("league", "player", "age", "role"),
           ("library", "book", "pages", "genre"), ("clinic", "doctor", "fee", "speciality"), ("clinic", "visit", "paid", "doctor_id")]


def q_md(query: str) -> str:
    return f"```sql\n{query}\n```"


def count_null(rng, diff):
    sid, t, col, _ = rng.choice(NUMERIC)
    star, c = sql(sid, f"SELECT COUNT(*), COUNT({col}) FROM {t}")[0]
    ask = rng.choice(["col", "diff"])
    query = f"SELECT COUNT({col}) FROM {t};" if ask == "col" else f"SELECT COUNT(*) - COUNT({col}) FROM {t};"
    val = c if ask == "col" else star - c
    m = meta(W, "sql-aggregates", "aggregates and NULL", "dw2-count-null", diff, methods=["null-three-valued-logic"], trap="COUNT(col) skips NULLs; COUNT(*) does not",
             hint="Which rows have a NULL in that column?", expl=f"`{t}` has {star} rows and {c} non-NULL `{col}` values, so the query returns {val}.")
    return nat(m, f"{table_md(sid, t)}\n\nWhat does this query return?\n\n{q_md(query)}", val)


def avg_null(rng, diff):
    sid, t, col, _ = rng.choice(NUMERIC)
    avg, s, c, n = sql(sid, f"SELECT AVG({col}), SUM({col}), COUNT({col}), COUNT(*) FROM {t}")[0]
    query = f"SELECT AVG({col}) FROM {t};"
    m = meta(W, "sql-aggregates", "aggregates and NULL", "dw2-avg-null", diff, methods=["null-three-valued-logic"], trap="AVG divides by the non-NULL count",
             hint="AVG ignores NULLs in both the sum and the count.", expl=f"Sum of non-NULL values {s} over {c} values (not {n}) = {avg:.2f}.")
    return nat(m, f"{table_md(sid, t)}\n\nWhat does this query return (two decimal places)?\n\n{q_md(query)}", round(avg, 4), tolerance=0.01)


def where_null(rng, diff):
    sid, t, col, _ = rng.choice(NUMERIC)
    vals = sorted({r[0] for r in sql(sid, f"SELECT {col} FROM {t} WHERE {col} IS NOT NULL")})
    v = rng.choice(vals)
    query = f"SELECT * FROM {t} WHERE {col} <> {v};"
    got = len(sql(sid, query))
    total = len(sql(sid, f"SELECT * FROM {t}"))
    eq = len(sql(sid, f"SELECT * FROM {t} WHERE {col} = {v}"))
    m = meta(W, "relational-model", "NULL in comparisons", "dw2-where-null", diff, methods=["null-three-valued-logic"], trap="rows with NULL satisfy neither = nor <>",
             hint="What is NULL <> v?", expl=f"{eq} row(s) equal {v}; rows with NULL give UNKNOWN and are dropped, so {got} rows remain (not {total - eq}).")
    return mcq(m, f"{table_md(sid, t)}\n\nHow many rows does this query return?\n\n{q_md(query)}", f"${got}$",
               pick(f"${got}$", [f"${total - eq}$", f"${total}$", f"${got + 1}$", f"${eq}$"]), rng)


def distinct_count(rng, diff):
    sid, t, _, g = rng.choice(NUMERIC)
    query = f"SELECT COUNT(DISTINCT {g}) FROM {t};"
    val = sql(sid, query)[0][0]
    allrows = sql(sid, f"SELECT COUNT({g}) FROM {t}")[0][0]
    m = meta(W, "sql-basic-select", "DISTINCT", "dw2-distinct", diff, hint="Count each different non-NULL value once.",
             expl=f"There are {allrows} non-NULL `{g}` values but only {val} different ones.")
    return nat(m, f"{table_md(sid, t)}\n\nWhat does this query return?\n\n{q_md(query)}", val)


def group_having(rng, diff):
    for _ in range(50):
        sid, t, col, g = rng.choice(NUMERIC)
        agg = rng.choice(["COUNT(*)", f"SUM({col})", f"AVG({col})", f"MAX({col})"])
        vals = sorted({r[0] for r in sql(sid, f"SELECT {agg} FROM {t} GROUP BY {g}") if r[0] is not None})
        if len(vals) >= 3:
            thr = vals[len(vals) // 2]
            op = rng.choice([">", ">="])
            query = f"SELECT {g}, {agg} FROM {t} GROUP BY {g} HAVING {agg} {op} {thr if not isinstance(thr, float) else round(thr, 1)};"
            rows = sql(sid, query)
            groups = len(sql(sid, f"SELECT {g} FROM {t} GROUP BY {g}"))
            if rows:
                break
    m = meta(W, "sql-aggregates", "GROUP BY and HAVING", "dw2-group-having", diff, trap="a NULL group key forms its own group" if sql(sid, f"SELECT COUNT(*) FROM {t} WHERE {g} IS NULL")[0][0] else None,
             hint="Form the groups first (NULL keys form one group), compute the aggregate per group, then filter with HAVING.",
             expl=f"There are {groups} groups; {len(rows)} satisfy the HAVING condition: " + ", ".join(f"{r[0]} ({r[1] if not isinstance(r[1], float) else round(r[1], 2)})" for r in rows) + ".")
    return nat(m, f"{table_md(sid, t)}\n\nHow many rows does this query return?\n\n{q_md(query)}", len(rows))


def order_limit(rng, diff):
    sid, t, col, _ = rng.choice(NUMERIC)
    desc = rng.choice([True, False])
    off = rng.choice([0, 1, 2])
    query = f"SELECT {col} FROM {t} WHERE {col} IS NOT NULL ORDER BY {col} {'DESC' if desc else 'ASC'} LIMIT 1" + (f" OFFSET {off}" if off else "") + ";"
    val = sql(sid, query)[0][0]
    vals = [r[0] for r in sql(sid, f"SELECT {col} FROM {t} WHERE {col} IS NOT NULL ORDER BY {col}")]
    m = meta(W, "sql-basic-select", "ORDER BY and LIMIT", "dw2-order-limit", diff, trap="OFFSET skips rows before LIMIT counts" if off else None,
             hint="Sort, skip OFFSET rows, then take LIMIT rows.", expl=f"Sorted {'descending' if desc else 'ascending'}: {', '.join(map(str, vals[::-1] if desc else vals))}; skipping {off} gives {val}.")
    others = [str(v) for v in dict.fromkeys(vals) if v != val]
    return mcq(m, f"{table_md(sid, t)}\n\nWhat does this query return?\n\n{q_md(query)}", f"${val}$", [f"${o}$" for o in rng.sample(others, min(3, len(others)))] +
               ([] if len(others) >= 3 else ["No rows"]), rng)


def union_all(rng, diff):
    sid, a, b = rng.choice([("cafe", "SELECT outlet_id FROM staff", "SELECT outlet_id FROM orders"),
                            ("league", "SELECT home_team FROM match", "SELECT away_team FROM match"),
                            ("library", "SELECT member_id FROM loan WHERE return_date IS NULL", "SELECT member_id FROM member WHERE plan = 'gold'")])
    kind = rng.choice(["UNION", "UNION ALL"])
    query = f"{a}\n{kind}\n{b};"
    val = len(sql(sid, query))
    other = len(sql(sid, f"{a} {'UNION ALL' if kind == 'UNION' else 'UNION'} {b}"))
    m = meta(W, "sql-basic-select", "set operations", "dw2-union", diff, trap="UNION removes duplicates; UNION ALL keeps them",
             hint="Does this set operation remove duplicates (NULL counts as one value)?", expl=f"`{kind}` returns {val} rows (the other variant would return {other}).")
    return nat(m, f"{schema_line(sid)}\n\n{table_md(sid, a.split('FROM ')[1].split()[0])}\n\n{table_md(sid, b.split('FROM ')[1].split()[0]) if b.split('FROM ')[1].split()[0] != a.split('FROM ')[1].split()[0] else ''}\n\nHow many rows does this return?\n\n{q_md(query)}", val)


def fk_violation(rng, diff):
    sid, stmts, bad_idx = rng.choice([
        ("cafe", ["INSERT INTO staff VALUES (20,'Jaya',2,'barista',23000,4)", "INSERT INTO staff VALUES (21,'Kiran',7,'barista',23000,4)",
                  "INSERT INTO orders VALUES (120,3,'2026-02-01',150,'upi')", "INSERT INTO outlet VALUES (5,'Surat',2026)"], 1),
        ("library", ["INSERT INTO loan VALUES (20,2,9,'2026-03-01',NULL)", "INSERT INTO loan VALUES (21,4,1,'2026-03-01',NULL)",
                     "INSERT INTO book VALUES (7,'Quiet Maps','travel',150)", "INSERT INTO member VALUES (6,'Pavan',2026,'basic')"], 0),
        ("clinic", ["INSERT INTO visit VALUES (20,2,5,'2026-05-01',600)", "INSERT INTO visit VALUES (21,4,9,'2026-05-02',NULL)",
                    "INSERT INTO doctor VALUES (5,'Dr Paul','neurology',1000)", "INSERT INTO patient VALUES (6,'Farah','Trichy',1999)"], 1),
    ])
    fails = []
    for s in stmts:  # check each insert against the enforced foreign keys
        con = sqlite3.connect(":memory:")
        con.executescript("PRAGMA foreign_keys=ON;" + SCHEMAS[sid])
        try:
            con.execute(s)
            con.commit()
            fails.append(False)
        except sqlite3.IntegrityError:
            fails.append(True)
        con.close()
    assert fails.count(True) == 1 and fails[bad_idx]
    m = meta(W, "keys", "foreign keys", "dw2-fk-violation", diff, hint="A foreign key value must exist in the referenced table (or be NULL).",
             expl=f"`{stmts[bad_idx]}` refers to a key that does not exist in the referenced table (checked with foreign keys enforced in sqlite); the others succeed.")
    shown = {"cafe": [("outlet", "*"), ("staff", "staff_id, name, outlet_id")], "library": [("member", "member_id, name"), ("book", "book_id, title")],
             "clinic": [("doctor", "doctor_id, name"), ("patient", "patient_id, name")]}[sid]
    ctx = "\n\n".join(table_md(sid, t, c) for t, c in shown)
    return mcq(m, f"{schema_line(sid)} Foreign keys are enforced. Current contents of the referenced tables (key columns):\n\n{ctx}\n\nWhich insert is **rejected**?", f"`{stmts[bad_idx]}`", [f"`{s}`" for i, s in enumerate(stmts) if i != bad_idx], rng)


def superkeys(rng, diff):
    n = rng.choice([4, 5])
    attrs = "ABCDE"[:n]
    kind = rng.choice(["one", "two"])
    keys = [frozenset("AB")] if kind == "one" else [frozenset("A"), frozenset("B")]
    count = sum(1 for k in range(1, n + 1) for s in itertools.combinations(attrs, k) if any(key <= frozenset(s) for key in keys))
    desc = "exactly one candidate key, $AB$" if kind == "one" else "exactly two candidate keys, $A$ and $B$"
    m = meta(W, "keys", "superkeys and candidate keys", "dw2-superkeys", diff, trap="counting only the candidate keys" if kind == "one" else "double-counting sets that contain both A and B",
             hint="A superkey is any superset of a candidate key.",
             expl=f"Superkeys = sets containing {'AB' if kind == 'one' else 'A or B'}: counted by enumeration, {count}.")
    return nat(m, f"Relation $R({', '.join(attrs)})$ has {desc}. How many superkeys does $R$ have?", count)


_NK: list = []


def not_key_msq(rng, diff):
    sid, t, cands = rng.choice([c for c in [("league", "score", ["match_id", "player_id", "match_id, player_id", "runs", "match_id, runs"]),
                                ("cafe", "staff", ["name", "outlet_id", "role", "outlet_id, role", "staff_id"]),
                                ("clinic", "visit", ["doctor_id", "patient_id", "doctor_id, patient_id", "visit_date", "visit_id"])] if c[1] not in _NK])
    _NK.append(t)
    chosen = rng.sample(cands, 4)
    opts = []
    for c in chosen:
        dup = sql(sid, f"SELECT COUNT(*) FROM (SELECT {c} FROM {t} GROUP BY {c} HAVING COUNT(*) > 1)")[0][0] > 0
        opts.append(("`{" + c + "}`", dup))
    if not any(ok for _, ok in opts) or all(ok for _, ok in opts):
        return not_key_msq(rng, diff)
    m = meta(W, "keys", "keys from an instance", "dw2-not-key", diff, trap="an instance can rule a key out but never prove one",
             hint="If two rows agree on the attributes, that set cannot be a key.",
             expl="Ruled out (duplicate values in this instance): " + ", ".join(t2 for t2, d in opts if d) + ".")
    return msq(m, f"{table_md(sid, t)}\n\nBased on this instance alone, which attribute sets are **ruled out** as candidate keys?", opts, rng)


SQL_TASKS = [
    ("cafe", "List the names of baristas whose salary is more than 24000.", "SELECT name FROM staff WHERE role = 'barista' AND salary > 24000"),
    ("cafe", "For each payment mode, show the payment mode and the total order amount.", "SELECT payment_mode, SUM(amount) FROM orders GROUP BY payment_mode"),
    ("cafe", "Show the outlet_id of every outlet that has more than one order.", "SELECT outlet_id FROM orders GROUP BY outlet_id HAVING COUNT(*) > 1"),
    ("league", "List the names of players older than 25, oldest first.", "SELECT name FROM player WHERE age > 25 ORDER BY age DESC"),
    ("league", "For each player_id, show the total runs scored across all matches.", "SELECT player_id, SUM(runs) FROM score GROUP BY player_id"),
    ("library", "List the titles of fiction books.", "SELECT title FROM book WHERE genre = 'fiction'"),
    ("library", "Show the loan_id of every loan that has not been returned yet.", "SELECT loan_id FROM loan WHERE return_date IS NULL"),
    ("clinic", "Show each speciality and the number of doctors in it.", "SELECT speciality, COUNT(*) FROM doctor GROUP BY speciality"),
    ("clinic", "List the names of patients born after 1989 who live in Chennai.", "SELECT name FROM patient WHERE birth_year > 1989 AND city = 'Chennai'"),
]


def write_sql(rng, diff, i):
    sid, task, ref = SQL_TASKS[i]
    m = meta(W, "sql-basic-select" if "GROUP" not in ref else "sql-aggregates", "writing basic SQL", "dw2-write-sql", diff,
             trap="use IS NULL, not = NULL" if "IS NULL" in ref else None,
             hint="Decide the table, the filter, and whether you need GROUP BY.", expl=f"One correct query: `{ref}` (graded by comparing result sets on the sample data).")
    return sql_task(m, f"{schema_line(sid)}\n\nWrite an SQL query: {task}", sid, ref, order_matters="ORDER BY" in ref)


def comp_group(rng):
    sid = "cafe"
    shared = table_md(sid, "orders")
    best = sql(sid, "SELECT payment_mode, SUM(amount) s FROM orders GROUP BY payment_mode ORDER BY s DESC LIMIT 1")[0]
    thr = rng.choice([150, 200, 250])
    n_gt = len(sql(sid, f"SELECT * FROM orders WHERE amount > {thr}"))
    pm = meta(W, "sql-aggregates", "aggregates on one table", "dw2-comp-orders", "medium", hint="Work from the table; watch the NULL amount.", expl="All answers are computed on this table.")
    c1 = nat(meta(W, "sql-aggregates", "GROUP BY", "dw2-comp-orders-a", "medium", hint="Group by payment_mode and sum.", expl=f"`{best[0]}` has the largest total, {best[1]}."),
             "What is the largest value of `SUM(amount)` over the groups of `SELECT payment_mode, SUM(amount) FROM orders GROUP BY payment_mode`?", best[1])
    c2 = nat(meta(W, "relational-model", "NULL in comparisons", "dw2-comp-orders-b", "easy", methods=["null-three-valued-logic"], trap="the NULL amount is not counted",
                  hint="NULL > x is UNKNOWN.", expl=f"{n_gt} rows have amount > {thr}; the NULL row is excluded."),
             f"How many rows does `SELECT * FROM orders WHERE amount > {thr}` return?", n_gt)
    good = "`SELECT outlet_id, SUM(amount) FROM orders GROUP BY outlet_id`"
    wrong = ["`SELECT outlet_id, SUM(amount) FROM orders`", "`SELECT outlet_id, amount FROM orders GROUP BY amount`", "`SELECT SUM(outlet_id), amount FROM orders GROUP BY outlet_id`"]
    c3 = mcq(meta(W, "sql-aggregates", "GROUP BY", "dw2-comp-orders-c", "medium", source="independent_solve_match",
                  hint="Group by the column you want one row per value of.", expl=f"{good} gives one row per outlet with its total."),
             "Which query gives the total order amount for each outlet?", good, wrong, rng)
    return comprehension(pm, shared, [c1, c2, c3])


def generate(rng: random.Random) -> list[dict]:
    _NK.clear()
    tasks = rng.sample(range(len(SQL_TASKS)), 4)
    items = [
        count_null(rng, "easy"), count_null(rng, "medium"), avg_null(rng, "medium"), where_null(rng, "hard"), where_null(rng, "medium"),
        distinct_count(rng, "easy"), group_having(rng, "medium"), group_having(rng, "hard"), order_limit(rng, "easy"), union_all(rng, "medium"),
        fk_violation(rng, "medium"), superkeys(rng, "medium"), superkeys(rng, "hard"), not_key_msq(rng, "medium"), not_key_msq(rng, "easy"),
        write_sql(rng, "easy", tasks[0]), write_sql(rng, "medium", tasks[1]), write_sql(rng, "medium", tasks[2]), write_sql(rng, "easy", tasks[3]),
    ]
    items += comp_group(rng)
    return items
