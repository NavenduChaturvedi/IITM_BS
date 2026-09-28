"""DBMS Week 3: Intermediate and advanced SQL (official title).

Derived sub-topics: inner / natural / outer joins | nested subqueries (IN, NOT IN, EXISTS, SOME/ALL, scalar) |
views and integrity constraints | functions and triggers.
Query answers are computed on sqlite against the sample databases. SQLite has no `> ALL` / `> SOME`, so those
items are evaluated in Python with SQL three-valued logic (the rule is spelled out in `_cmp_all` / `_cmp_some`).
"""
from __future__ import annotations

import random
import sqlite3

from scripts.gen.lib import comprehension, mcq, mcq_fixed, msq, nat, pick, sql_task
from scripts.gen.dbms._util import PQ_OPTIONS, meta, schema_line, sql, table_md, truth_label
from scripts.gen.dbms.schemas import SCHEMAS
from scripts.gen.dbms.w02 import q_md

W = 3
KNOW = "independent_solve_match"
_USED: list = []


def draw(rng, seq):
    c = rng.choice([x for x in seq if x not in _USED] or list(seq))
    _USED.append(c)
    return c


def tables_md(sid, *tables):
    return "\n\n".join(table_md(sid, t) for t in tables)


# ---------------------------------------------------------------- joins
JOINS = [  # (schema, tables shown, inner-join query, left-join query, what the left join keeps)
    ("cafe", ("outlet", "staff"), "SELECT o.city, s.name FROM outlet o JOIN staff s ON o.outlet_id = s.outlet_id",
     "SELECT o.city, s.name FROM outlet o LEFT JOIN staff s ON o.outlet_id = s.outlet_id", "outlets"),
    ("league", ("team", "player"), "SELECT t.name, p.name FROM team t JOIN player p ON t.team_id = p.team_id",
     "SELECT t.name, p.name FROM team t LEFT JOIN player p ON t.team_id = p.team_id", "teams"),
    ("library", ("member", "loan"), "SELECT m.name, l.book_id FROM member m JOIN loan l ON m.member_id = l.member_id",
     "SELECT m.name, l.book_id FROM member m LEFT JOIN loan l ON m.member_id = l.member_id", "members"),
    ("clinic", ("patient", "visit"), "SELECT p.name, v.visit_date FROM patient p JOIN visit v ON p.patient_id = v.patient_id",
     "SELECT p.name, v.visit_date FROM patient p LEFT JOIN visit v ON p.patient_id = v.patient_id", "patients"),
]


def join_count(rng, diff):
    sid, tabs, inner, left, _ = draw(rng, JOINS)
    n = len(sql(sid, inner))
    a, b = (len(sql(sid, f"SELECT * FROM {t}")) for t in tabs)
    m = meta(W, "sql-joins", "inner join", "dw3-join-count", diff, trap="a NULL foreign key never matches" if sql(sid, f"SELECT COUNT(*) FROM {tabs[1]} WHERE {tabs[0]}_id IS NULL")[0][0] else None,
             hint="Each output row is one matching pair; rows without a partner disappear.",
             expl=f"Counting matching pairs gives {n} rows ({a} × {b} = {a * b} would be the cross product).")
    return nat(m, f"{tables_md(sid, *tabs)}\n\nHow many rows does this query return?\n\n{q_md(inner + ';')}", n)


def left_join(rng, diff):
    sid, tabs, inner, left, keep = draw(rng, JOINS)
    n_left = len(sql(sid, left))
    n_inner = len(sql(sid, inner))
    ask = rng.choice(["rows", "nulls"])
    if ask == "rows":
        stem, val = "How many rows does this query return?", n_left
        expl = f"The inner join gives {n_inner} rows; {keep} with no match add one NULL-padded row each: {n_left}."
    else:
        val = n_left - n_inner
        stem = "In how many rows of the result is the second column NULL?"
        expl = f"Only {keep} with no matching row are padded with NULL: {n_left} - {n_inner} = {val}."
    m = meta(W, "sql-joins", "outer join", f"dw3-left-join", diff, trap="unmatched left rows are kept, padded with NULL",
             hint="LEFT JOIN = inner join + every unmatched left row once, with NULLs on the right.", expl=expl)
    return nat(m, f"{tables_md(sid, *tabs)}\n\n{stem}\n\n{q_md(left + ';')}", val)


def self_join(rng, diff):
    sid, q, what = rng.choice([
        ("cafe", "SELECT e.name, m.name FROM staff e JOIN staff m ON e.manager_id = m.staff_id WHERE e.salary > 24000", "employee-manager pairs"),
        ("cafe", "SELECT a.name, b.name FROM staff a JOIN staff b ON a.outlet_id = b.outlet_id AND a.staff_id < b.staff_id", "pairs of colleagues"),
    ])
    n = len(sql(sid, q))
    m = meta(W, "sql-joins", "self join", "dw3-self-join", diff, trap="NULL salary / NULL outlet rows never qualify",
             hint="Treat the two aliases as two copies of the table.", expl=f"Listing the {what} gives {n} rows.")
    return nat(m, f"{table_md(sid, 'staff')}\n\nHow many rows does this query return?\n\n{q_md(q + ';')}", n)


# ---------------------------------------------------------------- subqueries
NOT_IN = [  # (schema, outer table, key, inner column/table, label column)
    ("cafe", "outlet", "outlet_id", "outlet_id", "staff", "city"),
    ("league", "team", "team_id", "team_id", "player", "name"),
    ("league", "team", "team_id", "winner", "match", "name"),
]


def not_in_null(rng, diff):
    sid, t, key, col, sub, label = draw(rng, NOT_IN)
    guard = rng.choice([True, False])
    inner = f"SELECT {col} FROM {sub}" + (f" WHERE {col} IS NOT NULL" if guard else "")
    query = f"SELECT {label} FROM {t}\nWHERE {key} NOT IN ({inner});"
    got = len(sql(sid, query))
    naive = len(sql(sid, f"SELECT {label} FROM {t} WHERE {key} NOT IN (SELECT {col} FROM {sub} WHERE {col} IS NOT NULL)"))
    m = meta(W, "sql-subqueries", "NOT IN and NULL", "dw3-not-in-null", diff, methods=["null-three-valued-logic"],
             trap=None if guard else "NOT IN with a NULL in the subquery returns no rows",
             hint="x NOT IN (a, b, NULL) means x <> a AND x <> b AND x <> NULL.",
             expl=(f"The subquery contains a NULL, so every NOT IN test is FALSE or UNKNOWN: 0 rows (without the NULL it would be {naive})."
                   if not guard else f"The NULLs are filtered out, so NOT IN behaves as expected: {got} row(s)."))
    return mcq(m, f"{tables_md(sid, t, sub)}\n\nHow many rows does this query return?\n\n{q_md(query)}", f"${got}$",
               pick(f"${got}$", [f"${naive}$", "$0$", f"${naive + 1}$", f"${len(sql(sid, f'SELECT * FROM {t}'))}$", "$1$"]), rng)


EXISTS = [
    ("cafe", ("outlet", "orders"), "SELECT city FROM outlet o WHERE {neg}EXISTS (SELECT * FROM orders r WHERE r.outlet_id = o.outlet_id AND r.amount > {v})",
     "SELECT amount FROM orders WHERE amount IS NOT NULL"),
    ("library", ("book", "loan"), "SELECT title FROM book b WHERE {neg}EXISTS (SELECT * FROM loan l WHERE l.book_id = b.book_id AND l.member_id = {v})",
     "SELECT DISTINCT member_id FROM loan"),
    ("clinic", ("doctor", "visit"), "SELECT name FROM doctor d WHERE {neg}EXISTS (SELECT * FROM visit v WHERE v.doctor_id = d.doctor_id AND v.paid >= {v})",
     "SELECT paid FROM visit WHERE paid IS NOT NULL"),
]


def exists_q(rng, diff):
    sid, tabs, tmpl, vals = draw(rng, EXISTS)
    v = rng.choice(sorted({r[0] for r in sql(sid, vals)}))
    neg = rng.choice(["", "NOT "])
    query = tmpl.format(neg=neg, v=v)
    n = len(sql(sid, query))
    total = len(sql(sid, f"SELECT * FROM {tabs[0]}"))
    m = meta(W, "sql-subqueries", "correlated EXISTS", "dw3-exists", diff, trap="NOT EXISTS also keeps rows with no related rows at all" if neg else None,
             hint="Evaluate the inner query once for each outer row.", expl=f"{n} of the {total} rows of `{tabs[0]}` pass the {neg}EXISTS test.")
    return nat(m, f"{tables_md(sid, *tabs)}\n\nHow many rows does this query return?\n\n{q_md(query.replace(' WHERE ', chr(10) + 'WHERE ', 1) + ';')}", n)


def _cmp_all(x, ys, op):
    """x op ALL (ys) under SQL 3-valued logic: TRUE if the set is empty; FALSE if some comparison is FALSE; else UNKNOWN if a NULL is present."""
    if x is None:
        return None if ys else True
    res = [None if y is None else OPS[op](x, y) for y in ys]
    if any(r is False for r in res):
        return False
    return None if any(r is None for r in res) else True


def _cmp_some(x, ys, op):
    """x op SOME (ys): TRUE if some comparison is TRUE; FALSE if the set is empty or all comparisons are FALSE; else UNKNOWN."""
    res = [None if (x is None or y is None) else OPS[op](x, y) for y in ys]
    if any(r is True for r in res):
        return True
    return None if any(r is None for r in res) else False


OPS = {">": lambda a, b: a > b, ">=": lambda a, b: a >= b, "<": lambda a, b: a < b}
ALL_CASES = [  # (schema, table, value column, label, inner filter, shown tables)
    ("cafe", "staff", "salary", "name", "role = 'barista'"),
    ("cafe", "staff", "salary", "name", "outlet_id = 1"),
    ("clinic", "doctor", "fee", "name", "speciality = 'cardiology'"),
    ("league", "player", "age", "name", "role = 'batter'"),
]


def some_all(rng, diff):
    sid, t, col, label, filt = draw(rng, ALL_CASES)
    quant = rng.choice(["ALL", "SOME"])
    op = rng.choice([">", ">="])
    rows = sql(sid, f"SELECT {label}, {col} FROM {t}")
    ys = [r[0] for r in sql(sid, f"SELECT {col} FROM {t} WHERE {filt}")]
    f = _cmp_all if quant == "ALL" else _cmp_some
    keep = [r[0] for r in rows if f(r[1], ys, op) is True]
    has_null = any(y is None for y in ys)
    query = f"SELECT {label} FROM {t}\nWHERE {col} {op} {quant} (SELECT {col} FROM {t} WHERE {filt});"
    m = meta(W, "sql-subqueries", "SOME and ALL", f"dw3-{quant.lower()}", diff, methods=["null-three-valued-logic"],
             trap="a NULL in the subquery makes > ALL unknown for every row" if (quant == "ALL" and has_null) else None,
             hint=f"x {op} {quant} S is true when x {op} {'every' if quant == 'ALL' else 'at least one'} value of S; comparisons with NULL are UNKNOWN.",
             expl=f"Subquery values: {', '.join('NULL' if y is None else str(y) for y in ys)}. Rows where the test is TRUE: {', '.join(keep) or 'none'} ({len(keep)}).")
    return nat(m, f"{table_md(sid, t)}\n\nHow many rows does this query return?\n\n{q_md(query)}", len(keep))


def scalar_sub(rng, diff):
    sid, t, col, label, grp = rng.choice([("cafe", "staff", "salary", "name", "role"), ("league", "player", "age", "name", "role"),
                                         ("library", "book", "pages", "title", "genre")])
    corr = rng.choice([False, True])
    if corr:
        query = f"SELECT {label} FROM {t} x\nWHERE {col} > (SELECT AVG({col}) FROM {t} y WHERE y.{grp} = x.{grp});"
        how = f"compare each row with the average of its own `{grp}` group"
    else:
        query = f"SELECT {label} FROM {t}\nWHERE {col} > (SELECT AVG({col}) FROM {t});"
        how = "compare each row with the overall average (NULLs ignored by AVG)"
    n = len(sql(sid, query))
    m = meta(W, "sql-subqueries", "scalar and correlated subqueries", "dw3-scalar-sub" + ("-corr" if corr else ""), diff,
             trap="AVG ignores NULLs; a NULL value never passes >" if sql(sid, f"SELECT COUNT(*) FROM {t} WHERE {col} IS NULL")[0][0] else None,
             hint="Compute the subquery value first (per outer row if it is correlated).", expl=f"We {how}: {n} rows pass.")
    return nat(m, f"{table_md(sid, t)}\n\nHow many rows does this query return?\n\n{q_md(query)}", n)


# ---------------------------------------------------------------- which query / constraints / theory
WHICH = [  # (schema, requirement, correct, [wrong...]); wrong ones differ from correct on the sample data (checked)
    ("cafe", "the city of every outlet that has **no** staff member",
     "SELECT city FROM outlet o WHERE NOT EXISTS (SELECT * FROM staff s WHERE s.outlet_id = o.outlet_id)",
     ["SELECT city FROM outlet WHERE outlet_id NOT IN (SELECT outlet_id FROM staff)",
      "SELECT o.city FROM outlet o JOIN staff s ON o.outlet_id = s.outlet_id WHERE s.staff_id IS NULL",
      "SELECT o.city FROM outlet o LEFT JOIN staff s ON o.outlet_id = s.outlet_id WHERE s.outlet_id IS NOT NULL"]),
    ("league", "the name of every team with at least one player",
     "SELECT name FROM team WHERE team_id IN (SELECT team_id FROM player)",
     ["SELECT t.name FROM team t LEFT JOIN player p ON t.team_id = p.team_id",
      "SELECT name FROM team WHERE team_id NOT IN (SELECT team_id FROM player)",
      "SELECT t.name FROM team t JOIN player p ON t.team_id = p.player_id"]),
    ("library", "each member's name with the number of loans they have taken, including members with no loans (count 0)",
     "SELECT m.name, COUNT(l.loan_id) FROM member m LEFT JOIN loan l ON m.member_id = l.member_id GROUP BY m.member_id, m.name",
     ["SELECT m.name, COUNT(*) FROM member m LEFT JOIN loan l ON m.member_id = l.member_id GROUP BY m.member_id, m.name",
      "SELECT m.name, COUNT(l.loan_id) FROM member m JOIN loan l ON m.member_id = l.member_id GROUP BY m.member_id, m.name",
      "SELECT m.name, COUNT(l.loan_id) FROM member m LEFT JOIN loan l ON m.member_id = l.member_id"]),
    ("clinic", "the name of every doctor whose fee is higher than every cardiologist's fee",
     "SELECT name FROM doctor WHERE fee > (SELECT MAX(fee) FROM doctor WHERE speciality = 'cardiology')",
     ["SELECT name FROM doctor WHERE fee > (SELECT MIN(fee) FROM doctor WHERE speciality = 'cardiology')",
      "SELECT name FROM doctor WHERE fee >= (SELECT MAX(fee) FROM doctor WHERE speciality = 'cardiology')",
      "SELECT name FROM doctor WHERE speciality <> 'cardiology'"]),
]


def which_query(rng, diff):
    sid, req, good, wrong = draw(rng, WHICH)
    ref = sorted(map(repr, sql(sid, good)))
    for w in wrong:  # each distractor must visibly fail on the sample data
        assert sorted(map(repr, sql(sid, w))) != ref, w
    m = meta(W, "sql-subqueries", "choosing the correct query", "dw3-which-query", diff, source=KNOW,
             trap="NOT IN / COUNT(*) / inner join silently change the answer when NULLs or unmatched rows exist",
             hint="Test each query on the unmatched rows and the NULLs.", expl=f"Correct: `{good}`. Each other option returns a different result on this data.")
    return mcq(m, f"{schema_line(sid)}\n\nWhich query returns {req}?", f"`{good}`", [f"`{w}`" for w in wrong], rng)


CHECKS = [
    ("cafe", "ALTER TABLE staff ADD COLUMN bonus INTEGER CHECK (bonus >= 0)",
     ["INSERT INTO staff (staff_id, name, bonus) VALUES (30, 'Leela', 500)", "INSERT INTO staff (staff_id, name, bonus) VALUES (31, 'Manu', NULL)",
      "INSERT INTO staff (staff_id, name, bonus) VALUES (32, 'Nila', -100)", "INSERT INTO staff (staff_id, name, bonus) VALUES (1, 'Omar', 50)",
      "INSERT INTO staff (staff_id, name, bonus) VALUES (33, NULL, 50)"]),
]


def check_msq(rng, diff):
    sid, alter, stmts = CHECKS[0]
    chosen = rng.sample(stmts, 4)
    ok = []
    for s in chosen:  # run each insert on a fresh copy with the constraint in place
        con = sqlite3.connect(":memory:")
        con.executescript(SCHEMAS[sid] + alter + ";")
        try:
            con.execute(s)
            ok.append(True)
        except sqlite3.IntegrityError:
            ok.append(False)
        con.close()
    if all(ok) or not any(ok):
        return check_msq(rng, diff)
    m = meta(W, "sql-views-constraints", "integrity constraints", "dw3-check-msq", diff, trap="a CHECK on a NULL value is not violated",
             hint="PRIMARY KEY: unique and not NULL. NOT NULL columns reject NULL. CHECK fails only if the condition is FALSE (UNKNOWN passes).",
             expl="Succeed: " + "; ".join(f"`{s}`" for s, g in zip(chosen, ok) if g) + ". Rejected: " + "; ".join(f"`{s}`" for s, g in zip(chosen, ok) if not g) + ".")
    return msq(m, f"{schema_line(sid)} (`staff_id` is the primary key and `staff` currently holds staff_id 1 to 9; `name` is NOT NULL.)\n\nAfter\n\n{q_md(alter + ';')}\n\nwhich inserts **succeed**?",
               [(f"`{s}`", g) for s, g in zip(chosen, ok)], rng)


THEORY = [
    ("A view defined by a SELECT query stores a separate copy of the rows it returns.", False, "An ordinary view stores only its definition; a materialized view stores rows."),
    ("An update through a view is allowed in SQL only under restrictions (for example, a single base table and no aggregates).", True, "Updatable views are restricted."),
    ("A trigger is executed automatically when a specified event (such as an insert) occurs on a table.", True, "That is the event-condition-action model."),
    ("A foreign key column may contain NULL.", True, "A NULL foreign key is allowed unless the column is also NOT NULL."),
    ("ON DELETE CASCADE deletes the referencing rows when the referenced row is deleted.", True, "That is what cascade means."),
    ("A NATURAL JOIN joins on every pair of columns with the same name in both tables.", True, "That is its definition, which is why it is risky."),
    ("A LEFT OUTER JOIN can return fewer rows than the inner join on the same condition.", False, "It returns the inner join plus unmatched left rows, never fewer."),
    ("An assertion in SQL is a constraint that can involve more than one table.", True, "CREATE ASSERTION states a condition the whole database must satisfy."),
    ("A UNIQUE constraint allows at most one NULL in that column in standard SQL.", False, "NULLs are not equal to each other, so several NULLs are allowed."),
    ("`WITH` (a common table expression) defines a temporary relation usable only in that query.", True, "Its scope is the query in which it appears."),
]


def theory_pq(rng, diff):
    free = [s for s in THEORY if s not in _USED]
    combos = [(a, b) for a in (True, False) for b in (True, False)
              if sum(s[1] == a for s in free) >= 1 and sum(s[1] == b for s in free) >= (2 if a == b else 1)]
    want = rng.choice(combos)
    p = rng.choice([s for s in free if s[1] == want[0]])
    q = rng.choice([s for s in free if s[1] == want[1] and s is not p])
    _USED.extend([p, q])
    m = meta(W, "sql-views-constraints", "views, constraints and triggers", "dw3-theory-pq", diff, source=KNOW, hint="One counterexample makes a statement false.",
             expl=f"P is {'true' if p[1] else 'false'}: {p[2]} Q is {'true' if q[1] else 'false'}: {q[2]}")
    return mcq_fixed(m, f"- P: {p[0]}\n- Q: {q[0]}\n\nWhich option is correct?", PQ_OPTIONS, truth_label(p[1], q[1]))


SQL_TASKS = [
    ("cafe", "List each staff member's name together with the city of their outlet (staff without an outlet are not listed).",
     "SELECT s.name, o.city FROM staff s JOIN outlet o ON s.outlet_id = o.outlet_id"),
    ("cafe", "List the city of every outlet that has no orders.", "SELECT city FROM outlet WHERE outlet_id NOT IN (SELECT outlet_id FROM orders WHERE outlet_id IS NOT NULL)"),
    ("league", "For each team name, show the total runs scored by its players (only teams whose players have scored).",
     "SELECT t.name, SUM(s.runs) FROM team t JOIN player p ON p.team_id = t.team_id JOIN score s ON s.player_id = p.player_id GROUP BY t.team_id, t.name"),
    ("library", "List the titles of books that have never been loaned.", "SELECT title FROM book WHERE book_id NOT IN (SELECT book_id FROM loan)"),
    ("clinic", "List the names of patients who have visited a cardiologist.",
     "SELECT DISTINCT p.name FROM patient p JOIN visit v ON v.patient_id = p.patient_id JOIN doctor d ON d.doctor_id = v.doctor_id WHERE d.speciality = 'cardiology'"),
    ("clinic", "List each doctor's name and the number of visits they had, including doctors with no visits (count 0).",
     "SELECT d.name, COUNT(v.visit_id) FROM doctor d LEFT JOIN visit v ON v.doctor_id = d.doctor_id GROUP BY d.doctor_id, d.name"),
]


def write_sql(rng, diff, i):
    sid, task, ref = SQL_TASKS[i]
    m = meta(W, "sql-joins" if "JOIN" in ref else "sql-subqueries", "writing SQL with joins and subqueries", "dw3-write-sql", diff,
             trap="COUNT(*) counts the NULL-padded row; count a column from the right table" if "LEFT JOIN" in ref else None,
             hint="Decide which tables are needed and whether unmatched rows must be kept.",
             expl=f"One correct query: `{ref}` (graded by comparing result sets on the sample data).")
    return sql_task(m, f"{schema_line(sid)}\n\nWrite an SQL query: {task}", sid, ref)


def comp_group(rng):
    sid = "league"
    shared = tables_md(sid, "team", "player", "score")
    runs = sql(sid, "SELECT t.name, SUM(s.runs) r FROM team t JOIN player p ON p.team_id = t.team_id JOIN score s ON s.player_id = p.player_id GROUP BY t.team_id ORDER BY r DESC")
    q1 = "SELECT p.name FROM player p LEFT JOIN score s ON s.player_id = p.player_id WHERE s.player_id IS NULL"
    n1 = len(sql(sid, q1))
    thr = rng.choice([40, 50, 60])
    q3 = f"SELECT DISTINCT t.name FROM team t JOIN player p ON p.team_id = t.team_id JOIN score s ON s.player_id = p.player_id WHERE s.runs >= {thr}"
    n3 = len(sql(sid, q3))
    pm = meta(W, "sql-joins", "multi-table joins", "dw3-comp-league", "medium", hint="Join through the foreign keys.", expl="Every answer is computed on these tables.")
    c1 = nat(meta(W, "sql-joins", "outer join", "dw3-comp-league-a", "medium", trap="players with no score row survive the LEFT JOIN with NULLs",
                  hint="Which players never appear in `score`?", expl=f"{n1} player(s) have no row in `score`."),
             f"How many rows does this query return?\n\n{q_md(q1 + ';')}", n1)
    c2 = mcq(meta(W, "sql-aggregates", "GROUP BY over a join", "dw3-comp-league-b", "hard",
                  hint="Join score -> player -> team, then sum per team.", expl="Team totals: " + ", ".join(f"{a} {b}" for a, b in runs) + "."),
             "Which team's players scored the most runs in total?", runs[0][0], [r[0] for r in runs[1:4]] + (["Bay Sharks"] if len(runs) < 4 else []), rng)
    c3 = nat(meta(W, "sql-joins", "joins with DISTINCT", "dw3-comp-league-c", "medium", trap="without DISTINCT a team would repeat",
                  hint="Find the qualifying score rows, then map them to teams.", expl=f"{n3} different teams have a player with an innings of at least {thr}."),
             f"How many rows does this query return?\n\n{q_md(q3 + ';')}", n3)
    return comprehension(pm, shared, [c1, c2, c3])


def generate(rng: random.Random) -> list[dict]:
    _USED.clear()
    tasks = rng.sample(range(len(SQL_TASKS)), 3)
    items = [
        join_count(rng, "easy"), join_count(rng, "medium"), left_join(rng, "medium"), left_join(rng, "hard"), self_join(rng, "hard"),
        not_in_null(rng, "hard"), not_in_null(rng, "medium"), exists_q(rng, "medium"), exists_q(rng, "hard"),
        some_all(rng, "hard"), some_all(rng, "medium"), scalar_sub(rng, "medium"), scalar_sub(rng, "easy"),
        which_query(rng, "medium"), which_query(rng, "hard"), check_msq(rng, "medium"),
        theory_pq(rng, "easy"), theory_pq(rng, "medium"),
        write_sql(rng, "medium", tasks[0]), write_sql(rng, "medium", tasks[1]), write_sql(rng, "hard", tasks[2]),
    ]
    items += comp_group(rng)
    return items
