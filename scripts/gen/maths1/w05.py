"""Maths 1 Week 5: Functions: horizontal/vertical line tests, exponential, composite and inverse functions (official title).
Patterns: inverse of a function at a point, composition, domain, one-one (HLT) checks, exponential equations and shifts,
even/odd. Answers come from sympy."""
from __future__ import annotations

import random

import sympy as sp

from scripts.gen.lib import comprehension, mcq, mcq_fixed, msq, nat
from scripts.gen.maths1._util import KNOW, Week, meta, near

W = 5
wk = Week(W)
x, y = sp.symbols("x y")


def inverse_at(rng, diff):
    kind = rng.choice(["linear", "rational", "exp"])
    if kind == "linear":
        a, b = rng.choice([2, 3, 4, 5, -2, -3]), rng.randint(-9, 9)
        f = a * x + b
        t = rng.randint(-5, 5)
        v = a * t + b
    elif kind == "rational":
        a, b, c, d = rng.randint(1, 5), rng.randint(-5, 5), 1, rng.randint(1, 5)
        f = (a * x + b) / (c * x + d)
        t = rng.randint(0, 5)
        v = f.subs(x, t)
    else:
        a = rng.choice([1, 2, 3])
        b = rng.randint(-3, 3)
        f = sp.exp(a * x + b)
        t = sp.Rational(rng.randint(-2, 4), 1)
        v = sp.exp(a * t + b)
    m_ = meta(W, "composite-inverse", "inverse function", "m1-inverse", diff, trap="$f^{-1}(v)$ is the input that gives output v, not $1/f(v)$",
              hint="Solve $f(x) = v$ for $x$.", expl=f"$f({t}) = {sp.latex(v)}$, so $f^{{-1}}({sp.latex(v)}) = {t}$.")
    return nat(m_, f"The one-to-one function $f(x) = {sp.latex(f)}$ sends some input to the output ${sp.latex(v)}$. Which input is it, i.e. what is $f^{{-1}}\\left({sp.latex(v)}\\right)$?", int(t))


def composite(rng, diff):
    fs = [(x ** 2 + 1, "x^2 + 1"), (2 * x - 3, "2x - 3"), (sp.sqrt(x), "\\sqrt{x}"), (3 * x + 1, "3x + 1"), (x ** 2 - x, "x^2 - x"), (sp.Abs(x - 4), "|x - 4|")]
    (f, ft), (g, gt) = rng.sample(fs, 2)
    order = rng.choice(["fg", "gf"])
    for _ in range(50):
        a = rng.randint(0, 6)
        inner = (g if order == "fg" else f).subs(x, a)
        outer = (f if order == "fg" else g).subs(x, inner)
        if outer.is_real and sp.nsimplify(outer).is_rational:
            break
    what = "(f \\circ g)" if order == "fg" else "(g \\circ f)"
    m_ = meta(W, "composite-inverse", "composite functions", "m1-composite", diff, trap="$(f \\circ g)(a) = f(g(a))$: apply g first",
              hint="Work from the inside out.", expl=f"Inner value {inner}, then {outer}.")
    return nat(m_, f"Take $f(x) = {ft}$ and $g(x) = {gt}$. Feed the number {a} through the composite ${what}$: what comes out?", float(outer))


def domain_q(rng, diff):
    kind = wk.draw(rng, ["sqrt", "log", "rational", "sqrt-quad"])
    a = rng.randint(1, 6)
    if kind == "sqrt":
        f, good, wrong = f"\\sqrt{{x - {a}}}", f"$[{a}, \\infty)$", [f"$({a}, \\infty)$", f"$(-\\infty, {a}]$", "$\\mathbb{R}$"]
    elif kind == "log":
        f, good, wrong = f"\\ln(x + {a})", f"$(-{a}, \\infty)$", [f"$[-{a}, \\infty)$", f"$({a}, \\infty)$", "$(0, \\infty)$"]
    elif kind == "rational":
        f, good, wrong = f"\\frac{{x + 1}}{{x^2 - {a * a}}}", f"$\\mathbb{{R}} \\setminus \\{{-{a}, {a}\\}}$", [f"$\\mathbb{{R}} \\setminus \\{{{a}\\}}$", "$\\mathbb{R}$", f"$\\mathbb{{R}} \\setminus \\{{-1\\}}$"]
    else:
        f, good, wrong = f"\\sqrt{{{a * a} - x^2}}", f"$[-{a}, {a}]$", [f"$(-{a}, {a})$", f"$[0, {a}]$", f"$(-\\infty, -{a}] \\cup [{a}, \\infty)$"]
    m_ = meta(W, "function-tests", "domain of a function", "m1-domain", diff, trap="square roots need ≥ 0 (endpoint included); logs need > 0 (endpoint excluded)",
              hint="Find where the expression is defined.", expl=f"Domain {good}.")
    return mcq(m_, f"What is the largest possible domain of $f(x) = {f}$?", good, wrong, rng)


ONE_ONE = [("$f(x) = 3x - 7$", True), ("$f(x) = x^2$", False), ("$f(x) = e^x$", True), ("$f(x) = x^3 + 1$", True), ("$f(x) = |x|$", False),
           ("$f(x) = \\sin x$", False), ("$f(x) = x^2 + 2x$", False), ("$f(x) = \\ln x$ on $(0, \\infty)$", True), ("$f(x) = e^{x^2}$", False), ("$f(x) = 2^{-x}$", True)]


def hlt(rng, diff):
    opts = rng.sample(ONE_ONE, 5)
    while not (any(o[1] for o in opts) and any(not o[1] for o in opts)):
        opts = rng.sample(ONE_ONE, 5)
    m_ = meta(W, "function-tests", "horizontal line test", "m1-hlt", diff, trap="even functions like x² and |x| fail the horizontal line test on ℝ",
              hint="One-one: no horizontal line meets the graph twice.", expl="One-one: " + ", ".join(t for t, r in opts if r) + ".")
    return msq(m_, "Select all functions that are one-one on their stated domain (on $\\mathbb{R}$ unless stated).", opts, rng)


def exp_shift(rng, diff):
    h, k = rng.choice([-3, -2, 2, 3]), rng.choice([-4, -1, 1, 4])
    f = f"e^{{x {'-' if h > 0 else '+'} {abs(h)}}} {'+' if k > 0 else '-'} {abs(k)}"
    good = f"Shift {abs(h)} units {'right' if h > 0 else 'left'} and {abs(k)} units {'up' if k > 0 else 'down'}"
    wrong = [f"Shift {abs(h)} units {'left' if h > 0 else 'right'} and {abs(k)} units {'up' if k > 0 else 'down'}",
             f"Shift {abs(h)} units {'right' if h > 0 else 'left'} and {abs(k)} units {'down' if k > 0 else 'up'}",
             f"Shift {abs(k)} units {'right' if k > 0 else 'left'} and {abs(h)} units {'up' if h > 0 else 'down'}"]
    m_ = meta(W, "exponential-functions", "transformations of $e^x$", "m1-exp-shift", diff, trap="$e^{x - h}$ moves the graph RIGHT by h",
              hint="Inside the exponent moves horizontally; outside moves vertically.", expl=good + ".")
    return mcq(m_, f"The graph of $y = {f}$ is obtained from $y = e^x$ by:", good, wrong, rng)


def exp_eq(rng, diff):
    a, b = rng.choice([(2, 4), (2, 8), (3, 9), (3, 27), (5, 25), (2, 16)])
    import math
    p = round(math.log(b, a))
    c1, d1, c2, d2 = rng.randint(1, 3), rng.randint(-3, 3), rng.randint(1, 3), rng.randint(-3, 3)
    # a^(c1 x + d1) = b^(c2 x + d2) = a^(p(c2 x + d2))  ->  c1 x + d1 = p c2 x + p d2
    X = sp.symbols("x")
    sol = sp.solve(sp.Eq(c1 * X + d1, p * (c2 * X + d2)), X)
    if not sol:
        return exp_eq(rng, diff)
    v = sol[0]
    m_ = meta(W, "exponential-functions", "exponential equations", "m1-exp-solve", diff, trap=f"write {b} as {a}^{p} before equating exponents",
              hint="Use a common base and equate the exponents.", expl=f"{c1}x + {d1} = {p}({c2}x + {d2}) ⇒ x = {v}.")
    return nat(m_, f"Solve ${a}^{{{sp.latex(c1 * X + d1)}}} = {b}^{{{sp.latex(c2 * X + d2)}}}$ for $x$. (Correct to 2 decimal places if needed.)",
               round(float(v), 2), tolerance=0.01 if not float(v).is_integer() else 0)


EVEN_ODD = [("$e^x + e^{-x}$", "Even"), ("$e^x - e^{-x}$", "Odd"), ("$x^3 - x$", "Odd"), ("$x^4 + x^2 + 1$", "Even"), ("$x^2 + x$", "Neither"), ("$e^x$", "Neither"),
            ("$|x| + x^2$", "Even"), ("$x|x|$", "Odd")]


def even_odd(rng, diff):
    f, ans = wk.draw(rng, EVEN_ODD)
    m_ = meta(W, "function-tests", "even and odd functions", "m1-even-odd", diff, hint="Compare f(−x) with f(x) and −f(x).", expl=f"{ans}.")
    return mcq_fixed(m_, f"The function $f(x) = {f[1:-1]}$ is:", ["Even", "Odd", "Neither", "Both"], ans)


THEORY = [
    ("A curve is the graph of a function exactly when every vertical line meets it at most once.", True, "Vertical line test."),
    ("A function has an inverse on its domain exactly when it is one-one (onto its range).", True, "Horizontal line test."),
    ("$(f \\circ g)(x) = (g \\circ f)(x)$ for all functions.", False, "E.g. $f = x + 1$, $g = 2x$."),
    ("The range of $e^x$ is all real numbers.", False, "It is $(0, \\infty)$."),
    ("The graph of $f^{-1}$ is the reflection of the graph of $f$ in the line $y = x$.", True, "Swap x and y."),
    ("$e^{a + b} = e^a + e^b$.", False, "$e^{a+b} = e^a e^b$."),
]


def comp_group(rng):
    a, b = rng.choice([2, 3, 4]), rng.randint(-5, 5)
    f = a * x + b
    g = x ** 2
    t = rng.randint(1, 4)
    pm = meta(W, "composite-inverse", "two functions, three questions", "m1-comp-fg", "medium", hint="Write each composite explicitly.", expl="Computed with sympy.")
    shared = f"Two machines: $f$ turns a number $x$ into ${sp.latex(f)}$, and $g$ squares its input."
    c1 = nat(meta(W, "composite-inverse", "composite functions", "m1-comp-fg-a", "easy", hint="f(g(t)).", expl=f"f({t * t}) = {f.subs(x, t * t)}."),
             f"Find $(f \\circ g)({t})$.", int(f.subs(x, t * t)))
    c2 = nat(meta(W, "composite-inverse", "composite functions", "m1-comp-fg-b", "easy", trap="order matters", hint="g(f(t)).", expl=f"g({f.subs(x, t)}) = {g.subs(x, f.subs(x, t))}."),
             f"Find $(g \\circ f)({t})$.", int(g.subs(x, f.subs(x, t))))
    v = f.subs(x, t + 1)
    c3 = nat(meta(W, "composite-inverse", "inverse function", "m1-comp-fg-c", "medium", hint="Solve f(x) = value.", expl=f"f({t + 1}) = {v}."),
             f"Find $f^{{-1}}({v})$.", t + 1)
    return comprehension(pm, shared, [c1, c2, c3])


def generate(rng: random.Random) -> list[dict]:
    wk.used.clear()
    items = [inverse_at(rng, "medium"), inverse_at(rng, "hard"), composite(rng, "easy"), composite(rng, "medium"), domain_q(rng, "easy"), domain_q(rng, "medium"),
             hlt(rng, "medium"), exp_shift(rng, "easy"), exp_eq(rng, "medium"), exp_eq(rng, "hard"), even_odd(rng, "medium"),
             wk.theory_pq(rng, "easy", THEORY, "function-tests", "facts about functions", "m1-theory-pq")]
    return items + comp_group(rng)
