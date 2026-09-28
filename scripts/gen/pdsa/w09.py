"""PDSA Week 9: Dynamic programming (official title).
Radar: grid paths with blocked cells, longest common subsequence/substring, matrix-chain multiplication,
knapsack and edit distance. Every answer is computed by the DP table itself."""
from __future__ import annotations

import random
from functools import lru_cache

from scripts.gen.lib import comprehension, mcq, mcq_fixed, msq, nat
from scripts.gen.pdsa._util import KNOW, Week, meta, near

W = 9
wk = Week(W)


def grid_paths(rng, diff):
    while True:
        r, c = rng.randint(4, 6), rng.randint(4, 6)
        blocks = set()
        while len(blocks) < rng.randint(2, 3):
            cell = (rng.randint(0, r - 1), rng.randint(0, c - 1))
            if cell not in ((0, 0), (r - 1, c - 1)):
                blocks.add(cell)
        P = [[0] * c for _ in range(r)]
        for i in range(r):
            for j in range(c):
                if (i, j) in blocks:
                    continue
                P[i][j] = 1 if i == j == 0 else (P[i - 1][j] if i else 0) + (P[i][j - 1] if j else 0)
        if P[-1][-1] > 0:
            break
    bl = ", ".join(f"({a}, {b})" for a, b in sorted(blocks))
    m_ = meta(W, "dynamic-programming", "grid paths", "p9-grid-paths", diff, trap="a blocked cell contributes 0 paths, which also cuts off cells that can only be reached through it",
              hint="paths(i, j) = paths(i−1, j) + paths(i, j−1), and 0 on blocked cells.", expl=f"The DP table gives {P[-1][-1]} paths.")
    return nat(m_, f"A grid has {r} rows and {c} columns, cells (row, column) numbered from (0, 0). You move only right or down from (0, 0) to ({r - 1}, {c - 1}). "
                   f"Cells {bl} are blocked. How many paths are there?", P[-1][-1])


def lcs_len(a, b):
    T = [[0] * (len(b) + 1) for _ in range(len(a) + 1)]
    for i in range(len(a)):
        for j in range(len(b)):
            T[i + 1][j + 1] = T[i][j] + 1 if a[i] == b[j] else max(T[i][j + 1], T[i + 1][j])
    return T[-1][-1]


def substr_len(a, b):
    best = 0
    T = [[0] * (len(b) + 1) for _ in range(len(a) + 1)]
    for i in range(len(a)):
        for j in range(len(b)):
            if a[i] == b[j]:
                T[i + 1][j + 1] = T[i][j] + 1
                best = max(best, T[i + 1][j + 1])
    return best


def word(rng, n):
    return "".join(rng.choice("ABCDE") for _ in range(n))


def lcs(rng, diff, kind):
    while True:
        a, b = word(rng, rng.randint(7, 9)), word(rng, rng.randint(7, 9))
        if kind == "seq" and lcs_len(a, b) != substr_len(a, b) or kind == "str" and substr_len(a, b) >= 2:
            break
    if kind == "seq":
        val = lcs_len(a, b)
        m_ = meta(W, "dynamic-programming", "longest common subsequence", "p9-lcs", diff, trap="a subsequence need not be contiguous",
                  hint="LCS(i, j) = LCS(i−1, j−1) + 1 on a match, else max of dropping one character.", expl=f"LCS length {val} (longest common substring is only {substr_len(a, b)}).")
        return nat(m_, f"Take the strings {a} and {b}. Deleting characters (without reordering) from each, what is the longest string both can be turned into? Give its length.", val)
    val = substr_len(a, b)
    m_ = meta(W, "dynamic-programming", "longest common substring", "p9-lcsubstr", diff, trap="a substring must be contiguous, unlike a subsequence",
              hint="L(i, j) = L(i−1, j−1) + 1 on a match, else 0; take the maximum.", expl=f"Longest common substring length {val}; the LCS is {lcs_len(a, b)}.")
    return nat(m_, f"Take the strings {a} and {b}. What is the length of the longest block of consecutive characters that appears in both?", val)


def mcm(dims):
    n = len(dims) - 1

    @lru_cache(None)
    def c(i, j):
        if i == j:
            return 0
        return min(c(i, k) + c(k + 1, j) + dims[i] * dims[k + 1] * dims[j + 1] for k in range(i, j))
    return c(0, n - 1)


def matrix_chain(rng, diff):
    k = rng.randint(3, 4)
    dims = [rng.choice([2, 3, 4, 5, 6, 10, 12, 15, 20]) for _ in range(k + 1)]
    val = mcm(tuple(dims))
    left = 0
    rows = dims[0]
    for i in range(1, k):
        left += rows * dims[i] * dims[i + 1]
    names = [f"$A_{i + 1}$ ({dims[i]}×{dims[i + 1]})" for i in range(k)]
    m_ = meta(W, "dynamic-programming", "matrix-chain multiplication", "p9-matrix-chain", diff, trap="left-to-right order is not always the cheapest",
              hint="C(i, j) = min over k of C(i, k) + C(k+1, j) + p_{i−1} p_k p_j.", expl=f"Minimum {val} scalar multiplications (left to right costs {left}).")
    return nat(m_, f"Matrices {', '.join(names)} are multiplied. What is the minimum number of scalar multiplications needed?", val)


def knapsack(rng, diff):
    n = 5
    items = [(rng.randint(1, 6), rng.randint(3, 30)) for _ in range(n)]
    Wc = rng.randint(8, 12)
    best = [0] * (Wc + 1)
    for w, v in items:
        for c in range(Wc, w - 1, -1):
            best[c] = max(best[c], best[c - w] + v)
    table = ", ".join(f"({w}, {v})" for w, v in items)
    m_ = meta(W, "dynamic-programming", "0/1 knapsack", "p9-knapsack", diff, trap="each item can be taken at most once; greedy by value/weight can fail",
              hint="best(c) = max(best(c), best(c − w) + v), scanning capacities downward.", expl=f"Maximum value {best[Wc]}.")
    return nat(m_, f"Items as (weight, value): {table}. Knapsack capacity {Wc}; each item is taken at most once. What is the maximum total value?", best[Wc])


def edit(a, b):
    T = [[i + j if not i or not j else 0 for j in range(len(b) + 1)] for i in range(len(a) + 1)]
    for i in range(1, len(a) + 1):
        for j in range(1, len(b) + 1):
            T[i][j] = min(T[i - 1][j] + 1, T[i][j - 1] + 1, T[i - 1][j - 1] + (a[i - 1] != b[j - 1]))
    return T[-1][-1]


def edit_q(rng, diff):
    a, b = word(rng, rng.randint(5, 7)), word(rng, rng.randint(5, 7))
    val = edit(a, b)
    m_ = meta(W, "dynamic-programming", "edit distance", "p9-edit", diff, hint="E(i, j) = min(delete, insert, substitute-or-match).", expl=f"Edit distance {val}.")
    return nat(m_, f"Insertions, deletions and substitutions each cost 1. What is the edit distance from {a} to {b}?", val)


def lis_example(A, L):
    i = max(range(len(A)), key=lambda k: (L[k], -k))
    seq = [A[i]]
    while L[i] > 1:
        i = next(j for j in range(i) if A[j] < A[i] and L[j] == L[i] - 1)
        seq.append(A[i])
    return ", ".join(map(str, reversed(seq)))


def common_block(a, b):
    n = substr_len(a, b)
    return next(a[i:i + n] for i in range(len(a) - n + 1) if a[i:i + n] in b)


def lis_q(rng, diff):
    A = rng.sample(range(1, 40), 9)
    L = [1] * len(A)
    for i in range(len(A)):
        for j in range(i):
            if A[j] < A[i]:
                L[i] = max(L[i], L[j] + 1)
    m_ = meta(W, "dynamic-programming", "longest increasing subsequence", "p9-lis", diff, trap="the subsequence need not be contiguous",
              hint="L(i) = 1 + max L(j) over j < i with A[j] < A[i].", expl=f"LIS length {max(L)}, e.g. {lis_example(A, L)}.")
    return nat(m_, f"What is the length of the longest strictly increasing subsequence of {A}?", max(L))


THEORY = [
    ("Dynamic programming applies when subproblems overlap and optimal solutions have optimal substructure.", True, "Those are the two ingredients."),
    ("Memoization evaluates subproblems top-down; tabulation fills a table bottom-up.", True, "Same subproblems, different order."),
    ("The LCS of two strings of lengths m and n can be computed in O(mn) time.", True, "One table entry per pair of prefixes."),
    ("The 0/1 knapsack DP running in O(nW) time is polynomial in the input size.", False, "It is pseudo-polynomial: W is exponential in its bit length."),
    ("Naive recursive Fibonacci and memoized Fibonacci both make O(n) calls.", False, "The naive version makes exponentially many calls."),
    ("Matrix-chain DP tries every split point k between i and j.", True, "That is its recurrence."),
]


def comp_group(rng):
    while True:
        a, b = word(rng, 7), word(rng, 6)
        if lcs_len(a, b) != substr_len(a, b):
            break
    l, s, e = lcs_len(a, b), substr_len(a, b), edit(a, b)
    pm = meta(W, "dynamic-programming", "two strings, three tables", "p9-comp-str", "medium", hint="Fill each DP table.", expl="Computed by the DP tables.")
    shared = f"Let X = {a} and Y = {b}."
    c1 = nat(meta(W, "dynamic-programming", "longest common subsequence", "p9-comp-str-a", "medium", hint="LCS table.", expl=f"LCS {l}."), "Deleting characters (keeping order) from X and from Y, what is the longest string both can reach? Give its length.", l)
    c2 = nat(meta(W, "dynamic-programming", "longest common substring", "p9-comp-str-b", "medium", trap="contiguous only", hint="Reset to 0 on a mismatch.", expl=f"{s}: the block {common_block(a, b)} appears in both."),
             "Longest run of consecutive characters appearing in both X and Y: how long is it?", s)
    c3 = nat(meta(W, "dynamic-programming", "edit distance", "p9-comp-str-c", "hard", hint="Unit costs.", expl=f"Edit distance {e}."), "Edit distance from X to Y (unit costs)?", e)
    return comprehension(pm, shared, [c1, c2, c3])


def generate(rng: random.Random) -> list[dict]:
    wk.used.clear()
    items = [grid_paths(rng, "medium"), grid_paths(rng, "hard"), lcs(rng, "medium", "seq"), lcs(rng, "easy", "str"), matrix_chain(rng, "medium"), matrix_chain(rng, "hard"),
             knapsack(rng, "medium"), edit_q(rng, "hard"), lis_q(rng, "easy"), wk.theory_pq(rng, "easy", THEORY, "dynamic-programming", "DP facts", "p9-theory-pq"),
             wk.theory_pq(rng, "medium", THEORY, "dynamic-programming", "DP facts", "p9-theory-pq"), lcs(rng, "hard", "seq")]
    return items + comp_group(rng)
