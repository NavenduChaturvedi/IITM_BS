"""PDSA Week 8: Divide and conquer (official title).
Radar: master-theorem classification, counting inversions, merge steps, median of medians, Karatsuba counts.
Master-theorem answers come from comparing log_b a with d; counts come from instrumented runs."""
from __future__ import annotations

import math
import random

from scripts.gen.lib import comprehension, mcq, mcq_fixed, msq, nat
from scripts.gen.pdsa._util import KNOW, Week, code_md, meta, near, run_py

W = 8
wk = Week(W)

CASES = [(2, 2, 1), (4, 2, 1), (8, 2, 2), (3, 2, 1), (1, 2, 1), (2, 2, 2), (9, 3, 1), (9, 3, 2), (4, 2, 2), (7, 2, 2), (2, 4, 1), (16, 4, 2), (3, 3, 0)]


def poly(e):
    return "1" if e == 0 else "n" if e == 1 else f"n^{{{e}}}"


def master_ans(a, b, d):
    c = math.log(a, b)
    ci = int(round(c)) if abs(c - round(c)) < 1e-9 else None
    if ci == d:
        return f"\\Theta({poly(d)} \\log n)" if d else "\\Theta(\\log n)"
    if c > d:
        return f"\\Theta({poly(ci)})" if ci is not None else f"\\Theta(n^{{\\log_{b} {a}}})"
    return f"\\Theta({poly(d)})"


def master(rng, diff):
    a, b, d = wk.draw(rng, CASES)
    good = master_ans(a, b, d)
    c = math.log(a, b)
    pool = {f"\\Theta({poly(d)})", f"\\Theta({poly(d)} \\log n)" if d else "\\Theta(\\log n)", "\\Theta(n^{2})", "\\Theta(n \\log n)", "\\Theta(n^{3})", "\\Theta(n)", "\\Theta(n^{2} \\log n)"}
    if abs(c - round(c)) > 1e-9:
        pool.add(f"\\Theta(n^{{\\log_{b} {a}}})")
    wrong = rng.sample(sorted(pool - {good}), 3)
    f = "1" if d == 0 else "n" if d == 1 else f"n^{d}"
    m_ = meta(W, "divide-conquer", "master theorem", "p8-master", diff, trap="compare log_b a with the exponent of the extra work; equal means an extra log factor",
              hint="Compare n^(log_b a) with the cost of the combine step.", expl=f"log_{b} {a} = {round(c, 3)} vs d = {d}, so T(n) = ${good}$.")
    return mcq(m_, f"A recursive routine's cost obeys $T(n) = {a if a > 1 else ''}T(n/{b}) + {f}$. Which tight bound does it grow as?", f"${good}$", [f"${w}$" for w in wrong], rng)


def inversions(rng, diff):
    A = rng.sample(range(1, 50), rng.randint(7, 9))
    val = sum(1 for i in range(len(A)) for j in range(i + 1, len(A)) if A[i] > A[j])
    m_ = meta(W, "divide-conquer", "counting inversions", "p8-inversions", diff, trap="count pairs i < j with A[i] > A[j], not adjacent swaps only",
              hint="Merge-sort counting: when a right-half element is copied first, add the number of elements left in the left half.", expl=f"{val} inversions.")
    return nat(m_, f"How many inversions does the list {A} have?", val)


def merge_comps(rng, diff):
    n = rng.randint(4, 6)
    both = sorted(rng.sample(range(1, 60), 2 * n))
    L = sorted(rng.sample(both, n))
    R = sorted(set(both) - set(L))
    i = j = c = 0
    while i < len(L) and j < len(R):
        c += 1
        if L[i] <= R[j]:
            i += 1
        else:
            j += 1
    m_ = meta(W, "divide-conquer", "merge step", "p8-merge-comps", diff, trap="comparisons stop as soon as one list runs out",
              hint="Each comparison outputs one element; stop when a list is empty.", expl=f"{c} comparisons.")
    return nat(m_, f"The merge step of merge sort combines the sorted lists {L} and {R}. How many element comparisons does it make?", c)


def mom(rng, diff):
    A = rng.sample(range(1, 99), rng.choice([15, 20, 25]))
    groups = [A[i:i + 5] for i in range(0, len(A), 5)]
    meds = [sorted(g)[2] for g in groups]
    val = sorted(meds)[(len(meds) - 1) // 2]
    m_ = meta(W, "divide-conquer", "median of medians", "p8-median-of-medians", diff, trap="take groups of 5 in the given order; the median of medians is not the true median",
              hint="Split into consecutive groups of 5, take each group's median, then the (lower) median of those.", expl=f"Group medians {meds}; their median {val}.")
    return nat(m_, f"The list {A} is split into consecutive groups of 5 in the given order. What is the median of the group medians (lower median if there is an even number)?", val)


def karatsuba(rng, diff):
    k = rng.randint(2, 5)
    n = 2 ** k
    kind = rng.choice(["kara", "naive"])
    val = 3 ** k if kind == "kara" else 4 ** k
    m_ = meta(W, "divide-conquer", "multiplication recurrences", "p8-karatsuba", diff, trap="Karatsuba makes 3 recursive multiplications, the plain split makes 4",
              hint=f"Each level multiplies the count by {3 if kind == 'kara' else 4}; there are log2 n levels.", expl=f"{3 if kind == 'kara' else 4}^{k} = {val}.")
    how = "Karatsuba's algorithm (3 half-size products per step)" if kind == "kara" else "the plain divide-and-conquer method (4 half-size products per step)"
    return nat(m_, f"Two {n}-digit numbers are multiplied with {how}, recursing down to single digits. How many single-digit multiplications are made?", val)


def rec_tree(rng, diff):
    a, b = rng.choice([(2, 2), (3, 2), (4, 2), (3, 3), (9, 3)])
    k = rng.randint(3, 5)
    n = b ** k
    val = a ** k
    m_ = meta(W, "divide-conquer", "recursion trees", "p8-rec-tree", diff, hint="Depth is log_b n; each level has a times as many nodes.", expl=f"{a}^{k} = {val} leaves.")
    return nat(m_, f"For $T(n) = {a}T(n/{b}) + n$ with $T(1)$ a base case and $n = {n}$, how many leaves (calls with n = 1) does the recursion tree have?", val)


THEORY = [
    ("Merge sort can count inversions in O(n log n) time.", True, "Count split inversions during each merge."),
    ("The median-of-medians selection algorithm runs in worst-case O(n) time.", True, "T(n) ≤ T(n/5) + T(7n/10) + O(n)."),
    ("Karatsuba multiplies two n-digit numbers in O(n²) time.", False, "O(n^{log2 3}) ≈ O(n^1.59)."),
    ("The closest pair of points in the plane can be found in O(n log n) time.", True, "Divide by x, check a strip."),
    ("Binary search is a divide-and-conquer algorithm with recurrence T(n) = 2T(n/2) + 1.", False, "It recurses on one half: T(n) = T(n/2) + 1."),
    ("Quickselect has worst-case O(n) time with a random pivot.", False, "Expected O(n); worst case O(n²)."),
]


def comp_group(rng):
    A = rng.sample(range(1, 40), 8)
    code = f"""def sort_count(A):
    if len(A) < 2:
        return A, 0
    mid = len(A) // 2
    left, x = sort_count(A[:mid])
    right, y = sort_count(A[mid:])
    out, i, j, z = [], 0, 0, 0
    while i < len(left) and j < len(right):
        if left[i] <= right[j]:
            out.append(left[i]); i += 1
        else:
            out.append(right[j]); j += 1
            z += len(left) - i
    out += left[i:] + right[j:]
    return out, x + y + z

print(sort_count({A})[1])"""
    inv = int(run_py(code))
    top = sum(1 for a in A[:4] for b in A[4:] if a > b)
    pm = meta(W, "divide-conquer", "merge-sort inversion counter", "p8-comp-inv", "medium", hint="Trace the recursion.", expl="Computed by running the code.")
    c1 = nat(meta(W, "divide-conquer", "counting inversions", "p8-comp-inv-a", "medium", hint="Count pairs i < j with A[i] > A[j].", expl=f"{inv}."), "What does this print?", inv)
    c2 = nat(meta(W, "divide-conquer", "split inversions", "p8-comp-inv-b", "hard", trap="only pairs with one element in each half", hint="Pairs (a in first 4, b in last 4) with a > b.",
                  expl=f"{top} split inversions."), "In the top-level call, what is the value of z after the while loop ends?", top)
    c3 = mcq_fixed(meta(W, "divide-conquer", "running time", "p8-comp-inv-c", "easy", hint="T(n) = 2T(n/2) + O(n).", expl="O(n log n)."),
                   "Asymptotically, how long does sort_count take on n items?", ["linear", "n times log n", "quadratic", "logarithmic"], "n times log n")
    return comprehension(pm, code_md(code), [c1, c2, c3])


def generate(rng: random.Random) -> list[dict]:
    wk.used.clear()
    items = [master(rng, "medium"), master(rng, "medium"), master(rng, "hard"), inversions(rng, "easy"), inversions(rng, "medium"), merge_comps(rng, "medium"), merge_comps(rng, "hard"),
             mom(rng, "hard"), karatsuba(rng, "medium"), rec_tree(rng, "medium"), wk.theory_pq(rng, "easy", THEORY, "divide-conquer", "divide and conquer facts", "p8-theory-pq"),
             wk.theory_pq(rng, "medium", THEORY, "divide-conquer", "divide and conquer facts", "p8-theory-pq")]
    return items + comp_group(rng)
