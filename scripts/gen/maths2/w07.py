"""Maths 2, Week 7: Equivalent and similar matrices; introduction to inner products.

Official week text: equivalence and similarity; affine subspaces and affine mappings; lengths and angles; inner products and norms.
Sub-topics: equivalent matrices (official) | similar matrices and invariants (official) | eigenvalues of 2x2 (derived; seen in PYQ notes) |
affine subspaces (official) | affine mappings (official) | lengths and angles (official) | inner product axioms (official) |
norms from inner products (official) | Cauchy-Schwarz / polarisation identities (inferred).
Inner-product keys: <u, v> = u^T M v is an inner product iff M is symmetric positive definite (checked by eigenvalues);
non-bilinear candidates are rejected by a symbolic bilinearity test.
"""
from __future__ import annotations

import math
import random

import sympy as sp

from scripts.gen.lib import comprehension, mat, mcq, mcq_fixed, msq, nat, pick
from scripts.gen.maths2._util import pq_topics, PQ_OPTIONS, fmt, lin_tex, meta, rmat, rvec, truth_label

W = 7
U1, U2, V1, V2 = sp.symbols("u_1 u_2 v_1 v_2")


def vt(v) -> str:
    return "(" + ", ".join(fmt(x) for x in v) + ")"


def unimod(rng, n=2):
    while True:
        P = rmat(rng, n, n, -2, 3)
        if P.det() in (1, -1):
            return P


def spd(rng):
    while True:
        a, b, d = rng.randint(1, 4), rng.randint(-2, 2), rng.randint(1, 4)
        M = sp.Matrix([[a, b], [b, d]])
        if a * d - b * b > 0:
            return M


def form_tex(M) -> str:
    """u^T M v written out in u_1, u_2, v_1, v_2."""
    e = (sp.Matrix([[U1, U2]]) * M * sp.Matrix([V1, V2]))[0]
    terms = []
    for (i, j), (ui, vj) in {(0, 0): (U1, V1), (0, 1): (U1, V2), (1, 0): (U2, V1), (1, 1): (U2, V2)}.items():
        c = M[i, j]
        if c == 0:
            continue
        coef = "" if abs(c) == 1 else fmt(abs(c))
        t = f"{coef}{sp.latex(ui)}{sp.latex(vj)}"
        terms.append((c < 0, t))
    out = ""
    for neg, t in terms:
        out = (f"-{t}" if neg else t) if not out else f"{out} {'-' if neg else '+'} {t}"
    return out


def is_inner_product(M) -> bool:
    M = sp.Matrix(M)
    return M == M.T and all(ev > 0 for ev in M.eigenvals())


# ---------------------------------------------------------------- equivalence and similarity
def rank_r(rng, rows, cols, r):
    while True:
        M = rmat(rng, rows, r, -3, 4) * rmat(rng, r, cols, -2, 3)
        if M.rank() == r and max(abs(x) for x in M) <= 12 and all(any(M[i, :]) for i in range(rows)):
            return M


def equivalent_mcq(rng, diff):
    r = rng.choice([1, 2])
    A = rank_r(rng, 3, 3, r)
    good = rank_r(rng, 3, 3, r)
    while good == A:
        good = rank_r(rng, 3, 3, r)
    bads = [rank_r(rng, 3, 3, rr) for rr in (1, 2, 3) if rr != r] + [rank_r(rng, 2, 3, r)]
    stem = f"Which matrix is **equivalent** to $A = {mat(A)}$ (i.e. $B = QAP$ for some invertible $Q$, $P$)?"
    m = meta(W, "equivalent-matrices", "equivalent matrices", "m2w7-equivalent-mcq", diff,
             trap="a matrix with the same rank but a different size" if diff == "hard" else None,
             hint="Two matrices of the same size are equivalent exactly when they have the same rank.",
             expl=f"rank $A = {r}$. The correct option is $3 \\times 3$ with rank {r}; the others have a different rank or size.")
    return mcq(m, stem, f"${mat(good)}$", [f"${mat(b)}$" for b in bads[:3]], rng)


def equivalent_msq(rng, diff):
    r = 2
    A = rank_r(rng, 3, 3, r)
    opts = []
    for rr, shape in rng.sample([(2, (3, 3)), (2, (3, 3)), (1, (3, 3)), (3, (3, 3)), (2, (2, 3))], 4):
        B = rank_r(rng, shape[0], shape[1], rr)
        opts.append((f"${mat(B)}$", shape == (3, 3) and rr == r))
    if not any(c for _, c in opts):
        return equivalent_msq(rng, diff)
    stem = f"Select all matrices that are equivalent to $A = {mat(A)}$."
    m = meta(W, "equivalent-matrices", "equivalent matrices", "m2w7-equivalent-msq", diff,
             hint="Same size and same rank.", expl=f"rank $A = 2$; equivalent: " + ", ".join(t for t, c in opts if c) + ".")
    return msq(m, stem, opts, rng)


def similar_pair(rng):
    while True:
        A = rmat(rng, 2, 2, -3, 4)
        disc = A.trace() ** 2 - 4 * A.det()
        if disc > 0 and sp.sqrt(disc).is_integer and A[0, 1] != 0:
            return A


def similar_mcq(rng, diff):
    A = similar_pair(rng)
    P = unimod(rng)
    B = P.inv() * A * P
    while B == A or max(abs(x) for x in B) > 15:
        P = unimod(rng)
        B = P.inv() * A * P
    t, d = A.trace(), A.det()
    cands = []
    for M in [A + sp.eye(2), 2 * A, sp.Matrix([[t, 0], [0, 0]]), sp.Matrix([[A[0, 0], -A[0, 1]], [A[1, 0], A[1, 1] + 1]]), sp.Matrix([[d, 1], [0, 1]])]:
        if M.charpoly() != A.charpoly():
            cands.append(f"${mat(M)}$")
    stem = f"Which matrix is similar to $A = {mat(A)}$?"
    m = meta(W, "similar-matrices", "similar matrices", "m2w7-similar-mcq", diff, trap="same trace but different determinant (or vice versa)",
             hint="Similar matrices share trace, determinant and eigenvalues; for 2 x 2 with distinct eigenvalues that is enough.",
             expl=f"${mat(B)} = P^{{-1}}AP$ with $P = {mat(P)}$; it has trace ${t}$ and determinant ${d}$ like $A$. Each other option differs in trace or determinant.")
    return mcq(m, stem, f"${mat(B)}$", pick(f"${mat(B)}$", cands), rng)


def similar_invariant(rng, diff):
    n = 3 if diff == "hard" else 2
    A = rmat(rng, n, n, -3, 4)
    P = unimod(rng, n)
    B = P.inv() * A * P
    what = rng.choice(["trace", "det"])
    val = B.trace() if what == "trace" else B.det()
    stem = f"$B = P^{{-1}}AP$ where $P = {mat(P)}$ and $A = {mat(A)}$. Find $\\{'operatorname{tr}' if what == 'trace' else 'det'}(B)$."
    m = meta(W, "similar-matrices", "invariants of similar matrices", "m2w7-similar-invariant", diff,
             hint="You do not need to compute B.",
             expl=f"Similar matrices have the same {'trace' if what == 'trace' else 'determinant'}: $\\{'operatorname{tr}' if what == 'trace' else 'det'}(B) = \\{'operatorname{tr}' if what == 'trace' else 'det'}(A) = {fmt(val)}$.")
    return nat(m, stem, val)


def eig2(rng, as_mcq):
    A = similar_pair(rng)
    evs = sorted(A.eigenvals().keys())
    lo, hi = evs[0], evs[-1]
    t, d = A.trace(), A.det()
    m = meta(W, "eigenvalues-2x2", "eigenvalues of a 2x2 matrix", "m2w7-eig2" + ("-mcq" if as_mcq else ""), "medium", conf="inferred",
             methods=["trace-det-eigen-shortcut"], hint="lambda^2 - (trace) lambda + det = 0.",
             expl=f"$\\lambda^2 - ({fmt(t)})\\lambda + ({fmt(d)}) = 0$ gives $\\lambda = {fmt(lo)}, {fmt(hi)}$.")
    if as_mcq:
        good = f"${fmt(lo)}$ and ${fmt(hi)}$"
        pairs = [(-lo, -hi), (A[0, 0], A[1, 1]), (lo + 1, hi + 1), (t, d), (lo - 1, hi + 1), (-hi, -lo + 1)]
        wrong = [f"${fmt(min(p))}$ and ${fmt(max(p))}$" for p in pairs if sorted(p) != [lo, hi]]  # multiset must differ
        return mcq(m, f"What are the eigenvalues of ${mat(A)}$?", good, pick(good, wrong), rng)
    return nat(m, f"Find the larger eigenvalue of ${mat(A)}$.", hi)


def similar_msq(rng):
    a, b, c, d, p, q, r, s = sp.symbols("a b c d p q r s")
    A, P = sp.Matrix([[a, b], [c, d]]), sp.Matrix([[p, q], [r, s]])
    B = P.inv() * A * P
    simp = lambda e: sp.simplify(e) == 0
    Ac, Pc = sp.Matrix([[1, 1], [0, 2]]), sp.Matrix([[1, 1], [0, 1]])
    Bc = Pc.inv() * Ac * Pc
    facts = [
        ("$\\det A = \\det B$", simp(B.det() - A.det())),
        ("$\\operatorname{tr} A = \\operatorname{tr} B$", simp(B.trace() - A.trace())),
        ("$A$ and $B$ have the same characteristic polynomial", simp(sp.expand((B - sp.Symbol('x') * sp.eye(2)).det() - (A - sp.Symbol('x') * sp.eye(2)).det()))),
        ("$A = B$", Bc == Ac),
        ("$A$ and $B$ have the same eigenvectors", all((Bc * v).rank() == 0 or sp.Matrix.hstack(Bc * v, v).rank() == 1 for v in [ev[2][0] for ev in Ac.eigenvects()])),
        ("$A$ and $B$ have the same rank", True),
        ("$AB = BA$", Ac * Bc == Bc * Ac),
    ]
    opts = rng.sample(facts, 4)
    if not any(c for _, c in opts) or all(c for _, c in opts):
        return similar_msq(rng)
    stem = "$A$ and $B$ are similar $2 \\times 2$ matrices. Select all statements that **must** be true."
    m = meta(W, "similar-matrices", "invariants of similar matrices", "m2w7-similar-msq", "medium", conf="official",
             trap="similar matrices need not have the same eigenvectors",
             hint="B = P^{-1}AP: which quantities survive conjugation?",
             expl="det, trace, characteristic polynomial (so eigenvalues) and rank are invariant (checked symbolically for generic $A$, $P$); "
                  "$A = \\begin{pmatrix} 1 & 1 \\\\ 0 & 2 \\end{pmatrix}$, $P = \\begin{pmatrix} 1 & 1 \\\\ 0 & 1 \\end{pmatrix}$ gives $B = P^{-1}AP = \\operatorname{diag}(1, 2)$, a counterexample to: "
                  + (", ".join(t for t, c in opts if not c) or "none of the listed statements") + ".")
    return msq(m, stem, opts, rng)


# ---------------------------------------------------------------- affine
def affine_dim(rng):
    while True:
        A = rank_r(rng, rng.choice([2, 3]), 4, rng.choice([1, 2]))
        x0 = rvec(rng, 4, -2, 3)
        b = A * x0
        if any(b):
            break
    eqs = ", ".join(f"{lin_tex(list(A[i, :]), ('x', 'y', 'z', 'w'))} = {fmt(b[i])}" for i in range(A.rows))
    d = 4 - A.rank()
    stem = f"The solution set of ${eqs}$ in $\\mathbb{{R}}^4$ is an affine subspace. Find its dimension."
    redundant = A.rank() < A.rows
    m = meta(W, "affine-subspaces", "dimension of an affine subspace", "m2w7-affine-dim", "medium", methods=["row-proportionality-rank"] if redundant else [],
             trap="redundant equations" if redundant else None,
             hint="Affine solution set = particular solution + null space; its dimension is the nullity.",
             expl=f"The system is consistent (e.g. ${vt(x0)}$ solves it) and the coefficient matrix has rank {A.rank()}, so the dimension is $4 - {A.rank()} = {d}$.")
    return nat(m, stem, d)


def affine_param(rng):
    while True:
        A = rmat(rng, 1, 3, -3, 4, nonzero=True)
        x0 = rvec(rng, 3, -2, 3)
        b = (A * x0)[0]
        if b != 0:
            break
    ns = A.nullspace()
    ns = [v * sp.lcm([sp.fraction(x)[1] for x in v]) for v in ns]
    span = f"\\operatorname{{span}}\\{{{vt(ns[0])}, {vt(ns[1])}\\}}"
    good = f"${vt(x0)} + {span}$"
    not_sol = x0 + sp.Matrix([1, 0, 0]) if (A * (x0 + sp.Matrix([1, 0, 0])))[0] != b else x0 + sp.Matrix([0, 1, 0])
    wrong = [f"${span}$", f"${vt(not_sol)} + {span}$", f"${vt(x0)} + \\operatorname{{span}}\\{{{vt(A.T)}\\}}$", f"${vt(A.T)} + {span}$"]
    stem = f"Which describes the solution set of ${lin_tex(list(A), 'xyz')} = {fmt(b)}$ in $\\mathbb{{R}}^3$?"
    m = meta(W, "affine-subspaces", "affine subspace as particular solution + null space", "m2w7-affine-param", "medium",
             trap="forgetting the particular solution (that would be a subspace)",
             hint="Any one solution plus every solution of the homogeneous equation.",
             expl=f"${vt(x0)}$ is a particular solution and the homogeneous solutions are ${span}$.")
    return mcq(m, stem, good, pick(good, wrong), rng)


def affine_not_subspace(rng):
    a, b, c = [rng.choice([1, 2, -1, 3]) for _ in range(3)]
    d = rng.choice([1, 2, -3, 5])
    good = f"$\\{{(x, y, z) : {lin_tex([a, b, c], 'xyz')} = {d}\\}}$"
    wrong = [f"$\\{{(x, y, z) : {lin_tex([a, b, c], 'xyz')} = 0\\}}$", "$\\{(x, y, z) : x^2 + y^2 = 1\\}$", "$\\{(x, y, z) : xyz = 0\\}$", "$\\{(x, y, z) : x \\ge 0\\}$"]
    stem = "Which set is an affine subspace of $\\mathbb{R}^3$ but **not** a subspace?"
    m = meta(W, "affine-subspaces", "affine vs linear subspaces", "m2w7-affine-not-subspace", "easy",
             hint="Affine subspace = translate of a subspace; it is a subspace only if it passes through 0.",
             expl=f"{good} is a plane shifted away from the origin ($0$ does not satisfy it). The homogeneous plane is a genuine subspace; the others are not affine.")
    return mcq(m, stem, good, wrong[:1] + rng.sample(wrong[1:], 2), rng)


def affine_map(rng):
    A = rmat(rng, 2, 2, -3, 4, nonzero=True)
    b = rvec(rng, 2, -4, 5)
    v = rvec(rng, 2, -3, 4)
    w = A * v + b
    k = rng.randrange(2)
    stem = f"The affine map $F(x) = Ax + b$ has $A = {mat(A)}$ and $b = {vt(b)}$. Find component {k + 1} of $F{vt(v)}$."
    m = meta(W, "affine-subspaces", "affine mappings", "m2w7-affine-map", "easy", conf="official",
             hint="Multiply first, then add b.", expl=f"$A{vt(v)} + b = {vt(A * v)} + {vt(b)} = {vt(w)}$.")
    return nat(m, stem, w[k])


# ---------------------------------------------------------------- inner products, norms, angles
def angle(rng, diff):
    while True:
        u, v = rvec(rng, 3, -3, 4), rvec(rng, 3, -3, 4)
        dot = u.dot(v)
        if dot != 0 and sp.Matrix.hstack(u, v).rank() == 2:
            break
    th = math.degrees(math.acos(float(dot / (u.norm() * v.norm()))))
    stem = f"Find the angle (in degrees, correct to two decimal places) between $u = {vt(u)}$ and $v = {vt(v)}$ using the dot product."
    m = meta(W, "norm-angle-cauchy-schwarz", "angle between vectors", "m2w7-angle", diff,
             hint="cos(theta) = u.v / (|u| |v|).",
             expl=f"$u \\cdot v = {dot}$, $\\|u\\| = {sp.latex(u.norm())}$, $\\|v\\| = {sp.latex(v.norm())}$, so $\\theta = \\cos^{{-1}}(\\cdot) \\approx {th:.2f}^\\circ$.")
    return nat(m, stem, th, tolerance=0.01)


def angle_type(rng):
    kind = rng.choice(["acute", "right", "obtuse"])
    while True:
        u, v = rvec(rng, 3, -3, 4), rvec(rng, 3, -3, 4)
        d = u.dot(v)
        if (kind == "acute" and d > 0) or (kind == "right" and d == 0) or (kind == "obtuse" and d < 0):
            if sp.Matrix.hstack(u, v).rank() == 2:
                break
    stem = f"The angle between $u = {vt(u)}$ and $v = {vt(v)}$ is:"
    labels = ["Acute", "A right angle", "Obtuse", "Zero (the vectors are parallel)"]
    m = meta(W, "norm-angle-cauchy-schwarz", "angle between vectors", "m2w7-angle-type", "easy",
             hint="Only the sign of the dot product matters.", expl=f"$u \\cdot v = {d}$, which is {'positive' if d > 0 else 'zero' if d == 0 else 'negative'}.")
    return mcq_fixed(m, stem, labels, {"acute": "Acute", "right": "A right angle", "obtuse": "Obtuse"}[kind])


def ip_value(rng):
    M = spd(rng)
    u, v = rvec(rng, 2, -4, 5), rvec(rng, 2, -4, 5)
    val = (u.T * M * v)[0]
    stem = f"On $\\mathbb{{R}}^2$ let $\\langle u, v \\rangle = {form_tex(M)}$. Find $\\langle {vt(u)}, {vt(v)} \\rangle$."
    m = meta(W, "inner-product-axioms", "evaluating an inner product", "m2w7-ip-value", "easy",
             hint="Substitute u_1, u_2, v_1, v_2 carefully.", expl=f"$u^T M v$ with $M = {mat(M)}$ gives ${fmt(val)}$.")
    return nat(m, stem, val)


def ip_norm(rng, diff):
    M = spd(rng)
    u = rvec(rng, 2, -4, 5)
    val = sp.sqrt((u.T * M * u)[0])
    if val.is_integer:
        return ip_norm(rng, diff)
    stem = f"With the inner product $\\langle u, v \\rangle = {form_tex(M)}$ on $\\mathbb{{R}}^2$, find $\\|{vt(u)}\\|$ correct to two decimal places."
    m = meta(W, "norm-angle-cauchy-schwarz", "norm induced by an inner product", "m2w7-ip-norm", diff, trap="using the standard dot product instead",
             hint="||u|| = sqrt(<u, u>) for THIS inner product.", expl=f"$\\langle u, u \\rangle = {fmt((u.T * M * u)[0])}$, so $\\|u\\| \\approx {float(val):.2f}$.")
    return nat(m, stem, float(val), tolerance=0.01)


def polarisation(rng):
    nu, nv = rng.randint(2, 6), rng.randint(2, 6)
    dot = rng.randint(-nu * nv + 1, nu * nv - 1)
    sign = rng.choice([1, -1])
    val = nu ** 2 + sign * 2 * dot + nv ** 2
    stem = f"In an inner product space, $\\|u\\| = {nu}$, $\\|v\\| = {nv}$ and $\\langle u, v \\rangle = {dot}$. Find $\\|u {'+' if sign > 0 else '-'} v\\|^2$."
    m = meta(W, "norm-angle-cauchy-schwarz", "expanding norms with inner products", "m2w7-polarisation", "medium", conf="inferred",
             trap="forgetting the cross term 2<u, v>",
             hint="Expand <u +/- v, u +/- v> using bilinearity.", expl=f"$\\|u {'+' if sign > 0 else '-'} v\\|^2 = {nu}^2 {'+' if sign > 0 else '-'} 2({dot}) + {nv}^2 = {val}$.")
    return nat(m, stem, val)


IP_CANDS = [  # (latex, M or None for non-bilinear, bilinear?)
    ("u_1v_1 + 2u_2v_2", sp.Matrix([[1, 0], [0, 2]])),
    ("u_1v_1 - u_2v_2", sp.Matrix([[1, 0], [0, -1]])),
    ("u_1v_2 + u_2v_1", sp.Matrix([[0, 1], [1, 0]])),
    ("u_1v_1 + u_1v_2 + u_2v_1 + 3u_2v_2", sp.Matrix([[1, 1], [1, 3]])),
    ("2u_1v_1 + u_1v_2 + 3u_2v_2", sp.Matrix([[2, 1], [0, 3]])),
    ("u_1v_1 + 2u_1v_2 + 2u_2v_1 + u_2v_2", sp.Matrix([[1, 2], [2, 1]])),
    ("u_1^2v_1^2 + u_2^2v_2^2", None),
    ("u_1v_1", sp.Matrix([[1, 0], [0, 0]])),
    ("3u_1v_1 - u_1v_2 - u_2v_1 + u_2v_2", sp.Matrix([[3, -1], [-1, 1]])),
]


def ip_ok(cand) -> bool:
    tex, M = cand
    if M is None:  # verify non-bilinearity symbolically: <2u, v> != 2<u, v>
        f = lambda a, b: a[0] ** 2 * b[0] ** 2 + a[1] ** 2 * b[1] ** 2
        return sp.simplify(f((2 * U1, 2 * U2), (V1, V2)) - 2 * f((U1, U2), (V1, V2))) == 0
    return is_inner_product(M)


def ip_mcq(rng, diff):
    good = rng.choice([c for c in IP_CANDS if ip_ok(c)])
    bad = rng.sample([c for c in IP_CANDS if not ip_ok(c)], 3)
    stem = "Which formula defines an inner product on $\\mathbb{R}^2$ (with $u = (u_1, u_2)$, $v = (v_1, v_2)$)?"
    m = meta(W, "inner-product-axioms", "inner product axioms", "m2w7-ip-mcq", diff,
             trap="symmetric but not positive definite",
             hint="Write it as u^T M v: need M symmetric with both eigenvalues > 0 (and the formula must be bilinear).",
             expl=f"$\\langle u, v \\rangle = {good[0]}$ has a symmetric positive definite matrix; the others fail symmetry, positivity (e.g. $\\langle u, u \\rangle \\le 0$ for some $u \\ne 0$) or linearity.")
    return mcq(m, stem, f"$\\langle u, v \\rangle = {good[0]}$", [f"$\\langle u, v \\rangle = {b[0]}$" for b in bad], rng)


def ip_msq(rng, diff):
    opts = [(f"$\\langle u, v \\rangle = {c[0]}$", ip_ok(c)) for c in rng.sample(IP_CANDS, 4)]
    if not any(c for _, c in opts) or all(c for _, c in opts):
        return ip_msq(rng, diff)
    stem = "Select all formulas that define an inner product on $\\mathbb{R}^2$."
    m = meta(W, "inner-product-axioms", "inner product axioms", "m2w7-ip-msq", diff,
             hint="Symmetric, bilinear, and <u, u> > 0 for u != 0.",
             expl="Inner products: " + (", ".join(t for t, c in opts if c) or "none") + " (symmetric positive definite matrices).")
    return msq(m, stem, opts, rng)


THEORY = [
    ("Two $3 \\times 3$ matrices with the same rank are equivalent.", True, "Both reduce to the same rank normal form."),
    ("Two $2 \\times 2$ matrices with the same determinant are similar.", False, "$I$ and $\\begin{pmatrix} 1 & 1 \\\\ 0 & 1 \\end{pmatrix}$ both have det 1 but only $I$ is similar to $I$."),
    ("If $A$ is similar to $B$, then $A^2$ is similar to $B^2$.", True, "$(P^{-1}AP)^2 = P^{-1}A^2P$."),
    ("For any inner product, $|\\langle u, v \\rangle| \\le \\|u\\|\\,\\|v\\|$.", True, "Cauchy-Schwarz."),
    ("Every affine subspace of $\\mathbb{R}^n$ contains the zero vector.", False, "The line $y = 1$ in $\\mathbb{R}^2$."),
    ("The dot product is the only inner product on $\\mathbb{R}^2$.", False, "$u_1v_1 + 2u_2v_2$ is another."),
    ("If $\\|u + v\\| = \\|u\\| + \\|v\\|$ for non-zero $u, v$, then $v$ is a positive multiple of $u$.", True, "Equality in the triangle inequality forces equality in Cauchy-Schwarz with $\\langle u, v \\rangle > 0$."),
    ("Similar matrices have the same eigenvalues.", True, "They have the same characteristic polynomial."),
    ("An affine map $F(x) = Ax + b$ with $b \\ne 0$ is linear.", False, "$F(0) = b \\ne 0$."),
    ("$\\|cu\\| = c\\|u\\|$ for every real number $c$.", False, "It is $|c|\\,\\|u\\|$; take $c = -1$."),
]
_USED: list = []


def theory_pq(rng, diff):
    want = rng.choice([(True, False), (False, True), (True, True), (False, False)])
    p = rng.choice([s for s in THEORY if s[1] == want[0] and s not in _USED])
    q = rng.choice([s for s in THEORY if s[1] == want[1] and s is not p and s not in _USED])
    _USED.extend([p, q])
    tp = pq_topics(W, THEORY, p, q)
    stem = f"- P: {p[0]}\n- Q: {q[0]}\n\nWhich option is correct?"
    m = meta(W, tp, "theory: similarity, affine sets, inner products", "m2w7-theory-pq", diff, conf="inferred", source="independent_solve_match",
             hint="Look for a small counterexample to each claim.",
             expl=f"P is {'true' if p[1] else 'false'}: {p[2]} Q is {'true' if q[1] else 'false'}: {q[2]}")
    return mcq_fixed(m, stem, PQ_OPTIONS, truth_label(p[1], q[1]))


def comp_group(rng):
    M = spd(rng)
    while True:
        u, v = rvec(rng, 2, -3, 4), rvec(rng, 2, -3, 4)
        ip = (u.T * M * v)[0]
        nu2, nv2 = (u.T * M * u)[0], (v.T * M * v)[0]
        if ip != 0 and sp.Matrix.hstack(u, v).rank() == 2 and not sp.sqrt(nu2).is_integer:
            break
    cos = float(ip / sp.sqrt(nu2 * nv2))
    shared = f"On $\\mathbb{{R}}^2$ define $\\langle u, v \\rangle = {form_tex(M)}$. Let $u = {vt(u)}$ and $v = {vt(v)}$."
    pm = meta(W, "inner-product-axioms", "computing with an inner product", "m2w7-comp-ip", "medium",
              hint="Everything uses THIS inner product, not the dot product.", expl=f"The inner product is $u^T M v$ with $M = {mat(M)}$.")
    c1 = nat(meta(W, "inner-product-axioms", "evaluating an inner product", "m2w7-comp-ip-a", "easy", hint="Substitute.", expl=f"$\\langle u, v \\rangle = {fmt(ip)}$."),
             "Find $\\langle u, v \\rangle$.", ip)
    c2 = nat(meta(W, "norm-angle-cauchy-schwarz", "norm induced by an inner product", "m2w7-comp-ip-b", "medium", trap="using the dot product norm",
                  hint="||u|| = sqrt(<u, u>).", expl=f"$\\langle u, u \\rangle = {fmt(nu2)}$, so $\\|u\\| \\approx {math.sqrt(nu2):.2f}$."),
             "Find $\\|u\\|$ correct to two decimal places.", math.sqrt(nu2), tolerance=0.01)
    c3 = nat(meta(W, "norm-angle-cauchy-schwarz", "angle in an inner product space", "m2w7-comp-ip-c", "hard",
                  hint="cos(theta) = <u, v> / (||u|| ||v||).", expl=f"$\\cos\\theta = {fmt(ip)} / \\sqrt{{{fmt(nu2)} \\cdot {fmt(nv2)}}} \\approx {cos:.2f}$."),
             "Find $\\cos\\theta$, where $\\theta$ is the angle between $u$ and $v$ for this inner product (two decimal places).", cos, tolerance=0.01)
    return comprehension(pm, shared, [c1, c2, c3])


def generate(rng: random.Random) -> list[dict]:
    _USED.clear()
    items = [
        ip_norm(rng, "medium"), ip_norm(rng, "hard"),
        angle(rng, "easy"), angle(rng, "medium"),
        ip_value(rng), similar_invariant(rng, "easy"), similar_invariant(rng, "hard"),
        eig2(rng, False), affine_dim(rng), affine_map(rng), polarisation(rng),
        equivalent_mcq(rng, "easy"), equivalent_mcq(rng, "hard"),
        similar_mcq(rng, "hard"), similar_mcq(rng, "medium"),
        ip_mcq(rng, "medium"), ip_mcq(rng, "hard"),
        affine_param(rng), affine_not_subspace(rng),
        theory_pq(rng, "medium"), theory_pq(rng, "easy"),
        angle_type(rng), eig2(rng, True),
        similar_msq(rng), similar_msq(rng),
        equivalent_msq(rng, "easy"), equivalent_msq(rng, "medium"),
        ip_msq(rng, "medium"), ip_msq(rng, "easy"),
    ]
    items += comp_group(rng)
    return items
