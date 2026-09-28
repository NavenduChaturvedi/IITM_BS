"""Maths 2, Week 8: Orthogonality, orthonormality, Gram-Schmidt.

Official week text: orthogonality and linear independence; orthonormal basis; projections using inner products;
Gram-Schmidt; orthogonal transformations and rotations.
Sub-topics: orthogonal vectors (official) | orthonormal sets and bases (official) | coordinates in an orthonormal basis (official) |
projection onto a vector / plane (official) | Gram-Schmidt (official) | orthogonal matrices (official: orthogonal transformations) |
rotations and reflections in R^2 (official: rotations) | orthogonal complement (inferred) | theory (inferred).
"""
from __future__ import annotations

import math
import random

import sympy as sp

from scripts.gen.lib import comprehension, mat, mcq, mcq_fixed, msq, nat, pick
from scripts.gen.maths2._util import pq_topics, PQ_OPTIONS, fmt, meta, rmat, rvec, truth_label

W = 8


def vt(v) -> str:
    return "(" + ", ".join(fmt(x) for x in v) + ")"


def setr(vs) -> str:
    return "\\{" + ", ".join(vt(v) for v in vs) + "\\}"


def proj(v, u):
    return (v.dot(u) / u.dot(u)) * u


def orth_pair(rng, n=3):
    while True:
        u = rvec(rng, n, -3, 4)
        v = rvec(rng, n, -3, 4)
        v = v - proj(v, u)
        v = v * sp.lcm([sp.fraction(x)[1] for x in v])
        g = sp.gcd(list(v))
        if g:
            v = v / g
        if any(v) and max(abs(x) for x in v) <= 9:
            return u, v


# integer matrices whose columns are orthogonal with equal norm k: Q = M / k is orthogonal
ORTHO_INT = [
    (sp.Matrix([[1, 2, 2], [2, 1, -2], [2, -2, 1]]), 3),
    (sp.Matrix([[2, -1, 2], [2, 2, -1], [1, -2, -2]]), 3),
    (sp.Matrix([[3, 4], [-4, 3]]), 5),
    (sp.Matrix([[5, -12], [12, 5]]), 13),
    (sp.Matrix([[6, 3, 2], [-3, 2, 6], [2, -6, 3]]), 7),
]


def orth_k(rng, diff):
    while True:
        u = rvec(rng, 3, -4, 5)
        pos = rng.randrange(3)
        if u[pos] == 0:
            continue
        v = rvec(rng, 3, -4, 5)
        k = sp.Symbol("k")
        v2 = v.copy()
        v2[pos] = k
        sol = sp.solve(u.dot(v2), k)
        if sol and sol[0].is_integer:
            break
    stem = f"Find $k$ such that ${vt(u)}$ and ${vt(v2)}$ are orthogonal (standard dot product)."
    m = meta(W, "orthogonality", "orthogonal vectors", "m2w8-orth-k", diff,
             hint="Orthogonal means the dot product is 0.", expl=f"${vt(u)} \\cdot {vt(v2)} = {sp.latex(sp.expand(u.dot(v2)))} = 0$ gives $k = {fmt(sol[0])}$.")
    return nat(m, stem, sol[0])


def proj_coeff(rng, diff):
    u, v = rvec(rng, 3, -3, 4), rvec(rng, 3, -4, 5)
    while u.dot(v) == 0:
        v = rvec(rng, 3, -4, 5)
    p = proj(v, u)
    k = rng.randrange(3)
    stem = f"Find component {k + 1} of the projection of $v = {vt(v)}$ onto $u = {vt(u)}$" + (" (correct to two decimal places)." if not p[k].is_integer else ".")
    m = meta(W, "projection", "projection onto a vector", "m2w8-proj-coeff", diff, trap="dividing by |u| instead of |u|^2" if diff != "easy" else None,
             hint="proj_u v = (v.u / u.u) u.", expl=f"$\\frac{{v \\cdot u}}{{u \\cdot u}} = \\frac{{{v.dot(u)}}}{{{u.dot(u)}}}$, so $\\operatorname{{proj}}_u v = {vt(p)}$.")
    return nat(m, stem, p[k], tolerance=0.0 if p[k].is_integer else 0.01)


def proj_plane(rng):
    u1, u2 = orth_pair(rng)
    v = rvec(rng, 3, -4, 5)
    p = proj(v, u1) + proj(v, u2)
    k = rng.randrange(3)
    stem = (f"$W = \\operatorname{{span}}{setr([u1, u2])}$ (the two spanning vectors are orthogonal). Find component {k + 1} of the orthogonal projection of "
            f"$v = {vt(v)}$ onto $W$" + (" (two decimal places)." if not p[k].is_integer else "."))
    m = meta(W, "projection", "projection onto a plane", "m2w8-proj-plane", "hard", methods=["gram-schmidt-projection-subtraction"],
             trap="adding projections is only valid because the spanning vectors are orthogonal",
             hint="With an orthogonal spanning set, add the projections onto each vector.",
             expl=f"$\\operatorname{{proj}}_W v = \\operatorname{{proj}}_{{u_1}} v + \\operatorname{{proj}}_{{u_2}} v = {vt(p)}$.")
    return nat(m, stem, p[k], tolerance=0.0 if p[k].is_integer else 0.01)


def dist_to_line(rng):
    u, v = rvec(rng, 3, -3, 4), rvec(rng, 3, -4, 5)
    while sp.Matrix.hstack(u, v).rank() < 2:
        v = rvec(rng, 3, -4, 5)
    r = v - proj(v, u)
    d = sp.sqrt(r.dot(r))
    stem = f"Find the distance from the point ${vt(v)}$ to the line $\\operatorname{{span}}\\{{{vt(u)}\\}}$ (two decimal places)."
    m = meta(W, "projection", "distance via orthogonal component", "m2w8-dist-line", "hard",
             hint="Subtract the projection onto the line; the length of what remains is the distance.",
             expl=f"$v - \\operatorname{{proj}}_u v = {vt(r)}$, whose length is $\\approx {float(d):.2f}$.")
    return nat(m, stem, float(d), tolerance=0.01)


def gs_component(rng, diff):
    while True:
        v1, v2 = rvec(rng, 3, -2, 3), rvec(rng, 3, -3, 4)
        if sp.Matrix.hstack(v1, v2).rank() == 2 and v1.dot(v2) != 0:
            break
    u2 = v2 - proj(v2, v1)
    k = rng.randrange(3)
    stem = (f"Apply Gram-Schmidt (without normalising) to $v_1 = {vt(v1)}$, $v_2 = {vt(v2)}$: $u_1 = v_1$, $u_2 = v_2 - \\operatorname{{proj}}_{{u_1}} v_2$. "
            f"Find component {k + 1} of $u_2$" + (" (two decimal places)." if not u2[k].is_integer else "."))
    m = meta(W, "gram-schmidt", "Gram-Schmidt step", "m2w8-gs-component", diff, methods=["gram-schmidt-projection-subtraction"],
             hint="Subtract the projection of v_2 onto u_1.", expl=f"$\\operatorname{{proj}}_{{u_1}} v_2 = \\frac{{{v2.dot(v1)}}}{{{v1.dot(v1)}}}u_1$, so $u_2 = {vt(u2)}$.")
    return nat(m, stem, u2[k], tolerance=0.0 if u2[k].is_integer else 0.01)


def onb_coord(rng):
    M, k = rng.choice([o for o in ORTHO_INT if o[0].rows == 3])
    Q = M / k
    v = rvec(rng, 3, -4, 5)
    j = rng.randrange(3)
    c = v.dot(Q[:, j])
    basis = ", ".join(f"\\tfrac{{1}}{{{k}}}{vt(M[:, i])}" for i in range(3))
    stem = f"$\\{{{basis}\\}}$ is an orthonormal basis of $\\mathbb{{R}}^3$. Find the coefficient of basis vector {j + 1} when $v = {vt(v)}$ is written in this basis" + (" (two decimal places)." if not c.is_integer else ".")
    m = meta(W, "orthonormal-basis", "coordinates in an orthonormal basis", "m2w8-onb-coord", "medium",
             hint="For an orthonormal basis the coefficient is just <v, e_j>.", expl=f"$\\langle v, e_{j + 1} \\rangle = {fmt(c)}$.")
    return nat(m, stem, c, tolerance=0.0 if c.is_integer else 0.01)


def rotation_sum(rng):
    deg = rng.choice([30, 45, 60, 120, 135, 150, 210, 300])
    a, b = rng.randint(-5, 5), rng.randint(-5, 5)
    while a == 0 and b == 0:
        a, b = rng.randint(-5, 5), rng.randint(-5, 5)
    t = sp.rad(deg)
    R = sp.Matrix([[sp.cos(t), -sp.sin(t)], [sp.sin(t), sp.cos(t)]])
    w = R * sp.Matrix([a, b])
    s = float(sp.N(w[0] + w[1]))
    stem = f"Rotate $({a}, {b})$ counterclockwise about the origin by ${deg}^\\circ$. Find the sum of the two components of the result (two decimal places)."
    m = meta(W, "geometric-transformations", "rotation in R^2", "m2w8-rotation-sum", "medium", trap="rotating clockwise instead",
             hint="Use [[cos t, -sin t], [sin t, cos t]].", expl=f"The rotated vector is $({sp.latex(sp.nsimplify(w[0]))}, {sp.latex(sp.nsimplify(w[1]))})$; the sum is $\\approx {s:.2f}$.")
    return nat(m, stem, s, tolerance=0.01)


def ortho_scale(rng):
    M, k = rng.choice(ORTHO_INT)
    stem = f"For which positive $c$ is $\\frac{{1}}{{c}}{mat(M)}$ an orthogonal matrix?"
    m = meta(W, "orthogonality", "orthogonal matrices", "m2w8-ortho-scale", "easy",
             hint="The columns must become unit vectors (they are already mutually orthogonal).",
             expl=f"Each column has length $\\sqrt{{{M[:, 0].dot(M[:, 0])}}} = {k}$, so $c = {k}$.")
    return nat(m, stem, k)


def orthonormal_mcq(rng, diff, which):
    M, k = [o for o in ORTHO_INT if o[0].rows == 3][which]
    i, j = rng.sample(range(3), 2)
    good_vs = [M[:, i] / k, M[:, j] / k]
    tex = lambda vs: "$\\{" + ", ".join(f"\\tfrac{{1}}{{{k}}}{vt(v * k)}" for v in vs) + "\\}$"
    good = tex(good_vs)
    wrong = ["$" + setr([M[:, i], M[:, j]]) + "$",
             tex([M[:, i] / k, (M[:, i] + M[:, j]) / k]),
             tex([M[:, i] / k, M[:, i] / k * -1])]
    wrong.append("$\\{" + ", ".join(f"\\tfrac{{1}}{{{k + 1}}}{vt(v * k)}" for v in good_vs) + "\\}$")
    stem = "Which set is orthonormal (standard dot product)?"
    m = meta(W, "orthonormal-basis", "orthonormal sets", "m2w8-orthonormal-mcq", diff, trap="orthogonal but not unit length",
             hint="Orthonormal = pairwise orthogonal AND each of length 1.",
             expl=f"The vectors in {good} are orthogonal with length 1. The others are not unit vectors, or are not orthogonal.")
    return mcq(m, stem, good, pick(good, wrong), rng)


def proj_vector_mcq(rng, diff):
    u, v = rvec(rng, 3, -3, 4), rvec(rng, 3, -4, 5)
    while u.dot(v) == 0 or sp.Matrix.hstack(u, v).rank() < 2:
        v = rvec(rng, 3, -4, 5)
    p = proj(v, u)
    wrong = [proj(u, v), (v.dot(u) / sp.sqrt(u.dot(u))) * u, v - p, v.dot(u) * u]
    stem = f"What is the projection of $v = {vt(v)}$ onto $u = {vt(u)}$?"
    m = meta(W, "projection", "projection onto a vector", "m2w8-proj-mcq", diff, trap="projecting u onto v instead",
             hint="proj_u v = (v.u / u.u) u points along u.", expl=f"$\\operatorname{{proj}}_u v = \\frac{{{v.dot(u)}}}{{{u.dot(u)}}}{vt(u)} = {vt(p)}$.")
    return mcq(m, stem, f"${vt(p)}$", pick(f"${vt(p)}$", [f"${vt(w)}$" for w in wrong]), rng)


def gs_output(rng):
    while True:
        v1, v2 = rvec(rng, 2, -3, 4), rvec(rng, 2, -3, 4)
        if sp.Matrix.hstack(v1, v2).rank() == 2 and v1.dot(v2) != 0:
            break
    u1 = v1
    u2 = v2 - proj(v2, v1)
    e1, e2 = u1 / u1.norm(), u2 / u2.norm()
    tv = lambda v: "(" + ", ".join(sp.latex(sp.radsimp(x)) for x in v) + ")"
    good = f"$\\{{{tv(e1)}, {tv(e2)}\\}}$"
    f1, f2 = v2 / v2.norm(), (v1 - proj(v1, v2)) / (v1 - proj(v1, v2)).norm()
    wrong = [f"$\\{{{tv(f1)}, {tv(f2)}\\}}$", f"$\\{{{tv(e1)}, {tv(v2 / v2.norm())}\\}}$", f"$\\{{{tv(u1)}, {tv(u2)}\\}}$", f"$\\{{{tv(e1)}, {tv(-e1)}\\}}$"]
    stem = f"Apply Gram-Schmidt (in the order $v_1$, $v_2$, normalising at the end) to $v_1 = {vt(v1)}$, $v_2 = {vt(v2)}$. Which orthonormal basis results?"
    m = meta(W, "gram-schmidt", "Gram-Schmidt", "m2w8-gs-output", "hard", methods=["gram-schmidt-projection-subtraction"], trap="processing the vectors in the other order",
             hint="e_1 = v_1/|v_1|; then subtract the projection of v_2 on e_1 and normalise.",
             expl=f"$u_2 = v_2 - \\operatorname{{proj}}_{{v_1}}v_2 = {vt(u2)}$; normalising gives {good}.")
    return mcq(m, stem, good, pick(good, wrong), rng)


def orth_matrix_mcq(rng, diff):
    M, k = rng.choice(ORTHO_INT)
    Q = M / k
    good = f"$\\tfrac{{1}}{{{k}}}{mat(M)}$"
    M2 = M.copy()
    M2[0, 0] = -M2[0, 0]
    wrong = [f"${mat(M)}$", f"$\\tfrac{{1}}{{{k}}}{mat(M2)}$", f"$\\tfrac{{1}}{{{k * k}}}{mat(M)}$", f"$\\tfrac{{1}}{{{k}}}{mat(M + sp.eye(M.rows))}$"]
    assert Q.T * Q == sp.eye(M.rows) and (M2 / k).T * (M2 / k) != sp.eye(M.rows)
    stem = "Which matrix is orthogonal ($Q^TQ = I$)?"
    m = meta(W, "orthogonality", "orthogonal matrices", "m2w8-orth-matrix", diff, trap="orthogonal columns that are not unit length" if diff != "easy" else None,
             hint="Columns must be orthonormal.", expl=f"The columns of {good} are orthonormal, so $Q^TQ = I$ (checked). The integer matrix has orthogonal columns of length {k}, not 1.")
    return mcq(m, stem, good, pick(good, wrong), rng)


def rotation_matrix(rng):
    deg = rng.choice([30, 45, 60, 90, 120])
    t = sp.rad(deg)
    R = sp.Matrix([[sp.cos(t), -sp.sin(t)], [sp.sin(t), sp.cos(t)]])
    stem = f"Which matrix rotates vectors in $\\mathbb{{R}}^2$ counterclockwise by ${deg}^\\circ$?"
    Ref = sp.Matrix([[sp.cos(2 * t), sp.sin(2 * t)], [sp.sin(2 * t), -sp.cos(2 * t)]])
    wrong = [R.T, Ref, sp.Matrix([[sp.sin(t), -sp.cos(t)], [sp.cos(t), sp.sin(t)]]), -R]
    m = meta(W, "geometric-transformations", "rotation matrices", "m2w8-rotation-matrix", "easy",
             hint="The first column is where (1, 0) goes: (cos t, sin t).", expl=f"$R = \\begin{{pmatrix}} \\cos t & -\\sin t \\\\ \\sin t & \\cos t \\end{{pmatrix}}$ with $t = {deg}^\\circ$ gives ${mat(R)}$.")
    return mcq(m, stem, f"${mat(R)}$", pick(f"${mat(R)}$", [f"${mat(w)}$" for w in wrong]), rng)


def reflection(rng):
    u = rvec(rng, 2, -3, 4)
    v = rvec(rng, 2, -4, 5)
    while sp.Matrix.hstack(u, v).rank() < 2 or u.dot(v) == 0:
        v = rvec(rng, 2, -4, 5)
    r = 2 * proj(v, u) - v
    stem = f"Reflect $v = {vt(v)}$ across the line through the origin in the direction ${vt(u)}$. What is the image?"
    m = meta(W, "geometric-transformations", "reflection across a line", "m2w8-reflection", "medium", conf="inferred",
             hint="Reflection = 2 proj_u(v) - v.", expl=f"$2\\operatorname{{proj}}_u v - v = {vt(2 * proj(v, u))} - {vt(v)} = {vt(r)}$.")
    return mcq(m, stem, f"${vt(r)}$", pick(f"${vt(r)}$", [f"${vt(w)}$" for w in (proj(v, u), v - 2 * proj(v, u), -v, 2 * proj(v, u) + v, sp.Matrix([r[1], r[0]]))]), rng)


def orth_complement(rng):
    u1, u2 = rvec(rng, 3, -3, 4), rvec(rng, 3, -3, 4)
    while sp.Matrix.hstack(u1, u2).rank() < 2:
        u2 = rvec(rng, 3, -3, 4)
    n = u1.cross(u2)
    n = n / sp.gcd(list(n))
    wrong = [u1 + u2, u1 - u2, sp.Matrix([n[1], n[0], n[2]]) if sp.Matrix([n[1], n[0], n[2]]) != n else n + sp.Matrix([1, 0, 0]), sp.Matrix([n[0], -n[1], n[2]])]
    wrong = [w for w in wrong if w.dot(u1) != 0 or w.dot(u2) != 0]
    stem = f"$W = \\operatorname{{span}}{setr([u1, u2])}$. Which vector spans $W^{{\\perp}}$?"
    m = meta(W, "orthogonality", "orthogonal complement", "m2w8-orth-complement", "medium", conf="inferred",
             hint="It must be orthogonal to BOTH spanning vectors (cross product works in R^3).",
             expl=f"${vt(n)}$ is orthogonal to both spanning vectors (dot products 0), and $\\dim W^\\perp = 1$.")
    return mcq(m, stem, f"${vt(n)}$", pick(f"${vt(n)}$", [f"${vt(w)}$" for w in wrong] + [f"${vt(2 * n + sp.Matrix([0, 0, 1]))}$", f"${vt(u1)}$"]), rng)


def orth_set_msq(rng, what):
    opts = []
    while len(opts) < 4:
        kind = rng.choice(["orth", "orth", "not", "onb"])
        if kind == "orth":
            u, v = orth_pair(rng)
            t = f"${setr([u, v])}$"
            ok = what == "orthogonal" or (u.dot(u) == 1 and v.dot(v) == 1)
        elif kind == "onb":
            M, k = rng.choice([o for o in ORTHO_INT if o[0].rows == 3])
            t = "$\\{" + ", ".join(f"\\tfrac{{1}}{{{k}}}{vt(M[:, i])}" for i in range(2)) + "\\}$"
            ok = True
        else:
            u, v = rvec(rng, 3, -3, 4), rvec(rng, 3, -3, 4)
            t = f"${setr([u, v])}$"
            ok = u.dot(v) == 0 and (what == "orthogonal" or (u.dot(u) == 1 and v.dot(v) == 1))
        if t not in [o[0] for o in opts]:
            opts.append((t, ok))
    if not any(c for _, c in opts) or all(c for _, c in opts):
        return orth_set_msq(rng, what)
    stem = f"Select all **{what}** sets (standard dot product)."
    m = meta(W, "orthonormal-basis" if what == "orthonormal" else "orthogonality", f"{what} sets", f"m2w8-{what}-msq", "medium" if what == "orthonormal" else "easy",
             hint="Check every dot product" + (" and every length." if what == "orthonormal" else "."),
             expl="Qualifying sets: " + ", ".join(t for t, c in opts if c) + ".")
    return msq(m, stem, opts, rng)


def orth_matrix_props(rng, diff):
    M, k = rng.choice(ORTHO_INT)
    Q = M / k
    n = M.rows
    facts = [
        ("$Q^T Q = I$", Q.T * Q == sp.eye(n)),
        ("$Q^{-1} = Q^T$", Q.inv() == Q.T),
        ("$\\det Q = \\pm 1$", abs(Q.det()) == 1),
        ("$Q$ is symmetric", Q == Q.T),
        ("$\\|Qx\\| = \\|x\\|$ for every $x$", True),
        (f"$\\det Q = {k}$", Q.det() == k),
        ("The rows of $Q$ are orthonormal", Q * Q.T == sp.eye(n)),
    ]
    opts = rng.sample(facts, 4)
    if all(c for _, c in opts):
        return orth_matrix_props(rng, diff)
    stem = f"Let $Q = \\tfrac{{1}}{{{k}}}{mat(M)}$. Select all true statements."
    m = meta(W, "orthogonality", "orthogonal matrices", "m2w8-orth-props", diff,
             hint="An orthogonal matrix preserves lengths and has Q^{-1} = Q^T.",
             expl=f"$Q^TQ = I$ (checked), so $Q^{{-1}} = Q^T$, $\\det Q = {fmt(Q.det())}$, rows are orthonormal and lengths are preserved; $Q$ is {'' if Q == Q.T else 'not '}symmetric.")
    return msq(m, stem, opts, rng)


def ortho_to_both(rng, diff):
    u1, u2 = rvec(rng, 3, -3, 4), rvec(rng, 3, -3, 4)
    while sp.Matrix.hstack(u1, u2).rank() < 2:
        u2 = rvec(rng, 3, -3, 4)
    n = u1.cross(u2)
    n = n / sp.gcd(list(n))
    opts = [(f"${vt(c * n)}$", True) for c in rng.sample([1, -1, 2, -2], 2)]
    while len(opts) < 4:
        w = rvec(rng, 3, -4, 5)
        t = f"${vt(w)}$"
        if t not in [o[0] for o in opts]:
            opts.append((t, w.dot(u1) == 0 and w.dot(u2) == 0))
    stem = f"Select all vectors orthogonal to both ${vt(u1)}$ and ${vt(u2)}$."
    m = meta(W, "orthogonality", "orthogonal vectors", "m2w8-ortho-both", diff, trap="orthogonal to one of them only" if diff != "easy" else None,
             hint="Both dot products must be 0.", expl=f"All such vectors are multiples of ${vt(n)}$ (the cross product).")
    return msq(m, stem, opts, rng)


THEORY = [
    ("A set of non-zero pairwise orthogonal vectors is linearly independent.", True, "Take the inner product of a relation with each vector."),
    ("Every linearly independent set is orthogonal.", False, "$\\{(1, 0), (1, 1)\\}$."),
    ("If $Q$ is orthogonal then $\\det Q = 1$.", False, "A reflection has $\\det = -1$."),
    ("Rotations of $\\mathbb{R}^2$ preserve lengths and angles.", True, "They are orthogonal transformations."),
    ("Gram-Schmidt applied to a linearly dependent list produces a zero vector at some step.", True, "A dependent vector equals its projection onto the previous span."),
    ("The projection of $v$ onto $u$ is always parallel to $v$.", False, "It is parallel to $u$."),
    ("If $\\{e_1, \\dots, e_n\\}$ is orthonormal, then $\\|\\sum c_i e_i\\|^2 = \\sum c_i^2$.", True, "Pythagoras for orthonormal vectors."),
    ("The product of two orthogonal matrices is orthogonal.", True, "$(Q_1Q_2)^T Q_1Q_2 = Q_2^TQ_1^TQ_1Q_2 = I$."),
    ("A $3 \\times 3$ matrix with orthogonal columns is always an orthogonal matrix.", False, "The columns also need unit length."),
    ("$\\operatorname{proj}_u v$ depends on the length of $u$.", False, "Scaling $u$ by $c$ cancels in $(v \\cdot u)u / (u \\cdot u)$."),
]
_USED: list = []


def theory_pq(rng, diff):
    want = rng.choice([(True, False), (False, True), (True, True), (False, False)])
    p = rng.choice([s for s in THEORY if s[1] == want[0] and s not in _USED])
    q = rng.choice([s for s in THEORY if s[1] == want[1] and s is not p and s not in _USED])
    _USED.extend([p, q])
    tp = pq_topics(W, THEORY, p, q)
    stem = f"- P: {p[0]}\n- Q: {q[0]}\n\nWhich option is correct?"
    m = meta(W, tp, "theory of orthogonality", "m2w8-theory-pq", diff, conf="inferred", source="independent_solve_match",
             hint="Test each claim on a 2 x 2 example.", expl=f"P is {'true' if p[1] else 'false'}: {p[2]} Q is {'true' if q[1] else 'false'}: {q[2]}")
    return mcq_fixed(m, stem, PQ_OPTIONS, truth_label(p[1], q[1]))


def comp_group(rng):
    while True:
        v1, v2 = rvec(rng, 3, -2, 3), rvec(rng, 3, -3, 4)
        if sp.Matrix.hstack(v1, v2).rank() == 2 and v1.dot(v2) != 0:
            u2 = v2 - proj(v2, v1)
            if all(sp.fraction(x)[1] in (1, 2, 3, 6) for x in u2):
                break
    w = rvec(rng, 3, -4, 5)
    while sp.Matrix.hstack(v1, v2, w).rank() < 3:
        w = rvec(rng, 3, -4, 5)
    pw = proj(w, v1) + proj(w, u2)
    k = rng.randrange(3)
    shared = f"Let $v_1 = {vt(v1)}$ and $v_2 = {vt(v2)}$. Gram-Schmidt without normalising gives $u_1 = v_1$ and $u_2 = v_2 - \\operatorname{{proj}}_{{u_1}} v_2$."
    pm = meta(W, "gram-schmidt", "Gram-Schmidt and projection", "m2w8-comp-gs", "hard", methods=["gram-schmidt-projection-subtraction"],
              hint="u_1, u_2 are an orthogonal basis of span{v_1, v_2}.", expl=f"$u_2 = {vt(u2)}$.")
    c1 = nat(meta(W, "gram-schmidt", "Gram-Schmidt step", "m2w8-comp-gs-a", "medium", hint="Subtract the projection.", expl=f"$u_2 = {vt(u2)}$."),
             "Find the first component of $u_2$" + ("." if u2[0].is_integer else " (two decimal places)."), u2[0], tolerance=0.0 if u2[0].is_integer else 0.01)
    c2 = nat(meta(W, "gram-schmidt", "Gram-Schmidt step", "m2w8-comp-gs-b", "medium", hint="u_2 . u_2.", expl=f"$\\|u_2\\|^2 = {fmt(u2.dot(u2))}$."),
             "Find $\\|u_2\\|^2$" + ("." if u2.dot(u2).is_integer else " (two decimal places)."), u2.dot(u2), tolerance=0.0 if u2.dot(u2).is_integer else 0.01)
    c3 = nat(meta(W, "projection", "projection onto a plane", "m2w8-comp-gs-c", "hard", trap="projecting onto v_1, v_2 (not orthogonal) and adding",
                  hint="Use the ORTHOGONAL pair u_1, u_2 and add the two projections.", expl=f"$\\operatorname{{proj}}_{{u_1}} w + \\operatorname{{proj}}_{{u_2}} w = {vt(pw)}$."),
             f"Find component {k + 1} of the projection of $w = {vt(w)}$ onto $\\operatorname{{span}}\\{{v_1, v_2\\}}$" + ("." if pw[k].is_integer else " (two decimal places)."),
             pw[k], tolerance=0.0 if pw[k].is_integer else 0.01)
    return comprehension(pm, shared, [c1, c2, c3])


def generate(rng: random.Random) -> list[dict]:
    _USED.clear()
    items = [
        orth_k(rng, "easy"), orth_k(rng, "easy"),
        proj_coeff(rng, "medium"), proj_coeff(rng, "easy"), proj_plane(rng),
        gs_component(rng, "medium"), gs_component(rng, "hard"),
        onb_coord(rng), rotation_sum(rng), dist_to_line(rng), ortho_scale(rng),
        orthonormal_mcq(rng, "easy", 0), orthonormal_mcq(rng, "medium", 2),
        proj_vector_mcq(rng, "easy"), proj_vector_mcq(rng, "medium"), gs_output(rng),
        orth_matrix_mcq(rng, "medium"), orth_matrix_mcq(rng, "easy"),
        rotation_matrix(rng), orth_complement(rng), reflection(rng),
        theory_pq(rng, "medium"), theory_pq(rng, "hard"),
        orth_set_msq(rng, "orthogonal"), orth_set_msq(rng, "orthonormal"),
        orth_matrix_props(rng, "medium"), orth_matrix_props(rng, "easy"),
        ortho_to_both(rng, "easy"), ortho_to_both(rng, "medium"),
    ]
    items += comp_group(rng)
    return items
