"""PDSA Week 3: Arrays, lists, stacks, queues, hashing (official title; quicksort per the course notes).
Radar: linear-probing insertion orders (all three End Terms), quicksort first pivot / worst case, linked-list costs.
Answers come from simulating the structures."""
from __future__ import annotations

import itertools
import random

from scripts.gen.lib import comprehension, mcq, mcq_fixed, msq, nat
from scripts.gen.pdsa._util import KNOW, Week, code_md, meta, near, run_py

W = 3
wk = Week(W)


def probe_insert(keys, m):
    T = [None] * m
    for k in keys:
        i = k % m
        while T[i] is not None:
            i = (i + 1) % m
        T[i] = k
    return T


def table_md(T) -> str:
    return "| slot | " + " | ".join(str(i) for i in range(len(T))) + " |\n|" + "---|" * (len(T) + 1) + "\n| key | " + " | ".join("" if v is None else str(v) for v in T) + " |"


def probe_table(rng, diff):
    m = rng.choice([7, 10, 11])
    keys = rng.sample(range(10, 99), rng.randint(5, 6))
    T = probe_insert(keys, m)
    moved = [i for i, v in enumerate(T) if v is not None and v % m != i]
    slot = rng.choice(moved or [i for i, v in enumerate(T) if v is not None])
    m_ = meta(W, "hashing", "linear probing", "p3-probe-table", diff, trap="wrap around to slot 0 after the last slot",
              hint="h(k) = k mod m; on a collision try the next slot.", expl="Final table: " + ", ".join(f"{i}:{v}" for i, v in enumerate(T) if v is not None) + ".")
    return nat(m_, f"Keys {', '.join(map(str, keys))} are inserted in this order into an empty hash table of size {m} with $h(k) = k \\bmod {m}$ and linear probing. "
                   f"Which key ends up in slot {slot}?", T[slot])


def probe_orders(rng, diff):
    for _ in range(200):
        m = rng.choice([7, 10])
        keys = rng.sample(range(10, 60), 4)
        T = probe_insert(keys, m)
        orders = list(itertools.permutations(keys))
        ok = {o for o in orders if probe_insert(o, m) == T}
        if 1 < len(ok) < 24 and any(probe_insert(o, m) != T for o in orders):
            break
    good = rng.sample(sorted(ok), min(2, len(ok)))
    bad = rng.sample([o for o in orders if o not in ok], 4 - len(good))
    m_ = meta(W, "hashing", "possible insertion orders", "p3-probe-orders", diff, trap="a key sitting away from its home slot must come after the keys in the slots it skipped",
              hint="Replay each candidate order and compare the final table.", expl=f"{len(ok)} of the 24 orders produce this table.")
    return msq(m_, f"A hash table of size {m} uses $h(k) = k \\bmod {m}$ and linear probing. After inserting four keys into an empty table it looks like this:\n\n{table_md(T)}\n\n"
                   f"Select all insertion orders that produce exactly this table.", [(", ".join(map(str, o)), o in ok) for o in good + bad], rng)


def partition_first(A):
    p = A[0]
    return [x for x in A[1:] if x <= p] + [p] + [x for x in A[1:] if x > p]


def qs_pivot(rng, diff):
    """Which element could have been the first pivot? (the array after one partition is shown)"""
    for _ in range(300):
        B = partition_first(rng.sample(range(1, 40), 8))  # a real first partition (pivot = first element)
        # a value can be the pivot iff everything left is <= it and everything right is > it
        cand = [B[i] for i in range(len(B)) if all(x <= B[i] for x in B[:i]) and all(x > B[i] for x in B[i + 1:])]
        if 1 <= len(cand) <= 3 and any(0 < B.index(c) < len(B) - 1 for c in cand):
            break
    others = rng.sample([x for x in B if x not in cand], 4 - min(len(cand), 2))
    shown = cand[:2]
    m_ = meta(W, "quicksort", "which element was the pivot", "p3-quicksort-pivot", diff, trap="the pivot must be ≥ everything on its left and < everything on its right",
              hint="After partitioning, the pivot is in its final sorted position.", expl=f"Possible pivots: {', '.join(map(str, cand))}.")
    return msq(m_, f"After the first partitioning step of quicksort, the array is {B}. Select all values that could have been the pivot.", [(str(x), x in cand) for x in shown + others], rng)


def qs_worst(rng, diff):
    n = rng.choice([6, 8, 10, 12])
    kind = rng.choice(["sorted", "reverse"])
    A = list(range(1, n + 1)) if kind == "sorted" else list(range(n, 0, -1))
    code = f"""comps = 0
def qs(A):
    global comps
    if len(A) <= 1:
        return A
    p = A[0]
    comps += len(A) - 1
    return qs([x for x in A[1:] if x <= p]) + [p] + qs([x for x in A[1:] if x > p])

qs({A})
print(comps)"""
    val = int(run_py(code))
    m_ = meta(W, "quicksort", "quicksort worst case", "p3-quicksort-worst", diff, trap="first-element pivot on sorted (or reverse-sorted) input is the worst case",
              hint="Each partition of k elements makes k − 1 comparisons and peels off one element.", expl=f"{n}({n}−1)/2 = {val} comparisons.")
    return nat(m_, f"{code_md(code)}\n\nWhat does this print?", val)


def stack_queue(rng, diff):
    kind = rng.choice(["stack", "queue"])
    ops = []
    k = 1
    while "pop" not in ops[3:]:
        ops, k = [], 1
        for _ in range(9):
            if rng.random() < 0.6 or not ops or ops.count("pop") >= sum(1 for o in ops if o != "pop"):
                ops.append(k)
                k += 1
            else:
                ops.append("pop")
    code = f"""from collections import deque
s = deque()
out = []
for op in {ops}:
    if op == "pop":
        out.append(s.{'pop' if kind == 'stack' else 'popleft'}())
    else:
        s.append(op)
print(sum(out), len(s))"""
    a, b = map(int, run_py(code).split())
    m_ = meta(W, "linked-lists-stacks-queues", f"{kind} operations", "p3-stack-queue", diff, trap="a stack removes the newest item, a queue the oldest",
              hint=f"{'LIFO' if kind == 'stack' else 'FIFO'}: simulate each operation.", expl=f"Popped values sum to {a}; {b} items remain.")
    return nat(m_, f"{code_md(code)}\n\nWhat is the first number printed?", a)


COSTS = [("insert at the front of a singly linked list (head pointer only)", "O(1)"), ("delete the last node of a singly linked list (head pointer only)", "O(n)"),
         ("append at the end of a Python list (amortised)", "O(1)"), ("insert at index 0 of a Python list", "O(n)"), ("access the i-th element of a Python list", "O(1)"),
         ("access the i-th element of a singly linked list", "O(n)")]


def ll_cost(rng, diff):
    case, ans = wk.draw(rng, COSTS)
    m_ = meta(W, "linked-lists-stacks-queues", "costs of list operations", "p3-linked-list-cost", diff, source=KNOW, hint="Does the operation need to walk the list or shift elements?",
              expl=f"{ans}.")
    return mcq_fixed(m_, f"What is the time complexity to {case}?", ["O(1)", "O(log n)", "O(n)", "O(n log n)"], ans)


THEORY = [
    ("Quicksort with the first element as pivot takes O(n²) time on an already sorted list.", True, "Each partition peels off one element."),
    ("Merge sort sorts in place with O(1) extra space.", False, "Merging needs O(n) extra space."),
    ("With linear probing, deleting a key by simply emptying its slot can break later searches.", True, "Searches stop at the first empty slot; use tombstones."),
    ("A queue implemented with a Python list and `pop(0)` has O(1) dequeue.", False, "pop(0) shifts every element: O(n)."),
    ("Quicksort's average running time is O(n log n).", True, "Random pivots split well on average."),
    ("A stack can be used to check balanced parentheses.", True, "Push on open, pop on close."),
]


def comp_group(rng):
    m = 11
    keys = rng.sample(range(12, 99), 6)
    code = f"""T = [None] * {m}
probes = 0
for k in {keys}:
    i = k % {m}
    while T[i] is not None:
        probes += 1
        i = (i + 1) % {m}
    T[i] = k
print(probes, T.index({keys[-1]}))"""
    p, pos = map(int, run_py(code).split())
    load = round(len(keys) / m, 4)
    pm = meta(W, "hashing", "one linear-probing run", "p3-comp-hash", "medium", hint="Simulate insertion by insertion.", expl="Computed by running the code.")
    c1 = nat(meta(W, "hashing", "linear probing", "p3-comp-hash-a", "medium", hint="Count extra slots tried.", expl=f"{p} extra probes."), "What is the first number printed?", p)
    c2 = nat(meta(W, "hashing", "linear probing", "p3-comp-hash-b", "medium", trap="wrap around", hint="Where does the last key land?", expl=f"Slot {pos}."),
             "What is the second number printed?", pos)
    c3 = nat(meta(W, "hashing", "load factor", "p3-comp-hash-c", "easy", hint="keys / slots.", expl=f"{len(keys)}/{m} = {load}."),
             "What is the load factor after all insertions? (Decimal, 4 places.)", load, tolerance=0.001)
    return comprehension(pm, code_md(code), [c1, c2, c3])


def generate(rng: random.Random) -> list[dict]:
    wk.used.clear()
    items = [probe_table(rng, "easy"), probe_table(rng, "medium"), probe_orders(rng, "hard"), probe_orders(rng, "hard"), qs_pivot(rng, "medium"), qs_pivot(rng, "hard"),
             qs_worst(rng, "medium"), qs_worst(rng, "hard"), stack_queue(rng, "easy"), ll_cost(rng, "easy"), ll_cost(rng, "medium"),
             wk.theory_pq(rng, "easy", THEORY, "quicksort", "list and sorting facts", "p3-theory-pq")]
    return items + comp_group(rng) + [stack_queue(rng, "medium")]  # spare added after a W3 originality reject (appended so earlier items are unchanged)
