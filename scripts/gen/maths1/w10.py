"""Maths 1 Week 10: Graph theory: representation, BFS, DFS, DAGs, topological sorting (official title).
The graph algorithms are the same as PDSA week 4, so the tested PDSA generators build the items (answers come from running
BFS/DFS/topological enumeration) and relabel() re-homes them as Maths 1 items. Maths 1 adds adjacency-matrix reading."""
from __future__ import annotations

import random

import numpy as np

from scripts.gen.lib import mcq_fixed, nat
from scripts.gen.maths1._util import Week, meta, relabel
from scripts.gen.pdsa import w04 as g

W = 10
wk = Week(W)


def matrix_q(rng, diff):
    n = rng.choice([4, 5])
    E, adj = g.rand_graph(rng, n, n + rng.randint(0, 2), directed=True, connected=False)
    A = np.zeros((n, n), dtype=int)
    for a, b in E:
        A[a][b] = 1
    ask = rng.choice(["edges", "outdeg", "paths2"])
    if ask == "edges":
        val, q, why = int(A.sum()), "How many directed edges does the graph have?", "Count the 1s."
    elif ask == "outdeg":
        v = int(np.argmax(A.sum(axis=1)))
        val, q, why = int(A[v].sum()), f"What is the out-degree of vertex {v}?", f"Row {v} has {int(A[v].sum())} ones."
    else:
        A2 = A @ A
        i, j = max(((i, j) for i in range(n) for j in range(n)), key=lambda p: (A2[p], -p[0], -p[1]))
        val, q, why = int(A2[i][j]), f"How many directed walks of length exactly 2 go from vertex {i} to vertex {j}?", f"Entry ({i}, {j}) of $A^2$ is {int(A2[i][j])}."
    rows = " \\\\ ".join(" & ".join(map(str, r)) for r in A)
    m_ = meta(W, "graph-basics", "adjacency matrix", "m1-adj-matrix", diff, trap="entry (i, j) of A² counts walks of length 2 from i to j" if ask == "paths2" else "row i lists edges leaving i",
              hint="Row = from, column = to.", expl=why)
    return nat(m_, f"A directed graph on vertices 0–{n - 1} has adjacency matrix $A = \\begin{{pmatrix}} {rows} \\end{{pmatrix}}$ (entry $(i, j) = 1$ means an edge $i \\to j$). {q}", val)


def generate(rng: random.Random) -> list[dict]:
    g.wk.used.clear()
    wk.used.clear()
    items = [g.graph_count(rng, "easy"), g.graph_count(rng, "medium"), g.bfs_q(rng, "medium", "order"), g.bfs_q(rng, "easy", "level"), g.dfs_q(rng, "medium"),
             g.topo(rng, "hard", "count"), g.topo(rng, "medium", "msq"), g.components(rng, "easy"),
             g.wk.theory_pq(rng, "easy", g.THEORY, "bfs-dfs", "graph facts", "p4-theory-pq")]
    items = relabel(items + g.comp_group(rng), W)
    return items + [matrix_q(rng, "medium"), matrix_q(rng, "hard"), matrix_q(rng, "easy")]
