"""Maths 1 Week 2: Rectangular coordinate system, straight lines, straight-line fit (official title).
Patterns: slope, parallel/perpendicular conditions, point-line distance, intersection, area of a triangle, line equations,
least-squares line fit. Answers are exact (sympy Rationals); fits come from the normal equations."""
from __future__ import annotations

import random
from fractions import Fraction as F

import sympy as sp

from scripts.gen.lib import comprehension, mcq, mcq_fixed, msq, nat
from scripts.gen.maths1._util import KNOW, Week, meta, near

W = 2
wk = Week(W)


def pt(p) -> str:
    return f"({p[0]}, {p[1]})"


def line_tex(a, b, c) -> str:
    """ax + by + c = 0 with tidy signs."""
    x, y = sp.symbols("x y")
    return f"{sp.latex(a * x + b * y + c)} = 0"


def slope_q(rng, diff):
    while True:
        p, q = (rng.randint(-6, 6), rng.randint(-6, 6)), (rng.randint(-6, 6), rng.randint(-6, 6))
        if p[0] != q[0] and (q[1] - p[1]) % (q[0] - p[0]) == 0 and p[1] != q[1]:
            break
    m = (q[1] - p[1]) // (q[0] - p[0])
    ask = rng.choice(["slope", "y-int"])
    c = p[1] - m * p[0]
    val, what = (m, "the slope of the line") if ask == "slope" else (c, "the y-intercept of the line")
    m_ = meta(W, "straight-lines", "slope and intercept", "m1-slope-line", diff, trap="slope = rise/run = (y2 − y1)/(x2 − x1), same order top and bottom",
              hint="Slope from the two points, then y = mx + c through one of them.", expl=f"m = {m}, c = {c}: y = {m}x + ({c}).")
    return nat(m_, f"A line passes through ${pt(p)}$ and ${pt(q)}$. Find {what}.", val)


def perp_parallel(rng, diff):
    kind = rng.choice(["perp", "par"])
    while True:
        a1, b1 = rng.randint(1, 6), rng.choice([-5, -4, -3, -2, -1, 1, 2, 3, 4, 5])
        b2 = rng.choice([-4, -3, -2, -1, 1, 2, 3, 4])
        # line 2: k x + b2 y + c2 = 0 ; perpendicular: a1 k + b1 b2 = 0 ; parallel: a1 b2 - b1 k = 0
        k = F(-b1 * b2, a1) if kind == "perp" else F(a1 * b2, b1)
        if k.denominator == 1 and k != 0:
            break
    k = int(k)
    c1, c2 = rng.randint(-9, 9), rng.randint(-9, 9)
    x, y, K = sp.symbols("x y k")
    l1 = f"{sp.latex(a1 * x + b1 * y + c1)} = 0"
    l2 = f"{sp.latex(K * x + b2 * y + c2)} = 0"
    m_ = meta(W, "straight-lines", "parallel and perpendicular lines", "m1-perp-parallel", diff,
              trap="perpendicular: product of slopes is −1 (not the slopes being negatives)" if kind == "perp" else "parallel lines have equal slopes",
              hint="Slope of ax + by + c = 0 is −a/b.", expl=f"Slope of line 1 is {F(-a1, b1)}; k = {k}.")
    return nat(m_, f"For what value of $k$ is the line ${l2}$ {'perpendicular' if kind == 'perp' else 'parallel'} to ${l1}$?", k)


def distance_q(rng, diff):
    a, b = rng.choice([(3, 4), (4, 3), (5, 12), (12, 5), (6, 8), (8, 6)])
    a, b = a * rng.choice([1, -1]), b * rng.choice([1, -1])
    n = int((a * a + b * b) ** 0.5)
    c = rng.randint(-20, 20)
    p = (rng.randint(-5, 5), rng.randint(-5, 5))
    d = F(abs(a * p[0] + b * p[1] + c), n)
    m_ = meta(W, "straight-lines", "distance from a point to a line", "m1-line-distance", diff, trap="take the absolute value in the numerator",
              hint="$d = \\frac{|ax_0 + by_0 + c|}{\\sqrt{a^2 + b^2}}$.", expl=f"|{a}·{p[0]} + {b}·{p[1]} + {c}| / {n} = {d} = {float(d):.2f}.")
    return nat(m_, f"Find the distance of the point ${pt(p)}$ from the line ${line_tex(a, b, c)}$. (Correct to 2 decimal places.)", round(float(d), 2), tolerance=0.01)


def intersection(rng, diff):
    while True:
        x0, y0 = rng.randint(-5, 5), rng.randint(-5, 5)
        a1, b1, a2, b2 = [rng.choice([-4, -3, -2, -1, 1, 2, 3, 4, 5]) for _ in range(4)]
        if a1 * b2 - a2 * b1 != 0:
            break
    c1, c2 = -(a1 * x0 + b1 * y0), -(a2 * x0 + b2 * y0)
    ask = rng.choice(["x", "y", "sum"])
    val = {"x": x0, "y": y0, "sum": x0 + y0}[ask]
    q = {"x": "the $x$-coordinate", "y": "the $y$-coordinate", "sum": "$x + y$"}[ask]
    m_ = meta(W, "straight-lines", "intersection of two lines", "m1-intersection", diff, hint="Solve the two equations simultaneously.",
              expl=f"They meet at {pt((x0, y0))}.")
    return nat(m_, f"The lines ${line_tex(a1, b1, c1)}$ and ${line_tex(a2, b2, c2)}$ meet at $(x, y)$. Find {q}.", val)


def triangle_area(rng, diff):
    while True:
        P = [(rng.randint(-6, 6), rng.randint(-6, 6)) for _ in range(3)]
        A2 = abs(P[0][0] * (P[1][1] - P[2][1]) + P[1][0] * (P[2][1] - P[0][1]) + P[2][0] * (P[0][1] - P[1][1]))
        if A2:
            break
    val = A2 / 2
    m_ = meta(W, "straight-lines", "area of a triangle", "m1-triangle-area", diff, trap="halve the absolute value of the determinant",
              hint="$\\frac12|x_1(y_2 - y_3) + x_2(y_3 - y_1) + x_3(y_1 - y_2)|$.", expl=f"Area = {A2}/2 = {val}.")
    return nat(m_, f"Find the area of the triangle with vertices ${pt(P[0])}$, ${pt(P[1])}$ and ${pt(P[2])}$.", val)


def collinear_k(rng, diff):
    while True:
        m, c = rng.randint(-3, 3), rng.randint(-5, 5)
        xs = rng.sample(range(-5, 6), 3)
        if m != 0:
            break
    P = [(x, m * x + c) for x in xs]
    k = P[2][1]
    m_ = meta(W, "straight-lines", "collinear points", "m1-collinear", diff, hint="All three slopes between pairs must be equal.",
              expl=f"The line through the first two points is y = {m}x + ({c}); at x = {xs[2]}, y = {k}.")
    return nat(m_, f"For what value of $k$ are the points ${pt(P[0])}$, ${pt(P[1])}$ and $({xs[2]}, k)$ collinear?", k)


def line_equation(rng, diff):
    p = (rng.randint(-5, 5), rng.randint(-5, 5))
    m = rng.choice([F(1, 2), F(-1, 2), F(2, 3), F(-3, 2), 2, -3, 3])
    m = F(m)
    # y - y0 = m (x - x0)  ->  m.den y - ... ; integer form a x + b y + c = 0 with a > 0
    a, b, c = m.numerator, -m.denominator, m.denominator * p[1] - m.numerator * p[0]
    if a < 0:
        a, b, c = -a, -b, -c
    good = f"${line_tex(a, b, c)}$"
    wrong = [f"${line_tex(a, -b, c)}$", f"${line_tex(b, a, c)}$" if (b, a) != (a, b) else f"${line_tex(a, b, -c)}$", f"${line_tex(a, b, c + 2 * m.denominator)}$"]
    m_ = meta(W, "straight-lines", "equation of a line", "m1-line-equation", diff, hint="Point-slope form $y - y_0 = m(x - x_0)$, then clear fractions.",
              expl=f"y {'−' if p[1] >= 0 else '+'} {abs(p[1])} = {m}(x {'−' if p[0] >= 0 else '+'} {abs(p[0])}) gives {good}.")
    return mcq(m_, f"Which is the equation of the line through ${pt(p)}$ with slope ${sp.latex(sp.Rational(m.numerator, m.denominator))}$?", good, wrong, rng)


def fit(xs, ys):
    n = len(xs)
    sx, sy, sxx, sxy = sum(xs), sum(ys), sum(x * x for x in xs), sum(x * y for x, y in zip(xs, ys))
    m = F(n * sxy - sx * sy, n * sxx - sx * sx)
    c = F(sy - m * sx, n)
    return m, c


def line_fit(rng, diff):
    xs = sorted(rng.sample(range(0, 9), rng.choice([4, 5])))
    ys = [rng.randint(0, 12) for _ in xs]
    m, c = fit(xs, ys)
    ask = rng.choice(["slope", "predict"])
    x0 = rng.choice([x for x in range(0, 11) if x not in xs])
    val = float(m) if ask == "slope" else float(m * x0 + c)
    data = ", ".join(f"({x}, {y})" for x, y in zip(xs, ys))
    q = "the slope of the least-squares line $y = mx + c$" if ask == "slope" else f"the value predicted by the least-squares line at $x = {x0}$"
    m_ = meta(W, "line-fit", "straight-line fit", "m1-line-fit", diff, trap="minimise vertical squared errors: m = (nΣxy − ΣxΣy)/(nΣx² − (Σx)²)",
              hint="Use the normal equations for m and c.", expl=f"m = {m} ≈ {float(m):.3f}, c = {c} ≈ {float(c):.3f}.")
    return nat(m_, f"For the data points {data}, find {q}. (Correct to 2 decimal places.)", round(val, 2), tolerance=0.01)


THEORY = [
    ("The slope of a vertical line is 0.", False, "It is undefined; a horizontal line has slope 0."),
    ("Two non-vertical lines are perpendicular exactly when the product of their slopes is −1.", True, "Standard result."),
    ("The least-squares line always passes through the point $(\\bar{x}, \\bar{y})$.", True, "From the normal equation for c."),
    ("The lines $2x + 3y = 5$ and $4x + 6y = 1$ intersect in exactly one point.", False, "Same slope, different lines: parallel."),
    ("The line $x/a + y/b = 1$ has x-intercept a and y-intercept b.", True, "Intercept form."),
    ("Every straight line in the plane can be written as y = mx + c.", False, "Vertical lines x = k cannot."),
]


def comp_group(rng):
    xs = [1, 2, 3, 4, 5]
    ys = [rng.randint(1, 12) for _ in xs]
    m, c = fit(xs, ys)
    sse = sum((y - (m * x + c)) ** 2 for x, y in zip(xs, ys))
    pm = meta(W, "line-fit", "one data set, three questions", "m1-comp-fit", "medium", hint="Tabulate x, y, x², xy.", expl=f"m = {m}, c = {c}.")
    shared = f"A student records the points {', '.join(f'({x}, {y})' for x, y in zip(xs, ys))} and fits the least-squares line $y = mx + c$."
    c1 = nat(meta(W, "line-fit", "straight-line fit", "m1-comp-fit-a", "medium", hint="Normal equations.", expl=f"m = {m} = {float(m):.2f}."),
             "Find $m$. (Correct to 2 decimal places.)", round(float(m), 2), tolerance=0.01)
    c2 = nat(meta(W, "line-fit", "straight-line fit", "m1-comp-fit-b", "medium", trap="c = ȳ − m x̄", hint="The line passes through the mean point.",
                  expl=f"c = {c} = {float(c):.2f}."), "Find $c$. (Correct to 2 decimal places.)", round(float(c), 2), tolerance=0.01)
    c3 = nat(meta(W, "line-fit", "sum of squared errors", "m1-comp-fit-c", "hard", hint="Σ (y − (mx + c))².", expl=f"SSE = {sse} = {float(sse):.2f}."),
             "Find the sum of squared errors of this line. (Correct to 2 decimal places.)", round(float(sse), 2), tolerance=0.01)
    return comprehension(pm, shared, [c1, c2, c3])


def generate(rng: random.Random) -> list[dict]:
    wk.used.clear()
    items = [slope_q(rng, "easy"), perp_parallel(rng, "medium"), perp_parallel(rng, "medium"), distance_q(rng, "medium"), intersection(rng, "easy"),
             triangle_area(rng, "medium"), collinear_k(rng, "medium"), line_equation(rng, "easy"), line_equation(rng, "medium"), line_fit(rng, "hard"), line_fit(rng, "medium"),
             wk.theory_pq(rng, "easy", THEORY, "straight-lines", "facts about lines", "m1-theory-pq")]
    return items + comp_group(rng)
