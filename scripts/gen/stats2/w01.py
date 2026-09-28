"""Stats 2 Week 1: Multiple random variables (taxonomy week title; derived).

Sub-topics: joint PMF tables, marginals, conditional distributions, events defined by two variables, joint
distributions of functions of an experiment (dice, coins, draws without replacement).
Every probability is computed exactly with fractions by enumerating the table or the sample space.
"""
from __future__ import annotations

import itertools
import random
from fractions import Fraction as Fr

from scripts.gen.lib import comprehension, mcq, mcq_fixed, msq, nat
from scripts.gen.stats2._util import KNOW, Week, dec, ftex, joint_md, meta

W = 1
wk = Week(W)


def rand_joint(rng, nx=3, ny=3, denom=None):
    denom = denom or rng.choice([12, 16, 20, 24, 30])
    cells = [(x, y) for x in range(nx) for y in range(ny)]
    while True:
        cuts = sorted(rng.sample(range(1, denom), len(cells) - 1))
        parts = [b - a for a, b in zip([0] + cuts, cuts + [denom])]
        if sum(p == 0 for p in parts) <= 1:
            break
    return list(range(nx)), list(range(ny)), {c: Fr(p, denom) for c, p in zip(cells, parts)}


def marginal(rng, diff):
    xs, ys, P = rand_joint(rng)
    which, v = wk.draw(rng, [(w, k) for w in ("X", "Y") for k in range(3)])
    val = sum(p for (x, y), p in P.items() if (x if which == "X" else y) == v)
    m = meta(W, "joint-distributions", "marginal PMF", "s2w1-marginal", diff, hint=f"Add the {'row' if which == 'X' else 'column'} of the table.",
             expl=f"$P({which} = {v}) = {ftex(val)} \\approx {dec(val)}$.")
    return nat(m, f"The joint PMF of $X$ and $Y$ is\n\n{joint_md(xs, ys, P)}\n\nFind $P({which} = {v})$. (Enter a decimal, 4 places.)", dec(val), tolerance=0.001)


def conditional(rng, diff):
    for _ in range(100):
        xs, ys, P = rand_joint(rng)
        x0, y0 = rng.choice(xs), rng.choice(ys)
        px = sum(P[(x0, y)] for y in ys)
        if px and P[(x0, y0)]:
            break
    val = P[(x0, y0)] / px
    m = meta(W, "joint-distributions", "conditional PMF", "s2w1-conditional", diff, trap="divide by the marginal of the conditioning variable, not by 1",
             hint="$P(Y = y \\mid X = x) = P(X = x, Y = y) / P(X = x)$.", expl=f"${ftex(P[(x0, y0)])} / {ftex(px)} = {ftex(val)} \\approx {dec(val)}$.")
    return nat(m, f"The joint PMF of $X$ and $Y$ is\n\n{joint_md(xs, ys, P)}\n\nFind $P(Y = {y0} \\mid X = {x0})$. (Decimal, 4 places.)", dec(val), tolerance=0.001)


def event(rng, diff):
    xs, ys, P = rand_joint(rng)
    ev = rng.choice([("X + Y = 2", lambda x, y: x + y == 2), ("X > Y", lambda x, y: x > y), ("X = Y", lambda x, y: x == y), ("\\max(X, Y) = 1", lambda x, y: max(x, y) == 1),
                     ("X + Y \\le 1", lambda x, y: x + y <= 1)])
    val = sum(p for (x, y), p in P.items() if ev[1](x, y))
    m = meta(W, "joint-distributions", "events of two variables", "s2w1-event", diff, hint="Add the table cells where the event holds.",
             expl="Cells: " + ", ".join(f"({x},{y})" for (x, y) in P if ev[1](x, y)) + f"; total ${ftex(val)} \\approx {dec(val)}$.")
    return nat(m, f"The joint PMF of $X$ and $Y$ is\n\n{joint_md(xs, ys, P)}\n\nFind $P({ev[0]})$. (Decimal, 4 places.)", dec(val), tolerance=0.001)


def missing(rng, diff):
    xs, ys, P = rand_joint(rng, 2, 3)
    x0, y0 = rng.choice(xs), rng.choice(ys)
    k = rng.choice([1, 2])
    true = P[(x0, y0)]
    rest = 1 - true
    head = "| $X \\backslash Y$ | " + " | ".join(f"${y}$" for y in ys) + " |\n|" + "---|" * (len(ys) + 1) + "\n"
    rows = []
    for x in xs:
        cells = []
        for y in ys:
            cells.append(("$c$" if k == 1 else f"${k}c$") if (x, y) == (x0, y0) else f"${ftex(P[(x, y)])}$")
        rows.append(f"| ${x}$ | " + " | ".join(cells) + " |")
    c = true / k
    m = meta(W, "joint-distributions", "normalising a joint PMF", "s2w1-missing", diff, trap="solve for c, not for the cell value" if k > 1 else None,
             hint="All entries of a joint PMF add up to 1.", expl=f"The known cells add to ${ftex(rest)}$, so ${'c' if k == 1 else f'{k}c'} = {ftex(true)}$ and $c = {ftex(c)} \\approx {dec(c)}$.")
    return nat(m, f"The joint PMF of $X$ and $Y$ is\n\n{head + chr(10).join(rows)}\n\nFind $c$. (Decimal, 4 places.)", dec(c), tolerance=0.001)


def independent(rng, diff):
    if rng.random() < 0.5:
        px = [Fr(1, 4), Fr(3, 4)] if rng.random() < 0.5 else [Fr(1, 3), Fr(2, 3)]
        py = rng.choice([[Fr(1, 2), Fr(1, 4), Fr(1, 4)], [Fr(1, 6), Fr(1, 3), Fr(1, 2)]])
        P = {(x, y): px[x] * py[y] for x in range(2) for y in range(3)}
    else:
        _, _, P = rand_joint(rng, 2, 3)
    xs, ys = [0, 1], [0, 1, 2]
    mx = {x: sum(P[(x, y)] for y in ys) for x in xs}
    my = {y: sum(P[(x, y)] for x in xs) for y in ys}
    ind = all(P[(x, y)] == mx[x] * my[y] for x in xs for y in ys)
    bad = next(((x, y) for x in xs for y in ys if P[(x, y)] != mx[x] * my[y]), None)
    m = meta(W, "joint-distributions", "independence from a table", "s2w1-independent", diff, trap="check EVERY cell, not just one",
             hint="Independent iff $P(X = x, Y = y) = P(X = x) P(Y = y)$ for all cells.",
             expl=("Every cell equals the product of its marginals." if ind else f"At ({bad[0]},{bad[1]}): ${ftex(P[bad])} \\ne {ftex(mx[bad[0]])} \\cdot {ftex(my[bad[1]])}$."))
    return mcq_fixed(m, f"The joint PMF of $X$ and $Y$ is\n\n{joint_md(xs, ys, P)}\n\nAre $X$ and $Y$ independent?", ["Yes", "No"], "Yes" if ind else "No")


EXPERIMENTS = [
    ("Two fair dice are rolled. Let $X$ be the minimum and $Y$ the maximum of the two numbers.", lambda: [((min(a, b), max(a, b)), Fr(1, 36)) for a in range(1, 7) for b in range(1, 7)]),
    ("A fair coin is tossed 3 times. Let $X$ be the number of heads in the first two tosses and $Y$ the number of heads in the last two tosses.",
     lambda: [((t[0] + t[1], t[1] + t[2]), Fr(1, 8)) for t in itertools.product([0, 1], repeat=3)]),
    ("Two balls are drawn without replacement from a box with 3 red and 2 blue balls. Let $X$ = 1 if the first ball is red (else 0) and $Y$ = 1 if the second ball is red (else 0).",
     lambda: [((int(a < 3), int(b < 3)), Fr(1, 20)) for a in range(5) for b in range(5) if a != b]),
]


def experiment(rng, diff):
    desc, gen = wk.draw(rng, EXPERIMENTS)
    joint: dict = {}
    for k, p in gen():
        joint[k] = joint.get(k, 0) + p
    (a, b) = rng.choice(sorted(joint))
    val = joint[(a, b)]
    m = meta(W, "joint-distributions", "joint PMF from an experiment", "s2w1-experiment", diff, trap="count ordered outcomes",
             hint="List the equally likely outcomes and count those with the given values.", expl=f"$P(X = {a}, Y = {b}) = {ftex(val)} \\approx {dec(val)}$.")
    return nat(m, f"{desc} Find $P(X = {a}, Y = {b})$. (Decimal, 4 places.)", dec(val), tolerance=0.001)


def cond_msq(rng, diff):
    xs, ys, P = rand_joint(rng)
    x0 = rng.choice(xs)
    px = sum(P[(x0, y)] for y in ys)
    cond = {y: P[(x0, y)] / px for y in ys}
    opts = [(f"$P(Y = {y} \\mid X = {x0}) = {ftex(cond[y])}$", True) for y in ys[:2]]
    wrong = [(f"$P(Y = {ys[2]} \\mid X = {x0}) = {ftex(P[(x0, ys[2])])}$", P[(x0, ys[2])] == cond[ys[2]]),
             (f"$\\sum_y P(Y = y \\mid X = {x0}) = {ftex(px)}$", px == 1)]
    m = meta(W, "joint-distributions", "conditional PMF", "s2w1-cond-msq", diff, trap="a conditional PMF sums to 1",
             hint="Divide the row by its total.", expl="Conditional PMF given $X = " + str(x0) + "$: " + ", ".join(f"${ftex(cond[y])}$" for y in ys) + "; it sums to 1.")
    return msq(m, f"The joint PMF of $X$ and $Y$ is\n\n{joint_md(xs, ys, P)}\n\nSelect all correct statements.", opts + wrong, rng)


THEORY = [
    ("The marginal PMF of $X$ is obtained by summing the joint PMF over all values of $Y$.", True, "That is the definition."),
    ("If $X$ and $Y$ are independent, $P(X = x \\mid Y = y) = P(X = x)$ whenever $P(Y = y) > 0$.", True, "Conditioning on an independent variable changes nothing."),
    ("The marginal PMFs of $X$ and $Y$ always determine their joint PMF.", False, "Different joints can share the same marginals; only independence makes the joint the product."),
    ("A conditional PMF $P(Y = y \\mid X = x)$, summed over all $y$, equals $P(X = x)$.", False, "It sums to 1."),
    ("If $P(X = 1, Y = 2) = 0$ but $P(X = 1) > 0$ and $P(Y = 2) > 0$, then $X$ and $Y$ are not independent.", True, "Independence would force the product, which is positive."),
    ("Every entry of a joint PMF table must be at most 1.", True, "Each entry is a probability."),
]


def comp_group(rng):
    xs, ys, P = rand_joint(rng)
    mx = {x: sum(P[(x, y)] for y in ys) for x in xs}
    x0 = max(xs, key=lambda x: mx[x])
    y0 = rng.choice(ys)
    cond = P[(x0, y0)] / mx[x0]
    pxy = sum(p for (x, y), p in P.items() if x < y)
    pm = meta(W, "joint-distributions", "working with one joint PMF", "s2w1-comp-joint", "medium", hint="Marginals first.", expl="Computed exactly from the table.")
    shared = f"The joint PMF of $X$ and $Y$ is\n\n{joint_md(xs, ys, P)}"
    c1 = nat(meta(W, "joint-distributions", "marginal PMF", "s2w1-comp-joint-a", "easy", hint="Row sum.", expl=f"$P(X = {x0}) = {ftex(mx[x0])}$."),
             f"Find $P(X = {x0})$. (Decimal, 4 places.)", dec(mx[x0]), tolerance=0.001)
    c2 = nat(meta(W, "joint-distributions", "conditional PMF", "s2w1-comp-joint-b", "medium", hint="Divide by the row sum.", expl=f"${ftex(P[(x0, y0)])}/{ftex(mx[x0])} = {ftex(cond)}$."),
             f"Find $P(Y = {y0} \\mid X = {x0})$. (Decimal, 4 places.)", dec(cond), tolerance=0.001)
    c3 = nat(meta(W, "joint-distributions", "events of two variables", "s2w1-comp-joint-c", "medium", trap="strict inequality excludes the diagonal", hint="Cells above the diagonal.",
                  expl=f"$P(X < Y) = {ftex(pxy)}$."), "Find $P(X < Y)$. (Decimal, 4 places.)", dec(pxy), tolerance=0.001)
    return comprehension(pm, shared, [c1, c2, c3])


def generate(rng: random.Random) -> list[dict]:
    wk.used.clear()
    items = [
        marginal(rng, "easy"), marginal(rng, "easy"), conditional(rng, "easy"), conditional(rng, "medium"), event(rng, "medium"), event(rng, "hard"),
        missing(rng, "easy"), missing(rng, "medium"), independent(rng, "medium"), independent(rng, "hard"), experiment(rng, "medium"), experiment(rng, "hard"),
        cond_msq(rng, "medium"),
        wk.theory_pq(rng, "easy", THEORY, "joint-distributions", "joint distribution facts", "s2w1-theory-pq"),
        wk.theory_pq(rng, "medium", THEORY, "joint-distributions", "joint distribution facts", "s2w1-theory-pq"),
    ]
    items += comp_group(rng)
    return items
