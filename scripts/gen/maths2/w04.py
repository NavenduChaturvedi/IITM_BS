"""Maths 2, Week 4: Basis and dimension.

Official week text: what is a basis; finding bases; rank/dimension; rank and dimension using Gaussian elimination.
Sub-topics: recognising a basis (official) | basis of a span via pivot columns (official) | basis of a solution space (official: finding bases) |
coordinates w.r.t. a basis (inferred) | dimension of spans and solution spaces (official) | rank by elimination (official) |
dimensions of matrix / polynomial subspaces (inferred) | extending to a basis (inferred) | theory (inferred).
"""
from __future__ import annotations

import random

import sympy as sp

from scripts.gen.lib import comprehension, mat, mcq, mcq_fixed, msq, nat, pick
from scripts.gen.maths2._util import pq_topics, PQ_OPTIONS, fmt, lin_tex, meta, rmat, rvec, truth_label

W = 4


def vt(v) -> str:
    return "(" + ", ".join(fmt(x) for x in v) + ")"


def setx(cols) -> str:
    return "$" + setr(cols) + "$"


def setr(cols) -> str:
    return "\\{" + ", ".join(vt(c) for c in cols) + "\\}"


def cols_of(M):
    return [M[:, j] for j in range(M.cols)]


def rank_r(rng, rows, cols, r, lo=-3, hi=4):
    while True:
        B = rmat(rng, rows, r, lo, hi)
        C = rmat(rng, r, cols, -2, 3)
        M = B * C
        if M.rank() == r and all(any(M[:, j]) for j in range(cols)) and max(abs(x) for x in M) <= 12:
            return M


def eqs_tex(A, names=("x", "y", "z", "w")) -> str:
    return ", ".join(f"{lin_tex(list(A[i, :]), names)} = 0" for i in range(A.rows))


def dim_span(rng, diff):
    n = 3 if diff == "easy" else 4
    r = rng.choice([2, 3]) if n == 4 else rng.choice([1, 2])
    M = rank_r(rng, n, 4 if n == 4 else 3, r)
    stem = f"Find the dimension of $\\operatorname{{span}}{setr(cols_of(M))}$."
    m = meta(W, "dimension", "dimension of a span", "m2w4-dim-span", diff,
             trap="count of vectors is not the dimension" if r < M.cols else None,
             hint="Put the vectors as columns and count pivots.",
             expl=f"Row reduction of the matrix with these columns gives rank {r}, so the span has dimension {r}.")
    return nat(m, stem, r)


def dim_solution(rng, diff):
    while True:
        A = rmat(rng, rng.choice([2, 3]), 4, -3, 4)
        if diff == "medium" and A.rows == 3:
            A[2, :] = A[0, :] + rng.choice([1, -1, 2]) * A[1, :]
        if A.rank() >= 1:
            break
    d = 4 - A.rank()
    stem = f"Find the dimension of $W = \\{{(x, y, z, w) \\in \\mathbb{{R}}^4 : {eqs_tex(A)}\\}}$."
    m = meta(W, "dimension", "dimension of a solution space", "m2w4-dim-solution", diff, methods=["row-proportionality-rank"],
             trap="a redundant equation" if A.rank() < A.rows else None,
             hint="Dimension = number of unknowns - number of independent equations.",
             expl=f"The coefficient matrix has rank {A.rank()}, so $\\dim W = 4 - {A.rank()} = {d}$.")
    return nat(m, stem, d)


def rank_matrix(rng, diff):
    r = rng.choice([2, 3]) if diff == "medium" else rng.choice([1, 2, 3])
    M = rank_r(rng, 3 if diff == "easy" else 4, 4, r)
    stem = f"Find the rank of ${mat(M)}$."
    m = meta(W, "rank-basics", "rank by Gaussian elimination", "m2w4-rank", diff, methods=["row-proportionality-rank"],
             hint="Reduce to echelon form and count non-zero rows.",
             expl=f"Echelon form has {r} non-zero rows, so the rank is {r}.")
    return nat(m, stem, r)


def rank_param(rng, as_mcq):
    k = sp.Symbol("k")
    while True:
        base = rmat(rng, 2, 3, -3, 4)
        if base.rank() < 2:
            continue
        a, b = rng.choice([1, 2, -1]), rng.choice([1, -2, 3])
        comb = a * base[0, :] + b * base[1, :]
        pos = rng.randrange(3)
        row3 = comb.copy()
        row3[pos] = k
        M = base.col_join(row3)
        sol = sp.solve(M.det(), k)
        if len(sol) == 1 and sol[0] == comb[pos] and abs(sol[0]) <= 15:
            break
    k0 = sol[0]
    if as_mcq:
        stem = f"Which of the following values of $k$ makes the rank of ${mat(M)}$ equal to $3$?"
        good = next(v for v in (k0 + 1, k0 - 1, k0 + 2) if v != k0)
        m = meta(W, "rank-basics", "rank with a parameter", "m2w4-rank-param-mcq", "medium",
                 trap="the value that makes det 0 is the one to AVOID",
                 hint="Rank 3 for a 3 x 3 matrix means det != 0.",
                 expl=f"$\\det = {sp.latex(sp.expand(M.det()))}$ is zero only at $k = {fmt(k0)}$, so any other value (here ${fmt(good)}$) gives rank 3.")
        return mcq(m, stem, f"$k = {fmt(good)}$", [f"$k = {fmt(k0)}$", "No value of $k$", "Only $k = 0$" if k0 != 0 else "Only $k = 1$"], rng)
    stem = f"The rank of ${mat(M)}$ is $2$ for exactly one value of $k$. Find it."
    m = meta(W, "rank-basics", "rank with a parameter", "m2w4-rank-param", "hard",
             hint="Rank drops below 3 exactly when det = 0.",
             expl=f"$\\det = {sp.latex(sp.expand(M.det()))} = 0$ at $k = {fmt(k0)}$; the first two rows are independent, so the rank is then 2.")
    return nat(m, stem, k0)


def basis_r3(rng):
    """Four candidate sets for R^3 with truth 'is a basis'."""
    out = []
    kinds = ["good", "good2", "dep", "two", "four", "zero"]
    rng.shuffle(kinds)
    for kind in kinds:
        if kind.startswith("good"):
            while True:
                M = rmat(rng, 3, 3, -2, 3)
                if M.det() != 0:
                    break
        elif kind == "dep":
            B = rmat(rng, 3, 2, -2, 3)
            M = B.row_join(B * sp.Matrix([rng.choice([1, -1, 2]), rng.choice([1, 2, -1])]))
        elif kind == "two":
            M = rmat(rng, 3, 2, -2, 3)
        elif kind == "four":
            M = rmat(rng, 3, 4, -2, 3)
        else:
            M = rmat(rng, 3, 2, -2, 3).row_join(sp.zeros(3, 1))
        out.append((setx(cols_of(M)), M.shape == (3, 3) and M.det() != 0))
    return out


def is_basis_mcq(rng, diff):
    for _ in range(50):
        sets = basis_r3(rng)
        good = [s for s in sets if s[1]]
        bad = [s for s in sets if not s[1]]
        if good and len(bad) >= 3:
            break
    stem = "Which of the following is a basis of $\\mathbb{R}^3$?"
    m = meta(W, "basis", "recognising a basis", "m2w4-is-basis", diff,
             hint="A basis of R^3 has exactly 3 vectors and they are independent (det != 0).",
             expl=f"{good[0][0]} has 3 vectors with non-zero determinant. The others have the wrong size or are dependent.")
    return mcq(m, stem, good[0][0], [b[0] for b in rng.sample(bad, 3)], rng)


def basis_msq(rng, diff):
    sets = basis_r3(rng)[:4]
    if not any(c for _, c in sets) or all(c for _, c in sets):
        return basis_msq(rng, diff)
    stem = "Select all sets that form a basis of $\\mathbb{R}^3$."
    m = meta(W, "basis", "recognising a basis", "m2w4-basis-msq", diff,
             trap="three vectors that are dependent" if any(len(t.split("), (")) == 3 and not c for t, c in sets) else None,
             hint="Right number of vectors AND independent.",
             expl="Bases: " + (", ".join(t for t, c in sets if c) or "none") + ".")
    return msq(m, stem, sets, rng)


def basis_of_span(rng, diff):
    while True:
        M = rank_r(rng, 3, 4, 2)
        piv = M.rref()[1]
        if len(piv) == 2:
            break
    V = cols_of(M)
    good = [V[j] for j in piv]
    dep_pair = None
    for i in range(4):
        for j in range(i + 1, 4):
            if sp.Matrix.hstack(V[i], V[j]).rank() < 2:
                dep_pair = [V[i], V[j]]
    three = [V[0], V[1], V[2]]
    one = [V[piv[0]]]
    opts = [setx(three), setx(one), setx(V)]
    if dep_pair:
        opts.insert(0, setx(dep_pair))
    stem = f"Let $W = \\operatorname{{span}}{setr(V)}$. Which set is a basis of $W$?"
    m = meta(W, "basis", "basis of a span via pivot columns", "m2w4-basis-of-span", diff, methods=["spot-dependence"],
             hint="The pivot columns of the matrix [v1 v2 v3 v4] form a basis of its column space.",
             expl=f"$\\dim W = 2$ and the pivot columns are {', '.join(str(j + 1) for j in piv)}, giving the basis {setx(good)}.")
    return mcq(m, stem, setx(good), pick(setx(good), opts), rng)


def basis_solution_space(rng, diff):
    A = rmat(rng, 1, 3, -3, 4, nonzero=True) if diff == "medium" else rank_r(rng, 2, 4, 2, -2, 3)
    ns = A.nullspace()
    ns = [v * sp.lcm([sp.fraction(x)[1] for x in v]) for v in ns]
    n = A.cols
    names = ("x", "y", "z", "w")[:n]
    good = setx(ns)
    wrong = []
    # a set with one right vector and one non-solution
    bad_v = rvec(rng, n, -3, 4)
    while (A * bad_v).is_zero_matrix:
        bad_v = rvec(rng, n, -3, 4)
    wrong.append(setx([ns[0], bad_v]))
    wrong.append(setx(ns[:1]))  # too small
    wrong.append(setx(ns + [ns[0] + ns[-1]]))  # dependent
    if len(ns) >= 2:
        wrong.append(setx([ns[0], 2 * ns[0]]))
    stem = f"Which set is a basis of $\\{{({', '.join(names)}) \\in \\mathbb{{R}}^{n} : {eqs_tex(A, names)}\\}}$?"
    m = meta(W, "basis", "basis of a solution space", "m2w4-basis-solution", diff,
             trap="vectors that do not satisfy the equations",
             hint="Solve for the pivot variables in terms of the free ones; one vector per free variable.",
             expl=f"The solution space has dimension {len(ns)}; {good} consists of independent solutions (each satisfies every equation).")
    return mcq(m, stem, good, pick(good, wrong), rng)


def coords(rng, as_mcq, diff="medium"):
    while True:
        B = rmat(rng, 3, 3, -2, 3)
        if B.det() in (1, -1, 2, -2):
            break
    c = sp.Matrix([rng.choice([-3, -2, -1, 1, 2, 3]) for _ in range(3)])
    v = B * c
    k = rng.randrange(3)
    basis = "$\\mathcal{B} = \\{" + ", ".join(vt(B[:, j]) for j in range(3)) + "\\}$"
    if as_mcq:
        stem = f"Find the coordinate vector of $v = {vt(v)}$ with respect to the ordered basis {basis}."
        m = meta(W, "basis", "coordinates with respect to a basis", "m2w4-coords-mcq", "medium", conf="inferred",
                 hint="Solve c1 b1 + c2 b2 + c3 b3 = v.", expl=f"Solving gives $[v]_{{\\mathcal{{B}}}} = {vt(c)}$; check $B[v]_{{\\mathcal{{B}}}} = v$.")
        return mcq(m, stem, f"${vt(c)}$", pick(f"${vt(c)}$", [f"${vt(B.T * c)}$", f"${vt(c[::-1])}$", f"${vt(-c)}$", f"${vt(v)}$"]), rng)
    stem = f"Let {basis} be an ordered basis of $\\mathbb{{R}}^3$. Find coordinate {k + 1} of $v = {vt(v)}$ with respect to $\\mathcal{{B}}$."
    m = meta(W, "basis", "coordinates with respect to a basis", "m2w4-coords", diff, conf="inferred",
             hint="Write v as a combination of the basis vectors in the given order.",
             expl=f"$[v]_{{\\mathcal{{B}}}} = {vt(c)}$, so coordinate {k + 1} is ${fmt(c[k])}$.")
    return nat(m, stem, c[k])


SPACES = [  # (description, builder of the constraint matrix on the coefficient vector, ambient dimension)
    ("$3 \\times 3$ symmetric matrices", "sym", 3),
    ("$3 \\times 3$ upper triangular matrices", "upper", 3),
    ("$3 \\times 3$ matrices with trace $0$", "trace", 3),
    ("$3 \\times 3$ skew-symmetric matrices ($A^T = -A$)", "skew", 3),
    ("$2 \\times 2$ matrices $A$ with $A^T = A$ and trace $0$", "symtrace", 2),
    ("polynomials of degree at most 3 with $p(1) = 0$", "p1", 4),
    ("polynomials of degree at most 4 with $p(0) = p'(0) = 0$", "p00", 5),
]


def space_dim(kind, n) -> int:
    if kind in ("p1", "p00"):
        x = sp.Symbol("x")
        cs = sp.symbols(f"c0:{n}")
        p = sum(c * x ** i for i, c in enumerate(cs))
        conds = [p.subs(x, 1)] if kind == "p1" else [p.subs(x, 0), sp.diff(p, x).subs(x, 0)]
        Mx = sp.Matrix([[sp.diff(e, c) for c in cs] for e in conds])
        return n - Mx.rank()
    syms = sp.symbols(f"a0:{n * n}")
    A = sp.Matrix(n, n, syms)
    conds = []
    if kind in ("sym", "symtrace"):
        conds += [A[i, j] - A[j, i] for i in range(n) for j in range(i + 1, n)]
    if kind == "upper":
        conds += [A[i, j] for i in range(n) for j in range(i)]
    if kind in ("trace", "symtrace"):
        conds.append(A.trace())
    if kind == "skew":
        conds += [A[i, j] + A[j, i] for i in range(n) for j in range(i, n)]
    Mx = sp.Matrix([[sp.diff(e, s) for s in syms] for e in conds])
    return n * n - Mx.rank()


def dim_space(rng):
    desc, kind, n = rng.choice(SPACES)
    d = space_dim(kind, n)
    stem = f"What is the dimension of the vector space of all {desc}?"
    m = meta(W, "dimension", "dimension of matrix and polynomial spaces", "m2w4-dim-space", "medium", conf="inferred",
             hint="Count free parameters after imposing the conditions (each independent linear condition removes one).",
             expl={"sym": f"A symmetric $3 \\times 3$ matrix is fixed by its 3 diagonal and 3 above-diagonal entries: {d} parameters.",
                   "upper": f"An upper triangular $3 \\times 3$ matrix has 3 + 2 + 1 free entries: {d}.",
                   "trace": f"9 entries with one linear condition $a_{{11}} + a_{{22}} + a_{{33}} = 0$: $9 - 1 = {d}$.",
                   "skew": f"$A^T = -A$ forces a zero diagonal and $a_{{ji}} = -a_{{ij}}$, leaving the 3 above-diagonal entries: {d}.",
                   "symtrace": f"$\\begin{{pmatrix}} a & b \\\\ b & -a \\end{{pmatrix}}$: {d} parameters.",
                   "p1": f"$P_3$ has dimension 4 and $p(1) = 0$ is one linear condition: $4 - 1 = {d}$.",
                   "p00": f"$P_4$ has dimension 5 and $p(0) = p'(0) = 0$ kill the constant and $x$ terms: $5 - 2 = {d}$."}[kind])
    return nat(m, stem, d)


def dim_intersection(rng):
    while True:
        a, b = rmat(rng, 1, 3, -2, 3, nonzero=True), rmat(rng, 1, 3, -2, 3, nonzero=True)
        A = a.col_join(b)
        if A.rank() == 2:
            break
    p1, p2 = lin_tex(list(a), "xyz"), lin_tex(list(b), "xyz")
    d = 3 - A.rank()
    stem = f"$W_1 = \\{{(x, y, z) : {p1} = 0\\}}$ and $W_2 = \\{{(x, y, z) : {p2} = 0\\}}$. Find $\\dim(W_1 \\cap W_2)$."
    m = meta(W, "dimension", "dimension of an intersection", "m2w4-dim-intersection", "hard", conf="inferred",
             hint="The intersection is the solution space of both equations together.",
             expl=f"The two equations are independent (rank 2), so $\\dim(W_1 \\cap W_2) = 3 - 2 = {d}$: a line through the origin.")
    return nat(m, stem, d)


def extend_basis(rng):
    while True:
        U = rmat(rng, 3, 2, -2, 3)
        if U.rank() == 2:
            break
    good = None
    bad = []
    while good is None or len(bad) < 3:
        w = rvec(rng, 3, -3, 4)
        if U.row_join(w).rank() == 3:
            good = good or w
        else:
            if vt(w) not in [vt(b) for b in bad]:
                bad.append(w)
        if len(bad) < 3 and rng.random() < 0.5:
            cand = U * sp.Matrix([rng.choice([1, -1, 2]), rng.choice([1, 2, -2])])
            if vt(cand) not in [vt(b) for b in bad]:
                bad.append(cand)
    stem = f"Which vector can be added to $\\{{{vt(U[:, 0])}, {vt(U[:, 1])}\\}}$ to give a basis of $\\mathbb{{R}}^3$?"
    m = meta(W, "basis", "extending an independent set to a basis", "m2w4-extend-basis", "medium", conf="inferred",
             trap="vectors already in the span of the two given vectors",
             hint="The new vector must NOT be in the span of the two given ones: check the 3 x 3 determinant.",
             expl=f"$\\det[u\\ v\\ {vt(good)}] \\ne 0$, while each other option lies in $\\operatorname{{span}}\\{{u, v\\}}$ (determinant 0).")
    return mcq(m, stem, f"${vt(good)}$", [f"${vt(b)}$" for b in bad[:3]], rng)


def basis_count(rng):
    A = rank_r(rng, 2, 4, rng.choice([1, 2]), -2, 3)
    d = 4 - A.rank()
    stem = f"How many vectors are there in any basis of $\\{{(x, y, z, w) \\in \\mathbb{{R}}^4 : {eqs_tex(A)}\\}}$?"
    m = meta(W, "dimension", "dimension of a solution space", "m2w4-basis-count", "easy",
             trap="an equation that is a multiple of another" if A.rank() < A.rows else None,
             hint="Every basis has dim W vectors; dim W = 4 - rank.",
             expl=f"The equations have rank {A.rank()}, so every basis has $4 - {A.rank()} = {d}$ vectors.")
    return mcq(m, stem, f"${d}$", pick(f"${d}$", [f"${d + 1}$", f"${A.rows}$", f"${4}$", f"${d - 1}$", "$1$"]), rng)


def rank_statements(rng, diff):
    r = rng.choice([2, 3])
    M = rank_r(rng, 3, 4, r)
    facts = [
        (f"$\\operatorname{{rank}}(A) = {r}$", True),
        (f"The columns of $A$ span $\\mathbb{{R}}^3$", r == 3),
        ("The rows of $A$ are linearly independent", r == 3),
        ("The columns of $A$ are linearly independent", False),
        (f"$\\dim$ of the column space of $A$ equals $\\dim$ of its row space", True),
        (f"$Ax = 0$ has only the zero solution", False),
    ]
    opts = rng.sample(facts, 4)
    stem = f"Let $A = {mat(M)}$. Select all true statements."
    m = meta(W, "rank-basics", "rank, row space and column space", "m2w4-rank-statements", diff,
             trap="four columns in R^3 are never independent",
             hint="Find the rank first; row rank = column rank.",
             expl=f"$\\operatorname{{rank}}(A) = {r}$; four vectors in $\\mathbb{{R}}^3$ are dependent, and $Ax = 0$ has a {4 - r}-dimensional solution space.")
    return msq(m, stem, opts, rng)


def dim_msq(rng, diff="medium"):
    opts = []
    seen = set()
    while len(opts) < 4:
        A = rmat(rng, rng.choice([1, 2]), 3, -2, 3)
        if A.is_zero_matrix:
            continue
        t = f"$\\{{(x, y, z) : {eqs_tex(A, ('x', 'y', 'z'))}\\}}$"
        if t in seen:
            continue
        seen.add(t)
        opts.append((t, 3 - A.rank() == 2))
    if not any(c for _, c in opts) or all(c for _, c in opts):
        return dim_msq(rng, diff)
    stem = "Select all subspaces of $\\mathbb{R}^3$ that have dimension exactly $2$."
    m = meta(W, "dimension", "dimension of a solution space", "m2w4-dim-msq", diff,
             trap="two equations that are multiples of each other" if any(t.count("= 0") == 2 and c for t, c in opts) else None,
             hint="Dimension 2 means exactly one independent equation.",
             expl="Dimension 2 (one independent equation): " + (", ".join(t for t, c in opts if c) or "none") + ".")
    return msq(m, stem, opts, rng)


THEORY = [
    ("Every basis of $\\mathbb{R}^4$ has exactly 4 vectors.", True, "All bases of a space have the same size, its dimension."),
    ("Any 3 linearly independent vectors in $\\mathbb{R}^3$ form a basis of $\\mathbb{R}^3$.", True, "n independent vectors in an n-dimensional space span it."),
    ("Any set of 3 vectors that spans $\\mathbb{R}^3$ is linearly independent.", True, "A spanning set of size n in an n-dimensional space is a basis."),
    ("A basis of a vector space is unique.", False, "Scaling a basis vector gives another basis."),
    ("If $W$ is a subspace of $\\mathbb{R}^3$ with $\\dim W = 3$, then $W = \\mathbb{R}^3$.", True, "A 3-dimensional subspace of a 3-dimensional space is the whole space."),
    ("The rank of a $3 \\times 5$ matrix can be 4.", False, "Rank is at most min(3, 5) = 3."),
    ("Row operations change the column space of a matrix.", True, "E.g. swapping rows of [[1],[0]] changes its column space."),
    ("Row operations change the rank of a matrix.", False, "Elementary row operations are invertible, so the rank is preserved."),
    ("The zero subspace $\\{0\\}$ has dimension 1.", False, "Its basis is empty, so its dimension is 0."),
    ("Any spanning set of $\\mathbb{R}^2$ contains a basis of $\\mathbb{R}^2$.", True, "Discard dependent vectors until the set is independent."),
]
_USED: list = []


def theory_pq(rng, diff):
    want = rng.choice([(True, False), (False, True), (True, True), (False, False)])
    p = rng.choice([s for s in THEORY if s[1] == want[0] and s not in _USED])
    q = rng.choice([s for s in THEORY if s[1] == want[1] and s is not p and s not in _USED])
    _USED.extend([p, q])
    tp = pq_topics(W, THEORY, p, q)
    stem = f"- P: {p[0]}\n- Q: {q[0]}\n\nWhich option is correct?"
    m = meta(W, tp, "theory of basis, dimension and rank", "m2w4-theory-pq", diff, conf="inferred", source="independent_solve_match",
             hint="Recall: all bases have the same size; rank <= min(rows, columns).",
             expl=f"P is {'true' if p[1] else 'false'}: {p[2]} Q is {'true' if q[1] else 'false'}: {q[2]}")
    return mcq_fixed(m, stem, PQ_OPTIONS, truth_label(p[1], q[1]))


def comp_group(rng):
    while True:
        M = rank_r(rng, 4, 4, rng.choice([2, 3]), -2, 3)
        piv = M.rref()[1]
        if len(piv) in (2, 3):
            break
    V = cols_of(M)
    r = len(piv)
    shared = "Let $v_1 = " + vt(V[0]) + "$, $v_2 = " + vt(V[1]) + "$, $v_3 = " + vt(V[2]) + "$, $v_4 = " + vt(V[3]) + "$ in $\\mathbb{R}^4$ and $W = \\operatorname{span}\\{v_1, v_2, v_3, v_4\\}$."
    pm = meta(W, "dimension", "basis and dimension of a span", "m2w4-comp-span", "medium",
              hint="Row reduce [v1 v2 v3 v4] once and reuse it.", expl=f"The RREF of $[v_1\\ v_2\\ v_3\\ v_4]$ has pivots in columns {', '.join(str(j + 1) for j in piv)}.")
    c1 = nat(meta(W, "dimension", "dimension of a span", "m2w4-comp-span-a", "easy", hint="Count pivots.", expl=f"rank $= {r}$, so $\\dim W = {r}$."),
             "Find $\\dim W$.", r)
    good = "$\\{" + ", ".join(f"v_{j + 1}" for j in piv) + "\\}$"
    nonpiv = [j for j in range(4) if j not in piv]
    alt = sorted(set([nonpiv[0]] + list(piv[1:])))
    alt_txt = "$\\{" + ", ".join(f"v_{j + 1}" for j in alt) + "\\}$"
    opts_wrong = ["$\\{v_1, v_2, v_3, v_4\\}$", "$\\{v_1\\}$" if r > 1 else "$\\{v_1, v_2\\}$"]
    if sp.Matrix.hstack(*[V[j] for j in alt]).rank() < len(alt) or len(alt) != r:
        opts_wrong.append(alt_txt)
    opts_wrong.append("$\\{" + ", ".join(f"v_{j + 1}" for j in range(r + 1)) + "\\}$" if r + 1 <= 4 else "$\\{v_2\\}$")
    c2 = mcq(meta(W, "basis", "basis of a span via pivot columns", "m2w4-comp-span-b", "medium",
                  hint="Pivot columns of the ORIGINAL matrix give a basis.", expl=f"The pivot columns {good} are independent and span $W$."),
             "Which set is a basis of $W$?", good, pick(good, opts_wrong + ["$\\{v_4\\}$", "$\\{v_1, v_4\\}$"]), rng)
    c3 = nat(meta(W, "dimension", "dimension of a solution space", "m2w4-comp-span-c", "hard", trap="solution space of A x = 0 has dimension 4 - rank, not rank",
                  hint="Rank-nullity for a matrix with 4 columns.", expl=f"$A$ has rank {r} and 4 columns, so its null space has dimension $4 - {r} = {4 - r}$."),
             "Let $A$ be the $4 \\times 4$ matrix with columns $v_1, v_2, v_3, v_4$. Find the dimension of $\\{x \\in \\mathbb{R}^4 : Ax = 0\\}$.", 4 - r)
    return comprehension(pm, shared, [c1, c2, c3])


def generate(rng: random.Random) -> list[dict]:
    _USED.clear()
    items = [
        dim_span(rng, "easy"), dim_span(rng, "medium"),
        dim_solution(rng, "easy"), dim_solution(rng, "medium"),
        rank_matrix(rng, "easy"), rank_matrix(rng, "medium"),
        rank_param(rng, False), rank_param(rng, True),
        coords(rng, False, "easy"), coords(rng, False), coords(rng, True),
        dim_space(rng), dim_intersection(rng),
        is_basis_mcq(rng, "easy"), is_basis_mcq(rng, "medium"),
        basis_of_span(rng, "easy"), basis_of_span(rng, "medium"),
        basis_solution_space(rng, "medium"), basis_solution_space(rng, "hard"),
        basis_count(rng), extend_basis(rng),
        theory_pq(rng, "medium"), theory_pq(rng, "hard"),
        basis_msq(rng, "easy"), basis_msq(rng, "medium"),
        rank_statements(rng, "medium"), rank_statements(rng, "hard"),
        dim_msq(rng, "easy"), dim_msq(rng),
    ]
    items += comp_group(rng)
    return items
