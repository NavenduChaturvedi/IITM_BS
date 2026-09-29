"""Maths 1 Week 9: Integral of a function of one variable (official title).
Patterns: definite integrals of polynomials/exp/1/x, area under a curve vs net signed area (sign changes), area between
two curves, Riemann sums, fundamental theorem (derivative of an integral). Answers come from sympy.integrate."""
from __future__ import annotations

import random

import sympy as sp

from scripts.gen.lib import comprehension, mcq, mcq_fixed, msq, nat
from scripts.gen.maths1._util import KNOW, Week, meta, near

W = 9
wk = Week(W)
x, t = sp.symbols("x t")


def definite(rng, diff):
    kind = wk.draw(rng, ["poly", "exp", "recip", "sqrt"])
    if kind == "poly":
        f = rng.randint(1, 4) * x ** 2 + rng.randint(-4, 4) * x + rng.randint(-3, 3)
        a, b = sorted(rng.sample(range(-2, 4), 2))
    elif kind == "exp":
        f, a, b = sp.exp(rng.choice([1, 2]) * x), 0, sp.log(rng.choice([2, 3]))
    elif kind == "recip":
        f, a, b = rng.choice([1, 2, 3]) / x, 1, rng.choice([2, 3, 4, sp.E])
    else:
        f, a, b = sp.sqrt(x), 1, rng.choice([4, 9])
    val = sp.integrate(f, (x, a, b))
    m_ = meta(W, "integrals", "definite integrals", "m1-definite-integral", diff, hint="Find an antiderivative F and compute F(b) − F(a).",
              expl=f"$\\int = {sp.latex(val)}$ ≈ {float(val):.4f}.")
    body = f"\\left({sp.latex(f)}\\right)" if isinstance(f, sp.Add) else sp.latex(f)
    lim = lambda v: sp.latex(v, ln_notation=True)
    return nat(m_, f"Evaluate $\\int_{{{lim(a)}}}^{{{lim(b)}}} {body}\\, dx$. (Correct to 2 decimal places.)", round(float(val), 2), tolerance=0.01)


def avg_value(rng, diff):
    f = rng.choice([x ** 2, x ** 3, 2 * x + 1, sp.sin(x)])
    a, b = (0, sp.pi) if f.has(sp.sin) else (0, rng.choice([2, 3]))
    val = sp.integrate(f, (x, a, b)) / (b - a)
    m_ = meta(W, "integrals", "average value of a function", "m1-avg-value", diff, trap="divide the integral by the length of the interval",
              hint="$\\bar f = \\frac{1}{b - a}\\int_a^b f(x)\\,dx$.", expl=f"Average = ${sp.latex(val)}$ ≈ {float(val):.4f}.")
    return nat(m_, f"What is the average value of $f(x) = {sp.latex(f)}$ over the interval $[{sp.latex(a)}, {sp.latex(b)}]$? (Correct to 2 decimal places.)",
               round(float(val), 2), tolerance=0.01)


def area_vs_net(rng, diff):
    r = rng.choice([1, 2])
    f = x ** 2 - r ** 2 if rng.random() < 0.5 else x * (x - 2 * r)
    roots = sorted(sp.solve(f, x))
    a, b = roots[0] - 1, roots[-1] if f.has(x ** 2) and roots[0] < 0 else roots[-1] + 1
    a, b = (0, roots[-1] + 1) if roots[0] == 0 else (roots[0] - 1, roots[-1])
    net = sp.integrate(f, (x, a, b))
    area = sum(abs(sp.integrate(f, (x, lo, hi))) for lo, hi in zip([a] + [r0 for r0 in roots if a < r0 < b], [r0 for r0 in roots if a < r0 < b] + [b]))
    ask = rng.choice(["area", "net"])
    val = area if ask == "area" else net
    m_ = meta(W, "integrals", "area vs net signed area", "m1-area-integral", diff, trap="area counts regions below the axis as positive; the integral subtracts them",
              hint="Split at the zeros of f.", expl=f"Net integral {net}; total area {area}.")
    what = "the total area between the curve and the x-axis" if ask == "area" else "the value of the definite integral (net signed area)"
    return nat(m_, f"For $y = {sp.latex(sp.expand(f))}$ on $[{a}, {b}]$, find {what}. (Correct to 2 decimal places.)", round(float(val), 2), tolerance=0.01)


def between_curves(rng, diff):
    k = rng.choice([1, 2, 3, 4])
    kind = rng.choice(["line-parab", "two-parab"])
    if kind == "line-parab":
        top, bot = k * x, x ** 2
    else:
        top, bot = 2 * k ** 2 - x ** 2, x ** 2
    pts = sorted(sp.solve(sp.Eq(top, bot), x))
    val = sp.integrate(top - bot, (x, pts[0], pts[-1]))
    m_ = meta(W, "integrals", "area between curves", "m1-area-between", diff, trap="integrate (top − bottom) between the intersection points",
              hint="Find where the curves meet first.", expl=f"They meet at {pts}; area = {val}.")
    return nat(m_, f"Find the area of the region enclosed by $y = {sp.latex(top)}$ and $y = {sp.latex(bot)}$. (Correct to 2 decimal places.)",
               round(float(val), 2), tolerance=0.01)


def riemann(rng, diff):
    f = x ** 2 + rng.randint(0, 2)
    a, b = 0, rng.choice([2, 3, 4])
    nrect = rng.choice([2, 4])
    dx = sp.Rational(b - a, nrect)
    side = rng.choice(["left", "right"])
    pts = [a + i * dx for i in range(nrect)] if side == "left" else [a + (i + 1) * dx for i in range(nrect)]
    val = sum(f.subs(x, p) * dx for p in pts)
    m_ = meta(W, "integrals", "Riemann sums", "m1-riemann", diff, trap=f"{side} endpoints: use x = {', '.join(map(str, pts))}",
              hint="Sum f(sample point) × width.", expl=f"Width {dx}; sum = {val} = {float(val):.3f}.")
    return nat(m_, f"Approximate the area under $y = {sp.latex(f)}$ from $x = {a}$ to $x = {b}$ with {nrect} rectangles of equal width using {side} endpoints. "
                   "(Correct to 2 decimal places.)", round(float(val), 2), tolerance=0.01)


def ftc(rng, diff):
    g = rng.choice([t ** 2 + 1, sp.sqrt(t ** 2 + 9), t ** 3 - t, sp.exp(t ** 2 - 1)])
    upper = rng.choice([x, x ** 2])
    a = rng.choice([1, 2])
    F = sp.Integral(g, (t, 0, upper))
    val = sp.diff(sp.integrate(g, (t, 0, upper)), x).subs(x, a) if not g.has(sp.exp) else (g.subs(t, upper) * sp.diff(upper, x)).subs(x, a)
    m_ = meta(W, "integrals", "fundamental theorem of calculus", "m1-ftc", diff, trap="with upper limit u(x), multiply by u'(x) (chain rule)",
              hint="$\\frac{d}{dx}\\int_0^{u(x)} g(t)\\,dt = g(u(x))\\,u'(x)$.", expl=f"Value ${sp.latex(sp.simplify(val))}$ ≈ {float(val):.4f}.")
    return nat(m_, f"Let $F(x) = {sp.latex(F)}$. Find $F'({a})$. (Correct to 2 decimal places.)", round(float(val), 2), tolerance=0.01)


def antiderivative(rng, diff):
    fp = rng.randint(1, 4) * x ** 2 + rng.randint(-3, 3) * x + rng.randint(-2, 2)
    x0, y0 = rng.randint(0, 2), rng.randint(-5, 5)
    F = sp.integrate(fp, x)
    C = y0 - F.subs(x, x0)
    x1 = x0 + rng.randint(1, 2)
    val = F.subs(x, x1) + C
    m_ = meta(W, "integrals", "antiderivatives with a condition", "m1-antiderivative", diff, trap="find the constant C from the given point",
              hint="Integrate, then fix C.", expl=f"$f(x) = {sp.latex(F + C)}$; f({x1}) = {val}.")
    return nat(m_, f"A function satisfies $f'(x) = {sp.latex(fp)}$ and $f({x0}) = {y0}$. Find $f({x1})$. (Correct to 2 decimal places.)", round(float(val), 2), tolerance=0.01)


THEORY = [
    ("If $f(x) \\ge 0$ on $[a, b]$, then $\\int_a^b f(x)\\,dx$ is the area under the curve.", True, "No region below the axis."),
    ("$\\int_a^b f(x)\\,dx = -\\int_b^a f(x)\\,dx$.", True, "Reversing limits flips the sign."),
    ("$\\int_{-1}^{1} x^3\\,dx = 0$ means the curve encloses zero area with the x-axis.", False, "The two regions cancel; the area is 1/2."),
    ("$\\int x^n\\,dx = \\frac{x^{n+1}}{n+1} + C$ for every real $n$.", False, "Not for $n = -1$ (gives ln|x|)."),
    ("As the number of rectangles grows, left and right Riemann sums of a continuous function converge to the same value.", True, "Both tend to the integral."),
    ("$\\int_0^2 f(x)\\,dx = \\int_0^1 f(x)\\,dx + \\int_1^2 f(x)\\,dx$.", True, "Additivity."),
]


def comp_group(rng):
    k = rng.choice([2, 3, 4])
    f = k * x - x ** 2
    area = sp.integrate(f, (x, 0, k))
    half = sp.integrate(f, (x, 0, sp.Rational(k, 2)))
    pm = meta(W, "integrals", "one parabola, three questions", "m1-comp-area", "medium", hint="The curve meets the axis at 0 and k.", expl=f"Area {area}.")
    shared = f"The parabola $y = {sp.latex(f)}$ forms an arch above the x-axis."
    c1 = nat(meta(W, "integrals", "roots of the integrand", "m1-comp-area-a", "easy", hint="Solve y = 0.", expl=f"x = 0 and x = {k}."),
             "At what positive $x$ does the arch meet the x-axis again (other than at $x = 0$)?", k)
    c2 = nat(meta(W, "integrals", "area under a curve", "m1-comp-area-b", "medium", hint="Integrate between the roots.", expl=f"Area = {area} ≈ {float(area):.3f}."),
             "Find the area under the arch. (Correct to 2 decimal places.)", round(float(area), 2), tolerance=0.01)
    c3 = nat(meta(W, "integrals", "symmetry", "m1-comp-area-c", "easy", trap="the arch is symmetric about its vertex", hint="Half the arch.",
                  expl=f"{half} ≈ {float(half):.3f}."), f"Find the area of the part of the arch with $0 \\le x \\le {sp.latex(sp.Rational(k, 2))}$. (Correct to 2 decimal places.)",
             round(float(half), 2), tolerance=0.01)
    return comprehension(pm, shared, [c1, c2, c3])


def generate(rng: random.Random) -> list[dict]:
    wk.used.clear()
    items = [definite(rng, "easy"), definite(rng, "medium"), definite(rng, "medium"), area_vs_net(rng, "hard"), area_vs_net(rng, "medium"), between_curves(rng, "medium"),
             between_curves(rng, "hard"), riemann(rng, "medium"), ftc(rng, "hard"), antiderivative(rng, "medium"),
             wk.theory_pq(rng, "easy", THEORY, "integrals", "facts about integrals", "m1-theory-pq"), avg_value(rng, "medium")]
    return items + comp_group(rng)
