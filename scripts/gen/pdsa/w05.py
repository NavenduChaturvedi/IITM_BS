"""PDSA Week 5: Graph algorithms (continued): shortest paths and spanning trees.
Radar: Dijkstra in every paper (visit order, distances), Bellman-Ford after k passes, Floyd-Warshall/Prim statements,
MST weight in nearly every paper. Answers come from running the algorithms on the generated weighted graphs."""
from __future__ import annotations

import heapq
import random

from scripts.gen.lib import comprehension, mcq, mcq_fixed, msq, nat
from scripts.gen.pdsa._util import KNOW, Week, meta, near

W = 5
wk = Week(W)
V = "ABCDEFG"


def wgraph(rng, n, m, directed=False):
    while True:
        pairs = [(a, b) for a in range(n) for b in range(n) if a != b and (directed or a < b)]
        E = [(a, b, rng.randint(1, 12)) for a, b in rng.sample(pairs, m)]
        adj = {v: [] for v in range(n)}
        for a, b, w in E:
            adj[a].append((b, w))
            if not directed:
                adj[b].append((a, w))
        d = dijkstra(adj, 0)[0]
        if len(d) == n and len({x for x in d.values()}) == n:  # connected, distinct distances (unique visit order)
            return E, adj


def dijkstra(adj, s):
    dist, order, pq = {}, [], [(0, s)]
    while pq:
        d, u = heapq.heappop(pq)
        if u in dist:
            continue
        dist[u] = d
        order.append(u)
        for v, w in adj[u]:
            if v not in dist:
                heapq.heappush(pq, (d + w, v))
    return dist, order


def emd(E, directed=False) -> str:
    return ", ".join(f"{V[a]}{'→' if directed else '–'}{V[b]} ({w})" for a, b, w in E)


def dij_q(rng, diff, ask):
    n = rng.choice([5, 6])
    E, adj = wgraph(rng, n, n + 3)
    dist, order = dijkstra(adj, 0)
    if ask == "order":
        good = " ".join(V[v] for v in order)
        wrong = set()
        while len(wrong) < 3:
            p = order[1:]
            i = rng.randrange(len(p) - 1)
            p[i], p[i + 1] = p[i + 1], p[i]
            wrong.add(" ".join(V[v] for v in [0] + p))
        m_ = meta(W, "shortest-paths", "Dijkstra visit order", "p5-dijkstra-order", diff, trap="a vertex is finalised when it is removed with the smallest tentative distance",
                  hint="Repeatedly finalise the unvisited vertex with the smallest tentative distance.", expl="Order: " + good + "; distances " + ", ".join(f"{V[k]}={dist[k]}" for k in sorted(dist)) + ".")
        return mcq(m_, f"Undirected weighted graph: {emd(E)}. In which order does Dijkstra's algorithm from A finalise the vertices?", good, sorted(wrong), rng)
    t = max(dist, key=dist.get)
    m_ = meta(W, "shortest-paths", "Dijkstra distances", "p5-dijkstra", diff, trap="the direct edge is not always the shortest path",
              hint="Run Dijkstra from A.", expl="Distances: " + ", ".join(f"{V[k]}={dist[k]}" for k in sorted(dist)) + ".")
    return nat(m_, f"Undirected weighted graph: {emd(E)}. What is the shortest-path distance from A to {V[t]}?", dist[t])


def bellman(rng, diff):
    n = 5
    while True:
        pairs = [(a, b) for a in range(n) for b in range(n) if a != b]
        E = [(a, b, rng.choice([-3, -2, 2, 3, 4, 5, 6, 8])) for a, b in rng.sample(pairs, 7)]
        full = bf(n, E, n - 1)
        if full is not None and bf(n, E, n) == full and all(x != float("inf") for x in full):
            break
    k = rng.choice([1, 2])
    after = bf(n, E, k)
    t = rng.choice([v for v in range(1, n) if after[v] != full[v]] or list(range(1, n)))
    val = after[t]
    ans = "∞" if val == float("inf") else str(val)
    m_ = meta(W, "shortest-paths", "Bellman-Ford passes", "p5-bellman-ford", diff, trap="each pass relaxes the edges in the given order, so updates can chain within a pass",
              hint="Relax every edge in the listed order, once per pass.", expl=f"After {k} pass(es): " + ", ".join(f"{V[v]}={'∞' if d == float('inf') else d}" for v, d in enumerate(after)) + ".")
    opts = sorted({ans, str(full[t]), "∞", str(int(full[t]) + 2) if full[t] != float("inf") else "0"} - {ans})
    return mcq(m_, f"Directed graph, edges listed in the order they are relaxed in each pass: {emd(E, True)}. Bellman-Ford starts at A (distance 0, all others ∞). "
                   f"What is the distance estimate for {V[t]} after {k} pass(es)?", ans, (opts + ["1", "-1"])[:3], rng)


def bf(n, E, passes):
    d = [0] + [float("inf")] * (n - 1)
    for _ in range(passes):
        for a, b, w in E:
            if d[a] + w < d[b]:
                d[b] = d[a] + w
    return d


def kruskal(n, E):
    parent = list(range(n))

    def find(x):
        while parent[x] != x:
            x = parent[x]
        return x
    total, used = 0, []
    for a, b, w in sorted(E, key=lambda e: (e[2], e[0], e[1])):
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[ra] = rb
            total += w
            used.append((a, b, w))
    return total, used


def mst(rng, diff):
    n = rng.choice([5, 6, 7])
    E, _ = wgraph(rng, n, n + 4)
    total, used = kruskal(n, E)
    m_ = meta(W, "mst", "MST weight", "p5-mst-weight", diff, trap="skip any edge that would close a cycle", hint="Kruskal: take the cheapest edges that do not form a cycle.",
              expl="MST edges: " + emd(used) + f"; total {total}.")
    return nat(m_, f"Undirected weighted graph: {emd(E)}. What is the total weight of a minimum spanning tree?", total)


def prim(rng, diff):
    n = 6
    while True:
        E, adj = wgraph(rng, n, 9)
        inT, order, tie = {0}, [0], False
        while len(inT) < n:
            cand = sorted((w, b) for a, b, w in E for a, b in ((a, b), (b, a)) if a in inT and b not in inT)
            tie |= len(cand) > 1 and cand[0][0] == cand[1][0] and cand[0][1] != cand[1][1]
            inT.add(cand[0][1])
            order.append(cand[0][1])
        if not tie:
            break
    good = " ".join(V[v] for v in order)
    wrong = set()
    while len(wrong) < 3:
        p = order[1:]
        i = rng.randrange(len(p) - 1)
        p[i], p[i + 1] = p[i + 1], p[i]
        wrong.add(" ".join(V[v] for v in [0] + p))
    m_ = meta(W, "mst", "Prim's order", "p5-prim-order", diff, hint="Prim: repeatedly add the cheapest edge leaving the current tree.", expl=f"Prim adds vertices in order {good}.")
    return mcq(m_, f"Undirected weighted graph: {emd(E)}. In which order does Prim's algorithm starting at A add vertices?",
               good, sorted(wrong), rng)


def floyd(rng, diff):
    n = 4
    while True:
        pairs = [(a, b) for a in range(n) for b in range(n) if a != b]
        E = [(a, b, rng.randint(1, 9)) for a, b in rng.sample(pairs, 7)]
        D = [[0 if i == j else float("inf") for j in range(n)] for i in range(n)]
        for a, b, w in E:
            D[a][b] = w
        direct = [row[:] for row in D]
        for k in range(n):
            for i in range(n):
                for j in range(n):
                    D[i][j] = min(D[i][j], D[i][k] + D[k][j])
        cells = [(i, j) for i in range(n) for j in range(n) if i != j and D[i][j] < direct[i][j]]
        if cells and all(D[i][j] < float("inf") for i in range(n) for j in range(n)):
            break
    i, j = rng.choice(cells)
    m_ = meta(W, "shortest-paths", "all-pairs shortest paths", "p5-floyd", diff, trap="the direct edge is not the answer when a detour through other vertices is cheaper",
              hint="Floyd-Warshall: allow each vertex in turn as an intermediate.", expl=f"d({V[i]}, {V[j]}) = {D[i][j]} (direct edge: {'none' if direct[i][j] == float('inf') else direct[i][j]}).")
    return nat(m_, f"Directed weighted graph: {emd(E, True)}. After Floyd-Warshall, what is the shortest distance from {V[i]} to {V[j]}?", D[i][j])


THEORY = [
    ("Dijkstra's algorithm can give wrong answers when some edge weights are negative.", True, "A finalised vertex may later get a shorter path."),
    ("Bellman-Ford can detect a negative cycle reachable from the source.", True, "A further improvement after n − 1 passes signals one."),
    ("Floyd-Warshall computes all-pairs shortest paths in O(n³) time.", True, "Three nested loops."),
    ("If all edge weights are distinct, the minimum spanning tree is unique.", True, "The cut property picks a unique edge each time."),
    ("The minimum-weight edge of a graph might not be in any MST.", False, "The lightest edge is always in some MST (cut property)."),
    ("Prim's algorithm requires the graph to be a DAG.", False, "It works on connected undirected graphs."),
]


def comp_group(rng):
    n = 6
    E, adj = wgraph(rng, n, 9)
    dist, order = dijkstra(adj, 0)
    total, _ = kruskal(n, E)
    t = order[-1]
    pm = meta(W, "shortest-paths", "one weighted graph", "p5-comp-graph", "medium", hint="Run Dijkstra and Kruskal.", expl="Computed by running both algorithms.")
    shared = f"Undirected weighted graph: {emd(E)}."
    c1 = nat(meta(W, "shortest-paths", "Dijkstra distances", "p5-comp-graph-a", "medium", hint="Dijkstra from A.", expl=f"d(A, {V[t]}) = {dist[t]}."),
             f"What is the shortest distance from A to {V[t]}?", dist[t])
    c2 = mcq_fixed(meta(W, "shortest-paths", "Dijkstra visit order", "p5-comp-graph-b", "easy", hint="The largest distance is finalised last.", expl=f"{V[t]} is finalised last."),
                   "Which vertex does Dijkstra from A finalise last?", [V[v] for v in range(1, n)], V[t])
    c3 = nat(meta(W, "mst", "MST weight", "p5-comp-graph-c", "medium", trap="a shortest-path tree is not an MST", hint="Kruskal.", expl=f"MST weight {total}."),
             "What is the weight of a minimum spanning tree?", total)
    return comprehension(pm, shared, [c1, c2, c3])


def generate(rng: random.Random) -> list[dict]:
    wk.used.clear()
    items = [dij_q(rng, "medium", "order"), dij_q(rng, "medium", "dist"), dij_q(rng, "hard", "dist"), bellman(rng, "hard"), bellman(rng, "hard"), mst(rng, "easy"), mst(rng, "medium"),
             prim(rng, "medium"), prim(rng, "hard"), floyd(rng, "medium"), floyd(rng, "hard"), wk.theory_pq(rng, "easy", THEORY, "shortest-paths", "shortest path and MST facts", "p5-theory-pq"),
             wk.theory_pq(rng, "medium", THEORY, "mst", "shortest path and MST facts", "p5-theory-pq")]
    return items + comp_group(rng)
