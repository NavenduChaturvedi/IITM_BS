"""Maths 2, Week 6: Linear transformation, kernel and images.

Official week text: linear transformations, ordered bases and matrices; image and kernel; examples of bases for kernel and image.
Sub-topics: matrix w.r.t. ordered bases (official) | kernel and its basis (official) | image and its basis (official) |
one-to-one / onto via kernel and image (inferred) | inverse of a transformation (inferred) |
derivative map on polynomials (inferred) | change of coordinates (inferred) | theory (inferred).
"""
from __future__ import annotations

import random

import sympy as sp

from scripts.gen.lib import comprehension, mat, mcq, mcq_fixed, msq, nat, pick
from scripts.gen.maths2._util import pq_topics, PQ_OPTIONS, fmt, lin_tex, meta, rmat, rvec, truth_label

W = 6


def vt(v) -> str:
    return "(" + ", ".join(fmt(x) for x in v) + ")"


def setr(cols) -> str:
    return "\\{" + ", ".join(vt(c) for c in cols) + "\\}"


def rank_r(rng, rows, cols, r, lo=-3, hi=4):
    while True:
        M = rmat(rng, rows, r, lo, hi) * rmat(rng, r, cols, -2, 3)
        if M.rank() == r and all(any(M[:, j]) for j in range(cols)) and all(any(M[i, :]) for i in range(rows)) and max(abs(x) for x in M) <= 12:
            return M


def int_vec(v):
    v = v * sp.lcm([sp.fraction(x)[1] for x in v])
    g = sp.gcd(list(v))
    return v / g if g else v


def T_tex(A, names="xyz") -> str:
    names = names[:A.cols]
    return f"T({', '.join(names)}) = (" + ", ".join(lin_tex(list(A[i, :]), names) for i in range(A.rows)) + ")"


def unimod(rng, n=2):
    while True:
        P = rmat(rng, n, n, -2, 3)
        if P.det() in (1, -1):
            return P


# ---------------------------------------------------------------- ordered bases
def mat_wrt_basis(rng, as_mcq):
    A = rmat(rng, 2, 2, -3, 4, nonzero=True)
    P = unimod(rng)
    TB = P.inv() * A * P
    basis = f"\\mathcal{{B}} = \\{{{vt(P[:, 0])}, {vt(P[:, 1])}\\}}"
    stem0 = f"Let ${T_tex(A, 'xy')}$ and ${basis}$ (ordered)."
    expl = f"$[T]_{{\\mathcal{{B}}}} = P^{{-1}}AP$ with $P = {mat(P)}$ (basis vectors as columns): ${mat(TB)}$. Column $j$ is the $\\mathcal{{B}}$-coordinate vector of $T(b_j)$."
    if as_mcq:
        m = meta(W, "matrix-representation-basis", "matrix w.r.t. an ordered basis", "m2w6-mat-basis-mcq", "hard",
                 trap="using the standard matrix, or P A P^{-1}", hint="Column j = coordinates of T(b_j) in the basis B.", expl=expl)
        wrong = [A, P * A * P.inv(), TB.T, P.inv() * A]
        return mcq(m, stem0 + " Which matrix is $[T]_{\\mathcal{B}}$ (the same basis for domain and codomain)?", f"${mat(TB)}$",
                   pick(f"${mat(TB)}$", [f"${mat(w)}$" for w in wrong]), rng)
    i, j = rng.randrange(2), rng.randrange(2)
    m = meta(W, "matrix-representation-basis", "matrix w.r.t. an ordered basis", "m2w6-mat-basis", rng.choice(["medium", "hard"]),
             hint="Compute T(b_j) and write it in terms of b_1, b_2.", expl=expl)
    return nat(m, stem0 + f" Find the $({i + 1}, {j + 1})$ entry of $[T]_{{\\mathcal{{B}}}}$ (the same basis for domain and codomain).", TB[i, j])


def deriv_matrix(rng):
    n = rng.choice([3, 4])
    x = sp.Symbol("x")
    dom = [x ** k for k in range(n + 1)]
    cod = [x ** k for k in range(n)]
    D = sp.zeros(n, n + 1)
    for j, p in enumerate(dom):
        dp = sp.Poly(sp.diff(p, x), x)
        for i in range(n):
            D[i, j] = dp.coeff_monomial(x ** i)
    i, j = rng.randrange(n), rng.randrange(1, n + 1)
    i = j - 1 if rng.random() < 0.6 else i
    stem = (f"$D: P_{n} \\to P_{n - 1}$ is differentiation, $D(p) = p'$. Using the ordered bases "
            f"$\\{{{', '.join(sp.latex(p) for p in dom)}\\}}$ and $\\{{{', '.join(sp.latex(p) for p in cod)}\\}}$, find the $({i + 1}, {j + 1})$ entry of the matrix of $D$.")
    m = meta(W, "matrix-representation-basis", "matrix of the derivative map", "m2w6-deriv-matrix", "medium", conf="inferred",
             hint="Column j is the coordinate vector of the derivative of the j-th basis polynomial.",
             expl=f"The matrix is ${mat(D)}$ (column $j$ = coordinates of $D(x^{{j-1}}) = (j-1)x^{{j-2}}$); entry $({i + 1}, {j + 1})$ is ${fmt(D[i, j])}$.")
    return nat(m, stem, D[i, j])


def change_coords(rng):
    P = unimod(rng)
    Q = unimod(rng)
    while Q == P:
        Q = unimod(rng)
    c = rvec(rng, 2, -4, 5)
    v = P * c
    d = Q.solve(v)
    k = rng.randrange(2)
    stem = (f"$\\mathcal{{B}} = {setr([P[:, 0], P[:, 1]])}$ and $\\mathcal{{C}} = {setr([Q[:, 0], Q[:, 1]])}$ are ordered bases of $\\mathbb{{R}}^2$. "
            f"If $[v]_{{\\mathcal{{B}}}} = {vt(c)}$, find coordinate {k + 1} of $[v]_{{\\mathcal{{C}}}}$.")
    m = meta(W, "change-of-basis", "change of coordinates", "m2w6-change-coords", "medium", conf="inferred",
             hint="First recover v in standard coordinates, then solve for its C-coordinates.",
             expl=f"$v = {fmt(c[0])}b_1 + ({fmt(c[1])})b_2 = {vt(v)}$, and solving $Q[v]_{{\\mathcal{{C}}}} = v$ gives $[v]_{{\\mathcal{{C}}}} = {vt(d)}$.")
    return nat(m, stem, d[k])


# ---------------------------------------------------------------- kernel and image
def dim_ker(rng, diff):
    r = rng.choice([1, 2]) if diff == "easy" else rng.choice([2, 3])
    A = rank_r(rng, 3, 3 if diff == "easy" else 4, r)
    names = "xyzw"[:A.cols]
    stem = f"Find $\\dim \\ker T$ for ${T_tex(A, names)}$."
    m = meta(W, "kernel-image", "dimension of the kernel", "m2w6-dim-ker", diff,
             hint="ker T is the null space of the matrix of T.", expl=f"The matrix of $T$ has rank {r}, so $\\dim\\ker T = {A.cols} - {r} = {A.cols - r}$.")
    return nat(m, stem, A.cols - r)


def dim_im(rng):
    r = rng.choice([1, 2, 3])
    A = rank_r(rng, 4, 3, r)
    stem = f"$T: \\mathbb{{R}}^3 \\to \\mathbb{{R}}^4$ is ${T_tex(A)}$. Find $\\dim \\operatorname{{Im}} T$."
    m = meta(W, "kernel-image", "dimension of the image", "m2w6-dim-im", "easy",
             hint="Im T is the column space of the matrix of T.", expl=f"The $4 \\times 3$ matrix of $T$ has rank {r}, so $\\dim \\operatorname{{Im}} T = {r}$.")
    return nat(m, stem, r)


def ker_basis(rng, diff):
    A = rank_r(rng, 3, 3, 2) if diff == "medium" else rank_r(rng, 2, 4, 2)
    ns = [int_vec(v) for v in A.nullspace()]
    good = f"${setr(ns)}$"
    wrong = []
    bad = rvec(rng, A.cols, -3, 4)
    while (A * bad).is_zero_matrix:
        bad = rvec(rng, A.cols, -3, 4)
    wrong.append(f"${setr(ns[:-1] + [bad])}$")
    wrong.append(f"${setr([A[i, :].T for i in range(A.rows)][:max(1, len(ns))])}$")
    wrong.append(f"${setr(ns + [ns[0] * 2])}$")
    wrong.append(f"${setr([sp.zeros(A.cols, 1)])}$")
    names = "xyzw"[:A.cols]
    stem = f"Which set is a basis of $\\ker T$ for ${T_tex(A, names)}$?"
    m = meta(W, "kernel-image", "basis of the kernel", "m2w6-ker-basis", diff,
             trap="a basis cannot contain the zero vector" if diff == "medium" else None,
             hint="Solve T(v) = 0 and write the solution in terms of the free variables.",
             expl=f"$\\dim\\ker T = {len(ns)}$ and {good} is an independent set of solutions of $T(v) = 0$.")
    return mcq(m, stem, good, pick(good, wrong), rng)


def im_basis(rng, diff):
    while True:
        A = rank_r(rng, 3, 4 if diff == "hard" else 3, 2)
        piv = A.rref()[1]
        if len(piv) == 2:
            break
    cols = [A[:, j] for j in range(A.cols)]
    good = f"${setr([cols[j] for j in piv])}$"
    R = A.rref()[0]
    distinct = list({vt(c): c for c in cols}.values())
    wrong = [f"${setr([R[:, j] for j in piv])}$", f"${setr(distinct)}$", f"${setr([A[0, :].T, A[1, :].T])}$", f"${setr([cols[piv[0]]])}$"]
    names = "xyzw"[:A.cols]
    stem = f"Which set is a basis of $\\operatorname{{Im}} T$ for ${T_tex(A, names)}$?"
    m = meta(W, "kernel-image", "basis of the image", "m2w6-im-basis", diff,
             trap="pivot columns of the RREF are not in the image; use the original columns",
             hint="Take the columns of the ORIGINAL matrix in the pivot positions.",
             expl=f"The RREF has pivots in columns {', '.join(str(j + 1) for j in piv)}; the corresponding columns of the matrix of $T$ give {good}.")
    return mcq(m, stem, good, pick(good, wrong), rng)


GEOM_KER = [  # (T description, kernel description) -- verified by nullspace
    (sp.Matrix([[1, 0, 0], [0, 1, 0], [0, 0, 0]]), "the $z$-axis"),
    (sp.Matrix([[1, 0, 0], [0, 0, 0], [0, 0, 1]]), "the $y$-axis"),
    (sp.Matrix([[0, 0, 0], [0, 1, 0], [0, 0, 1]]), "the $x$-axis"),
    (sp.Matrix([[1, 0, 0], [0, 0, 0], [0, 0, 0]]), "the $yz$-plane"),
    (sp.Matrix([[0, 0, 0], [0, 0, 0], [0, 0, 1]]), "the $xy$-plane"),
]
AXES = {"the $x$-axis": [sp.Matrix([1, 0, 0])], "the $y$-axis": [sp.Matrix([0, 1, 0])], "the $z$-axis": [sp.Matrix([0, 0, 1])],
        "the $xy$-plane": [sp.Matrix([1, 0, 0]), sp.Matrix([0, 1, 0])], "the $yz$-plane": [sp.Matrix([0, 1, 0]), sp.Matrix([0, 0, 1])],
        "the $xz$-plane": [sp.Matrix([1, 0, 0]), sp.Matrix([0, 0, 1])]}


def same_space(vs, ws) -> bool:
    A, B = sp.Matrix.hstack(*vs), sp.Matrix.hstack(*ws)
    return A.rank() == B.rank() == sp.Matrix.hstack(A, B).rank()


def geom_ker(rng):
    A, desc = rng.choice(GEOM_KER)
    assert same_space(A.nullspace(), AXES[desc])
    scale = sp.diag(*[rng.choice([2, 3, -1]) for _ in range(3)])
    A2 = scale * A
    stem = f"Describe $\\ker T$ for ${T_tex(A2)}$."
    m = meta(W, "kernel-image", "geometric kernel", "m2w6-geom-ker", "easy",
             hint="Which inputs are sent to (0, 0, 0)?",
             expl=f"$T(x, y, z) = 0$ gives " + ", ".join(f"${v} = 0$" for v, c in zip("xyz", A2.diagonal()) if c != 0) + f", so $\\ker T = \\operatorname{{span}}\\{{{', '.join(vt(v) for v in A2.nullspace())}\\}}$: {desc}.")
    wrong = [d for d in AXES if d != desc]
    return mcq(m, stem, desc[0].upper() + desc[1:], [w[0].upper() + w[1:] for w in rng.sample(wrong, 3)], rng)


def geom_im(rng):
    desc, basis = rng.choice(list(AXES.items()))
    k = len(basis)
    # build T whose columns span exactly that subspace
    B = sp.Matrix.hstack(*basis)
    A = B * rmat(rng, k, 3, -2, 3)
    while A.rank() != k:
        A = B * rmat(rng, k, 3, -2, 3)
    assert same_space([A[:, j] for j in range(3)], basis)
    stem = f"What is the image of ${T_tex(A)}$?"
    m = meta(W, "kernel-image", "geometric image", "m2w6-geom-im", "easy",
             hint="Look at which output components can be non-zero.", expl=f"The columns of the matrix of $T$ span {desc}.")
    wrong = [d for d in AXES if d != desc] + ["all of $\\mathbb{R}^3$"]
    return mcq(m, stem, desc[0].upper() + desc[1:], [w[0].upper() + w[1:] for w in rng.sample(wrong, 3)], rng)


def ker_members(rng, diff):
    A = rank_r(rng, 2, 3, rng.choice([1, 2]))
    ns = [int_vec(v) for v in A.nullspace()]
    ins = [ns[0] * c for c in (1, -1, 2)] + ([ns[0] - ns[1]] if len(ns) > 1 else [])
    opts = [(f"${vt(v)}$", True) for v in rng.sample(ins, 2)]
    while len(opts) < 4:
        w = rvec(rng, 3, -3, 4)
        t = f"${vt(w)}$"
        if t not in [o[0] for o in opts]:
            opts.append((t, (A * w).is_zero_matrix))
    stem = f"Select all vectors in $\\ker T$, where ${T_tex(A)}$."
    m = meta(W, "kernel-image", "membership in the kernel", "m2w6-ker-members", diff,
             hint="Apply T to each vector.", expl="$T(v) = 0$ exactly for: " + ", ".join(t for t, c in opts if c) + ".")
    return msq(m, stem, opts, rng)


def im_members(rng, diff):
    A = rank_r(rng, 3, 3, 2)
    opts = []
    for _ in range(2):
        w = A * rvec(rng, 3, -2, 3)
        if f"${vt(w)}$" not in [o[0] for o in opts]:
            opts.append((f"${vt(w)}$", True))
    while len(opts) < 4:
        w = rvec(rng, 3, -4, 5)
        t = f"${vt(w)}$"
        if t not in [o[0] for o in opts]:
            opts.append((t, A.row_join(w).rank() == A.rank()))
    stem = f"Select all vectors in $\\operatorname{{Im}} T$, where ${T_tex(A)}$."
    m = meta(W, "kernel-image", "membership in the image", "m2w6-im-members", diff,
             trap="the image of a rank-2 map on R^3 is only a plane",
             hint="w is in Im T iff T(v) = w is consistent, i.e. rank[A | w] = rank A.",
             expl=f"rank $A = 2$; in the image: " + ", ".join(t for t, c in opts if c) + " (consistent systems).")
    return msq(m, stem, opts, rng)


def one_one_onto(rng, diff):
    shape = rng.choice([(3, 3, 3), (3, 3, 2), (2, 3, 2), (3, 2, 2), (2, 3, 1)])
    m_, n_, r = shape
    A = rank_r(rng, m_, n_, r)
    inj, surj = r == n_, r == m_
    label = {(True, True): "One-to-one and onto", (True, False): "One-to-one but not onto", (False, True): "Onto but not one-to-one", (False, False): "Neither one-to-one nor onto"}
    names = "xyz"[:n_]
    stem = f"$T: \\mathbb{{R}}^{n_} \\to \\mathbb{{R}}^{m_}$ is ${T_tex(A, names)}$. Which describes $T$?"
    m = meta(W, "injective-surjective", "one-to-one and onto via kernel and image", "m2w6-one-one-onto", diff, conf="inferred",
             hint="One-to-one iff ker T = {0} (rank = n); onto iff rank = m.",
             expl=f"rank $= {r}$: $\\dim\\ker T = {n_ - r}$ ({'one-to-one' if inj else 'not one-to-one'}) and $\\dim\\operatorname{{Im}}T = {r}$ vs ${m_}$ ({'onto' if surj else 'not onto'}).")
    return mcq_fixed(m, stem, list(label.values()), label[(inj, surj)])


def inverse_T(rng, as_mcq, diff):
    A = unimod(rng)
    while any(x == 0 for x in A):
        A = unimod(rng)
    Ai = A.inv()
    if as_mcq:
        stem = f"$T(x, y) = ({lin_tex(list(A[0, :]), 'xy')}, {lin_tex(list(A[1, :]), 'xy')})$ is invertible. Which is $T^{{-1}}(x, y)$?"
        good = f"$({lin_tex(list(Ai[0, :]), 'xy')}, {lin_tex(list(Ai[1, :]), 'xy')})$"
        wrong = [A, A.T, Ai.T, -Ai]
        opts = [f"$({lin_tex(list(M[0, :]), 'xy')}, {lin_tex(list(M[1, :]), 'xy')})$" for M in wrong]
        m = meta(W, "injective-surjective", "inverse of a linear transformation", "m2w6-inverse-mcq", diff, conf="inferred",
                 hint="The matrix of T^{-1} is the inverse of the matrix of T.", expl=f"$[T]^{{-1}} = {mat(Ai)}$, which gives {good}.")
        return mcq(m, stem, good, pick(good, opts), rng)
    p = rvec(rng, 2, -5, 6)
    v = Ai * p
    k = rng.randrange(2)
    stem = f"$T(x, y) = ({lin_tex(list(A[0, :]), 'xy')}, {lin_tex(list(A[1, :]), 'xy')})$. Find component {k + 1} of $T^{{-1}}{vt(p)}$."
    m = meta(W, "injective-surjective", "inverse of a linear transformation", "m2w6-inverse", diff, conf="inferred",
             trap="applying T instead of T^{-1}", hint="Solve T(x, y) = the given vector.",
             expl=f"Solving $T(x, y) = {vt(p)}$ gives $(x, y) = {vt(v)}$.")
    return nat(m, stem, v[k])


def not_injective_k(rng):
    k = sp.Symbol("k")
    while True:
        base = rmat(rng, 2, 3, -3, 4)
        if base.rank() < 2:
            continue
        a, b = rng.choice([1, 2, -1]), rng.choice([1, -1, 2])
        comb = a * base[0, :] + b * base[1, :]
        pos = rng.randrange(3)
        row3 = comb.copy()
        row3[pos] = k
        A = base.col_join(row3)
        sol = sp.solve(A.det(), k)
        if len(sol) == 1 and abs(sol[0]) <= 15:
            break
    stem = f"For which value of $k$ is ${T_tex(A)}$ NOT one-to-one?"
    m = meta(W, "injective-surjective", "one-to-one with a parameter", "m2w6-not-injective-k", "hard", conf="inferred",
             hint="A linear map R^3 -> R^3 fails to be one-to-one exactly when det = 0.",
             expl=f"$\\det = {sp.latex(sp.expand(A.det()))} = 0$ at $k = {fmt(sol[0])}$; then $\\ker T \\ne \\{{0\\}}$.")
    return nat(m, stem, sol[0])


def ker_vec_coeff(rng):
    while True:
        A = rank_r(rng, 2, 3, 2)
        v = A.nullspace()[0]
        if v[0] != 0:
            v = v / v[0]
            if all(x.is_integer and abs(x) <= 9 for x in v):
                break
    which = rng.choice([1, 2])
    stem = f"$\\ker T$ for ${T_tex(A)}$ is spanned by a vector $(1, a, b)$. Find ${'a' if which == 1 else 'b'}$."
    m = meta(W, "kernel-image", "basis of the kernel", "m2w6-ker-vec", "medium",
             hint="Solve the two equations with x = 1.", expl=f"$\\ker T = \\operatorname{{span}}\\{{{vt(v)}\\}}$.")
    return nat(m, stem, v[which])


def properties_msq(rng, diff):
    m_, n_ = rng.choice([(3, 3), (3, 4), (4, 3)])
    r = rng.randint(2, min(m_, n_))
    A = rank_r(rng, m_, n_, r)
    facts = [
        ("$T$ is one-to-one", r == n_),
        ("$T$ is onto", r == m_),
        (f"$\\dim \\ker T = {n_ - r}$", True),
        (f"$\\dim \\operatorname{{Im}} T = {r}$", True),
        (f"$\\dim \\ker T = {r}$", n_ - r == r),
        (f"$\\dim \\operatorname{{Im}} T = {m_}$", r == m_),
    ]
    opts = rng.sample(facts, 4)
    names = "xyzw"[:n_]
    stem = f"$T: \\mathbb{{R}}^{n_} \\to \\mathbb{{R}}^{m_}$, ${T_tex(A, names)}$. Select all true statements."
    m = meta(W, "injective-surjective", "kernel, image and injectivity", "m2w6-properties", diff, conf="inferred",
             hint="Compute the rank once: dim Im = rank, dim ker = n - rank.",
             expl=f"rank $= {r}$, so $\\dim\\operatorname{{Im}}T = {r}$ and $\\dim\\ker T = {n_ - r}$.")
    return msq(m, stem, opts, rng)


THEORY = [
    ("A linear map $T: V \\to W$ is one-to-one if and only if $\\ker T = \\{0\\}$.", True, "$T(u) = T(v) \\iff u - v \\in \\ker T$."),
    ("$\\ker T$ is a subspace of the codomain of $T$.", False, "It is a subspace of the domain."),
    ("For $T: \\mathbb{R}^n \\to \\mathbb{R}^n$, one-to-one and onto are equivalent.", True, "rank-nullity: nullity 0 iff rank n."),
    ("The matrix of a linear map is the same for every choice of ordered bases.", False, "Changing the basis changes the matrix (similar / equivalent matrices)."),
    ("$\\operatorname{Im} T$ is spanned by the images of any basis of the domain.", True, "Every input is a combination of the basis."),
    ("If $\\dim \\ker T = 0$ for $T: \\mathbb{R}^3 \\to \\mathbb{R}^4$, then $T$ is onto.", False, "$\\dim\\operatorname{Im} T = 3 < 4$."),
    ("Reordering the vectors of an ordered basis can change the matrix of $T$.", True, "It permutes rows/columns of the matrix."),
    ("An invertible linear map sends a basis to a basis.", True, "Images are independent (kernel is 0) and span (onto)."),
    ("$\\operatorname{Im} T$ always contains the zero vector.", True, "$T(0) = 0$."),
    ("If $T$ is onto, then $\\ker T = \\{0\\}$.", False, "Projection $\\mathbb{R}^2 \\to \\mathbb{R}$, $(x, y) \\mapsto x$ is onto with a non-zero kernel."),
]
_USED: list = []


def theory_pq(rng, diff):
    want = rng.choice([(True, False), (False, True), (True, True), (False, False)])
    p = rng.choice([s for s in THEORY if s[1] == want[0] and s not in _USED])
    q = rng.choice([s for s in THEORY if s[1] == want[1] and s is not p and s not in _USED])
    _USED.extend([p, q])
    tp = pq_topics(W, THEORY, p, q)
    stem = f"- P: {p[0]}\n- Q: {q[0]}\n\nWhich option is correct?"
    m = meta(W, tp, "theory of kernel, image and matrices", "m2w6-theory-pq", diff, conf="inferred", source="independent_solve_match",
             hint="Use rank-nullity and the definitions of kernel and image.",
             expl=f"P is {'true' if p[1] else 'false'}: {p[2]} Q is {'true' if q[1] else 'false'}: {q[2]}")
    return mcq_fixed(m, stem, PQ_OPTIONS, truth_label(p[1], q[1]))


def comp_group(rng):
    c = sp.Symbol("c")
    while True:
        A = rank_r(rng, 3, 3, 2)
        piv = A.rref()[1]
        # left null vector gives the image equation
        y = A.T.nullspace()[0]
        y = int_vec(y)
        if y[2] != 0 and len(piv) == 2:
            break
    p, q = rng.randint(-4, 5), rng.randint(-4, 5)
    c0 = sp.solve(y[0] * p + y[1] * q + y[2] * c, c)[0]
    shared = f"$T: \\mathbb{{R}}^3 \\to \\mathbb{{R}}^3$ is ${T_tex(A)}$."
    pm = meta(W, "kernel-image", "kernel and image of a map", "m2w6-comp-ki", "medium",
              hint="Row reduce the matrix of T once.", expl=f"The matrix of $T$ is ${mat(A)}$ with rank 2.")
    c1 = nat(meta(W, "kernel-image", "dimension of the kernel", "m2w6-comp-ki-a", "easy", hint="dim ker = 3 - rank.", expl="rank 2, so $\\dim\\ker T = 1$."),
             "Find $\\dim \\ker T$.", 3 - A.rank())
    cols = [A[:, j] for j in range(3)]
    good = f"${setr([cols[j] for j in piv])}$"
    R = A.rref()[0]
    c2 = mcq(meta(W, "kernel-image", "basis of the image", "m2w6-comp-ki-b", "medium", trap="RREF columns are not in the image",
                  hint="Original columns in pivot positions.", expl=f"Pivot columns {', '.join(str(j + 1) for j in piv)} of the matrix give {good}."),
             "Which set is a basis of $\\operatorname{Im} T$?", good,
             pick(good, [f"${setr([R[:, j] for j in piv])}$", f"${setr(cols)}$", f"${setr([cols[piv[0]]])}$", f"${setr([A[0, :].T, A[1, :].T])}$"]), rng)
    c3 = nat(meta(W, "kernel-image", "membership in the image", "m2w6-comp-ki-c", "hard",
                  hint="Im T is a plane through 0; find its equation (or require rank[A | w] = 2).",
                  expl=f"$\\operatorname{{Im}}T$ is the plane ${lin_tex(list(y), 'xyz')} = 0$, so $({p}, {q}, c)$ lies in it when $c = {fmt(c0)}$."),
             f"Find $c$ such that $({p}, {q}, c) \\in \\operatorname{{Im}} T$" + (" (correct to two decimal places)." if not c0.is_integer else "."), c0,
             tolerance=0.0 if c0.is_integer else 0.01)
    return comprehension(pm, shared, [c1, c2, c3])


def generate(rng: random.Random) -> list[dict]:
    _USED.clear()
    items = [
        mat_wrt_basis(rng, False), mat_wrt_basis(rng, False), deriv_matrix(rng), change_coords(rng),
        dim_ker(rng, "easy"), dim_ker(rng, "medium"), dim_im(rng),
        inverse_T(rng, False, "medium"), inverse_T(rng, False, "easy"),
        not_injective_k(rng), ker_vec_coeff(rng),
        ker_basis(rng, "medium"), ker_basis(rng, "hard"), im_basis(rng, "medium"), im_basis(rng, "hard"),
        one_one_onto(rng, "easy"), one_one_onto(rng, "medium"),
        inverse_T(rng, True, "medium"), mat_wrt_basis(rng, True),
        theory_pq(rng, "medium"), theory_pq(rng, "easy"),
        geom_ker(rng), geom_im(rng),
        ker_members(rng, "easy"), ker_members(rng, "medium"),
        im_members(rng, "medium"), im_members(rng, "hard"),
        properties_msq(rng, "medium"), properties_msq(rng, "easy"),
    ]
    items += comp_group(rng)
    return items
