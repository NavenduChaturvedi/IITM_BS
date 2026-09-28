"""Stats 2 Week 9: MLE, method of moments, confidence intervals (taxonomy week title; derived).

Sub-topics: maximum likelihood (Bernoulli, Poisson, exponential, uniform) | method of moments | confidence intervals
for a mean with known sigma (bounds, width, sample size) and for a proportion.
MLE/MoM values are the closed-form estimators evaluated exactly on the sample; interval quantiles come from
scipy.stats.norm (the stem also states the z value used).
"""
from __future__ import annotations

import math
import random
from fractions import Fraction as Fr

from scipy.stats import norm

from scripts.gen.lib import comprehension, mcq, mcq_fixed, msq, nat
from scripts.gen.stats2._util import KNOW, Week, dec, ftex, meta

W = 9
wk = Week(W)
Z = {0.90: 1.645, 0.95: 1.96, 0.99: 2.576}


def mle_bern(rng, diff):
    n = rng.choice([8, 10, 12, 15])
    data = [int(rng.random() < rng.choice([0.3, 0.5, 0.7])) for _ in range(n)]
    val = Fr(sum(data), n)
    m = meta(W, "point-estimation-mom-mle", "MLE for Bernoulli", "s2w9-mle-bernoulli", diff, hint="The Bernoulli MLE of p is the sample proportion of 1s.",
             expl=f"$\\hat p = {sum(data)}/{n} = {ftex(val)} \\approx {dec(val)}$.")
    return nat(m, f"Independent Bernoulli($p$) observations: {', '.join(map(str, data))}. Find the maximum likelihood estimate of $p$. (Decimal, 4 places.)", dec(val), tolerance=0.001)


def mle_pois(rng, diff):
    data = [rng.randint(0, 6) for _ in range(rng.choice([6, 8, 10]))]
    val = Fr(sum(data), len(data))
    ask = rng.choice(["lam", "p0"])
    if ask == "lam":
        m = meta(W, "point-estimation-mom-mle", "MLE for Poisson", "s2w9-mle-poisson", diff, hint="The Poisson MLE of $\\lambda$ is the sample mean.",
                 expl=f"$\\hat\\lambda = \\bar x = {ftex(val)} \\approx {dec(val)}$.")
        return nat(m, f"Independent Poisson($\\lambda$) counts: {', '.join(map(str, data))}. Find the maximum likelihood estimate of $\\lambda$. (Decimal, 4 places.)", dec(val), tolerance=0.001)
    est = math.exp(-float(val))
    m = meta(W, "point-estimation-mom-mle", "MLE for Poisson", "s2w9-mle-poisson-p0", diff, trap="invariance: the MLE of g(λ) is g(λ̂)",
             hint="MLE of $P(X = 0) = e^{-\\lambda}$ is $e^{-\\hat\\lambda}$.", expl=f"$\\hat\\lambda = {ftex(val)}$, so $e^{{-\\hat\\lambda}} \\approx {est:.4f}$.")
    return nat(m, f"Independent Poisson($\\lambda$) counts: {', '.join(map(str, data))}. Find the maximum likelihood estimate of $P(X = 0)$. (Decimal, 4 places.)", round(est, 4), tolerance=0.001)


def mle_other(rng, diff):
    kind = wk.draw(rng, ["exp", "unif"])
    data = [round(rng.uniform(0.5, 9.5), 1) for _ in range(rng.choice([5, 6]))]
    if kind == "exp":
        val = len(data) / sum(data)
        m = meta(W, "point-estimation-mom-mle", "MLE for exponential", "s2w9-mle-exp", diff, trap="the MLE of the rate is 1 / sample mean",
                 hint="For Exp($\\lambda$) with density $\\lambda e^{-\\lambda x}$: $\\hat\\lambda = 1/\\bar x$.", expl=f"$\\bar x = {sum(data) / len(data):.4f}$, so $\\hat\\lambda \\approx {val:.4f}$.")
        return nat(m, f"Independent Exponential($\\lambda$) observations (density $\\lambda e^{{-\\lambda x}}$): {', '.join(map(str, data))}. Find the MLE of $\\lambda$. (Decimal, 4 places.)",
                   round(val, 4), tolerance=0.001)
    val = max(data)
    m = meta(W, "point-estimation-mom-mle", "MLE for uniform", "s2w9-mle-unif", diff, trap="the likelihood is maximised at the sample maximum, not 2x̄",
             hint="For Uniform(0, θ), the likelihood $\\theta^{-n}$ is largest for the smallest θ allowed by the data.", expl=f"$\\hat\\theta = \\max x_i = {val}$.")
    return nat(m, f"Independent Uniform$(0, \\theta)$ observations: {', '.join(map(str, data))}. Find the MLE of $\\theta$.", val, tolerance=0.001)


def mom(rng, diff):
    kind = wk.draw(rng, ["unif", "binom", "geom"])
    if kind == "unif":
        data = [round(rng.uniform(0.5, 9.5), 1) for _ in range(6)]
        val = 2 * sum(data) / len(data)
        q, hint, expl = ("Uniform$(0, \\theta)$", "$E[X] = \\theta/2$, so $\\hat\\theta = 2\\bar x$.", f"$2\\bar x = {val:.4f}$.")
    elif kind == "binom":
        mtr = rng.choice([5, 10])
        data = [rng.randint(0, mtr) for _ in range(6)]
        val = sum(data) / len(data) / mtr
        q, hint, expl = (f"Binomial$({mtr}, p)$", f"$E[X] = {mtr}p$, so $\\hat p = \\bar x/{mtr}$.", f"$\\bar x/{mtr} = {val:.4f}$.")
    else:
        data = [rng.randint(1, 8) for _ in range(6)]
        val = len(data) / sum(data)
        q, hint, expl = ("Geometric$(p)$ on $\\{1, 2, …\\}$", "$E[X] = 1/p$, so $\\hat p = 1/\\bar x$.", f"$1/\\bar x = {val:.4f}$.")
    m = meta(W, "point-estimation-mom-mle", "method of moments", "s2w9-mom", diff, trap="match the first population moment to the sample mean", hint=hint, expl=expl)
    return nat(m, f"A sample from {q}: {', '.join(map(str, data))}. Find the method-of-moments estimate of the parameter. (Decimal, 4 places.)", round(val, 4), tolerance=0.001)


def ci_bounds(rng, diff):
    conf = rng.choice([0.90, 0.95, 0.99])
    z = Z[conf]
    xbar, sigma, n = rng.choice([52.4, 48.6, 101.2, 20.5]), rng.choice([4, 6, 8, 10]), rng.choice([16, 25, 36, 64])
    half = z * sigma / math.sqrt(n)
    side = rng.choice(["lower", "upper"])
    val = xbar - half if side == "lower" else xbar + half
    m = meta(W, "confidence-intervals", "CI for a mean, sigma known", "s2w9-ci-bounds", diff, trap="use σ/√n, not σ",
             hint="$\\bar x \\pm z \\sigma/\\sqrt{n}$.", expl=f"Half-width $= {z} \\cdot {sigma}/\\sqrt{{{n}}} = {half:.4f}$; {side} bound $= {val:.4f}$.")
    return nat(m, f"A sample of size {n} from a normal population with $\\sigma = {sigma}$ has $\\bar x = {xbar}$. Find the **{side}** bound of the {int(conf * 100)}% confidence interval for $\\mu$ "
                  f"(use $z = {z}$). (Decimal, 4 places.)", round(val, 4), tolerance=0.005)


def ci_width(rng, diff):
    kind = rng.choice(["n-needed", "scale"])
    if kind == "n-needed":
        conf = rng.choice([0.95, 0.99])
        z, sigma, w = Z[conf], rng.choice([5, 8, 10, 12]), rng.choice([2, 3, 4])
        n = math.ceil((2 * z * sigma / w) ** 2)
        m = meta(W, "confidence-intervals", "sample size for a given width", "s2w9-ci-width", diff, trap="width is the FULL interval, 2zσ/√n; round n up",
                 hint="Width $= 2z\\sigma/\\sqrt{n} \\le w$ gives $n \\ge (2z\\sigma/w)^2$.", expl=f"$(2 \\cdot {z} \\cdot {sigma}/{w})^2 = {(2 * z * sigma / w) ** 2:.2f}$, so $n = {n}$.")
        return nat(m, f"The population standard deviation is {sigma}. What is the smallest sample size for which the {int(conf * 100)}% confidence interval for $\\mu$ (known σ, $z = {z}$) "
                      f"has total width at most {w}?", n)
    k = rng.choice([4, 9, 16])
    good = f"It is divided by {int(math.sqrt(k))}"
    m = meta(W, "confidence-intervals", "width and sample size", "s2w9-ci-width-scale", diff, trap="width scales with 1/√n, not 1/n",
             hint="Width $\\propto 1/\\sqrt{n}$.", expl=f"Multiplying n by {k} divides the width by $\\sqrt{{{k}}} = {int(math.sqrt(k))}$.")
    return mcq(m, f"With σ known and the confidence level fixed, the sample size is multiplied by {k}. What happens to the width of the confidence interval for $\\mu$?", good,
               [f"It is divided by {k}", f"It is multiplied by {int(math.sqrt(k))}", "It does not change"], rng)


def ci_prop(rng, diff):
    n = rng.choice([100, 200, 400])
    x = rng.randint(int(0.2 * n), int(0.7 * n))
    p = x / n
    z = 1.96
    half = z * math.sqrt(p * (1 - p) / n)
    side = rng.choice(["lower", "upper"])
    val = p - half if side == "lower" else p + half
    m = meta(W, "confidence-intervals", "CI for a proportion", "s2w9-ci-prop", diff, trap="use p̂(1 − p̂)/n under the square root",
             hint="$\\hat p \\pm z\\sqrt{\\hat p(1 - \\hat p)/n}$.", expl=f"$\\hat p = {p}$, half-width $= {half:.4f}$, {side} bound $= {val:.4f}$.")
    return nat(m, f"In a survey of {n} people, {x} said yes. Find the **{side}** bound of the approximate 95% confidence interval for the proportion (use $z = 1.96$). (Decimal, 4 places.)",
               round(val, 4), tolerance=0.002)


THEORY = [
    ("A 95% confidence interval contains the true parameter with probability 0.95 once the data are observed.", False, "After observing, the fixed interval either contains it or not; 95% is the long-run coverage of the procedure."),
    ("Increasing the confidence level (with n fixed) makes the interval wider.", True, "A larger z is needed."),
    ("The MLE of the Bernoulli parameter p is the sample proportion.", True, "Maximising $p^{s}(1 - p)^{n - s}$ gives $s/n$."),
    ("The method of moments and maximum likelihood always give the same estimate.", False, "For Uniform(0, θ) MoM gives 2x̄ and MLE gives max."),
    ("If $\\hat\\theta$ is the MLE of θ, then $g(\\hat\\theta)$ is the MLE of $g(\\theta)$.", True, "Invariance of the MLE."),
    ("Quadrupling the sample size halves the width of a confidence interval for μ (σ known).", True, "Width ∝ 1/√n."),
]


def comp_group(rng):
    data = [rng.randint(0, 6) for _ in range(9)]
    lam = Fr(sum(data), 9)
    half = 1.96 * math.sqrt(float(lam) / 9)
    pm = meta(W, "point-estimation-mom-mle", "estimating a Poisson rate", "s2w9-comp-pois", "medium", hint="The MLE is the sample mean.", expl="Computed exactly, then with z = 1.96.")
    shared = f"Nine independent Poisson($\\lambda$) counts: {', '.join(map(str, data))}."
    c1 = nat(meta(W, "point-estimation-mom-mle", "MLE for Poisson", "s2w9-comp-pois-a", "easy", hint="Sample mean.", expl=f"$\\hat\\lambda = {ftex(lam)}$."),
             "Find the MLE of $\\lambda$. (Decimal, 4 places.)", dec(lam), tolerance=0.001)
    c2 = nat(meta(W, "point-estimation-mom-mle", "MLE for Poisson", "s2w9-comp-pois-b", "medium", trap="Var = λ for Poisson, so the MLE of the variance is λ̂ too", hint="Invariance.",
                  expl=f"The variance of a Poisson is λ, so its MLE is also ${ftex(lam)}$."), "Find the MLE of $Var(X)$. (Decimal, 4 places.)", dec(lam), tolerance=0.001)
    c3 = nat(meta(W, "confidence-intervals", "approximate CI for a Poisson mean", "s2w9-comp-pois-c", "hard", hint="$\\hat\\lambda + 1.96\\sqrt{\\hat\\lambda / n}$.",
                  expl=f"Upper bound $= {float(lam):.4f} + 1.96\\sqrt{{{float(lam):.4f}/9}} = {float(lam) + half:.4f}$."),
             "Using the normal approximation with standard error $\\sqrt{\\hat\\lambda / n}$ and $z = 1.96$, find the upper bound of the approximate 95% CI for $\\lambda$. (Decimal, 4 places.)",
             round(float(lam) + half, 4), tolerance=0.002)
    return comprehension(pm, shared, [c1, c2, c3])


def generate(rng: random.Random) -> list[dict]:
    wk.used.clear()
    items = [
        mle_bern(rng, "easy"), mle_pois(rng, "easy"), mle_pois(rng, "medium"), mle_other(rng, "medium"), mle_other(rng, "medium"), mom(rng, "medium"), mom(rng, "hard"),
        ci_bounds(rng, "medium"), ci_bounds(rng, "easy"), ci_width(rng, "hard"), ci_width(rng, "medium"), ci_prop(rng, "medium"),
        wk.theory_pq(rng, "easy", THEORY, "confidence-intervals", "estimation facts", "s2w9-theory-pq"),
        wk.theory_pq(rng, "medium", THEORY, "point-estimation-mom-mle", "estimation facts", "s2w9-theory-pq"),
    ]
    items += comp_group(rng)
    return items
