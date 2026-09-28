"""Stats 2 Week 2: Independence and functions of random variables (taxonomy week title; derived).

Sub-topics: independence of discrete random variables | PMF of a function g(X) | sums of independent random
variables (convolution; Binomial and Poisson sums) | max / min of independent random variables.
All answers are exact: PMFs are convolved/enumerated with fractions; Poisson answers use exact e^-lambda terms.
"""
from __future__ import annotations

import math
import random
from fractions import Fraction as Fr

from scripts.gen.lib import comprehension, mcq, mcq_fixed, msq, nat
from scripts.gen.stats2._util import KNOW, Week, dec, ftex, meta

W = 2
wk = Week(W)


def pmf_md(name, pmf) -> str:
    return (f"| ${name}$ | " + " | ".join(f"${k}$" for k in sorted(pmf)) + " |\n|" + "---|" * (len(pmf) + 1) + "\n"
            f"| $P$ | " + " | ".join(f"${ftex(pmf[k])}$" for k in sorted(pmf)) + " |")


def rand_pmf(rng, support, denom=None):
    denom = denom or rng.choice([6, 8, 10, 12])
    while True:
        cuts = sorted(rng.sample(range(1, denom), len(support) - 1))
        parts = [b - a for a, b in zip([0] + cuts, cuts + [denom])]
        if all(parts):
            return {s: Fr(p, denom) for s, p in zip(support, parts)}


def conv(p, q):
    out: dict = {}
    for a, pa in p.items():
        for b, qb in q.items():
            out[a + b] = out.get(a + b, 0) + pa * qb
    return out


def sum_pmf(rng, diff):
    p = rand_pmf(rng, [0, 1, 2])
    q = rand_pmf(rng, [0, 1, 2]) if rng.random() < 0.5 else dict(p)
    s = conv(p, q)
    k = rng.choice([1, 2, 3])
    m = meta(W, "sum-of-independent-rvs", "PMF of a sum (convolution)", "s2w2-sum-pmf", diff, trap="add over EVERY pair (x, y) with x + y = k",
             hint="$P(X + Y = k) = \\sum_x P(X = x) P(Y = k - x)$ for independent X, Y.", expl=f"$P(X + Y = {k}) = {ftex(s[k])} \\approx {dec(s[k])}$.")
    same = " (same distribution)" if p == q else ""
    return nat(m, f"$X$ and $Y$ are independent{same}.\n\n{pmf_md('X', p)}\n\n{pmf_md('Y', q)}\n\nFind $P(X + Y = {k})$. (Decimal, 4 places.)", dec(s[k]), tolerance=0.001)


def func_pmf(rng, diff):
    support = [-2, -1, 0, 1, 2]
    p = rand_pmf(rng, support, rng.choice([10, 12, 16]))
    g, gname = rng.choice([(lambda x: x * x, "X^2"), (lambda x: abs(x), "|X|"), (lambda x: 2 * x + 1, "2X + 1"), (lambda x: min(x, 0), "\\min(X, 0)")])
    out: dict = {}
    for x, px in p.items():
        out[g(x)] = out.get(g(x), 0) + px
    v = rng.choice(sorted(out))
    m = meta(W, "functions-of-discrete-rv", "PMF of g(X)", "s2w2-func-pmf", diff, trap="several x values can map to the same g(x)",
             hint="$P(g(X) = v) = \\sum_{x: g(x) = v} P(X = x)$.", expl=f"$P({gname} = {v}) = {ftex(out[v])} \\approx {dec(out[v])}$.")
    return nat(m, f"{pmf_md('X', p)}\n\nLet $Y = {gname}$. Find $P(Y = {v})$. (Decimal, 4 places.)", dec(out[v]), tolerance=0.001)


def maxmin(rng, diff):
    kind = wk.draw(rng, ["max-le", "max-eq", "min-ge", "min-eq"])
    n, faces = wk.draw(rng, [(2, 4), (2, 6), (3, 4), (3, 6)])  # different dice for each item
    k = rng.randint(2, faces - 1)
    le = lambda j: Fr(j, faces) ** n  # P(max <= j)
    ge = lambda j: Fr(faces - j + 1, faces) ** n  # P(min >= j)
    val = {"max-le": le(k), "max-eq": le(k) - le(k - 1), "min-ge": ge(k), "min-eq": ge(k) - ge(k + 1)}[kind]
    what = {"max-le": f"\\max \\le {k}", "max-eq": f"\\max = {k}", "min-ge": f"\\min \\ge {k}", "min-eq": f"\\min = {k}"}[kind]
    m = meta(W, "independence-of-rvs", "max and min of independent variables", "s2w2-maxmin", diff,
             trap="P(max = k) = P(max ≤ k) − P(max ≤ k − 1)" if "eq" in kind else "max ≤ k means EVERY value is ≤ k",
             hint="$P(\\max \\le k) = \\prod P(X_i \\le k)$ and $P(\\min \\ge k) = \\prod P(X_i \\ge k)$ for independent $X_i$.",
             expl=f"$P({what}) = {ftex(val)} \\approx {dec(val)}$.")
    return nat(m, f"{n} fair {faces}-sided dice (faces 1 to {faces}) are rolled independently. Find $P({what})$ of the numbers shown. (Decimal, 4 places.)", dec(val), tolerance=0.001)


def binom_sum(rng, diff):
    n1, n2 = rng.randint(2, 5), rng.randint(2, 5)
    p = rng.choice([Fr(1, 2), Fr(1, 3), Fr(1, 4)])
    n = n1 + n2
    k = rng.randint(1, n - 1)
    val = math.comb(n, k) * p ** k * (1 - p) ** (n - k)
    m = meta(W, "sum-of-independent-rvs", "sum of binomials", "s2w2-binom-sum", diff, trap="the sum is Binomial only because p is the same",
             hint="If $X \\sim Bin(n_1, p)$ and $Y \\sim Bin(n_2, p)$ are independent, then $X + Y \\sim Bin(n_1 + n_2, p)$.",
             expl=f"$X + Y \\sim Bin({n}, {ftex(p)})$; $P(X + Y = {k}) = \\binom{{{n}}}{{{k}}} ({ftex(p)})^{{{k}}} ({ftex(1 - p)})^{{{n - k}}} \\approx {dec(val)}$.")
    return nat(m, f"$X \\sim \\text{{Binomial}}({n1}, {ftex(p)})$ and $Y \\sim \\text{{Binomial}}({n2}, {ftex(p)})$ are independent. Find $P(X + Y = {k})$. (Decimal, 4 places.)",
               dec(val), tolerance=0.001)


def poisson_sum(rng, diff):
    l1, l2 = rng.choice([1, 2, 3]), rng.choice([1, 2, 0.5])
    lam = l1 + l2
    k = rng.randint(0, 4)
    val = math.exp(-lam) * lam ** k / math.factorial(k)
    m = meta(W, "sum-of-independent-rvs", "sum of Poissons", "s2w2-poisson-sum", diff, trap="add the rates, not the probabilities",
             hint="Independent Poisson($\\lambda_1$) + Poisson($\\lambda_2$) is Poisson($\\lambda_1 + \\lambda_2$).",
             expl=f"$X + Y \\sim Poisson({lam:g})$; $P(X + Y = {k}) = e^{{-{lam:g}}} {lam:g}^{{{k}}}/{k}! \\approx {val:.4f}$.")
    return nat(m, f"$X \\sim \\text{{Poisson}}({l1:g})$ and $Y \\sim \\text{{Poisson}}({l2:g})$ are independent. Find $P(X + Y = {k})$. (Decimal, 4 places.)", round(val, 4), tolerance=0.001)


def indep_check(rng, diff):
    cases = [
        ("A fair die is rolled once. $X$ = 1 if the result is even, else 0; $Y$ = 1 if the result is at most 3, else 0.", False,
         "$P(X = 1, Y = 1) = P(\\{2\\}) = \\frac{1}{6}$ but $P(X = 1)P(Y = 1) = \\frac{1}{2} \\cdot \\frac{1}{2} = \\frac{1}{4}$."),
        ("A fair die is rolled once. $X$ = 1 if the result is even, else 0; $Y$ = 1 if the result is at most 2, else 0.", True,
         "$P(X = 1, Y = 1) = P(\\{2\\}) = \\frac{1}{6} = \\frac{1}{2} \\cdot \\frac{1}{3}$, and the other three cells also factor."),
        ("Two fair coins are tossed. $X$ = number of heads on coin 1; $Y$ = number of heads on coin 2.", True, "Separate coins: every cell is $\\frac{1}{4} = \\frac{1}{2} \\cdot \\frac{1}{2}$."),
        ("Two fair coins are tossed. $X$ = total number of heads; $Y$ = number of heads on coin 1.", False,
         "$P(X = 0, Y = 1) = 0$ but $P(X = 0)P(Y = 1) = \\frac{1}{4} \\cdot \\frac{1}{2} = \\frac{1}{8}$."),
    ]
    desc, ind, why = wk.draw(rng, cases)
    m = meta(W, "independence-of-rvs", "checking independence", "s2w2-indep", diff, trap="check the product rule on the actual outcomes",
             hint="Check whether $P(X = x, Y = y) = P(X = x) P(Y = y)$ for every pair.", expl=("Independent. " if ind else "Not independent: ") + why)
    return mcq_fixed(m, f"{desc} Are $X$ and $Y$ independent?", ["Yes", "No"], "Yes" if ind else "No")


THEORY = [
    ("If $X$ and $Y$ are independent, then $g(X)$ and $h(Y)$ are independent for any functions $g$ and $h$.", True, "Functions of independent variables stay independent."),
    ("The sum of two independent Poisson random variables is Poisson.", True, "With rate equal to the sum of the rates."),
    ("If $X$ and $Y$ are independent Uniform$\\{1,…,6\\}$, then $X + Y$ is uniform on $\\{2,…,12\\}$.", False, "7 is the most likely sum."),
    ("$X$ and $-X$ have the same distribution whenever the PMF of $X$ is symmetric about 0.", True, "Symmetry means $P(X = k) = P(X = -k)$."),
    ("Two random variables with the same distribution must be equal.", False, "Identically distributed is not the same as equal (for example two separate dice)."),
    ("For independent $X_1, …, X_n$, $P(\\max X_i \\le k) = \\prod_i P(X_i \\le k)$.", True, "All must be at most k."),
]


def comp_group(rng):
    p = rand_pmf(rng, [1, 2, 3])
    s = conv(p, p)
    mx = {k: sum(p[a] * p[b] for a in p for b in p if max(a, b) == k) for k in [1, 2, 3]}
    pm = meta(W, "sum-of-independent-rvs", "two independent copies", "s2w2-comp-iid", "medium", hint="Enumerate the 9 pairs.", expl="Computed exactly by enumeration.")
    shared = f"$X_1$ and $X_2$ are independent, each with PMF\n\n{pmf_md('X', p)}"
    c1 = nat(meta(W, "sum-of-independent-rvs", "PMF of a sum (convolution)", "s2w2-comp-iid-a", "medium", hint="Pairs adding to 4.", expl=f"$P(X_1 + X_2 = 4) = {ftex(s[4])}$."),
             "Find $P(X_1 + X_2 = 4)$. (Decimal, 4 places.)", dec(s[4]), tolerance=0.001)
    c2 = nat(meta(W, "independence-of-rvs", "max and min of independent variables", "s2w2-comp-iid-b", "medium", trap="max = 3 if EITHER is 3",
                  hint="$1 - P(\\text{both} \\le 2)$.", expl=f"$P(\\max = 3) = {ftex(mx[3])}$."), "Find $P(\\max(X_1, X_2) = 3)$. (Decimal, 4 places.)", dec(mx[3]), tolerance=0.001)
    eq = sum(p[a] ** 2 for a in p)
    c3 = nat(meta(W, "independence-of-rvs", "events of two variables", "s2w2-comp-iid-c", "easy", hint="$\\sum_k P(X = k)^2$.", expl=f"$P(X_1 = X_2) = {ftex(eq)}$."),
             "Find $P(X_1 = X_2)$. (Decimal, 4 places.)", dec(eq), tolerance=0.001)
    return comprehension(pm, shared, [c1, c2, c3])


def generate(rng: random.Random) -> list[dict]:
    wk.used.clear()
    items = [
        sum_pmf(rng, "easy"), sum_pmf(rng, "medium"), func_pmf(rng, "easy"), func_pmf(rng, "medium"), maxmin(rng, "medium"), maxmin(rng, "hard"),
        binom_sum(rng, "medium"), poisson_sum(rng, "medium"), poisson_sum(rng, "hard"), indep_check(rng, "medium"), indep_check(rng, "hard"),
        wk.theory_pq(rng, "easy", THEORY, "independence-of-rvs", "independence facts", "s2w2-theory-pq"),
        wk.theory_pq(rng, "medium", THEORY, "sum-of-independent-rvs", "independence facts", "s2w2-theory-pq"),
    ]
    items += comp_group(rng)
    return items
