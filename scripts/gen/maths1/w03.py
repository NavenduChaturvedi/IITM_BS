"""Maths 1 Week 3: Quadratic functions (official title).
Patterns: vertex, maximum/minimum value (incl. word problems), discriminant and nature of roots, sum/product of roots,
parameter for equal roots, quadratic inequalities. Answers come from sympy."""
from __future__ import annotations

import random

import sympy as sp

from scripts.gen.lib import comprehension, mcq, mcq_fixed, msq, nat
from scripts.gen.maths1._util import KNOW, Week, meta, near

W = 3
wk = Week(W)
x = sp.symbols("x")


def quad(rng, a_choices=(-3, -2, -1, 1, 2, 3)):
    a = rng.choice(a_choices)
    h, k = rng.randint(-5, 5), rng.randint(-9, 9)
    return sp.expand(a * (x - h) ** 2 + k), a, h, k


def vertex(rng, diff):
    f, a, h, k = quad(rng)
    ask = rng.choice(["x", "y"])
    m_ = meta(W, "quadratics", "vertex of a parabola", "m1-vertex", diff, trap="the vertex x-coordinate is −b/(2a), mind the sign",
              hint="Complete the square, or use x = −b/(2a).", expl=f"$f(x) = {sp.latex(a * (x - h) ** 2 + k)}$: vertex $({h}, {k})$.")
    return nat(m_, f"Find the {'x' if ask == 'x' else 'y'}-coordinate of the vertex of $f(x) = {sp.latex(f)}$.", h if ask == "x" else k)


def extremum(rng, diff):
    kind = wk.draw(rng, ["profit", "projectile", "area"])
    if kind == "profit":
        p0, a = rng.randint(20, 60), rng.choice([1, 2])
        R = sp.expand(-a * x ** 2 + 2 * a * p0 * x - rng.randint(50, 200))
        xv = p0
        val = R.subs(x, xv)
        q = f"A shop's daily profit (in ₹) when it sells a product at ₹$x$ is $P(x) = {sp.latex(R)}$. What is the maximum daily profit?"
    elif kind == "projectile":
        u, h0 = rng.choice([10, 20, 30, 40]), rng.randint(1, 10)
        H = -5 * x ** 2 + u * x + h0
        xv = sp.Rational(u, 10)
        val = H.subs(x, xv)
        q = f"A ball's height (m) after $t$ seconds is $h(t) = {sp.latex(H).replace('x', 't')}$. What is the maximum height reached?"
    else:
        L = rng.choice([40, 60, 80, 100, 120])
        A = x * (L - 2 * x)
        xv = sp.Rational(L, 4)
        val = A.subs(x, xv)
        q = f"A farmer fences a rectangular plot along a straight river with {L} m of fence (no fence on the river side). What is the largest possible area in m²?"
    m_ = meta(W, "quadratics", "maximum of a quadratic", "m1-quad-extremum", diff, trap="the maximum VALUE is f at the vertex, not the vertex x-coordinate",
              hint="The maximum of $ax^2 + bx + c$ ($a < 0$) is at $x = -b/(2a)$.", expl=f"Vertex at {xv}; maximum {val}.")
    return nat(m_, q, float(val))


def discriminant(rng, diff):
    kind = rng.choice(["two", "one", "none"])
    while True:
        a, b, c = rng.choice([1, 2, 3, -1, -2]), rng.randint(-8, 8), rng.randint(-8, 8)
        D = b * b - 4 * a * c
        if (kind == "two" and D > 0) or (kind == "one" and D == 0) or (kind == "none" and D < 0):
            break
    good = {"two": "Two distinct real roots", "one": "Exactly one (repeated) real root", "none": "No real roots"}[kind]
    m_ = meta(W, "quadratics", "nature of roots", "m1-discriminant", diff, hint="Compute $D = b^2 - 4ac$.", expl=f"D = {b}² − 4·{a}·{c} = {D}.")
    return mcq_fixed(m_, f"How many real roots does ${sp.latex(a * x ** 2 + b * x + c)} = 0$ have?",
                     ["Two distinct real roots", "Exactly one (repeated) real root", "No real roots", "Infinitely many roots"], good)


def equal_roots_k(rng, diff):
    """k x^2 + b x + c with equal roots -> b^2 = 4 k c; choose so k is an integer."""
    while True:
        c = rng.choice([1, 2, 3, 4, 6, 9])
        b = rng.choice([4, 6, 8, 12])
        if (b * b) % (4 * c) == 0:
            break
    k = b * b // (4 * c)
    K = sp.symbols("k")
    m_ = meta(W, "quadratics", "equal roots", "m1-equal-roots", diff, trap="equal roots means D = 0 (not D > 0)", hint="Set $b^2 - 4ac = 0$ and solve for $k$.",
              expl=f"{b}² = 4·k·{c} ⇒ k = {k}.")
    return nat(m_, f"For what positive value of $k$ does ${sp.latex(K * x ** 2 + b * x + c)} = 0$ have equal roots?", k)


def sum_product(rng, diff):
    r1, r2 = rng.sample([-5, -4, -3, -2, -1, 1, 2, 3, 4, 5, 6], 2)
    a = rng.choice([1, 2, 3])
    f = sp.expand(a * (x - r1) * (x - r2))
    ask = rng.choice(["sq", "recip"])
    if ask == "sq":
        val, what = r1 ** 2 + r2 ** 2, "\\alpha^2 + \\beta^2"
    else:
        val, what = sp.Rational(1, r1) + sp.Rational(1, r2), "\\frac{1}{\\alpha} + \\frac{1}{\\beta}"
    m_ = meta(W, "quadratics", "sum and product of roots", "m1-sum-product", diff, trap="α² + β² = (α + β)² − 2αβ" if ask == "sq" else "1/α + 1/β = (α + β)/(αβ)",
              hint="$\\alpha + \\beta = -b/a$, $\\alpha\\beta = c/a$.", expl=f"Roots {r1}, {r2}: value {val}.")
    return nat(m_, f"If $\\alpha, \\beta$ are the roots of ${sp.latex(f)} = 0$, find ${what}$. (Correct to 2 decimal places if needed.)",
               round(float(val), 2), tolerance=0.01 if not float(val).is_integer() else 0)


def inequality(rng, diff):
    r1, r2 = sorted(rng.sample(range(-5, 7), 2))
    f = sp.expand((x - r1) * (x - r2))
    sign = rng.choice(["<", ">"])
    if sign == "<":
        val, trap = r2 - r1 - 1, "strict inequality: the roots themselves are excluded"
        q = f"How many integers $x$ satisfy ${sp.latex(f)} < 0$?"
    else:
        lo, hi = -10, 10
        val = sum(1 for n in range(lo, hi + 1) if (n - r1) * (n - r2) > 0)
        trap = "the solution is outside the roots"
        q = f"How many integers $x$ with $-10 \\le x \\le 10$ satisfy ${sp.latex(f)} > 0$?"
    m_ = meta(W, "quadratics", "quadratic inequalities", "m1-quad-inequality", diff, trap=trap, hint="Factor; the sign changes only at the roots.",
              expl=f"Roots {r1} and {r2}; count = {val}.")
    return nat(m_, q, val)


def vertex_form(rng, diff):
    f, a, h, k = quad(rng, (1, 2, -1))
    good = f"${sp.latex(a * (x - h) ** 2 + k)}$"
    wrong = [f"${sp.latex(a * (x + h) ** 2 + k)}$", f"${sp.latex(a * (x - h) ** 2 - k)}$", f"${sp.latex(a * (x + h) ** 2 - k)}$"]
    if h == 0 or k == 0:
        wrong = [f"${sp.latex(a * (x - h - 1) ** 2 + k)}$", f"${sp.latex(a * (x - h) ** 2 + k + 1)}$", f"${sp.latex(-a * (x - h) ** 2 + k)}$"]
    m_ = meta(W, "quadratics", "completing the square", "m1-vertex-form", diff, trap="$(x - h)^2$ puts the vertex at $x = +h$",
              hint="Take half the coefficient of x.", expl=f"{good}.")
    return mcq(m_, f"Which is $f(x) = {sp.latex(f)}$ written in vertex form?", good, wrong, rng)


THEORY = [
    ("If $a > 0$, the parabola $y = ax^2 + bx + c$ has a minimum at its vertex.", True, "It opens upwards."),
    ("A quadratic with a negative discriminant has two real roots.", False, "It has no real roots."),
    ("The axis of symmetry of $y = ax^2 + bx + c$ is $x = -b/(2a)$.", True, "Through the vertex."),
    ("The graph of $y = (x - 3)^2$ is the graph of $y = x^2$ shifted 3 units left.", False, "3 units right."),
    ("The product of the roots of $ax^2 + bx + c = 0$ is $c/a$.", True, "Vieta."),
    ("Every quadratic function is one-one on $\\mathbb{R}$.", False, "$f(h - t) = f(h + t)$ around the vertex."),
]


def comp_group(rng):
    f, a, h, k = quad(rng, (-2, -1, 1, 2))
    D = sp.discriminant(f, x)
    y0 = f.subs(x, 0)
    pm = meta(W, "quadratics", "one parabola, three questions", "m1-comp-quad", "medium", hint="Put it in vertex form first.", expl=f"Vertex ({h}, {k}).")
    shared = f"Let $f(x) = {sp.latex(f)}$."
    c1 = nat(meta(W, "quadratics", "vertex of a parabola", "m1-comp-quad-a", "easy", hint="x = −b/(2a).", expl=f"x = {h}."), "Find the x-coordinate of the vertex.", h)
    c2 = mcq_fixed(meta(W, "quadratics", "maximum or minimum", "m1-comp-quad-b", "easy", hint="Sign of the leading coefficient.",
                        expl=f"a = {a}, so the vertex value {k} is a {'minimum' if a > 0 else 'maximum'}."),
                   "At the vertex, $f$ attains its", ["Minimum value", "Maximum value", "Neither"], "Minimum value" if a > 0 else "Maximum value")
    c3 = nat(meta(W, "quadratics", "discriminant", "m1-comp-quad-c", "medium", hint="b² − 4ac.", expl=f"D = {D}."), "Find the discriminant of $f$.", int(D))
    return comprehension(pm, shared, [c1, c2, c3])


def generate(rng: random.Random) -> list[dict]:
    wk.used.clear()
    items = [vertex(rng, "easy"), vertex(rng, "medium"), extremum(rng, "medium"), extremum(rng, "hard"), discriminant(rng, "easy"), equal_roots_k(rng, "medium"),
             sum_product(rng, "medium"), sum_product(rng, "hard"), inequality(rng, "medium"), inequality(rng, "hard"), vertex_form(rng, "medium"),
             wk.theory_pq(rng, "easy", THEORY, "quadratics", "facts about quadratics", "m1-theory-pq")]
    return items + comp_group(rng)
