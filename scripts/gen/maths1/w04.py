"""Maths 1 Week 4: Algebra of polynomials, graphs (official title).
Patterns: remainder/factor theorem, division, roots with multiplicity (cross vs touch), end behaviour, turning points,
building a polynomial from roots. Answers come from sympy."""
from __future__ import annotations

import random

import sympy as sp

from scripts.gen.lib import comprehension, mcq, mcq_fixed, msq, nat
from scripts.gen.maths1._util import KNOW, Week, meta, near

W = 4
wk = Week(W)
x = sp.symbols("x")


def rand_poly(rng, deg):
    while True:
        cs = [rng.randint(-5, 5) for _ in range(deg + 1)]
        if cs[0]:
            return sp.Poly(cs, x).as_expr()


def remainder(rng, diff):
    f = rand_poly(rng, rng.choice([3, 4]))
    a = rng.choice([-3, -2, -1, 1, 2, 3])
    val = f.subs(x, a)
    m_ = meta(W, "polynomials", "remainder theorem", "m1-poly-remainder", diff, trap="dividing by x − a gives remainder f(a); by x + a it is f(−a)",
              hint="Remainder on division by $x - a$ is $f(a)$.", expl=f"f({a}) = {val}.")
    return nat(m_, f"Find the remainder when $f(x) = {sp.latex(f)}$ is divided by ${sp.latex(x - a)}$.", int(val))


def factor_k(rng, diff):
    """f(x) = x^3 + p x^2 + k x + q has factor (x - a): solve for k."""
    while True:
        a = rng.choice([-2, -1, 1, 2, 3])
        p, q = rng.randint(-4, 4), rng.randint(-6, 6)
        k = sp.Rational(-(a ** 3 + p * a ** 2 + q), a)
        if k.q == 1:
            break
    K = sp.symbols("k")
    m_ = meta(W, "polynomials", "factor theorem", "m1-factor-k", diff, hint="$(x - a)$ is a factor exactly when $f(a) = 0$.", expl=f"f({a}) = 0 ⇒ k = {k}.")
    return nat(m_, f"For what value of $k$ is ${sp.latex(x - a)}$ a factor of ${sp.latex(x ** 3 + p * x ** 2 + K * x + q)}$?", int(k))


def quotient(rng, diff):
    g = rand_poly(rng, 2)
    a = rng.choice([-2, -1, 1, 2])
    r = rng.randint(-5, 5)
    f = sp.expand((x - a) * g + r)
    qv = sp.Poly(g, x)
    c = qv.coeffs()[-2] if len(qv.coeffs()) > 1 else 0
    m_ = meta(W, "polynomials", "polynomial division", "m1-poly-division", diff, hint="Long or synthetic division.",
              expl=f"Quotient ${sp.latex(g)}$, remainder {r}.")
    return nat(m_, f"When ${sp.latex(f)}$ is divided by ${sp.latex(x - a)}$, what is the coefficient of $x$ in the quotient?", int(sp.Poly(g, x).coeff_monomial(x)))


def multiplicity(rng, diff):
    roots = rng.sample([-4, -3, -2, -1, 0, 1, 2, 3, 4], 3)
    mults = [rng.choice([1, 2, 3]) for _ in roots]
    while all(m == mults[0] for m in mults):
        mults = [rng.choice([1, 2, 3]) for _ in roots]
    f = sp.Mul(*[(x - r) ** m for r, m in zip(roots, mults)])
    touch = [r for r, m in zip(roots, mults) if m % 2 == 0]
    m_ = meta(W, "polynomials", "multiplicity of roots", "m1-poly-mult", diff, trap="even multiplicity: the graph touches the x-axis and turns back",
              hint="Odd multiplicity crosses, even multiplicity touches.", expl="Touches at " + (", ".join(map(str, touch)) or "none") + ".")
    return msq(m_, f"The graph of $f(x) = {sp.latex(f)}$ touches the x-axis without crossing it at which x-intercepts?",
               [(f"$x = {r}$", r in touch) for r in roots] + [("It crosses at every intercept", not touch)], rng)


def end_behaviour(rng, diff):
    deg = rng.choice([3, 4, 5, 6])
    lead = rng.choice([-3, -2, -1, 1, 2, 3])
    f = sp.expand(lead * x ** deg + rand_poly(rng, deg - 1))
    left = "+\\infty" if (lead > 0) == (deg % 2 == 0) else "-\\infty"
    right = "+\\infty" if lead > 0 else "-\\infty"
    good = f"$x \\to -\\infty: f \\to {left}$; $x \\to +\\infty: f \\to {right}$"
    opts = [f"$x \\to -\\infty: f \\to {l}$; $x \\to +\\infty: f \\to {r}$" for l in ("+\\infty", "-\\infty") for r in ("+\\infty", "-\\infty")]
    m_ = meta(W, "polynomials", "end behaviour", "m1-end-behaviour", diff, trap="only the leading term matters: its degree parity and sign",
              hint="Look at the leading term.", expl=f"Leading term ${sp.latex(lead * x ** deg)}$.")
    return mcq_fixed(m_, f"Describe the end behaviour of $f(x) = {sp.latex(f)}$.", opts, good)


def turning_points(rng, diff):
    kind = rng.choice(["max", "actual"])
    if kind == "max":
        deg = rng.randint(3, 7)
        f = sp.expand(rng.choice([1, -1, 2]) * x ** deg + rand_poly(rng, deg - 2))
        val, q, why = deg - 1, f"What is the maximum possible number of turning points of $f(x) = {sp.latex(f)}$?", f"At most degree − 1 = {deg - 1}."
    else:
        roots = sorted(rng.sample(range(-4, 5), 3))
        f = sp.expand((x - roots[0]) * (x - roots[1]) * (x - roots[2]))
        val = len([r for r in sp.solve(sp.diff(f, x), x) if r.is_real])
        q, why = f"How many turning points does $f(x) = {sp.latex(f)}$ have?", f"$f'(x) = {sp.latex(sp.diff(f, x))}$ has {val} real roots, each a sign change."
    m_ = meta(W, "polynomials", "turning points", "m1-turning", diff, trap="a degree-n polynomial has at most n − 1 turning points" if kind == "max" else None,
              hint="Turning points are where f' changes sign.", expl=why)
    return nat(m_, q, val)


def from_roots(rng, diff):
    roots = rng.sample([-3, -2, -1, 1, 2, 3], 3)
    f = sp.expand((x - roots[0]) * (x - roots[1]) * (x - roots[2]))
    ask = rng.choice(["x2", "const"])
    val = sp.Poly(f, x).coeff_monomial(x ** 2 if ask == "x2" else 1)
    m_ = meta(W, "polynomials", "polynomial from its roots", "m1-poly-create", diff, trap="a root r gives the factor (x − r)",
              hint="Multiply out $(x - r_1)(x - r_2)(x - r_3)$.", expl=f"$f(x) = {sp.latex(f)}$.")
    what = "the coefficient of $x^2$" if ask == "x2" else "the constant term"
    return nat(m_, f"A monic cubic has roots {roots[0]}, {roots[1]} and {roots[2]}. Find {what}.", int(val))


THEORY = [
    ("A polynomial of degree n has at most n real roots.", True, "Fundamental bound."),
    ("A polynomial of odd degree always has at least one real root.", True, "Opposite end behaviours + continuity."),
    ("The sum of two degree-3 polynomials always has degree 3.", False, "Leading terms can cancel."),
    ("If $f(2) = 0$ then $(x + 2)$ is a factor of $f(x)$.", False, "$(x - 2)$ is the factor."),
    ("The product of a degree-2 and a degree-3 polynomial has degree 5.", True, "Degrees add."),
    ("A degree-4 polynomial must have 3 turning points.", False, "At most 3; $x^4$ has one."),
]


def comp_group(rng):
    roots = rng.sample([-3, -2, -1, 1, 2, 3], 2)
    mults = [1, 2]
    lead = rng.choice([1, -1])
    f = sp.expand(lead * (x - roots[0]) * (x - roots[1]) ** 2)
    pm = meta(W, "polynomials", "one polynomial, three questions", "m1-comp-poly", "medium", hint="Factor it first.", expl=f"$f(x) = {sp.latex(lead * (x - roots[0]) * (x - roots[1]) ** 2)}$.")
    shared = f"Consider the cubic polynomial function $f(x) = {sp.latex(f)}$, graphed over the whole real line."
    c1 = nat(meta(W, "polynomials", "remainder theorem", "m1-comp-poly-a", "easy", hint="Evaluate f.", expl=f"f(0) = {f.subs(x, 0)}."), "Find the y-intercept of $f$.", int(f.subs(x, 0)))
    c2 = mcq_fixed(meta(W, "polynomials", "multiplicity of roots", "m1-comp-poly-b", "medium", trap="repeated factor: touches", hint="Factor.",
                        expl=f"$x = {roots[1]}$ has multiplicity 2."),
                   "At which x-intercept does the graph touch (not cross) the axis?", [f"$x = {roots[0]}$", f"$x = {roots[1]}$", "Neither", "Both"], f"$x = {roots[1]}$")
    c3 = nat(meta(W, "polynomials", "remainder theorem", "m1-comp-poly-c", "medium", hint="f(a).", expl=f"f(4) = {f.subs(x, 4)}."),
             "Find the remainder when $f(x)$ is divided by $x - 4$.", int(f.subs(x, 4)))
    return comprehension(pm, shared, [c1, c2, c3])


def generate(rng: random.Random) -> list[dict]:
    wk.used.clear()
    items = [remainder(rng, "easy"), factor_k(rng, "medium"), quotient(rng, "medium"), multiplicity(rng, "medium"), multiplicity(rng, "hard"), end_behaviour(rng, "easy"),
             end_behaviour(rng, "medium"), turning_points(rng, "medium"), turning_points(rng, "hard"), from_roots(rng, "medium"), remainder(rng, "medium"),
             wk.theory_pq(rng, "easy", THEORY, "polynomials", "polynomial facts", "m1-theory-pq")]
    return items + comp_group(rng)
