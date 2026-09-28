"""DBMS Week 9: Indexing and hashing (official title).

Derived sub-topics: ordered indices (dense, sparse, multilevel) | B+ tree node capacity, occupancy and height |
static hashing and overflow | extendible hashing | bitmap indices.
Every answer is computed from parameters in the stem. Conventions that differ between textbooks (node layout,
which hash bits are used) are stated in the stem so there is exactly one intended answer.
"""
from __future__ import annotations

import math
import random

from scripts.gen.lib import comprehension, mcq, mcq_fixed, msq, nat
from scripts.gen.dbms._util import PQ_OPTIONS, meta, truth_label

W = 9
KNOW = "independent_solve_match"
_USED: list = []


def as_mcq(m, stem, val, rng):
    """Same item as a single-correct MCQ with near-miss distractors (off-by-one is the classic slip here)."""
    wrong = [v for v in (val - 1, val + 1, val + 2, val - 2) if v >= 0 and v != val][:3]
    return mcq(m, stem, f"${val}$", [f"${v}$" for v in wrong], rng)


def fanout(B, K, P):
    """Largest n with n pointers and n - 1 keys in one block."""
    return (B + K) // (P + K)


def level_sizes(leaves, n):
    out = []
    x = leaves
    while x > 1:
        x = math.ceil(x / n)
        out.append(x)
    return out


def bplus_order(rng, diff):
    B = rng.choice([512, 1024, 2048, 4096])
    K = rng.choice([8, 10, 12, 16, 20])
    P = rng.choice([4, 6, 8])
    n = fanout(B, K, P)
    m = meta(W, "bplus-trees", "B+ tree node capacity", "dw9-bplus-order", diff, trap="an internal node has one more pointer than keys",
             hint="Largest n with $nP + (n-1)K \\le B$.", expl=f"n·{P} + (n-1)·{K} ≤ {B} gives n ≤ ({B}+{K})/({P}+{K}), so n = {n}.")
    return nat(m, f"A B+ tree node occupies one {B}-byte block. A search key takes {K} bytes and a pointer {P} bytes. An internal node holds $n$ pointers and $n-1$ keys. "
                  f"What is the largest possible $n$?", n)


def leaf_capacity(rng, diff):
    B = rng.choice([1024, 2048, 4096])
    K = rng.choice([8, 12, 16])
    RP = rng.choice([6, 8, 10])
    P = rng.choice([4, 6, 8])
    mleaf = (B - P) // (K + RP)
    m = meta(W, "bplus-trees", "B+ tree leaf capacity", "dw9-leaf-capacity", diff, trap="remember the one next-leaf pointer",
             hint="$m(K + R) + P \\le B$.", expl=f"m·({K}+{RP}) + {P} ≤ {B}, so m = floor(({B}-{P})/{K + RP}) = {mleaf}.")
    return nat(m, f"A B+ tree leaf occupies one {B}-byte block and holds $m$ (key, record pointer) pairs plus one pointer to the next leaf. "
                  f"A key is {K} bytes, a record pointer {RP} bytes and a block pointer {P} bytes. What is the largest possible $m$?", mleaf)


def min_levels(N, n):
    leaves = math.ceil(N / (n - 1))
    levels, nodes = 1, leaves
    while nodes > 1:
        nodes = math.ceil(nodes / n)
        levels += 1
    return levels, leaves


def bplus_height(rng, diff):
    n = rng.choice([5, 10, 20, 50, 100, 200])
    N = rng.choice([1000, 5000, 20000, 100000, 1000000])
    lv, leaves = min_levels(N, n)
    if lv < 2:
        return bplus_height(rng, diff)
    m = meta(W, "bplus-trees", "B+ tree height", "dw9-bplus-height", diff, trap="leaves hold n - 1 keys but internal nodes have n children",
             hint="Fill every node: count leaves, then keep dividing by the fan-out until one root remains.",
             expl=f"{N:,} keys / {n - 1} per leaf = {leaves:,} leaves; dividing by {n} per level until one node remains gives {lv} levels in total.")
    ask = as_mcq if diff == "hard" else (lambda m_, st_, v_, r_: nat(m_, st_, v_))
    return ask(m, f"A B+ tree has order $n = {n}$: each internal node has at most {n} children and each leaf holds at most {n - 1} keys. "
                  f"It indexes {N:,} distinct keys and **every node is completely full** (the last node on a level may be partly full). How many levels does the tree have, counting the leaf level?", lv, rng)


def occupancy(rng, diff):
    n = rng.choice([4, 5, 6, 7, 9, 10, 11])
    ask = rng.choice(["internal", "leaf"])
    val = math.ceil(n / 2) if ask == "internal" else math.ceil((n - 1) / 2)
    m = meta(W, "bplus-trees", "minimum node occupancy", "dw9-occupancy", diff, trap="internal nodes are counted in pointers, leaves in keys",
             hint="Non-root internal node: at least $\\lceil n/2 \\rceil$ children. Leaf: at least $\\lceil (n-1)/2 \\rceil$ keys.",
             expl=f"{'ceil(' + str(n) + '/2)' if ask == 'internal' else 'ceil(' + str(n - 1) + '/2)'} = {val}.")
    what = "children (pointers) that a non-root internal node must have" if ask == "internal" else "keys that a non-root leaf must hold"
    return as_mcq(m, f"In a B+ tree of order $n = {n}$ (at most {n} pointers per internal node, at most {n - 1} keys per leaf), what is the minimum number of {what}?", val, rng)


def index_size(rng, diff, kind):
    N = rng.choice([30000, 60000, 100000, 250000])
    r = rng.choice([100, 150, 200, 250])
    B = rng.choice([2048, 4096])
    K, P = rng.choice([(8, 6), (10, 6), (12, 8), (16, 8)])
    bf = B // r
    data_blocks = math.ceil(N / bf)
    epb = B // (K + P)
    entries = N if kind == "dense" else data_blocks
    iblocks = math.ceil(entries / epb)
    m = meta(W, "ordered-indices", f"{kind} index size", f"dw9-{kind}-index", diff, trap="a sparse index has one entry per data BLOCK" if kind == "sparse" else "a dense index has one entry per RECORD",
             hint="Entries: one per record (dense) or one per data block (sparse). Index blocks = ceil(entries / floor(B / (K + P))).",
             expl=f"{data_blocks} data blocks; {entries} entries; {epb} entries per index block; ceil({entries}/{epb}) = {iblocks}.")
    return nat(m, f"A file of {N:,} records ({r} bytes each) is sorted on key $A$ and stored in {B}-byte blocks (records do not span blocks). "
                  f"A {'dense' if kind == 'dense' else 'sparse (one entry per data block)'} primary index on $A$ uses entries of a {K}-byte key and a {P}-byte pointer. "
                  f"How many blocks does the (single-level) index occupy?", iblocks)


def multilevel(rng, diff):
    N = rng.choice([100000, 500000, 1000000, 2000000])
    epb = rng.choice([50, 100, 128, 200])
    levels, e = 0, N
    while e > 1:
        e = math.ceil(e / epb)
        levels += 1
    m = meta(W, "ordered-indices", "multilevel index", "dw9-multilevel", diff, trap="stop when a level fits in ONE block",
             hint="Each level indexes the blocks of the level below: keep dividing by the entries per block.", expl=f"Dividing {N:,} by {epb} repeatedly reaches 1 block after {levels} levels.")
    return as_mcq(m, f"A dense index has {N:,} entries and {epb} entries fit in one block. A multilevel index is built on it, each level indexing the blocks of the level below, "
                  f"until the top level fits in one block. How many levels does the whole index have (counting the dense level itself)?", levels, rng)


def static_hash(rng, diff):
    mb = rng.choice([5, 7, 8])
    cap = rng.choice([2, 3])
    keys = rng.sample(range(10, 99), rng.choice([9, 10, 11]))
    buckets = [0] * mb
    for k in keys:
        buckets[k % mb] += 1
    over = sum(max(0, b - cap) for b in buckets)
    if over == 0:
        return static_hash(rng, diff)
    m = meta(W, "hashing", "static hashing and overflow", "dw9-static-hash", diff, trap="count the records that do not fit, not the buckets that overflow",
             hint=f"Bucket = k mod {mb}; each bucket holds {cap} records, the rest go to overflow.",
             expl="Bucket sizes " + str(buckets) + f"; overflow records {over}.")
    return nat(m, f"Keys {', '.join(map(str, keys))} are inserted into a static hash file with {mb} buckets, $h(k) = k \\bmod {mb}$, and room for {cap} records per bucket. "
                  f"How many records end up in overflow blocks?", over)


def extendible(rng, diff):
    cap = 2
    for _ in range(200):
        keys = rng.sample(range(1, 64), rng.choice([6, 7, 8]))
        gd, dirs, buckets = extendible_sim(keys, cap)
        if 2 <= gd <= 4:
            break
    ask = rng.choice(["global", "buckets"])
    val = gd if ask == "global" else buckets
    m = meta(W, "hashing", "extendible hashing", "dw9-extendible", diff, trap="a split may need several doublings if all keys share the new bit",
             hint="On overflow: if local depth = global depth, double the directory; split the bucket on the next bit; repeat while it still overflows.",
             expl=f"After all inserts the global depth is {gd} and there are {buckets} buckets.")
    q = "global depth" if ask == "global" else "number of distinct buckets"
    return nat(m, f"Extendible hashing uses the **low-order bits** of the key's binary value (i.e. $k \\bmod 2^d$ for depth $d$), buckets hold {cap} keys, and the directory starts with global depth 0 "
                  f"(one bucket). Keys are inserted in the order {', '.join(map(str, keys))}. What is the {q} at the end?", val)


def extendible_sim(keys, cap):
    gd = 0
    buckets = [{"d": 0, "keys": []}]
    directory = [0]
    for k in keys:
        while True:
            b = buckets[directory[k % (2 ** gd)]]
            if len(b["keys"]) < cap:
                b["keys"].append(k)
                break
            if b["d"] == gd:
                directory = directory + directory
                gd += 1
            bi = buckets.index(b)
            nb = {"d": b["d"] + 1, "keys": []}
            b["d"] += 1
            buckets.append(nb)
            ni = len(buckets) - 1
            for i in range(len(directory)):
                if directory[i] == bi and (i >> (b["d"] - 1)) & 1:
                    directory[i] = ni
            old = b["keys"]
            b["keys"] = []
            for x in old:
                buckets[directory[x % (2 ** gd)]]["keys"].append(x)
    return gd, directory, len(buckets)


def bitmap(rng, diff):
    rows = [(rng.choice(["M", "F"]), rng.choice(["L1", "L2", "L3"])) for _ in range(rng.choice([8, 10]))]
    g, l = rng.choice(["M", "F"]), rng.choice(["L1", "L2", "L3"])
    bg = "".join("1" if r[0] == g else "0" for r in rows)
    bl = "".join("1" if r[1] == l else "0" for r in rows)
    both = sum(1 for a, b in zip(bg, bl) if a == b == "1")
    m = meta(W, "bitmap-indices", "bitmap indices", "dw9-bitmap", diff, hint="AND the two bitmaps and count the 1s.", expl=f"{bg} AND {bl} has {both} ones.")
    table = "| row | gender | level |\n|---|---|---|\n" + "\n".join(f"| {i} | {a} | {b} |" for i, (a, b) in enumerate(rows))
    return nat(m, f"{table}\n\nUsing bitmap indices on `gender` and `level`, how many 1 bits are in (bitmap for gender = {g}) AND (bitmap for level = {l})?", both)


THEORY = [
    ("A secondary index must be dense.", True, "The file is not sorted on that key, so every record needs an entry."),
    ("A sparse index can be used only if the file is sorted on the search key.", True, "Sparse entries rely on the sort order."),
    ("A file can have several clustering (primary) indices on different attributes.", False, "Records can be sorted in only one order."),
    ("All leaves of a B+ tree are at the same depth.", True, "B+ trees are balanced."),
    ("In a B+ tree, the leaves are linked so that range queries can scan them in order.", True, "That is the next-leaf pointer."),
    ("Hash indices are well suited to range queries such as `salary BETWEEN 20000 AND 30000`.", False, "Hashing destroys order; B+ trees suit ranges."),
    ("Extendible hashing never needs to double its directory.", False, "Splitting a bucket whose local depth equals the global depth doubles it."),
    ("A B+ tree internal node may contain a key value that no longer appears in any leaf after a deletion.", True, "Deleting from a leaf need not update separator keys above."),
]


def theory_pq(rng, diff):
    free = [s for s in THEORY if s not in _USED]
    combos = [(a, b) for a in (True, False) for b in (True, False)
              if sum(s[1] == a for s in free) >= 1 and sum(s[1] == b for s in free) >= (2 if a == b else 1)]
    want = rng.choice(combos)
    p = rng.choice([s for s in free if s[1] == want[0]])
    q = rng.choice([s for s in free if s[1] == want[1] and s is not p])
    _USED.extend([p, q])
    m = meta(W, "ordered-indices", "index facts", "dw9-theory-pq", diff, source=KNOW, hint="One counterexample makes a statement false.",
             expl=f"P is {'true' if p[1] else 'false'}: {p[2]} Q is {'true' if q[1] else 'false'}: {q[2]}")
    return mcq_fixed(m, f"- P: {p[0]}\n- Q: {q[0]}\n\nWhich option is correct?", PQ_OPTIONS, truth_label(p[1], q[1]))


def comp_group(rng):
    B = rng.choice([1024, 2048, 4096])
    K = rng.choice([8, 12, 16])
    P = 8
    n = fanout(B, K, P)
    N = rng.choice([100000, 1000000, 5000000])
    lv, leaves = min_levels(N, n)
    pm = meta(W, "bplus-trees", "sizing a B+ tree", "dw9-comp-idx", "medium", hint="Capacity first, then height.", expl="Computed from the stated sizes.")
    shared = (f"A B+ tree index is built on a {K}-byte key. Every node is one {B}-byte block; a pointer is {P} bytes. "
              f"An internal node holds $n$ pointers and $n - 1$ keys; a leaf holds $n - 1$ (key, pointer) pairs and one next-leaf pointer (so both kinds of node have the same $n$). "
              f"The file has {N:,} distinct keys.")
    c1 = nat(meta(W, "bplus-trees", "B+ tree node capacity", "dw9-comp-idx-a", "easy", hint="$nP + (n-1)K \\le B$.",
                  expl=f"n·{P} + (n-1)·{K} ≤ {B} gives n ≤ ({B} + {K})/({P} + {K}) = {(B + K) / (P + K):g}, so n = {n}."), "What is the largest $n$?", n)
    c2 = nat(meta(W, "bplus-trees", "B+ tree height", "dw9-comp-idx-b", "medium", hint="Leaves = ceil(N/(n-1)), then divide by n per level.",
                  expl=f"ceil({N:,}/{n - 1}) = {leaves:,} leaves; then " + " → ".join(f"{x:,}" for x in level_sizes(leaves, n)) + f" nodes per level up to the root: {lv} levels."),
             "If every node is completely full, how many levels does the tree have (counting the leaves)?", lv)
    c3 = nat(meta(W, "bplus-trees", "B+ tree search cost", "dw9-comp-idx-c", "medium", trap="add one access for the record itself",
                  hint="One block read per level, then one for the data record.", expl=f"{lv} index levels + 1 data block = {lv + 1}."),
             "For this tree with every node full and no node cached in memory, how many block reads does an equality search need to fetch the record (index plus data)?", lv + 1)
    return comprehension(pm, shared, [c1, c2, c3])


def generate(rng: random.Random) -> list[dict]:
    _USED.clear()
    items = [
        bplus_order(rng, "easy"), leaf_capacity(rng, "medium"), bplus_height(rng, "medium"), bplus_height(rng, "hard"), occupancy(rng, "easy"),
        index_size(rng, "medium", "dense"), index_size(rng, "medium", "sparse"), multilevel(rng, "hard"),
        static_hash(rng, "medium"), extendible(rng, "hard"), bitmap(rng, "easy"),
        theory_pq(rng, "medium"), theory_pq(rng, "easy"), theory_pq(rng, "hard"),
    ]
    items += comp_group(rng)
    return items
