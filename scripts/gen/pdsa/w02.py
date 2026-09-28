"""PDSA Week 2: Complexity, notations, sorting and searching (official title).
Radar: growth ordering, binary search iterations, insertion/selection sort counts, nested loops with halving,
recurrences. Counts are computed by instrumented runs; recurrences by direct evaluation."""
from __future__ import annotations

import math
import random

from scripts.gen.lib import comprehension, mcq, mcq_fixed, msq, nat
from scripts.gen.pdsa._util import Week, code_md, meta, near, run_py

W = 2
wk = Week(W)
L = math.log
N = 1e6  # compare ln f(N) at N = 10^6, where these functions are already in asymptotic order
FUNCS = [("\\log n", lambda n: L(L(n))), ("\\sqrt{n}", lambda n: 0.5 * L(n)), ("n", lambda n: L(n)), ("n \\log n", lambda n: L(n) + L(L(n))),
         ("n^2", lambda n: 2 * L(n)), ("n^3", lambda n: 3 * L(n)), ("2^n", lambda n: n * L(2)), ("n!", lambda n: math.lgamma(n + 1)),
         ("n^{\\log n}", lambda n: L(n) ** 2), ("(\\log n)^2", lambda n: 2 * L(L(n))), ("n^{1.5}", lambda n: 1.5 * L(n))]


def growth(rng, diff):
    fs = rng.sample(FUNCS, 5)
    order = sorted(fs, key=lambda f: f[1](N))
    good = ", ".join(f"${f[0]}$" for f in order)
    wrong = set()
    while len(wrong) < 3:
        p = order[:]
        i = rng.randrange(4)
        p[i], p[i + 1] = p[i + 1], p[i]
        wrong.add(", ".join(f"${f[0]}$" for f in p))
    m = meta(W, "asymptotics", "ordering growth rates", "p2-growth-order", diff, trap="any power of log n grows slower than any power of n; compare exponents, then bases",
             hint="Logs < polynomials (by exponent) < exponentials < factorial.", expl=f"Increasing order: {good}.")
    return mcq(m, "Arrange in **increasing** order of asymptotic growth: " + ", ".join(f"${f[0]}$" for f in fs) + ".", good, sorted(wrong), rng)


def bsearch(rng, diff):
    n = rng.choice([7, 15, 31, 50, 100, 127, 1000, 1024])
    ask = rng.choice(["worst", "key"])
    if ask == "worst":
        val = math.floor(math.log2(n)) + 1
        m = meta(W, "searching-sorting", "binary search iterations", "p2-bsearch-iters", diff, trap="worst case is floor(log2 n) + 1 probes",
                 hint="Each probe halves the remaining range.", expl=f"floor(log2 {n}) + 1 = {val}.")
        return nat(m, f"Binary search on a sorted list of {n} elements probes the middle element each time. What is the maximum number of probes for an unsuccessful search?", val)
    L = list(range(2, 2 * 16 + 1, 2))
    key = rng.choice(L)
    code = f"""def bsearch(L, k):
    lo, hi, probes = 0, len(L) - 1, 0
    while lo <= hi:
        mid = (lo + hi) // 2
        probes += 1
        if L[mid] == k:
            return probes
        if L[mid] < k:
            lo = mid + 1
        else:
            hi = mid - 1
    return probes

print(bsearch({L}, {key}))"""
    val = int(run_py(code))
    m = meta(W, "searching-sorting", "binary search iterations", "p2-bsearch-key", diff, hint="Track lo, hi and mid.", expl=f"It finds {key} after {val} probes.")
    return nat(m, f"{code_md(code)}\n\nWhat does this print?", val)


def sort_counts(rng, diff, algo):
    A = rng.sample(range(1, 30), rng.randint(6, 8))
    if algo == "insertion":
        inv = sum(1 for i in range(len(A)) for j in range(i + 1, len(A)) if A[i] > A[j])
        m = meta(W, "searching-sorting", "insertion sort swaps", "p2-insertion-sort", diff, trap="swaps = number of inversions",
                 hint="Each adjacent swap removes exactly one inversion.", expl=f"The list has {inv} inversions, so {inv} swaps.")
        return nat(m, f"Insertion sort (swapping adjacent elements) sorts {A} into ascending order. How many swaps does it make?", inv)
    n = len(A)
    val = n * (n - 1) // 2
    m = meta(W, "searching-sorting", "selection sort comparisons", "p2-selection-sort", diff, trap="selection sort makes n(n−1)/2 comparisons for ANY input",
             hint="Scan i compares n − 1 − i elements.", expl=f"{n}·{n - 1}/2 = {val}.")
    return nat(m, f"Selection sort sorts the list {A}. How many element comparisons does it make?", val)


def nested(rng, diff):
    n = rng.choice([16, 32, 64, 100])
    k = rng.choice([1, 2])
    code = f"""count = 0
n = {n}
for i in range(n):
    j = n
    while j > {k - 1 if k > 1 else 0}:
        count += 1
        j //= 2
print(count)"""
    val = int(run_py(code))
    m = meta(W, "asymptotics", "counting loop iterations", "p2-nested-loop", diff, trap="the halving loop runs floor(log2 n) + 1 times" if k == 1 else "stopping at j > 1 runs floor(log2 n) times",
             hint="Inner loop: how many halvings until j reaches the stop value?", expl=f"The inner loop runs {val // n} times for each of the {n} outer iterations: {n} × {val // n} = {val}.")
    return nat(m, f"{code_md(code)}\n\nWhat does this print?", val)


RECS = [
    ("T(n) = 2T(n/2) + n,\\ T(1) = 1", lambda n: n * (math.log2(n) + 1)),
    ("T(n) = T(n/2) + 1,\\ T(1) = 1", lambda n: math.log2(n) + 1),
    ("T(n) = 2T(n/2) + 1,\\ T(1) = 1", lambda n: 2 * n - 1),
    ("T(n) = T(n - 1) + n,\\ T(1) = 1", lambda n: n * (n + 1) / 2),
    ("T(n) = 4T(n/2) + n,\\ T(1) = 1", lambda n: 2 * n * n - n),
]


def recurrence(rng, diff):
    rec, f = wk.draw(rng, RECS)
    n = rng.choice([8, 16, 32, 64])

    def T(k):  # evaluate the recurrence literally
        if k == 1:
            return 1
        if "T(n - 1)" in rec:
            return T(k - 1) + k
        a = 4 if rec.startswith("T(n) = 4") else 2 if rec.startswith("T(n) = 2") else 1
        extra = k if rec.endswith("+ n,\\ T(1) = 1") else 1
        return a * T(k // 2) + extra
    val = T(n)
    assert val == round(f(n)), (rec, n)
    m = meta(W, "asymptotics", "recurrences", "p2-recurrence", diff, hint="Unroll the recurrence (n is a power of 2).", expl=f"Unrolling gives T({n}) = {val}.")
    return nat(m, f"Cost model for a divide-and-conquer style routine: ${rec}$ (n is a power of 2). Unroll it exactly: what number is $T({n})$?", val)


THEORY = [
    ("Merge sort runs in O(n log n) time on every input.", True, "T(n) = 2T(n/2) + O(n)."),
    ("Insertion sort takes O(n) time on an already sorted list.", True, "Each insertion stops after one comparison."),
    ("Binary search works on unsorted lists.", False, "It needs sorted input."),
    ("If f(n) = O(g(n)), then g(n) = O(f(n)).", False, "n = O(n²) but not the reverse."),
    ("Selection sort's number of comparisons does not depend on the input order.", True, "Always n(n−1)/2."),
    ("An algorithm with running time 2^n is polynomial time.", False, "Exponential time is not polynomial."),
]


def comp_group(rng):
    A = rng.sample(range(1, 40), 7)
    code = f"""def ins_count(seq):
    moves = checks = 0
    for k in range(1, len(seq)):
        pos = k
        while pos and seq[pos - 1] > seq[pos]:
            checks += 1
            seq[pos - 1], seq[pos] = seq[pos], seq[pos - 1]
            moves += 1
            pos -= 1
        checks += pos > 0
    return moves, checks

print(*ins_count({A}))"""
    s, c = map(int, run_py(code).split())
    pm = meta(W, "searching-sorting", "instrumented insertion sort", "p2-comp-sort", "medium", hint="Trace each insertion.", expl="Computed by running the code.")
    c1 = nat(meta(W, "searching-sorting", "insertion sort swaps", "p2-comp-sort-a", "medium", trap="swaps = inversions", hint="Count inversions.", expl=f"{s} swaps."),
             "What is the first number printed (moves)?", s)
    c2 = nat(meta(W, "searching-sorting", "insertion sort comparisons", "p2-comp-sort-b", "hard", hint="Swaps plus the comparisons that stop each insertion early.", expl=f"{c} comparisons."),
             "What is the second number printed (checks)?", c)
    c3 = mcq_fixed(meta(W, "searching-sorting", "insertion sort cases", "p2-comp-sort-c", "easy", hint="Which input needs no swaps?", expl="An already sorted list gives 0 swaps and n − 1 comparisons."),
                   "Which input of the same 7 values minimises the number of comparisons?", ["Sorted ascending", "Sorted descending", "Any order: the count is fixed"], "Sorted ascending")
    return comprehension(pm, code_md(code), [c1, c2, c3])


def generate(rng: random.Random) -> list[dict]:
    wk.used.clear()
    items = [growth(rng, "medium"), growth(rng, "hard"), bsearch(rng, "easy"), bsearch(rng, "medium"), sort_counts(rng, "medium", "insertion"),
             sort_counts(rng, "easy", "selection"), nested(rng, "medium"), nested(rng, "hard"), recurrence(rng, "medium"), recurrence(rng, "hard"), recurrence(rng, "medium"),
             wk.theory_pq(rng, "easy", THEORY, "searching-sorting", "sorting facts", "p2-theory-pq")]
    return items + comp_group(rng)
