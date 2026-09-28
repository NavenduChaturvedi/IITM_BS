"""DBMS Week 4: Relational query languages and database design (official title).

Derived sub-topics: relational algebra (select, project, joins, set operations, division) | tuple relational
calculus | ER model (entity sets, relationship cardinality, weak entities, attributes) | ER -> relational mapping.
Relational algebra is evaluated in Python with SET semantics on small relations generated here (RA below);
ER table counts follow the mapping rule stated in each stem, so the count is computed, not recalled.
"""
from __future__ import annotations

import itertools
import random

from scripts.gen.lib import comprehension, mcq, mcq_fixed, msq, nat, pick
from scripts.gen.dbms._util import PQ_OPTIONS, meta, sql, table_md, truth_label

W = 4
KNOW = "independent_solve_match"
_USED: list = []


# ---------------------------------------------------------------- tiny relational algebra (set semantics)
class Rel:
    def __init__(self, attrs, rows):
        self.attrs = tuple(attrs)
        self.rows = {tuple(r) for r in rows}

    def col(self, a):
        return self.attrs.index(a)

    def select(self, pred):
        return Rel(self.attrs, [r for r in self.rows if pred(dict(zip(self.attrs, r)))])

    def project(self, attrs):
        return Rel(attrs, [tuple(r[self.col(a)] for a in attrs) for r in self.rows])

    def njoin(self, other):
        common = [a for a in self.attrs if a in other.attrs]
        extra = [a for a in other.attrs if a not in common]
        out = [r + tuple(s[other.col(a)] for a in extra) for r in self.rows for s in other.rows
               if all(r[self.col(a)] == s[other.col(a)] for a in common)]
        return Rel(self.attrs + tuple(extra), out)

    def union(self, o):
        return Rel(self.attrs, self.rows | o.rows)

    def minus(self, o):
        return Rel(self.attrs, self.rows - o.rows)

    def inter(self, o):
        return Rel(self.attrs, self.rows & o.rows)

    def divide(self, o):
        keep = [a for a in self.attrs if a not in o.attrs]
        cands = self.project(keep).rows
        return Rel(keep, [c for c in cands if all(self.proj_row(c, keep, s, o) in self.rows for s in o.rows)])

    def proj_row(self, c, keep, s, o):
        d = dict(zip(keep, c)) | dict(zip(o.attrs, s))
        return tuple(d[a] for a in self.attrs)

    def md(self, name):
        head = "| " + " | ".join(self.attrs) + " |\n|" + "---|" * len(self.attrs) + "\n"
        return f"$ {name} $:\n\n" + head + "\n".join("| " + " | ".join(map(str, r)) + " |" for r in sorted(self.rows))


def rand_rel(rng, attrs, n, lo=1, hi=4):
    rows = set()
    while len(rows) < n:
        rows.add(tuple(rng.randint(lo, hi) for _ in attrs))
    return Rel(attrs, rows)


def ra_output(rng, diff):
    for _ in range(100):
        R = rand_rel(rng, "ABC", rng.choice([5, 6]))
        S = rand_rel(rng, "CD", rng.choice([4, 5]))
        k = rng.randint(1, 3)
        form = rng.choice(["proj-sel", "proj-join", "sel-join"])
        if form == "proj-sel":
            res = R.select(lambda t: t["C"] > k).project("A")
            tex = f"\\pi_{{A}}(\\sigma_{{C > {k}}}(R))"
            shown = R.md("R")
        elif form == "proj-join":
            res = R.njoin(S).project("AD")
            tex = "\\pi_{A, D}(R \\bowtie S)"
            shown = R.md("R") + "\n\n" + S.md("S")
        else:
            res = R.njoin(S).select(lambda t: t["D"] >= k)
            tex = f"\\sigma_{{D \\geq {k}}}(R \\bowtie S)"
            shown = R.md("R") + "\n\n" + S.md("S")
        before = R.rows if form == "proj-sel" else R.njoin(S).rows
        after_sel = R.select(lambda t: t["C"] > k).rows if form == "proj-sel" else (res.rows if form == "sel-join" else before)
        selective = 0 < len(after_sel) < len(before) or form == "proj-join"  # the selection must actually remove something
        dups = form == "sel-join" or len(res.rows) < len(after_sel)  # projections must actually merge duplicates
        if res.rows and selective and dups:
            break
    m = meta(W, "relational-algebra", "evaluating relational algebra", "dw4-ra-output", diff,
             trap="projection removes duplicate tuples (relational algebra uses sets)" if form != "sel-join" else "natural join matches on every common attribute",
             hint="Evaluate inside out; the result of every operator is a set.",
             expl=f"The result has {len(res.rows)} distinct tuples: " + ", ".join(str(r) for r in sorted(res.rows)) + ".")
    return nat(m, f"{shown}\n\nHow many tuples are in $ {tex} $?", len(res.rows))


def division(rng, diff):
    for _ in range(200):
        students = rng.sample(["s1", "s2", "s3", "s4", "s5"], 4)
        courses = ["c1", "c2", "c3"]
        need = rng.sample(courses, rng.choice([2, 3]))
        rows = {(s, c) for s in students for c in courses if rng.random() < 0.6}
        E = Rel(("sid", "cid"), rows)
        C = Rel(("cid",), [(c,) for c in need])
        res = E.divide(C)
        if 1 <= len(res.rows) < len(E.project(("sid",)).rows):
            break
    ans = sorted(r[0] for r in res.rows)
    m = meta(W, "relational-algebra", "division", "dw4-division", diff, trap="a student must be paired with EVERY course in C, not just some",
             hint="$E \\div C$ keeps the sid values that appear with every cid of $C$.", expl=f"Only {', '.join(ans)} appear with all of {', '.join(sorted(need))}.")
    return nat(m, f"{E.md('E')}\n\n{C.md('C')}\n\nHow many tuples are in $ E \\div C $?", len(ans))


def card_bounds(rng, diff):
    m_, n_ = rng.randint(3, 9), rng.randint(3, 9)
    ask = rng.choice(["union-max", "union-min", "inter-max", "product", "minus-min", "join-key"])
    val, what, why = {
        "union-max": (m_ + n_, "the **maximum** number of tuples in $R \\cup S$", "no tuple is shared"),
        "union-min": (max(m_, n_), "the **minimum** number of tuples in $R \\cup S$", "the smaller relation is contained in the larger"),
        "inter-max": (min(m_, n_), "the **maximum** number of tuples in $R \\cap S$", "the smaller relation is contained in the larger"),
        "product": (m_ * n_, "the number of tuples in $R \\times S$", "every pair is formed"),
        "minus-min": (max(m_ - n_, 0), "the **minimum** number of tuples in $R - S$", "as many tuples of R as possible also lie in S"),
        "join-key": (m_, "the **maximum** number of tuples in $R \\bowtie S$ if the common attributes form a key of $S$ (and there are no NULLs)", "each R tuple matches at most one S tuple"),
    }[ask]
    m = meta(W, "relational-algebra", "cardinality of RA results", "dw4-card-bounds", diff,
             hint="Think of the extreme case: all tuples shared, or none.", expl=f"{val}, reached when {why}.")
    return nat(m, f"Union-compatible relations $R$ and $S$ have {m_} and {n_} tuples respectively. What is {what}?", val)


RA_EQUIV = [  # requirement over R(A,B,C) S(C,D), correct expression, wrong ones (each checked to differ on some random instance)
    ("the A values of R-tuples whose C value does **not** appear in S",
     ("\\pi_{A}(R) - \\pi_{A}(R \\bowtie S)", None),  # wrong placement is a classic trap -> used as distractor below
     None),
]


def ra_equiv(rng, diff):
    # requirement: A values of R tuples that have NO matching S tuple.  Correct: pi_A(R - pi_{A,B,C}(R join S)).
    exprs = {
        "\\pi_{A}(R - \\pi_{A,B,C}(R \\bowtie S))": lambda R, S: R.minus(R.njoin(S).project("ABC")).project("A"),
        "\\pi_{A}(R) - \\pi_{A}(R \\bowtie S)": lambda R, S: R.project("A").minus(R.njoin(S).project("A")),
        "\\pi_{A}(R \\bowtie S)": lambda R, S: R.njoin(S).project("A"),
        "\\pi_{A}(\\sigma_{C \\neq D}(R \\bowtie S))": lambda R, S: R.njoin(S).select(lambda t: t["C"] != t["D"]).project("A"),
    }
    good = "\\pi_{A}(R - \\pi_{A,B,C}(R \\bowtie S))"
    for _ in range(500):  # an instance where every wrong expression visibly differs from the correct one
        R = rand_rel(rng, "ABC", 6, 1, 3)
        S = rand_rel(rng, "CD", 3, 1, 3)
        g = exprs[good](R, S).rows
        if g and all(f(R, S).rows != g for e, f in exprs.items() if e != good):
            break
    else:
        raise RuntimeError("no separating instance")
    m = meta(W, "relational-algebra", "choosing the correct expression", "dw4-ra-equiv", diff, source=KNOW,
             trap="projecting before the difference removes A values that also have a matching tuple",
             hint="Find the R tuples without a partner first, then project.",
             expl=f"Correct: $ {good} $. On this instance it gives {sorted(r[0] for r in g)}; each other option gives a different set.")
    return mcq(m, f"{R.md('R')}\n\n{S.md('S')}\n\nWhich expression gives the $A$ values of those $R$-tuples that have **no** matching tuple in $S$ (on attribute $C$)?",
               f"$ {good} $", [f"$ {e} $" for e in exprs if e != good], rng)


# ---------------------------------------------------------------- ER model
def er_tables(rng, diff):
    for _ in range(100):
        n_ent = rng.randint(3, 5)
        ents = ["Student", "Course", "Hostel", "Faculty", "Department"][:n_ent]
        rels = []
        pairs = list(itertools.combinations(ents, 2))
        for a, b in rng.sample(pairs, rng.randint(2, min(4, len(pairs)))):
            rels.append((a, b, rng.choice(["one-to-one", "one-to-many", "many-to-many"])))
        weak = rng.random() < 0.5
        multi = rng.randint(0, 2)
        mm = sum(r[2] == "many-to-many" for r in rels)
        total = n_ent + mm + (1 if weak else 0) + multi
        if mm >= 1 and any(r[2] != "many-to-many" for r in rels):
            break
    lines = [f"- Strong entity sets: {', '.join(ents)}."]
    for a, b, k in rels:
        lines.append(f"- A {k} relationship set between {a} and {b} (no attributes of its own).")
    if weak:
        lines.append(f"- A weak entity set Dependent, identified through {ents[0]}.")
    if multi:
        lines.append(f"- {multi} multivalued attribute{'s' if multi > 1 else ''} (on {', '.join(ents[1:1 + multi])}).")
    m = meta(W, "er-to-relational", "ER to tables", "dw4-er-tables", diff, trap="many-to-many relationships and multivalued attributes need their own tables",
             hint="Count: one table per entity set (strong or weak), one per many-to-many relationship, one per multivalued attribute; one-to-one and one-to-many relationships are folded into an entity table.",
             expl=f"{n_ent} entity tables + {mm} many-to-many table(s) + {1 if weak else 0} weak-entity table + {multi} multivalued-attribute table(s) = {total}.")
    return nat(m, "An ER design has:\n\n" + "\n".join(lines) + "\n\nWhat is the **minimum** number of relational tables needed, if one-to-one and one-to-many relationship sets are merged into an entity table wherever possible?", total)


ER_KEY = [  # (cardinality, entity 1, entity 2, relationship, descriptive attribute, key, wrong keys)
    ("many-to-many", "Student(roll)", "Course(code)", "Enrol", "grade", "$\\{roll, code\\}$", ["$\\{roll\\}$", "$\\{code\\}$", "$\\{roll, code, grade\\}$"]),
    ("many-to-one (many Students, one Hostel)", "Student(roll)", "Hostel(hid)", "StaysIn", "since", "$\\{roll\\}$", ["$\\{hid\\}$", "$\\{roll, hid\\}$", "$\\{hid, roll, since\\}$"]),
    ("one-to-many (one Department, many Faculty)", "Department(dno)", "Faculty(fid)", "WorksIn", "start_year", "$\\{fid\\}$", ["$\\{dno\\}$", "$\\{dno, fid\\}$", "$\\{dno, fid, start\\_year\\}$"]),
    ("one-to-one", "Faculty(fid)", "Office(room)", "Occupies", "since", "$\\{fid\\}$ or $\\{room\\}$ (either one)", ["$\\{fid, room\\}$ only", "$\\{since\\}$", "$\\{fid, room, since\\}$ only"]),
]


def er_key(rng, diff):
    kind, a, b, rel, attr, good, wrong = draw(rng, ER_KEY)
    m = meta(W, "er-model", "keys of relationship sets", "dw4-er-key", diff, source=KNOW, trap="a descriptive attribute is never part of the key",
             hint="Many-to-many: both keys. Many-to-one: the key of the 'many' side. One-to-one: either key.", expl=f"For a {kind} relationship the primary key is {good}.")
    return mcq(m, f"A relationship set {rel} between {a} and {b} is {kind} and has a descriptive attribute {attr.replace('_', ' ')}. If {rel} is mapped to its own table, what is a primary key of that table?",
               good, wrong, rng)


def draw(rng, seq):
    c = rng.choice([x for x in seq if x not in _USED] or list(seq))
    _USED.append(c)
    return c


THEORY = [
    ("A weak entity set is identified by its discriminator together with the primary key of its identifying entity set.", True, "That combination is its key."),
    ("The participation of a weak entity set in its identifying relationship is always total.", True, "A weak entity cannot exist without its owner."),
    ("A derived attribute must always be stored as a column in the table.", False, "It can be computed from other attributes (for example age from date of birth)."),
    ("Division can be expressed using only selection, projection and natural join.", False, "Division needs set difference (or an equivalent) as well."),
    ("In the tuple relational calculus, $\\{t \\mid t \\in R \\wedge t[B] > 5\\}$ is equivalent to $\\sigma_{B > 5}(R)$.", True, "Both return the R tuples with B > 5."),
    ("The natural join of two relations with no common attribute is empty.", False, "It is the Cartesian product."),
    ("A composite attribute becomes one column per simple component when mapped to a table.", True, "Composite attributes are flattened."),
    ("A safe tuple relational calculus expression can return tuples that are not built from values in the database.", False, "Safety restricts results to values in the domain of the expression."),
    ("Relational algebra operators take relations as input and produce a relation as output.", True, "That closure is what allows nesting."),
    ("$R \\cap S$ can be written as $R - (R - S)$.", True, "Removing from R what is not in S leaves the common tuples."),
]


def st_topic(stmt: str) -> str:
    t = stmt[0]
    if "calculus" in t:
        return "relational-calculus"
    if any(k in t for k in ("algebra", "join", "Division", "\\cap", "operators")):
        return "relational-algebra"
    if "composite" in t or "table" in t or "column" in t:
        return "er-to-relational"
    return "er-model"


def theory_pq(rng, diff):
    free = [s for s in THEORY if s not in _USED]
    combos = [(a, b) for a in (True, False) for b in (True, False)
              if sum(s[1] == a for s in free) >= 1 and sum(s[1] == b for s in free) >= (2 if a == b else 1)]
    want = rng.choice(combos)
    p = rng.choice([s for s in free if s[1] == want[0]])
    q = rng.choice([s for s in free if s[1] == want[1] and s is not p])
    _USED.extend([p, q])
    m = meta(W, list(dict.fromkeys([st_topic(p), st_topic(q)])), "ER and query-language facts", "dw4-theory-pq", diff, source=KNOW, hint="One counterexample makes a statement false.",
             expl=f"P is {'true' if p[1] else 'false'}: {p[2]} Q is {'true' if q[1] else 'false'}: {q[2]}")
    return mcq_fixed(m, f"- P: {p[0]}\n- Q: {q[0]}\n\nWhich option is correct?", PQ_OPTIONS, truth_label(p[1], q[1]))


def ra_msq(rng, diff):
    """Which expressions return exactly the sid values of students enrolled in c1 (on the given instance: the correct ones are correct in general)."""
    E = Rel(("sid", "cid"), [("s1", "c1"), ("s1", "c2"), ("s2", "c2"), ("s3", "c1"), ("s3", "c3"), ("s4", "c3")])
    target = {("s1",), ("s3",)}
    opts = [
        ("$\\pi_{sid}(\\sigma_{cid = c1}(E))$", True),
        ("$\\sigma_{cid = c1}(\\pi_{sid}(E))$", False),  # invalid: cid not available after projection
        ("$\\pi_{sid}(E) - \\pi_{sid}(\\sigma_{cid \\neq c1}(E))$", False),
        ("$\\pi_{sid}(E \\bowtie \\sigma_{cid = c1}(\\pi_{cid}(E)))$", True),
    ]
    assert E.select(lambda t: t["cid"] == "c1").project(("sid",)).rows == target
    assert E.njoin(E.project(("cid",)).select(lambda t: t["cid"] == "c1")).project(("sid",)).rows == target
    assert E.project(("sid",)).minus(E.select(lambda t: t["cid"] != "c1").project(("sid",))).rows != target
    m = meta(W, "relational-algebra", "equivalent expressions", "dw4-ra-msq", diff, source=KNOW, trap="selecting on an attribute already projected away is invalid",
             hint="Check that every attribute a selection uses is still present.", expl="$\\pi_{sid}(\\sigma_{cid = c1}(E))$ and the join with $\\sigma_{cid = c1}(\\pi_{cid}(E))$ return s1 and s3; $\\sigma_{cid = c1}(\\pi_{sid}(E))$ is invalid (cid is projected away); the difference form returns only students who take nothing but c1 (none here).")
    return msq(m, f"{E.md('E')}\n\nSelect all expressions that return the sid of every student enrolled in course c1 (here: s1 and s3).", opts, rng)


def comp_group(rng):
    for _ in range(100):
        R = rand_rel(rng, "AB", 5, 1, 4)
        S = rand_rel(rng, "BC", 5, 1, 4)
        j = R.njoin(S)
        u = R.project("B").union(S.project("B"))
        d = R.project("B").minus(S.project("B"))
        if len(j.rows) >= 2 and d.rows and len(j.project("A").rows) < len(j.rows):
            break
    shared = R.md("R") + "\n\n" + S.md("S")
    pm = meta(W, "relational-algebra", "evaluating relational algebra", "dw4-comp-ra", "medium", hint="All operators use set semantics.", expl="Every answer is computed on R and S.")
    c1 = nat(meta(W, "relational-algebra", "natural join", "dw4-comp-ra-a", "easy", hint="Match on B.", expl=f"{len(j.rows)} tuples: {sorted(j.rows)}."),
             "How many tuples are in $R \\bowtie S$?", len(j.rows))
    c2 = nat(meta(W, "relational-algebra", "projection and duplicates", "dw4-comp-ra-b", "medium", trap="duplicates disappear after projection",
                  hint="Project the join onto A and drop duplicates.", expl=f"{sorted(j.project('A').rows)}: {len(j.project('A').rows)} tuples."),
             "How many tuples are in $\\pi_{A}(R \\bowtie S)$?", len(j.project("A").rows))
    c3 = nat(meta(W, "relational-algebra", "set difference", "dw4-comp-ra-c", "medium", hint="B values of R that never occur in S.", expl=f"{sorted(d.rows)}: {len(d.rows)} tuples."),
             "How many tuples are in $\\pi_{B}(R) - \\pi_{B}(S)$?", len(d.rows))
    return comprehension(pm, shared, [c1, c2, c3])


def generate(rng: random.Random) -> list[dict]:
    _USED.clear()
    items = [
        ra_output(rng, "easy"), ra_output(rng, "medium"), ra_output(rng, "hard"), division(rng, "hard"), division(rng, "medium"),
        card_bounds(rng, "easy"), card_bounds(rng, "medium"), ra_equiv(rng, "hard"), ra_msq(rng, "medium"),
        er_tables(rng, "medium"), er_tables(rng, "hard"), er_key(rng, "easy"), er_key(rng, "medium"),
        ra_output(rng, "medium"), card_bounds(rng, "hard"), er_tables(rng, "easy"),
        theory_pq(rng, "medium"), theory_pq(rng, "hard"),
    ]
    items += comp_group(rng)
    return items
