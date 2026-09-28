"""Maths 2, Week 10: Directional ascent and descent, tangent (hyper)plane, critical points.

Official week text: steepest ascent/descent; tangents; tangent hyperplane; critical points.
Sub-topics: steepest ascent / descent direction and rate (official) | directions of zero change (inferred) |
tangent plane to a graph and linear approximation (official) | tangent line to a graph in a direction (inferred; seen in exams) |
tangent hyperplane for f(x, y, z) (official) | normals to level curves / surfaces (inferred) | finding critical points (official).
All values come from sympy (gradients, solve for critical points).
"""
from __future__ import annotations

import random

import sympy as sp

from scripts.gen.lib import comprehension, mcq, mcq_fixed, msq, nat, pick
from scripts.gen.maths2._util import pq_topics, PQ_OPTIONS, fmt, meta, truth_label

W = 10
x, y, z = sp.symbols("x y z", real=True)
L = sp.latex


def poly_f(rng):
    a, b, c, d = rng.choice([1, 2, 3, -1]), rng.choice([1, -2, 3]), rng.choice([1, 2, -1]), rng.choice([2, -3, 1])
    return rng.choice([a * x ** 2 + b * x * y + c * y ** 2, a * x ** 2 * y + b * y ** 2 + d * x, a * x ** 3 + b * y ** 2 - c * x * y,
                       a * x * y + b * x ** 2 - d * y, a * x ** 2 + c * y ** 3 + b * x])


def pt(rng):
    return rng.choice([-2, -1, 1, 2]), rng.choice([-2, -1, 1, 2, 3])


def grad(f, a, b):
    return sp.Matrix([sp.diff(f, v).subs({x: a, y: b}) for v in (x, y)])


def vt(v) -> str:
    return "(" + ", ".join(L(sp.radsimp(sp.nsimplify(c))) for c in v) + ")"


def uvt(w) -> str:
    """Unit vector along integer w written as (1/sqrt(n)) (a, b) instead of radicals in each entry (QA loop 1)."""
    n2 = sum(c ** 2 for c in w)
    r = sp.sqrt(n2)
    pref = f"\\tfrac{{1}}{{{L(r)}}}" if r.is_integer else f"\\tfrac{{1}}{{\\sqrt{{{n2}}}}}"
    return pref + "(" + ", ".join(L(c) for c in w) + ")"


def f_and_point(rng):
    while True:
        f = poly_f(rng)
        a, b = pt(rng)
        g = grad(f, a, b)
        if any(g) and g[0] != 0 and g[1] != 0 and max(abs(c) for c in g) <= 30:
            return f, a, b, g


def max_rate(rng, diff, sign=1):
    f, a, b, g = f_and_point(rng)
    val = sign * g.norm()
    word = "maximum" if sign > 0 else "minimum"
    stem = f"Let $f(x, y) = {L(f)}$. Find the {word} value of the directional derivative of $f$ at $({a}, {b})$" + (" (two decimal places)." if not val.is_integer else ".")
    m = meta(W, "steepest-ascent-descent", f"{word} rate of change", f"m2w10-{'max' if sign > 0 else 'min'}-rate", diff,
             trap="the minimum rate is -|grad f|, not 0" if sign < 0 else None,
             hint="D_u f = grad f . u lies between -|grad f| and |grad f|.",
             expl=f"$\\nabla f({a}, {b}) = {vt(g)}$ and $\\|\\nabla f\\| = {L(g.norm())}$, so the {word} is ${L(val)}$" + ("." if val.is_integer else f" $\\approx {float(val):.2f}$."))
    return nat(m, stem, val, tolerance=0.0 if val.is_integer else 0.01)


def steepest_dir(rng, diff, ascent=True):
    f, a, b, g = f_and_point(rng)
    w = g if ascent else -g
    good = f"${uvt(w)}$"
    wrong = [f"${uvt(-w)}$", f"${vt(w)}$", f"${uvt([w[1], w[0]])}$", f"${uvt([-w[1], w[0]])}$"]
    stem = f"Let $f(x, y) = {L(f)}$. In which unit direction does $f$ {'increase' if ascent else 'decrease'} most rapidly at $({a}, {b})$?"
    m = meta(W, "steepest-ascent-descent", "direction of steepest ascent/descent", f"m2w10-steepest-{'up' if ascent else 'down'}", diff,
             trap="the un-normalised gradient is offered; the question asks for a UNIT vector" if ascent else "descent is along MINUS the gradient",
             hint="Steepest ascent is along grad f, steepest descent along -grad f; normalise.",
             expl=f"$\\nabla f({a}, {b}) = {vt(g)}$, so the direction is {'' if ascent else 'minus '}the normalised gradient: {good}.")
    return mcq(m, stem, good, pick(good, wrong), rng)


def zero_dirs(rng):
    f, a, b, g = f_and_point(rng)
    good = f"$\\pm{uvt([-g[1], g[0]])}$"
    wrong = [f"$\\pm{uvt(g)}$", f"$\\pm{uvt([g[1], g[0]])}$", "No such direction exists", "$\\pm(1, 0)$"]
    stem = f"Let $f(x, y) = {L(f)}$. Along which unit directions is the rate of change of $f$ at $({a}, {b})$ zero?"
    m = meta(W, "steepest-ascent-descent", "directions of zero change", "m2w10-zero-dirs", "hard", conf="inferred", trap="perpendicular to the gradient, not along it",
             hint="D_u f = grad f . u = 0: u must be perpendicular to the gradient.",
             expl=f"$\\nabla f({a}, {b}) = {vt(g)}$; the unit vectors perpendicular to it are {good}.")
    return mcq(m, stem, good, pick(good, wrong), rng)


def tangent_plane_expr(f, a, b):
    g = grad(f, a, b)
    c = f.subs({x: a, y: b})
    return sp.expand(c + g[0] * (x - a) + g[1] * (y - b)), g, c


def tangent_plane_eq(rng, diff):
    f, a, b, g = f_and_point(rng)
    T, g, c = tangent_plane_expr(f, a, b)
    good = f"$z = {L(T)}$"
    wrong = [f"$z = {L(sp.expand(c + g[0] * (x + a) + g[1] * (y + b)))}$", f"$z = {L(sp.expand(g[0] * (x - a) + g[1] * (y - b)))}$",
             f"$z = {L(sp.expand(c + g[1] * (x - a) + g[0] * (y - b)))}$", f"$z = {L(sp.expand(c - g[0] * (x - a) - g[1] * (y - b)))}$"]
    stem = f"Which is the tangent plane to $z = {L(f)}$ at the point where $(x, y) = ({a}, {b})$?"
    m = meta(W, "tangent-plane", "tangent plane to a graph", "m2w10-tangent-plane-eq", diff, methods=["tangent-plane-formula"],
             trap="forgetting the constant f(a, b)" if diff != "easy" else None,
             hint="z = f(a, b) + f_x(a, b)(x - a) + f_y(a, b)(y - b).",
             expl=f"$f({a}, {b}) = {L(c)}$, $\\nabla f = {vt(g)}$, so $z = {L(c)} + ({L(g[0])})({L(x - a)}) + ({L(g[1])})({L(y - b)})$, i.e. {good}.")
    return mcq(m, stem, good, pick(good, wrong), rng)


def linear_approx(rng, diff, as_mcq=False):
    f, a, b, g = f_and_point(rng)
    h, k = rng.choice([sp.Rational(1, 10), sp.Rational(-1, 10), sp.Rational(1, 20)]), rng.choice([sp.Rational(1, 10), sp.Rational(-1, 20), sp.Rational(1, 5)])
    T, g, c = tangent_plane_expr(f, a, b)
    approx = T.subs({x: a + h, y: b + k})
    px, py = a + h, b + k
    m = meta(W, "tangent-plane", "linear approximation", "m2w10-linear-approx" + ("-mcq" if as_mcq else ""), diff, methods=["tangent-plane-formula"],
             hint="Use the tangent plane at the nearby grid point.",
             expl=f"$f({a}, {b}) = {L(c)}$ and $\\nabla f({a}, {b}) = {vt(g)}$, so $f \\approx {L(c)} + ({L(g[0])})({L(h)}) + ({L(g[1])})({L(k)}) = {float(approx):.2f}$.")
    stem = f"Use the tangent plane of $f(x, y) = {L(f)}$ at $({a}, {b})$ to approximate $f({float(px):g}, {float(py):g})$"
    if as_mcq:
        opts = [f"${float(approx):.2f}$", f"${float(c):.2f}$", f"${float(c + g[0] * h - g[1] * k):.2f}$", f"${float(f.subs({x: px, y: py}) + 1):.2f}$", f"${float(c + g[0] * k + g[1] * h):.2f}$"]
        return mcq(m, stem + ".", opts[0], pick(opts[0], opts[1:]), rng)
    return nat(m, stem + " (two decimal places).", float(approx), tolerance=0.01)


def tangent_line_dir(rng):
    f, a, b, g = f_and_point(rng)
    u = rng.choice([(sp.Rational(3, 5), sp.Rational(4, 5)), (sp.Rational(-4, 5), sp.Rational(3, 5)), (sp.Rational(5, 13), sp.Rational(12, 13))])
    du = g[0] * u[0] + g[1] * u[1]
    c = f.subs({x: a, y: b})
    zt = c + 2 * du
    stem = (f"Consider the tangent line to the graph of $f(x, y) = {L(f)}$ at $({a}, {b}, {L(c)})$ in the direction $u = ({L(u[0])}, {L(u[1])})$, parametrised as "
            f"$(x, y, z) = ({a}, {b}, {L(c)}) + t\\,(u_1, u_2, D_u f({a}, {b}))$. Find the $z$-coordinate at $t = 2$" + ("." if zt.is_integer else " (two decimal places)."))
    m = meta(W, "tangent-line-in-direction", "tangent line to a graph in a direction", "m2w10-tangent-line-dir", "hard", conf="inferred",
             methods=["unit-vector-then-dot-gradient"], hint="The slope of the tangent line in direction u is D_u f = grad f . u.",
             expl=f"$D_u f = {L(du)}$, so $z = {L(c)} + 2({L(du)}) = {L(zt)}$.")
    return nat(m, stem, zt, tolerance=0.0 if zt.is_integer else 0.01)


def hyperplane(rng):
    a, b, c = rng.choice([1, 2, -1]), rng.choice([1, -1, 2]), rng.choice([1, 2, -2])
    F = rng.choice([a * x * y + b * y * z + c * z * x, a * x ** 2 + b * y * z - c * z, a * x * y * z + b * x ** 2 - z])
    p = [rng.choice([-1, 1, 2]) for _ in range(3)]
    g = [sp.diff(F, v).subs(dict(zip((x, y, z), p))) for v in (x, y, z)]
    w0 = F.subs(dict(zip((x, y, z), p)))
    q = [pi + d for pi, d in zip(p, (sp.Rational(1, 10), sp.Rational(-1, 10), sp.Rational(1, 10)))]
    approx = w0 + sum(gi * (qi - pi) for gi, qi, pi in zip(g, q, p))
    stem = (f"The tangent hyperplane to $w = f(x, y, z) = {L(F)}$ at $({p[0]}, {p[1]}, {p[2]})$ is used to approximate "
            f"$f({float(q[0]):g}, {float(q[1]):g}, {float(q[2]):g})$. Find the approximation (two decimal places).")
    m = meta(W, "tangent-plane", "tangent hyperplane", "m2w10-hyperplane", "hard", methods=["tangent-plane-formula"],
             hint="w = f(p) + grad f(p) . (q - p) in three variables.",
             expl=f"$f(p) = {L(w0)}$, $\\nabla f(p) = ({', '.join(L(v) for v in g)})$, so the approximation is ${float(approx):.2f}$.")
    return nat(m, stem, float(approx), tolerance=0.01)


def surface_normal(rng):
    a, b = rng.choice([1, 2, 3]), rng.choice([1, 2, 4])
    F = x ** 2 + a * y ** 2 + b * z ** 2
    while True:
        p = [rng.choice([-2, -1, 1, 2]) for _ in range(3)]
        c = F.subs(dict(zip((x, y, z), p)))
        break
    g = [sp.diff(F, v).subs(dict(zip((x, y, z), p))) for v in (x, y, z)]
    k = rng.randrange(3)
    stem = f"The surface ${L(F)} = {c}$ passes through $({p[0]}, {p[1]}, {p[2]})$. Using the normal vector $\\nabla F$ there (with $F = {L(F)}$), find component {k + 1} of that normal vector."
    m = meta(W, "tangent-plane", "normals to level surfaces", "m2w10-surface-normal", "easy", conf="inferred",
             hint="The gradient of F is normal to the level surface F = c.", expl=f"$\\nabla F = ({', '.join(L(v) for v in g)})$ at the point.")
    return nat(m, stem, g[k])


def level_curve_normal(rng):
    f, a, b, g = f_and_point(rng)
    c = f.subs({x: a, y: b})
    good = f"${vt(g)}$"
    wrong = [f"${vt(sp.Matrix([-g[1], g[0]]))}$", f"${vt(sp.Matrix([g[1], g[0]]))}$", f"${vt(sp.Matrix([a, b]))}$", f"${vt(sp.Matrix([g[0], -g[1]]))}$"]
    stem = f"Which vector is normal (perpendicular) to the level curve $f(x, y) = {L(c)}$ of $f(x, y) = {L(f)}$ at $({a}, {b})$?"
    m = meta(W, "gradient", "gradient is normal to level curves", "m2w10-level-normal", "easy", conf="inferred", trap="the tangent direction is offered too",
             hint="The gradient is perpendicular to level curves.", expl=f"$\\nabla f({a}, {b}) = {good[1:-1]}$ is normal to the level curve; $({L(-g[1])}, {L(g[0])})$ is tangent to it.")
    return mcq(m, stem, good, pick(good, wrong), rng)


def quad_f(rng):
    while True:
        a, c = rng.choice([1, 2, 3, -1, -2]), rng.choice([1, 2, 3, -1, -2])
        b = rng.choice([0, 1, -1, 2])
        d, e = rng.randint(-6, 6), rng.randint(-6, 6)
        f = a * x ** 2 + b * x * y + c * y ** 2 + d * x + e * y
        sol = sp.solve([sp.diff(f, x), sp.diff(f, y)], [x, y], dict=True)
        if len(sol) == 1 and all(v.is_integer or v.q in (2, 3, 4) for v in sol[0].values()):
            return f, sol[0]


def critical_coord(rng, diff):
    f, s = quad_f(rng)
    var = rng.choice([x, y])
    val = s[var]
    stem = f"Find the {L(var)}-coordinate of the critical point of $f(x, y) = {L(f)}$" + ("." if val.is_integer else " (two decimal places).")
    m = meta(W, "critical-points", "critical points of a quadratic", "m2w10-critical-coord", diff, methods=["substitute-symmetric-critical-eqs"],
             hint="Solve f_x = 0 and f_y = 0 together.", expl=f"$f_x = {L(sp.diff(f, x))} = 0$, $f_y = {L(sp.diff(f, y))} = 0$ give $(x, y) = ({L(s[x])}, {L(s[y])})$.")
    return nat(m, stem, val, tolerance=0.0 if val.is_integer else 0.01)


def cubic_f(rng):
    p, q = rng.choice([1, 2, 3]), rng.randint(-3, 3)
    kind = rng.choice(["a", "b", "c"])
    if kind == "a":
        f = x ** 3 - 3 * p ** 2 * x + y ** 2 - 2 * q * y
    elif kind == "b":
        f = x ** 3 + y ** 3 - 3 * p * x * y
    else:
        f = x ** 3 - 3 * p ** 2 * x + y ** 3 - 3 * y
    sols = sp.solve([sp.diff(f, x), sp.diff(f, y)], [x, y], dict=True)
    real = [s for s in sols if all(v.is_real for v in s.values())]
    return f, real


def critical_count(rng):
    f, real = cubic_f(rng)
    stem = f"How many critical points does $f(x, y) = {L(f)}$ have?"
    m = meta(W, "critical-points", "finding critical points", "m2w10-critical-count", "medium", trap="complex solutions do not count" if len(real) < 4 else None,
             hint="Solve f_x = 0 and f_y = 0; substitute one equation into the other.",
             expl="Real critical points: " + ", ".join(f"$({L(s[x])}, {L(s[y])})$" for s in real) + f" ({len(real)} in total).")
    return nat(m, stem, len(real))


def critical_set_mcq(rng, diff):
    f, real = cubic_f(rng)
    pts = sorted(((s[x], s[y]) for s in real), key=lambda p: (float(p[0]), float(p[1])))
    txt = lambda ps: "$" + ", ".join(f"({L(a)}, {L(b)})" for a, b in ps) + "$"
    good = txt(pts)
    wrong = [txt(pts[:1]), txt([(-a, b) for a, b in pts] + ([(0, 0)] if (0, 0) not in pts else [])), txt([(b, a) for a, b in pts] + [(1, 1)]), "$(0, 0)$ only" if pts != [(0, 0)] else "$(1, 1)$ only"]
    stem = f"Which list gives **all** critical points of $f(x, y) = {L(f)}$?"
    m = meta(W, "critical-points", "finding critical points", "m2w10-critical-set", diff, methods=["substitute-symmetric-critical-eqs"],
             hint="Set both partial derivatives to 0 and find every real solution.",
             expl=f"$f_x = {L(sp.diff(f, x))}$, $f_y = {L(sp.diff(f, y))}$; the real solutions are {good}.")
    return mcq(m, stem, good, pick(good, wrong), rng)


def critical_msq(rng, diff):
    f, real = cubic_f(rng)
    pts = {(s[x], s[y]) for s in real}
    cands = list(pts)[:2]
    extra = [(0, 0), (1, 1), (-1, 1), (1, -1), (2, 0), (0, 1)]
    rng.shuffle(extra)
    for e in extra:
        if len(cands) >= 4:
            break
        if e not in cands:
            cands.append(e)
    opts = [(f"$({L(sp.sympify(a))}, {L(sp.sympify(b))})$", (sp.sympify(a), sp.sympify(b)) in pts) for a, b in cands]
    if not any(c for _, c in opts):
        return critical_msq(rng, diff)
    stem = f"Select all critical points of $f(x, y) = {L(f)}$."
    m = meta(W, "critical-points", "finding critical points", "m2w10-critical-msq", diff, trap="points where only one partial derivative vanishes",
             hint="Check f_x = 0 AND f_y = 0 at each point.", expl=f"Critical points: " + ", ".join(f"$({L(a)}, {L(b)})$" for a, b in sorted(pts, key=lambda p: (float(p[0]), float(p[1])))) + ".")
    return msq(m, stem, opts, rng)


def ascent_msq(rng, diff):
    f, a, b, g = f_and_point(rng)
    n = g.norm()
    facts = [
        (f"The maximum rate of increase of $f$ at $({a}, {b})$ is ${L(n)}$", True),
        (f"$f$ increases fastest at $({a}, {b})$ in the direction ${uvt(g)}$", True),
        (f"$f$ decreases fastest at $({a}, {b})$ in the direction ${uvt(g)}$", False),
        (f"The rate of change of $f$ at $({a}, {b})$ in the direction ${uvt([-g[1], g[0]])}$ is $0$", True),
        (f"The smallest value of the directional derivative $D_u f({a}, {b})$ over unit vectors $u$ is $0$", False),
        (f"The maximum rate of increase of $f$ at $({a}, {b})$ is ${L(abs(g[0]) + abs(g[1]))}$", abs(g[0]) + abs(g[1]) == n),
    ]
    opts = rng.sample(facts, 4)
    if all(c for _, c in opts) or not any(c for _, c in opts):
        return ascent_msq(rng, diff)
    stem = f"Let $f(x, y) = {L(f)}$. Select all true statements."
    m = meta(W, "steepest-ascent-descent", "steepest ascent and descent", "m2w10-ascent-msq", diff,
             hint="Everything follows from grad f at the point.", expl=f"$\\nabla f({a}, {b}) = {vt(g)}$ with length ${L(n)}$; the rate ranges over $[-{L(n)}, {L(n)}]$ and is 0 perpendicular to the gradient.")
    return msq(m, stem, opts, rng)


def tangent_plane_points(rng, diff):
    f, a, b, g = f_and_point(rng)
    T, g, c = tangent_plane_expr(f, a, b)
    opts = []
    for dx, dy in rng.sample([(1, 0), (0, 1), (1, 1), (-1, 2), (2, -1)], 2):
        opts.append((f"$({a + dx}, {b + dy}, {L(T.subs({x: a + dx, y: b + dy}))})$", True))
    while len(opts) < 4:
        dx, dy = rng.randint(-2, 2), rng.randint(-2, 2)
        zz = T.subs({x: a + dx, y: b + dy}) + rng.choice([1, -1, 2])
        t = f"$({a + dx}, {b + dy}, {L(zz)})$"
        if t not in [o[0] for o in opts]:
            opts.append((t, False))
    stem = f"Select all points that lie on the tangent plane to $z = {L(f)}$ at $({a}, {b}, {L(c)})$."
    m = meta(W, "tangent-plane", "tangent plane to a graph", "m2w10-plane-points", diff, methods=["tangent-plane-formula"],
             hint="Find the plane first, then substitute each point.", expl=f"The tangent plane is $z = {L(T)}$.")
    return msq(m, stem, opts, rng)


THEORY = [
    ("At a point where $\\nabla f \\ne 0$, $f$ increases fastest in the direction of $\\nabla f$.", True, "$D_u f = \\|\\nabla f\\|\\cos\\theta$ is largest at $\\theta = 0$."),
    ("At every critical point $f$ has a local maximum or a local minimum.", False, "$f = x^2 - y^2$ has a saddle at the origin."),
    ("The tangent plane to $z = f(x, y)$ at a critical point is horizontal.", True, "Both slopes $f_x, f_y$ are 0."),
    ("The gradient is tangent to the level curve through the point.", False, "It is perpendicular to the level curve."),
    ("The maximum rate of change of $f$ at a point equals $\\|\\nabla f\\|$ there.", True, "Cauchy-Schwarz on $\\nabla f \\cdot u$."),
    ("If $\\nabla f(a, b) = 0$, the directional derivative at $(a, b)$ is 0 in every direction.", True, "$D_u f = \\nabla f \\cdot u = 0$."),
    ("The steepest descent direction is perpendicular to the gradient.", False, "It is $-\\nabla f$."),
    ("A function of two variables can have infinitely many critical points.", True, "$f = (x - y)^2$ is critical on the whole line $y = x$."),
    ("The minimum value of $D_u f(a, b)$ over unit vectors $u$ is $0$.", False, "It is $-\\|\\nabla f(a, b)\\|$."),
    ("The tangent plane gives the best linear approximation of a differentiable $f$ near the point.", True, "That is the definition of differentiability."),
]
_USED: list = []


def theory_pq(rng, diff):
    want = rng.choice([(True, False), (False, True), (True, True), (False, False)])
    p = rng.choice([s for s in THEORY if s[1] == want[0] and s not in _USED])
    q = rng.choice([s for s in THEORY if s[1] == want[1] and s is not p and s not in _USED])
    _USED.extend([p, q])
    tp = pq_topics(W, THEORY, p, q)
    stem = f"- P: {p[0]}\n- Q: {q[0]}\n\nWhich option is correct?"
    m = meta(W, tp, "theory: gradients, tangents, critical points", "m2w10-theory-pq", diff, conf="inferred", source="independent_solve_match",
             hint="grad f . u = |grad f| cos(theta) explains most of these.", expl=f"P is {'true' if p[1] else 'false'}: {p[2]} Q is {'true' if q[1] else 'false'}: {q[2]}")
    return mcq_fixed(m, stem, PQ_OPTIONS, truth_label(p[1], q[1]))


def comp_group(rng):
    p, q = rng.choice([1, 2]), rng.choice([1, 2, -1])
    f = x ** 3 - 3 * p ** 2 * x + y ** 2 - 2 * q * y
    sols = sp.solve([sp.diff(f, x), sp.diff(f, y)], [x, y], dict=True)
    pos = next(s for s in sols if s[x] > 0)
    fval = f.subs(pos)
    g0 = grad(f, 0, 0)
    shared = f"Let $f(x, y) = {L(f)}$."
    pm = meta(W, "critical-points", "critical points and gradients", "m2w10-comp-crit", "medium",
              hint="f_x depends only on x and f_y only on y.", expl=f"$f_x = {L(sp.diff(f, x))}$, $f_y = {L(sp.diff(f, y))}$.")
    c1 = nat(meta(W, "critical-points", "finding critical points", "m2w10-comp-crit-a", "easy", hint="Solve each equation separately.",
                  expl=f"$x = \\pm {p}$ and $y = {q}$: {len(sols)} critical points."), "How many critical points does $f$ have?", len(sols))
    c2 = nat(meta(W, "critical-points", "finding critical points", "m2w10-comp-crit-b", "medium", hint="Use the critical point with x > 0.",
                  expl=f"At $({p}, {q})$, $f = {L(fval)}$."), "Find the value of $f$ at the critical point with $x > 0$.", fval)
    n = g0.norm()
    good = f"${L(n)}$"
    c3 = mcq(meta(W, "steepest-ascent-descent", "maximum rate of change", "m2w10-comp-crit-c", "hard", trap="adding |f_x| + |f_y| instead of the Euclidean norm",
                  hint="Maximum rate = |grad f(0, 0)|.", expl=f"$\\nabla f(0, 0) = {vt(g0)}$, length ${L(n)}$."),
             "What is the maximum rate of increase of $f$ at $(0, 0)$?", good,
             pick(good, [f"${L(abs(g0[0]) + abs(g0[1]))}$", f"${L(g0[0] ** 2 + g0[1] ** 2)}$", "$0$", f"${L(-n)}$"]), rng)
    return comprehension(pm, shared, [c1, c2, c3])


def generate(rng: random.Random) -> list[dict]:
    _USED.clear()
    items = [
        max_rate(rng, "easy"), max_rate(rng, "medium"), max_rate(rng, "medium", sign=-1),
        linear_approx(rng, "medium"), linear_approx(rng, "easy"), tangent_line_dir(rng),
        critical_count(rng), critical_coord(rng, "easy"), critical_coord(rng, "medium"),
        hyperplane(rng), surface_normal(rng),
        steepest_dir(rng, "easy"), steepest_dir(rng, "medium", ascent=False),
        tangent_plane_eq(rng, "medium"), tangent_plane_eq(rng, "easy"),
        critical_set_mcq(rng, "medium"), critical_set_mcq(rng, "hard"),
        zero_dirs(rng), theory_pq(rng, "medium"), theory_pq(rng, "easy"),
        level_curve_normal(rng), linear_approx(rng, "easy", as_mcq=True),
        critical_msq(rng, "medium"), critical_msq(rng, "hard"),
        ascent_msq(rng, "medium"), ascent_msq(rng, "hard"),
        tangent_plane_points(rng, "easy"), tangent_plane_points(rng, "medium"),
    ]
    items += [steepest_dir(rng, "hard", ascent=False)]
    items += comp_group(rng)
    return items
