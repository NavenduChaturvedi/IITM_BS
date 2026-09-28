"""Stats 2 Week 7: Estimation and inference I (taxonomy week title; derived).

Sub-topics: estimators and sample statistics | bias, variance, risk and MSE | unbiasedness of linear combinations |
comparing estimators.
Every answer is computed exactly with fractions from the stated model (E and Var of linear combinations of i.i.d.
samples; E[max] for a uniform sample).
"""
from __future__ import annotations

import random
from fractions import Fraction as Fr
from statistics import mean, variance

from scripts.gen.lib import comprehension, mcq, mcq_fixed, msq, nat
from scripts.gen.stats2._util import KNOW, Week, dec, ftex, meta

W = 7
wk = Week(W)


def coeffs_tex(a) -> str:
    terms = []
    for i, c in enumerate(a):
        if c == 0:
            continue
        s = ftex(abs(c))
        s = "" if abs(c) == 1 else s
        terms.append(("-" if c < 0 else "+") + f" {s}X_{{{i + 1}}}")
    out = " ".join(terms)
    return out[2:] if out.startswith("+ ") else out


def rand_coeffs(rng, n, unbiased):
    while True:
        a = [Fr(rng.choice([1, 1, 2, 3, 0]), rng.choice([2, 3, 4, 6])) for _ in range(n)]
        if sum(1 for c in a if c) >= 2 and ((sum(a) == 1) == unbiased):
            return a


def bias_q(rng, diff):
    n = rng.choice([3, 4])
    a = rand_coeffs(rng, n, False)
    mu = rng.choice([2, 3, 5, 6, 10])
    bias = (sum(a) - 1) * mu
    m = meta(W, "bias-risk-mse", "bias of an estimator", "s2w7-bias", diff, trap="bias = E[estimator] − parameter, and E is linear",
             hint="For i.i.d. $X_i$ with mean $\\mu$: $E[\\sum a_i X_i] = \\mu \\sum a_i$.", expl=f"$E = \\mu \\cdot {ftex(sum(a))}$, so bias $= ({ftex(sum(a))} - 1) \\cdot {mu} = {ftex(bias)}$.")
    return nat(m, f"$X_1, …, X_{{{n}}}$ are i.i.d. with mean $\\mu = {mu}$. What is the bias of the estimator $\\hat\\mu = {coeffs_tex(a)}$ for $\\mu$? (Decimal, 4 places.)",
               dec(bias), tolerance=0.001)


def mse_q(rng, diff):
    n = rng.choice([4, 5, 10])
    mu, var = rng.choice([2, 4, 5]), rng.choice([1, 4, 9])
    c = rng.choice([Fr(1, 2), Fr(3, 4), Fr(n, n + 1), Fr(9, 10)])
    bias = (c - 1) * mu
    v = c * c * Fr(var, n)
    mse = v + bias ** 2
    m = meta(W, "bias-risk-mse", "MSE of an estimator", "s2w7-mse", diff, trap="MSE = variance + bias²",
             hint="For $\\hat\\mu = c\\bar X$: bias $= (c - 1)\\mu$, variance $= c^2 \\sigma^2 / n$.", expl=f"Var $= {ftex(v)}$, bias $= {ftex(bias)}$, MSE $= {ftex(mse)} \\approx {dec(mse)}$.")
    return nat(m, f"$X_1, …, X_{{{n}}}$ are i.i.d. with mean $\\mu = {mu}$ and variance $\\sigma^2 = {var}$. Find the MSE of $\\hat\\mu = {ftex(c)}\\,\\bar X$ as an estimator of $\\mu$. "
                  f"(Decimal, 4 places.)", dec(mse), tolerance=0.001)


def unbiased_msq(rng, diff):
    n = 3
    k = rng.choice([2, 2, 3])  # number of unbiased options out of 4 distinct ones
    chosen, seen = [], set()
    while len(chosen) < 4:
        want = len(chosen) < k
        a = rand_coeffs(rng, n, want)
        if tuple(a) not in seen:
            seen.add(tuple(a))
            chosen.append((a, want))
    m = meta(W, "estimators-intro", "unbiased estimators", "s2w7-unbiased", diff, trap="unbiased for μ exactly when the coefficients add up to 1",
             hint="$E[\\sum a_i X_i] = \\mu \\sum a_i$.", expl="Unbiased: " + "; ".join(f"${coeffs_tex(a)}$" for a, u in chosen if u) + " (coefficients add to 1).")
    return msq(m, "$X_1, X_2, X_3$ are i.i.d. with unknown mean $\\mu$. Select all estimators that are **unbiased** for $\\mu$.",
               [(f"${coeffs_tex(a)}$", u) for a, u in chosen], rng)


def best_q(rng, diff):
    for _ in range(100):
        ests = [rand_coeffs(rng, 3, True) for _ in range(3)] + [[Fr(1, 3)] * 3]
        vs = [sum(c * c for c in a) for a in ests]
        if len(set(vs)) == 4:
            break
    best = ests[vs.index(min(vs))]
    m = meta(W, "bias-risk-mse", "comparing unbiased estimators", "s2w7-best", diff, trap="compare Σ a_i², since all are unbiased",
             hint="For unbiased linear estimators, $Var = \\sigma^2 \\sum a_i^2$: smaller is better.", expl="Values of $\\sum a_i^2$: " + ", ".join(f"${ftex(v)}$" for v in vs) + ".")
    return mcq(m, "$X_1, X_2, X_3$ are i.i.d. with mean $\\mu$ and variance $\\sigma^2$. All four estimators below are unbiased for $\\mu$. Which has the smallest variance?",
               f"${coeffs_tex(best)}$", [f"${coeffs_tex(a)}$" for a in ests if a is not best], rng)


def sample_stats(rng, diff):
    data = [rng.randint(2, 20) for _ in range(rng.choice([5, 6, 7]))]
    ask = rng.choice(["mean", "var"])
    val = Fr(sum(data), len(data)) if ask == "mean" else Fr(variance([Fr(d) for d in data]))
    m = meta(W, "estimators-intro", "sample statistics", f"s2w7-sample-{ask}", diff, trap="the unbiased sample variance divides by n − 1" if ask == "var" else None,
             hint="$\\bar x = \\frac{1}{n}\\sum x_i$; $s^2 = \\frac{1}{n-1}\\sum (x_i - \\bar x)^2$.", expl=f"{'Mean' if ask == 'mean' else 'Sample variance'} $= {ftex(val)} \\approx {dec(val)}$.")
    what = "the sample mean $\\bar x$" if ask == "mean" else "the unbiased sample variance $s^2$ (divide by $n - 1$)"
    return nat(m, f"A sample is {', '.join(map(str, data))}. Compute {what}. (Decimal, 4 places.)", dec(val), tolerance=0.001)


def uniform_max(rng, diff):
    n = rng.choice([2, 3, 4, 5])
    theta = rng.choice([6, 10, 12, 20])
    kind = rng.choice(["bias-max", "unbiased-const"])
    if kind == "bias-max":
        val = Fr(n, n + 1) * theta - theta
        q = f"What is the bias of $\\max(X_1, …, X_{{{n}}})$ as an estimator of $\\theta$ when $\\theta = {theta}$?"
        expl = f"$E[\\max] = \\frac{{n}}{{n+1}}\\theta = {ftex(Fr(n, n + 1) * theta)}$, so bias $= {ftex(val)}$."
    else:
        val = Fr(n + 1, n)
        q = f"For which constant $k$ is $k \\cdot \\max(X_1, …, X_{{{n}}})$ unbiased for $\\theta$?"
        expl = f"$E[\\max] = \\frac{{{n}}}{{{n + 1}}}\\theta$, so $k = {ftex(val)}$."
    m = meta(W, "bias-risk-mse", "estimators for Uniform(0, θ)", f"s2w7-uniform-{kind}", diff, trap="the maximum underestimates θ on average",
             hint="For i.i.d. Uniform(0, θ), $E[\\max] = \\frac{n}{n+1}\\theta$.", expl=expl)
    return nat(m, f"$X_1, …, X_{{{n}}}$ are i.i.d. Uniform$(0, \\theta)$. {q} (Decimal, 4 places.)", dec(val), tolerance=0.001)


THEORY = [
    ("An unbiased estimator always has a smaller MSE than a biased one.", False, "A small bias can buy a large drop in variance."),
    ("The sample mean of i.i.d. observations is an unbiased estimator of the population mean.", True, "$E[\\bar X] = \\mu$."),
    ("Dividing by $n$ instead of $n - 1$ gives an unbiased estimator of $\\sigma^2$.", False, "It is biased low by the factor $(n-1)/n$."),
    ("For an unbiased estimator, the MSE equals its variance.", True, "MSE = variance + bias², and the bias is 0."),
    ("An estimator is a function of the sample only; it may not depend on the unknown parameter.", True, "Otherwise it could not be computed."),
    ("If $\\hat\\theta$ is unbiased for $\\theta$, then $\\hat\\theta^2$ is unbiased for $\\theta^2$.", False, "$E[\\hat\\theta^2] = \\theta^2 + Var(\\hat\\theta)$."),
]


def comp_group(rng):
    data = [rng.randint(1, 12) for _ in range(6)]
    xbar = Fr(sum(data), 6)
    s2 = Fr(variance([Fr(d) for d in data]))
    s2n = s2 * Fr(5, 6)
    pm = meta(W, "estimators-intro", "estimates from one sample", "s2w7-comp-est", "medium", hint="Mean first.", expl="Computed exactly with fractions.")
    shared = f"A random sample of size 6 is {', '.join(map(str, data))}."
    c1 = nat(meta(W, "estimators-intro", "sample statistics", "s2w7-comp-est-a", "easy", hint="Average.", expl=f"$\\bar x = {ftex(xbar)}$."),
             "Find the sample mean. (Decimal, 4 places.)", dec(xbar), tolerance=0.001)
    c2 = nat(meta(W, "estimators-intro", "sample statistics", "s2w7-comp-est-b", "medium", trap="divide by n − 1", hint="$\\frac{1}{5}\\sum (x_i - \\bar x)^2$.",
                  expl=f"$\\bar x = {ftex(xbar)}$, $\\sum (x_i - \\bar x)^2 = {ftex(s2 * 5)}$, so $s^2 = {ftex(s2 * 5)}/5 = {ftex(s2)}$."),
             "Find the unbiased sample variance $s^2$. (Decimal, 4 places.)", dec(s2), tolerance=0.001)
    c3 = nat(meta(W, "bias-risk-mse", "biased variance estimator", "s2w7-comp-est-c", "medium", hint="Divide the same sum by n = 6.", expl=f"$\\frac{{5}}{{6}} s^2 = {ftex(s2n)}$."),
             "Find the variance estimate that divides by $n$ instead of $n - 1$. (Decimal, 4 places.)", dec(s2n), tolerance=0.001)
    return comprehension(pm, shared, [c1, c2, c3])


def generate(rng: random.Random) -> list[dict]:
    wk.used.clear()
    items = [
        bias_q(rng, "easy"), bias_q(rng, "medium"), mse_q(rng, "medium"), mse_q(rng, "hard"), unbiased_msq(rng, "medium"), unbiased_msq(rng, "hard"),
        best_q(rng, "hard"), sample_stats(rng, "easy"), sample_stats(rng, "easy"), uniform_max(rng, "medium"), uniform_max(rng, "hard"),
        wk.theory_pq(rng, "easy", THEORY, "bias-risk-mse", "estimator facts", "s2w7-theory-pq"),
        wk.theory_pq(rng, "medium", THEORY, "estimators-intro", "estimator facts", "s2w7-theory-pq"),
    ]
    items += comp_group(rng)
    return items
