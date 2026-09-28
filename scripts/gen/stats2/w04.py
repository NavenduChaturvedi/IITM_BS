"""Stats 2 Week 4: Continuous random variables (taxonomy week title; derived).

Sub-topics: PDFs and CDFs (normalising constant, probabilities, CDF values) | expectation, variance and median of a
continuous RV | exponential and uniform models (memorylessness) | conditional density given an event.
Every answer is computed exactly with sympy integration, then rounded to 4 decimals.
"""
from __future__ import annotations

import random

import sympy as sp

from scripts.gen.lib import comprehension, mcq, mcq_fixed, msq, nat
from scripts.gen.stats2._util import KNOW, Week, meta

W = 4
wk = Week(W)
x = sp.Symbol("x", real=True)
c = sp.Symbol("c", positive=True)

SHAPES = [  # (unnormalised density, lower, upper)
    (x ** 2, 0, 3), (x, 0, 2), (1 - x / 4, 0, 4), (x * (2 - x), 0, 2), (sp.sqrt(x), 0, 4), (x ** 3, 0, 2), (4 - x ** 2, 0, 2),
]


def tex(e) -> str:
    return sp.latex(sp.nsimplify(e))


def density(rng):
    g, lo, hi = wk.draw(rng, SHAPES)
    k = 1 / sp.integrate(g, (x, lo, hi))
    return g, lo, hi, sp.nsimplify(k)


def pdf_md(g, lo, hi, const="c") -> str:
    body = f"\\left({tex(g)}\\right)" if isinstance(sp.nsimplify(g), sp.Add) else tex(g)
    return f"$f(x) = {const}\\,{body}$ for ${lo} \\le x \\le {hi}$, and $0$ otherwise"


def normalize_const(rng, diff):
    g, lo, hi, k = density(rng)
    m = meta(W, "continuous-rv-pdf-cdf", "normalising constant", "s2w4-normalize-const", diff, trap="integrate over the support only",
             hint="Choose c so that the density integrates to 1 over its support.", expl=f"$\\int_{{{lo}}}^{{{hi}}} {tex(g)}\\,dx = {tex(1 / k)}$, so $c = {tex(k)} \\approx {float(k):.4f}$.")
    return nat(m, f"A random variable $X$ has density {pdf_md(g, lo, hi)}. Find $c$. (Decimal, 4 places.)", round(float(k), 4), tolerance=0.001)


def prob_interval(rng, diff):
    g, lo, hi, k = density(rng)
    a = sp.Rational(rng.randint(1, 3 * hi - 1), 3) if hi > 1 else sp.Rational(1, 2)
    a = min(a, hi - sp.Rational(1, 2))
    kind = rng.choice(["lt", "gt"])
    pr = sp.integrate(k * g, (x, lo, a)) if kind == "lt" else sp.integrate(k * g, (x, a, hi))
    m = meta(W, "continuous-rv-pdf-cdf", "probability from a PDF", "s2w4-prob", diff, trap="first find c" if diff != "easy" else None,
             hint="Find c, then integrate the density over the event.", expl=f"$c = {tex(k)}$; $P = {tex(pr)} \\approx {float(pr):.4f}$.")
    ev = f"X < {tex(a)}" if kind == "lt" else f"X > {tex(a)}"
    return nat(m, f"$X$ has density {pdf_md(g, lo, hi)} (with $c$ the normalising constant). Find $P({ev})$. (Decimal, 4 places.)", round(float(pr), 4), tolerance=0.001)


def mean_var(rng, diff, ask):
    g, lo, hi, k = density(rng)
    f = k * g
    ex = sp.integrate(x * f, (x, lo, hi))
    vx = sp.integrate(x * x * f, (x, lo, hi)) - ex ** 2
    val = ex if ask == "mean" else vx
    m = meta(W, "continuous-rv-pdf-cdf", "mean and variance of a continuous RV", f"s2w4-{ask}", diff, trap="Var = E[X²] − E[X]²" if ask == "var" else None,
             hint="$E[X] = \\int x f(x)\\,dx$, $E[X^2] = \\int x^2 f(x)\\,dx$.", expl=f"$c = {tex(k)}$, $E[X] = {tex(ex)}$, $Var(X) = {tex(vx)}$.")
    return nat(m, f"$X$ has density {pdf_md(g, lo, hi)} (with $c$ the normalising constant). Find ${'E[X]' if ask == 'mean' else 'Var(X)'}$. (Decimal, 4 places.)",
               round(float(val), 4), tolerance=0.001)


def median(rng, diff):
    g, lo, hi, k = wk.draw(rng, [(x, 0, 2), (x ** 2, 0, 3), (x ** 3, 0, 2), (sp.sqrt(x), 0, 4)]) + (None,)
    k = 1 / sp.integrate(g, (x, lo, hi))
    t = sp.Symbol("t", positive=True)
    F = sp.integrate(k * g.subs(x, t), (t, lo, x))
    sols = [s for s in sp.solve(sp.Eq(F, sp.Rational(1, 2)), x) if s.is_real and lo <= s <= hi]
    med = sols[0]
    m = meta(W, "continuous-rv-pdf-cdf", "median of a continuous RV", "s2w4-median", diff, trap="the median solves F(m) = 1/2, it is not the mean",
             hint="Find the CDF, then solve $F(m) = 1/2$.", expl=f"$F(x) = {tex(F)}$ on the support; $F(m) = 1/2$ gives $m = {tex(med)} \\approx {float(med):.4f}$.")
    return nat(m, f"$X$ has density {pdf_md(g, lo, hi)} (with $c$ the normalising constant). Find the median of $X$. (Decimal, 4 places.)", round(float(med), 4), tolerance=0.001)


def exponential(rng, diff):
    lam = rng.choice([sp.Rational(1, 2), sp.Rational(1, 3), 2, sp.Rational(1, 4)])
    s, t = rng.choice([1, 2, 3]), rng.choice([1, 2, 4])
    kind = rng.choice(["memoryless", "tail"])
    if kind == "memoryless":
        val = sp.exp(-lam * t)
        q = f"Find $P(X > {s + t} \\mid X > {s})$."
        expl = f"Memorylessness: $P(X > {s + t} \\mid X > {s}) = P(X > {t}) = e^{{-{tex(lam)} \\cdot {t}}} \\approx {float(val):.4f}$."
    else:
        val = sp.exp(-lam * s) - sp.exp(-lam * (s + t))
        q = f"Find $P({s} < X < {s + t})$."
        expl = f"$e^{{-{tex(lam)} \\cdot {s}}} - e^{{-{tex(lam)} \\cdot {s + t}}} \\approx {float(val):.4f}$."
    m = meta(W, "continuous-rv-pdf-cdf", "exponential model", f"s2w4-exp-{kind}", diff, trap="the past does not matter for an exponential" if kind == "memoryless" else None,
             hint="For Exp($\\lambda$), $P(X > t) = e^{-\\lambda t}$.", expl=expl)
    return nat(m, f"$X \\sim \\text{{Exp}}(\\lambda = {tex(lam)})$. {q} (Decimal, 4 places.)", round(float(val), 4), tolerance=0.001)


def cond_density(rng, diff):
    g, lo, hi, k = density(rng)
    a = sp.Rational(hi, 2)
    b = sp.Rational(3 * hi, 4)
    num = sp.integrate(k * g, (x, a, b))
    den = sp.integrate(k * g, (x, a, hi))
    val = num / den
    m = meta(W, "conditional-density", "conditioning on an event", "s2w4-cond", diff, trap="divide by the probability of the conditioning event",
             hint="$P(X < b \\mid X > a) = P(a < X < b) / P(X > a)$.", expl=f"${tex(num)} / {tex(den)} = {tex(val)} \\approx {float(val):.4f}$.")
    return nat(m, f"$X$ has density {pdf_md(g, lo, hi)} (with $c$ the normalising constant). Find $P(X < {tex(b)} \\mid X > {tex(a)})$. (Decimal, 4 places.)",
               round(float(val), 4), tolerance=0.001)


def uniform_q(rng, diff):
    a, b = rng.choice([(0, 10), (2, 8), (-3, 5), (1, 5)])
    lo, hi = sorted(rng.sample(range(a, b + 1), 2))
    ask = rng.choice(["prob", "var"])
    val = sp.Rational(hi - lo, b - a) if ask == "prob" else sp.Rational((b - a) ** 2, 12)
    m = meta(W, "continuous-rv-pdf-cdf", "uniform model", f"s2w4-uniform-{ask}", diff, hint="Uniform(a, b): density 1/(b − a); variance (b − a)²/12.",
             expl=f"{'Length ratio' if ask == 'prob' else 'Variance'} $= {tex(val)} \\approx {float(val):.4f}$.")
    q = f"$P({lo} < X < {hi})$" if ask == "prob" else "$Var(X)$"
    return nat(m, f"$X \\sim \\text{{Uniform}}({a}, {b})$. Find {q}. (Decimal, 4 places.)", round(float(val), 4), tolerance=0.001)


THEORY = [
    ("For a continuous random variable, $P(X = a) = 0$ for every $a$.", True, "A single point has zero length."),
    ("A probability density function can take values greater than 1.", True, "Only its integral must be 1 (e.g. Uniform(0, 0.5) has density 2)."),
    ("The CDF of a continuous random variable can decrease.", False, "Every CDF is non-decreasing."),
    ("For a continuous RV, $P(a < X < b) = P(a \\le X \\le b)$.", True, "Endpoints have probability 0."),
    ("The exponential distribution is memoryless.", True, "$P(X > s + t \\mid X > s) = P(X > t)$."),
    ("If $f$ is a density, then $f(x) = P(X = x)$.", False, "Densities are not probabilities; probabilities come from integrals."),
]


def comp_group(rng):
    g, lo, hi, k = density(rng)
    f = k * g
    a = sp.Rational(hi, 2)
    pr = sp.integrate(f, (x, lo, a))
    ex = sp.integrate(x * f, (x, lo, hi))
    pm = meta(W, "continuous-rv-pdf-cdf", "one density, three questions", "s2w4-comp-pdf", "medium", hint="Normalise first.", expl="Computed exactly with sympy.")
    shared = f"A random variable $X$ has density {pdf_md(g, lo, hi)}."
    c1 = nat(meta(W, "continuous-rv-pdf-cdf", "normalising constant", "s2w4-comp-pdf-a", "easy", hint="Total integral 1.", expl=f"$c = {tex(k)}$."),
             "Find $c$. (Decimal, 4 places.)", round(float(k), 4), tolerance=0.001)
    c2 = nat(meta(W, "continuous-rv-pdf-cdf", "probability from a PDF", "s2w4-comp-pdf-b", "medium", hint="Integrate from the lower end.", expl=f"$F({tex(a)}) = {tex(pr)}$."),
             f"Find $P(X \\le {tex(a)})$. (Decimal, 4 places.)", round(float(pr), 4), tolerance=0.001)
    c3 = nat(meta(W, "continuous-rv-pdf-cdf", "mean and variance of a continuous RV", "s2w4-comp-pdf-c", "medium", hint="$\\int x f(x) dx$.", expl=f"$E[X] = {tex(ex)}$."),
             "Find $E[X]$. (Decimal, 4 places.)", round(float(ex), 4), tolerance=0.001)
    return comprehension(pm, shared, [c1, c2, c3])


def generate(rng: random.Random) -> list[dict]:
    wk.used.clear()
    items = [
        normalize_const(rng, "easy"), normalize_const(rng, "medium"), prob_interval(rng, "medium"), prob_interval(rng, "hard"),
        mean_var(rng, "medium", "mean"), mean_var(rng, "hard", "var"), median(rng, "hard"), exponential(rng, "medium"), exponential(rng, "hard"),
        cond_density(rng, "hard"), uniform_q(rng, "easy"), uniform_q(rng, "easy"),
        wk.theory_pq(rng, "easy", THEORY, "continuous-rv-pdf-cdf", "continuous RV facts", "s2w4-theory-pq"),
        wk.theory_pq(rng, "medium", THEORY, "continuous-rv-pdf-cdf", "continuous RV facts", "s2w4-theory-pq"),
    ]
    items += comp_group(rng)
    return items
