"""DBMS Week 12: Query optimization and conclusion (official title).

Derived sub-topics: cost of selection | join algorithms (nested-loop, block nested-loop, merge, hash) |
external sort-merge | size estimation | equivalence rules and join ordering.
Costs use the textbook block-transfer formulas; the stem names the formula's inputs (outer relation, buffer size)
so the answer is a computation, not a convention guess.
"""
from __future__ import annotations

import math
import random

from scripts.gen.lib import comprehension, mcq, mcq_fixed, msq, nat
from scripts.gen.dbms._util import PQ_OPTIONS, meta, truth_label

W = 12
KNOW = "independent_solve_match"
_USED: list = []


def rel_params(rng):
    n_r = rng.choice([5000, 10000, 20000])
    n_s = rng.choice([400, 1000, 2500])
    f_r = rng.choice([20, 25, 50])
    f_s = rng.choice([10, 20, 25])
    return n_r, math.ceil(n_r / f_r), n_s, math.ceil(n_s / f_s)


def describe(n_r, b_r, n_s, b_s):
    return (f"Relation $r$ has {n_r:,} tuples in {b_r:,} blocks; relation $s$ has {n_s:,} tuples in {b_s:,} blocks.")


def join_cost(rng, diff, algo):
    n_r, b_r, n_s, b_s = rel_params(rng)
    M = rng.choice([12, 22, 52])
    if algo == "nl":
        val = n_r * b_s + b_r
        spec = "a tuple-at-a-time nested-loop join with $r$ as the outer relation, in the worst case (only one block of each relation fits in memory)"
        f = "$n_r \\cdot b_s + b_r$"
    elif algo == "bnl":
        val = b_r * b_s + b_r
        spec = "a block nested-loop join with $r$ as the outer relation, in the worst case (one block of each relation in memory)"
        f = "$b_r \\cdot b_s + b_r$"
    elif algo == "bnlM":
        val = math.ceil(b_r / (M - 2)) * b_s + b_r
        spec = f"a block nested-loop join with $r$ as the outer relation and {M} memory blocks (M - 2 blocks for the outer, one for the inner, one for output)"
        f = "$\\lceil b_r / (M-2) \\rceil \\cdot b_s + b_r$"
    elif algo == "merge":
        val = b_r + b_s
        spec = "a merge join, both relations already sorted on the join attribute"
        f = "$b_r + b_s$"
    else:
        val = 3 * (b_r + b_s)
        spec = "a hash join with no recursive partitioning (ignore partially filled blocks)"
        f = "$3(b_r + b_s)$"
    m = meta(W, "join-algorithms", "join cost", f"dw12-join-cost-{algo}", diff, trap={"nl": "tuple-at-a-time uses n_r, not b_r", "bnl": "block nested loop uses b_r, not n_r",
                                                                                         "bnlM": "M - 2 blocks for the outer relation", "merge": None, "hash": "partitioning reads and writes both relations once"}[algo],
             hint="Count block transfers only.", expl=f"{f} = {val:,} block transfers.")
    return nat(m, f"{describe(n_r, b_r, n_s, b_s)} How many block transfers are needed to compute $r \\bowtie s$ using {spec}? Count block transfers only.", val)


def sort_q(rng, diff, ask):
    b = rng.choice([1000, 5000, 12000, 40000, 100000])
    M = rng.choice([11, 21, 51, 101])
    runs = math.ceil(b / M)
    passes = _passes(runs, M - 1)
    if ask == "runs":
        m = meta(W, "query-processing-cost", "external sort-merge", "dw12-sort-runs", diff, hint="Each initial run fills memory: ceil(b / M).", expl=f"ceil({b}/{M}) = {runs} runs.")
        return nat(m, f"A relation of {b:,} blocks is sorted by external sort-merge with {M} memory blocks. How many sorted runs does the run-creation phase produce?", runs)
    m = meta(W, "query-processing-cost", "external sort-merge", "dw12-sort-passes", diff, trap="each merge pass merges M - 1 runs (one block is kept for output)",
             hint="Runs = ceil(b / M); each merge pass divides the number of runs by M - 1 (rounding up) until one run remains.",
             expl=f"{runs} runs; merging {M - 1} at a time needs {passes} pass(es).")
    return nat(m, f"A relation of {b:,} blocks is sorted by external sort-merge with {M} memory blocks; each merge pass merges up to M - 1 runs. How many **merge passes** are needed?", passes)


def _passes(runs, k):
    p = 0
    while runs > 1:
        runs = math.ceil(runs / k)
        p += 1
    return p


def selection_est(rng, diff):
    n = rng.choice([10000, 24000, 60000])
    V = rng.choice([v for v in (4, 8, 12, 25, 50) if n % v == 0])  # exact estimate, no rounding question
    val = n / V
    m = meta(W, "query-optimization", "selection size estimate", "dw12-sel-est", diff, hint="Assume uniform values: $n_r / V(A, r)$.", expl=f"{n:,} / {V} = {val:g}.")
    return nat(m, f"Relation $r$ has {n:,} tuples and attribute $A$ has $V(A, r) = {V}$ distinct values, uniformly distributed. Estimate the number of tuples in $\\sigma_{{A = a}}(r)$.", val, tolerance=0.5)


def join_est(rng, diff):
    n_r, n_s = rng.choice([1000, 5000, 20000]), rng.choice([2000, 4000, 10000])
    Vr, Vs = rng.choice([50, 100, 200, 500]), rng.choice([50, 100, 250, 400])
    val = n_r * n_s / max(Vr, Vs)
    m = meta(W, "query-optimization", "join size estimate", "dw12-join-est", diff, trap="divide by the LARGER number of distinct values",
             hint="$n_r \\cdot n_s / \\max(V(A, r), V(A, s))$.", expl=f"{n_r:,} × {n_s:,} / {max(Vr, Vs)} = {val:g}.")
    return nat(m, f"$n_r = {n_r:,}$, $n_s = {n_s:,}$, $V(A, r) = {Vr}$ and $V(A, s) = {Vs}$, where $A$ is the only common attribute and neither side's $A$ is a key. "
                  f"Using the standard estimate, how many tuples does $r \\bowtie s$ have?", val, tolerance=0.5)


def best_outer(rng, diff):
    n_r, b_r, n_s, b_s = rel_params(rng)
    a = b_r * b_s + b_r
    b = b_r * b_s + b_s
    good = "$s$ as the outer relation" if b < a else "$r$ as the outer relation" if a < b else "Both need the same number"
    m = meta(W, "join-algorithms", "choosing the outer relation", "dw12-best-outer", diff, trap="the smaller relation should be the outer one",
             hint="Worst-case block nested loop: $b_{outer} \\cdot b_{inner} + b_{outer}$.", expl=f"r outer: {a:,}; s outer: {b:,}. Choose {good.replace('$', '')}.")
    return mcq_fixed(m, f"{describe(n_r, b_r, n_s, b_s)} For a worst-case block nested-loop join, which choice needs fewer block transfers?",
                     ["$r$ as the outer relation", "$s$ as the outer relation", "Both need the same number"], good)


EQUIV = [
    ("$\\sigma_{\\theta_1 \\wedge \\theta_2}(E) = \\sigma_{\\theta_1}(\\sigma_{\\theta_2}(E))$", True),
    ("$\\sigma_{\\theta}(E_1 \\bowtie E_2) = \\sigma_{\\theta}(E_1) \\bowtie E_2$ when $\\theta$ uses only attributes of $E_1$", True),
    ("$E_1 - E_2 = E_2 - E_1$", False),
    ("$\\pi_{L_1}(\\pi_{L_2}(E)) = \\pi_{L_1}(E)$ when $L_1 \\subseteq L_2$", True),
    ("$\\pi_{L}(E_1 - E_2) = \\pi_{L}(E_1) - \\pi_{L}(E_2)$ for every $L$", False),
    ("$E_1 \\bowtie E_2 = E_2 \\bowtie E_1$ (up to column order)", True),
    ("$\\sigma_{\\theta}(E_1 \\cup E_2) = \\sigma_{\\theta}(E_1) \\cup \\sigma_{\\theta}(E_2)$", True),
    ("$\\sigma_{\\theta_1 \\vee \\theta_2}(E) = \\sigma_{\\theta_1}(\\sigma_{\\theta_2}(E))$", False),
]


def equiv_msq(rng, diff):
    chosen = rng.sample(EQUIV, 4)
    if all(v for _, v in chosen) or not any(v for _, v in chosen):
        return equiv_msq(rng, diff)
    m = meta(W, "query-optimization", "equivalence rules", "dw12-equiv", diff, source=KNOW, trap="projection does not distribute over set difference",
             hint="Try a tiny counterexample for each rule.", expl="Valid: " + "; ".join(t for t, v in chosen if v) + ".")
    return msq(m, "Select all equivalences that hold for all relations (set semantics).", chosen, rng)


THEORY = [
    ("Pushing selections below joins usually reduces the size of intermediate results.", True, "Fewer tuples reach the join."),
    ("Merge join can be used for any join condition, including $r.A < s.B$ with arbitrary data.", False, "Merge join needs an equi-join (or natural join)."),
    ("Hash join can be used only for equi-joins and natural joins.", True, "Hashing matches equal values only."),
    ("A materialized evaluation writes intermediate results to disk, while pipelining passes tuples directly to the next operator.", True, "That is the difference."),
    ("The optimizer always finds the cheapest possible plan.", False, "It uses estimates and heuristics; the search space is huge."),
    ("An index nested-loop join needs an index on the inner relation's join attribute.", True, "The index replaces the inner scan."),
    ("An equality selection on the key of a primary B+ tree index costs about (number of tree levels + 1) block reads.", True, "One read per level, then one data block."),
    ("Join is not associative, so $(r \\bowtie s) \\bowtie t$ may differ from $r \\bowtie (s \\bowtie t)$ for natural joins.", False, "Natural join is associative."),
]


def theory_pq(rng, diff):
    free = [s for s in THEORY if s not in _USED]
    combos = [(a, b) for a in (True, False) for b in (True, False)
              if sum(s[1] == a for s in free) >= 1 and sum(s[1] == b for s in free) >= (2 if a == b else 1)]
    want = rng.choice(combos)
    p = rng.choice([s for s in free if s[1] == want[0]])
    q = rng.choice([s for s in free if s[1] == want[1] and s is not p])
    _USED.extend([p, q])
    m = meta(W, "query-optimization", "query processing facts", "dw12-theory-pq", diff, source=KNOW, hint="One counterexample makes a statement false.",
             expl=f"P is {'true' if p[1] else 'false'}: {p[2]} Q is {'true' if q[1] else 'false'}: {q[2]}")
    return mcq_fixed(m, f"- P: {p[0]}\n- Q: {q[0]}\n\nWhich option is correct?", PQ_OPTIONS, truth_label(p[1], q[1]))


def comp_group(rng):
    n_r, b_r, n_s, b_s = rel_params(rng)
    M = rng.choice([12, 22])
    bnl = math.ceil(b_r / (M - 2)) * b_s + b_r
    merge = b_r + b_s
    hashj = 3 * (b_r + b_s)
    pm = meta(W, "join-algorithms", "comparing join algorithms", "dw12-comp-cost", "medium", hint="Block transfers only.", expl="Computed from the stated formulas.")
    shared = describe(n_r, b_r, n_s, b_s) + f" There are {M} memory blocks. Count block transfers only."
    c1 = nat(meta(W, "join-algorithms", "join cost", "dw12-comp-cost-a", "medium", trap="M - 2 blocks for the outer", hint="$\\lceil b_r/(M-2) \\rceil b_s + b_r$.",
                  expl=f"ceil({b_r}/{M - 2}) × {b_s} + {b_r} = {math.ceil(b_r / (M - 2))} × {b_s} + {b_r} = {bnl:,}."), "Block nested-loop join, $r$ as the outer relation, M - 2 blocks for the outer: how many block transfers?", bnl)
    c2 = nat(meta(W, "join-algorithms", "join cost", "dw12-comp-cost-b", "easy", hint="$b_r + b_s$.", expl=f"Each relation is read once: {b_r} + {b_s} = {merge:,}."),
             "Merge join, both relations already sorted on the join attribute: how many block transfers?", merge)
    c3 = nat(meta(W, "join-algorithms", "join cost", "dw12-comp-cost-c", "easy", hint="$3(b_r + b_s)$.",
                  expl=f"Partitioning reads and writes both relations, the build/probe phase reads them again: 3 × ({b_r} + {b_s}) = {hashj:,} (the small cost of partly filled partitions is ignored)."),
             "Hash join without recursive partitioning (ignore partly filled blocks): how many block transfers?", hashj)
    return comprehension(pm, shared, [c1, c2, c3])


def generate(rng: random.Random) -> list[dict]:
    _USED.clear()
    items = [
        join_cost(rng, "easy", "nl"), join_cost(rng, "medium", "bnl"), join_cost(rng, "hard", "bnlM"), join_cost(rng, "easy", "hash"),
        sort_q(rng, "easy", "runs"), sort_q(rng, "hard", "passes"), selection_est(rng, "easy"), join_est(rng, "medium"), best_outer(rng, "medium"),
        equiv_msq(rng, "hard"), equiv_msq(rng, "medium"), theory_pq(rng, "medium"), theory_pq(rng, "easy"), theory_pq(rng, "hard"),
    ]
    items += comp_group(rng)
    return items
