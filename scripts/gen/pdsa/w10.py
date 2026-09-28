"""PDSA Week 10: String matching (official title).
Radar: KMP failure function, comparisons made by brute-force matching, Rabin-Karp spurious hits, tries.
All answers come from running the algorithms exactly as the stems define them."""
from __future__ import annotations

import random

from scripts.gen.lib import comprehension, mcq, mcq_fixed, msq, nat
from scripts.gen.pdsa._util import KNOW, Week, code_md, meta, near, run_py

W = 10
wk = Week(W)


def fail(p):
    f = [0] * len(p)
    k = 0
    for i in range(1, len(p)):
        while k and p[i] != p[k]:
            k = f[k - 1]
        if p[i] == p[k]:
            k += 1
        f[i] = k
    return f


def pat(rng, n, alpha="ab"):
    while True:
        p = "".join(rng.choice(alpha) for _ in range(n))
        if max(fail(p)) >= 2:
            return p


def kmp_fail(rng, diff):
    p = pat(rng, rng.randint(7, 9), rng.choice(["ab", "abc"]))
    f = fail(p)
    good = " ".join(map(str, f))
    wrong = set()
    while len(wrong) < 3:
        g = f[:]
        i = rng.randrange(1, len(g))
        g[i] = max(0, g[i] + rng.choice([-1, 1, 2]))
        if g != f:
            wrong.add(" ".join(map(str, g)))
    m_ = meta(W, "string-matching", "KMP failure function", "p10-kmp-fail", diff, trap="the border must be a PROPER prefix that is also a suffix; fall back through shorter borders on a mismatch",
              hint="fail[i] = length of the longest proper prefix of p[0..i] that is also its suffix.", expl=f"Failure function: {good}.")
    return mcq(m_, f"For the pattern `{p}`, what is the KMP failure function ? Here fail[i] is the largest k ≤ i for which the first k characters of p[0..i] equal its last k characters; list it for i = 0, 1, ….",
               f"`{good}`", [f"`{w}`" for w in sorted(wrong)], rng)


def kmp_cell(rng, diff):
    p = pat(rng, rng.randint(8, 10), "abc")
    f = fail(p)
    i = max(range(len(p)), key=lambda j: (f[j], j))
    m_ = meta(W, "string-matching", "KMP failure function", "p10-kmp-cell", diff, hint="Find the longest border of the prefix ending at that index.", expl=f"fail = {f}.")
    return nat(m_, f"For the pattern `{p}` (0-indexed), what is the KMP failure value fail[{i}] ? (fail[i] is the largest k ≤ i for which the first k and the last k characters of p[0..i] agree.)", f[i])


def brute(rng, diff, ask):
    t = "".join(rng.choice("ab") for _ in range(rng.randint(10, 13)))
    p = "".join(rng.choice("ab") for _ in range(3))
    code = f"""t, p = "{t}", "{p}"
comps = found = 0
for s in range(len(t) - len(p) + 1):
    j = 0
    while j < len(p):
        comps += 1
        if t[s + j] != p[j]:
            break
        j += 1
    if j == len(p):
        found += 1
print(comps, found)"""
    c, fnd = map(int, run_py(code).split())
    m_ = meta(W, "string-matching", "brute-force matching", f"p10-brute-{ask}", diff, trap="a mismatch still counts as one comparison" if ask == "comps" else "matches may overlap",
              hint="Try every shift; compare left to right until a mismatch.", expl=f"The program prints {c} {fnd}.")
    return nat(m_, f"{code_md(code)}\n\nWhat is the {'first' if ask == 'comps' else 'second'} number printed?", c if ask == "comps" else fnd)


def rk(rng, diff, ask="spurious"):
    for _ in range(500):
        t = "".join(rng.choice("abcd") for _ in range(12))
        p = "".join(rng.choice("abcd") for _ in range(3))
        q = rng.choice([5, 7, 11])
        h = lambda s: sum(ord(c) - ord("a") + 1 for c in s) % q
        win = [t[i:i + 3] for i in range(10)]
        spurious = sum(1 for w in win if h(w) == h(p) and w != p)
        hits = sum(1 for w in win if h(w) == h(p))
        if spurious >= 1 and (ask == "spurious" or hits > spurious):
            break
    if ask == "verify":
        m_ = meta(W, "string-matching", "Rabin-Karp verification", "p10-rabin-karp-verify", diff, trap="every hash hit, true or spurious, is checked character by character",
                  hint="Count the windows whose hash equals the pattern's.", expl=f"h(p) = {h(p)}; {hits} windows hash equal ({spurious} spurious).")
        return nat(m_, f"A hash-based matcher looks for `{p}` inside `{t}` using h(s) = (a=1, b=2, c=3, d=4 letter values summed) mod {q}, sliding a 3-letter window one step at a time. "
                       "It checks a window letter by letter only when its hash equals the pattern's. How many windows get checked letter by letter?", hits)
    m_ = meta(W, "string-matching", "Rabin-Karp spurious hits", "p10-rabin-karp", diff, trap="a spurious hit has the same hash but different text; true matches do not count",
              hint="Hash every length-3 window and compare with the pattern's hash.", expl=f"h(p) = {h(p)}; {spurious} spurious hits.")
    return nat(m_, f"Rabin-Karp searches for `{p}` in `{t}` with hash h(s) = (sum of letter values) mod {q}, where a = 1, b = 2, c = 3, d = 4. "
                   "How many windows are spurious hits (hash equal to the pattern's, but text different)?", spurious)


def trie(rng, diff):
    words = sorted({"".join(rng.choice("abc") for _ in range(rng.randint(2, 4))) for _ in range(6)})
    nodes = len({w[:i] for w in words for i in range(1, len(w) + 1)}) + 1
    m_ = meta(W, "string-matching", "tries", "p10-trie", diff, trap="shared prefixes share nodes; count the root", hint="One node per distinct prefix, plus the root.",
              expl=f"{nodes - 1} distinct non-empty prefixes + root = {nodes}.")
    return nat(m_, f"The words {', '.join(words)} are inserted into an empty trie (one node per character, plus a root). How many nodes does the trie have, including the root?", nodes)


THEORY = [
    ("KMP matching runs in O(n + m) time for text length n and pattern length m.", True, "The text pointer never moves back."),
    ("Brute-force matching can take O(nm) time in the worst case.", True, "E.g. text aaaa…a and pattern aa…ab."),
    ("Rabin-Karp never needs to compare characters once the hashes match.", False, "Equal hashes can be spurious, so it must verify."),
    ("Boyer-Moore compares the pattern with the text from right to left.", True, "That enables its skip rules."),
    ("A rolling hash lets Rabin-Karp update a window's hash in O(1).", True, "Remove the outgoing character, add the incoming one."),
    ("The KMP failure value fail[0] is always 1.", False, "A single character has no proper border: fail[0] = 0."),
]


def comp_group(rng):
    p = pat(rng, 8, "ab")
    f = fail(p)
    pm = meta(W, "string-matching", "one pattern, three questions", "p10-comp-kmp", "medium", hint="Compute the failure function first.", expl=f"fail = {f}.")
    shared = f"Pattern P = `{p}` (0-indexed); fail[i] is the largest k ≤ i for which the first k and the last k characters of P[0..i] agree."
    c1 = nat(meta(W, "string-matching", "KMP failure function", "p10-comp-kmp-a", "medium", hint="Border of the whole pattern.", expl=f"fail[7] = {f[7]}."), "What is fail[7]?", f[7])
    c2 = nat(meta(W, "string-matching", "KMP failure function", "p10-comp-kmp-b", "easy", hint="Add them up.", expl=f"Sum {sum(f)}."), "What is the sum of all fail values?", sum(f))
    shift = len(p) - f[-1]
    c3 = nat(meta(W, "string-matching", "KMP shifts", "p10-comp-kmp-c", "hard", trap="after a full match KMP shifts by m − fail[m−1], so overlapping matches are kept",
                  hint="Next alignment after a full match.", expl=f"{len(p)} − {f[-1]} = {shift}."),
             "After finding a full match, by how many positions does KMP shift the pattern before continuing?", shift)
    return comprehension(pm, shared, [c1, c2, c3])


def generate(rng: random.Random) -> list[dict]:
    wk.used.clear()
    items = [kmp_fail(rng, "medium"), kmp_fail(rng, "hard"), kmp_cell(rng, "medium"), brute(rng, "easy", "found"), brute(rng, "medium", "comps"), rk(rng, "medium"), rk(rng, "hard", "verify"),
             trie(rng, "easy"), trie(rng, "medium"), wk.theory_pq(rng, "easy", THEORY, "string-matching", "string matching facts", "p10-theory-pq"),
             wk.theory_pq(rng, "medium", THEORY, "string-matching", "string matching facts", "p10-theory-pq"), kmp_cell(rng, "hard")]
    return items + comp_group(rng)
