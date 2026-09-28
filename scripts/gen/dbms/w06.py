"""DBMS Week 6: Functional dependency and normal forms, continued (official title).

Derived sub-topics: lossless-join decomposition (binary test and the chase) | dependency preservation |
BCNF / 3NF decomposition checks | multivalued dependencies and 4NF.
Every answer is computed: lossless joins by the tableau chase, preservation by closure of the projected FDs,
BCNF of a component from the FDs of F+ projected onto it, MVDs by checking the definition on the given instance.
"""
from __future__ import annotations

import itertools
import random

from scripts.gen.lib import comprehension, mcq, mcq_fixed, msq, nat
from scripts.gen.dbms._util import (PQ_OPTIONS, closure, dependency_preserving, fd_tex, fds_tex, implies, is_bcnf, meta,
                                    project_fds, truth_label)
from scripts.gen.dbms.w05 import rand_fds, rel_tex, setup, st

W = 6
KNOW = "independent_solve_match"
_USED: list = []


def chase_lossless(R, parts, F) -> bool:
    """Tableau chase: one row per component, 'a' (distinguished) where the component has the attribute."""
    R = list(R)
    rows = [{a: ("a", a) if a in p else ("b", i, a) for a in R} for i, p in enumerate(parts)]
    changed = True
    while changed:
        changed = False
        for l, r in F:
            for i, j in itertools.combinations(range(len(rows)), 2):
                if all(rows[i][a] == rows[j][a] for a in l):
                    for a in r:
                        x, y = rows[i][a], rows[j][a]
                        if x != y:
                            keep = x if x[0] == "a" else y if y[0] == "a" else min(x, y)
                            old = y if keep == x else x
                            for row in rows:
                                for b in R:
                                    if row[b] == old:
                                        row[b] = keep
                            changed = True
    return any(all(row[a][0] == "a" for a in R) for row in rows)


def parts_tex(parts) -> str:
    return ", ".join(f"$R_{i + 1}({', '.join(sorted(p))})$" for i, p in enumerate(parts))


def rand_parts(rng, R, k):
    for _ in range(100):
        parts = [frozenset(rng.sample(R, rng.randint(2, len(R) - 1))) for _ in range(k)]
        if frozenset().union(*parts) == frozenset(R) and len(set(parts)) == k and not any(a < b for a in parts for b in parts):
            return parts
    return None


def lossless_dp(rng, diff, want):
    for _ in range(3000):
        R = "ABCDE"
        F = rand_fds(rng, R, 4)
        parts = rand_parts(rng, R, 2)
        if not parts:
            continue
        ll = chase_lossless(R, parts, F)
        dp = dependency_preserving(parts, F)
        if (ll, dp) == want:
            break
    else:
        raise RuntimeError(want)
    opts = ["Lossless and dependency preserving", "Lossless but not dependency preserving", "Dependency preserving but not lossless", "Neither lossless nor dependency preserving"]
    good = opts[{(True, True): 0, (True, False): 1, (False, True): 2, (False, False): 3}[(ll, dp)]]
    common = parts[0] & parts[1]
    lost = [f for f in F if not implies([g for p in parts for g in project_fds(F, p)], f)]
    m = meta(W, "lossless-decomposition", "lossless join and dependency preservation", "dw6-lossless-dp", diff, methods=["attribute-closure"],
             trap="lossless needs the common attributes to be a superkey of one part; preservation is a separate test",
             hint="Lossless (two parts): is $(R_1 \\cap R_2)^+ \\supseteq R_1$ or $\\supseteq R_2$? Preserved: is every FD implied by the FDs that hold inside the parts?",
             expl=f"$(R_1 \\cap R_2)^+ = \\{{{st(closure(common, F))}\\}}$, so the join is {'lossless' if ll else 'lossy'}; "
                  + ("every FD is preserved." if dp else "not preserved: " + ", ".join(f"${fd_tex(f)}$" for f in lost) + "."))
    return mcq_fixed(m, f"{setup(R, F)}\n\nIt is decomposed into {parts_tex(parts)}. Which statement is correct?", opts, good)


def chase3(rng, diff):
    for _ in range(3000):
        R = "ABCDE"
        F = rand_fds(rng, R, 4)
        parts = rand_parts(rng, R, 3)
        if not parts:
            continue
        ll = chase_lossless(R, parts, F)
        if rng.random() < 0.5 and ll:
            break
        if not ll and rng.random() < 0.5:
            break
    m = meta(W, "lossless-decomposition", "lossless join with three parts (chase)", "dw6-chase", diff, methods=["attribute-closure"],
             trap="checking only pairs of parts is not enough; use the chase over all parts",
             hint="Build the tableau (one row per part) and apply the FDs until a row is all distinguished or nothing changes.",
             expl=f"The chase {'produces' if ll else 'never produces'} a row of distinguished symbols, so the decomposition is {'lossless' if ll else 'lossy'}.")
    return mcq_fixed(m, f"{setup(R, F)}\n\nIs the decomposition into {parts_tex(parts)} lossless?", ["Yes, lossless", "No, lossy"], "Yes, lossless" if ll else "No, lossy")


def preserved_msq(rng, diff, count=False):
    for _ in range(3000):
        R = "ABCDE"
        F = rand_fds(rng, R, 5)
        parts = rand_parts(rng, R, 2)
        if not parts:
            continue
        G = [g for p in parts for g in project_fds(F, p)]
        flags = [(f, implies(G, f)) for f in F]
        if 1 <= sum(ok for _, ok in flags) <= 4 and any(not ok for _, ok in flags):
            break
    if count:
        m = meta(W, "dependency-preservation", "dependency preservation", "dw6-lost-count", diff, methods=["attribute-closure"],
                 trap="an FD that spans two parts can still be preserved through the others",
                 hint="Take the FDs of $F^+$ that live inside $R_1$ or $R_2$, then test whether each FD of F follows from them.",
                 expl="Not preserved: " + ", ".join(f"${fd_tex(f)}$" for f, ok in flags if not ok) + ".")
        return nat(m, f"{setup(R, F)}\n\nIt is decomposed into {parts_tex(parts)}. How many dependencies of $F$ are **not** preserved?", sum(not ok for _, ok in flags))
    chosen = rng.sample(flags, 4)
    if not any(ok for _, ok in chosen) or all(ok for _, ok in chosen):
        return preserved_msq(rng, diff)
    spans = [f for f, ok in chosen if ok and not any((f[0] | f[1]) <= p for p in parts)]
    m = meta(W, "dependency-preservation", "dependency preservation", "dw6-preserved", diff, methods=["attribute-closure"],
             trap="an FD that spans two parts can still be preserved through the others" if spans else "check every FD against the projected FDs, not only the FDs written in F",
             hint="Take the FDs of $F^+$ that live inside $R_1$ or $R_2$, then test whether each FD of F follows from them.",
             expl="Of all of F, preserved: " + (", ".join(f"${fd_tex(f)}$" for f, ok in flags if ok) or "none") + "; lost: " + (", ".join(f"${fd_tex(f)}$" for f, ok in flags if not ok) or "none")
                  + ". A lost FD's left side, closed under the projected FDs only, does not reach its right side.")
    return msq(m, f"{setup(R, F)}\n\nIt is decomposed into {parts_tex(parts)}. Select all dependencies of $F$ that are **preserved**.",
               [(f"${fd_tex(f)}$", ok) for f, ok in chosen], rng)


def bcnf_violators(rng, diff, count=False):
    for _ in range(3000):
        R = "ABCDE"
        F = rand_fds(rng, R, 4)
        bad = [(f, closure(f[0], F) != frozenset(R)) for f in F]
        if 1 <= sum(b for _, b in bad) <= 3:
            break
    m = meta(W, "normalization-algorithms", "BCNF violations", "dw6-bcnf-violators", diff, methods=["attribute-closure"],
             trap="an FD whose left side is a superkey never violates BCNF, even if it looks partial",
             hint="$X \\to Y$ violates BCNF when it is non-trivial and $X^+ \\neq R$.",
             expl="Violating: " + ", ".join(f"${fd_tex(f)}$ ($X^+ = \\{{{st(closure(f[0], F))}\\}}$)" for f, b in bad if b) + ".")
    if count:
        m.archetype = "dw6-bcnf-count"
        return nat(m, f"{setup(R, F)}\n\nHow many dependencies of $F$ **violate BCNF** in $R$?", sum(b for _, b in bad))
    return msq(m, f"{setup(R, F)}\n\nSelect all dependencies of $F$ that **violate BCNF** in $R$.", [(f"${fd_tex(f)}$", b) for f, b in bad], rng)


def parts_bcnf(rng, diff):
    for _ in range(3000):
        R = "ABCDE"
        F = rand_fds(rng, R, 4)
        parts = rand_parts(rng, R, 2)
        if not parts:
            continue
        flags = [is_bcnf(p, project_fds(F, p)) for p in parts]
        if flags.count(True) == 1 or (rng.random() < 0.3 and len(set(flags)) == 1):
            break
    opts = ["Only $R_1$", "Only $R_2$", "Both", "Neither"]
    good = opts[{(True, False): 0, (False, True): 1, (True, True): 2, (False, False): 3}[tuple(flags)]]
    m = meta(W, "normalization-algorithms", "BCNF of decomposed relations", "dw6-parts-bcnf", diff, methods=["attribute-closure"],
             trap="use the FDs of $F^+$ that hold inside the part, not only the FDs written in F",
             hint="For each part, project $F^+$ onto it and look for a left side that is not a superkey of the part.",
             expl="; ".join(f"$R_{i + 1}$ is {'' if ok else 'not '}in BCNF" for i, ok in enumerate(flags)) + ".")
    return mcq_fixed(m, f"{setup(R, F)}\n\nIt is decomposed into {parts_tex(parts)}. Which parts are in **BCNF**?", opts, good)


# ---------------------------------------------------------------- MVDs on an instance
def mvd_holds(rows, attrs, X, Y) -> bool:
    Z = [a for a in attrs if a not in X and a not in Y]
    idx = {a: i for i, a in enumerate(attrs)}
    S = set(rows)
    for t1 in rows:
        for t2 in rows:
            if all(t1[idx[a]] == t2[idx[a]] for a in X):
                t3 = tuple(t1[idx[a]] if (a in X or a in Y) else t2[idx[a]] for a in attrs)
                if t3 not in S:
                    return False
    return True


def mvd_msq(rng, diff):
    attrs = ("course", "teacher", "book")
    for _ in range(500):
        rows = set()
        for c in ("DB", "OS"):
            ts = rng.sample(["Rao", "Sen", "Iyer"], rng.choice([1, 2]))
            bs = rng.sample(["Korth", "Date", "Navathe"], rng.choice([1, 2]))
            for t in ts:
                for b in bs:
                    rows.add((c, t, b))
        if rng.random() < 0.6:  # break independence sometimes
            rows.discard(sorted(rows)[rng.randrange(len(rows))])
        rows = sorted(rows)
        cands = [(("course",), ("teacher",)), (("course",), ("book",)), (("teacher",), ("book",)), (("book",), ("course",))]
        flags = [mvd_holds(rows, attrs, X, Y) for X, Y in cands]
        if any(flags) and not all(flags):
            break
    names = {"course": "course", "teacher": "teacher", "book": "book"}
    table = "| course | teacher | book |\n|---|---|---|\n" + "\n".join(f"| {a} | {b} | {c} |" for a, b, c in rows)
    m = meta(W, "mvd-4nf", "multivalued dependencies on an instance", "dw6-mvd", diff, trap="$X \\twoheadrightarrow Y$ holds exactly when $X \\twoheadrightarrow R - X - Y$ does",
             hint="For every two rows that agree on X, the row taking Y from the first and the rest from the second must also be present.",
             expl="Holding on this instance: " + (", ".join(f"${X[0]} \\twoheadrightarrow {Y[0]}$" for (X, Y), ok in zip(cands, flags) if ok) or "none") + ".")
    opts = [(f"$\\text{{{X[0]}}} \\twoheadrightarrow \\text{{{Y[0]}}}$", ok) for (X, Y), ok in zip(cands, flags)]
    return msq(m, f"{table}\n\nSelect all multivalued dependencies that **hold on this instance**.", opts, rng)


THEORY = [
    ("Every functional dependency $X \\to Y$ is also a multivalued dependency $X \\twoheadrightarrow Y$.", True, "FDs are a special case of MVDs."),
    ("A relation in 4NF is always in BCNF.", True, "4NF is stricter than BCNF."),
    ("A BCNF decomposition is always dependency preserving.", False, "BCNF sometimes forces a dependency to be lost."),
    ("The 3NF synthesis algorithm always yields a lossless and dependency-preserving decomposition.", True, "That is why 3NF is the fallback when BCNF loses dependencies."),
    ("A decomposition of R into $R_1, R_2$ is lossless if $R_1 \\cap R_2$ is empty.", False, "With no common attribute the natural join is a Cartesian product, which adds spurious tuples in general."),
    ("If $X \\twoheadrightarrow Y$ holds in R then $X \\twoheadrightarrow R - X - Y$ also holds.", True, "That is the complementation rule."),
    ("The BCNF decomposition algorithm always produces a lossless decomposition.", True, "Each split is on a violating FD whose left side determines one part."),
    ("Dependency preservation can be checked by testing only the FDs written in each part.", False, "The FDs of $F^+$ projected onto each part must be used."),
]


def theory_pq(rng, diff):
    free = [s for s in THEORY if s not in _USED]
    combos = [(a, b) for a in (True, False) for b in (True, False)
              if sum(s[1] == a for s in free) >= 1 and sum(s[1] == b for s in free) >= (2 if a == b else 1)]
    want = rng.choice(combos)
    p = rng.choice([s for s in free if s[1] == want[0]])
    q = rng.choice([s for s in free if s[1] == want[1] and s is not p])
    _USED.extend([p, q])
    m = meta(W, "normalization-algorithms", "decomposition and 4NF facts", "dw6-theory-pq", diff, source=KNOW, hint="One counterexample makes a statement false.",
             expl=f"P is {'true' if p[1] else 'false'}: {p[2]} Q is {'true' if q[1] else 'false'}: {q[2]}")
    return mcq_fixed(m, f"- P: {p[0]}\n- Q: {q[0]}\n\nWhich option is correct?", PQ_OPTIONS, truth_label(p[1], q[1]))


def comp_group(rng):
    for _ in range(3000):
        R = "ABCDEG"
        F = rand_fds(rng, R, 5)
        parts = rand_parts(rng, R, 2)
        if not parts:
            continue
        ll = chase_lossless(R, parts, F)
        G = [g for p in parts for g in project_fds(F, p)]
        lost = [f for f in F if not implies(G, f)]
        nb = sum(is_bcnf(p, project_fds(F, p)) for p in parts)
        if ll and 1 <= len(lost) <= 2:
            break
    pm = meta(W, "lossless-decomposition", "analysing one decomposition", "dw6-comp-dec", "medium", methods=["attribute-closure"],
              hint="Lossless, preservation and BCNF are three separate tests.", expl="Every answer is computed from F and the parts.")
    shared = f"{setup(R, F)}\n\nIt is decomposed into {parts_tex(parts)}."
    c1 = mcq_fixed(meta(W, "lossless-decomposition", "lossless join", "dw6-comp-dec-a", "easy", methods=["attribute-closure"],
                        hint="Close the common attributes.", expl=f"$(R_1 \\cap R_2)^+ = \\{{{st(closure(parts[0] & parts[1], F))}\\}}$: lossless."),
                   "Is the decomposition lossless?", ["Yes", "No"], "Yes")
    c2 = nat(meta(W, "dependency-preservation", "dependency preservation", "dw6-comp-dec-b", "hard", methods=["attribute-closure"], trap="project $F^+$, not just F",
                  hint="Test each FD of F against the union of the projected FDs.", expl="Not preserved: " + ", ".join(f"${fd_tex(f)}$" for f in lost) + "."),
             "How many dependencies of $F$ are **not** preserved?", len(lost))
    c3 = nat(meta(W, "normalization-algorithms", "BCNF of decomposed relations", "dw6-comp-dec-c", "medium", methods=["attribute-closure"],
                  hint="Project $F^+$ onto each part.", expl=f"{nb} of the 2 parts are in BCNF."),
             "How many of the two parts are in BCNF?", nb)
    return comprehension(pm, shared, [c1, c2, c3])


def generate(rng: random.Random) -> list[dict]:
    _USED.clear()
    items = [
        lossless_dp(rng, "medium", (True, False)), lossless_dp(rng, "hard", (False, True)), lossless_dp(rng, "easy", (True, True)),
        chase3(rng, "hard"), preserved_msq(rng, "hard"), preserved_msq(rng, "medium", count=True),
        bcnf_violators(rng, "medium"), bcnf_violators(rng, "easy", count=True), parts_bcnf(rng, "hard"), parts_bcnf(rng, "medium"),
        mvd_msq(rng, "medium"), mvd_msq(rng, "hard"), theory_pq(rng, "easy"), theory_pq(rng, "medium"),
    ]
    items += comp_group(rng)
    return items
