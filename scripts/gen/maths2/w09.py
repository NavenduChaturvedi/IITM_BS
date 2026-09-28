"""Maths 2, Week 9: Multivariable functions, partial derivatives, limit, continuity, directional derivatives.

Official week text: visualization; partial derivatives; directional derivatives; limits; continuity; directional derivative via gradient.
Sub-topics: domain, range and level curves (official: visualization) | partial derivatives (official) | gradient (official) |
directional derivatives, via the definition and via the gradient (official) | limits at the origin: path test and squeeze (official) |
continuity and choosing a constant (official) | theory (inferred).

Sentinel items (limits that do not exist, piecewise functions at the origin) carry a computed justification:
- "does not exist": sympy limits along two explicit paths differ;
- "exists": |f| <= C r^k in polar form (sympy limit of the polar expression as r -> 0 is 0 uniformly in theta), stated in the explanation.
"""
from __future__ import annotations

import math
import random

import sympy as sp

from scripts.gen.lib import comprehension, mcq, mcq_fixed, msq, nat, pick
from scripts.gen.maths2._util import pq_topics, PQ_OPTIONS, fmt, meta, truth_label

W = 9
x, y, t, r, th = sp.symbols("x y t r theta", real=True)


def L(e) -> str:
    return sp.latex(e)


def rnd_poly(rng):
    a, b, c = rng.choice([1, 2, 3, -1, -2]), rng.choice([1, 2, -3, 4]), rng.choice([1, -1, 2])
    return rng.choice([
        a * x ** 2 * y + b * x * y ** 2 + c * y,
        a * x ** 3 + b * x * y + c * y ** 2,
        a * sp.exp(x * y) + b * x ** 2,
        a * x * sp.sin(y) + b * y ** 2,
        a * sp.log(x ** 2 + y ** 2 + 1) + b * x * y,
        a * x ** 2 * y ** 3 - b * x + c * y,
    ])


def point(rng):
    return rng.choice([-2, -1, 1, 2, 3]), rng.choice([-2, -1, 0, 1, 2])


def partial_value(rng, diff, var):
    f = rnd_poly(rng)
    a, b = point(rng)
    d = sp.diff(f, var)
    val = d.subs({x: a, y: b})
    stem = f"Let $f(x, y) = {L(f)}$. Find $\\dfrac{{\\partial f}}{{\\partial {var}}}({a}, {b})$" + ("." if val.is_integer else " (two decimal places).")
    m = meta(W, "partial-derivatives", "computing partial derivatives", "m2w9-partial-value", diff,
             hint=f"Differentiate with respect to {var}, treating the other variable as a constant.",
             expl=f"$f_{var} = {L(sp.simplify(d))}$, so $f_{var}({a}, {b}) = {L(sp.nsimplify(val))}$" + ("." if val.is_integer else f" $\\approx {float(val):.2f}$."))
    return nat(m, stem, val, tolerance=0.0 if val.is_integer else 0.01)


def grad_component(rng):
    f = rnd_poly(rng)
    a, b = point(rng)
    g = [sp.diff(f, v).subs({x: a, y: b}) for v in (x, y)]
    k = rng.randrange(2)
    stem = f"Let $f(x, y) = {L(f)}$. Find component {k + 1} of $\\nabla f({a}, {b})$" + ("." if g[k].is_integer else " (two decimal places).")
    m = meta(W, "gradient", "gradient", "m2w9-grad-component", "easy",
             hint="grad f = (f_x, f_y).", expl=f"$\\nabla f({a}, {b}) = ({L(sp.nsimplify(g[0]))}, {L(sp.nsimplify(g[1]))})$.")
    return nat(m, stem, g[k], tolerance=0.0 if g[k].is_integer else 0.01)


def dir_deriv(rng, diff, as_mcq=False):
    f = rnd_poly(rng)
    a, b = point(rng)
    if abs(float(sp.diff(f, x).subs({x: a, y: b}))) + abs(float(sp.diff(f, y).subs({x: a, y: b}))) > 60:
        return dir_deriv(rng, diff, as_mcq)
    while True:
        vx, vy = rng.choice([1, 2, 3, 4, -3]), rng.choice([1, 2, -4, 3])
        if (vx, vy) != (0, 0):
            break
    g = sp.Matrix([sp.diff(f, v).subs({x: a, y: b}) for v in (x, y)])
    v = sp.Matrix([vx, vy])
    val = (g.dot(v) / v.norm())
    naive = g.dot(v)
    if val == naive or g.dot(v) == 0:
        return dir_deriv(rng, diff, as_mcq)
    stem = f"Let $f(x, y) = {L(f)}$. Find the directional derivative of $f$ at $({a}, {b})$ in the direction of the vector $({vx}, {vy})$"
    m = meta(W, "directional-derivative", "directional derivative via the gradient", "m2w9-dir-deriv" + ("-mcq" if as_mcq else ""), diff,
             methods=["unit-vector-then-dot-gradient"], trap="forgetting to normalise the direction",
             hint="Normalise the direction first, then take the dot product with the gradient.",
             expl=f"$\\nabla f({a}, {b}) = ({L(sp.nsimplify(g[0]))}, {L(sp.nsimplify(g[1]))})$ and $u = ({vx}, {vy})/{L(v.norm())}$, so $D_u f = {L(sp.nsimplify(val))} \\approx {float(val):.2f}$.")
    if as_mcq:
        opts = [f"${L(sp.radsimp(sp.nsimplify(val)))}$", f"${L(sp.nsimplify(naive))}$", f"${L(sp.radsimp(sp.nsimplify(-val)))}$",
                f"${L(sp.radsimp(sp.nsimplify(naive / v.norm() ** 2)))}$", f"${L(sp.nsimplify(g.norm()))}$"]
        return mcq(m, stem + "?", opts[0], pick(opts[0], opts[1:]), rng)
    return nat(m, stem + " (two decimal places).", float(val), tolerance=0.01)


def level_value(rng):
    f = rnd_poly(rng)
    a, b = point(rng)
    c = f.subs({x: a, y: b})
    stem = f"The level curve $f(x, y) = c$ of $f(x, y) = {L(f)}$ passes through $({a}, {b})$. Find $c$" + ("." if c.is_integer else " (two decimal places).")
    m = meta(W, "domain-range-level-curves", "level curves", "m2w9-level-value", "easy",
             hint="A level curve is where f takes one constant value.", expl=f"$c = f({a}, {b}) = {L(sp.nsimplify(c))}$.")
    return nat(m, stem, c, tolerance=0.0 if c.is_integer else 0.01)


# ---------------------------------------------------------------- limits (sentinel items)
def polar(e):
    return sp.simplify(e.subs({x: r * sp.cos(th), y: r * sp.sin(th)}))


def limit_info(f):
    """(exists, value, justification) for the limit of f at (0, 0), computed."""
    paths = [(y, 0), (x, 0), (y, x), (y, -x), (y, x ** 2), (x, y ** 2), (y, 2 * x)]
    vals = []
    for var, sub in paths:
        e = f.subs(var, sub)
        other = x if var == y else y
        vals.append((f"{L(var)} = {L(sub)}", sp.limit(e, other, 0)))
    distinct = {v for _, v in vals}
    if len(distinct) > 1:
        (p1, v1), (p2, v2) = next((a, b) for a in vals for b in vals if a[1] != b[1])
        return False, None, f"Along ${p1}$ the limit is ${L(v1)}$ but along ${p2}$ it is ${L(v2)}$, so the limit does not exist."
    L0 = vals[0][1]
    pe = polar(f - L0)
    bound = sp.limit(sp.Abs(pe).rewrite(sp.Piecewise) if False else pe, r, 0)
    # uniform bound: |pe| <= r^k * C with C independent of theta -> check sup over theta numerically on a grid
    ok = bound == 0 and all(abs(float(pe.subs({r: 1e-4, th: tt}))) < 1e-2 for tt in [i * 0.3 for i in range(21)])
    if not ok:
        return None, None, "inconclusive"
    return True, L0, f"In polar form $f - {L(L0)} = {L(pe)} \\to 0$ as $r \\to 0$ uniformly in $\\theta$ (squeeze), so the limit is ${L(L0)}$."


LIMIT_FUNCS = [
    lambda k: k * x * y / (x ** 2 + y ** 2),
    lambda k: k * x ** 2 * y / (x ** 2 + y ** 2),
    lambda k: k * x * y ** 2 / (x ** 2 + y ** 2),
    lambda k: (x ** 2 - k * y ** 2) / (x ** 2 + y ** 2),
    lambda k: k * x ** 2 * y / (x ** 4 + y ** 2),
    lambda k: k * (x ** 3 + y ** 3) / (x ** 2 + y ** 2),
    lambda k: sp.sin(k * (x ** 2 + y ** 2)) / (x ** 2 + y ** 2),
    lambda k: (x ** 2 * y ** 2) / (x ** 2 + y ** 2) + k,
    lambda k: k * x * y / (x ** 2 + y ** 2) + 1,
]


def limit_candidates(rng):
    out = []
    for g in LIMIT_FUNCS:
        k = rng.choice([1, 2, 3])
        f = g(k)
        ex, val, why = limit_info(f)
        if ex is None:
            continue
        out.append((f, ex, val, why))
    return out


def limit_sentinel(rng):
    cands = [c for c in limit_candidates(rng) if not c[1]]
    f, ex, val, why = rng.choice(cands)
    stem = f"Find $\\displaystyle\\lim_{{(x, y) \\to (0, 0)}} {L(f)}$. Enter $-1$ if the limit does not exist."
    m = meta(W, "limits-two-variables", "limits that do not exist (sentinel)", "m2w9-limit-sentinel", "hard", methods=["path-test-limit"],
             trap="the limit along the axes is 0, but that is not enough", hint="Compare the limit along several different paths into the origin.", expl=why)
    return nat(m, stem, -1)


def limit_value(rng, diff):
    cands = [c for c in limit_candidates(rng) if c[1] and c[2] != -1]
    f, ex, val, why = rng.choice(cands)
    stem = f"Find $\\displaystyle\\lim_{{(x, y) \\to (0, 0)}} {L(f)}$. Enter $-1$ if the limit does not exist."
    m = meta(W, "limits-two-variables", "limits via squeeze", "m2w9-limit-value", diff, methods=["squeeze-theorem"],
             hint="Switch to polar coordinates and look for a positive power of r.", expl=why)
    return nat(m, stem, val)


def limit_mcq(rng, diff):
    cands = limit_candidates(rng)
    f, ex, val, why = rng.choice(cands)
    good = "The limit does not exist" if not ex else f"${L(val)}$"
    wrong = ["The limit does not exist" if ex else "$0$", "$1$", "$\\frac{1}{2}$", "$-1$", "$2$"]
    stem = f"What is $\\displaystyle\\lim_{{(x, y) \\to (0, 0)}} {L(f)}$?"
    m = meta(W, "limits-two-variables", "limits at the origin", "m2w9-limit-mcq", diff, methods=["path-test-limit" if not ex else "squeeze-theorem"],
             trap="agreeing along two lines does not prove the limit exists" if not ex else None,
             hint="Compare several paths; if they agree, try to squeeze in polar form.", expl=why)
    return mcq(m, stem, good, pick(good, wrong), rng)


def limit_msq(rng, diff):
    cands = limit_candidates(rng)
    rng.shuffle(cands)
    chosen = cands[:4]
    if all(c[1] for c in chosen) or not any(c[1] for c in chosen):
        return limit_msq(rng, diff)
    opts = [(f"$\\displaystyle\\lim_{{(x, y) \\to (0, 0)}} {L(f)}$", ex) for f, ex, _, _ in chosen]
    stem = "Select all limits that **exist**."
    m = meta(W, "limits-two-variables", "existence of limits", "m2w9-limit-msq", diff, methods=["path-test-limit", "squeeze-theorem"],
             trap="x^2 y / (x^4 + y^2) agrees along every straight line" if any("x^{4}" in t for t, _ in opts) else None,
             hint="A limit exists only if every path gives the same value; the squeeze proves it.",
             expl=" ".join(f"${L(f)}$: {why}" for f, _, _, why in chosen))
    return msq(m, stem, opts, rng)


def continuity_const(rng):
    k = rng.choice([2, 3, 4, 5])
    f = sp.sin(k * (x ** 2 + y ** 2)) / (x ** 2 + y ** 2)
    ex, val, why = limit_info(f)
    assert ex and val == k
    stem = f"$f(x, y) = {L(f)}$ for $(x, y) \\ne (0, 0)$ and $f(0, 0) = c$. For which $c$ is $f$ continuous at $(0, 0)$?"
    m = meta(W, "continuity-two-variables", "choosing a constant for continuity", "m2w9-continuity-const", "hard",
             hint="Continuity at (0, 0) means c must equal the limit there; set s = x^2 + y^2.",
             expl=f"With $s = x^2 + y^2 \\to 0$, $\\sin({k}s)/s \\to {k}$. {why} So $c = {k}$.")
    return nat(m, stem, k)


def discontinuous_mcq(rng):
    k = rng.choice([1, 2, 3])
    f = k * x * y / (x ** 2 + y ** 2)
    ex, _, why = limit_info(f)
    assert ex is False
    good = f"$f(x, y) = {L(f)}$ for $(x, y) \\ne (0, 0)$, $f(0, 0) = 0$"
    others = [
        f"$f(x, y) = {L(k * x ** 2 * y / (x ** 2 + y ** 2))}$ for $(x, y) \\ne (0, 0)$, $f(0, 0) = 0$",
        f"$f(x, y) = {L(x ** 2 + k * y ** 2)}$",
        f"$f(x, y) = {L(sp.exp(x * y) + k)}$",
        f"$f(x, y) = {L(k * x * y ** 2 / (x ** 2 + y ** 2))}$ for $(x, y) \\ne (0, 0)$, $f(0, 0) = 0$",
    ]
    for o, fn in ((others[0], k * x ** 2 * y / (x ** 2 + y ** 2)), (others[3], k * x * y ** 2 / (x ** 2 + y ** 2))):
        assert limit_info(fn)[0] is True and limit_info(fn)[1] == 0
    stem = "Which function is **discontinuous** at $(0, 0)$?"
    m = meta(W, "continuity-two-variables", "continuity at the origin", "m2w9-discontinuous", "medium", methods=["path-test-limit"],
             hint="Continuous at (0, 0) needs the limit to exist and equal f(0, 0).", expl=f"For {good}: {why} The others have limit equal to the value at the origin.")
    return mcq(m, stem, good, rng.sample(others, 3), rng)


# ---------------------------------------------------------------- domain and level curves
DOMAINS = [
    (sp.sqrt(9 - x ** 2 - y ** 2), "$\\{(x, y) : x^2 + y^2 \\le 9\\}$ (a closed disc)", lambda a, b: a * a + b * b <= 9),
    (sp.log(x - y), "$\\{(x, y) : x > y\\}$ (an open half-plane)", lambda a, b: a > b),
    (1 / (x ** 2 - y), "$\\{(x, y) : y \\ne x^2\\}$ (the plane minus a parabola)", lambda a, b: b != a * a),
    (sp.sqrt(x * y), "$\\{(x, y) : xy \\ge 0\\}$ (first and third quadrants with the axes)", lambda a, b: a * b >= 0),
    (sp.log(4 - x ** 2 - y ** 2), "$\\{(x, y) : x^2 + y^2 < 4\\}$ (an open disc)", lambda a, b: a * a + b * b < 4),
    (sp.sqrt(y - x ** 2), "$\\{(x, y) : y \\ge x^2\\}$ (on or above a parabola)", lambda a, b: b >= a * a),
]


def in_domain(f, a, b) -> bool:
    v = f.subs({x: a, y: b})
    return bool(v.is_real and v.is_finite)


def domain_mcq(rng, diff):
    f, good, pred = rng.choice(DOMAINS)
    for a in range(-3, 4):  # verify the described set against sympy's evaluation on a grid
        for b in range(-3, 4):
            assert in_domain(f, a, b) == pred(a, b), (f, a, b)
    wrong = [d for _, d, _ in DOMAINS if d != good]
    stem = f"What is the (natural) domain of $f(x, y) = {L(f)}$?"
    m = meta(W, "domain-range-level-curves", "domain of a function of two variables", "m2w9-domain", diff,
             hint="Square roots need a non-negative argument, logs a positive one, fractions a non-zero denominator.",
             expl=f"The formula is defined exactly on {good} (checked on a grid of points).")
    return mcq(m, stem, good, rng.sample(wrong, 3), rng)


def domain_points_msq(rng, diff, which):
    f, desc, pred = DOMAINS[which]
    pts = []
    while len(pts) < 4:
        a, b = rng.randint(-3, 3), rng.randint(-3, 3)
        if (a, b) not in [p for p, _ in pts]:
            pts.append(((a, b), in_domain(f, a, b)))
    if all(c for _, c in pts) or not any(c for _, c in pts):
        return domain_points_msq(rng, diff, which)
    stem = f"Select all points in the domain of $f(x, y) = {L(f)}$."
    m = meta(W, "domain-range-level-curves", "domain of a function of two variables", "m2w9-domain-points", diff,
             trap="boundary points: is the inequality strict?", hint="Substitute each point into the restriction.",
             expl=f"The domain is {desc}; in it: " + ", ".join(f"$({a}, {b})$" for (a, b), c in pts if c) + ".")
    return msq(m, stem, [(f"$({a}, {b})$", c) for (a, b), c in pts], rng)


LEVELS = [
    (x ** 2 + 4 * y ** 2, "Ellipses centred at the origin"),
    (x - 2 * y, "Parallel straight lines"),
    (x ** 2 - y ** 2, "Hyperbolas (and a pair of lines for c = 0)"),
    (y - x ** 2, "Parabolas"),
    (x ** 2 + y ** 2, "Circles centred at the origin"),
]


def level_mcq(rng):
    f, good = rng.choice(LEVELS)
    stem = f"What do the level curves $f(x, y) = c$ of $f(x, y) = {L(f)}$ look like (for values of $c$ where they are non-empty)?"
    m = meta(W, "domain-range-level-curves", "level curves", "m2w9-level-curves", "easy",
             hint="Set f(x, y) = c and recognise the conic.", expl=f"${L(f)} = c$ describes {good.lower()}.")
    return mcq(m, stem, good, rng.sample([d for _, d in LEVELS if d != good], 3), rng)


# ---------------------------------------------------------------- partial derivative expressions
def partial_expr(rng, diff):
    f = rnd_poly(rng)
    var = rng.choice([x, y])
    other = y if var == x else x
    d = sp.diff(f, var)
    wrong = [sp.diff(f, other), sp.expand(sp.diff(f, x) + sp.diff(f, y)), sp.expand(2 * d), sp.expand(-d), sp.expand(sp.diff(f, var).subs(other, 0))]
    stem = f"For $f(x, y) = {L(f)}$, which is $\\dfrac{{\\partial f}}{{\\partial {var}}}$?"
    m = meta(W, "partial-derivatives", "computing partial derivatives", "m2w9-partial-expr", diff,
             hint=f"Hold {other} constant.", expl=f"$f_{var} = {L(d)}$.")
    good = f"${L(d)}$"
    return mcq(m, stem, good, pick(good, [f"${L(w)}$" for w in wrong]), rng)


def gradient_mcq(rng):
    f = rnd_poly(rng)
    a, b = point(rng)
    g = [sp.nsimplify(sp.diff(f, v).subs({x: a, y: b})) for v in (x, y)]
    good = f"$({L(g[0])}, {L(g[1])})$"
    wrong = [f"$({L(g[1])}, {L(g[0])})$", f"$({L(-g[0])}, {L(g[1])})$", f"$({L(g[0] + 1)}, {L(g[1])})$", f"$({L(g[0])}, {L(g[1] - 1)})$"]
    stem = f"Find $\\nabla f({a}, {b})$ for $f(x, y) = {L(f)}$."
    m = meta(W, "gradient", "gradient", "m2w9-gradient-mcq", "easy", hint="(f_x, f_y) evaluated at the point.", expl=f"$\\nabla f({a}, {b}) = {good[1:-1]}$.")
    return mcq(m, stem, good, pick(good, wrong), rng)


def partials_msq(rng, diff):
    f = rnd_poly(rng)
    a, b = point(rng)
    fx, fy = [sp.diff(f, v).subs({x: a, y: b}) for v in (x, y)]
    facts = [
        (f"$f_x({a}, {b}) = {L(sp.nsimplify(fx))}$", True),
        (f"$f_y({a}, {b}) = {L(sp.nsimplify(fy))}$", True),
        (f"$f_x({a}, {b}) = {L(sp.nsimplify(fx + 1))}$", False),
        (f"$f_y({a}, {b}) = {L(sp.nsimplify(-fy))}$", fy == 0),
        (f"$f_x({a}, {b}) > f_y({a}, {b})$", bool(fx > fy)),
        (f"$\\nabla f({a}, {b}) = (0, 0)$", fx == 0 and fy == 0),
    ]
    opts = rng.sample(facts, 4)
    if not any(c for _, c in opts):
        return partials_msq(rng, diff)
    stem = f"Let $f(x, y) = {L(f)}$. Select all true statements."
    m = meta(W, "partial-derivatives", "computing partial derivatives", "m2w9-partials-msq", diff,
             hint="Compute f_x and f_y at the point once.", expl=f"$f_x({a}, {b}) = {L(sp.nsimplify(fx))}$ and $f_y({a}, {b}) = {L(sp.nsimplify(fy))}$.")
    return msq(m, stem, opts, rng)


THEORY = [
    ("If $f_x(0, 0)$ and $f_y(0, 0)$ both exist, then $f$ is continuous at $(0, 0)$.", False, "$f = xy/(x^2 + y^2)$, $f(0,0) = 0$ has both partials $0$ but is discontinuous."),
    ("If the limit of $f$ at $(0, 0)$ is the same along every straight line through the origin, the limit exists.", False, "$x^2y/(x^4 + y^2)$ gives 0 on lines but $1/2$ on $y = x^2$."),
    ("$f_x(a, b)$ is the directional derivative of $f$ at $(a, b)$ in the direction $(1, 0)$.", True, "By definition."),
    ("For a differentiable $f$ and unit vector $u$, $D_u f = \\nabla f \\cdot u$.", True, "Chain rule / linear approximation."),
    ("If two paths into $(0, 0)$ give different limits, the limit does not exist.", True, "A limit must be path-independent."),
    ("A polynomial in $x$ and $y$ is continuous everywhere.", True, "Sums and products of continuous functions."),
    ("The directional derivative in the direction $(3, 4)$ equals $3f_x + 4f_y$ for differentiable $f$.", False, "The direction must be normalised: $(3f_x + 4f_y)/5$."),
    ("If $f$ is continuous at $(a, b)$ then its partial derivatives exist there.", False, "$f = |x| + |y|$ at $(0, 0)$."),
    ("$\\lim_{(x,y) \\to (0,0)} x^2y^2/(x^2 + y^2) = 0$.", True, "It is at most $x^2 \\cdot y^2/(x^2+y^2) \\le x^2 \\to 0$."),
    ("The domain of $\\ln(xy)$ contains the point $(-1, -2)$.", True, "$xy = 2 > 0$."),
]
_USED: list = []


def theory_pq(rng, diff):
    want = rng.choice([(True, False), (False, True), (True, True), (False, False)])
    p = rng.choice([s for s in THEORY if s[1] == want[0] and s not in _USED])
    q = rng.choice([s for s in THEORY if s[1] == want[1] and s is not p and s not in _USED])
    _USED.extend([p, q])
    tp = pq_topics(W, THEORY, p, q)
    stem = f"- P: {p[0]}\n- Q: {q[0]}\n\nWhich option is correct?"
    m = meta(W, tp, "theory: limits, continuity, partials", "m2w9-theory-pq", diff, conf="inferred", source="independent_solve_match",
             hint="The classic counterexamples live at the origin.", expl=f"P is {'true' if p[1] else 'false'}: {p[2]} Q is {'true' if q[1] else 'false'}: {q[2]}")
    return mcq_fixed(m, stem, PQ_OPTIONS, truth_label(p[1], q[1]))


def comp_group(rng):
    k = rng.choice([1, 2, 3, 4])
    kind = rng.choice(["x2y", "xy2"])
    f = k * x ** 2 * y / (x ** 2 + y ** 2) if kind == "x2y" else k * x * y ** 2 / (x ** 2 + y ** 2)
    h = sp.Symbol("h")
    fx0 = sp.limit(f.subs({x: h, y: 0}) / h, h, 0)
    u = (1 / sp.sqrt(2), 1 / sp.sqrt(2))
    du = sp.limit(f.subs({x: h * u[0], y: h * u[1]}) / h, h, 0)
    ex, val, why = limit_info(f)
    assert ex and val == 0 and fx0 == 0
    shared = f"Let $f(x, y) = {L(f)}$ for $(x, y) \\ne (0, 0)$ and $f(0, 0) = 0$."
    pm = meta(W, "directional-derivative", "piecewise function at the origin", "m2w9-comp-origin", "hard",
              hint="At the origin use the limit definitions, not the formula for derivatives.", expl="All values at the origin come from difference quotients.")
    c1 = nat(meta(W, "partial-derivatives", "partial derivative from the definition", "m2w9-comp-origin-a", "medium", trap="differentiating the formula, which is undefined at 0",
                  hint="f_x(0,0) = lim (f(h, 0) - f(0, 0))/h.", expl=f"$f(h, 0) = 0$ for $h \\ne 0$, so $f_x(0, 0) = {L(fx0)}$."),
             "Find $f_x(0, 0)$.", fx0)
    c2 = nat(meta(W, "directional-derivative", "directional derivative from the definition", "m2w9-comp-origin-b", "hard",
                  hint="D_u f(0,0) = lim f(hu)/h with u = (1/sqrt2, 1/sqrt2).",
                  expl=f"$f(hu)/h = {L(sp.simplify(f.subs({x: h * u[0], y: h * u[1]}) / h))} \\to {L(du)} \\approx {float(du):.2f}$. It is not $\\nabla f(0,0) \\cdot u = 0$, so $f$ is not differentiable at the origin."),
             "Find the directional derivative of $f$ at $(0, 0)$ in the direction of $\\left(\\tfrac{1}{\\sqrt{2}}, \\tfrac{1}{\\sqrt{2}}\\right)$ (two decimal places).",
             float(du), tolerance=0.01)
    c3 = mcq_fixed(meta(W, "continuity-two-variables", "continuity at the origin", "m2w9-comp-origin-c", "medium", methods=["squeeze-theorem"],
                        hint="Is the limit at the origin equal to f(0, 0) = 0?", expl=why + " It equals $f(0, 0)$, so $f$ is continuous there."),
                   "Is $f$ continuous at $(0, 0)$?",
                   ["Yes, because the limit at the origin is 0", "No, because the limit depends on the path", "No, because f is not differentiable there", "No, because f(0, 0) is defined separately"],
                   "Yes, because the limit at the origin is 0")
    return comprehension(pm, shared, [c1, c2, c3])


def generate(rng: random.Random) -> list[dict]:
    _USED.clear()
    items = [
        partial_value(rng, "easy", x), partial_value(rng, "medium", y), grad_component(rng),
        dir_deriv(rng, "medium"), dir_deriv(rng, "hard"),
        limit_value(rng, "easy"), limit_value(rng, "medium"), limit_sentinel(rng), continuity_const(rng),
        level_value(rng), partial_value(rng, "easy", y),
        domain_mcq(rng, "easy"), domain_mcq(rng, "medium"), level_mcq(rng),
        limit_mcq(rng, "hard"), limit_mcq(rng, "medium"),
        partial_expr(rng, "easy"), partial_expr(rng, "medium"),
        gradient_mcq(rng), dir_deriv(rng, "medium", as_mcq=True),
        theory_pq(rng, "medium"), theory_pq(rng, "hard"),
        discontinuous_mcq(rng),
        limit_msq(rng, "hard"), limit_msq(rng, "medium"),
        partials_msq(rng, "easy"), partials_msq(rng, "medium"),
        domain_points_msq(rng, "easy", rng.choice([0, 4])), domain_points_msq(rng, "medium", rng.choice([1, 3, 5])),
    ]
    items += comp_group(rng)
    return items
