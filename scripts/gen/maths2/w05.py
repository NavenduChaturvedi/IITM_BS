"""Maths 2, Week 5: Rank and nullity of a matrix; introduction to linear transformation.

Official week text: null space (finding nullity and a basis); linear mapping; linear transformation.
Sub-topics: null space basis and membership (official) | nullity (official) | rank-nullity (inferred) |
is a map linear? (official: linear mapping) | matrix of a map w.r.t. standard bases (inferred) |
T from its values on a basis (inferred) | composition (inferred) | theory (inferred).
Linearity is checked symbolically: T(a u + b v) - a T(u) - b T(v) == 0 for symbolic u, v, a, b.
"""
from __future__ import annotations

import random

import sympy as sp

from scripts.gen.lib import comprehension, mat, mcq, mcq_fixed, msq, nat, pick
from scripts.gen.maths2._util import pq_topics, PQ_OPTIONS, fmt, lin_tex, meta, rmat, rvec, truth_label

W = 5
X, Y, Z = sp.symbols("x y z")


def vt(v) -> str:
    return "(" + ", ".join(fmt(x) for x in v) + ")"


def rank_r(rng, rows, cols, r, lo=-3, hi=4):
    while True:
        M = rmat(rng, rows, r, lo, hi) * rmat(rng, r, cols, -2, 3)
        if M.rank() == r and all(any(M[:, j]) for j in range(cols)) and all(any(M[i, :]) for i in range(rows)) and max(abs(x) for x in M) <= 12:
            return M


def int_null_basis(A):
    out = []
    for v in A.nullspace():
        v = v * sp.lcm([sp.fraction(x)[1] for x in v])
        g = sp.gcd(list(v))
        out.append(v / g if g else v)
    return out


def is_linear(exprs, vars_) -> bool:
    a, b = sp.symbols("alpha beta")
    u = sp.symbols(f"u0:{len(vars_)}")
    v = sp.symbols(f"v0:{len(vars_)}")
    T = lambda pt: [e.subs(dict(zip(vars_, pt)), simultaneous=True) for e in exprs]
    lhs = T([a * ui + b * vi for ui, vi in zip(u, v)])
    rhs = [a * p + b * q for p, q in zip(T(u), T(v))]
    return all(sp.simplify(sp.expand(l - r)) == 0 for l, r in zip(lhs, rhs))


def map_tex(exprs, vars_=(X, Y)) -> str:
    args = ", ".join(str(v) for v in vars_)
    return f"T({args}) = (" + ", ".join(sp.latex(e) for e in exprs) + ")"


def candidate_maps(rng):
    a, b, c = rng.choice([2, 3, -1]), rng.choice([1, -2, 4]), rng.choice([1, 2, 5])
    return [
        [a * X + b * Y, c * Y],
        [X - b * Y, a * X],
        [X + c, Y],
        [X * Y, X],
        [X ** 2, Y],
        [sp.Abs(X), Y],
        [a * X, X + Y + 1],
        [sp.sin(X) if rng.random() < 0.5 else sp.exp(X) - 1, Y],
        [0 * X, b * Y],
    ]


def linear_mcq(rng, diff):
    maps = [(m, is_linear(m, (X, Y))) for m in candidate_maps(rng)]
    good = rng.choice([m for m, ok in maps if ok])
    bad = rng.sample([m for m, ok in maps if not ok], 3)
    stem = "Which of the following maps $T: \\mathbb{R}^2 \\to \\mathbb{R}^2$ is linear?"
    m = meta(W, "linear-map-definition", "is a map linear?", "m2w5-linear-mcq", diff,
             trap="a constant term makes T(0) != 0" if any(any(e.has(sp.Integer) and not e.is_polynomial(X, Y) or (sp.Poly(e, X, Y).coeff_monomial(1) != 0 if e.is_polynomial(X, Y) else False) for e in m_) for m_ in bad) else None,
             hint="Linear maps send 0 to 0 and have only degree-1 terms (no constants, products, powers, absolute values).",
             expl=f"${map_tex(good)}$ satisfies $T(\\alpha u + \\beta v) = \\alpha T(u) + \\beta T(v)$ (checked symbolically); every other map fails it.")
    return mcq(m, stem, f"${map_tex(good)}$", [f"${map_tex(b)}$" for b in bad], rng)


def linear_msq(rng, diff):
    maps = [(f"${map_tex(m)}$", is_linear(m, (X, Y))) for m in rng.sample(candidate_maps(rng), 4)]
    if not any(c for _, c in maps) or all(c for _, c in maps):
        return linear_msq(rng, diff)
    stem = "Select all linear maps $T: \\mathbb{R}^2 \\to \\mathbb{R}^2$."
    m = meta(W, "linear-map-definition", "is a map linear?", "m2w5-linear-msq", diff,
             hint="Check T(0) = 0 first, then look for non-linear terms.",
             expl="Linear (verified symbolically): " + (", ".join(t for t, c in maps if c) or "none") + ".")
    return msq(m, stem, maps, rng)


def fail_reason(rng):
    c = rng.choice([1, 2, -3, 5])
    k = rng.choice([2, 3])
    T = [X + c, k * Y]
    assert not is_linear(T, (X, Y))
    stem = f"Why is ${map_tex(T)}$ not a linear map from $\\mathbb{{R}}^2$ to $\\mathbb{{R}}^2$?"
    m = meta(W, "linear-map-definition", "is a map linear?", "m2w5-fail-reason", "medium",
             trap="it is a translation of a linear map",
             hint="What does T do to the zero vector?",
             expl=f"$T(0, 0) = ({c}, 0) \\ne (0, 0)$, and every linear map sends 0 to 0.")
    return mcq(m, stem, "$T(0, 0) \\ne (0, 0)$", ["$T$ is not one-to-one", "$T$ is not onto $\\mathbb{R}^2$", "$T$ has a non-trivial null space", "The second component is scaled"], rng)


def std_matrix(rng):
    while True:
        A = rmat(rng, 3, 3, -3, 4)
        if A != A.T and sum(1 for x in A if x == 0) <= 3:
            break
    exprs = [lin_tex(list(A[i, :]), "xyz") for i in range(3)]
    stem = f"Let $T(x, y, z) = ({', '.join(exprs)})$. Which matrix $A$ satisfies $T(v) = Av$ (vectors as columns)?"
    m = meta(W, "transformation-to-matrix", "matrix of a linear map (standard basis)", "m2w5-std-matrix", "easy", conf="inferred",
             methods=["transformation-outputs-to-rows"],
             hint="Output component i becomes row i.",
             expl=f"Row $i$ of $A$ holds the coefficients of $x, y, z$ in component $i$: $A = {mat(A)}$.")
    return mcq(m, stem, f"${mat(A)}$", pick(f"${mat(A)}$", [f"${mat(A.T)}$", f"${mat(A[::-1, :])}$", f"${mat(-A)}$", f"${mat(A[:, ::-1])}$"]), rng)


def matrix_entry(rng):
    A = rmat(rng, 2, 3, -4, 5, nonzero=True)
    exprs = [lin_tex(list(A[i, :]), "xyz") for i in range(2)]
    i, j = rng.randrange(2), rng.randrange(3)
    stem = f"$T: \\mathbb{{R}}^3 \\to \\mathbb{{R}}^2$ is $T(x, y, z) = ({', '.join(exprs)})$. Find the $({i + 1}, {j + 1})$ entry of its matrix with respect to the standard bases."
    m = meta(W, "transformation-to-matrix", "matrix of a linear map (standard basis)", "m2w5-matrix-entry", "easy", conf="inferred",
             methods=["transformation-outputs-to-rows"], hint="The matrix is 2 x 3: rows are output components, columns are x, y, z.",
             expl=f"The matrix is ${mat(A)}$; its $({i + 1}, {j + 1})$ entry is ${fmt(A[i, j])}$.")
    return nat(m, stem, A[i, j])


def image_of_vector(rng):
    A = rmat(rng, 2, 3, -3, 4, nonzero=True)
    v = rvec(rng, 3, -3, 4)
    w = A * v
    stem = f"$T: \\mathbb{{R}}^3 \\to \\mathbb{{R}}^2$ has matrix ${mat(A)}$ with respect to the standard bases. Find $T{vt(v)}$."
    m = meta(W, "transformation-to-matrix", "applying a linear map", "m2w5-image-of-vector", "easy", conf="inferred",
             hint="Multiply the matrix by the column vector.", expl=f"$A{vt(v)}^T = {vt(w)}$.")
    return mcq(m, stem, f"${vt(w)}$", pick(f"${vt(w)}$", [f"${vt(-w)}$", f"${vt(A[:, 0] * v[0] + A[:, 1] * v[1])}$", f"${vt([w[1], w[0]])}$", f"${vt(w + sp.Matrix([1, 0]))}$"]), rng)


def from_basis_values(rng, diff):
    while True:
        B = rmat(rng, 2, 2, -2, 3)
        if B.det() in (1, -1):
            break
    Tb = rmat(rng, 2, 2, -4, 5)  # columns: T(b1), T(b2)
    A = Tb * B.inv()
    v = rvec(rng, 2, -4, 5)
    while any(x == 0 for x in B.solve(v)):  # input must genuinely mix both given vectors
        v = rvec(rng, 2, -4, 5)
    w = A * v
    k = rng.randrange(2)
    stem = (f"$T: \\mathbb{{R}}^2 \\to \\mathbb{{R}}^2$ is linear with $T{vt(B[:, 0])} = {vt(Tb[:, 0])}$ and $T{vt(B[:, 1])} = {vt(Tb[:, 1])}$. "
            f"Find component {k + 1} of $T{vt(v)}$.")
    c = B.solve(v)
    m = meta(W, "transformation-to-matrix", "a linear map from its values on a basis", "m2w5-from-basis", diff, conf="inferred",
             trap="the given vectors are not the standard basis" if diff == "hard" else None,
             hint="Write the input as a combination of the given vectors, then use linearity.",
             expl=f"${vt(v)} = {fmt(c[0])}{vt(B[:, 0])} + ({fmt(c[1])}){vt(B[:, 1])}$, so $T{vt(v)} = {fmt(c[0])}{vt(Tb[:, 0])} + ({fmt(c[1])}){vt(Tb[:, 1])} = {vt(w)}$.")
    return nat(m, stem, w[k])


def composition(rng):
    A, B = rmat(rng, 2, 2, -3, 4, nonzero=True), rmat(rng, 2, 2, -3, 4, nonzero=True)
    v = rvec(rng, 2, -3, 4)
    w = B * (A * v)
    k = rng.randrange(2)
    S = [lin_tex(list(B[i, :]), "xy") for i in range(2)]
    T = [lin_tex(list(A[i, :]), "xy") for i in range(2)]
    stem = f"$T(x, y) = ({', '.join(T)})$ and $S(x, y) = ({', '.join(S)})$. Find component {k + 1} of $(S \\circ T){vt(v)}$."
    m = meta(W, "linear-map-definition", "composition of linear maps", "m2w5-composition", "medium", conf="inferred",
             trap="applying S first", hint="S o T means: apply T first, then S.",
             expl=f"$T{vt(v)} = {vt(A * v)}$ and then $S{vt(A * v)} = {vt(w)}$.")
    return nat(m, stem, w[k])


def nullity(rng, diff):
    rows, cols = (3, 4) if diff == "easy" else (4, 5)
    r = rng.choice([1, 2]) if diff == "easy" else rng.choice([2, 3])
    M = rank_r(rng, rows, cols, r)
    stem = f"Find the nullity of ${mat(M)}$."
    m = meta(W, "null-space", "nullity of a matrix", "m2w5-nullity", diff, methods=["row-proportionality-rank"],
             hint="Nullity = number of columns - rank.",
             expl=f"rank $= {r}$ and there are {cols} columns, so nullity $= {cols} - {r} = {cols - r}$.")
    return nat(m, stem, cols - r)


def rank_nullity(rng, variant):
    if variant == "matrix":
        m_, n_ = rng.choice([(5, 7), (4, 6), (6, 9), (3, 8)])
        r = rng.randint(2, min(m_, n_))
        stem = f"A ${m_} \\times {n_}$ matrix $A$ has rank ${r}$. What is the dimension of the null space of $A$?"
        ans = n_ - r
        expl = f"Rank-nullity uses the number of COLUMNS: nullity $= {n_} - {r} = {ans}$."
        trap = "using the number of rows"
        diff = "easy"
    else:
        n_, m_ = rng.choice([(5, 3), (6, 4), (7, 2), (4, 2)])
        stem = f"$T: \\mathbb{{R}}^{n_} \\to \\mathbb{{R}}^{m_}$ is a linear map that is onto. Find the nullity of $T$."
        ans = n_ - m_
        expl = f"Onto means rank $= {m_}$, so nullity $= {n_} - {m_} = {ans}$."
        trap = None
        diff = "medium"
    m = meta(W, "rank-nullity", "rank-nullity theorem", f"m2w5-rank-nullity-{variant}", diff, conf="inferred",
             methods=["check-onto-then-rank-nullity"] if variant != "matrix" else [], trap=trap,
             hint="rank + nullity = dimension of the domain (number of columns).", expl=expl)
    return nat(m, stem, ans)


def null_param(rng):
    k = sp.Symbol("k")
    while True:
        base = rmat(rng, 2, 3, -3, 4)
        if base.rank() < 2:
            continue
        a, b = rng.choice([1, 2, -1]), rng.choice([1, -1, 3])
        comb = a * base[0, :] + b * base[1, :]
        pos = rng.randrange(3)
        row3 = comb.copy()
        row3[pos] = k
        M = base.col_join(row3)
        sol = sp.solve(M.det(), k)
        if len(sol) == 1 and abs(sol[0]) <= 15:
            break
    stem = f"For which value of $k$ does ${mat(M)}$ have a non-trivial null space?"
    m = meta(W, "null-space", "nullity with a parameter", "m2w5-null-param", "hard",
             hint="A square matrix has a non-zero null vector exactly when det = 0.",
             expl=f"$\\det = {sp.latex(sp.expand(M.det()))} = 0$ at $k = {fmt(sol[0])}$; then the nullity is 1.")
    return nat(m, stem, sol[0])


def null_vector_coeff(rng):
    while True:
        M = rank_r(rng, 3, 3, 2)
        ns = M.nullspace()
        if len(ns) == 1 and ns[0][0] != 0:
            v = ns[0] / ns[0][0]
            if all(x.is_integer and abs(x) <= 9 for x in v):
                break
    k = rng.choice([1, 2])
    stem = f"The null space of ${mat(M)}$ is spanned by a single vector of the form $(1, a, b)$. Find ${'a' if k == 1 else 'b'}$."
    m = meta(W, "null-space", "basis of a null space", "m2w5-null-vector", "medium",
             hint="Solve Ax = 0 with x = 1.", expl=f"Row reduction gives the null vector ${vt(v)}$, so ${'a' if k == 1 else 'b'} = {fmt(v[k])}$.")
    return nat(m, stem, v[k])


def image_dim(rng):
    r = rng.choice([1, 2, 3])
    M = rank_r(rng, 3, 4, r)
    stem = f"$T: \\mathbb{{R}}^4 \\to \\mathbb{{R}}^3$ is $T(v) = Av$ with $A = {mat(M)}$. Find the dimension of the range of $T$."
    m = meta(W, "rank-nullity", "rank of a linear map", "m2w5-image-dim", "easy", conf="inferred",
             hint="The range is the column space of A.", expl=f"The column space has dimension rank$(A) = {r}$.")
    return nat(m, stem, r)


def null_basis_mcq(rng, diff):
    M = rank_r(rng, 2, 4, 2) if diff == "hard" else rank_r(rng, 2, 3, 1)
    ns = int_null_basis(M)
    good = "$\\{" + ", ".join(vt(v) for v in ns) + "\\}$"
    bad_v = rvec(rng, M.cols, -3, 4)
    while (M * bad_v).is_zero_matrix:
        bad_v = rvec(rng, M.cols, -3, 4)
    wrong = ["$\\{" + ", ".join(vt(v) for v in ns[:-1] + [bad_v]) + "\\}$",
             "$\\{" + vt(ns[0]) + "\\}$" if len(ns) > 1 else "$\\{" + vt(ns[0]) + ", " + vt(2 * ns[0]) + "\\}$",
             "$\\{" + ", ".join(vt(M[i, :]) for i in range(M.rows) if any(M[i, :])) + "\\}$",
             "$\\{" + ", ".join(vt(v) for v in ns + [ns[0] + ns[-1]]) + "\\}$"]
    stem = f"Which set is a basis of the null space of ${mat(M)}$?"
    m = meta(W, "null-space", "basis of a null space", "m2w5-null-basis", diff,
             hint="Solve Ax = 0: one basis vector per free variable.",
             expl=f"Nullity $= {len(ns)}$ and {good} is an independent set of solutions of $Ax = 0$.")
    return mcq(m, stem, good, pick(good, wrong), rng)


def null_members(rng, diff):
    M = rank_r(rng, 2, 3, rng.choice([1, 2]))
    ns = int_null_basis(M)
    ins = [ns[0] * c for c in (1, -2, 3)] + ([ns[0] + ns[1]] if len(ns) > 1 else [])
    opts = []
    for v in rng.sample(ins, 2):
        opts.append((f"${vt(v)}$", True))
    while len(opts) < 4:
        w = rvec(rng, 3, -3, 4)
        t = f"${vt(w)}$"
        if t not in [o[0] for o in opts]:
            opts.append((t, (M * w).is_zero_matrix))
    stem = f"Select all vectors in the null space of $A = {mat(M)}$."
    m = meta(W, "null-space", "membership in a null space", "m2w5-null-members", diff,
             hint="v is in the null space iff Av = 0: multiply and check.",
             expl="$Av = 0$ exactly for: " + ", ".join(t for t, c in opts if c) + ".")
    return msq(m, stem, opts, rng)


def rn_statements(rng, diff):
    r = rng.choice([2, 3])
    M = rank_r(rng, 3, 4, r)
    facts = [
        (f"The nullity of $T$ is {4 - r}", True),
        ("$T$ is onto $\\mathbb{R}^3$", r == 3),
        ("$T$ is one-to-one", False),
        (f"The rank of $T$ is {r}", True),
        (f"The nullity of $T$ is {r}", 4 - r == r),
        ("The null space of $T$ is $\\{0\\}$", False),
    ]
    opts = rng.sample(facts, 4)
    stem = f"$T: \\mathbb{{R}}^4 \\to \\mathbb{{R}}^3$ is $T(v) = Av$ with $A = {mat(M)}$. Select all true statements."
    m = meta(W, "rank-nullity", "rank-nullity theorem", "m2w5-rn-statements", diff, conf="inferred",
             trap="a map from R^4 to R^3 can never be one-to-one",
             hint="Find the rank; nullity = 4 - rank.", expl=f"rank $= {r}$, nullity $= {4 - r}$; the null space is non-zero, so $T$ is not one-to-one.")
    return msq(m, stem, opts, rng)


def impossible_nullity(rng):
    n_, m_ = rng.choice([(5, 3), (6, 4), (4, 2)])
    lo = n_ - m_
    stem = f"$T: \\mathbb{{R}}^{n_} \\to \\mathbb{{R}}^{m_}$ is linear. Which value is **impossible** for the nullity of $T$?"
    m = meta(W, "rank-nullity", "rank-nullity theorem", "m2w5-impossible-nullity", "medium", conf="inferred",
             hint="rank <= dim of the codomain, and nullity = dim domain - rank.",
             expl=f"rank $\\le {m_}$, so nullity $= {n_} - \\text{{rank}} \\ge {lo}$. Any value from {lo} to {n_} occurs, but {lo - 1} is impossible.")
    return mcq(m, stem, f"${lo - 1}$", [f"${v}$" for v in range(lo, n_ + 1)][:3], rng)


THEORY = [
    ("Every linear map sends the zero vector to the zero vector.", True, "$T(0) = T(0 \\cdot 0) = 0 \\cdot T(0) = 0$."),
    ("A linear map $T: \\mathbb{R}^3 \\to \\mathbb{R}^2$ can be one-to-one.", False, "Nullity $= 3 - \\text{rank} \\ge 1$."),
    ("A linear map $T: \\mathbb{R}^2 \\to \\mathbb{R}^3$ can be onto.", False, "Rank $\\le 2 < 3$."),
    ("The null space of an $m \\times n$ matrix is a subspace of $\\mathbb{R}^n$.", True, "It is the solution set of a homogeneous system in $n$ unknowns."),
    ("If $A$ is $4 \\times 4$ with nullity 0, then $A$ is invertible.", True, "Nullity 0 gives rank 4, so $\\det A \\ne 0$."),
    ("A linear map is determined by its values on a basis.", True, "Every vector is a unique combination of the basis."),
    ("The map $T(x) = x + 1$ on $\\mathbb{R}$ is linear.", False, "$T(0) = 1 \\ne 0$."),
    ("rank$(A)$ + nullity$(A)$ = number of rows of $A$.", False, "It equals the number of columns."),
    ("The composition of two linear maps is linear.", True, "$S(T(au + bv)) = aS(T(u)) + bS(T(v))$."),
    ("For every matrix $A$, the null space of $A$ equals the null space of $2A$.", True, "$Ax = 0 \\iff 2Ax = 0$."),
]
_USED: list = []


def theory_pq(rng, diff):
    want = rng.choice([(True, False), (False, True), (True, True), (False, False)])
    p = rng.choice([s for s in THEORY if s[1] == want[0] and s not in _USED])
    q = rng.choice([s for s in THEORY if s[1] == want[1] and s is not p and s not in _USED])
    _USED.extend([p, q])
    tp = pq_topics(W, THEORY, p, q)
    stem = f"- P: {p[0]}\n- Q: {q[0]}\n\nWhich option is correct?"
    m = meta(W, tp, "theory of linear maps and null spaces", "m2w5-theory-pq", diff, conf="inferred", source="independent_solve_match",
             hint="Test each statement on a small example: a 2 x 2 matrix or a map on R^2.",
             expl=f"P is {'true' if p[1] else 'false'}: {p[2]} Q is {'true' if q[1] else 'false'}: {q[2]}")
    return mcq_fixed(m, stem, PQ_OPTIONS, truth_label(p[1], q[1]))


def comp_group(rng):
    M = rank_r(rng, 3, 4, 2)
    ns = int_null_basis(M)
    exprs = [lin_tex(list(M[i, :]), ("x", "y", "z", "w")) for i in range(3)]
    shared = f"$T: \\mathbb{{R}}^4 \\to \\mathbb{{R}}^3$ is defined by $T(x, y, z, w) = ({', '.join(exprs)})$."
    pm = meta(W, "rank-nullity", "rank and nullity of a map", "m2w5-comp-rn", "medium",
              hint="Write the 3 x 4 matrix of T first.", expl=f"The matrix of $T$ is ${mat(M)}$.")
    c1 = nat(meta(W, "rank-nullity", "rank of a linear map", "m2w5-comp-rn-a", "easy", conf="inferred", methods=["transformation-outputs-to-rows"],
                  hint="Rank of the matrix of T.", expl="Row reduction leaves 2 non-zero rows: rank 2."),
             "Find the rank of $T$.", 2)
    c2 = nat(meta(W, "null-space", "nullity", "m2w5-comp-rn-b", "medium", conf="official", hint="Rank-nullity with domain R^4.",
                  expl="nullity $= 4 - 2 = 2$."), "Find the nullity of $T$.", 2)
    in_null = ns[0] + ns[1]
    wrong = []
    while len(wrong) < 3:
        w = in_null + rvec(rng, 4, -1, 2)
        if not (M * w).is_zero_matrix and f"${vt(w)}$" not in wrong:
            wrong.append(f"${vt(w)}$")
    c3 = mcq(meta(W, "null-space", "membership in a null space", "m2w5-comp-rn-c", "hard", trap="near-miss vectors",
                  hint="Apply T to each option.", expl=f"$T{vt(in_null)} = 0$; the other options give non-zero outputs."),
             "Which vector satisfies $T(v) = (0, 0, 0)$?", f"${vt(in_null)}$", wrong, rng)
    return comprehension(pm, shared, [c1, c2, c3])


def generate(rng: random.Random) -> list[dict]:
    _USED.clear()
    items = [
        nullity(rng, "easy"), nullity(rng, "medium"),
        rank_nullity(rng, "matrix"), rank_nullity(rng, "onto"),
        from_basis_values(rng, "medium"), from_basis_values(rng, "hard"),
        matrix_entry(rng), composition(rng), null_param(rng), null_vector_coeff(rng), image_dim(rng),
        linear_mcq(rng, "easy"), linear_mcq(rng, "medium"), linear_mcq(rng, "easy"),
        std_matrix(rng), std_matrix(rng),
        null_basis_mcq(rng, "medium"), null_basis_mcq(rng, "hard"),
        theory_pq(rng, "medium"), theory_pq(rng, "hard"),
        image_of_vector(rng), impossible_nullity(rng), fail_reason(rng),
        linear_msq(rng, "easy"), linear_msq(rng, "medium"),
        null_members(rng, "easy"), null_members(rng, "medium"),
        rn_statements(rng, "medium"), rn_statements(rng, "hard"),
    ]
    items += comp_group(rng)
    return items
