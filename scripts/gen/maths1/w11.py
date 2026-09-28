"""Maths 1 Week 11: Longest path, transitive closure, shortest paths, spanning trees (official title).
Shortest paths and MSTs reuse the tested PDSA week 5 generators (answers from running Dijkstra, Bellman-Ford, Floyd-Warshall,
Kruskal, Prim), relabelled as Maths 1. Longest path in a DAG reuses PDSA week 4; transitive closure is computed here."""
from __future__ import annotations

import random

from scripts.gen.lib import nat
from scripts.gen.maths1._util import Week, meta, relabel
from scripts.gen.pdsa import w04 as g4
from scripts.gen.pdsa import w05 as g5

W = 11
wk = Week(W)


def closure(rng, diff):
    n = rng.choice([5, 6])
    E = g4.rand_dag(rng, n, n)
    reach = {v: {v} for v in range(n)}
    changed = True
    while changed:
        changed = False
        for a, b in E:
            new = reach[a] | reach[b]
            if new != reach[a]:
                reach[a], changed = new, True
    pairs = sum(len(r) - 1 for r in reach.values())
    m_ = meta(W, "longest-closure", "transitive closure", "m1-closure", diff, trap="count pairs (u, v), u ≠ v, with ANY path from u to v, not just direct edges",
              hint="Follow every path; Warshall's algorithm does this systematically.", expl=f"{pairs} reachable ordered pairs.")
    return nat(m_, f"Directed graph on vertices 0–{n - 1} with edges {g4.edges_md(E, True)}. How many ordered pairs $(u, v)$ with $u \\ne v$ are in its transitive closure "
                   "(that is, $v$ is reachable from $u$)?", pairs)


def generate(rng: random.Random) -> list[dict]:
    for mod in (g4, g5):
        mod.wk.used.clear()
    wk.used.clear()
    sp_items = [g5.dij_q(rng, "medium", "order"), g5.dij_q(rng, "medium", "dist"), g5.bellman(rng, "hard"), g5.floyd(rng, "medium"), g5.mst(rng, "easy"),
                g5.mst(rng, "medium"), g5.prim(rng, "medium"), g5.wk.theory_pq(rng, "easy", g5.THEORY, "mst", "shortest path and MST facts", "p5-theory-pq")]
    items = relabel(sp_items + g5.comp_group(rng), W)
    items += relabel([g4.longest_dag(rng, "hard"), g4.longest_dag(rng, "medium")], W, topic_map={"dag-toposort": "longest-closure"})
    return items + [closure(rng, "medium"), closure(rng, "hard")]
