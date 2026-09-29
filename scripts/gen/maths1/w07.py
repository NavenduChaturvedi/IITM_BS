"""Maths 1 Week 7: Sequences and limits; limits and continuity (official title).
Patterns: limit of a rational sequence, limits by factoring, standard limits (sin, e^x, (1+ax)^(1/x)), one-sided limits,
constant that makes a piecewise function continuous, points of discontinuity, IVT. Answers come from sympy.limit."""
from __future__ import annotations

import random

import sympy as sp

from scripts.gen.lib import comprehension, mcq, mcq_fixed, msq, nat
from scripts.gen.maths1._util import KNOW, Week, meta, near

W = 7
wk = Week(W)
x, n = sp.symbols("x n")


def seq_limit(rng, diff):
    p = rng.choice([1, 2])
    a, b = rng.randint(1, 9), rng.randint(1, 9)
    num = a * n ** p + rng.randint(-9, 9) * n + rng.randint(-5, 5)
    den = b * n ** p + rng.randint(-9, 9)
    val = sp.limit(num / den, n, sp.oo)
    m_ = meta(W, "sequences-limits", "limit of a sequence", "m1-seq-limit", diff, trap="only the highest powers of n matter as n grows",
              hint="Divide numerator and denominator by the highest power of n.", expl=f"Leading coefficients {sp.Poly(num, n).LC()}/{b} = {val}.")
    return nat(m_, f"The sequence $a_n = {sp.latex(num / den)}$ is observed for larger and larger $n$. What value does it settle to? (Correct to 2 decimal places.)",
               round(float(val), 2), tolerance=0.01)


def limit_eval(rng, diff):
    kind = wk.draw(rng, ["factor", "sin", "exp", "root"])
    if kind == "factor":
        a = rng.choice([1, 2, 3, -1, -2])
        k = rng.choice([2, 3])
        expr = (x ** k - a ** k) / (x - a)
        pt = a
        tip = "cancel the common factor $(x - a)$"
    elif kind == "sin":
        p, q = rng.choice([2, 3, 4, 5, 7]), rng.choice([1, 2, 3, 5])
        expr, pt, tip = sp.sin(p * x) / (q * x), 0, "use $\\sin(u)/u \\to 1$"
    elif kind == "exp":
        p, q = rng.choice([2, 3, 4, 5]), rng.choice([1, 2, 4])
        expr, pt, tip = (sp.exp(p * x) - 1) / (q * x), 0, "use $(e^u - 1)/u \\to 1$"
    else:
        a = rng.choice([1, 4, 9])
        expr, pt, tip = (sp.sqrt(x) - sp.sqrt(a)) / (x - a), a, "multiply by the conjugate"
    val = sp.limit(expr, x, pt)
    m_ = meta(W, "function-limits", "evaluating limits", "m1-limit-eval", diff, trap="direct substitution gives 0/0: that is not the answer, simplify first",
              hint=tip[0].upper() + tip[1:] + ".", expl=f"The limit is ${sp.latex(val)}$ ≈ {float(val):.4f}.")
    return nat(m_, f"As $x$ approaches ${pt}$, what value does ${sp.latex(expr)}$ approach? (Correct to 2 decimal places.)", round(float(val), 2), tolerance=0.01)


def e_limit(rng, diff):
    a = rng.choice([1, 2, 3, -1, -2])
    b = rng.choice([1, 2])
    expr = (1 + a * x) ** (sp.Rational(b, 1) / x)
    val = sp.limit(expr, x, 0)
    m_ = meta(W, "function-limits", "the limit that defines e", "m1-e-limit", diff, trap="$(1 + ax)^{b/x} \\to e^{ab}$",
              hint="Write it as $\\left[(1 + ax)^{1/(ax)}\\right]^{ab}$.", expl=f"$e^{{{a * b}}}$ ≈ {float(val):.4f}.")
    return nat(m_, f"Evaluate $\\lim_{{x \\to 0}} \\left(1 {'+' if a > 0 else '-'} {abs(a) if abs(a) != 1 else ''}x\\right)^{{{b}/x}}$. (Correct to 2 decimal places.)",
               round(float(val), 2), tolerance=0.01 if abs(float(val)) < 10 else 0.05)


def piecewise_k(rng, diff):
    """f = k x^p + c1 for x < a, q x + c2 for x >= a: pick k integer."""
    for _ in range(300):
        a = rng.choice([1, 2, 3, -1])
        p = rng.choice([1, 2])
        c1, q, c2 = rng.randint(-5, 5), rng.randint(-4, 4), rng.randint(-6, 6)
        rhs = q * a + c2
        if (rhs - c1) % (a ** p) == 0 and (rhs - c1) != 0:
            k = (rhs - c1) // (a ** p)
            break
    K = sp.symbols("k")
    left = sp.latex(K * x ** p + c1)
    right = sp.latex(q * x + c2)
    m_ = meta(W, "continuity", "continuity of a piecewise function", "m1-piecewise-k", diff, trap="match the left limit, the right limit and the value at the joint",
              hint="Set the two pieces equal at the joint.", expl=f"k·{a}^{p} + {c1} = {rhs} ⇒ k = {k}.")
    return nat(m_, f"The function is ${left}$ for $x < {a}$ and ${right}$ for $x \\ge {a}$. Which $k$ makes it continuous everywhere?", k)


def discontinuities(rng, diff):
    roots = sorted(rng.sample(range(-4, 5), 3))
    cancel = rng.choice(roots)
    num = sp.expand((x - cancel) * (x - rng.choice([r for r in range(-5, 6) if r not in roots])))
    den = sp.expand((x - roots[0]) * (x - roots[1]) * (x - roots[2]))
    f = num / den
    removable = [cancel]
    infinite = [r for r in roots if r != cancel]
    m_ = meta(W, "continuity", "types of discontinuity", "m1-discontinuities", diff, trap="a factor that cancels leaves a hole (removable), not an asymptote",
              hint="Factor numerator and denominator; cancelled factors give holes.", expl=f"Hole at {cancel}; vertical asymptotes at {infinite}.")
    return msq(m_, f"$f(x) = \\dfrac{{{sp.latex(num)}}}{{{sp.latex(den)}}}$. At which points does $f$ have an infinite (non-removable) discontinuity?",
               [(f"$x = {r}$", r in infinite) for r in roots] + [("$x = 0$" if 0 not in roots else "$x = 5$", False)], rng)


def one_sided(rng, diff):
    kind = rng.choice(["abs", "floor"])
    a = rng.randint(-3, 3)
    if kind == "abs":
        side = rng.choice(["+", "-"])
        val = 1 if side == "+" else -1
        d = sp.latex(x - a)
        q = f"Approach ${a}$ from the {'right' if side == '+' else 'left'}: what value does $\\dfrac{{|{d}|}}{{{d}}}$ tend to?"
        why = f"For x on the {'right' if side == '+' else 'left'}, |x − a| = {'x − a' if side == '+' else '−(x − a)'}."
    else:
        side = rng.choice(["+", "-"])
        val = a if side == "+" else a - 1
        q = f"Evaluate $\\lim_{{x \\to {a}^{side}}} \\lfloor x \\rfloor$ (greatest integer function)."
        why = f"Just to the {'right' if side == '+' else 'left'} of {a}, ⌊x⌋ = {val}."
    m_ = meta(W, "function-limits", "one-sided limits", "m1-one-sided", diff, trap="left and right limits differ at a jump", hint="Look at values just to one side.", expl=why)
    return nat(m_, q, val)


def ivt(rng, diff):
    while True:
        cs = [rng.randint(-4, 4) for _ in range(4)]
        cs[0] = rng.choice([1, -1])
        f = sp.Poly(cs, x).as_expr()
        ints = [(k, k + 1) for k in range(-3, 3)]
        good = [(u, v) for u, v in ints if f.subs(x, u) * f.subs(x, v) < 0]
        if 1 <= len(good) <= 2:
            break
    m_ = meta(W, "continuity", "intermediate value theorem", "m1-ivt", diff, trap="a sign change guarantees a root; no sign change does not rule one out, but IVT cannot promise it",
              hint="Check the sign of f at both ends.", expl="Sign changes on " + ", ".join(f"[{u}, {v}]" for u, v in good) + ".")
    return msq(m_, f"For $f(x) = {sp.latex(f)}$, on which intervals does the Intermediate Value Theorem guarantee a root (because $f$ changes sign)?",
               [(f"$[{u}, {v}]$", (u, v) in good) for u, v in ints], rng, keep_order=True)


THEORY = [
    ("If $\\lim_{x \\to a} f(x)$ exists, then $f$ is continuous at $a$.", False, "The value f(a) must also equal the limit."),
    ("Every polynomial is continuous on $\\mathbb{R}$.", True, "Sums and products of continuous functions."),
    ("$\\lfloor x \\rfloor$ is continuous at every integer.", False, "It jumps at each integer."),
    ("A function continuous on $[a, b]$ attains every value between $f(a)$ and $f(b)$.", True, "IVT."),
    ("$\\lim_{x \\to 0} \\frac{\\sin x}{x} = 0$.", False, "It is 1."),
    ("If $f$ and $g$ are continuous at $a$, so is $f + g$.", True, "Limit laws."),
]


def comp_group(rng):
    a = rng.choice([1, 2, 3])
    c = rng.randint(1, 5)
    num = sp.expand((x - a) * (x + c))
    f = num / (x - a)
    lim = sp.limit(f, x, a)
    pm = meta(W, "continuity", "one function with a hole, three questions", "m1-comp-hole", "medium", hint="Factor the numerator.", expl=f"f(x) = x + {c} for x ≠ {a}.")
    shared = f"A function is given by $f(x) = \\dfrac{{{sp.latex(num)}}}{{x - {a}}}$ for $x \\ne {a}$, and it is left undefined at $x = {a}$."
    c1 = nat(meta(W, "function-limits", "evaluating limits", "m1-comp-hole-a", "easy", trap="0/0 at the point itself", hint="Cancel $(x - a)$.", expl=f"Limit {lim}."),
             f"What value does $f(x)$ approach as $x \\to {a}$?", int(lim))
    c2 = mcq_fixed(meta(W, "continuity", "types of discontinuity", "m1-comp-hole-b", "easy", hint="Does the limit exist?", expl="The limit exists, the value does not: a hole."),
                   f"The discontinuity at $x = {a}$ is", ["Removable", "Jump", "Infinite", "There is no discontinuity"], "Removable")
    c3 = nat(meta(W, "continuity", "removing a discontinuity", "m1-comp-hole-c", "medium", hint="Define f(a) as the limit.", expl=f"f({a}) = {lim}."),
             f"What value should $f({a})$ be given to make $f$ continuous?", int(lim))
    return comprehension(pm, shared, [c1, c2, c3])


def generate(rng: random.Random) -> list[dict]:
    wk.used.clear()
    items = [seq_limit(rng, "easy"), limit_eval(rng, "medium"), limit_eval(rng, "medium"), limit_eval(rng, "hard"), e_limit(rng, "hard"), piecewise_k(rng, "medium"),
             piecewise_k(rng, "hard"), discontinuities(rng, "medium"), one_sided(rng, "easy"), ivt(rng, "medium"), seq_limit(rng, "medium"),
             wk.theory_pq(rng, "easy", THEORY, "continuity", "facts about limits", "m1-theory-pq")]
    return items + comp_group(rng)
