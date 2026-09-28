"""Maths 2, Week 11: Higher-order partial derivatives, Hessian and local extrema (f(x,y) and f(x,y,z));
differentiability for multivariable functions; review of Maths 2.

Sub-topics: second-order partials and Clairaut (official) | Hessian matrix (official) | second derivative test incl. inconclusive
cases (official) | extrema for f(x, y, z) via Hessian eigenvalues (official) | differentiability at the origin (official) |
constrained optimisation by the proportional shortcut (inferred: NOT in the official weeks, seen in exams; tagged to the unplaced
topic constrained-optimization-lagrange so it can be filtered out).
Differentiability keys: partials from one-sided difference quotients, then the remainder
R = (f - f_x h - f_y k)/r in polar form must tend to 0 uniformly in theta (symbolic expression shown in the explanation,
plus a numeric check on a theta grid at small r).
"""
from __future__ import annotations

import math
import random

import sympy as sp

from scripts.gen.lib import comprehension, mat, mcq, mcq_fixed, msq, nat, pick
from scripts.gen.maths2._util import pq_topics, PQ_OPTIONS, fmt, meta, truth_label

W = 11
x, y, z, h, r, th = sp.symbols("x y z h r theta", real=True)
L = sp.latex
CLASS = ["Local minimum", "Local maximum", "Saddle point", "The second derivative test is inconclusive"]


def hess(f, vars_=(x, y)):
    return sp.Matrix([[sp.diff(f, a, b) for b in vars_] for a in vars_])


def classify(f, p, vars_=(x, y)):
    H = hess(f, vars_).subs(dict(zip(vars_, p)))
    if len(vars_) == 2:
        D = H.det()
        if D > 0:
            return ("Local minimum" if H[0, 0] > 0 else "Local maximum"), H, D
        if D < 0:
            return "Saddle point", H, D
        return "The second derivative test is inconclusive", H, D
    evs = [float(e) for e in H.eigenvals(multiple=True)]
    if all(e > 0 for e in evs):
        return "Local minimum", H, evs
    if all(e < 0 for e in evs):
        return "Local maximum", H, evs
    if any(e > 0 for e in evs) and any(e < 0 for e in evs):
        return "Saddle point", H, evs
    return "The second derivative test is inconclusive", H, evs


def crit(f, vars_=(x, y)):
    sols = sp.solve([sp.diff(f, v) for v in vars_], list(vars_), dict=True)
    return [tuple(s[v] for v in vars_) for s in sols if all(s[v].is_real for v in vars_)]


def smooth_f(rng):
    a, b, c = rng.choice([1, 2, 3, -1]), rng.choice([1, -2, 3, 2]), rng.choice([1, -1, 2])
    return rng.choice([a * x ** 3 * y + b * x * y ** 2 + c * y, a * x ** 2 * y ** 2 + b * x ** 3 - c * y ** 2, a * sp.exp(x * y) + b * x ** 2 * y,
                       a * x * sp.sin(y) + b * x ** 2 * y ** 3, a * x ** 4 + b * x * y + c * y ** 3])


def second_partial(rng, diff, kind):
    f = smooth_f(rng)
    p = (rng.choice([-1, 1, 2]), rng.choice([-1, 0, 1, 2]))
    v1, v2 = {"xx": (x, x), "yy": (y, y), "xy": (x, y)}[kind]
    d = sp.diff(f, v1, v2)
    val = d.subs({x: p[0], y: p[1]})
    lab = {"xx": "f_{xx}", "yy": "f_{yy}", "xy": "f_{xy}"}[kind]
    stem = f"Let $f(x, y) = {L(f)}$. Find ${lab}({p[0]}, {p[1]})$" + ("." if val.is_integer else " (two decimal places).")
    m = meta(W, "higher-order-partials", "second-order partial derivatives", f"m2w11-second-{kind}", diff,
             hint="Differentiate twice, one variable at a time.", expl=f"${lab} = {L(d)}$, which is ${L(sp.nsimplify(val))}$ at the point" + ("." if val.is_integer else f" $\\approx {float(val):.2f}$."))
    return nat(m, stem, val, tolerance=0.0 if val.is_integer else 0.01)


def clairaut(rng):
    f = smooth_f(rng)
    p = (rng.choice([-1, 1, 2]), rng.choice([-1, 1, 2]))
    fxy = sp.diff(f, x, y).subs({x: p[0], y: p[1]})
    fyx = sp.diff(f, y, x).subs({x: p[0], y: p[1]})
    assert sp.simplify(fxy - fyx) == 0
    stem = f"For $f(x, y) = {L(f)}$ one computes $f_{{xy}}({p[0]}, {p[1]}) = {L(fxy)}$. What is $f_{{yx}}({p[0]}, {p[1]})$" + ("?" if fxy.is_integer else " (two decimal places)?")
    m = meta(W, "higher-order-partials", "Clairaut's theorem", "m2w11-clairaut", "easy",
             hint="For smooth functions the mixed partials agree.", expl=f"$f$ has continuous second partials, so $f_{{yx}} = f_{{xy}} = {L(fxy)}$ (also checked directly).")
    return nat(m, stem, fyx, tolerance=0.0 if fyx.is_integer else 0.01)


def quad_crit(rng):
    while True:
        a, c = rng.choice([1, 2, 3, -1, -2, -3]), rng.choice([1, 2, 3, -1, -2, -3])
        b = rng.choice([0, 1, -1, 2, -2, 3])
        d, e = rng.randint(-6, 6), rng.randint(-6, 6)
        f = a * x ** 2 + b * x * y + c * y ** 2 + d * x + e * y
        cp = crit(f)
        if len(cp) == 1 and all(v.is_integer for v in cp[0]) and hess(f).det() != 0:
            return f, cp[0]


def hessian_det(rng, diff):
    f = smooth_f(rng) if diff == "hard" else rng.choice([quad_crit(rng)[0], smooth_f(rng)])
    p = (rng.choice([-1, 1, 2]), rng.choice([-1, 1]))
    H = hess(f).subs({x: p[0], y: p[1]})
    D = H.det()
    stem = f"Let $f(x, y) = {L(f)}$. Find the determinant of the Hessian of $f$ at $({p[0]}, {p[1]})$" + ("." if D.is_integer else " (two decimal places).")
    m = meta(W, "hessian", "Hessian determinant", "m2w11-hessian-det", diff, methods=["hessian-det-test"],
             hint="D = f_xx f_yy - (f_xy)^2 at the point.", expl=f"$H = {mat(H)}$, so $D = {L(sp.nsimplify(D))}$.")
    return nat(m, stem, D, tolerance=0.0 if D.is_integer else 0.01)


def extreme_value(rng, diff):
    while True:
        f, p = quad_crit(rng)
        cls, H, D = classify(f, p)
        if cls in ("Local minimum", "Local maximum"):
            break
    val = f.subs({x: p[0], y: p[1]})
    word = "minimum" if cls == "Local minimum" else "maximum"
    stem = f"$f(x, y) = {L(f)}$ has exactly one critical point, and it is a local {word}. Find the value of $f$ there."
    m = meta(W, "second-derivative-test", "local extrema", "m2w11-extreme-value", diff, methods=["hessian-det-test"],
             hint="Solve f_x = f_y = 0, then evaluate f.", expl=f"The critical point is $({L(p[0])}, {L(p[1])})$ with $D = {L(D)} > 0$ and $f_{{xx}} = {L(H[0, 0])}$; $f = {L(val)}$ there.")
    return nat(m, stem, val)


def cubic(rng):
    kind = rng.choice(["a", "b", "c"])
    p = rng.choice([1, 2])
    if kind == "a":
        f = x ** 3 + y ** 3 - 3 * p * x * y
    elif kind == "b":
        f = x ** 3 - 3 * p ** 2 * x + y ** 2
    else:
        f = x ** 3 - 3 * x + y ** 3 - 3 * p ** 2 * y
    return f


def count_type(rng, which):
    f = cubic(rng)
    pts = crit(f)
    n = sum(1 for q in pts if classify(f, q)[0] == which)
    stem = f"How many {'saddle points' if which == 'Saddle point' else 'local minima'} does $f(x, y) = {L(f)}$ have?"
    m = meta(W, "second-derivative-test", "classifying critical points", "m2w11-count-" + ("saddle" if which == "Saddle point" else "min"), "hard" if which == "Saddle point" else "medium",
             trap="D > 0 with f_xx < 0 is a maximum, not a saddle" if which == "Saddle point" else None,
             methods=["hessian-det-test"], hint="Find all critical points, then apply the D test to each.",
             expl="; ".join(f"$({L(q[0])}, {L(q[1])})$: {classify(f, q)[0].lower()} ($D = {L(classify(f, q)[2])}$)" for q in pts) + f". Count: {n}.")
    return nat(m, stem, n)


def hessian_3_entry(rng):
    a, b, c = rng.choice([1, 2, -1]), rng.choice([1, -2, 3]), rng.choice([2, 1, -1])
    f = a * x ** 2 * y + b * y * z ** 2 + c * x * y * z
    p = [rng.choice([-1, 1, 2]) for _ in range(3)]
    H = hess(f, (x, y, z)).subs(dict(zip((x, y, z), p)))
    i, j = rng.sample(range(3), 2) if rng.random() < 0.6 else (rng.randrange(3),) * 2
    names = "xyz"
    stem = f"Let $f(x, y, z) = {L(f)}$. Find the $({i + 1}, {j + 1})$ entry of the Hessian of $f$ at $({p[0]}, {p[1]}, {p[2]})$ (variables ordered $x, y, z$)."
    m = meta(W, "hessian", "Hessian of f(x, y, z)", "m2w11-hessian3-entry", "medium",
             hint=f"Entry (i, j) is the second partial with respect to the i-th and j-th variables.",
             expl=f"$f_{{{names[i]}{names[j]}}} = {L(sp.diff(f, (x, y, z)[i], (x, y, z)[j]))}$, which is ${L(H[i, j])}$ at the point.")
    return nat(m, stem, H[i, j])


def lagrange(rng):
    kind = rng.choice(["prod", "sq"])
    c = rng.choice([4, 6, 8, 10, 12])
    lam = sp.Symbol("lambda")
    if kind == "prod":
        f, g = x * y, x + y - c
        sol = sp.solve([sp.diff(f, x) - lam, sp.diff(f, y) - lam, g], [x, y, lam], dict=True)[0]
        val = f.subs(sol)
        stem = f"Find the maximum value of $xy$ subject to $x + y = {c}$."
        expl = f"Lagrange: $y = \\lambda$, $x = \\lambda$, so $x = y = {c // 2}$ and $xy = {L(val)}$ (a maximum: $xy = x({c} - x)$ is a downward parabola)."
    else:
        a, b = rng.choice([1, 2, 3]), rng.choice([1, 2, -1])
        f, g = x ** 2 + y ** 2, a * x + b * y - c
        sol = sp.solve([2 * x - lam * a, 2 * y - lam * b, g], [x, y, lam], dict=True)[0]
        val = f.subs(sol)
        stem = f"Find the minimum value of $x^2 + y^2$ subject to ${L(a * x + b * y)} = {c}$" + ("." if val.is_integer else " (two decimal places).")
        expl = f"At the optimum $(x, y)$ is proportional to $({a}, {b})$: $(x, y) = ({L(sol[x])}, {L(sol[y])})$, giving ${L(val)}$ (the squared distance from 0 to the line)."
    m = meta(W, "constrained-optimization-lagrange", "constrained optimisation", "m2w11-lagrange", "medium", conf="inferred", methods=["lagrange-proportional-shortcut"],
             hint="Either substitute the constraint, or use grad f = lambda grad g.", expl=expl + " (Not in the official week list; kept for exam practice.)")
    return nat(m, stem, val, tolerance=0.0 if val.is_integer else 0.01)


def classify_mcq(rng, diff, force=None):
    if force == "inconclusive":
        k = rng.choice([1, 2, 3])
        f = rng.choice([x ** 4 + k * y ** 4, x ** 4 - k * y ** 4, -x ** 4 - k * y ** 2, x ** 3 + k * y ** 2])
        p = (0, 0)
    else:
        while True:
            f = cubic(rng) if diff != "easy" else quad_crit(rng)[0]
            pts = crit(f)
            p = rng.choice(pts)
            if force is None or classify(f, p)[0] == force:
                break
    cls, H, D = classify(f, p)
    assert cls in CLASS
    stem = f"$({L(p[0])}, {L(p[1])})$ is a critical point of $f(x, y) = {L(f)}$. What does the second derivative test say about it?"
    m = meta(W, "second-derivative-test", "second derivative test", "m2w11-classify", diff, methods=["hessian-det-test"],
             trap="D = 0 means the test says nothing" if cls == CLASS[3] else ("D < 0 is a saddle whatever the sign of f_xx" if cls == "Saddle point" else None),
             hint="D = f_xx f_yy - f_xy^2: D > 0 and f_xx > 0 min; D > 0 and f_xx < 0 max; D < 0 saddle; D = 0 inconclusive.",
             expl=f"$H = {mat(H)}$, $D = {L(D)}$" + (f", $f_{{xx}} = {L(H[0, 0])}$" if D != 0 else "") + f": {cls.lower()}.")
    return mcq_fixed(m, stem, CLASS, cls)


def hessian_mcq(rng, diff):
    f = smooth_f(rng)
    p = (rng.choice([-1, 1, 2]), rng.choice([-1, 1]))
    H = hess(f).subs({x: p[0], y: p[1]})
    Hs = [H, sp.Matrix([[H[0, 0], -H[0, 1]], [-H[1, 0], H[1, 1]]]), sp.Matrix([[H[1, 1], H[0, 1]], [H[1, 0], H[0, 0]]]),
          sp.Matrix([[sp.diff(f, x).subs({x: p[0], y: p[1]}), H[0, 1]], [H[1, 0], sp.diff(f, y).subs({x: p[0], y: p[1]})]]), 2 * H]
    tx = [f"${mat(M.applyfunc(sp.nsimplify))}$" for M in Hs]
    stem = f"What is the Hessian of $f(x, y) = {L(f)}$ at $({p[0]}, {p[1]})$?"
    m = meta(W, "hessian", "Hessian matrix", "m2w11-hessian-mcq", diff, trap="the first-derivative diagonal distractor" if diff != "easy" else None,
             hint="[[f_xx, f_xy], [f_yx, f_yy]] evaluated at the point.", expl=f"$H = {tx[0][1:-1]}$.")
    return mcq(m, stem, tx[0], pick(tx[0], tx[1:]), rng)


def mixed_expr(rng):
    f = smooth_f(rng)
    d = sp.diff(f, x, y)
    wrong = [sp.diff(f, x, x), sp.diff(f, y, y), sp.expand(sp.diff(f, x) * sp.diff(f, y)), sp.expand(2 * d), sp.expand(-d)]
    stem = f"For $f(x, y) = {L(f)}$, which is $f_{{xy}}$?"
    m = meta(W, "higher-order-partials", "second-order partial derivatives", "m2w11-mixed-expr", "easy",
             hint="Differentiate with respect to x, then y.", expl=f"$f_{{xy}} = {L(d)}$.")
    good = f"${L(d)}$"
    return mcq(m, stem, good, pick(good, [f"${L(w)}$" for w in wrong]), rng)


def d_sign(rng):
    D = rng.choice([-5, -3, -2, 4, 6, 0])
    fxx = rng.choice([-3, -1, 2, 5])
    cls = "Saddle point" if D < 0 else ("The second derivative test is inconclusive" if D == 0 else ("Local minimum" if fxx > 0 else "Local maximum"))
    stem = f"At a critical point $(a, b)$ of a smooth $f$, $f_{{xx}}(a, b) = {fxx}$ and $f_{{xx}}f_{{yy}} - f_{{xy}}^2 = {D}$ there. What is $(a, b)$?"
    m = meta(W, "second-derivative-test", "second derivative test", "m2w11-d-sign", "easy", methods=["hessian-det-test"],
             trap="ignoring D and looking only at f_xx" if D <= 0 else None,
             hint="Look at D first; the sign of f_xx matters only when D > 0.", expl=f"$D = {D}$" + (f" > 0 and $f_{{xx}} = {fxx}$" if D > 0 else "") + f": {cls.lower()}.")
    return mcq_fixed(m, stem, CLASS, cls)


def classify3(rng):
    while True:
        A = sp.Matrix(3, 3, lambda i, j: 0)
        for i in range(3):
            A[i, i] = rng.choice([1, 2, 3, -1, -2])
        i, j = rng.sample(range(3), 2)
        A[i, j] = A[j, i] = rng.choice([0, 1, -1])
        f = sum(A[i, j] * v * w for i, v in enumerate((x, y, z)) for j, w in enumerate((x, y, z)) if j >= i) + 0
        f = sp.expand(sum(A[i, i] * v ** 2 for i, v in enumerate((x, y, z))) + 2 * A[i, j] * (x, y, z)[i] * (x, y, z)[j])
        cls, H, evs = classify(f, (0, 0, 0), (x, y, z))
        if cls != CLASS[3]:
            break
    stem = f"$(0, 0, 0)$ is a critical point of $f(x, y, z) = {L(f)}$. Classify it using the Hessian."
    m = meta(W, "second-derivative-test", "extrema of f(x, y, z)", "m2w11-classify3", "hard",
             hint="All Hessian eigenvalues > 0: min; all < 0: max; mixed signs: saddle.",
             expl=f"$H = {mat(H)}$ with eigenvalues ${', '.join(L(e) for e in sorted(H.eigenvals(multiple=True), key=float))}$: {cls.lower()}.")
    return mcq_fixed(m, stem, CLASS, cls)


# ---------------------------------------------------------------- differentiability at the origin
DIFF_CANDS = [
    (x ** 2 * y ** 2 / (x ** 2 + y ** 2), "piece"),
    (x ** 2 * y / (x ** 2 + y ** 2), "piece"),
    (x * y / (x ** 2 + y ** 2), "piece"),
    (sp.sqrt(sp.Abs(x * y)), "plain"),
    (x ** 2 + 3 * y ** 2 + x * y, "plain"),
    (sp.Abs(x) + sp.Abs(y), "plain"),
    ((x ** 2 + y ** 2) * sp.sin(1 / sp.sqrt(x ** 2 + y ** 2)), "piece"),
    (x ** 3 / (x ** 2 + y ** 2), "piece"),
]


def differentiable_at_0(f):
    """(bool, reason). f(0, 0) is 0 for every candidate (defined by continuity / explicitly)."""
    parts = []
    for var in (x, y):
        other = y if var == x else x
        q = f.subs(other, 0).subs(var, h) / h
        lp, lm = sp.limit(q, h, 0, "+"), sp.limit(q, h, 0, "-")
        if lp != lm or not lp.is_finite:
            return False, f"$f_{L(var)}(0, 0)$ does not exist (one-sided difference quotients give ${L(lm)}$ and ${L(lp)}$)."
        parts.append(lp)
    fx, fy = parts
    R = sp.simplify((f - fx * x - fy * y).subs({x: r * sp.cos(th), y: r * sp.sin(th)}) / r)
    vals_small = [abs(float(R.subs({r: 1e-6, th: t_}))) for t_ in [i * 0.29 + 0.1 for i in range(22)]]
    ok = max(vals_small) < 1e-3
    why = f"$f_x(0,0) = {L(fx)}$, $f_y(0,0) = {L(fy)}$ and the remainder $\\frac{{f - f_x x - f_y y}}{{r}} = {L(R)}$ in polar form " + \
          ("tends to 0 as $r \\to 0$ for every $\\theta$, so $f$ is differentiable at the origin." if ok else "does not tend to 0 for every $\\theta$, so $f$ is not differentiable at the origin.")
    return ok, why


def diff_tex(f, kind):
    return f"$f(x, y) = {L(f)}$" + (" for $(x, y) \\ne (0, 0)$, $f(0, 0) = 0$" if kind == "piece" else "")


def differentiable_mcq(rng, diff, which):
    info = [(diff_tex(f, k), *differentiable_at_0(f)) for f, k in DIFF_CANDS]
    good = [i for i in info if i[1]][which]
    bad = rng.sample([i for i in info if not i[1]], 3)
    stem = "Which function is differentiable at $(0, 0)$?"
    m = meta(W, "differentiability", "differentiability at the origin", "m2w11-differentiable-mcq", diff,
             trap="partial derivatives existing (even continuity) is not enough",
             hint="Differentiable means f(h, k) = f(0) + f_x h + f_y k + o(r): test the remainder divided by r.",
             expl=f"{good[0]}: {good[2]}")
    return mcq(m, stem, good[0], [b[0] for b in bad], rng)


def differentiable_msq(rng, diff):
    chosen = rng.sample(DIFF_CANDS, 4)
    opts = [(diff_tex(f, k), differentiable_at_0(f)[0]) for f, k in chosen]
    if all(c for _, c in opts) or not any(c for _, c in opts):
        return differentiable_msq(rng, diff)
    stem = "Select all functions that are differentiable at $(0, 0)$."
    m = meta(W, "differentiability", "differentiability at the origin", "m2w11-differentiable-msq", diff,
             trap="zero partial derivatives (and continuity) without differentiability" if any("sqrt" in t or "x^{2} y}" in t for t, _ in opts) else None,
             hint="Check that the partials exist, then that the linear remainder is o(r).",
             expl=" ".join(f"{diff_tex(f, k)}: {differentiable_at_0(f)[1]}" for f, k in chosen))
    return msq(m, stem, opts, rng)


def classify_msq(rng, diff):
    f = cubic(rng)
    pts = crit(f)
    facts = []
    for q in pts:
        cls = classify(f, q)[0]
        facts.append((f"$({L(q[0])}, {L(q[1])})$ is a {cls.lower()}", True))
        other = rng.choice([c for c in CLASS[:3] if c != cls])
        facts.append((f"$({L(q[0])}, {L(q[1])})$ is a {other.lower()}", False))
    facts.append((f"$f$ has exactly {len(pts)} critical points", True))
    facts.append((f"$f$ has exactly {len(pts) + 1} critical points", False))
    opts = rng.sample(facts, 4)
    if all(c for _, c in opts) or not any(c for _, c in opts):
        return classify_msq(rng, diff)
    stem = f"Let $f(x, y) = {L(f)}$. Select all true statements."
    m = meta(W, "second-derivative-test", "classifying critical points", "m2w11-classify-msq", diff, methods=["hessian-det-test"],
             hint="List the critical points, then compute D at each.", expl="; ".join(f"$({L(q[0])}, {L(q[1])})$: {classify(f, q)[0].lower()}" for q in pts) + ".")
    return msq(m, stem, opts, rng)


def hessian_props(rng, diff):
    f = smooth_f(rng)
    p = (rng.choice([-1, 1, 2]), rng.choice([-1, 1]))
    H = hess(f).subs({x: p[0], y: p[1]})
    D = H.det()
    facts = [
        ("The Hessian at the point is symmetric", H == H.T),
        (f"$\\det H = {L(sp.nsimplify(D))}$", True),
        (f"$\\det H = {L(sp.nsimplify(D + 1))}$", False),
        (f"$f_{{xx}}({p[0]}, {p[1]}) > 0$", bool(H[0, 0] > 0)),
        (f"$f_{{xy}}({p[0]}, {p[1]}) = f_{{yx}}({p[0]}, {p[1]})$", True),
        (f"$\\operatorname{{tr}} H = {L(sp.nsimplify(H.trace()))}$", True),
    ]
    opts = rng.sample(facts, 4)
    if all(c for _, c in opts):
        return hessian_props(rng, diff)
    stem = f"Let $f(x, y) = {L(f)}$ and let $H$ be its Hessian at $({p[0]}, {p[1]})$. Select all true statements."
    m = meta(W, "hessian", "Hessian matrix", "m2w11-hessian-props", diff,
             hint="Compute the three second partials at the point.", expl=f"$H = {mat(H.applyfunc(sp.nsimplify))}$ (symmetric by Clairaut), $\\det H = {L(sp.nsimplify(D))}$.")
    return msq(m, stem, opts, rng)


THEORY = [
    ("If $f$ is differentiable at a point, it is continuous there.", True, "The linear approximation forces $f \\to f(a, b)$."),
    ("If both partial derivatives exist at a point, $f$ is differentiable there.", False, "$xy/(x^2+y^2)$ at the origin."),
    ("If $D > 0$ and $f_{xx} < 0$ at a critical point, it is a local maximum.", True, "Second derivative test."),
    ("If $D = 0$ at a critical point, the point is a saddle.", False, "The test is inconclusive: $x^4 + y^4$ has a minimum with $D = 0$."),
    ("For $f$ with continuous second partials, $f_{xy} = f_{yx}$.", True, "Clairaut's theorem."),
    ("The Hessian of a smooth function is always symmetric.", True, "Clairaut's theorem."),
    ("A local maximum of a differentiable $f$ must be a critical point.", True, "Otherwise $f$ increases along $\\nabla f$."),
    ("If all Hessian eigenvalues at a critical point of $f(x, y, z)$ are positive, it is a local maximum.", False, "It is a local minimum."),
    ("If $f_x$ and $f_y$ exist and are continuous near a point, $f$ is differentiable there.", True, "Standard sufficient condition."),
    ("At a saddle point the Hessian determinant is positive.", False, "For $f(x, y)$ a saddle has $D < 0$."),
]
_USED: list = []


def theory_pq(rng, diff):
    want = rng.choice([(True, False), (False, True), (True, True), (False, False)])
    p = rng.choice([s for s in THEORY if s[1] == want[0] and s not in _USED])
    q = rng.choice([s for s in THEORY if s[1] == want[1] and s is not p and s not in _USED])
    _USED.extend([p, q])
    tp = pq_topics(W, THEORY, p, q)
    stem = f"- P: {p[0]}\n- Q: {q[0]}\n\nWhich option is correct?"
    m = meta(W, tp, "theory: Hessian, extrema, differentiability", "m2w11-theory-pq", diff, conf="inferred", source="independent_solve_match",
             hint="Recall the counterexamples at the origin and the D test.", expl=f"P is {'true' if p[1] else 'false'}: {p[2]} Q is {'true' if q[1] else 'false'}: {q[2]}")
    return mcq_fixed(m, stem, PQ_OPTIONS, truth_label(p[1], q[1]))


def comp_group(rng):
    p = 3  # cubic() uses p in {1, 2}; keep the comprehension function distinct
    f = x ** 3 + y ** 3 - 3 * p * x * y
    pts = crit(f)
    q = next(t for t in pts if t != (0, 0))
    c1c, H1, D1 = classify(f, q)
    c0, H0, D0 = classify(f, (0, 0))
    shared = f"Let $f(x, y) = {L(f)}$. Its critical points are $(0, 0)$ and $({L(q[0])}, {L(q[1])})$."
    pm = meta(W, "second-derivative-test", "classifying critical points", "m2w11-comp-cubic", "medium", methods=["hessian-det-test"],
              hint="H = [[6x, -3p], [-3p, 6y]].", expl=f"$f_{{xx}} = 6x$, $f_{{yy}} = 6y$, $f_{{xy}} = {-3 * p}$.")
    a = nat(meta(W, "hessian", "Hessian determinant", "m2w11-comp-cubic-a", "medium", hint="D = f_xx f_yy - f_xy^2.", expl=f"At $({L(q[0])}, {L(q[1])})$: $H = {mat(H1)}$, $D = {L(D1)}$."),
            f"Find the Hessian determinant $D$ at $({L(q[0])}, {L(q[1])})$.", D1)
    b = mcq_fixed(meta(W, "second-derivative-test", "second derivative test", "m2w11-comp-cubic-b", "easy", hint="Use D and f_xx.", expl=f"$D = {L(D1)} > 0$ and $f_{{xx}} = {L(H1[0, 0])} > 0$: {c1c.lower()}."),
                  f"Classify $({L(q[0])}, {L(q[1])})$.", CLASS, c1c)
    c = mcq_fixed(meta(W, "second-derivative-test", "second derivative test", "m2w11-comp-cubic-c", "hard", trap="f_xx = 0 at the origin, but D decides",
                       hint="Compute D at the origin.", expl=f"$D(0, 0) = {L(D0)} < 0$: {c0.lower()}."),
                  "Classify $(0, 0)$.", CLASS, c0)
    return comprehension(pm, shared, [a, b, c])


def generate(rng: random.Random) -> list[dict]:
    _USED.clear()
    items = [
        second_partial(rng, "easy", "xx"), second_partial(rng, "medium", "xy"), clairaut(rng),
        hessian_det(rng, "easy"), hessian_det(rng, "hard"),
        extreme_value(rng, "medium"), extreme_value(rng, "easy"),
        count_type(rng, "Saddle point"), count_type(rng, "Local minimum"), hessian_3_entry(rng), lagrange(rng),
        classify_mcq(rng, "easy"), classify_mcq(rng, "medium", "Saddle point"), classify_mcq(rng, "hard", "inconclusive"),
        hessian_mcq(rng, "easy"), mixed_expr(rng), d_sign(rng), classify3(rng),
        differentiable_mcq(rng, "hard", 0), differentiable_mcq(rng, "medium", 1),
        theory_pq(rng, "medium"), theory_pq(rng, "easy"),
        classify_msq(rng, "medium"), classify_msq(rng, "hard"),
        hessian_props(rng, "easy"), hessian_props(rng, "medium"),
        differentiable_msq(rng, "hard"), differentiable_msq(rng, "medium"), classify_mcq(rng, "easy", "Local minimum"),
    ]
    items += comp_group(rng)
    return items
