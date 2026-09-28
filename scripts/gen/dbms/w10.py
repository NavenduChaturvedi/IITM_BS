"""DBMS Week 10: Transactions (official title).

Derived sub-topics: ACID | conflicts and precedence graphs | conflict serializability and equivalent serial orders |
recoverable and cascadeless schedules | two-phase locking | deadlocks and wait-for graphs.
Every schedule answer is computed by the analysis functions in scripts/gen/dbms/_util.py (precedence graph,
cycle test, topological orders, reads-from and commit positions) or by the 2PL / wait-for checks below.
"""
from __future__ import annotations

import random

from scripts.gen.lib import comprehension, mcq, mcq_fixed, msq, nat
from scripts.gen.dbms._util import (PQ_OPTIONS, conflict_serializable, conflicts, has_cycle, meta, precedence_graph, recoverability,
                                    sched_tex, serial_orders, truth_label)

W = 10
KNOW = "independent_solve_match"
_USED: list = []
REC = {"cascadeless": "Cascadeless (hence recoverable)", "recoverable": "Recoverable but not cascadeless", "not recoverable": "Not recoverable"}


def rand_schedule(rng, n_txn=3, ops=3, items="AB", commits=False):
    txns = {}
    for t in range(1, n_txn + 1):
        seq = []
        while len(seq) < ops:  # no transaction repeats the very same operation
            op = (t, rng.choice("RW"), rng.choice(items))
            if op not in seq:
                seq.append(op)
        txns[t] = seq
    if commits:
        for t in txns:
            txns[t].append((t, "C", None))
    S = []
    while any(txns.values()):
        t = rng.choice([t for t in txns if txns[t]])
        S.append(txns[t].pop(0))
    return S


def show(S) -> str:
    return f"$S:\\ {sched_tex(S)}$"


def edges_tex(E) -> str:
    return ", ".join(f"$T_{a} \\to T_{b}$" for a, b in E) or "none"


def prec_edges(rng, diff):
    for _ in range(200):
        S = rand_schedule(rng)
        E = precedence_graph(S)
        if 2 <= len(E) <= 5:
            break
    m = meta(W, "serializability", "precedence graph", "dw10-prec-edges", diff, trap="two reads never conflict; count each ordered pair of transactions once",
             hint="Edge $T_i \\to T_j$ when an operation of $T_i$ conflicts with a later operation of $T_j$ (same item, at least one write).",
             expl=f"Edges: {edges_tex(E)}; {len(E)} in total.")
    return nat(m, f"{show(S)}\n\nHow many edges does the precedence graph of $S$ have?", len(E))


def conflict_ser(rng, diff):
    want = rng.choice([True, False])
    for _ in range(500):
        S = rand_schedule(rng)
        if conflict_serializable(S) == want and len(precedence_graph(S)) >= 2:
            break
    orders = serial_orders(S)
    txns = sorted({t for t, _, _ in S})
    all_orders = [(1, 2, 3), (1, 3, 2), (2, 1, 3), (2, 3, 1), (3, 1, 2), (3, 2, 1)]
    ot = lambda o: ", ".join(f"$T_{t}$" for t in o)
    if want:
        good = f"Yes; equivalent to the serial order {ot(orders[0])}"
        wrong = [f"Yes; equivalent to the serial order {ot(o)}" for o in all_orders if o not in orders][:2] + ["No, it is not conflict serializable"]
    else:
        good = "No, it is not conflict serializable"
        wrong = [f"Yes; equivalent to the serial order {ot(o)}" for o in rng.sample(all_orders, 3)]
    m = meta(W, "serializability", "conflict serializability", "dw10-conflict-ser", diff, trap="a cycle in the precedence graph means NOT conflict serializable",
             hint="Draw the precedence graph; acyclic means serializable, and any topological order is an equivalent serial order.",
             expl=f"Edges {edges_tex(precedence_graph(S))}: " + ("acyclic; a topological order is " + ot(orders[0]) + "." if want else "there is a cycle."))
    return mcq(m, f"{show(S)}\n\nIs $S$ conflict serializable?", good, wrong, rng)


def serial_count(rng, diff):
    for _ in range(500):
        S = rand_schedule(rng)
        if conflict_serializable(S) and 1 <= len(precedence_graph(S)) <= 2:
            break
    orders = serial_orders(S)
    m = meta(W, "serializability", "equivalent serial schedules", "dw10-serial-orders", diff, trap="every topological order counts, not just one",
             hint="Count the orderings of $T_1, T_2, T_3$ that respect every edge of the precedence graph.",
             expl=f"Edges {edges_tex(precedence_graph(S))}; valid orders: " + "; ".join("".join(f"T{t}" for t in o) for o in orders) + f" ({len(orders)}).")
    return nat(m, f"{show(S)}\n\nHow many serial schedules are conflict equivalent to $S$?", len(orders))


def conflict_pairs(rng, diff):
    S = rand_schedule(rng, n_txn=2, ops=3)
    c = conflicts(S)
    if not c:
        return conflict_pairs(rng, diff)
    m = meta(W, "serializability", "conflicting operations", "dw10-conflict-pairs", diff, trap="R-R pairs and pairs on different items never conflict",
             hint="Two operations conflict if they are from different transactions, on the same item, and at least one is a write.", expl=f"{len(c)} conflicting pairs.")
    return nat(m, f"{show(S)}\n\nHow many pairs of operations in $S$ conflict?", len(c))


def recover(rng, diff, want):
    for _ in range(3000):
        S = rand_schedule(rng, n_txn=2, ops=2, items="AB", commits=True)
        if recoverability(S) == want and any(o == "R" for _, o, _ in S) and any(o == "W" for _, o, _ in S):
            break
    else:
        raise RuntimeError(want)
    m = meta(W, "recoverability", "recoverable and cascadeless schedules", "dw10-recoverable", diff,
             trap="recoverable only needs the writer to commit before the reader COMMITS; cascadeless needs it before the reader READS",
             hint="Find each read of an item last written by another uncommitted transaction; compare commit positions.",
             expl=f"The schedule is {want}. " + reads_expl(S))
    return mcq_fixed(m, f"{show(S)} ($C_i$ = commit of $T_i$)\n\nWhich statement is correct?", list(REC.values()), REC[want])


def reads_expl(S) -> str:
    commit = {t: i for i, (t, o, _) in enumerate(S) if o == "C"}
    last, notes = {}, []
    for i, (t, o, x) in enumerate(S):
        if o == "W":
            last[x] = t
        elif o == "R" and x in last and last[x] != t:
            w = last[x]
            notes.append(f"$R_{t}({x})$ reads $T_{w}$'s write " + ("after" if commit.get(w, 10 ** 9) < i else "before") + f" $C_{w}$, and $C_{w}$ comes "
                         + ("before" if commit.get(w, 10 ** 9) < commit.get(t, 10 ** 9) else "after") + f" $C_{t}$")
    return ("; ".join(notes) + ".") if notes else "No transaction reads a value written by another transaction."


def two_pl(rng, diff):
    cases = [
        ("$T_1$: lock-X(A), read(A), write(A), lock-X(B), unlock(A), read(B), write(B), unlock(B)", True, False),
        ("$T_1$: lock-X(A), read(A), write(A), unlock(A), lock-X(B), read(B), write(B), unlock(B)", False, False),
        ("$T_1$: lock-S(A), read(A), lock-X(B), read(B), write(B), commit, unlock(A), unlock(B)", True, True),
        ("$T_1$: lock-S(A), read(A), lock-X(B), unlock(A), read(B), write(B), commit, unlock(B)", True, True),
        ("$T_1$: lock-X(B), read(B), write(B), unlock(B), lock-S(A), read(A), unlock(A), commit", False, False),
        ("$T_1$: lock-X(A), lock-X(B), read(A), write(A), read(B), write(B), unlock(B), commit, unlock(A)", True, False),
    ]
    txt, is2pl, strict = draw(rng, cases)
    opts = ["Strict 2PL (hence 2PL)", "2PL but not strict 2PL", "Not 2PL"]
    good = opts[0] if strict else opts[1] if is2pl else opts[2]
    m = meta(W, "concurrency-control", "two-phase locking", "dw10-2pl", diff, trap="strict 2PL holds exclusive locks until commit; shared locks may be released earlier",
             hint="2PL: no lock after the first unlock. Strict 2PL: also every exclusive lock is held until commit.",
             expl=f"{good}: " + ("every lock comes before the first unlock" if is2pl else "a lock is requested after an unlock, which breaks the growing/shrinking rule")
                  + ("; every exclusive lock is released only after commit." if strict else "; an exclusive lock is released before commit." if is2pl else "."))
    return mcq_fixed(m, f"{txt}\n\nWhich description fits $T_1$?", opts, good)


def draw(rng, seq):
    c = rng.choice([x for x in seq if x not in _USED] or list(seq))
    _USED.append(c)
    return c


def deadlock(rng, diff):
    for _ in range(200):
        n = rng.choice([3, 4])
        edges = sorted({(a, b) for a in range(1, n + 1) for b in range(1, n + 1) if a != b and rng.random() < 0.3})
        if 2 <= len(edges) <= 5:
            break
    cyc = has_cycle(list(range(1, n + 1)), edges)
    m = meta(W, "concurrency-control", "deadlock detection", "dw10-deadlock", diff, trap="a deadlock needs a cycle, not just a transaction that waits",
             hint="A deadlock exists exactly when the wait-for graph has a cycle.", expl=f"Wait-for edges {edges_tex(edges)}: " + ("cycle, so deadlock." if cyc else "no cycle, so no deadlock."))
    return mcq_fixed(m, "In a wait-for graph, $T_i \\to T_j$ means $T_i$ waits for a lock held by $T_j$. The edges are " + edges_tex(edges) + ". Is the system deadlocked?",
                     ["Yes", "No"], "Yes" if cyc else "No")


ACID = [
    ("After a crash the bank's committed transfers are still recorded.", "Durability"),
    ("A transfer either debits and credits both accounts or does neither.", "Atomicity"),
    ("Two transfers running at the same time give the same result as if one ran after the other.", "Isolation"),
    ("The total of all balances is the same before and after a transfer between two accounts.", "Consistency"),
]


def acid_mcq(rng, diff):
    case, ans = draw(rng, ACID)
    m = meta(W, "acid-transactions", "ACID properties", "dw10-acid", diff, source=KNOW, hint="Match the guarantee to the property.", expl=f"{ans}.")
    return mcq_fixed(m, f"Which ACID property does this describe?\n\n> {case}", ["Atomicity", "Consistency", "Isolation", "Durability"], ans)


THEORY = [
    ("Every conflict-serializable schedule is view serializable.", True, "Conflict equivalence implies view equivalence."),
    ("Every view-serializable schedule is conflict serializable.", False, "Schedules with blind writes can be view- but not conflict-serializable."),
    ("Two-phase locking guarantees conflict serializability.", True, "Order transactions by their lock points."),
    ("Two-phase locking prevents deadlocks.", False, "2PL schedules can still deadlock."),
    ("A cascadeless schedule is always recoverable.", True, "Reading only committed data implies recoverability."),
    ("Every serial schedule is conflict serializable.", True, "It is conflict equivalent to itself."),
    ("In a wait-die scheme an older transaction requesting a lock held by a younger one is rolled back.", False, "In wait-die the older one waits; the younger one dies."),
    ("Strict two-phase locking produces cascadeless schedules.", True, "Exclusive locks are held until commit, so nobody reads uncommitted data."),
]


def theory_pq(rng, diff):
    free = [s for s in THEORY if s not in _USED]
    combos = [(a, b) for a in (True, False) for b in (True, False)
              if sum(s[1] == a for s in free) >= 1 and sum(s[1] == b for s in free) >= (2 if a == b else 1)]
    want = rng.choice(combos)
    p = rng.choice([s for s in free if s[1] == want[0]])
    q = rng.choice([s for s in free if s[1] == want[1] and s is not p])
    _USED.extend([p, q])
    m = meta(W, "serializability", "transaction facts", "dw10-theory-pq", diff, source=KNOW, hint="One counterexample makes a statement false.",
             expl=f"P is {'true' if p[1] else 'false'}: {p[2]} Q is {'true' if q[1] else 'false'}: {q[2]}")
    return mcq_fixed(m, f"- P: {p[0]}\n- Q: {q[0]}\n\nWhich option is correct?", PQ_OPTIONS, truth_label(p[1], q[1]))


def comp_group(rng):
    for _ in range(1000):
        S = rand_schedule(rng, n_txn=3, ops=3)
        E = precedence_graph(S)
        if 3 <= len(E) <= 5:
            break
    cs = conflict_serializable(S)
    orders = serial_orders(S)
    pm = meta(W, "serializability", "analysing one schedule", "dw10-comp-sched", "medium", hint="Build the precedence graph once and reuse it.", expl="Computed from S.")
    c1 = nat(meta(W, "serializability", "precedence graph", "dw10-comp-sched-a", "easy", hint="Same item, different transactions, at least one write.",
                  expl=f"Edges {edges_tex(E)}."), "How many edges does the precedence graph have?", len(E))
    c2 = mcq_fixed(meta(W, "serializability", "conflict serializability", "dw10-comp-sched-b", "medium", trap="look for a cycle",
                        hint="Acyclic means conflict serializable.", expl="Acyclic." if cs else "There is a cycle."),
                   "Is $S$ conflict serializable?", ["Yes", "No"], "Yes" if cs else "No")
    c3 = nat(meta(W, "serializability", "equivalent serial schedules", "dw10-comp-sched-c", "hard", hint="Count topological orders (0 if there is a cycle).",
                  expl=f"{len(orders)} order(s)."), "How many serial schedules are conflict equivalent to $S$? (Enter 0 if none.)", len(orders))
    return comprehension(pm, show(S), [c1, c2, c3])


def generate(rng: random.Random) -> list[dict]:
    _USED.clear()
    items = [
        prec_edges(rng, "easy"), prec_edges(rng, "medium"), conflict_ser(rng, "medium"), conflict_ser(rng, "hard"), serial_count(rng, "hard"),
        conflict_pairs(rng, "easy"), recover(rng, "medium", "recoverable"), recover(rng, "hard", "not recoverable"), recover(rng, "medium", "cascadeless"),
        two_pl(rng, "medium"), two_pl(rng, "hard"), deadlock(rng, "medium"), acid_mcq(rng, "easy"),
        theory_pq(rng, "medium"), theory_pq(rng, "easy"),
    ]
    items += comp_group(rng)
    return items
