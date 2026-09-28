"""PDSA Week 4: Graph algorithms (official title): BFS, DFS, DAGs.
Radar: counting facts (nodes for m edges, handshake, max directed edges), BFS levels/tree, DFS, topological sort.
Answers come from running BFS/DFS/topological enumeration on the generated graphs (neighbours in increasing order)."""
from __future__ import annotations

import itertools
import math
import random
from collections import deque

from scripts.gen.lib import comprehension, mcq, mcq_fixed, msq, nat
from scripts.gen.pdsa._util import KNOW, Week, meta, near

W = 4
wk = Week(W)


def rand_graph(rng, n, m, directed=False, connected=True):
    while True:
        pairs = [(a, b) for a in range(n) for b in range(n) if a != b and (directed or a < b)]
        E = sorted(rng.sample(pairs, m))
        adj = {v: sorted({b for a, b in E if a == v} | ({a for a, b in E if b == v} if not directed else set())) for v in range(n)}
        if not connected or len(bfs(adj, 0)[0]) == n:
            return E, adj


def bfs(adj, s):
    order, level, q = [s], {s: 0}, deque([s])
    while q:
        u = q.popleft()
        for v in adj[u]:
            if v not in level:
                level[v] = level[u] + 1
                order.append(v)
                q.append(v)
    return order, level


def dfs(adj, s):
    seen, order = set(), []

    def go(u):
        seen.add(u)
        order.append(u)
        for v in adj[u]:
            if v not in seen:
                go(v)
    go(s)
    return order


def edges_md(E, directed=False) -> str:
    return ", ".join(f"{a}{'→' if directed else '–'}{b}" for a, b in E)


def graph_count(rng, diff):
    kind = wk.draw(rng, ["max-nodes", "min-nodes", "handshake", "directed-max", "tree-edges"])
    if kind == "max-nodes":
        m = rng.choice([45, 99, 666, 990])
        val, q, why = m + 1, f"A connected undirected graph has {m} edges. What is the maximum number of vertices it can have?", f"A tree on n vertices has n − 1 edges, so n ≤ {m} + 1."
    elif kind == "min-nodes":
        m = rng.choice([20, 45, 50, 100])
        val = next(n for n in range(1, 200) if n * (n - 1) // 2 >= m)
        q, why = f"A simple undirected graph has {m} edges. What is the minimum number of vertices it can have?", f"Need n(n−1)/2 ≥ {m}: n = {val}."
    elif kind == "handshake":
        degs = [rng.randint(1, 6) for _ in range(rng.randint(6, 9))]
        if sum(degs) % 2:
            degs[0] += 1
        val, q, why = sum(degs) // 2, f"The degrees of the vertices of an undirected graph are {', '.join(map(str, degs))}. How many edges does it have?", f"Sum of degrees {sum(degs)} = 2|E|."
    elif kind == "directed-max":
        n = rng.choice([6, 8, 10, 12])
        val, q, why = n * (n - 1), f"What is the maximum number of edges in a simple directed graph (no self-loops) on {n} vertices?", f"{n}·{n - 1} ordered pairs."
    else:
        n = rng.choice([10, 25, 40])
        c = rng.randint(2, 5)
        val, q, why = n - c, f"A forest (acyclic undirected graph) has {n} vertices and {c} connected components. How many edges does it have?", f"Each tree on k vertices has k − 1 edges: {n} − {c}."
    m_ = meta(W, "graph-basics", "graph counting facts", "p4-graph-count", diff, hint="Use n − 1 edges for a tree, n(n−1)/2 for a complete graph, and the handshake lemma.", expl=why)
    return nat(m_, q, val)


def bfs_q(rng, diff, ask):
    n = rng.choice([6, 7, 8])
    E, adj = rand_graph(rng, n, n + rng.randint(1, 3))
    order, level = bfs(adj, 0)
    if ask == "order":
        good = " ".join(map(str, order))
        dfo = " ".join(map(str, dfs(adj, 0)))
        wrong = {dfo} - {good}
        while len(wrong) < 3:
            p = order[1:]
            rng.shuffle(p)
            cand = " ".join(map(str, [0] + p))
            if cand != good:
                wrong.add(cand)
        m_ = meta(W, "bfs-dfs", "BFS order", "p4-bfs-order", diff, trap="BFS finishes a whole level before going deeper (that is not DFS order)",
                  hint="Use a queue; visit neighbours in increasing order.", expl=f"BFS order: {good}.")
        return mcq(m_, f"Undirected graph on vertices 0–{n - 1} with edges {edges_md(E)}. BFS starts at 0 and visits neighbours in increasing order. In which order are vertices visited?",
                   good, sorted(wrong)[:3], rng)
    v = max(level, key=lambda x: (level[x], x))
    m_ = meta(W, "bfs-dfs", "BFS levels", "p4-bfs-level", diff, hint="BFS level = fewest edges from the start.", expl=f"Levels: " + ", ".join(f"{k}:{level[k]}" for k in sorted(level)) + ".")
    return nat(m_, f"Undirected graph on vertices 0–{n - 1} with edges {edges_md(E)}. What is the length (in edges) of the shortest path from 0 to {v}?", level[v])


def dfs_q(rng, diff):
    n = rng.choice([6, 7])
    E, adj = rand_graph(rng, n, n + 2)
    order = dfs(adj, 0)
    good = " ".join(map(str, order))
    wrong = {" ".join(map(str, bfs(adj, 0)[0]))} - {good}
    while len(wrong) < 3:
        p = order[1:]
        rng.shuffle(p)
        c = " ".join(map(str, [0] + p))
        if c != good:
            wrong.add(c)
    m_ = meta(W, "bfs-dfs", "DFS order", "p4-dfs-order", diff, trap="DFS goes as deep as possible before backtracking",
              hint="Recursive DFS from 0, neighbours in increasing order.", expl=f"DFS (preorder): {good}.")
    return mcq(m_, f"Undirected graph on vertices 0–{n - 1} with edges {edges_md(E)}. DFS starts at 0 and explores neighbours in increasing order. In which order are vertices first visited?",
               good, sorted(wrong)[:3], rng)


def rand_dag(rng, n, m):
    perm = list(range(n))
    rng.shuffle(perm)
    pairs = [(perm[i], perm[j]) for i in range(n) for j in range(i + 1, n)]
    return sorted(rng.sample(pairs, m))


def topo_orders(n, E):
    return [p for p in itertools.permutations(range(n)) if all(p.index(a) < p.index(b) for a, b in E)]


def topo(rng, diff, ask):
    for _ in range(200):
        n = rng.choice([5, 6])
        E = rand_dag(rng, n, n + rng.randint(0, 2))
        T = topo_orders(n, E)
        if 2 <= len(T) <= 40:
            break
    if ask == "count":
        m_ = meta(W, "dag-toposort", "number of topological orders", "p4-toposort", diff, trap="count every order that respects all edges",
                  hint="Repeatedly pick any vertex with in-degree 0; count the branches.", expl=f"{len(T)} topological orders.")
        return nat(m_, f"DAG on vertices 0–{n - 1} with edges {edges_md(E, True)}. How many topological orderings does it have?", len(T))
    good = rng.sample(T, min(2, len(T)))
    bad = []
    while len(bad) < 4 - len(good):
        p = list(range(n))
        rng.shuffle(p)
        if tuple(p) not in T and p not in bad:
            bad.append(p)
    m_ = meta(W, "dag-toposort", "valid topological orders", "p4-toposort-msq", diff, hint="Every edge u→v needs u before v.", expl=f"Valid: {'; '.join(' '.join(map(str, g)) for g in good)}.")
    return msq(m_, f"DAG on vertices 0–{n - 1} with edges {edges_md(E, True)}. Select all valid topological orderings.",
               [(" ".join(map(str, g)), True) for g in good] + [(" ".join(map(str, b)), False) for b in bad], rng)


def longest_dag(rng, diff):
    n = 7
    E = rand_dag(rng, n, 10)
    order = next(iter(topo_orders(n, E)))
    L = {v: 0 for v in range(n)}
    for u in order:
        for a, b in E:
            if a == u:
                L[b] = max(L[b], L[u] + 1)
    val = max(L.values())
    m_ = meta(W, "dag-toposort", "longest path in a DAG", "p4-longest-dag", diff, hint="Process vertices in topological order: L(v) = 1 + max L(u) over edges u→v.",
              expl=f"Longest path has {val} edges.")
    return nat(m_, f"DAG on vertices 0–{n - 1} with edges {edges_md(E, True)}. How many edges are on the longest path?", val)


def components(rng, diff):
    n = rng.choice([8, 9, 10])
    E, adj = rand_graph(rng, n, n - rng.randint(2, 4), connected=False)
    seen, c = set(), 0
    for v in range(n):
        if v not in seen:
            c += 1
            seen |= set(bfs(adj, v)[0])
    m_ = meta(W, "bfs-dfs", "connected components", "p4-components", diff, trap="isolated vertices are components too", hint="Run BFS from each unvisited vertex.", expl=f"{c} components.")
    return nat(m_, f"Undirected graph on vertices 0–{n - 1} with edges {edges_md(E)}. How many connected components does it have?", c)


THEORY = [
    ("BFS on an adjacency list runs in O(n + m) time.", True, "Each vertex and edge is handled a constant number of times."),
    ("A directed graph has a topological ordering if and only if it has no directed cycle.", True, "That characterises DAGs."),
    ("BFS from s finds shortest paths in number of edges from s.", True, "Levels are distances."),
    ("Every DAG has exactly one topological ordering.", False, "Independent vertices can be ordered either way."),
    ("DFS finds shortest paths in unweighted graphs.", False, "BFS does."),
    ("An adjacency matrix uses O(n²) space even for a sparse graph.", True, "It stores every pair."),
]


def comp_group(rng):
    n = 7
    E, adj = rand_graph(rng, n, 9)
    order, level = bfs(adj, 0)
    far = max(level.values())
    deg = max(len(adj[v]) for v in adj)
    pm = meta(W, "bfs-dfs", "one graph, three questions", "p4-comp-graph", "medium", hint="Draw the graph first.", expl="Computed by running BFS.")
    shared = f"Undirected graph on vertices 0–{n - 1} with edges {edges_md(E)}."
    c1 = nat(meta(W, "graph-basics", "degrees", "p4-comp-graph-a", "easy", hint="Count neighbours.", expl=f"Maximum degree {deg}."), "What is the maximum degree?", deg)
    c2 = nat(meta(W, "bfs-dfs", "BFS levels", "p4-comp-graph-b", "medium", hint="Largest BFS level from 0.", expl=f"Deepest BFS level {far}."), "How many levels below 0 does the BFS tree from 0 have?", far)
    c3 = nat(meta(W, "graph-basics", "BFS tree edges", "p4-comp-graph-c", "medium", trap="a BFS tree of a connected graph has n − 1 edges", hint="Edges not in the BFS tree = m − (n − 1).",
                  expl=f"{len(E)} − {n - 1} = {len(E) - n + 1}."), "How many edges of the graph are NOT in the BFS tree from 0?", len(E) - n + 1)
    return comprehension(pm, shared, [c1, c2, c3])


def generate(rng: random.Random) -> list[dict]:
    wk.used.clear()
    items = [graph_count(rng, "easy"), graph_count(rng, "medium"), graph_count(rng, "medium"), bfs_q(rng, "medium", "order"), bfs_q(rng, "easy", "level"), dfs_q(rng, "medium"),
             topo(rng, "hard", "count"), topo(rng, "medium", "msq"), longest_dag(rng, "hard"), components(rng, "easy"),
             wk.theory_pq(rng, "easy", THEORY, "bfs-dfs", "graph facts", "p4-theory-pq"), wk.theory_pq(rng, "medium", THEORY, "dag-toposort", "graph facts", "p4-theory-pq")]
    return items + comp_group(rng)
