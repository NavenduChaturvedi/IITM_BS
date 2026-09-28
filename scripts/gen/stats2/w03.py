"""Stats 2 Week 3: Expectation, variance, covariance, inequalities (taxonomy week title; derived).

Sub-topics: expectation and variance of linear combinations | covariance and correlation (from tables and from
affine transforms) | Markov and Chebyshev bounds.
Every answer is computed exactly with fractions (or from the stated moments).
"""
from __future__ import annotations

import math
import random
from fractions import Fraction as Fr

from scripts.gen.lib import comprehension, mcq, mcq_fixed, msq, nat
from scripts.gen.stats2._util import KNOW, Week, dec, ftex, joint_md, meta
from scripts.gen.stats2.w01 import rand_joint
from scripts.gen.stats2.w02 import pmf_md, rand_pmf

W = 3
wk = Week(W)


def lin(a, var, b=None) -> str:
    """Tidy linear expression: lin(3, 'X', -2) -> '3X - 2', lin(-1, 'X') -> '-X', lin(1, 'X', 0) -> 'X'."""
    head = ("" if a == 1 else "-" if a == -1 else str(a)) + var
    if b is None or b == 0:
        return head
    return f"{head} {'+' if b > 0 else '-'} {abs(b)}"


def moments(P):
    ex = sum(x * p for (x, y), p in P.items())
    ey = sum(y * p for (x, y), p in P.items())
    exy = sum(x * y * p for (x, y), p in P.items())
    vx = sum(x * x * p for (x, y), p in P.items()) - ex ** 2
    vy = sum(y * y * p for (x, y), p in P.items()) - ey ** 2
    return ex, ey, exy, vx, vy


def lin_mean(rng, diff):
    mx, my = rng.randint(-3, 6), rng.randint(-3, 6)
    a, b, c = rng.choice([2, 3, -2, 4]), rng.choice([-1, -3, 2, 5]), rng.randint(-5, 5)
    val = a * mx + b * my + c
    m = meta(W, "expectation-variance-linear", "mean of a linear combination", "s2w3-lin-comb-mean", diff, hint="Expectation is linear: $E[aX + bY + c] = aE[X] + bE[Y] + c$.",
             expl=f"${a}({mx}) + ({b})({my}) + ({c}) = {val}$ (no independence needed).")
    by = ("" if abs(b) == 1 else str(abs(b))) + "Y"
    return nat(m, f"$E[X] = {mx}$ and $E[Y] = {my}$. Find $E[{lin(a, 'X')} {'+' if b > 0 else '-'} {lin(1, by, c)}]$.", val)


def lin_var(rng, diff):
    vx, vy = rng.choice([1, 2, 4, 9]), rng.choice([1, 3, 4, 16])
    a, b = rng.choice([2, 3, -1]), rng.choice([-2, -1, 1, 3])
    indep = rng.random() < 0.5
    cov = 0 if indep else rng.choice([-1, 1, 2])
    val = a * a * vx + b * b * vy + 2 * a * b * cov
    rel = "$X, Y$ are independent" if indep else f"$\\text{{Cov}}(X, Y) = {cov}$"
    m = meta(W, "expectation-variance-linear", "variance of a linear combination", "s2w3-lin-comb-var", diff,
             trap="coefficients are squared, so a minus sign does not subtract a variance" if min(a, b) < 0 else "the constant does not change the variance",
             hint="$Var(aX + bY) = a^2 Var(X) + b^2 Var(Y) + 2ab\\,Cov(X, Y)$.", expl=f"${a * a}({vx}) + {b * b}({vy}) + 2({a})({b})({cov}) = {val}$.")
    by = ("" if abs(b) == 1 else str(abs(b))) + "Y"
    return nat(m, f"$Var(X) = {vx}$, $Var(Y) = {vy}$, and {rel}. Find $Var({lin(a, 'X')} {'+' if b > 0 else '-'} {by} + 7)$.", val)


def cov_affine(rng, diff):
    lam = rng.choice([2, 3, 4, 5])
    a, b, c, d = rng.choice([2, 3, -2]), rng.randint(-4, 4), rng.choice([1, -3, 4]), rng.randint(-4, 4)
    val = a * c * lam
    m = meta(W, "covariance", "covariance of affine transforms", "s2w3-cov-affine", diff, trap="constants shift, they do not change covariance; for Poisson, Var = λ",
             hint="$Cov(aX + b, cX + d) = ac\\,Var(X)$ and $Var(X) = \\lambda$ for Poisson.", expl=f"${a} \\cdot {c} \\cdot {lam} = {val}$.")
    return nat(m, f"$X \\sim \\text{{Poisson}}({lam})$, $Y = {lin(a, 'X', b)}$ and $Z = {lin(c, 'X', d)}$. Find $Cov(Y, Z)$.", val)


def table_cov(rng, diff):
    for _ in range(100):
        xs, ys, P = rand_joint(rng, 2, 3, rng.choice([10, 12, 20]))
        ex, ey, exy, vx, vy = moments(P)
        cov = exy - ex * ey
        if cov != 0:
            break
    ask = rng.choice(["exy", "cov"])
    val = exy if ask == "exy" else cov
    m = meta(W, "covariance", "covariance from a joint PMF", f"s2w3-table-{ask}", diff, trap="Cov = E[XY] − E[X]E[Y], not E[XY]" if ask == "cov" else None,
             hint="Compute $E[XY] = \\sum xy\\,p(x, y)$, then $E[X]$ and $E[Y]$ from the marginals.",
             expl=f"$E[XY] = {ftex(exy)}$, $E[X] = {ftex(ex)}$, $E[Y] = {ftex(ey)}$, so Cov $= {ftex(cov)}$.")
    what = "E[XY]" if ask == "exy" else "Cov(X, Y)"
    return nat(m, f"The joint PMF of $X$ and $Y$ is\n\n{joint_md(xs, ys, P)}\n\nFind ${what}$. (Decimal, 4 places.)", dec(val), tolerance=0.001)


def pmf_var(rng, diff):
    p = rand_pmf(rng, [-1, 0, 1, 2], rng.choice([8, 10, 12]))
    e = sum(k * q for k, q in p.items())
    v = sum(k * k * q for k, q in p.items()) - e ** 2
    ask = rng.choice(["var", "e-sq"])
    val = v if ask == "var" else sum(k * k * q for k, q in p.items())
    m = meta(W, "expectation-variance-linear", "moments from a PMF", f"s2w3-pmf-{ask}", diff, trap="Var = E[X²] − (E[X])², not E[X²]" if ask == "var" else None,
             hint="$E[X^2] = \\sum k^2 p(k)$; $Var(X) = E[X^2] - (E[X])^2$." if ask == "var" else "$E[X^2] = \\sum k^2 p(k)$.",
             expl=(f"$E[X] = {ftex(e)}$, $E[X^2] = {ftex(v + e * e)}$, $Var(X) = {ftex(v)}$." if ask == "var" else
                   "$E[X^2] = " + " + ".join(f"({k})^2 \\cdot {ftex(q)}" for k, q in sorted(p.items())) + f" = {ftex(v + e * e)}$."))
    return nat(m, f"{pmf_md('X', p)}\n\nFind ${'Var(X)' if ask == 'var' else 'E[X^2]'}$. (Decimal, 4 places.)", dec(val), tolerance=0.001)


def markov(rng, diff):
    mu = rng.choice([2, 3, 5, 8, 10])
    a = rng.choice([x for x in (10, 12, 15, 20, 25, 40) if x > mu])
    val = Fr(mu, a)
    m = meta(W, "markov-inequality", "Markov bound", "s2w3-markov", diff, trap="Markov needs a non-negative variable", hint="$P(X \\ge a) \\le E[X]/a$ for $X \\ge 0$.",
             expl=f"${mu}/{a} = {ftex(val)} \\approx {dec(val)}$.")
    return nat(m, f"The waiting time $X \\ge 0$ at a counter has mean {mu} minutes. What upper bound does Markov's inequality give for $P(X \\ge {a})$? (Decimal, 4 places.)", dec(val), tolerance=0.001)


def chebyshev(rng, diff):
    mu = rng.choice([50, 60, 70, 100])
    var = rng.choice([4, 9, 16, 25, 36])
    c = rng.choice([x for x in (6, 8, 10, 12, 15, 20) if x * x > var])
    kind = rng.choice(["upper", "lower"])
    b = Fr(var, c * c)
    val = b if kind == "upper" else 1 - b
    m = meta(W, "chebyshev", "Chebyshev bound", "s2w3-chebyshev", diff, trap="the lower bound on the inside is 1 minus the tail bound" if kind == "lower" else "use the variance, not the standard deviation, over c²",
             hint="$P(|X - \\mu| \\ge c) \\le \\sigma^2 / c^2$.", expl=f"$\\sigma^2/c^2 = {var}/{c * c} = {ftex(b)}$" + ("." if kind == "upper" else f"; so $P(|X - \\mu| < {c}) \\ge {ftex(val)}$."))
    q = (f"an upper bound for $P(|X - {mu}| \\ge {c})$" if kind == "upper" else f"a lower bound for $P({mu - c} < X < {mu + c})$")
    return nat(m, f"$X$ has mean {mu} and variance {var}. Using Chebyshev's inequality, find {q}. (Decimal, 4 places.)", dec(val), tolerance=0.001)


def diff_means(rng, diff):
    """Seen pattern: variance of a difference of sample means, back out sigma, then Chebyshev."""
    n = rng.choice([25, 36, 50, 100])
    sigma2 = rng.choice([4, 9, 16, 25])
    v = Fr(2 * sigma2, n)
    c = rng.choice([1, 2])
    bound = min(Fr(1), v / (c * c))
    m = meta(W, "chebyshev", "Chebyshev for a difference of sample means", "s2w3-sample-mean-diff-var", diff, trap="both sample means contribute σ²/n",
             hint="$Var(\\bar X - \\bar Y) = \\sigma^2/n + \\sigma^2/n$ for independent samples; then Chebyshev.",
             expl=f"$Var = 2 \\cdot {sigma2}/{n} = {ftex(v)}$; bound $= {ftex(v)}/{c * c} = {ftex(bound)} \\approx {dec(bound)}$.")
    return nat(m, f"Two independent samples of size {n} each come from populations with the same mean and variance {sigma2}. Using Chebyshev's inequality, "
                  f"find an upper bound for $P(|\\bar X - \\bar Y| \\ge {c})$. (Decimal, 4 places.)", dec(bound), tolerance=0.001)


THEORY = [
    ("If $Cov(X, Y) = 0$, then $X$ and $Y$ are independent.", False, "Zero covariance does not imply independence (for example $X$ uniform on $\\{-1, 0, 1\\}$ and $Y = X^2$)."),
    ("If $X$ and $Y$ are independent, then $E[XY] = E[X]E[Y]$.", True, "Independence makes the expectation factor."),
    ("$Var(X + Y) = Var(X) + Var(Y)$ for any $X$ and $Y$.", False, "It needs $Cov(X, Y) = 0$."),
    ("$Var(X - Y) = Var(X) + Var(Y)$ when $X$ and $Y$ are independent.", True, "The coefficient $-1$ is squared."),
    ("The correlation coefficient always lies between $-1$ and $1$.", True, "By the Cauchy-Schwarz inequality."),
    ("$Var(3X + 5) = 3 Var(X) + 5$.", False, "It equals $9 Var(X)$."),
]


def comp_group(rng):
    for _ in range(100):
        xs, ys, P = rand_joint(rng, 2, 3, rng.choice([10, 20]))
        ex, ey, exy, vx, vy = moments(P)
        if exy - ex * ey != 0:
            break
    cov = exy - ex * ey
    rho = float(cov) / math.sqrt(float(vx * vy))
    pm = meta(W, "covariance", "moments of one joint PMF", "s2w3-comp-cov", "medium", hint="Marginals, then E[XY].", expl="Computed exactly from the table.")
    shared = f"The joint PMF of $X$ and $Y$ is\n\n{joint_md(xs, ys, P)}"
    c1 = nat(meta(W, "expectation-variance-linear", "moments from a PMF", "s2w3-comp-cov-a", "easy", hint="Use the marginal of Y.", expl=f"$E[Y] = {ftex(ey)}$."),
             "Find $E[Y]$. (Decimal, 4 places.)", dec(ey), tolerance=0.001)
    c2 = nat(meta(W, "covariance", "covariance from a joint PMF", "s2w3-comp-cov-b", "medium", trap="subtract E[X]E[Y]", hint="Cov = E[XY] − E[X]E[Y].",
                  expl=f"$E[XY] = {ftex(exy)}$, $E[X]E[Y] = {ftex(ex * ey)}$, Cov $= {ftex(cov)}$."), "Find $Cov(X, Y)$. (Decimal, 4 places.)", dec(cov), tolerance=0.001)
    c3 = nat(meta(W, "covariance", "correlation", "s2w3-comp-cov-c", "hard", hint="$\\rho = Cov / (\\sigma_X \\sigma_Y)$.",
                  expl=f"$Var(X) = {ftex(vx)}$, $Var(Y) = {ftex(vy)}$, $\\rho \\approx {rho:.4f}$."), "Find the correlation coefficient $\\rho_{XY}$. (Decimal, 4 places.)", round(rho, 4), tolerance=0.002)
    return comprehension(pm, shared, [c1, c2, c3])


def generate(rng: random.Random) -> list[dict]:
    wk.used.clear()
    items = [
        lin_mean(rng, "easy"), lin_var(rng, "medium"), lin_var(rng, "hard"), cov_affine(rng, "medium"), cov_affine(rng, "hard"),
        table_cov(rng, "medium"), table_cov(rng, "hard"), pmf_var(rng, "easy"), pmf_var(rng, "medium"), markov(rng, "easy"),
        chebyshev(rng, "medium"), chebyshev(rng, "hard"), diff_means(rng, "hard"),
        wk.theory_pq(rng, "easy", THEORY, "covariance", "expectation and covariance facts", "s2w3-theory-pq"),
        wk.theory_pq(rng, "medium", THEORY, "expectation-variance-linear", "expectation and covariance facts", "s2w3-theory-pq"),
    ]
    items += comp_group(rng)
    return items
