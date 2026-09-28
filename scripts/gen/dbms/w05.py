"""DBMS Week 5: Functional dependency and normal forms (official title).

Derived sub-topics: functional dependencies and Armstrong's axioms | attribute closure | candidate keys and prime
attributes | extraneous attributes and redundant dependencies (towards a canonical cover) | 1NF, 2NF, 3NF, BCNF.
Every answer is computed by the FD algorithms in scripts/gen/dbms/_util.py on randomly generated FD sets.
"""
from __future__ import annotations

import itertools
import random

from scripts.gen.lib import comprehension, mcq, mcq_fixed, msq, nat, pick
from scripts.gen.dbms._util import (PQ_OPTIONS, candidate_keys, closure, fd, fd_tex, fds_tex, highest_nf, implies, meta,
                                    prime_attrs, truth_label)

W = 5
KNOW = "independent_solve_match"
NFS = ["1NF", "2NF", "3NF", "BCNF"]


def rand_fds(rng, R, n, lhs_max=2):
    F = []
    while len(F) < n:
        l = frozenset(rng.sample(R, rng.randint(1, lhs_max)))
        rest = [a for a in R if a not in l]
        r = frozenset(rng.sample(rest, rng.randint(1, min(2, len(rest)))))
        if (l, r) not in F:
            F.append((l, r))
    return F


def st(s) -> str:
    return "".join(sorted(s))


def rel_tex(R) -> str:
    return f"$R({', '.join(R)})$"


def setup(R, F) -> str:
    return f"Relation {rel_tex(R)} has functional dependencies $F =$ {fds_tex(F)}."


def closure_q(rng, diff):
    for _ in range(200):
        R = "ABCDEG"[: rng.choice([5, 6])]
        F = rand_fds(rng, R, rng.choice([4, 5]))
        X = frozenset(rng.sample(R, rng.choice([1, 2])))
        c = closure(X, F)
        if 2 <= len(c - X) < len(R) - len(X):  # non-trivial and not the whole relation
            break
    wrong = {st(c - {a}) for a in c - X} | {st(c | {a}) for a in set(R) - c}
    m = meta(W, "attribute-closure", "attribute closure", "dw5-closure", diff, methods=["attribute-closure"], trap="keep applying FDs until nothing new is added",
             hint="Start with X; add the right side of any FD whose left side is already inside; repeat.", expl=f"$\\{{{st(X)}\\}}^+ = \\{{{st(c)}\\}}$.")
    return mcq(m, f"{setup(R, F)}\n\nWhat is $\\{{{st(X)}\\}}^+$?", f"$\\{{{st(c)}\\}}$", [f"$\\{{{w}\\}}$" for w in rng.sample(sorted(wrong), min(3, len(wrong)))], rng)


def cand_keys_q(rng, diff, ask):
    for _ in range(300):
        R = "ABCDEG"[: rng.choice([5, 6])]
        F = rand_fds(rng, R, rng.choice([4, 5]))
        keys = candidate_keys(R, F)
        if ask == "count" and 2 <= len(keys) <= 4:
            break
        if ask == "msq" and 1 <= len(keys) <= 3 and any(len(k) > 1 for k in keys):
            break
        if ask == "prime" and 1 <= len(prime_attrs(R, F)) < len(R) and len(keys) >= 2:
            break
    ks = ", ".join(f"$\\{{{st(k)}\\}}$" for k in sorted(keys, key=st))
    if ask == "count":
        m = meta(W, "functional-dependencies", "candidate keys", "dw5-cand-keys", diff, methods=["attribute-closure"], trap="a superset of a key is a superkey, not a candidate key",
                 hint="Attributes on no right side must be in every key; grow from there and check minimality.", expl=f"The candidate keys are {ks}: {len(keys)}.")
        return nat(m, f"{setup(R, F)}\n\nHow many candidate keys does $R$ have?", len(keys))
    if ask == "prime":
        p = prime_attrs(R, F)
        m = meta(W, "functional-dependencies", "prime attributes", "dw5-prime-count", diff, methods=["attribute-closure"],
                 hint="A prime attribute belongs to at least one candidate key.", expl=f"Candidate keys {ks}; prime attributes {st(p)}: {len(p)}.")
        return nat(m, f"{setup(R, F)}\n\nHow many **prime** attributes does $R$ have?", len(p))
    # msq: which of these sets are candidate keys
    supers = [k | {a} for k in keys for a in set(R) - k]
    nonkeys = [frozenset(s) for n in (1, 2) for s in itertools.combinations(R, n) if closure(frozenset(s), F) != frozenset(R)]
    pool = [(k, True) for k in keys] + [(s, False) for s in rng.sample(supers, min(2, len(supers)))] + [(s, False) for s in rng.sample(nonkeys, min(2, len(nonkeys)))]
    chosen = rng.sample(pool[:len(keys)], min(2, len(keys))) + rng.sample(pool[len(keys):], 4 - min(2, len(keys)))
    m = meta(W, "functional-dependencies", "candidate keys", "dw5-cand-keys-msq", diff, methods=["attribute-closure"], trap="a superkey that is not minimal is not a candidate key",
             hint="Check the closure is R, then check no proper subset also works.", expl=f"The candidate keys are {ks}.")
    return msq(m, f"{setup(R, F)}\n\nSelect all sets that are **candidate keys** of $R$.", [(f"$\\{{{st(s)}\\}}$", ok) for s, ok in chosen], rng)


def implied_msq(rng, diff):
    for _ in range(300):
        R = "ABCDE"
        F = rand_fds(rng, R, 4)
        cands = []
        for l in itertools.chain(itertools.combinations(R, 1), itertools.combinations(R, 2)):
            l = frozenset(l)
            for a in set(R) - l:
                f = (l, frozenset(a))
                if f not in F:
                    cands.append((f, implies(F, f)))
        yes = [c for c in cands if c[1]]
        no = [c for c in cands if not c[1]]
        if len(yes) >= 2 and len(no) >= 2:
            break
    k = rng.choice([1, 2, 3])
    chosen = rng.sample(yes, k) + rng.sample(no, 4 - k)
    m = meta(W, "functional-dependencies", "implied dependencies", "dw5-implied-fd", diff, methods=["attribute-closure"],
             hint="$X \\to Y$ is in $F^+$ exactly when $Y \\subseteq X^+$.",
             expl="Implied: " + (", ".join(f"${fd_tex(f)}$" for f, ok in chosen if ok) or "none") + ".")
    return msq(m, f"{setup(R, F)}\n\nSelect all dependencies that are in $F^+$.", [(f"${fd_tex(f)}$", ok) for f, ok in chosen], rng)


def extraneous(rng, diff):
    for _ in range(500):
        R = "ABCDE"
        F = rand_fds(rng, R, 4)
        two = [f for f in F if len(f[0]) == 2]
        if not two:
            continue
        f = rng.choice(two)
        rest = [g for g in F if g != f]
        a, b = sorted(f[0])
        ext = [x for x in (a, b) if f[1] <= closure(f[0] - {x}, F)]
        if len(ext) == 1 or (len(ext) == 0 and rng.random() < 0.3):
            break
    opts = [f"Only {a}", f"Only {b}", "Both (each tested on its own)", "Neither"]
    good = opts[3] if not ext else (opts[0] if ext == [a] else opts[1])
    m = meta(W, "canonical-cover", "extraneous attributes", "dw5-extraneous", diff, methods=["attribute-closure"], trap="test each attribute against the closure computed with the FULL F",
             hint="Attribute x is extraneous in the left side of $X \\to Y$ if $Y \\subseteq (X - x)^+$ under $F$.",
             expl=" ".join(f"$\\{{{st(f[0] - {x})}\\}}^+ = \\{{{st(closure(f[0] - {x}, F))}\\}}$, so {x} is {'extraneous' if x in ext else 'not extraneous'}." for x in (a, b)))
    return mcq_fixed(m, f"{setup(R, F)}\n\nWhich attribute(s) in the left side of ${fd_tex(f)}$ are extraneous?", opts, good)


def redundant_msq(rng, diff):
    for _ in range(500):
        R = "ABCDE"
        F = rand_fds(rng, R, 5, lhs_max=2)
        red = [f for f in F if implies([g for g in F if g != f], f)]
        if 1 <= len(red) <= 3:
            break
    four = rng.sample(F, 4)  # all five FDs are shown; four are options, at least one redundant
    if not any(f in red for f in four):
        four[0] = red[0]
    m = meta(W, "canonical-cover", "redundant dependencies", "dw5-redundant", diff, methods=["attribute-closure"], trap="each FD is tested against all the OTHER FDs of F",
             hint="$X \\to Y$ is redundant if $Y \\subseteq X^+$ computed with the other dependencies.",
             expl="Redundant (each on its own): " + ", ".join(f"${fd_tex(f)}$" for f in four if f in red) + ".")
    return msq(m, f"{setup(R, F)}\n\nSelect all dependencies that are **redundant** in $F$ (each one tested on its own: implied by the others).",
               [(f"${fd_tex(f)}$", f in red) for f in four], rng)


def nf_q(rng, diff, target):
    for _ in range(2000):
        R = "ABCDE"[: rng.choice([4, 5])]
        F = rand_fds(rng, R, rng.choice([3, 4]))
        if highest_nf(R, F) == target:
            break
    else:
        raise RuntimeError(target)
    keys = candidate_keys(R, F)
    ks = ", ".join(st(k) for k in keys)
    m = meta(W, "normal-forms", "highest normal form", "dw5-highest-nf", diff, methods=["attribute-closure"],
             trap={"3NF": "3NF allows X → A when A is prime, BCNF does not", "2NF": "a transitive dependency on a non-prime breaks 3NF",
                   "1NF": "a partial dependency on part of a key breaks 2NF", "BCNF": None}[target],
             hint="Find the candidate keys first, then test BCNF, 3NF, 2NF in that order.", expl=f"Candidate keys: {ks}. The relation is in {target}" + ("." if target == "BCNF" else f" but not in {NFS[NFS.index(target) + 1]}."))
    return mcq_fixed(m, f"{setup(R, F)} All attributes are atomic.\n\nWhat is the highest normal form $R$ satisfies?", NFS, target)


THEORY = [
    ("Augmentation: if $X \\to Y$ then $XZ \\to YZ$.", True, "It is one of Armstrong's axioms."),
    ("If $X \\to Y$ and $X \\to Z$ then $X \\to YZ$.", True, "That is the union rule."),
    ("If $XY \\to Z$ then $X \\to Z$.", False, "Removing an attribute from the left side is not sound in general."),
    ("If $X \\to YZ$ then $X \\to Y$.", True, "That is the decomposition rule."),
    ("Every relation in BCNF is also in 3NF.", True, "BCNF is stricter than 3NF."),
    ("Every relation in 3NF is also in BCNF.", False, "3NF allows $X \\to A$ with A prime and X not a superkey."),
    ("A relation with only two attributes is always in BCNF.", True, "Any non-trivial FD there has a key as its left side."),
    ("A canonical cover of F is unique.", False, "Different orders of removal can give different canonical covers."),
    ("If $X \\to Y$ and $WY \\to Z$ then $WX \\to Z$.", True, "That is pseudo-transitivity."),
    ("A relation whose every candidate key is a single attribute is automatically in 2NF.", True, "No proper subset of a single-attribute key is non-empty, so no partial dependency."),
]
_USED: list = []


def theory_pq(rng, diff):
    free = [s for s in THEORY if s not in _USED]
    combos = [(a, b) for a in (True, False) for b in (True, False)
              if sum(s[1] == a for s in free) >= 1 and sum(s[1] == b for s in free) >= (2 if a == b else 1)]
    want = rng.choice(combos)
    p = rng.choice([s for s in free if s[1] == want[0]])
    q = rng.choice([s for s in free if s[1] == want[1] and s is not p])
    _USED.extend([p, q])
    m = meta(W, "functional-dependencies", "FD rules and normal-form facts", "dw5-theory-pq", diff, source=KNOW, hint="One counterexample makes a statement false.",
             expl=f"P is {'true' if p[1] else 'false'}: {p[2]} Q is {'true' if q[1] else 'false'}: {q[2]}")
    return mcq_fixed(m, f"- P: {p[0]}\n- Q: {q[0]}\n\nWhich option is correct?", PQ_OPTIONS, truth_label(p[1], q[1]))


def comp_group(rng):
    for _ in range(1000):
        R = "ABCDEG"
        F = rand_fds(rng, R, 5)
        keys = candidate_keys(R, F)
        nf = highest_nf(R, F)
        X = frozenset(rng.sample(R, 2))
        c = closure(X, F)
        if 1 <= len(keys) <= 3 and nf in ("1NF", "2NF", "3NF") and 3 <= len(c) < 6:
            break
    ks = ", ".join(st(k) for k in keys)
    pm = meta(W, "functional-dependencies", "FD analysis of one relation", "dw5-comp-fd", "medium", methods=["attribute-closure"],
              hint="Closures first; keys and normal forms follow.", expl="Every answer is computed from F.")
    shared = setup(R, F)
    c1 = nat(meta(W, "attribute-closure", "attribute closure", "dw5-comp-fd-a", "easy", methods=["attribute-closure"], hint="Repeat until nothing changes.",
                  expl=f"$\\{{{st(X)}\\}}^+ = \\{{{st(c)}\\}}$, {len(c)} attributes."), f"How many attributes are in $\\{{{st(X)}\\}}^+$?", len(c))
    c2 = nat(meta(W, "functional-dependencies", "candidate keys", "dw5-comp-fd-b", "medium", methods=["attribute-closure"], trap="count only minimal keys",
                  hint="Attributes on no right side are in every key.", expl=f"Candidate keys: {ks}."), "How many candidate keys does $R$ have?", len(keys))
    c3 = mcq_fixed(meta(W, "normal-forms", "highest normal form", "dw5-comp-fd-c", "hard", methods=["attribute-closure"],
                        hint="Test BCNF, then 3NF, then 2NF.", expl=f"Keys {ks}; highest normal form {nf}."), "What is the highest normal form of $R$?", NFS, nf)
    return comprehension(pm, shared, [c1, c2, c3])


def generate(rng: random.Random) -> list[dict]:
    _USED.clear()
    items = [
        closure_q(rng, "easy"), closure_q(rng, "medium"), cand_keys_q(rng, "medium", "count"), cand_keys_q(rng, "hard", "count"),
        cand_keys_q(rng, "medium", "msq"), cand_keys_q(rng, "medium", "prime"), implied_msq(rng, "medium"), implied_msq(rng, "easy"),
        extraneous(rng, "hard"), extraneous(rng, "medium"), redundant_msq(rng, "hard"),
        nf_q(rng, "medium", "2NF"), nf_q(rng, "hard", "3NF"), nf_q(rng, "medium", "1NF"), nf_q(rng, "easy", "BCNF"),
        theory_pq(rng, "easy"), theory_pq(rng, "medium"),
    ]
    items += comp_group(rng)
    return items
