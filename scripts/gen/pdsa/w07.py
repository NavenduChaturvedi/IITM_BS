"""PDSA Week 7: Balanced search trees (AVL) and greedy algorithms (official title).
Radar: minimum nodes / maximum height of AVL trees, AVL insertion (root, rotations), Huffman total bits,
optimal merge pattern, minimum rooms, maximum meetings. Answers come from running the algorithms."""
from __future__ import annotations

import heapq
import random

from scripts.gen.lib import comprehension, mcq, mcq_fixed, msq, nat
from scripts.gen.pdsa._util import KNOW, Week, meta, near

W = 7
wk = Week(W)


def avl_min(h):
    a, b = 1, 2  # N(0), N(1)
    if h == 0:
        return 1
    for _ in range(h - 1):
        a, b = b, a + b + 1
    return b


def avl_count(rng, diff):
    kind = wk.draw(rng, ["min-nodes", "max-height"])
    if kind == "min-nodes":
        h = rng.randint(4, 8)
        val = avl_min(h)
        q, why = f"What is the minimum number of nodes in an AVL tree of height {h} (height = edges on the longest root-to-leaf path)?", f"N(h) = N(h−1) + N(h−2) + 1 with N(0)=1, N(1)=2 gives N({h}) = {val}."
    else:
        n = rng.choice([20, 33, 50, 100, 200])
        val = max(h for h in range(40) if avl_min(h) <= n)
        q, why = f"What is the maximum possible height (edges on the longest root-to-leaf path) of an AVL tree with {n} nodes?", f"The largest h with N(h) ≤ {n} is {val} (N({val}) = {avl_min(val)})."
    m_ = meta(W, "avl", "AVL size and height", "p7-avl-count", diff, trap="the sparsest AVL tree has subtrees of heights h−1 and h−2",
              hint="N(h) = N(h−1) + N(h−2) + 1.", expl=why)
    return nat(m_, q, val)


class _N:
    __slots__ = ("k", "l", "r", "h")

    def __init__(self, k):
        self.k, self.l, self.r, self.h = k, None, None, 0


def _h(t):
    return t.h if t else -1


def _fix(t):
    t.h = 1 + max(_h(t.l), _h(t.r))


def _rot_r(t):
    x = t.l
    t.l, x.r = x.r, t
    _fix(t)
    _fix(x)
    return x


def _rot_l(t):
    x = t.r
    t.r, x.l = x.l, t
    _fix(t)
    _fix(x)
    return x


def avl_insert(t, k, cnt):
    if t is None:
        return _N(k)
    if k < t.k:
        t.l = avl_insert(t.l, k, cnt)
    else:
        t.r = avl_insert(t.r, k, cnt)
    _fix(t)
    b = _h(t.l) - _h(t.r)
    if b > 1:
        if k > t.l.k:
            t.l = _rot_l(t.l)
            cnt[0] += 1
        cnt[0] += 1
        return _rot_r(t)
    if b < -1:
        if k < t.r.k:
            t.r = _rot_r(t.r)
            cnt[0] += 1
        cnt[0] += 1
        return _rot_l(t)
    return t


def avl_build(keys):
    t, cnt = None, [0]
    for k in keys:
        t = avl_insert(t, k, cnt)
    return t, cnt[0]


def avl_q(rng, diff, ask):
    keys = rng.sample(range(1, 60), rng.randint(6, 8))
    t, rots = avl_build(keys)
    if ask == "root":
        val, q = t.k, "Which key is at the root of the final AVL tree?"
        opts = [str(x) for x in rng.sample([k for k in keys if k != t.k], 3)]
        m_ = meta(W, "avl", "AVL insertion", "p7-avl-insert", diff, trap="rebalance at the lowest unbalanced ancestor after each insertion",
                  hint="Insert as in a BST, then rotate at the first node whose balance becomes ±2.", expl=f"Root {t.k}; {rots} single rotations in total (a double rotation counts as 2).")
        return mcq(m_, f"The keys {', '.join(map(str, keys))} are inserted in this order into an empty AVL tree. {q}", str(val), opts, rng)
    m_ = meta(W, "avl", "AVL insertion", "p7-avl-height", diff, hint="Rebalance after every insertion; the final tree is balanced.",
              expl=f"Final height {t.h}; root {t.k}.")
    return nat(m_, f"The keys {', '.join(map(str, keys))} are inserted in this order into an empty AVL tree. What is the height of the final tree (edges on the longest root-to-leaf path)?", t.h)


def huffman_cost(freqs):
    h = list(freqs)
    heapq.heapify(h)
    cost = 0
    while len(h) > 1:
        a, b = heapq.heappop(h), heapq.heappop(h)
        cost += a + b
        heapq.heappush(h, a + b)
    return cost


def huffman(rng, diff):
    k = rng.randint(5, 6)
    syms = "ABCDEF"[:k]
    freqs = rng.sample(range(2, 40), k)
    val = huffman_cost(freqs)
    m_ = meta(W, "greedy", "Huffman coding", "p7-huffman", diff, trap="total bits = sum of all merge costs (freq × code length)",
              hint="Repeatedly merge the two smallest frequencies.", expl=f"Sum of merge costs = {val}.")
    table = ", ".join(f"{s}: {f}" for s, f in zip(syms, freqs))
    return nat(m_, f"A message uses symbols with frequencies {table}. Using a Huffman code, how many bits does the encoded message take in total?", val)


def merge_pattern(rng, diff):
    sizes = rng.sample(range(5, 60), rng.randint(5, 6))
    val = huffman_cost(sizes)
    seq = 0
    acc = sizes[0]
    for s in sizes[1:]:
        acc += s
        seq += acc
    m_ = meta(W, "greedy", "optimal merge pattern", "p7-merge-pattern", diff, trap="merging in the given order is not optimal",
              hint="Always merge the two smallest files (merging sizes a and b costs a + b).", expl=f"Optimal total {val} (merging left to right would cost {seq}).")
    return nat(m_, f"Sorted files of sizes {', '.join(map(str, sizes))} are merged two at a time; merging files of sizes a and b costs a + b. What is the minimum total cost to merge them all into one file?", val)


def intervals(rng, n):
    out = set()
    while len(out) < n:
        s = rng.randint(8, 17)
        out.add((s, s + rng.randint(1, 4)))
    return sorted(out)


def iv_md(I):
    return ", ".join(f"[{s}, {e})" for s, e in I)


def rooms(rng, diff):
    I = intervals(rng, rng.randint(7, 9))
    val = max(sum(1 for s, e in I if s <= t < e) for t in range(0, 30))
    m_ = meta(W, "greedy", "minimum rooms", "p7-rooms", diff, trap="a meeting ending at t does not clash with one starting at t (half-open intervals)",
              hint="The answer is the largest number of meetings running at the same moment.", expl=f"Maximum overlap is {val}.")
    return nat(m_, f"Meetings (start, end) in hours, as half-open intervals: {iv_md(I)}. What is the minimum number of rooms needed to hold all of them?", val)


def max_meet(rng, diff):
    I = intervals(rng, rng.randint(7, 9))
    cnt, end = 0, -1
    for s, e in sorted(I, key=lambda x: (x[1], x[0])):
        if s >= end:
            cnt, end = cnt + 1, e
    m_ = meta(W, "greedy", "maximum meetings in one room", "p7-max-meetings", diff, trap="pick by earliest finish, not earliest start or shortest length",
              hint="Sort by finishing time and take every meeting compatible with the last one taken.", expl=f"{cnt} meetings.")
    return nat(m_, f"Meetings (start, end) in hours, as half-open intervals: {iv_md(I)}. What is the maximum number of meetings one room can hold (no overlaps)?", cnt)


def lateness(rng, diff):
    jobs = [(rng.randint(1, 5), rng.randint(3, 15)) for _ in range(5)]
    t, L = 0, 0
    for d_, dl in sorted(jobs, key=lambda x: x[1]):
        t += d_
        L = max(L, t - dl)
    m_ = meta(W, "greedy", "minimising lateness", "p7-lateness", diff, trap="schedule by earliest deadline, not shortest job", hint="Earliest deadline first is optimal.",
              expl=f"Earliest-deadline-first gives maximum lateness {L}.")
    table = ", ".join(f"J{i + 1} (time {a}, deadline {b})" for i, (a, b) in enumerate(jobs))
    return nat(m_, f"Jobs run one at a time from time 0: {table}. Lateness is max(0, finish − deadline). What is the smallest possible maximum lateness?", L)


THEORY = [
    ("An AVL tree with n nodes has height O(log n).", True, "Minimum sizes grow like Fibonacci numbers."),
    ("One insertion into an AVL tree needs at most one single or double rotation to restore balance.", True, "Rebalancing the lowest unbalanced ancestor restores the old height."),
    ("In a Huffman code no codeword is a prefix of another.", True, "Symbols sit only at leaves."),
    ("For interval scheduling, choosing the shortest meeting first always maximises the number of meetings.", False, "Earliest finishing time is the correct greedy rule."),
    ("The greedy algorithm solves the 0/1 knapsack problem optimally.", False, "Greedy by value/weight is optimal only for fractional knapsack."),
    ("Huffman's algorithm always merges the two lowest-frequency trees.", True, "That is the greedy choice."),
]


def comp_group(rng):
    I = intervals(rng, 8)
    while sorted(e for _, e in I)[0] == sorted(e for _, e in I)[1]:  # unique earliest finish
        I = intervals(rng, 8)
    rooms_ = max(sum(1 for s, e in I if s <= t < e) for t in range(0, 30))
    cnt, end = 0, -1
    for s, e in sorted(I, key=lambda x: (x[1], x[0])):
        if s >= end:
            cnt, end = cnt + 1, e
    first = min(I, key=lambda x: (x[1], x[0]))
    pm = meta(W, "greedy", "one set of meetings", "p7-comp-meet", "medium", hint="Draw a timeline.", expl="Computed by sweeping the timeline.")
    shared = f"Meetings (start, end) in hours, as half-open intervals: {iv_md(I)}."
    c1 = nat(meta(W, "greedy", "minimum rooms", "p7-comp-meet-a", "medium", trap="touching intervals do not overlap", hint="Maximum overlap.", expl=f"{rooms_} rooms."),
             "What is the minimum number of rooms needed?", rooms_)
    c2 = nat(meta(W, "greedy", "maximum meetings in one room", "p7-comp-meet-b", "medium", hint="Earliest finish first.", expl=f"{cnt} meetings."), "How many meetings can one room hold at most?", cnt)
    c3 = mcq_fixed(meta(W, "greedy", "greedy choice", "p7-comp-meet-c", "easy", hint="Earliest finish first.", expl=f"The earliest-finishing meeting is {iv_md([first])}."),
                   "Which meeting does the earliest-finish greedy pick first?", [iv_md([x]) for x in sorted([first] + rng.sample([y for y in I if y != first], 3))], iv_md([first]))
    return comprehension(pm, shared, [c1, c2, c3])


def generate(rng: random.Random) -> list[dict]:
    wk.used.clear()
    items = [avl_count(rng, "medium"), avl_count(rng, "hard"), avl_q(rng, "hard", "root"), avl_q(rng, "medium", "height"), huffman(rng, "medium"), huffman(rng, "hard"),
             merge_pattern(rng, "medium"), rooms(rng, "easy"), max_meet(rng, "medium"), lateness(rng, "hard"),
             wk.theory_pq(rng, "easy", THEORY, "avl", "AVL and greedy facts", "p7-theory-pq"), wk.theory_pq(rng, "medium", THEORY, "greedy", "AVL and greedy facts", "p7-theory-pq")]
    return items + comp_group(rng)
