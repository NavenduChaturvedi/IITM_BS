"""Stats 2 Week 5: Multiple continuous random variables, common models, limit theorems (taxonomy week title; derived).

Sub-topics: joint densities (normalising, probabilities, marginals over regions, conditional probabilities) |
mixtures | normal model and standardisation | law of large numbers and CLT (model choice, tail thresholds).
Joint-density answers are exact sympy double integrals; normal probabilities and quantiles use scipy.stats.norm.
"""
from __future__ import annotations

import math
import random

import sympy as sp
from scipy.stats import norm

from scripts.gen.lib import comprehension, mcq, mcq_fixed, msq, nat
from scripts.gen.stats2._util import KNOW, Week, meta

W = 5
wk = Week(W)
x, y = sp.symbols("x y", real=True)

JOINTS = [  # (unnormalised density, region description, integration limits as (outer var, lo, hi, inner var, lo, hi))
    (x * y, "0 \\le x \\le 1,\\ 0 \\le y \\le 1", (x, 0, 1, y, 0, 1)),
    (x + y, "0 \\le x \\le 1,\\ 0 \\le y \\le 1", (x, 0, 1, y, 0, 1)),
    (sp.Integer(1), "0 \\le y \\le x \\le 1", (x, 0, 1, y, 0, x)),
    (x, "0 \\le y \\le x \\le 1", (x, 0, 1, y, 0, x)),
    (x * y ** 2, "0 \\le x \\le 2,\\ 0 \\le y \\le 1", (x, 0, 2, y, 0, 1)),
]


def tex(e) -> str:
    return sp.latex(sp.nsimplify(e))


def integ(f, lim, cond=None):
    ov, olo, ohi, iv, ilo, ihi = lim
    if cond is None:
        return sp.integrate(sp.integrate(f, (iv, ilo, ihi)), (ov, olo, ohi))
    return sp.integrate(sp.Piecewise((f, cond), (0, True)), (iv, ilo, ihi), (ov, olo, ohi))


def joint_md(g, region) -> str:
    body = f"\\left({tex(g)}\\right)" if isinstance(g, sp.Add) else ("" if g == 1 else tex(g))
    sep = "\\," + body if body else ""
    return f"$f(x, y) = c{sep}$ for ${region}$, and $0$ otherwise"


def joint_const(rng, diff):
    g, region, lim = wk.draw(rng, JOINTS)
    k = 1 / integ(g, lim)
    m = meta(W, "joint-continuous-rvs", "normalising a joint density", "s2w5-normalize-const", diff, trap="integrate over the region, not the whole square" if "\\le x \\le 1" in region and "y \\le x" in region else None,
             hint="Choose c so that the double integral over the region is 1.", expl=f"$\\iint {tex(g)}\\,dA = {tex(1 / k)}$, so $c = {tex(k)}$.")
    return nat(m, f"$(X, Y)$ has joint density {joint_md(g, region)}. Find $c$. (Decimal, 4 places.)", round(float(k), 4), tolerance=0.001)


def joint_prob(rng, diff):
    g, region, lim = wk.draw(rng, JOINTS[:2] + JOINTS[4:])
    k = 1 / integ(g, lim)
    ev, cond = rng.choice([("X < Y", x < y), ("X + Y < 1", x + y < 1), ("X < 1/2", x < sp.Rational(1, 2))])
    pr = sp.nsimplify(integ(k * g, lim, cond))
    m = meta(W, "joint-continuous-rvs", "probability from a joint density", "s2w5-joint-prob", diff, trap="set the limits from the event and the support together",
             hint="Integrate the joint density over the part of the support where the event holds.", expl=f"$c = {tex(k)}$; $P({ev}) = {tex(pr)} \\approx {float(pr):.4f}$.")
    return nat(m, f"$(X, Y)$ has joint density {joint_md(g, region)} (c is the normalising constant). Find $P({ev})$. (Decimal, 4 places.)", round(float(pr), 4), tolerance=0.001)


def marginal_region(rng, diff):
    """Seen pattern: marginal density for a uniform region."""
    a = rng.choice([1, 2])
    kind = rng.choice(["triangle", "triangle2"])
    x0 = sp.Rational(rng.randint(1, 3), 4) * a
    if kind == "triangle":  # uniform on 0 <= y <= x <= a: area a^2/2, f_X(x) = x / (a^2/2)
        val = x0 / (sp.Rational(a * a, 2))
        region = f"0 \\le y \\le x \\le {a}"
        expl = f"Area $= {tex(sp.Rational(a * a, 2))}$, density $= {tex(2 / sp.Integer(a * a))}$; $f_X(x) = \\int_0^x {tex(2 / sp.Integer(a * a))}\\,dy$, so $f_X({tex(x0)}) = {tex(val)}$."
    else:  # uniform on x + y <= a, x, y >= 0: f_X(x) = (a - x) / (a^2/2)
        val = (a - x0) / sp.Rational(a * a, 2)
        region = f"x \\ge 0,\\ y \\ge 0,\\ x + y \\le {a}"
        expl = f"Area $= {tex(sp.Rational(a * a, 2))}$; $f_X(x) = ({a} - x) / {tex(sp.Rational(a * a, 2))}$, so $f_X({tex(x0)}) = {tex(val)}$."
    m = meta(W, "joint-continuous-rvs", "marginal density of a uniform region", "s2w5-marginal-uniform-region", diff, trap="the joint density is 1/area, and the y-range depends on x",
             hint="Uniform on a region: joint density = 1/area; integrate out y over its range for that x.", expl=expl)
    return nat(m, f"$(X, Y)$ is uniformly distributed on the region ${region}$. Find the marginal density $f_X({tex(x0)})$. (Decimal, 4 places.)", round(float(val), 4), tolerance=0.001)


def cond_joint(rng, diff):
    """Seen pattern: conditional probability from a continuous joint density."""
    g, region, lim = wk.draw(rng, [JOINTS[0], JOINTS[1], JOINTS[4]])
    k = 1 / integ(g, lim)
    a, b = sp.Rational(1, 2), sp.Rational(1, 2)
    num = integ(k * g, lim, sp.And(x < a, y < b))
    den = integ(k * g, lim, y < b)
    val = sp.nsimplify(num / den)
    m = meta(W, "joint-continuous-rvs", "conditional probability from a joint density", "s2w5-cond-prob-joint", diff, trap="divide by P(Y < 1/2), not by 1",
             hint="$P(X < a \\mid Y < b) = P(X < a, Y < b) / P(Y < b)$.", expl=f"${tex(num)} / {tex(den)} = {tex(val)} \\approx {float(val):.4f}$.")
    return nat(m, f"$(X, Y)$ has joint density {joint_md(g, region)} (c is the normalising constant). Find $P(X < \\tfrac{{1}}{{2}} \\mid Y < \\tfrac{{1}}{{2}})$. (Decimal, 4 places.)",
               round(float(val), 4), tolerance=0.001)


def mixture(rng, diff):
    """Seen pattern: mixture marginal."""
    p = rng.choice([sp.Rational(1, 2), sp.Rational(1, 3), sp.Rational(1, 4)])
    b1, b2 = rng.choice([(1, 2), (1, 3), (2, 4)])
    t = sp.Rational(rng.choice([1, 2, 3]), 2)
    f1, f2 = min(t / b1, 1), min(t / b2, 1)
    val = p * f1 + (1 - p) * f2
    m = meta(W, "standard-distributions", "mixture distribution", "s2w5-mixture-marginal", diff, trap="weight each branch by its probability",
             hint="Total probability: $P(Y \\le t) = p\\,P(Y \\le t \\mid A) + (1 - p)\\,P(Y \\le t \\mid A^c)$.",
             expl=f"${tex(p)} \\cdot {tex(f1)} + {tex(1 - p)} \\cdot {tex(f2)} = {tex(val)} \\approx {float(val):.4f}$.")
    return nat(m, f"A coin with $P(\\text{{heads}}) = {tex(p)}$ is tossed. On heads, $Y \\sim \\text{{Uniform}}(0, {b1})$; on tails, $Y \\sim \\text{{Uniform}}(0, {b2})$. "
                  f"Find $P(Y \\le {tex(t)})$. (Decimal, 4 places.)", round(float(val), 4), tolerance=0.001)


def standardize(rng, diff):
    """Seen pattern: standardize to Z and pick the F_Z expression."""
    mu, sd = rng.choice([(50, 10), (100, 15), (20, 4), (70, 5)])
    a = mu + rng.choice([-2, -1, 1, 2, 3]) * sd // 2
    kind = rng.choice(["lt", "gt"])
    z = sp.Rational(a - mu, sd)
    good = f"$F_Z({tex(z)})$" if kind == "lt" else f"$1 - F_Z({tex(z)})$"
    # F_Z(-z) = 1 - F_Z(z) by symmetry, so neither symmetric form may appear as a distractor
    equal = {good, f"$1 - F_Z({tex(-z)})$" if kind == "lt" else f"$F_Z({tex(-z)})$"}
    cands = [f"$F_Z({tex(sp.Rational(a - mu, sd * sd))})$", f"$1 - F_Z({tex(z)})$" if kind == "lt" else f"$F_Z({tex(z)})$",
             f"$F_Z({tex(sp.Rational(a, sd))})$", f"$1 - F_Z({tex(sp.Rational(a - mu, sd * sd))})$", f"$F_Z({tex(z + 1)})$"]
    wrong = [w for w in dict.fromkeys(cands) if w not in equal][:3]
    ev = f"X < {a}" if kind == "lt" else f"X > {a}"
    m = meta(W, "normal-standardization", "standardising a normal variable", "s2w5-standardize", diff, trap="divide by the standard deviation, not the variance",
             hint="$Z = (X - \\mu)/\\sigma$.", expl=f"$z = ({a} - {mu})/{sd} = {tex(z)}$, so $P({ev}) = $ {good}.")
    return mcq(m, f"$X \\sim N({mu}, {sd * sd})$ (mean {mu}, variance {sd * sd}). Which expression equals $P({ev})$? ($F_Z$ is the standard normal CDF.)", good, wrong, rng)


def clt_model(rng, diff):
    n = rng.choice([30, 40, 50, 100])
    dist = rng.choice([("Bernoulli(0.3)", 0.3, 0.21), ("Poisson(2)", 2, 2), ("Uniform(0, 1)", 0.5, 1 / 12), ("Exponential with mean 2", 2, 4)])
    name, mu, var = dist
    good = f"$N({n * mu:g}, {n * var:g})$"
    wrong = [f"$N({mu:g}, {var:g})$", f"$N({n * mu:g}, {var:g})$", f"$N({n * mu:g}, {math.sqrt(n * var):.4g})$", f"$N({mu:g}, {var / n:.4g})$"]
    wrong = [w for w in dict.fromkeys(wrong) if w != good][:3]
    m = meta(W, "clt", "CLT model for a sum", "s2w5-clt-model", diff, trap="the sum's variance is n·σ², and N(·,·) takes the variance",
             hint="$S_n \\approx N(n\\mu, n\\sigma^2)$ for large n.", expl=f"$\\mu = {mu:g}$, $\\sigma^2 = {var:g}$, so $S_{{{n}}} \\approx$ {good}.")
    return mcq(m, f"$X_1, …, X_{{{n}}}$ are i.i.d. {name}. By the CLT, which normal distribution (written $N(\\text{{mean}}, \\text{{variance}})$) approximates $S = X_1 + \\dots + X_{{{n}}}$?",
               good, wrong, rng)


def clt_threshold(rng, diff):
    """Seen pattern: CLT tail probability to find a threshold."""
    n = rng.choice([36, 49, 64, 100])
    mu, sd = rng.choice([(5, 2), (10, 3), (2, 1)])
    alpha = rng.choice([0.05, 0.1, 0.025])
    z = norm.ppf(1 - alpha)
    t = n * mu + z * math.sqrt(n) * sd
    m = meta(W, "clt", "CLT threshold", "s2w5-clt-threshold", diff, trap="use √n·σ for the sum's standard deviation",
             hint=f"$S \\approx N(n\\mu, n\\sigma^2)$; solve $P(S > t) = {alpha}$ with $z_{{{alpha}}} = {z:.4f}$.",
             expl=f"$t = {n}({mu}) + {z:.4f} \\cdot \\sqrt{{{n}}} \\cdot {sd} = {t:.2f}$.")
    return nat(m, f"Each of {n} independent jobs takes a random time with mean {mu} min and standard deviation {sd} min. Using the CLT, find $t$ such that the total time exceeds $t$ "
                  f"with probability {alpha}. (Use $z$ with $P(Z > z) = {alpha}$, i.e. $z \\approx {z:.4f}$; answer to 2 decimals.)", round(t, 2), tolerance=0.1)


THEORY = [
    ("By the weak law of large numbers, the sample mean of i.i.d. variables with finite mean converges in probability to the mean.", True, "That is the WLLN."),
    ("The CLT says the individual $X_i$ become normal as $n$ grows.", False, "It is the (standardised) sum or mean that becomes approximately normal."),
    ("If $X \\sim N(\\mu, \\sigma^2)$ then $aX + b \\sim N(a\\mu + b, a^2\\sigma^2)$.", True, "Linear transforms of normals are normal."),
    ("The sum of two independent normal variables is normal.", True, "Means and variances add."),
    ("For a joint density, $f(x, y) \\le 1$ everywhere.", False, "Densities can exceed 1; only the total integral is 1."),
    ("If the joint density factorises as $f(x, y) = g(x)h(y)$ on a rectangle, then $X$ and $Y$ are independent.", True, "Factorisation on a product region gives independence."),
]


def comp_group(rng):
    g, region, lim = JOINTS[2]  # uniform on the triangle 0 <= y <= x <= 1
    k = 1 / integ(g, lim)
    pr = integ(k * g, lim, x + y < 1)
    x0 = sp.Rational(rng.choice([1, 2, 3]), 4)
    fx = 2 * x0
    pm = meta(W, "joint-continuous-rvs", "uniform on a triangle", "s2w5-comp-joint", "medium", hint="Density = 1/area.", expl="Computed exactly with sympy.")
    shared = f"$(X, Y)$ is uniformly distributed on the triangle ${region}$."
    c1 = nat(meta(W, "joint-continuous-rvs", "normalising a joint density", "s2w5-comp-joint-a", "easy", hint="1/area.", expl=f"Area $1/2$, so the density is ${tex(k)}$."),
             "What is the value of the joint density inside the triangle?", float(k), tolerance=0.001)
    c2 = nat(meta(W, "joint-continuous-rvs", "marginal density of a uniform region", "s2w5-comp-joint-b", "medium", hint="Integrate y from 0 to x.", expl=f"$f_X(x) = 2x$, so $f_X({tex(x0)}) = {tex(fx)}$."),
             f"Find $f_X({tex(x0)})$. (Decimal, 4 places.)", round(float(fx), 4), tolerance=0.001)
    c3 = nat(meta(W, "joint-continuous-rvs", "probability from a joint density", "s2w5-comp-joint-c", "hard", trap="the line x + y = 1 cuts the triangle", hint="Area of the part with x + y < 1, times 2.",
                  expl=f"$P(X + Y < 1) = {tex(pr)}$."), "Find $P(X + Y < 1)$. (Decimal, 4 places.)", round(float(pr), 4), tolerance=0.001)
    return comprehension(pm, shared, [c1, c2, c3])


def generate(rng: random.Random) -> list[dict]:
    wk.used.clear()
    items = [
        joint_const(rng, "easy"), joint_prob(rng, "medium"), joint_prob(rng, "hard"), marginal_region(rng, "medium"), marginal_region(rng, "hard"),
        cond_joint(rng, "hard"), mixture(rng, "medium"), standardize(rng, "easy"), standardize(rng, "medium"), clt_model(rng, "medium"), clt_model(rng, "easy"),
        clt_threshold(rng, "hard"),
        wk.theory_pq(rng, "easy", THEORY, "clt", "limit theorem and normal facts", "s2w5-theory-pq"),
        wk.theory_pq(rng, "medium", THEORY, "joint-continuous-rvs", "limit theorem and normal facts", "s2w5-theory-pq"),
    ]
    items += comp_group(rng)
    return items
