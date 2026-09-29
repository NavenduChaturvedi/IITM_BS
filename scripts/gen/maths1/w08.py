"""Maths 1 Week 8: Derivatives, tangents, critical points (official title).
Patterns: derivative value at a point (product/quotient/chain), first principles, tangent line, linear approximation,
L'Hopital limits, critical points and local extrema, differentiability of |x - a|. Answers come from sympy."""
from __future__ import annotations

import random

import sympy as sp

from scripts.gen.lib import comprehension, mcq, mcq_fixed, msq, nat
from scripts.gen.maths1._util import KNOW, Week, meta, near

W = 8
wk = Week(W)
x, h = sp.symbols("x h")


def deriv_at(rng, diff):
    kind = wk.draw(rng, ["product", "quotient", "chain", "exp-log"])
    if kind == "product":
        f = (x ** 2 + rng.randint(1, 5)) * (rng.randint(1, 4) * x - rng.randint(1, 5))
    elif kind == "quotient":
        f = (rng.randint(1, 4) * x + rng.randint(1, 5)) / (x ** 2 + rng.randint(1, 4))
    elif kind == "chain":
        f = (rng.randint(1, 3) * x ** 2 + rng.randint(1, 4)) ** rng.choice([3, 4])
    else:
        f = x ** 2 * sp.log(x) if rng.random() < 0.5 else x * sp.exp(rng.choice([1, 2]) * x)
    a = rng.choice([1, 2]) if kind == "exp-log" else rng.choice([-1, 1, 2])
    val = sp.diff(f, x).subs(x, a)
    rule = {"product": "product rule", "quotient": "quotient rule", "chain": "chain rule", "exp-log": "product rule with exp/log"}[kind]
    m_ = meta(W, "derivatives", "computing derivatives", "m1-derivative-at", diff, trap={"quotient": "(u'v − uv')/v², numerator order matters", "chain": "multiply by the inner derivative"}.get(kind),
              hint=f"Use the {rule}.", expl=f"$f'(x) = {sp.latex(sp.simplify(sp.diff(f, x)), ln_notation=True)}$; $f'({a}) = {sp.latex(val)}$ ≈ {float(val):.4f}.")
    return nat(m_, f"How fast is $f(x) = {sp.latex(f, ln_notation=True)}$ changing at $x = {a}$? Give $f'({a})$ (correct to 2 decimal places).", round(float(val), 2), tolerance=0.01)


def first_principles(rng, diff):
    k = rng.choice([2, 3, 4])
    a = rng.choice([1, 2, 3])
    expr = ((a + h) ** k - a ** k) / h
    val = sp.limit(expr, h, 0)
    m_ = meta(W, "derivatives", "derivative from first principles", "m1-first-principles", diff, hint="Recognise the difference quotient of $x^k$ at $a$.",
              expl=f"It is the derivative of $x^{k}$ at {a}: {k}·{a}^{k - 1} = {val}.")
    return nat(m_, f"Evaluate $\\lim_{{h \\to 0}} \\dfrac{{({a} + h)^{{{k}}} - {a ** k}}}{{h}}$.", int(val))


def tangent_line(rng, diff):
    f = rng.randint(1, 3) * x ** 2 + rng.randint(-4, 4) * x + rng.randint(-5, 5)
    if rng.random() < 0.4:
        f = x ** 3 + rng.randint(-3, 3) * x
    a = rng.randint(-2, 2)
    m = sp.diff(f, x).subs(x, a)
    yv = f.subs(x, a)
    c = yv - m * a
    ask = rng.choice(["slope", "yint"])
    val = m if ask == "slope" else c
    m_ = meta(W, "tangents-approx", "tangent line", "m1-tangent-line", diff, trap="the tangent passes through (a, f(a)) with slope f'(a)",
              hint="$y - f(a) = f'(a)(x - a)$.", expl=f"Tangent: y = {m}x + ({c}).")
    what = "the slope of the tangent" if ask == "slope" else "the y-intercept of the tangent line"
    return nat(m_, f"The curve $y = {sp.latex(f)}$ has a tangent at the point where $x = {a}$. Find {what}.", int(val))


def linear_approx(rng, diff):
    kind = rng.choice(["sqrt", "cbrt", "exp"])
    if kind == "sqrt":
        a = rng.choice([16, 25, 36, 49, 64, 81, 100])
        d = rng.choice([-1, 1, 2, -2])
        f, pt, q = sp.sqrt(x), a, f"\\sqrt{{{a + d}}}"
    elif kind == "cbrt":
        a = rng.choice([8, 27, 64])
        d = rng.choice([1, -1, 2])
        f, pt, q = x ** sp.Rational(1, 3), a, f"\\sqrt[3]{{{a + d}}}"
    else:
        a, d = 0, rng.choice([sp.Rational(1, 10), sp.Rational(1, 20), -sp.Rational(1, 10)])
        f, pt, q = sp.exp(x), 0, f"e^{{{sp.latex(d)}}}"
    L = f.subs(x, pt) + sp.diff(f, x).subs(x, pt) * d
    m_ = meta(W, "tangents-approx", "linear approximation", "m1-linear-approx", diff, trap="use the tangent at the nearby easy point, not the exact value",
              hint="$f(a + \\Delta) \\approx f(a) + f'(a)\\Delta$.", expl=f"≈ ${sp.latex(L)}$ = {float(L):.4f}.")
    return nat(m_, f"Use the linear (tangent-line) approximation at a convenient nearby point to estimate ${q}$. (Correct to 3 decimal places.)", round(float(L), 3), tolerance=0.002)


def lhopital(rng, diff):
    kind = rng.choice(["cos", "exp", "poly"])
    if kind == "cos":
        k = rng.choice([2, 3, 4])
        expr, pt = (1 - sp.cos(k * x)) / x ** 2, 0
    elif kind == "exp":
        k = rng.choice([1, 2, 3])
        expr, pt = (sp.exp(k * x) - 1 - k * x) / x ** 2, 0
    else:
        a = rng.choice([1, 2])
        p = rng.choice([3, 4, 5])
        expr, pt = (x ** p - a ** p) / (x ** 2 - a ** 2), a
    val = sp.limit(expr, x, pt)
    m_ = meta(W, "derivatives", "L'Hopital's rule", "m1-lhopital", diff, trap="differentiate numerator and denominator separately (not the quotient rule)",
              hint="0/0 form: apply L'Hopital, possibly twice.", expl=f"Limit = ${sp.latex(val)}$ = {float(val):.4f}.")
    return nat(m_, f"Using L'Hopital's rule, evaluate $\\lim_{{x \\to {pt}}} {sp.latex(expr)}$. (Correct to 2 decimal places.)", round(float(val), 2), tolerance=0.01)


def critical(rng, diff):
    r1, r2 = sorted(rng.sample(range(-3, 4), 2))
    lead = rng.choice([1, -1])
    fp = lead * 3 * (x - r1) * (x - r2)
    f = sp.integrate(fp, x) + rng.randint(-5, 5)
    ask = rng.choice(["maxval", "minx", "count"])
    fpp = sp.diff(f, x, 2)
    maxx = [r for r in (r1, r2) if fpp.subs(x, r) < 0][0]
    minx = [r for r in (r1, r2) if fpp.subs(x, r) > 0][0]
    if ask == "maxval":
        val, q = f.subs(x, maxx), "Find the local maximum value of $f$."
    elif ask == "minx":
        val, q = minx, "At which $x$ does $f$ have a local minimum?"
    else:
        val, q = 2, "How many critical points does $f$ have?"
    m_ = meta(W, "critical-points", "local extrema", "m1-critical", diff, trap="f'' < 0 at a critical point gives a maximum, f'' > 0 a minimum",
              hint="Solve f'(x) = 0, then use the second derivative test.", expl=f"Critical points {r1}, {r2}; max at {maxx}, min at {minx}.")
    return nat(m_, f"Let $f(x) = {sp.latex(sp.expand(f))}$. {q}", float(val))


def differentiability(rng, diff):
    pts = sorted(rng.sample(range(-3, 4), 2))
    f = f"|x - {pts[0]}| + |x - {pts[1]}|".replace("- -", "+ ")
    cands = sorted(set(pts + [rng.choice([p for p in range(-4, 5) if p not in pts]), 0]))[:4]
    if len(cands) < 4:
        cands = sorted(set(cands + [5]))
    m_ = meta(W, "derivatives", "differentiability", "m1-differentiability", diff, trap="|x − a| is continuous at a but has a corner there",
              hint="Each $|x - a|$ has a corner at $x = a$.", expl=f"Corners at {pts}.")
    return msq(m_, f"A taxi company's total detour cost is modelled by $C(x) = {f}$, where $x$ is where a depot is placed on a straight road. "
                   "The graph is made of straight pieces, and at a kink the derivative does not exist. At which listed depot positions is $C$ not differentiable?",
               [(f"position {c}", c in pts) for c in cands], rng, keep_order=True)


THEORY = [
    ("If $f$ is differentiable at $a$, then $f$ is continuous at $a$.", True, "Differentiability implies continuity."),
    ("If $f$ is continuous at $a$, then $f$ is differentiable at $a$.", False, "$|x|$ at 0."),
    ("At a local maximum of a differentiable function, $f'(a) = 0$.", True, "Fermat's theorem."),
    ("If $f'(a) = 0$, then $f$ has a local maximum or minimum at $a$.", False, "$x^3$ at 0."),
    ("$\\frac{d}{dx} e^{2x} = e^{2x}$.", False, "It is $2e^{2x}$."),
    ("$x^2 \\sin(1/x)$ (with value 0 at 0) is differentiable at 0.", True, "The difference quotient is $h \\sin(1/h) \\to 0$."),
]


def comp_group(rng):
    a, b = rng.choice([1, 2]), rng.randint(-6, -1)
    f = x ** 3 + b * x
    p = rng.choice([1, 2])
    slope = sp.diff(f, x).subs(x, p)
    cp = sp.sqrt(sp.Rational(-b, 3))
    pm = meta(W, "derivatives", "one cubic, three questions", "m1-comp-cubic", "medium", hint="Differentiate once and twice.", expl=f"$f'(x) = {sp.latex(sp.diff(f, x))}$.")
    shared = f"Consider the cubic curve $y = f(x) = {sp.latex(f)}$."
    c1 = nat(meta(W, "derivatives", "computing derivatives", "m1-comp-cubic-a", "easy", hint="Power rule.", expl=f"f'({p}) = {slope}."), f"Find $f'({p})$.", int(slope))
    c2 = nat(meta(W, "critical-points", "critical points", "m1-comp-cubic-b", "medium", hint="Solve f'(x) = 0.", expl=f"$x = \\pm{sp.latex(cp)}$ ≈ ±{float(cp):.3f}."),
             "Find the positive critical point of $f$. (Correct to 2 decimal places.)", round(float(cp), 2), tolerance=0.01)
    c3 = mcq_fixed(meta(W, "critical-points", "second derivative test", "m1-comp-cubic-c", "medium", trap="f''(x) = 6x > 0 there", hint="Sign of f''.",
                        expl="f'' = 6x > 0 at the positive critical point: local minimum."),
                   "At that positive critical point, $f$ has a", ["Local minimum", "Local maximum", "Point of inflection", "Discontinuity"], "Local minimum")
    return comprehension(pm, shared, [c1, c2, c3])


def generate(rng: random.Random) -> list[dict]:
    wk.used.clear()
    items = [deriv_at(rng, "easy"), deriv_at(rng, "medium"), deriv_at(rng, "hard"), first_principles(rng, "easy"), tangent_line(rng, "medium"), tangent_line(rng, "medium"),
             linear_approx(rng, "hard"), lhopital(rng, "medium"), critical(rng, "medium"), critical(rng, "hard"), differentiability(rng, "medium"),
             wk.theory_pq(rng, "medium", THEORY, "derivatives", "facts about derivatives", "m1-theory-pq")]
    return items + comp_group(rng)
