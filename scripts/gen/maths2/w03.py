"""Maths 2, Week 3: Introduction to vector spaces.

Official week text: properties (of vector spaces); linear dependence; linear independence.
Sub-topics: vector space axioms with non-standard operations (official: properties) | subspace test (inferred) |
linear combinations and span (inferred) | linear dependence with a parameter (official) | independence tests (official) |
largest independent subset (inferred) | theory statements (inferred).
Subspace answers are checked by code: zero vector + closure on sampled members (a failure is a concrete counterexample).
"""
from __future__ import annotations

import random

import sympy as sp

from scripts.gen.lib import comprehension, mat, mcq, mcq_fixed, msq, nat, pick
from scripts.gen.maths2._util import pq_topics, PQ_OPTIONS, dollars, fmt, meta, rmat, rvec, truth_label

W = 3


def vt(v) -> str:
    return "(" + ", ".join(fmt(x) for x in v) + ")"


# ---------------------------------------------------------------- subsets of R^3 with a membership test and a sampler
def lin(*terms) -> str:
    x, y, z = sp.symbols("x y z")
    return sp.latex(sum(c * v for c, v in zip(terms, (x, y, z))))


def r3_sets(rng):
    a, b, c = [rng.choice([1, 2, 3, -1, -2]) for _ in range(3)]
    d = rng.choice([1, 2, -3, 4])
    t = lambda: rng.randint(-5, 5)
    sets = [
        (f"$\\{{(x, y, z) : {lin(a, b, c)} = 0\\}}$",
         lambda v: a * v[0] + b * v[1] + c * v[2] == 0,
         lambda: (lambda x, y: sp.Matrix([x * c, y * c, -(a * x + b * y)]))(t(), t())),
        (f"$\\{{(x, y, z) : {lin(a, b)} = {d}\\}}$",
         lambda v: a * v[0] + b * v[1] == d,
         lambda: (lambda y, z: sp.Matrix([sp.Rational(d - b * y, a), y, z]))(t(), t())),
        ("$\\{(x, y, z) : xy = 0\\}$", lambda v: v[0] * v[1] == 0,
         lambda: rng.choice([sp.Matrix([0, t(), t()]), sp.Matrix([t(), 0, t()])])),
        ("$\\{(x, y, z) : z = x^2\\}$", lambda v: v[2] == v[0] ** 2, lambda: (lambda x: sp.Matrix([x, t(), x ** 2]))(t())),
        ("$\\{(x, y, z) : x \\ge 0\\}$", lambda v: v[0] >= 0, lambda: sp.Matrix([abs(t()), t(), t()])),
        (f"$\\{{(x, y, z) : x = {lin(0, a)} \\text{{ and }} z = {lin(0, b)}\\}}$", lambda v: v[0] == a * v[1] and v[2] == b * v[1],
         lambda: (lambda y: sp.Matrix([a * y, y, b * y]))(t())),
        ("$\\{(x, y, z) : x + y + z = 0 \\text{ and } x = z\\}$", lambda v: v[0] + v[1] + v[2] == 0 and v[0] == v[2],
         lambda: (lambda x: sp.Matrix([x, -2 * x, x]))(t())),
        ("$\\{(x, y, z) : |x| = |y|\\}$", lambda v: abs(v[0]) == abs(v[1]),
         lambda: (lambda x: sp.Matrix([x, rng.choice([x, -x]), t()]))(t())),
        ("$\\{(x, y, z) : x, y, z \\text{ are integers}\\}$", lambda v: all(sp.sympify(e).is_integer for e in v), lambda: sp.Matrix([t(), t(), t()])),
    ]
    return sets


def is_subspace(pred, gen, trials=60) -> bool:
    if not pred(sp.zeros(3, 1)):
        return False
    for _ in range(trials):
        u, v = gen(), gen()
        assert pred(u) and pred(v)
        if not pred(u + v) or not pred(sp.Rational(1, 2) * u) or not pred(-3 * u):
            return False
    return True


def subspace_mcq(rng, diff):
    raw = r3_sets(rng)
    misses0 = {txt for txt, p, g in raw if not p(sp.zeros(3, 1))}
    sets = [(txt, is_subspace(p, g)) for txt, p, g in raw]
    good = [s for s in sets if s[1]]
    bad = [s for s in sets if not s[1]]
    correct = rng.choice(good)[0]
    d = [s[0] for s in rng.sample(bad, 3)]
    stem = "Which of the following is a subspace of $\\mathbb{R}^3$?"
    m = meta(W, "subspace-test", "subspace test in R^3", "m2w3-subspace-mcq", diff, conf="inferred",
             trap="a plane that misses the origin" if misses0 & set(d) else None,
             hint="Check that 0 is in the set, then closure under addition and scalar multiples.",
             expl=f"{correct} is defined by homogeneous linear equations, so it contains 0 and is closed under addition and scaling. Each other set fails one test (verified with explicit counterexamples).")
    return mcq(m, stem, correct, d, rng)


def subspace_msq(rng):
    sets = [(txt, is_subspace(p, g)) for txt, p, g in r3_sets(rng)]
    opts = rng.sample(sets, 4)
    if not any(c for _, c in opts) or all(c for _, c in opts):
        return subspace_msq(rng)
    stem = "Select all subsets that are subspaces of $\\mathbb{R}^3$."
    m = meta(W, "subspace-test", "subspace test in R^3", "m2w3-subspace-msq", "medium", conf="inferred",
             trap="xy = 0 contains 0 and is closed under scaling but not under addition" if any("xy = 0" in t for t, _ in opts) else None,
             hint="Zero vector, closed under +, closed under scalar multiplication: all three are needed.",
             expl="Subspaces here: " + (", ".join(t for t, c in opts if c) or "none") + ". Every other set fails a closure test or misses 0.")
    return msq(m, stem, opts, rng)


M2_SETS = [
    ("all $2 \\times 2$ symmetric matrices", True),
    ("all $2 \\times 2$ matrices with trace $0$", True),
    ("all $2 \\times 2$ upper triangular matrices", True),
    ("all $2 \\times 2$ matrices with determinant $0$", False),
    ("all invertible $2 \\times 2$ matrices", False),
    ("all $2 \\times 2$ matrices whose entries add up to $1$", False),
    ("all $2 \\times 2$ matrices $A$ with $A^2 = A$", False),
]


def m2_check(txt) -> bool:
    """Verify the truth values of M2_SETS with sympy (generic element or explicit counterexample)."""
    a, b, c, d, e, f, g, h, k = sp.symbols("a b c d e f g h k")
    A, B = sp.Matrix([[a, b], [c, d]]), sp.Matrix([[e, f], [g, h]])
    if "symmetric" in txt:
        S1, S2 = sp.Matrix([[a, b], [b, d]]), sp.Matrix([[e, f], [f, h]])
        return (S1 + k * S2).T == S1 + k * S2
    if "trace" in txt:
        return sp.simplify((sp.Matrix([[a, b], [c, -a]]) + k * sp.Matrix([[e, f], [g, -e]])).trace()) == 0
    if "upper" in txt:
        return (sp.Matrix([[a, b], [0, d]]) + k * sp.Matrix([[e, f], [0, h]]))[1, 0] == 0
    if "determinant" in txt:
        return (sp.Matrix([[1, 0], [0, 0]]) + sp.Matrix([[0, 0], [0, 1]])).det() == 0
    if "invertible" in txt:
        return sp.zeros(2).det() != 0
    if "add up" in txt:
        return sum(sp.zeros(2)) == 1
    if "A^2" in txt:
        I = sp.eye(2)
        return (2 * I) ** 2 == 2 * I
    raise ValueError(txt)


def matrix_subspace_mcq(rng):
    for t, v in M2_SETS:
        assert m2_check(t) == v, t
    good = rng.choice([s for s in M2_SETS if s[1]])[0]
    bad = [s[0] for s in rng.sample([s for s in M2_SETS if not s[1]], 3)]
    stem = "Which of the following is a subspace of the vector space of all $2 \\times 2$ real matrices?"
    m = meta(W, "subspace-test", "subspaces of matrix spaces", "m2w3-matrix-subspace", "medium", conf="inferred",
             trap="det(A) = 0 matrices contain 0 but are not closed under addition",
             hint="Try adding two simple members, e.g. diag(1, 0) and diag(0, 1).",
             expl=f"The set of {good} is closed under addition and scaling (checked on generic members). The others fail: " + "; ".join(
                 {"all $2 \\times 2$ matrices with determinant $0$": "diag(1,0) + diag(0,1) = I has det 1",
                  "all invertible $2 \\times 2$ matrices": "it does not contain the zero matrix",
                  "all $2 \\times 2$ matrices whose entries add up to $1$": "the zero matrix is missing (entries add to 0)",
                  "all $2 \\times 2$ matrices $A$ with $A^2 = A$": "I is in it but (2I)^2 = 4I is not 2I"}[b] for b in bad) + ".")
    return mcq(m, stem, f"The set of {good}", [f"The set of {b}" for b in bad], rng)


# ---------------------------------------------------------------- non-standard operations on R^2
AXIOMS = {
    "comm": "$u \\oplus v = v \\oplus u$ for all $u, v$",
    "one": "$1 \\odot u = u$ for all $u$",
    "dist_scalar": "$(k + l) \\odot u = (k \\odot u) \\oplus (l \\odot u)$ for all scalars $k, l$",
    "dist_vector": "$k \\odot (u \\oplus v) = (k \\odot u) \\oplus (k \\odot v)$ for all $k$",
    "assoc_scalar": "$k \\odot (l \\odot u) = (kl) \\odot u$ for all $k, l$",
}
OPS = [  # (description, add, smul)
    ("$(a, b) \\oplus (c, d) = (a + c, b + d)$ and $k \\odot (a, b) = (ka, b)$", lambda u, v: (u[0] + v[0], u[1] + v[1]), lambda k, u: (k * u[0], u[1])),
    ("$(a, b) \\oplus (c, d) = (a + c, b + d)$ and $k \\odot (a, b) = (k^2 a, k^2 b)$", lambda u, v: (u[0] + v[0], u[1] + v[1]), lambda k, u: (k ** 2 * u[0], k ** 2 * u[1])),
    ("$(a, b) \\oplus (c, d) = (a + c, b + d)$ and $k \\odot (a, b) = (0, 0)$", lambda u, v: (u[0] + v[0], u[1] + v[1]), lambda k, u: (0, 0)),
    ("$(a, b) \\oplus (c, d) = (a + 2c, b + 2d)$ and $k \\odot (a, b) = (ka, kb)$", lambda u, v: (u[0] + 2 * v[0], u[1] + 2 * v[1]), lambda k, u: (k * u[0], k * u[1])),
]


def axiom_holds(name, add, smul) -> bool:
    a, b, c, d, k, l = sp.symbols("a b c d k l")
    u, v = (a, b), (c, d)
    eq = lambda p, q: all(sp.expand(x - y) == 0 for x, y in zip(p, q))
    return {
        "comm": lambda: eq(add(u, v), add(v, u)),
        "one": lambda: eq(smul(1, u), u),
        "dist_scalar": lambda: eq(smul(k + l, u), add(smul(k, u), smul(l, u))),
        "dist_vector": lambda: eq(smul(k, add(u, v)), add(smul(k, u), smul(k, v))),
        "assoc_scalar": lambda: eq(smul(k, smul(l, u)), smul(k * l, u)),
    }[name]()


def axiom_fail(rng, diff):
    while True:
        desc, add, smul = rng.choice(OPS)
        status = {n: axiom_holds(n, add, smul) for n in AXIOMS}
        fails = [n for n, ok in status.items() if not ok]
        holds = [n for n, ok in status.items() if ok]
        if fails and len(holds) >= 3:
            break
    f = rng.choice(fails)
    stem = f"On $\\mathbb{{R}}^2$ define {desc}. Which of the following vector space axioms **fails**?"
    m = meta(W, "vector-space-axioms", "vector space axioms with non-standard operations", "m2w3-axiom-fail", diff,
             hint="Write both sides of each axiom with symbols (a, b), (c, d), k, l and compare.",
             expl="Checked symbolically: " + "; ".join(f"{AXIOMS[n]}: {'holds' if status[n] else 'fails'}" for n in AXIOMS) + ".")
    return mcq(m, stem, AXIOMS[f], [AXIOMS[h] for h in rng.sample(holds, 3)], rng)


# ---------------------------------------------------------------- combinations, span, dependence
def lincomb_coeff(rng, n, diff):
    while True:
        U = rmat(rng, 3, n, -3, 4)
        if U.rank() == n:
            break
    coef = sp.Matrix([rng.choice([-3, -2, -1, 1, 2, 3, 4]) for _ in range(n)])
    v = U * coef
    k = rng.randrange(n)
    names = ["u", "v", "w"][:n]
    vecs = ", ".join(f"${names[i]} = {vt(U[:, i])}$" for i in range(n))
    comb = " + ".join(f"{s}{names[i]}" for i, s in enumerate(["a", "b", "c"][:n]))
    stem = f"Let {vecs}. The vector ${vt(v)}$ can be written as ${comb}$. Find ${['a', 'b', 'c'][k]}$."
    m = meta(W, "linear-independence", "linear combinations", "m2w3-lincomb", diff, conf="inferred",
             hint="Set up one equation per component and solve the small system.",
             expl=f"Solving gives $({', '.join(['a', 'b', 'c'][:n])}) = ({', '.join(fmt(x) for x in coef)})$ (unique since the vectors are independent).")
    return nat(m, stem, coef[k])


def in_span_mcq(rng):
    while True:
        U = rmat(rng, 3, 2, -3, 4)
        if U.rank() == 2:
            break
    inside = U * sp.Matrix([rng.choice([-2, -1, 1, 2, 3]), rng.choice([-2, 1, 2, 3])])
    outs = []
    while len(outs) < 3:
        w = inside + rvec(rng, 3, -2, 3)
        if U.row_join(w).rank() == 3 and vt(w) not in outs:
            outs.append(vt(w))
    stem = f"Which vector lies in $\\operatorname{{span}}\\{{{vt(U[:, 0])}, {vt(U[:, 1])}\\}}$?"
    m = meta(W, "linear-independence", "membership in a span", "m2w3-in-span", "medium", conf="inferred",
             trap="options close to a genuine combination",
             hint="w is in the span iff the 3 x 3 matrix [u v w] has determinant 0.",
             expl=f"${vt(inside)}$ is a combination of the two vectors (det of $[u\\ v\\ w]$ is 0); the others give non-zero determinants.")
    return mcq(m, stem, f"${vt(inside)}$", [f"${o}$" for o in outs], rng)


def span_param(rng):
    c = sp.Symbol("c")
    while True:
        U = rmat(rng, 3, 2, -3, 4)
        if U.rank() == 2:
            break
    p, q = rng.randint(-4, 5), rng.randint(-4, 5)
    w = sp.Matrix([p, q, c])
    sol = sp.solve(U.row_join(w).det(), c)
    if len(sol) != 1:
        return span_param(rng)
    c0 = sol[0]
    stem = f"For which value of $c$ does $({p}, {q}, c)$ lie in the span of ${vt(U[:, 0])}$ and ${vt(U[:, 1])}$?" + (" (correct to two decimal places)" if not c0.is_integer else "")
    m = meta(W, "linear-independence", "membership in a span", "m2w3-span-param", "hard", conf="inferred",
             hint="Three vectors in R^3 are dependent exactly when their determinant is 0.",
             expl=f"$\\det[u\\ v\\ w] = {sp.latex(sp.expand(U.row_join(w).det()))} = 0$ gives $c = {fmt(c0)}$.")
    return nat(m, stem, c0, tolerance=0.01 if not c0.is_integer else 0.0)


def dependent_k(rng, diff):
    k = sp.Symbol("k")
    while True:
        u1, u2 = rvec(rng, 3, -3, 4), rvec(rng, 3, -3, 4)
        pos = rng.randrange(3)
        u3 = rvec(rng, 3, -3, 4)
        u3 = u3.copy()
        u3[pos] = k
        M = u1.row_join(u2).row_join(u3)
        sol = sp.solve(M.det(), k)
        if len(sol) == 1 and sol[0].is_integer and sp.Matrix.hstack(u1, u2).rank() == 2:
            break
    k0 = sol[0]
    stem = f"Find $k$ such that the vectors ${vt(u1)}$, ${vt(u2)}$ and ${vt(u3)}$ are linearly dependent."
    m = meta(W, "linear-independence", "dependence with a parameter", "m2w3-dependent-k", diff,
             hint="Put the vectors as columns; dependent means the determinant is 0.",
             expl=f"$\\det = {sp.latex(sp.expand(M.det()))} = 0$ gives $k = {fmt(k0)}$.")
    return nat(m, stem, k0)


def dependent_k_count(rng):
    k = sp.Symbol("k")
    while True:
        a, b = rng.randint(-3, 3), rng.randint(-3, 3)
        M = sp.Matrix([[1, k, a], [k, 1, b], [0, 1, k]])
        sol = [s for s in sp.solve(M.det(), k) if s.is_real]
        if len(sp.solve(M.det(), k)) >= 2:
            break
    n = len(set(sol))
    stem = f"For how many real values of $k$ are the columns of ${mat(M)}$ linearly dependent?"
    m = meta(W, "linear-independence", "dependence with a parameter", "m2w3-dependent-count", "hard", trap="complex roots of the determinant do not count",
             hint="Expand the determinant as a polynomial in k and count its REAL roots.",
             expl=f"$\\det = {sp.latex(sp.expand(M.det()))}$, which has {n} distinct real root(s).")
    return nat(m, stem, n)


def dependency_relation(rng):
    while True:
        U = rmat(rng, 3, 2, -3, 4)
        if U.rank() == 2:
            break
    a, b = rng.choice([-2, -1, 1, 2, 3]), rng.choice([-3, -1, 1, 2])
    w = U * sp.Matrix([a, b])
    stem = f"The vectors $u = {vt(U[:, 0])}$, $v = {vt(U[:, 1])}$, $w = {vt(w)}$ are linearly dependent, with $w = \\alpha u + \\beta v$. Find $\\alpha + \\beta$."
    m = meta(W, "linear-independence", "finding a dependency relation", "m2w3-dependency", "easy",
             hint="Solve w = alpha u + beta v from two components and check the third.",
             expl=f"$\\alpha = {a}$, $\\beta = {b}$, so $\\alpha + \\beta = {a + b}$.")
    return nat(m, stem, a + b)


def max_independent(rng):
    r = rng.choice([2, 3])
    while True:
        base = rmat(rng, 3, r, -3, 4)
        if base.rank() == r:
            break
    extra = base * rmat(rng, r, 4 - r, -2, 3, nonzero=True)
    V = base.row_join(extra)
    cols = list(range(4))
    rng.shuffle(cols)
    V = V.extract(list(range(3)), cols)
    listing = ", ".join(f"${vt(V[:, j])}$" for j in range(4))
    stem = f"What is the largest number of linearly independent vectors that can be chosen from {listing}?"
    m = meta(W, "linear-independence", "largest independent subset", "m2w3-max-independent", "medium", conf="inferred",
             trap="four vectors in R^3, but the answer is not automatically 3",
             hint="It is the rank of the matrix with these vectors as columns.",
             expl=f"The $3 \\times 4$ matrix of these columns has rank {V.rank()}, so at most {V.rank()} of them are independent.")
    return nat(m, stem, V.rank())


def poly_coeff(rng):
    x = sp.Symbol("x")
    basis = [1 + x, x + x ** 2, 1 + x ** 2] if rng.random() < 0.5 else [1, 1 + x, 1 + x + x ** 2]
    coef = [rng.choice([-3, -2, -1, 1, 2, 3, 4]) for _ in range(3)]
    p = sp.expand(sum(c * b for c, b in zip(coef, basis)))
    k = rng.randrange(3)
    names = ["a", "b", "c"]
    stem = f"Write $p(x) = {sp.latex(p)}$ as $a({sp.latex(basis[0])}) + b({sp.latex(basis[1])}) + c({sp.latex(basis[2])})$. Find ${names[k]}$."
    m = meta(W, "linear-independence", "linear combinations of polynomials", "m2w3-poly-coeff", "medium", conf="inferred",
             hint="Compare coefficients of 1, x and x^2.",
             expl=f"Matching coefficients gives $(a, b, c) = ({', '.join(map(str, coef))})$.")
    return nat(m, stem, coef[k])


def matrix_coeff(rng):
    Ms = [sp.Matrix([[1, 0], [0, 1]]), sp.Matrix([[1, 1], [0, 0]]), sp.Matrix([[0, 1], [1, 0]])]
    coef = [rng.choice([-3, -2, -1, 1, 2, 3]) for _ in range(3)]
    T = sum((c * M for c, M in zip(coef, Ms)), sp.zeros(2))
    k = rng.randrange(3)
    stem = f"Find $\\beta$ such that ${mat(T)} = \\alpha {mat(Ms[0])} + \\beta {mat(Ms[1])} + \\gamma {mat(Ms[2])}$." if k == 1 else \
        f"Find $\\{'alpha' if k == 0 else 'gamma'}$ such that ${mat(T)} = \\alpha {mat(Ms[0])} + \\beta {mat(Ms[1])} + \\gamma {mat(Ms[2])}$."
    m = meta(W, "linear-independence", "linear combinations of matrices", "m2w3-matrix-coeff", "easy", conf="inferred",
             hint="Compare entry by entry: four equations, three unknowns.",
             expl=f"Entry-wise comparison gives $(\\alpha, \\beta, \\gamma) = ({', '.join(map(str, coef))})$.")
    return nat(m, stem, coef[k])


def indep_sets(rng):
    """Candidate sets as (text, independent?) verified by rank."""
    out = []
    kinds = ["r2", "r3", "r3dep", "r3zero", "r3four", "r3pair"]
    rng.shuffle(kinds)
    for kind in kinds:
        if kind == "r2":
            U = rmat(rng, 2, 2, -4, 5)
        elif kind == "r3":
            U = rmat(rng, 3, 3, -3, 4)
        elif kind == "r3dep":
            B = rmat(rng, 3, 2, -3, 4)
            U = B.row_join(B * sp.Matrix([rng.choice([1, 2, -1]), rng.choice([1, -2, 3])]))
        elif kind == "r3zero":
            U = rmat(rng, 3, 1, -3, 4).row_join(sp.zeros(3, 1)).row_join(rmat(rng, 3, 1, -3, 4))
        elif kind == "r3four":
            U = rmat(rng, 3, 4, -3, 4)
        else:
            u = rvec(rng, 3, -3, 4)
            U = u.row_join(rng.choice([2, -1, 3]) * u)
        txt = "$\\{" + ", ".join(vt(U[:, j]) for j in range(U.cols)) + "\\}$"
        out.append((txt, U.rank() == U.cols))
    return out


def independent_mcq(rng):
    for _ in range(50):
        sets = indep_sets(rng)
        good = [s for s in sets if s[1]]
        bad = [s for s in sets if not s[1]]
        if good and len(bad) >= 3:
            break
    correct = good[0][0]
    stem = "Which of the following sets of vectors is linearly independent?"
    m = meta(W, "linear-independence", "testing independence", "m2w3-independent-mcq", "easy",
             hint="Zero vector, scalar multiples, or more vectors than the dimension all force dependence.",
             expl=f"{correct} has full column rank; each other set has rank smaller than its size (checked by row reduction).")
    return mcq(m, stem, correct, [b[0] for b in bad[:3]], rng)


def independent_msq(rng, diff):
    sets = indep_sets(rng)[:4]
    if not any(c for _, c in sets) or all(c for _, c in sets):
        return independent_msq(rng, diff)
    stem = "Select all linearly independent sets."
    m = meta(W, "linear-independence", "testing independence", "m2w3-independent-msq", diff, methods=["spot-dependence"],
             trap="a set containing the zero vector" if any("0, 0, 0" in t for t, _ in sets) else None,
             hint="Look for the zero vector, multiples, and too many vectors before computing anything.",
             expl="Independent: " + (", ".join(t for t, c in sets if c) or "none") + " (rank equals the number of vectors).")
    return msq(m, stem, sets, rng)


def dependent_statements(rng):
    while True:
        U = rmat(rng, 3, 2, -3, 4)
        if U.rank() == 2:
            break
    w = U * sp.Matrix([rng.choice([1, 2, -1]), rng.choice([-2, 1, 3])])
    V = U.row_join(w)
    names = "$v_1 = " + vt(U[:, 0]) + "$, $v_2 = " + vt(U[:, 1]) + "$, $v_3 = " + vt(w) + "$"
    facts = [
        ("$\\{v_1, v_2, v_3\\}$ is linearly independent", V.rank() == 3),
        ("$v_3 \\in \\operatorname{span}\\{v_1, v_2\\}$", V.rank() == U.rank()),
        ("$\\{v_1, v_2\\}$ is linearly independent", U.rank() == 2),
        ("$\\operatorname{span}\\{v_1, v_2, v_3\\} = \\mathbb{R}^3$", V.rank() == 3),
        ("$v_1 \\in \\operatorname{span}\\{v_2, v_3\\}$", V.extract([0, 1, 2], [1, 2]).row_join(U[:, 0]).rank() == V.extract([0, 1, 2], [1, 2]).rank()),
    ]
    opts = rng.sample(facts, 4)
    if not any(c for _, c in opts):
        return dependent_statements(rng)
    stem = f"Let {names}. Select all true statements."
    m = meta(W, "linear-independence", "dependence and span", "m2w3-dep-statements", "medium",
             hint="Find the rank of [v1 v2 v3] first; most statements follow from it.",
             expl=f"rank$[v_1\\ v_2\\ v_3] = {V.rank()}$ because $v_3$ is a combination of $v_1$ and $v_2$; " + "; ".join(f"{t}: {'true' if c else 'false'}" for t, c in opts) + ".")
    return msq(m, stem, opts, rng)


THEORY = [
    ("Any set of vectors containing the zero vector is linearly dependent.", True, "$1\\cdot 0 = 0$ is a non-trivial relation."),
    ("Every subset of a linearly independent set is linearly independent.", True, "A relation in the subset is a relation in the whole set."),
    ("Every superset of a linearly independent set is linearly independent.", False, "Add a multiple of an existing vector."),
    ("Any 4 vectors in $\\mathbb{R}^3$ are linearly dependent.", True, "At most 3 pivots among 4 columns."),
    ("If $\\{u, v\\}$ and $\\{v, w\\}$ are independent, then $\\{u, v, w\\}$ is independent.", False, "Take $w = u$."),
    ("The union of two subspaces of $\\mathbb{R}^2$ is always a subspace.", False, "x-axis $\\cup$ y-axis is not closed under addition."),
    ("The intersection of two subspaces is always a subspace.", True, "Closure holds in both, hence in the intersection."),
    ("Two non-zero vectors are dependent exactly when one is a scalar multiple of the other.", True, "A relation $au + bv = 0$ with $a \\ne 0$ gives $u = -(b/a)v$."),
    ("A line in $\\mathbb{R}^2$ not passing through the origin is a subspace.", False, "It does not contain 0."),
    ("The set of all polynomials of degree exactly 2 is a subspace of all polynomials.", False, "It misses 0, and $x^2 + (-x^2) = 0$ has degree less than 2."),
]


_USED: list = []


def theory_pq(rng, diff):
    want = rng.choice([(True, False), (False, True), (True, True), (False, False)])
    p = rng.choice([s for s in THEORY if s[1] == want[0] and s not in _USED])
    q = rng.choice([s for s in THEORY if s[1] == want[1] and s is not p and s not in _USED])
    _USED.extend([p, q])
    tp = pq_topics(W, THEORY, p, q)
    stem = f"- P: {p[0]}\n- Q: {q[0]}\n\nWhich option is correct?"
    m = meta(W, tp, "theory of dependence and subspaces", "m2w3-theory-pq", diff, conf="inferred", source="independent_solve_match",
             hint="For a 'false' claim one counterexample is enough.",
             expl=f"P is {'true' if p[1] else 'false'}: {p[2]} Q is {'true' if q[1] else 'false'}: {q[2]}")
    return mcq_fixed(m, stem, PQ_OPTIONS, truth_label(p[1], q[1]))


def comp_group(rng):
    a = sp.Symbol("a")
    while True:
        p1, p2 = rng.randint(1, 3), rng.randint(-2, 3)
        u1 = sp.Matrix([1, p1, a])
        u2 = sp.Matrix([0, 1, p2])
        s, t = rng.choice([1, 2, -1]), rng.choice([1, 2, 3, -1])
        target = s * sp.Matrix([1, p1, 0]) + t * u2  # u3 = s*u1 + t*u2 when a = a0
        a0 = rng.choice([1, 2, -1, 3])
        u3 = sp.Matrix([target[0], target[1], s * a0 + t * p2])
        M = u1.row_join(u2).row_join(u3)
        sol = sp.solve(M.det(), a)
        if sol == [a0]:
            break
    shared = f"Let $u_1 = (1, {p1}, a)$, $u_2 = {vt(u2)}$ and $u_3 = {vt(u3)}$, where $a$ is real."
    pm = meta(W, "linear-independence", "dependence with a parameter", "m2w3-comp-dep", "hard",
              hint="The determinant of [u1 u2 u3] is linear in a.", expl=f"$\\det[u_1\\ u_2\\ u_3] = {sp.latex(sp.expand(M.det()))}$.")
    c1 = nat(meta(W, "linear-independence", "dependence with a parameter", "m2w3-comp-dep-a", "medium",
                  hint="Dependent iff the determinant is 0.", expl=f"$\\det = {sp.latex(sp.expand(M.det()))} = 0$ at $a = {a0}$."),
             "Find the value of $a$ for which $\\{u_1, u_2, u_3\\}$ is linearly dependent.", a0)
    c2 = nat(meta(W, "linear-independence", "dependence with a parameter", "m2w3-comp-dep-b", "hard",
                  hint="Match the first component to get the coefficient of u1.", expl=f"$u_3 = {s}u_1 {'+' if t > 0 else '-'} {abs(t)}u_2$ at $a = {a0}$, so $\\lambda = {s}$."),
             "For that value of $a$, $u_3 = \\lambda u_1 + \\mu u_2$. Find $\\lambda$.", s)
    dim = M.subs(a, a0).rank()
    c3 = mcq(meta(W, "linear-independence", "dimension of a span", "m2w3-comp-dep-c", "easy",
                  hint="Find the rank of [u1 u2 u3] at that value of a.", expl=f"rank$[u_1\\ u_2\\ u_3] = {dim}$ at $a = {a0}$, so the span is a plane through 0."),
             "For that value of $a$, what is $\\operatorname{span}\\{u_1, u_2, u_3\\}$?",
             "A plane through the origin", ["A line through the origin", "All of $\\mathbb{R}^3$", "Only the zero vector", "Two different planes through the origin"], rng)
    return comprehension(pm, shared, [c1, c2, c3])


def generate(rng: random.Random) -> list[dict]:
    _USED.clear()
    items = [
        subspace_mcq(rng, "easy"), subspace_mcq(rng, "medium"), matrix_subspace_mcq(rng),
        subspace_msq(rng), subspace_msq(rng),
        axiom_fail(rng, "hard"), axiom_fail(rng, "hard"),
        lincomb_coeff(rng, 2, "easy"), lincomb_coeff(rng, 3, "medium"),
        in_span_mcq(rng), in_span_mcq(rng), span_param(rng),
        dependent_k(rng, "medium"), dependent_k(rng, "easy"), dependent_k_count(rng),
        dependency_relation(rng), max_independent(rng), max_independent(rng),
        poly_coeff(rng), matrix_coeff(rng),
        independent_mcq(rng), independent_mcq(rng),
        independent_msq(rng, "easy"), independent_msq(rng, "medium"),
        dependent_statements(rng), dependent_statements(rng),
        theory_pq(rng, "hard"), theory_pq(rng, "easy"),
    ]
    items += [subspace_mcq(rng, "easy")]
    items += comp_group(rng)
    return items
