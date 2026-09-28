"""DBMS Week 7: Application development (official title).

Derived sub-topics: 2-tier / 3-tier architecture | SQL from a host language (Python DB-API: cursors, fetch,
commit / rollback, parameters) | SQL injection and prepared statements | ORM basics.
Program outputs are computed by running each snippet (Python sqlite3, which follows the DB-API used in the course).
"""
from __future__ import annotations

import contextlib
import io
import random
import sqlite3

from scripts.gen.lib import comprehension, mcq, mcq_fixed, msq, nat
from scripts.gen.dbms._util import PQ_OPTIONS, meta, table_md, truth_label
from scripts.gen.dbms.schemas import SCHEMAS

W = 7
KNOW = "independent_solve_match"
_USED: list = []

USERS = """
CREATE TABLE users (uid INTEGER PRIMARY KEY, name TEXT, pwd TEXT, role TEXT);
INSERT INTO users VALUES (1,'asha','x9!k','admin'),(2,'bilal','m00n','staff'),(3,'chitra','pa55','staff'),(4,'dev','q1w2','guest');
"""


def run(code: str, schema: str) -> str:
    """Run a snippet with `con` bound to a fresh in-memory database; return what it prints."""
    con = sqlite3.connect(":memory:")
    con.executescript(schema)
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        exec(code, {"con": con})
    con.close()
    return buf.getvalue().strip()


def code_md(code: str) -> str:
    return f"```python\n{code}\n```"


def draw(rng, seq):
    c = rng.choice([x for x in seq if x not in _USED] or list(seq))
    _USED.append(c)
    return c


# ---------------------------------------------------------------- DB-API programs
PROGRAMS = [
    ("cafe", "orders", """cur = con.cursor()
cur.execute("SELECT amount FROM orders WHERE payment_mode = 'upi' ORDER BY order_id")
total = 0
for (amt,) in cur.fetchall():
    total += amt
print(total)"""),
    ("cafe", "orders", """cur = con.cursor()
cur.execute("SELECT order_id FROM orders WHERE amount IS NOT NULL ORDER BY amount DESC")
cur.fetchone()
row = cur.fetchone()
print(row[0])"""),
    ("cafe", "staff", """cur = con.cursor()
cur.execute("SELECT salary FROM staff WHERE role = 'barista'")
n = 0
for (s,) in cur:
    if s is None or s > 24000:
        n += 1
print(n)"""),
    ("cafe", "staff", """cur = con.cursor()
cur.execute("UPDATE staff SET salary = salary + 1000 WHERE role = 'barista'")
con.rollback()
cur.execute("SELECT SUM(salary) FROM staff WHERE role = 'barista'")
print(cur.fetchone()[0])"""),
    ("cafe", "staff", """cur = con.cursor()
cur.execute("UPDATE staff SET salary = salary + 1000 WHERE role = 'barista'")
con.commit()
cur.execute("UPDATE staff SET salary = salary + 500 WHERE role = 'barista'")
con.rollback()
cur.execute("SELECT SUM(salary) FROM staff WHERE role = 'barista'")
print(cur.fetchone()[0])"""),
    ("library", "loan", """cur = con.cursor()
cur.execute("SELECT member_id, COUNT(*) FROM loan GROUP BY member_id")
rows = cur.fetchmany(2)
print(sum(c for _, c in rows))"""),
    ("library", "loan", """cur = con.cursor()
cur.execute("DELETE FROM loan WHERE return_date IS NULL")
print(cur.rowcount)"""),
]


def program_output(rng, diff):
    sid, table, code = draw(rng, PROGRAMS)
    out = run(code, SCHEMAS[sid])
    val = int(out)
    trap = ("rollback undoes only work since the last commit" if "rollback" in code else
            "NULL salary: `s is None` is checked first" if "is None" in code else
            "each fetchone moves the cursor forward" if "fetchone()\nrow" in code else None)
    m = meta(W, "sql-from-programs", "Python DB-API", "dw7-program-output", diff, trap=trap,
             hint="Trace the cursor: execute runs the query, fetch calls move through the result; commit makes changes permanent, rollback undoes uncommitted ones.",
             expl=f"Running the program prints {out}.")
    return nat(m, f"{table_md(sid, table)}\n\n`con` is an open connection to this database (autocommit off). What does the program print?\n\n{code_md(code)}", val)


# ---------------------------------------------------------------- SQL injection
LOGIN = '''def login(u, p):
    q = "SELECT * FROM users WHERE name = '" + u + "' AND pwd = '" + p + "'"
    return con.execute(q).fetchall()'''
SAFE = '''def login(u, p):
    q = "SELECT * FROM users WHERE name = ? AND pwd = ?"
    return con.execute(q, (u, p)).fetchall()'''
INPUTS = [
    ("asha", "x9!k"), ("asha", "wrong"), ("' OR '1'='1", "' OR '1'='1"), ("asha' --", "anything"),
    ("nobody", "' OR name = 'dev"), ("bilal", "' OR role = 'staff"), ("x", "' OR 'a'='a"),
]


def login_rows(src, u, p):
    try:
        return int(run(src + f"\nprint(len(login({u!r}, {p!r})))", USERS))
    except sqlite3.Error:
        return -1


def injection_count(rng, diff):
    u, p = draw(rng, [x for x in INPUTS[2:]])
    n = login_rows(LOGIN, u, p)
    m = meta(W, "sql-from-programs", "SQL injection", "dw7-injection", diff, trap="AND binds tighter than OR, so `... AND pwd = '' OR x` is `(...) OR x`",
             hint="Paste the inputs into the string and read the WHERE clause that results.",
             expl=f"The query becomes `SELECT * FROM users WHERE name = '{u}' AND pwd = '{p}'`, which returns {n} rows.")
    return nat(m, f"{table_md_users()}\n\n{code_md(LOGIN)}\n\nHow many rows does `login(u, p)` return for `u = {u!r}` and `p = {p!r}`?", n)


def injection_msq(rng, diff):
    chosen = rng.sample(INPUTS, 4)
    flags = [login_rows(LOGIN, u, p) > 0 and not (u, p) == ("asha", "x9!k") for u, p in chosen]
    if not any(flags) or all(flags):
        return injection_msq(rng, diff)
    m = meta(W, "sql-from-programs", "SQL injection", "dw7-injection-msq", diff, trap="`--` starts a comment, removing the password test" if any("--" in u for u, _ in chosen) else "AND binds tighter than OR",
             hint="A login succeeds when the returned list is non-empty; the correct password for asha is not an attack.",
             expl="Returning rows without the right password: " + ", ".join(f"`u={u!r}, p={p!r}`" for (u, p), f in zip(chosen, flags) if f) + ".")
    return msq(m, f"{table_md_users()}\n\n{code_md(LOGIN)}\n\nSelect all inputs for which `login` returns at least one row **without** the correct password being supplied.",
               [(f"`u = {u!r}`, `p = {p!r}`", f) for (u, p), f in zip(chosen, flags)], rng)


def prepared(rng, diff):
    u, p = draw(rng, [x for x in INPUTS[2:]])
    n = login_rows(SAFE, u, p)
    m = meta(W, "sql-from-programs", "prepared statements", "dw7-prepared", diff, trap="with parameters the input is data, never SQL",
             hint="With `?` placeholders the whole input is compared as a string value.", expl=f"No user has that name and password as literal strings, so {n} rows.")
    return nat(m, f"{table_md_users()}\n\n{code_md(SAFE)}\n\nHow many rows does `login(u, p)` return for `u = {u!r}` and `p = {p!r}`?", n)


def table_md_users():
    con = sqlite3.connect(":memory:")
    con.executescript(USERS)
    rows = con.execute("SELECT * FROM users").fetchall()
    con.close()
    return "`users`:\n\n| uid | name | pwd | role |\n|---|---|---|---|\n" + "\n".join("| " + " | ".join(map(str, r)) + " |" for r in rows)


# ---------------------------------------------------------------- architecture / ORM
ARCH = [
    ("A desktop app sends SQL directly to the company database server over the network.", "2-tier"),
    ("A browser talks to a web server running Flask, which queries the database.", "3-tier"),
    ("A mobile app calls a REST API; the API server runs the SQL on the database server.", "3-tier"),
    ("A spreadsheet macro on each clerk's PC connects straight to the database with ODBC.", "2-tier"),
]


def arch_mcq(rng, diff):
    case, ans = draw(rng, ARCH)
    m = meta(W, "app-architecture", "2-tier and 3-tier", "dw7-arch", diff, source=KNOW, hint="Is there an application server between the client and the database?",
             expl=f"{ans}: " + ("the client talks to the database directly." if ans == "2-tier" else "business logic sits in a middle tier between client and database."))
    return mcq_fixed(m, f"Which architecture is this?\n\n> {case}", ["2-tier", "3-tier"], ans)


THEORY = [
    ("A cursor lets a host-language program process the rows of a query result one at a time.", True, "That is the purpose of a cursor."),
    ("Building a query by concatenating user input into the SQL string is safe if the input is short.", False, "Length does not matter; the input can still change the SQL."),
    ("In an ORM, each object of a mapped class typically corresponds to one row of a table.", True, "Class = table, object = row, attribute = column."),
    ("In a 3-tier architecture the client connects directly to the database server.", False, "It connects to the application server."),
    ("A prepared statement is compiled once and can be executed many times with different parameters.", True, "Bound parameters are sent as data, so they cannot change the SQL text."),
    ("Embedded SQL needs a preprocessor that turns SQL statements into host-language calls.", True, "EXEC SQL statements are translated before compilation."),
    ("After `rollback()`, changes made before the previous `commit()` are also undone.", False, "Committed work is permanent."),
    ("An ORM removes the need for the database to have a schema.", False, "The ORM maps classes onto an existing (or generated) schema."),
]


def theory_pq(rng, diff):
    free = [s for s in THEORY if s not in _USED]
    combos = [(a, b) for a in (True, False) for b in (True, False)
              if sum(s[1] == a for s in free) >= 1 and sum(s[1] == b for s in free) >= (2 if a == b else 1)]
    want = rng.choice(combos)
    p = rng.choice([s for s in free if s[1] == want[0]])
    q = rng.choice([s for s in free if s[1] == want[1] and s is not p])
    _USED.extend([p, q])
    m = meta(W, "sql-from-programs", "application development facts", "dw7-theory-pq", diff, source=KNOW, hint="One counterexample makes a statement false.",
             expl=f"P is {'true' if p[1] else 'false'}: {p[2]} Q is {'true' if q[1] else 'false'}: {q[2]}")
    return mcq_fixed(m, f"- P: {p[0]}\n- Q: {q[0]}\n\nWhich option is correct?", PQ_OPTIONS, truth_label(p[1], q[1]))


def orm_mcq(rng, diff):
    m = meta(W, "orm-basics", "object-relational mapping", "dw7-orm", diff, source=KNOW, trap="a one-to-many association becomes a foreign key on the 'many' side",
             hint="Class = table, object = row; a reference to one parent is stored as a foreign key.", expl="Each Order row stores the id of its Customer as a foreign key.")
    return mcq(m, "An ORM maps class `Customer` (id, name) and class `Order` (id, amount), where each Order belongs to exactly one Customer and a Customer has many Orders. "
                  "What does the ORM typically create?",
               "Tables `customer(id, name)` and `order(id, amount, customer_id)` with `customer_id` referencing `customer`",
               ["Tables `customer(id, name, order_id)` and `order(id, amount)`", "One table `customer_order(id, name, amount)`",
                "Tables `customer(id, name)`, `order(id, amount)` and no link between them"], rng)


def comp_group(rng):
    code = """cur = con.cursor()
cur.execute("INSERT INTO outlet VALUES (5, 'Surat', 2026)")
con.commit()
try:
    cur.execute("INSERT INTO outlet VALUES (6, 'Agra', 2026)")
    cur.execute("INSERT INTO outlet VALUES (5, 'Goa', 2026)")
    con.commit()
except sqlite3.IntegrityError:
    con.rollback()
cur.execute("SELECT COUNT(*) FROM outlet")
print(cur.fetchone()[0])"""
    out = run("import sqlite3\n" + code, SCHEMAS["cafe"])
    pm = meta(W, "sql-from-programs", "transactions from a program", "dw7-comp-txn", "medium", hint="Track what is committed.", expl="Computed by running the program.")
    shared = f"{table_md('cafe', 'outlet')}\n\n`con` is an open connection to this database (autocommit off; `sqlite3` is imported).\n\n{code_md(code)}"
    c1 = nat(meta(W, "sql-from-programs", "commit and rollback", "dw7-comp-txn-a", "medium", trap="the rollback also removes Agra, which was never committed",
                  hint="The second commit is never reached.", expl=f"Surat is committed; Agra is rolled back with the failed Goa insert: {out} outlets."),
             "What does the program print?", int(out))
    c2 = mcq(meta(W, "sql-from-programs", "commit and rollback", "dw7-comp-txn-b", "easy", source=KNOW, hint="Primary keys must be unique.",
                  expl="outlet_id 5 already exists (Surat), so the Goa insert violates the primary key."),
             "Why is `IntegrityError` raised?", "outlet_id 5 is already used by the Surat row", ["Goa is not a valid city", "opened_year 2026 is in the future", "Two inserts cannot share one cursor"], rng)
    alt = run("import sqlite3\n" + code.replace("(5, 'Goa', 2026)", "(7, 'Goa', 2026)"), SCHEMAS["cafe"])
    c3 = nat(meta(W, "sql-from-programs", "commit and rollback", "dw7-comp-txn-c", "medium", hint="Does any insert fail now?",
                  expl=f"No error: Surat, Agra and Goa are all committed, so the count is {alt}."),
             "If the Goa insert used outlet_id 7 instead of 5, what would the program print?", int(alt))
    return comprehension(pm, shared, [c1, c2, c3])


def generate(rng: random.Random) -> list[dict]:
    _USED.clear()
    items = [
        program_output(rng, "medium"), program_output(rng, "easy"), program_output(rng, "hard"), program_output(rng, "medium"),
        injection_count(rng, "hard"), injection_count(rng, "medium"), injection_msq(rng, "medium"), prepared(rng, "medium"),
        arch_mcq(rng, "easy"), arch_mcq(rng, "easy"), orm_mcq(rng, "medium"),
        theory_pq(rng, "easy"), theory_pq(rng, "medium"), theory_pq(rng, "hard"),
    ]
    items += comp_group(rng)
    return items
