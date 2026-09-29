"""Maths 1 Week 6: Logarithmic functions (official title).
Patterns: evaluating logs, properties, change of base, logarithmic equations with domain checks (extraneous roots),
exponential equations by substitution, number of digits, growth/decay time. Answers come from sympy/math."""
from __future__ import annotations

import math
import random

import sympy as sp

from scripts.gen.lib import comprehension, mcq, mcq_fixed, msq, nat
from scripts.gen.maths1._util import KNOW, Week, meta, near

W = 6
wk = Week(W)
x = sp.symbols("x")


def log_eval(rng, diff):
    kind = wk.draw(rng, ["combine", "power", "chain"])
    if kind == "combine":
        b = rng.choice([2, 3, 5])
        p, q = rng.randint(2, 4), rng.randint(1, 3)
        u, v = b ** (p + q) * 3, 3
        val = p + q
        expr = f"\\log_{{{b}}} {u} - \\log_{{{b}}} {v}"
        why = f"$\\log_{{{b}}}({u}/{v}) = \\log_{{{b}}} {b ** val} = {val}$"
    elif kind == "power":
        b = rng.choice([4, 8, 9, 27])
        base = {4: 2, 8: 2, 9: 3, 27: 3}[b]
        e = rng.randint(3, 6)
        val = sp.Rational(e, round(math.log(b, base)))
        expr = f"\\log_{{{b}}} {base ** e}"
        why = f"${b} = {base}^{round(math.log(b, base))}$, so the value is ${e}/{round(math.log(b, base))}$"
    else:
        a, b, c = rng.sample([2, 3, 5, 7], 3)
        val = 1
        expr = f"\\log_{{{a}}} {b} \\cdot \\log_{{{b}}} {c} \\cdot \\log_{{{c}}} {a}"
        why = "change of base: each factor is ln·/ln·, and everything cancels to 1"
    m_ = meta(W, "logarithms", "evaluating logarithms", "m1-log-props", diff, trap="$\\log a - \\log b = \\log(a/b)$, not $\\log a / \\log b$",
              hint="Use log rules to combine into a single log.", expl=why + ".")
    return nat(m_, f"Find the value of ${expr}$. (Correct to 2 decimal places if needed.)", round(float(val), 2), tolerance=0.01 if not float(val).is_integer() else 0)


def log_solve(rng, diff):
    """log_b(x + p) + log_b(x + q) = n, with one extraneous root."""
    for _ in range(500):
        b = rng.choice([2, 3, 6])
        n = rng.choice([1, 2, 3])
        p, q = rng.sample(range(-5, 6), 2)  # two different arguments (p == q printed the same log twice)
        sols = sp.solve(sp.Eq((x + p) * (x + q), b ** n), x)
        good = [s for s in sols if s.is_real and s.is_rational and s + p > 0 and s + q > 0]
        bad = [s for s in sols if s.is_real and s not in good]
        if len(good) == 1 and bad:
            break
    v = good[0]
    m_ = meta(W, "logarithms", "logarithmic equations", "m1-log-solve", diff, trap=f"x = {bad[0]} solves the quadratic but makes a log argument non-positive",
              hint="Combine into one log, solve, then check both arguments are positive.", expl=f"(x {'+' if p >= 0 else '−'} {abs(p)})(x {'+' if q >= 0 else '−'} {abs(q)}) = {b ** n}: roots {sols}; only {v} is valid.")
    return nat(m_, f"Which real number $x$ makes the two logarithms $\\log_{{{b}}}({sp.latex(x + p)})$ and $\\log_{{{b}}}({sp.latex(x + q)})$ add up to exactly {n}? Only values where both logarithms are defined count.", int(v))


def exp_sub(rng, diff):
    """a^(2x) - s a^x + p = 0 via u = a^x."""
    a = rng.choice([2, 3])
    r1, r2 = rng.sample([a ** k for k in range(0, 4)], 2)
    s, p = r1 + r2, r1 * r2
    xs = sorted(int(round(math.log(r, a))) for r in (r1, r2))
    ask = rng.choice(["sum", "larger"])
    val = sum(xs) if ask == "sum" else xs[-1]
    m_ = meta(W, "logarithms", "exponential equations by substitution", "m1-exp-solve", diff, trap=f"substitute $u = {a}^x$, solve for u, then take logs",
              hint=f"Let $u = {a}^x$; the equation becomes a quadratic in u.", expl=f"u = {r1} or {r2}, so x = {xs}.")
    q = "the sum of all solutions $x$" if ask == "sum" else "the larger solution $x$"
    return nat(m_, f"Consider ${a}^{{2x}} - {s} \\cdot {a}^x + {p} = 0$. Find {q}.", val)


def digits(rng, diff):
    b, n = rng.choice([(2, 50), (2, 100), (3, 40), (7, 20), (2, 64), (5, 30)])
    val = len(str(b ** n))
    m_ = meta(W, "logarithms", "number of digits", "m1-log-digits", diff, trap="digits = ⌊n·log₁₀ b⌋ + 1 (not the rounded value)",
              hint="Take log base 10.", expl=f"{n}·log₁₀{b} ≈ {n * math.log10(b):.3f}, so {val} digits.")
    return nat(m_, f"How many digits does ${b}^{{{n}}}$ have? (Use $\\log_{{10}} 2 \\approx 0.3010$, $\\log_{{10}} 3 \\approx 0.4771$, $\\log_{{10}} 5 \\approx 0.6990$, $\\log_{{10}} 7 \\approx 0.8451$.)", val)


def growth_time(rng, diff):
    kind = rng.choice(["double", "decay"])
    if kind == "double":
        r = rng.choice([4, 5, 8, 10, 12])
        val = math.log(2) / math.log(1 + r / 100)
        q = f"Money grows at {r}% per year, compounded yearly. After how many years (as a real number) does it double?"
        why = f"$t = \\ln 2 / \\ln(1.{r:02d})$" if r < 100 else ""
    else:
        k = rng.choice([0.05, 0.1, 0.2, 0.25])
        frac = rng.choice([2, 4, 10])
        val = math.log(frac) / k
        q = f"A quantity decays as $N(t) = N_0 e^{{-{k}t}}$. At what time $t$ is it $1/{frac}$ of its starting value?"
        why = f"$e^{{-{k}t}} = 1/{frac}$ ⇒ $t = \\ln {frac} / {k}$"
    m_ = meta(W, "logarithms", "growth and decay", "m1-log-growth", diff, trap="take natural logs of both sides; do not divide the percentages",
              hint="Isolate the exponential, then take ln.", expl=f"{why} ≈ {val:.2f}.")
    return nat(m_, q + " (Correct to 2 decimal places.)", round(val, 2), tolerance=0.02)


LOG_RULES = [("$\\log(ab) = \\log a + \\log b$", True), ("$\\log(a + b) = \\log a + \\log b$", False), ("$\\log(a^n) = n\\log a$", True),
             ("$\\log_a b = \\frac{\\ln b}{\\ln a}$", True), ("$\\frac{\\log a}{\\log b} = \\log(a - b)$", False), ("$\\log_a a = 1$", True),
             ("$(\\log a)^2 = 2\\log a$", False), ("$\\log_a 1 = 0$", True)]


def rules(rng, diff):
    opts = rng.sample(LOG_RULES, 5)
    while not (any(o[1] for o in opts) and any(not o[1] for o in opts)):
        opts = rng.sample(LOG_RULES, 5)
    m_ = meta(W, "logarithms", "properties of logarithms", "m1-log-rules", diff, trap="there is no rule for the log of a sum",
              hint="Check each against the product, quotient and power rules.", expl="True: " + ", ".join(t for t, r in opts if r) + ".")
    return msq(m_, "For positive $a, b$ (and valid bases), select all identities that always hold.", opts, rng)


THEORY = [
    ("$\\ln x$ is defined only for $x > 0$.", True, "Its domain is $(0, \\infty)$."),
    ("$\\log_b x$ is increasing for every base $b > 0$, $b \\ne 1$.", False, "Decreasing when $0 < b < 1$."),
    ("The graphs of $y = 2^x$ and $y = \\log_2 x$ are reflections of each other in $y = x$.", True, "They are inverses."),
    ("$\\log_{10} 0.001 = -3$.", True, "$10^{-3} = 0.001$."),
    ("Every logarithmic equation has at most one solution.", False, "E.g. $\\log(x^2) = 2$ has two."),
    ("$e^{\\ln x} = x$ for all real x.", False, "Only for $x > 0$."),
]


def comp_group(rng):
    b = rng.choice([2, 3])
    m = rng.randint(2, 4)
    c = b ** m
    pm = meta(W, "logarithms", "one log function, three questions", "m1-comp-log", "medium", hint="Rewrite in exponential form.", expl="Computed exactly.")
    shared = f"A sensor reading is modelled by $f(x) = \\log_{{{b}}}(x - 1)$, where $x$ is the raw input."
    c1 = nat(meta(W, "logarithms", "evaluating logarithms", "m1-comp-log-a", "easy", hint="Plug in.", expl=f"f({c + 1}) = log_{b} {c} = {m}."), f"What does the model output for the raw input $x = {c + 1}$?", m)
    c2 = nat(meta(W, "logarithms", "logarithmic equations", "m1-comp-log-b", "medium", hint="Exponentiate.", expl=f"x − 1 = {b}^{m + 1} ⇒ x = {b ** (m + 1) + 1}."),
             f"For which raw input $x$ does the model output exactly ${m + 1}$?", b ** (m + 1) + 1)
    c3 = mcq_fixed(meta(W, "logarithms", "domain of a log function", "m1-comp-log-c", "easy", trap="the argument must be strictly positive", hint="x − 1 > 0.",
                        expl="Domain $(1, \\infty)$."), "The domain of $f$ is", ["$(1, \\infty)$", "$[1, \\infty)$", "$(0, \\infty)$", "$\\mathbb{R}$"], "$(1, \\infty)$")
    return comprehension(pm, shared, [c1, c2, c3])


def generate(rng: random.Random) -> list[dict]:
    wk.used.clear()
    items = [log_eval(rng, "easy"), log_eval(rng, "medium"), log_solve(rng, "medium"), log_solve(rng, "hard"), exp_sub(rng, "medium"), exp_sub(rng, "hard"),
             digits(rng, "medium"), growth_time(rng, "medium"), rules(rng, "easy"), log_eval(rng, "hard"), growth_time(rng, "hard"),
             wk.theory_pq(rng, "easy", THEORY, "logarithms", "facts about logs", "m1-theory-pq")]
    return items + comp_group(rng)
