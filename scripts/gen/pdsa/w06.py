"""PDSA Week 6: Union-find, priority queues/heaps, binary search trees (official title).
Radar: heap after delete-min + insert, heap index arithmetic, "which key was inserted last", counting trees,
BST depth after insertions. Answers come from simulating heapq / union-find / BST insertion."""
from __future__ import annotations

import heapq
import math
import random

from scripts.gen.lib import comprehension, mcq, mcq_fixed, msq, nat
from scripts.gen.pdsa._util import KNOW, Week, code_md, meta, near, run_py

W = 6
wk = Week(W)


def heap_ops(rng, diff):
    A = rng.sample(range(5, 90), 7)
    code = f"""import heapq
H = []
for x in {A}:
    heapq.heappush(H, x)
heapq.heappop(H)
heapq.heappush(H, {rng.randint(1, 95)})
print(H)"""
    out = run_py(code).strip()
    H = eval(out)
    ask = rng.choice(["last", "root2"])
    if ask == "last":
        val, q = H[-1], "What is the last element of the printed list?"
    else:
        val, q = H[1], "What is the element at index 1 of the printed list?"
    m_ = meta(W, "heaps", "heap after delete-min and insert", "p6-heap-ops", diff, trap="delete-min moves the last leaf to the root and sifts it down",
              hint="Build the heap by pushes, then pop the root (last leaf to the top, sift down), then push (append, sift up).", expl=f"The program prints {out}.")
    return nat(m_, f"{code_md(code)}\n\n{q}", val)


def heap_index(rng, diff):
    kind = wk.draw(rng, ["parent", "left", "right", "height", "leaves"])
    if kind in ("parent", "left", "right"):
        i = rng.randint(5, 60)
        val = {"parent": (i - 1) // 2, "left": 2 * i + 1, "right": 2 * i + 2}[kind]
        q = f"A min-heap is stored in a 0-indexed array. What is the index of the {kind} {'of' if kind == 'parent' else 'child of'} the node at index {i}?"
        why = {"parent": f"({i} − 1) // 2 = {val}", "left": f"2·{i} + 1 = {val}", "right": f"2·{i} + 2 = {val}"}[kind]
    elif kind == "height":
        n = rng.choice([20, 50, 100, 1000])
        val = int(math.floor(math.log2(n)))
        q, why = f"What is the height (edges on the longest root-to-leaf path) of a binary heap with {n} nodes?", f"floor(log2 {n}) = {val}."
    else:
        n = rng.choice([15, 20, 37, 100])
        val = n - n // 2
        q, why = f"How many leaves does a binary heap with {n} nodes have?", f"Nodes at indices ⌊n/2⌋ … n − 1 are leaves: {n} − {n // 2} = {val}."
    m_ = meta(W, "heaps", "heap index arithmetic", "p6-heap-index", diff, trap="0-indexed: children at 2i+1 and 2i+2, parent at (i−1)//2", hint="Use the array layout of a complete binary tree.", expl=why)
    return nat(m_, q, val)


def heap_last(rng, diff):
    """Which key could have been inserted last into this min-heap?"""
    for _ in range(300):
        A = rng.sample(range(1, 60), 7)
        H = []
        for x in A:
            heapq.heappush(H, x)
        cand = [k for k in H if _could_be_last(H, k)]
        if 1 <= len(cand) <= 3 and len(cand) < len(H) - 2:
            break
    others = rng.sample([x for x in H if x not in cand], 4 - min(2, len(cand)))
    shown = cand[:2]
    m_ = meta(W, "heaps", "which key was inserted last", "p6-heap-last", diff, trap="the last key sits on the path from the last leaf to the root",
              hint="Undo the last insertion: the key must lie on the path from the last position to the root.", expl=f"Possible last insertions: {', '.join(map(str, cand))}.")
    return msq(m_, f"The min-heap array (0-indexed) is {H}. Select all keys that could have been the most recently inserted one (no deletions happened).",
               [(str(x), x in cand) for x in shown + others], rng)


def _could_be_last(H, k):
    n = len(H)
    path, i = [], n - 1
    while True:
        path.append(i)
        if i == 0:
            break
        i = (i - 1) // 2
    if H.index(k) not in path:
        return False
    # k was last iff some heap of the other keys reproduces H when k is pushed
    rest = [x for x in H if x != k]
    import itertools
    for p in itertools.permutations(rest):
        G = list(p)
        if all(G[j] >= G[(j - 1) // 2] for j in range(1, len(G))):
            T = G[:]
            heapq.heappush(T, k)
            if T == H:
                return True
    return False


def uf_q(rng, diff):
    n = 8
    ops = [tuple(rng.sample(range(n), 2)) for _ in range(rng.randint(4, 6))]
    code = f"""parent = list(range({n}))
def find(x):
    while parent[x] != x:
        x = parent[x]
    return x
for a, b in {ops}:
    ra, rb = find(a), find(b)
    if ra != rb:
        parent[rb] = ra
print(len({{find(x) for x in range({n})}}))"""
    val = int(run_py(code))
    m_ = meta(W, "union-find", "components after unions", "p6-union-find", diff, trap="a union of two already-connected elements changes nothing",
              hint="Track the sets: each successful union merges two sets.", expl=f"{val} sets remain.")
    return nat(m_, f"{code_md(code)}\n\nWhat does this print?", val)


def tree_count(rng, diff):
    kind = wk.draw(rng, ["bst-shapes", "full-leaves", "min-height", "max-nodes"])
    if kind == "bst-shapes":
        n = rng.choice([3, 4, 5, 6])
        val = math.comb(2 * n, n) // (n + 1)
        q, why = f"How many structurally different binary search trees can store the keys 1, 2, …, {n}?", f"Catalan number C({n}) = {val}."
    elif kind == "full-leaves":
        i = rng.choice([10, 25, 49, 100])
        val = i + 1
        q, why = f"A full binary tree (every node has 0 or 2 children) has {i} internal nodes. How many leaves does it have?", f"Leaves = internal + 1 = {val}."
    elif kind == "min-height":
        n = rng.choice([15, 16, 31, 100, 500])
        val = math.ceil(math.log2(n + 1)) - 1
        q, why = f"What is the minimum possible height (edges on the longest root-to-leaf path) of a binary tree with {n} nodes?", f"⌈log2({n}+1)⌉ − 1 = {val}."
    else:
        h = rng.choice([3, 4, 5, 9])
        val = 2 ** (h + 1) - 1
        q, why = f"What is the maximum number of nodes in a binary tree of height {h} (height = edges on the longest root-to-leaf path)?", f"2^{h + 1} − 1 = {val}."
    m_ = meta(W, "bst", "counting trees", "p6-tree-count", diff, hint="Use the level-by-level node counts of a binary tree.", expl=why)
    return nat(m_, q, val)


def bst_insert(keys):
    root = None
    depth = {}
    kids = {}
    for k in keys:
        if root is None:
            root, depth[k] = k, 0
            continue
        cur = root
        while True:
            side = 0 if k < cur else 1
            nxt = kids.get((cur, side))
            if nxt is None:
                kids[(cur, side)] = k
                depth[k] = depth[cur] + 1
                break
            cur = nxt
    return root, depth, kids


def bst_depth(rng, diff):
    keys = rng.sample(range(1, 60), rng.randint(8, 10))
    _, depth, kids = bst_insert(keys)
    ask = rng.choice(["height", "leaves"])
    if ask == "height":
        val = max(depth.values())
        q, why = "What is the height of the resulting BST (edges on the longest root-to-leaf path)?", f"Height {val}."
    else:
        val = sum(1 for k in keys if (k, 0) not in kids and (k, 1) not in kids)
        q, why = "How many leaves does the resulting BST have?", f"{val} leaves."
    m_ = meta(W, "bst", "BST after insertions", "p6-bst-depth", diff, trap="the first key is the root; each key goes left if smaller, right if larger",
              hint="Insert the keys one by one from an empty tree.", expl=why + " Depths: " + ", ".join(f"{k}:{depth[k]}" for k in keys) + ".")
    return nat(m_, f"The keys {', '.join(map(str, keys))} are inserted in this order into an empty binary search tree. {q}", val)


def bst_traversal(rng, diff):
    keys = rng.sample(range(1, 50), 7)
    root, _, kids = bst_insert(keys)

    def pre(v):
        return [] if v is None else [v] + pre(kids.get((v, 0))) + pre(kids.get((v, 1)))

    def post(v):
        return [] if v is None else post(kids.get((v, 0))) + post(kids.get((v, 1))) + [v]
    p, po, ino = pre(root), post(root), sorted(keys)
    good = " ".join(map(str, po))
    wrong = {" ".join(map(str, p)), " ".join(map(str, ino)), " ".join(map(str, keys))} - {good}
    while len(wrong) < 3:
        x = po[:]
        i = rng.randrange(len(x) - 1)
        x[i], x[i + 1] = x[i + 1], x[i]
        wrong.add(" ".join(map(str, x)))
    m_ = meta(W, "bst", "BST traversals", "p6-bst-traversal", diff, trap="in-order of a BST is always sorted; post-order visits the root last",
              hint="Build the tree, then visit left subtree, right subtree, root.", expl=f"Post-order: {good}.")
    return mcq(m_, f"The keys {', '.join(map(str, keys))} are inserted in this order into an empty BST. What is its post-order traversal?", good, sorted(wrong)[:3], rng)


THEORY = [
    ("In a min-heap, the maximum element is always at a leaf.", True, "Every internal node is smaller than its children."),
    ("Building a heap from n elements bottom-up (heapify) takes O(n) time.", True, "Most nodes are near the bottom and sift down little."),
    ("Searching for an arbitrary key in a binary heap takes O(log n) time.", False, "A heap is not ordered for search: O(n)."),
    ("Union-find with union by rank and path compression makes operations nearly O(1) amortised.", True, "Inverse Ackermann."),
    ("Inserting keys into a BST in sorted order produces a tree of height n − 1.", True, "Every key goes to the right: a path."),
    ("The in-order traversal of any binary search tree lists the keys in sorted order.", True, "Left subtree < root < right subtree."),
    ("Deleting a node with two children from a BST replaces it with its in-order predecessor or successor.", True, "That keeps the order property."),
    ("Heap sort is a stable sort.", False, "Swaps with the root reorder equal keys."),
]


def comp_group(rng):
    keys = rng.sample(range(1, 50), 8)
    root, depth, kids = bst_insert(keys)
    h = max(depth.values())
    x = rng.choice([k for k in keys if k != root])
    mn = min(keys)
    pm = meta(W, "bst", "one BST, three questions", "p6-comp-bst", "medium", hint="Draw the tree first.", expl="Computed by inserting the keys.")
    shared = f"The keys {', '.join(map(str, keys))} are inserted in this order into an empty binary search tree."
    c1 = nat(meta(W, "bst", "BST after insertions", "p6-comp-bst-a", "medium", hint="Longest root-to-leaf path.", expl=f"Height {h}."), "What is the height (in edges)?", h)
    c2 = nat(meta(W, "bst", "BST search cost", "p6-comp-bst-b", "medium", hint="Count comparisons from the root.", expl=f"{x} is at depth {depth[x]}, so {depth[x] + 1} comparisons."),
             f"How many key comparisons does a successful search for {x} make (counting the comparison with {x} itself)?", depth[x] + 1)
    c3 = nat(meta(W, "bst", "BST minimum", "p6-comp-bst-c", "easy", trap="the minimum is the leftmost node (keep going left from the root), which need not be the deepest node", hint="Walk left from the root.",
                  expl=f"The minimum {mn} is at depth {depth[mn]}."), "At what depth (root = 0) is the minimum key?", depth[mn])
    return comprehension(pm, shared, [c1, c2, c3])


def generate(rng: random.Random) -> list[dict]:
    wk.used.clear()
    items = [heap_ops(rng, "medium"), heap_ops(rng, "hard"), heap_index(rng, "easy"), heap_index(rng, "medium"), heap_last(rng, "hard"), uf_q(rng, "medium"),
             tree_count(rng, "easy"), tree_count(rng, "medium"), bst_depth(rng, "medium"), bst_depth(rng, "hard"), bst_traversal(rng, "medium"),
             wk.theory_pq(rng, "easy", THEORY, "heaps", "heap and BST facts", "p6-theory-pq"), wk.theory_pq(rng, "medium", THEORY, "bst", "heap and BST facts", "p6-theory-pq")]
    return items + comp_group(rng)
