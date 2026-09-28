"""Stats 2 Week 8: MGF, CLT, sampling from the normal distribution (taxonomy week title; derived).

Sub-topics: moment generating functions (of a discrete RV, of sums of i.i.d. RVs, moments from derivatives,
identifying a distribution) | sampling distributions from a normal population (sample mean, chi-square, t) | CLT for
the sample mean.
MGF answers are computed symbolically with sympy; normal probabilities with scipy.stats.norm.
"""
from __future__ import annotations

import math
import random
from fractions import Fraction as Fr

import sympy as sp
from scipy.stats import norm

from scripts.gen.lib import comprehension, mcq, mcq_fixed, msq, nat
from scripts.gen.stats2._util import KNOW, Week, dec, ftex, meta
from scripts.gen.stats2.w02 import pmf_md, rand_pmf

W = 8
wk = Week(W)
t = sp.Symbol("t", real=True)


def mgf(pmf):
    return sum(sp.Rational(p.numerator, p.denominator) * sp.exp(k * t) for k, p in pmf.items())


def mgf_sum(rng, diff):
    """Seen pattern: MGF of a sum of i.i.d. discrete random variables."""
    p = rand_pmf(rng, [0, 1, 2], rng.choice([4, 6, 8]))
    n = rng.choice([2, 3, 4])
    M = mgf(p)
    kind = rng.choice(["value", "form"])
    if kind == "value":
        val = sp.nsimplify(M.subs(t, sp.log(2)) ** n)
        m = meta(W, "mgf", "MGF of a sum of i.i.d. variables", "s2w8-mgf-sum", diff, trap="the MGF of a sum of i.i.d. variables is the n-th POWER, not n times",
                 hint="$M_S(t) = (M_X(t))^n$; at $t = \\ln 2$, $e^{kt} = 2^k$.", expl=f"$M_X(\\ln 2) = {sp.latex(sp.nsimplify(M.subs(t, sp.log(2))))}$, so $M_S(\\ln 2) = {sp.latex(val)} \\approx {float(val):.4f}$.")
        return nat(m, f"$X_1, …, X_{{{n}}}$ are i.i.d. with PMF\n\n{pmf_md('X', p)}\n\nLet $S = X_1 + \\dots + X_{{{n}}}$. Find $M_S(\\ln 2)$. (Decimal, 4 places.)",
                   round(float(val), 4), tolerance=0.001)
    mx = " + ".join(f"{ftex(p[k])}" + ("" if k == 0 else f"e^{{{'' if k == 1 else k}t}}") for k in sorted(p))
    good = f"$\\left({mx}\\right)^{{{n}}}$"
    wrong = [f"${n}\\left({mx}\\right)$", f"$\\left({mx}\\right)^{{{n + 1}}}$", f"$\\left({mx}\\right) + {n - 1}$"]
    m = meta(W, "mgf", "MGF of a sum of i.i.d. variables", "s2w8-mgf-sum", diff, trap="the MGF of a sum of i.i.d. variables is the n-th power",
             hint="Independence makes the MGF of a sum the product of the MGFs.", expl=f"$M_S(t) = (M_X(t))^{{{n}}}$ = {good}.")
    return mcq(m, f"$X_1, …, X_{{{n}}}$ are i.i.d. with PMF\n\n{pmf_md('X', p)}\n\nWhich is the MGF of $S = X_1 + \\dots + X_{{{n}}}$?", good, wrong, rng)


def mgf_moment(rng, diff):
    p = rand_pmf(rng, [0, 1, 2, 3], rng.choice([8, 10, 12]))
    M = mgf(p)
    ask = rng.choice(["mean", "second", "var"])
    m1 = sp.diff(M, t).subs(t, 0)
    m2 = sp.diff(M, t, 2).subs(t, 0)
    val = {"mean": m1, "second": m2, "var": m2 - m1 ** 2}[ask]
    what = {"mean": "E[X]", "second": "E[X^2]", "var": "Var(X)"}[ask]
    Mtex = " + ".join(f"{ftex(p[k])}" + ("" if k == 0 else f"e^{{{'' if k == 1 else k}t}}") for k in sorted(p))
    m = meta(W, "mgf", "moments from an MGF", f"s2w8-mgf-{ask}", diff, trap="Var = M''(0) − M'(0)²" if ask == "var" else None,
             hint="$E[X^k] = M^{(k)}(0)$.", expl=f"$M'(0) = {sp.latex(m1)}$, $M''(0) = {sp.latex(m2)}$, so ${what} = {sp.latex(sp.nsimplify(val))}$.")
    return nat(m, f"$X$ has MGF $M_X(t) = {Mtex}$. Find ${what}$. (Decimal, 4 places.)", round(float(val), 4), tolerance=0.001)


def identify(rng, diff):
    kind = rng.choice(["binom", "poisson", "geom"])
    if kind == "binom":
        n, p = rng.choice([4, 5, 6, 8]), rng.choice([Fr(1, 4), Fr(1, 3), Fr(2, 5), Fr(3, 4)])
        Mt = f"\\left({ftex(1 - p)} + {ftex(p)}e^t\\right)^{{{n}}}"
        good, wrong = f"Binomial$({n}, {ftex(p)})$", [f"Binomial$({n}, {ftex(1 - p)})$", f"Poisson$({ftex(n * p)})$", f"Binomial$({n + 1}, {ftex(p)})$"]
        ask_val = n * p
    elif kind == "poisson":
        lam = rng.choice([2, 3, 5])
        Mt = f"e^{{{lam}(e^t - 1)}}"
        good, wrong = f"Poisson$({lam})$", [f"Exponential$({lam})$", f"Binomial$({lam}, \\frac{{1}}{{2}})$", f"Poisson$({ftex(Fr(1, lam))})$"]
        ask_val = lam
    else:
        p = rng.choice([Fr(1, 3), Fr(1, 4), Fr(2, 5)])  # not 1/2: then p = 1 - p and a distractor would equal the key
        Mt = f"\\frac{{{ftex(p)}e^t}}{{1 - {ftex(1 - p)}e^t}}"
        good, wrong = f"Geometric$({ftex(p)})$ on $\\{{1, 2, …\\}}$", [f"Geometric$({ftex(1 - p)})$ on $\\{{1, 2, …\\}}$", f"Binomial$(1, {ftex(p)})$", f"Poisson$({ftex(p)})$"]
        ask_val = 1 / p
    m = meta(W, "mgf", "identifying a distribution from its MGF", "s2w8-identify", diff, trap="an MGF determines the distribution uniquely",
             hint="Compare with the standard MGFs: Binomial $(1 - p + pe^t)^n$, Poisson $e^{\\lambda(e^t - 1)}$, Geometric $\\frac{pe^t}{1 - (1-p)e^t}$.", expl=f"It is {good}; its mean is ${ftex(Fr(ask_val))}$.")
    return mcq(m, f"A random variable has MGF $M(t) = {Mt}$. Which distribution is it?", good, wrong, rng)


def xbar_prob(rng, diff):
    mu, sd = rng.choice([(50, 10), (100, 20), (30, 6), (70, 12)])
    n = rng.choice([4, 9, 16, 25, 36])
    a = round(mu + rng.choice([-1.5, -1, -0.5, 0.5, 1, 1.5, 2]) * sd / math.sqrt(n), 1)  # within 2 SE: answers not trivially 0 or 1
    z = (a - mu) / (sd / math.sqrt(n))
    kind = rng.choice(["gt", "lt"])
    val = 1 - norm.cdf(z) if kind == "gt" else norm.cdf(z)
    m = meta(W, "sampling-distributions", "distribution of the sample mean", "s2w8-xbar-prob", diff, trap="the sample mean has standard deviation σ/√n, not σ",
             hint="$\\bar X \\sim N(\\mu, \\sigma^2/n)$ for a normal population.", expl=f"$z = ({a} - {mu})/({sd}/\\sqrt{{{n}}}) = {z:.4f}$; probability $\\approx {val:.4f}$.")
    ev = f"\\bar X > {a}" if kind == "gt" else f"\\bar X < {a}"
    return nat(m, f"A sample of size {n} is drawn from $N({mu}, {sd * sd})$ (mean {mu}, variance {sd * sd}). Find $P({ev})$. (Decimal, 4 places.)", round(float(val), 4), tolerance=0.002)


def sampling_dist(rng, diff):
    n = rng.choice([5, 8, 10, 15, 20])
    case = rng.choice(["chi", "t", "xbar"])
    if case == "chi":
        stat, good = "$\\frac{(n - 1)S^2}{\\sigma^2}$", f"$\\chi^2_{{{n - 1}}}$"
        wrong = [f"$\\chi^2_{{{n}}}$", f"$t_{{{n - 1}}}$", "$N(0, 1)$"]
    elif case == "t":
        stat, good = "$\\frac{\\bar X - \\mu}{S / \\sqrt{n}}$", f"$t_{{{n - 1}}}$"
        wrong = [f"$t_{{{n}}}$", "$N(0, 1)$", f"$\\chi^2_{{{n - 1}}}$"]
    else:
        stat, good = "$\\frac{\\bar X - \\mu}{\\sigma / \\sqrt{n}}$", "$N(0, 1)$"
        wrong = [f"$t_{{{n - 1}}}$", f"$N(0, {n})$", f"$\\chi^2_{{{n}}}$"]
    m = meta(W, "sampling-distributions", "sampling distributions from a normal population", f"s2w8-sampling-{case}", diff, source=KNOW,
             trap="replacing σ by S turns N(0,1) into t with n − 1 degrees of freedom", hint="Know which statistic uses σ and which uses S.", expl=f"{stat} follows {good}.")
    return mcq(m, f"$X_1, …, X_{{{n}}}$ are i.i.d. $N(\\mu, \\sigma^2)$ with sample mean $\\bar X$ and sample variance $S^2$ (divisor $n - 1$). What is the distribution of {stat}?",
               good, wrong, rng)


def clt_mean(rng, diff):
    dist = rng.choice([("Exponential with mean 4", 4, 16), ("Poisson(3)", 3, 3), ("Uniform(0, 12)", 6, 12)])
    name, mu, var = dist
    n = rng.choice([36, 48, 64, 100])
    se = math.sqrt(var / n)
    a = round(mu + rng.choice([0.5, 1, 1.5]) * se, 2)
    val = 1 - norm.cdf((a - mu) / se)
    m = meta(W, "sampling-distributions", "CLT for the sample mean", "s2w8-clt-mean", diff, trap="use σ²/n for the variance of the mean",
             hint="$\\bar X \\approx N(\\mu, \\sigma^2/n)$ for large n.",
             expl=f"$\\mu = {mu}$, $\\sigma^2 = {var}$, SE $= \\sqrt{{{var}/{n}}} = {se:.4f}$; $z = ({a} - {mu})/{se:.4f} = {(a - mu) / se:.4f}$; $P(\\bar X > {a}) = 1 - F_Z(z) \\approx {val:.4f}$.")
    return nat(m, f"$X_1, …, X_{{{n}}}$ are i.i.d. {name}. Using the CLT, approximate $P(\\bar X > {a})$. (Decimal, 4 places.)", round(float(val), 4), tolerance=0.002)


THEORY = [
    ("If two random variables have the same MGF (finite near 0), they have the same distribution.", True, "The MGF determines the distribution."),
    ("The MGF of $X + Y$ is $M_X(t) + M_Y(t)$ for independent $X, Y$.", False, "It is the product $M_X(t) M_Y(t)$."),
    ("For a normal population, $\\bar X$ and $S^2$ are independent.", True, "A special property of normal samples."),
    ("$E[S^2] = \\sigma^2$ when $S^2$ uses the divisor $n - 1$.", True, "That is why $n - 1$ is used."),
    ("The $t$ distribution has lighter tails than the standard normal.", False, "It has heavier tails; it approaches $N(0, 1)$ as the degrees of freedom grow."),
    ("$M_X(0) = 1$ for every random variable whose MGF exists.", True, "$E[e^{0}] = 1$."),
]


def comp_group(rng):
    p = rand_pmf(rng, [0, 1, 2], rng.choice([4, 5, 8]))
    M = mgf(p)
    m1 = sp.diff(M, t).subs(t, 0)
    m2 = sp.diff(M, t, 2).subs(t, 0)
    n = rng.choice([2, 3])
    Mtex = " + ".join(f"{ftex(p[k])}" + ("" if k == 0 else f"e^{{{'' if k == 1 else k}t}}") for k in sorted(p))
    pm = meta(W, "mgf", "one MGF, three questions", "s2w8-comp-mgf", "medium", hint="Differentiate at 0.", expl="Computed with sympy.")
    shared = f"$X$ has MGF $M_X(t) = {Mtex}$, and $X_1, …, X_{{{n}}}$ are i.i.d. copies of $X$."
    c1 = nat(meta(W, "mgf", "moments from an MGF", "s2w8-comp-mgf-a", "easy", hint="$M'(0)$.", expl=f"$E[X] = {sp.latex(m1)}$."), "Find $E[X]$. (Decimal, 4 places.)",
             round(float(m1), 4), tolerance=0.001)
    c2 = nat(meta(W, "mgf", "moments from an MGF", "s2w8-comp-mgf-b", "medium", trap="subtract the squared mean", hint="$M''(0) - M'(0)^2$.", expl=f"$Var(X) = {sp.latex(sp.nsimplify(m2 - m1 ** 2))}$."),
             "Find $Var(X)$. (Decimal, 4 places.)", round(float(m2 - m1 ** 2), 4), tolerance=0.001)
    c3 = nat(meta(W, "mgf", "MGF of a sum of i.i.d. variables", "s2w8-comp-mgf-c", "medium", hint=f"$Var(S) = {n} Var(X)$.", expl=f"$Var(S) = {n} \\cdot {sp.latex(sp.nsimplify(m2 - m1 ** 2))}$."),
             f"Find $Var(X_1 + \\dots + X_{{{n}}})$. (Decimal, 4 places.)", round(float(n * (m2 - m1 ** 2)), 4), tolerance=0.001)
    return comprehension(pm, shared, [c1, c2, c3])


def generate(rng: random.Random) -> list[dict]:
    wk.used.clear()
    items = [
        mgf_sum(rng, "medium"), mgf_sum(rng, "hard"), mgf_moment(rng, "medium"), mgf_moment(rng, "hard"), identify(rng, "easy"), identify(rng, "medium"),
        xbar_prob(rng, "medium"), xbar_prob(rng, "hard"), sampling_dist(rng, "medium"), sampling_dist(rng, "easy"), clt_mean(rng, "hard"),
        wk.theory_pq(rng, "easy", THEORY, "mgf", "MGF and sampling facts", "s2w8-theory-pq"),
        wk.theory_pq(rng, "medium", THEORY, "sampling-distributions", "MGF and sampling facts", "s2w8-theory-pq"),
    ]
    items += comp_group(rng)
    return items
