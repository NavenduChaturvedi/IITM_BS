"""DBMS Week 1: Course overview (official title only).

Derived sub-topics: DBMS vs file systems | levels of abstraction | schema vs instance | data independence | DDL vs DML.
Knowledge items use fixed classification tables written for this project: answer_source = independent_solve_match
(the key is confirmed by the blind pass, not computed). Degree / cardinality items are computed with sqlite.
"""
from __future__ import annotations

import random

from scripts.gen.lib import comprehension, mcq, mcq_fixed, msq, nat
from scripts.gen.dbms._util import PQ_OPTIONS, meta, sql, table_md, truth_label

W = 1
KNOW = "independent_solve_match"

LEVELS = ["Physical level", "Logical level", "View level"]
LEVEL_CASES = [
    ("Deciding that the `orders` table is stored as a B+ tree file sorted on `order_date`", "Physical level"),
    ("Defining that a student has a roll number, a name and a programme, and that each enrolment links a student to a course", "Logical level"),
    ("Giving the accounts office a table that shows only fee payments, hiding marks", "View level"),
    ("Choosing to compress old records and place them on slower disks", "Physical level"),
    ("Adding a new table `refund` with a foreign key to `orders`", "Logical level"),
    ("A mobile app screen that shows each customer only their own orders", "View level"),
    ("Splitting a large table into blocks of 8 KB on disk", "Physical level"),
    ("Stating that every doctor has exactly one speciality", "Logical level"),
]

FILE_PROBLEMS = ["Data redundancy and inconsistency", "Integrity problems", "Atomicity problems", "Concurrent-access anomalies", "Security problems"]
FILE_CASES = [
    ("A customer's address is stored in both the billing file and the delivery file, and only one copy gets updated.", "Data redundancy and inconsistency"),
    ("A rule that account balances never go below 0 is coded separately in 14 different programs, and one of them forgets it.", "Integrity problems"),
    ("The system crashes after money is taken from account A but before it is added to account B.", "Atomicity problems"),
    ("Two cashiers read the same balance at the same moment, both withdraw, and one withdrawal is lost.", "Concurrent-access anomalies"),
    ("A payroll clerk's program can read every employee's medical records because files have no per-user access rules.", "Security problems"),
    ("The same product price is kept in three spreadsheets and they now show three different prices.", "Data redundancy and inconsistency"),
    ("A transfer program is killed half-way and the source file is updated but the destination file is not.", "Atomicity problems"),
]

SCHEMA_OR_INSTANCE = [
    ("The column list `staff(staff_id, name, outlet_id, role, salary, manager_id)`", "Schema"),
    ("The 9 rows currently stored in `staff`", "Instance"),
    ("The rule that `outlet_id` in `orders` refers to `outlet`", "Schema"),
    ("The fact that order 104 has a NULL amount right now", "Instance"),
    ("The data type INTEGER of `opened_year`", "Schema"),
    ("The set of all loans recorded today", "Instance"),
]

INDEPENDENCE = [
    ("Moving a table to a faster SSD without changing any query", "Physical data independence"),
    ("Adding a hash index on `patient.city`; application code is unchanged", "Physical data independence"),
    ("Adding a new column `email` to `member`; existing views and reports still work unchanged", "Logical data independence"),
    ("Splitting `staff` into two tables and defining a view with the old name so programs keep working", "Logical data independence"),
]

STATEMENTS = [
    ("CREATE TABLE refund (refund_id INTEGER PRIMARY KEY, order_id INTEGER)", "DDL"),
    ("ALTER TABLE outlet ADD COLUMN phone TEXT", "DDL"),
    ("DROP TABLE refund", "DDL"),
    ("CREATE INDEX idx_city ON outlet(city)", "DDL"),
    ("SELECT city FROM outlet", "DML"),
    ("INSERT INTO outlet VALUES (5, 'Surat', 2026)", "DML"),
    ("UPDATE staff SET salary = salary + 1000 WHERE role = 'barista'", "DML"),
    ("DELETE FROM orders WHERE amount IS NULL", "DML"),
]

THEORY = [
    ("A DBMS lets many users access the same data concurrently while keeping it consistent.", True, "Concurrency control is a core DBMS service."),
    ("In a file-processing system, the same data is often stored in several files.", True, "Each application keeps its own files, which leads to redundancy."),
    ("The schema of a database changes every time a row is inserted.", False, "An insert changes the instance, not the schema."),
    ("The view level describes how data is physically stored on disk.", False, "That is the physical level; the view level shows part of the data to a user."),
    ("SQL has both a data-definition part and a data-manipulation part.", True, "DDL (CREATE, ALTER, DROP) and DML (SELECT, INSERT, UPDATE, DELETE)."),
    ("Logical data independence is usually harder to achieve than physical data independence.", True, "Application programs depend heavily on the logical structure."),
    ("A database instance is a description of the database structure.", False, "That is the schema; the instance is the data at a moment."),
    ("DELETE FROM t removes the table definition t.", False, "It removes rows; DROP TABLE removes the definition."),
    ("Atomicity means a transaction either happens completely or not at all.", True, "A failure midway must leave no partial effect."),
    ("A DBMS stores data and metadata (the data dictionary) about that data.", True, "The catalog holds schemas, constraints and other metadata."),
    ("SQL is a procedural language: the user states step by step how to fetch the rows.", False, "SQL is declarative; the user states what is wanted."),
    ("In a file-processing system, enforcing a new integrity rule usually needs only one change in one place.", False, "Rules are buried in many application programs, so each must change."),
]
_USED: list = []


def draw(rng, seq):
    """Pick a case not used earlier this week (so two items never share a scenario)."""
    c = rng.choice([x for x in seq if x not in _USED] or list(seq))
    _USED.append(c)
    return c


def level_mcq(rng, diff):
    case, ans = draw(rng, LEVEL_CASES)
    m = meta(W, "data-abstraction", "levels of abstraction", "dw1-level", diff, source=KNOW,
             hint="Physical: how data is stored. Logical: what data and relationships exist. View: what one user sees.",
             expl=f"This is a decision at the {ans.lower()}: " + {"Physical level": "it is about storage structures.", "Logical level": "it describes what data exists and how it is related.",
                                                                  "View level": "it controls which part of the data a user sees."}[ans])
    return mcq_fixed(m, f"At which level of abstraction does this decision belong?\n\n> {case}", LEVELS, ans)


def file_problem(rng, diff):
    case, ans = draw(rng, FILE_CASES)
    m = meta(W, "dbms-intro", "drawbacks of file systems", "dw1-file-problem", diff, source=KNOW,
             hint="Match the scenario to the classic file-processing drawback it illustrates.",
             expl=f"The scenario is an example of {ans.lower()}; a DBMS addresses it centrally.")
    return mcq(m, f"A company still keeps its data in separate files. Which drawback does this scenario show?\n\n> {case}", ans,
               rng.sample([p for p in FILE_PROBLEMS if p != ans], 3), rng)


def schema_instance_msq(rng, diff):
    chosen = rng.sample(SCHEMA_OR_INSTANCE, 4)
    if len({a for _, a in chosen}) < 2:
        return schema_instance_msq(rng, diff)
    m = meta(W, "data-abstraction", "schema vs instance", "dw1-schema-instance", diff, source=KNOW,
             hint="Schema = structure and rules; instance = the data present at one moment.",
             expl="Part of the schema: " + "; ".join(t for t, a in chosen if a == "Schema") + ".")
    return msq(m, "Select all items that are part of a database **schema** (not an instance).", [(t, a == "Schema") for t, a in chosen], rng)


def independence(rng, diff):
    case, ans = draw(rng, INDEPENDENCE)
    m = meta(W, "data-abstraction", "data independence", "dw1-independence", diff, source=KNOW,
             hint="Physical independence: storage changes, logical schema unchanged. Logical independence: logical schema changes, views/apps unchanged.",
             expl=f"{ans}: " + ("only the storage changed." if ans.startswith("Physical") else "the logical schema changed but programs did not need to."))
    return mcq_fixed(m, f"Which kind of data independence does this illustrate?\n\n> {case}",
                     ["Physical data independence", "Logical data independence", "Both", "Neither"], ans)


def ddl_msq(rng, diff, want):
    chosen = rng.sample(STATEMENTS, 4)
    if len({k for _, k in chosen}) < 2:
        return ddl_msq(rng, diff, want)
    m = meta(W, "ddl-dml", "DDL vs DML", f"dw1-{want.lower()}-msq", diff, source=KNOW, trap="CREATE INDEX is DDL although it does not create a table" if any("INDEX" in s for s, _ in chosen) else None,
             hint="DDL defines or changes structure; DML reads or changes rows.",
             expl=f"{want} statements here: " + "; ".join(f"`{s}`" for s, k in chosen if k == want) + ".")
    return msq(m, f"Select all **{want}** statements.", [(f"`{s}`", k == want) for s, k in chosen], rng)


def ddl_count(rng, diff):
    chosen = rng.sample(STATEMENTS, 6)
    n = sum(k == "DDL" for _, k in chosen)
    listing = "\n".join(f"{i + 1}. `{s}`" for i, (s, _) in enumerate(chosen))
    m = meta(W, "ddl-dml", "DDL vs DML", "dw1-ddl-count", diff, source=KNOW, hint="Look at the first keyword of each statement.",
             expl=f"DDL: " + ", ".join(str(i + 1) for i, (_, k) in enumerate(chosen) if k == "DDL") + f", so {n}.")
    return nat(m, f"How many of these statements are DDL?\n\n{listing}", n)


def degree_card(rng, diff, what):
    sid, table = rng.choice([("cafe", "staff"), ("league", "player"), ("library", "loan"), ("clinic", "visit"), ("cafe", "orders")])
    rows = sql(sid, f"SELECT * FROM {table}")
    val = len(rows[0]) if what == "degree" else len(rows)
    m = meta(W, "dbms-intro", "degree and cardinality of a relation", f"dw1-{what}", diff,
             hint="Degree = number of attributes (columns); cardinality = number of tuples (rows).",
             expl=f"The relation has {len(rows[0])} attributes and {len(rows)} tuples, so its {what} is {val}.")
    return nat(m, f"{table_md(sid, table)}\n\nWhat is the **{what}** of this relation?", val)


def theory_pq(rng, diff):
    free = [s for s in THEORY if s not in _USED]
    combos = [(a, b) for a in (True, False) for b in (True, False)
              if sum(s[1] == a for s in free) >= 1 and sum(s[1] == b for s in free) >= (2 if a == b else 1)]
    want = rng.choice(combos)
    p = rng.choice([s for s in THEORY if s[1] == want[0] and s not in _USED])
    q = rng.choice([s for s in THEORY if s[1] == want[1] and s is not p and s not in _USED])
    _USED.extend([p, q])
    m = meta(W, "dbms-intro", "DBMS concepts", "dw1-theory-pq", diff, source=KNOW, hint="One counterexample makes a statement false.",
             expl=f"P is {'true' if p[1] else 'false'}: {p[2]} Q is {'true' if q[1] else 'false'}: {q[2]}")
    return mcq_fixed(m, f"- P: {p[0]}\n- Q: {q[0]}\n\nWhich option is correct?", PQ_OPTIONS, truth_label(p[1], q[1]))


def comp_group(rng):
    sid, table = rng.choice([("cafe", "outlet"), ("library", "member"), ("clinic", "doctor")])
    rows = sql(sid, f"SELECT * FROM {table}")
    deg, card = len(rows[0]), len(rows)
    shared = f"{table_md(sid, table)}"
    pm = meta(W, "dbms-intro", "relations, schema and instance", "dw1-comp-rel", "medium", hint="Tuples are rows, attributes are columns.", expl="Read the table carefully.")
    c1 = nat(meta(W, "dbms-intro", "degree and cardinality", "dw1-comp-rel-a", "easy", hint="Count the columns.", expl=f"{deg} attributes."), "What is the degree of this relation?", deg)
    k = rng.choice([1, 2])
    c2 = nat(meta(W, "dbms-intro", "degree and cardinality", "dw1-comp-rel-b", "medium", trap="inserting rows does not change the degree",
                  hint="Inserts add tuples, not attributes.", expl=f"{card} + {k} = {card + k} tuples; the degree stays {deg}."),
             f"After {k} new {'row is' if k == 1 else 'rows are'} inserted, what is the cardinality of the relation?", card + k)
    c3 = mcq(meta(W, "data-abstraction", "schema vs instance", "dw1-comp-rel-c", "medium", source=KNOW,
                  hint="Which change alters the structure rather than the data?", expl="Adding a column changes the schema; the others change only the instance."),
             "Which of these changes the **schema** of the relation?", f"Adding a new column to `{table}`",
             [f"Inserting a new row into `{table}`", f"Deleting every row of `{table}`", f"Updating one value in `{table}`"], rng)
    return comprehension(pm, shared, [c1, c2, c3])


def generate(rng: random.Random) -> list[dict]:
    _USED.clear()
    items = [
        level_mcq(rng, "easy"), level_mcq(rng, "medium"), file_problem(rng, "easy"), file_problem(rng, "medium"),
        schema_instance_msq(rng, "easy"), schema_instance_msq(rng, "medium"), independence(rng, "medium"), independence(rng, "hard"),
        ddl_msq(rng, "easy", "DDL"), ddl_msq(rng, "medium", "DML"), ddl_count(rng, "medium"), ddl_count(rng, "easy"),
        degree_card(rng, "easy", "degree"), degree_card(rng, "easy", "cardinality"),
        theory_pq(rng, "medium"), theory_pq(rng, "hard"), theory_pq(rng, "medium"),
    ]
    items += comp_group(rng)
    return items
