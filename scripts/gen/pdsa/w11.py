"""PDSA Week 11: Linear programming, network flows, intractability (official title).
Radar: vertex cover vs independent set (n − c), writing LP constraints, max-flow/min-cut, reductions and P/NP facts.
Answers come from brute force (small graphs), vertex enumeration (2-variable LPs) and Edmonds-Karp."""
from __future__ import annotations

import itertools
import random
from collections import deque
from fractions import Fraction

from scripts.gen.lib import comprehension, mcq, mcq_fixed, msq, nat
from scripts.gen.pdsa._util import KNOW, Week, meta, near

W = 11
wk = Week(W)


def min_vc(n, E):
    for k in range(n + 1):
        for S in itertools.combinations(range(n), k):
            s = set(S)
            if all(a in s or b in s for a, b in E):
                return k


def vc_is(rng, diff, ask):
    n = rng.randint(6, 8)
    pairs = [(a, b) for a in range(n) for b in range(a + 1, n)]
    E = sorted(rng.sample(pairs, n + rng.randint(0, 3)))
    c = min_vc(n, E)
    es = ", ".join(f"{a}–{b}" for a, b in E)
    if ask == "is":
        m_ = meta(W, "complexity-classes", "vertex cover and independent set", "p11-vc-is", diff, trap="the complement of a vertex cover is an independent set, so α = n − (min cover)",
                  hint="Find a smallest vertex cover; the other vertices form a largest independent set.", expl=f"Minimum vertex cover {c}, so maximum independent set {n} − {c} = {n - c}.")
        return nat(m_, f"Graph on vertices 0–{n - 1} with edges {es}. What is the size of a maximum independent set?", n - c)
    m_ = meta(W, "complexity-classes", "vertex cover", "p11-vertex-cover", diff, hint="Every edge needs at least one endpoint in the cover.", expl=f"Minimum vertex cover size {c}.")
    return nat(m_, f"Graph on vertices 0–{n - 1} with edges {es}. What is the size of a minimum vertex cover?", c)


def vc_plain(rng, diff):
    n = rng.choice([20, 35, 50, 64])
    c = rng.randint(5, n // 2)
    m_ = meta(W, "complexity-classes", "vertex cover and independent set", "p11-vc-is", diff, trap="α(G) = n − τ(G)",
              hint="A set is independent exactly when its complement is a vertex cover.", expl=f"{n} − {c} = {n - c}.")
    return nat(m_, f"A graph has {n} vertices and its smallest vertex cover has {c} vertices. How large is its largest independent set?", n - c)


PRODUCTS = [("chairs", "tables", "carpentry hours"), ("cakes", "pies", "oven minutes"), ("shirts", "trousers", "metres of cloth"), ("phones", "tablets", "chips")]


def lp_constraint(rng, diff):
    x, y, res = wk.draw(rng, PRODUCTS)
    a, b = rng.sample(range(2, 9), 2)
    H = rng.choice([60, 80, 120, 150])
    good = f"${a}x + {b}y \\le {H}$"
    wrong = [f"${b}x + {a}y \\le {H}$", f"${a}x + {b}y \\ge {H}$", f"$x + y \\le {H}$"]
    m_ = meta(W, "lp-flows", "writing LP constraints", "p11-lp-constraint", diff, trap="attach each coefficient to the right variable and keep the inequality direction (a limit is ≤)",
              hint="Total resource used ≤ resource available.", expl=f"Each of the {x} uses {a}, each of the {y} uses {b}; at most {H} available.")
    return mcq(m_, f"A workshop makes x {x} and y {y}. Each unit of {x} needs {a} {res} and each unit of {y} needs {b}; only {H} {res} are available. Which constraint models this?",
               good, wrong, rng)


def lp_opt(rng, diff):
    while True:
        a1, b1, a2, b2 = [rng.randint(1, 5) for _ in range(4)]
        h1, h2 = rng.choice([12, 20, 24, 30]), rng.choice([12, 18, 24, 30])
        c1, c2 = rng.randint(2, 9), rng.randint(2, 9)
        lines = [(a1, b1, h1), (a2, b2, h2), (1, 0, 0), (0, 1, 0)]
        pts = []
        for (p, q, r), (s, t, u) in itertools.combinations(lines, 2):
            det = p * t - q * s
            if det:
                X, Y = Fraction(r * t - q * u, det), Fraction(p * u - r * s, det)
                if X >= 0 and Y >= 0 and a1 * X + b1 * Y <= h1 and a2 * X + b2 * Y <= h2:
                    pts.append((X, Y))
        vals = [c1 * X + c2 * Y for X, Y in pts]
        best = max(vals)
        if best.denominator == 1 and len(pts) >= 4 and vals.count(best) == 1:
            break
    m_ = meta(W, "lp-flows", "solving a 2-variable LP", "p11-lp-opt", diff, trap="the optimum is at a corner of the feasible region; check every corner",
              hint="List the corner points of the feasible region and evaluate the objective at each.", expl=f"Best corner gives {best}.")
    return nat(m_, f"Maximise ${c1}x + {c2}y$ subject to ${a1}x + {b1}y \\le {h1}$, ${a2}x + {b2}y \\le {h2}$, $x, y \\ge 0$. What is the maximum value?", int(best))


def maxflow(n, cap):
    C = {k: v for k, v in cap.items()}
    flow = 0
    while True:
        par, q = {0: None}, deque([0])
        while q and n - 1 not in par:
            u = q.popleft()
            for (a, b), c in C.items():
                if a == u and c > 0 and b not in par:
                    par[b] = u
                    q.append(b)
        if n - 1 not in par:
            return flow, set(par)
        path, v = [], n - 1
        while par[v] is not None:
            path.append((par[v], v))
            v = par[v]
        f = min(C[e] for e in path)
        for a, b in path:
            C[(a, b)] -= f
            C[(b, a)] = C.get((b, a), 0) + f
        flow += f


def net(rng):
    n = 6
    while True:
        cap = {}
        for a, b in rng.sample([(a, b) for a in range(n) for b in range(1, n) if a != b and a != n - 1 and b != 0 and a < b], 9):
            cap[(a, b)] = rng.randint(2, 12)
        f, S = maxflow(n, cap)
        if f > 0:
            return cap, f, S


def cap_md(cap):
    nm = "sABCDt"
    return ", ".join(f"{nm[a]}→{nm[b]} ({c})" for (a, b), c in sorted(cap.items()))


def flow_q(rng, diff):
    cap, f, S = net(rng)
    m_ = meta(W, "lp-flows", "maximum flow", "p11-max-flow", diff, trap="the bottleneck is the minimum cut, not the smallest single edge",
              hint="Augment along paths until none is left (or find the minimum cut).", expl=f"Maximum flow {f}; a minimum cut is " + ", ".join(f"{'sABCDt'[a]}→{'sABCDt'[b]} ({cap[(a, b)]})" for (a, b) in sorted(cap) if a in S and b not in S) + f", total {f}.")
    return nat(m_, f"Flow network with capacities: {cap_md(cap)}. What is the value of a maximum flow from s to t?", f)


THEORY = [
    ("If problem A reduces to problem B in polynomial time and B is in P, then A is in P.", True, "Run the reduction, then B's algorithm."),
    ("Every problem in NP is known to be solvable in polynomial time.", False, "That is the open P vs NP question."),
    ("Vertex cover is NP-complete.", True, "One of Karp's 21 problems."),
    ("The value of a maximum flow equals the capacity of a minimum s-t cut.", True, "Max-flow min-cut theorem."),
    ("An LP's optimum, when it exists, is attained at a vertex (corner) of the feasible region.", True, "Linear objectives are extreme at corners."),
    ("If A reduces to B and A is NP-hard, then B is easier than A.", False, "B is at least as hard as A."),
    ("A set S is independent if and only if V − S is a vertex cover.", True, "No edge inside S means every edge touches V − S."),
]


def comp_group(rng):
    cap, f, S = net(rng)
    nm = "sABCDt"
    cut = sorted((a, b) for (a, b) in cap if a in S and b not in S)
    pm = meta(W, "lp-flows", "one flow network", "p11-comp-flow", "medium", hint="Run augmenting paths.", expl=f"Max flow {f}; min cut edges {', '.join(nm[a] + '→' + nm[b] for a, b in cut)}.")
    shared = f"Flow network with capacities: {cap_md(cap)}; source s, sink t."
    c1 = nat(meta(W, "lp-flows", "maximum flow", "p11-comp-flow-a", "medium", hint="Augmenting paths.", expl=pm.explanation), "What is the maximum flow value?", f)
    c2 = nat(meta(W, "lp-flows", "minimum cut", "p11-comp-flow-b", "medium", trap="max flow = min cut", hint="Max-flow min-cut.", expl=pm.explanation),
             "What is the capacity of a minimum s-t cut?", f)
    c3 = nat(meta(W, "lp-flows", "total capacity out of s", "p11-comp-flow-c", "easy", hint="Add the capacities of edges leaving s.", expl=f"{sum(c for (a, _), c in cap.items() if a == 0)}."),
             "Add up the capacities on every edge that starts at s. What do you get?", sum(c for (a, _), c in cap.items() if a == 0))
    return comprehension(pm, shared, [c1, c2, c3])


def generate(rng: random.Random) -> list[dict]:
    wk.used.clear()
    items = [vc_is(rng, "medium", "is"), vc_is(rng, "hard", "vc"), vc_plain(rng, "easy"), lp_constraint(rng, "easy"), lp_constraint(rng, "medium"), lp_opt(rng, "medium"),
             lp_opt(rng, "hard"), flow_q(rng, "medium"), flow_q(rng, "hard"), wk.theory_pq(rng, "easy", THEORY, "complexity-classes", "flow and complexity facts", "p11-theory-pq"),
             wk.theory_pq(rng, "medium", THEORY, "complexity-classes", "flow and complexity facts", "p11-theory-pq"), vc_is(rng, "medium", "is")]
    return items + comp_group(rng)
