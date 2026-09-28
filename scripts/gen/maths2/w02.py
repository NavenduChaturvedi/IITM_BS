"""Maths 2, Week 2: Solving linear equations.

Official week text: determinants (part 3); Cramer's rule; solutions with invertible coefficient matrix;
echelon form; row reduction; Gaussian elimination.
Sub-topics: row operations and det (official) | Cramer's rule (official) | inverse and Ax=b (official) |
echelon / reduced echelon form (official) | Gaussian elimination (official) | consistency and solution types (inferred) |
elementary matrices (inferred).
"""
from __future__ import annotations

import random

import sympy as sp

from scripts.gen.lib import comprehension, mat, mcq, mcq_fixed, msq, nat, pick
from scripts.gen.maths2._util import (pq_topics, PQ_OPTIONS, apply_op, dollars, fmt, is_ref, is_rref, meta, nonsingular, rmat, row_op_tex,
                                      rvec, system_tex, truth_label)

W = 2


def rand_op(rng, n, kinds=("swap", "scale", "add")):
    k = rng.choice(kinds)
    i, j = rng.sample(range(n), 2)
    if k == "swap":
        return ("swap", i, j)
    if k == "scale":
        return ("scale", i, rng.choice([2, 3, -2, 5, -1]))
    return ("add", i, j, rng.choice([2, -3, 4, -1, 5]))


def det_rowops(rng, as_mcq, diff="medium"):
    n = 3
    A = nonsingular(rng, n, -3, 4)
    d = A.det()
    ops = [rand_op(rng, n, ("swap",)), rand_op(rng, n, ("scale",)), rand_op(rng, n, ("add",))]
    if diff == "easy":
        ops = [ops[1], ops[2]]
    rng.shuffle(ops)
    B = A
    for op in ops:
        B = apply_op(B, op)
    dB = B.det()
    steps = ", then ".join(f"${row_op_tex(o)}$" for o in ops)
    stem = f"$A$ is a $3 \\times 3$ matrix with $\\det A = {fmt(d)}$. The matrix $B$ is obtained from $A$ by {steps}. Find $\\det B$."
    scale = next(o[2] for o in ops if o[0] == "scale")
    swap_f = -1 if any(o[0] == "swap" for o in ops) else 1
    m = meta(W, "det-row-operations", "effect of row operations on the determinant", "m2w2-det-rowops", diff,
             trap="adding a multiple of a row does not change det",
             hint="Swap: sign flips. Scale a row by c: det scales by c. Add a multiple of another row: no change.",
             expl=(f"Swap gives factor $-1$, s" if swap_f == -1 else "S") + f"caling gives factor ${scale}$, row addition gives factor $1$: $\\det B = {'(-1)' if swap_f == -1 else ''}({scale})({fmt(d)}) = {fmt(dB)}$ (checked on a concrete $A$).")
    if not as_mcq:
        return nat(m, stem, dB)
    add_c = next(o[3] for o in ops if o[0] == "add")
    return mcq(m, stem, dollars(dB), pick(dollars(dB), [dollars(-dB), dollars(dB * add_c), dollars(scale * d), dollars(d), dollars(-d), dollars(-dB * add_c), dollars(dB + scale), dollars(2 * dB)]), rng)


def cramer_value(rng, diff):
    n = 2 if diff == "easy" else 3
    A = nonsingular(rng, n, -3, 4, det_max=12)
    x = sp.Matrix([sp.Rational(rng.randint(-6, 6), rng.choice([1, 1, 2])) for _ in range(n)])
    b = A * x
    names = ("x", "y", "z")
    k = rng.randrange(n)
    Ak = A.copy()
    Ak[:, k] = b
    val = Ak.det() / A.det()
    assert val == x[k]
    stem = f"Use Cramer's rule to find ${names[k]}$ for the system\n\n{system_tex(A, b)}"
    m = meta(W, "cramers-rule", "Cramer's rule", "m2w2-cramer", diff,
             hint=f"Replace column {k + 1} of the coefficient matrix by the right-hand side.",
             expl=f"${names[k]} = \\det A_{k + 1} / \\det A = {fmt(Ak.det())} / {fmt(A.det())} = {fmt(val)}$.")
    return nat(m, stem, val, tolerance=0.0)


def cramer_which(rng):
    A = nonsingular(rng, 3, -3, 4)
    b = rvec(rng, 3, -5, 6)
    k = rng.randrange(3)
    names = ("x", "y", "z")
    cols = lambda j: mat(A[:, :j].row_join(b).row_join(A[:, j + 1:]))
    stem = f"For the system\n\n{system_tex(A, b)}\n\nwhich expression gives ${names[k]}$ by Cramer's rule?"
    correct = f"$\\dfrac{{\\det {cols(k)}}}{{\\det {mat(A)}}}$"
    other = [(k + 1) % 3, (k + 2) % 3]
    d = [f"$\\dfrac{{\\det {cols(j)}}}{{\\det {mat(A)}}}$" for j in other]
    d.append(f"$\\dfrac{{\\det {mat(A)}}}{{\\det {cols(k)}}}$")
    m = meta(W, "cramers-rule", "Cramer's rule", "m2w2-cramer-which", "easy",
             hint="Which column corresponds to the unknown you want?",
             expl=f"${names[k]}$ is column {k + 1}, so replace column {k + 1} by $b$ in the numerator; the denominator is $\\det A$.")
    return mcq(m, stem, correct, d, rng)


def inverse_entry(rng, n):
    A = nonsingular(rng, n, -3, 4, det_max=6)
    Ai = A.inv()
    i, j = rng.randrange(n), rng.randrange(n)
    while n == 3 and Ai[i, j] == 0:
        i, j = rng.randrange(n), rng.randrange(n)
    stem = f"Let $A = {mat(A)}$. Find the $({i + 1}, {j + 1})$ entry of $A^{{-1}}$" + (" (correct to two decimal places)." if not Ai[i, j].is_integer else ".")
    m = meta(W, "inverse-solve", "inverse via adjugate", "m2w2-inverse-entry", "easy" if n == 2 else "hard",
             trap="the adjugate is the TRANSPOSE of the cofactor matrix" if n == 3 else None,
             hint="A^{-1} = adj(A) / det A, and adj(A) is the transpose of the cofactor matrix.",
             expl=f"$\\det A = {fmt(A.det())}$ and $A^{{-1}} = {mat(Ai)}$, so the entry is ${fmt(Ai[i, j])}$.")
    return nat(m, stem, Ai[i, j], tolerance=0.01 if not Ai[i, j].is_integer else 0.0)


def inverse_pick(rng):
    A = nonsingular(rng, 2, -4, 5, det_max=5)
    while abs(A.det()) == 1 and A[0, 1] == A[1, 0]:
        A = nonsingular(rng, 2, -4, 5, det_max=5)
    Ai = A.inv()
    d = A.det()
    a, b, c, e = A
    no_swap = sp.Matrix([[a, -b], [-c, e]]) / d
    no_sign = sp.Matrix([[e, b], [c, a]]) / d
    no_det = sp.Matrix([[e, -b], [-c, a]])
    trans = Ai.T
    stem = f"Which matrix is the inverse of $A = {mat(A)}$?"
    m = meta(W, "inverse-solve", "inverse of a 2x2 matrix", "m2w2-inverse-pick", "easy",
             hint="Swap the diagonal, negate the off-diagonal, divide by det A.",
             expl=f"$A^{{-1}} = \\frac{{1}}{{{fmt(d)}}}{mat(sp.Matrix([[e, -b], [-c, a]]))} = {mat(Ai)}$; check $AA^{{-1}} = I$.")
    return mcq(m, stem, f"${mat(Ai)}$", pick(f"${mat(Ai)}$", [f"${mat(no_swap)}$", f"${mat(no_sign)}$", f"${mat(no_det)}$", f"${mat(trans)}$"]), rng)


def solve_inverse(rng):
    A = nonsingular(rng, 2, -4, 5, det_max=4)
    Ai = A.inv()
    x = rvec(rng, 2, -6, 7)
    b = A * x
    k = rng.randrange(2)
    stem = f"Given $A^{{-1}} = {mat(Ai)}$ and $b = {mat(b)}$, the solution of $Ax = b$ is $x = (x_1, x_2)$. Find $x_{k + 1}$."
    m = meta(W, "inverse-solve", "solving Ax = b with the inverse", "m2w2-solve-inverse", "medium", trap="computing b A^{-1} instead of A^{-1} b",
             hint="x = A^{-1} b: multiply in that order.", expl=f"$x = A^{{-1}}b = {mat(x)}$, so $x_{k + 1} = {fmt(x[k])}$.")
    return nat(m, stem, x[k])


def gauss_solve(rng, diff):
    A = nonsingular(rng, 3, -3, 4, det_max=20)
    x = rvec(rng, 3, -4, 5, nonzero=False)
    b = A * x
    k = rng.randrange(3)
    names = ("x", "y", "z")
    stem = f"Solve by Gaussian elimination and enter the value of ${names[k]}$:\n\n{system_tex(A, b)}"
    m = meta(W, "gaussian-elimination", "Gaussian elimination on a 3x3 system", "m2w2-gauss", diff, methods=[],
             hint="Eliminate below each pivot, then back-substitute.",
             expl=f"Row reducing $[A \\mid b]$ gives the unique solution $(x, y, z) = ({', '.join(fmt(v) for v in x)})$.")
    return nat(m, stem, x[k])


def pivots(rng):
    r = rng.choice([1, 2, 3])
    while True:
        base = rmat(rng, r, 4, -3, 4)
        if base.rank() == r:
            break
    comb = rmat(rng, 4 - r, r, -2, 3) if r < 4 else sp.zeros(0, r)
    M = base.col_join(comb * base) if r < 4 else base
    rows = list(range(4))
    rng.shuffle(rows)
    M = M.extract(rows, list(range(4)))
    stem = f"How many pivots (leading entries) does a row echelon form of ${mat(M)}$ have?"
    m = meta(W, "gaussian-elimination", "row reduction and pivots", "m2w2-pivots", "easy", methods=["row-proportionality-rank"],
             trap="rows that are combinations of other rows",
             hint="Some rows are combinations of others; they become zero rows.",
             expl=f"Row reduction leaves {M.rank()} non-zero rows, so there are {M.rank()} pivots (the rank).")
    return nat(m, stem, M.rank())


def echelon_msq(rng, diff):
    cands = []
    while len(cands) < 4:
        M = rmat(rng, 3, 4, -2, 3)
        kind = rng.choice(["ref", "ref", "rref", "bad"])
        if kind in ("ref", "rref"):
            M = sp.Matrix(M.echelon_form()) if kind == "ref" else M.rref()[0]
        if M.is_zero_matrix:
            continue
        t = f"${mat(M)}$"
        if t not in [c[0] for c in cands]:
            cands.append((t, is_ref(M) if diff == "easy" else is_rref(M)))
    if not any(c for _, c in cands) or all(c for _, c in cands):
        return echelon_msq(rng, diff)
    what = "row echelon form" if diff == "easy" else "reduced row echelon form"
    stem = f"Select all matrices that are in **{what}**."
    m = meta(W, "gaussian-elimination", what, f"m2w2-echelon-{'ref' if diff == 'easy' else 'rref'}", diff,
             trap="leading entries must move strictly right; RREF also needs 1s and zeros above" if diff != "easy" else None,
             hint="Check zero rows at the bottom and leading entries moving right" + ("; for RREF also leading 1s with zeros above and below." if diff != "easy" else "."),
             expl="Checked row by row: " + "; ".join(f"option {i + 1} {'is' if c else 'is not'}" for i, (_, c) in enumerate(cands)) + f" in {what}.")
    return msq(m, stem, cands, rng)


def rref_pick(rng):
    while True:
        M = rmat(rng, 3, 4, -3, 4)
        R = M.rref()[0]
        if M.rank() == 3 and any(not v.is_integer for v in R) is False:
            break
    wrong1 = sp.Matrix(M.echelon_form())
    wrong2 = R.copy()
    wrong2[:, 3] = -wrong2[:, 3]
    wrong3 = R.copy()
    wrong3.row_swap(0, 1)
    wrong4 = R.copy()
    wrong4[2, 3] = wrong4[2, 3] + 1
    stem = f"What is the reduced row echelon form of ${mat(M)}$?"
    m = meta(W, "gaussian-elimination", "reduced row echelon form", "m2w2-rref-pick", "medium",
             hint="RREF: leading 1s, zeros above and below each leading 1.",
             expl=f"Gauss-Jordan elimination gives ${mat(R)}$ (it is unique).")
    return mcq(m, stem, f"${mat(R)}$", pick(f"${mat(R)}$", [f"${mat(wrong2)}$", f"${mat(wrong3)}$", f"${mat(wrong1)}$", f"${mat(wrong4)}$"]), rng)


def elementary(rng, kinds, diff):
    op = rand_op(rng, 3, kinds)
    E = apply_op(sp.eye(3), op)
    others = []
    for alt in [("swap",) + tuple(sorted(rng.sample(range(3), 2))), ("scale", op[1], 2 if op[0] != "scale" or op[2] != 2 else 3),
                ("add", op[2] if op[0] == "add" else 0, op[1] if op[0] == "add" else 1, op[3] if op[0] == "add" else 2),
                ("add", op[1] if op[0] == "add" else 2, op[2] if op[0] == "add" else 0, -(op[3]) if op[0] == "add" else -2)]:
        others.append(f"${mat(apply_op(sp.eye(3), alt))}$")
    stem = f"Which elementary matrix $E$ satisfies $EA = $ the result of applying ${row_op_tex(op)}$ to any $3 \\times 3$ matrix $A$?"
    m = meta(W, "gaussian-elimination", "elementary matrices", "m2w2-elementary", diff, conf="inferred",
             hint="Apply the same row operation to the identity matrix.",
             expl=f"Applying ${row_op_tex(op)}$ to $I_3$ gives $E = {mat(E)}$; left-multiplying by $E$ performs that operation.")
    return mcq(m, stem, f"${mat(E)}$", pick(f"${mat(E)}$", others), rng)


def rowop_which(rng):
    A = rmat(rng, 3, 3, -3, 4, nonzero=True)
    op = rand_op(rng, 3, ("add",))
    B = apply_op(A, op)
    alts = [("add", op[2], op[1], op[3]), ("add", op[1], op[2], -op[3]), ("scale", op[1], op[3]), ("swap", op[1], op[2])]
    alts = [a for a in alts if apply_op(A, a) != B]
    stem = f"$A = {mat(A)}$ and $B = {mat(B)}$. Which single row operation turns $A$ into $B$?"
    m = meta(W, "gaussian-elimination", "identifying row operations", "m2w2-rowop-which", "easy",
             hint="Find the row that changed and express the change in terms of another row.",
             expl=f"Only row {op[1] + 1} changed, by ${fmt(op[3])}$ times row {op[2] + 1}: ${row_op_tex(op)}$.")
    return mcq(m, stem, f"${row_op_tex(op)}$", pick(f"${row_op_tex(op)}$", [f"${row_op_tex(a)}$" for a in alts]), rng)


def solution_type_k(rng, ask):
    k = sp.Symbol("k")
    while True:
        a, b = rng.randint(1, 4), rng.randint(-3, 4)
        k0 = rng.choice([-3, -2, 2, 3, 4])
        # rows: r1, r2 and a third row that becomes (r1 + a r2) when k = k0 in the last coefficient
        r1 = sp.Matrix([[1, 1, rng.randint(-2, 3)]])
        r2 = sp.Matrix([[0, 1, rng.randint(-2, 3)]]) + sp.Matrix([[rng.randint(-2, 2), 0, 0]])
        comb = r1 + a * r2
        A = r1.col_join(r2).col_join(sp.Matrix([[comb[0], comb[1], k]]))
        b1, b2 = rng.randint(-5, 5), rng.randint(-5, 5)
        m0 = comb[2]
        rhs_c = b1 + a * b2 if ask == "infinite" else b1 + a * b2 + rng.choice([1, 2, -1])
        bb = sp.Matrix([b1, b2, rhs_c])
        if A.subs(k, m0).rank() == 2 and m0 != 0:
            break
    names = ("x", "y", "z")
    Ak = A.subs(k, m0)
    aug = Ak.row_join(bb)
    kind = "infinitely many solutions" if Ak.rank() == aug.rank() else "no solution"
    assert (kind == "infinitely many solutions") == (ask == "infinite")
    det_k = sp.solve(A.det(), k)
    assert det_k == [m0]
    stem_sys = system_tex(A, bb)
    stem = f"Consider the system\n\n{stem_sys}\n\nFor which value of $k$ does the system have **{kind}**?"
    others = [dollars(v) for v in (m0 + 1, -m0, m0 - 1, 0, 2 * m0) if v != m0]
    m = meta(W, "system-solution-types", "consistency and number of solutions", f"m2w2-soltype-{ask}", "hard",
             conf="inferred", trap="det = 0 alone does not tell you which of 'none' or 'infinite'",
             hint="First find where det = 0, then compare rank of A with rank of [A | b] at that k.",
             expl=f"$\\det A = {sp.latex(sp.factor(A.det()))}$ vanishes only at $k = {fmt(m0)}$; there rank$(A) = 2$ and rank$[A\\mid b] = {aug.rank()}$, so the system has {kind}. For other $k$ the solution is unique.")
    return mcq(m, stem, dollars(m0), pick(dollars(m0), others), rng)


def consistency_b(rng):
    c = sp.Symbol("c")
    while True:
        r1 = rmat(rng, 1, 3, -3, 4, nonzero=True)
        r2 = rmat(rng, 1, 3, -3, 4)
        a1, a2 = rng.choice([1, 2, -1]), rng.choice([1, -1, 2, 3])
        A = r1.col_join(r2).col_join(a1 * r1 + a2 * r2)
        if A.rank() == 2:
            break
    b1, b2 = rng.randint(-6, 6), rng.randint(-6, 6)
    while b1 == 0 and b2 == 0:  # b = (0, 0, c) would make c = 0 guessable (QA loop 1)
        b1, b2 = rng.randint(-6, 6), rng.randint(-6, 6)
    bb = sp.Matrix([b1, b2, c])
    sol = sp.solve(sp.Eq(c, a1 * b1 + a2 * b2), c)[0]
    assert A.row_join(bb.subs(c, sol)).rank() == 2 and A.row_join(bb.subs(c, sol + 1)).rank() == 3
    stem = f"For $A = {mat(A)}$ and $b = ({fmt(b1)}, {fmt(b2)}, c)^T$, the system $Ax = b$ is consistent for exactly one value of $c$. Find it."
    m = meta(W, "system-solution-types", "consistency condition on b", "m2w2-consistency-b", "hard", conf="inferred", methods=["row-proportionality-rank"],
             hint="Row 3 of A is a combination of rows 1 and 2; the same combination must hold for b.",
             expl=f"Row 3 $= {a1}\\cdot$row 1 $ {'+' if a2 > 0 else '-'} {abs(a2)}\\cdot$row 2, so consistency needs $c = {a1}({fmt(b1)}) {'+' if a2 > 0 else '-'} {abs(a2)}({fmt(b2)}) = {fmt(sol)}$.")
    return nat(m, stem, sol)


def invertible_msq(rng):
    opts = []
    while len(opts) < 4:
        n = rng.choice([2, 3])
        if rng.random() < 0.45:
            A = rmat(rng, n, n, -3, 4)
            if n == 2:
                A[1, :] = rng.choice([2, -1, 3]) * A[0, :]
            else:
                A[2, :] = A[0, :] + rng.choice([1, -2]) * A[1, :]
        else:
            A = rmat(rng, n, n, -3, 4)
        t = f"${mat(A)}$"
        if t not in [o[0] for o in opts]:
            opts.append((t, A.det() != 0))
    if not any(c for _, c in opts) or all(c for _, c in opts):
        return invertible_msq(rng)
    stem = "Select all invertible matrices."
    m = meta(W, "inverse-solve", "invertibility test", "m2w2-invertible-msq", "easy", methods=["row-proportionality-rank"],
             hint="A square matrix is invertible exactly when its determinant is non-zero.",
             expl="Determinants: " + ", ".join(f"option {i + 1}: {'non-zero' if c else '0'}" for i, (_, c) in enumerate(opts)) + ".")
    return msq(m, stem, opts, rng)


def ref_statements(rng):
    while True:
        n_piv = rng.choice([2, 3])
        R = sp.zeros(3, 4)
        cols = sorted(rng.sample(range(3), n_piv))
        for i, cidx in enumerate(cols):
            R[i, cidx] = rng.choice([1, 2, -1, 3])
            for j in range(cidx + 1, 4):
                R[i, j] = rng.randint(-3, 3)
        if rng.random() < 0.5 and n_piv < 3:
            R[n_piv, 3] = rng.choice([1, 2, -4])  # inconsistent row 0 0 0 | c
        if is_ref(R):
            break
    A, b = R[:, :3], R[:, 3]
    rA, rAb = A.rank(), R.rank()
    consistent = rA == rAb
    free = 3 - rA
    facts = [
        ("The system is consistent", consistent),
        ("The system has a unique solution", consistent and free == 0),
        ("The system has infinitely many solutions", consistent and free > 0),
        (f"The coefficient matrix has rank {rA}", True),
        (f"There is exactly one free variable", consistent and free == 1),
        ("The system has no solution", not consistent),
    ]
    opts = rng.sample(facts, 4)
    if not any(c for _, c in opts):
        return ref_statements(rng)
    stem = f"The augmented matrix of a system in unknowns $x, y, z$ has been reduced to\n\n$$[A \\mid b] = \\left[{mat(R).replace('pmatrix', 'array').replace('{array}', '{array}{ccc|c}', 1)}\\right]$$\n\nSelect all true statements."
    m = meta(W, "system-solution-types", "reading solutions from echelon form", "m2w2-ref-statements", "medium", conf="inferred",
             trap="a row 0 0 0 | c with c != 0" if not consistent else None,
             hint="Compare the number of pivots in A with those in [A | b]; free variables = unknowns - pivots.",
             expl=f"rank$(A) = {rA}$, rank$[A\\mid b] = {rAb}$: the system is {'consistent' if consistent else 'inconsistent'}" + (f" with {free} free variable(s)." if consistent else "."))
    return msq(m, stem, opts, rng)


THEORY = [  # (statement, truth, one-line justification) -- theory items, key confirmed by the blind re-solve
    ("If $\\det A = 0$ then $Ax = b$ has no solution for every $b$.", False, "For $b = 0$ there is always the solution $x = 0$."),
    ("The homogeneous system $Ax = 0$ always has at least one solution.", True, "$x = 0$ solves it."),
    ("If $A$ is invertible then $Ax = b$ has exactly one solution for every $b$.", True, "$x = A^{-1}b$ and it is unique."),
    ("Swapping two rows of a square matrix changes the sign of its determinant.", True, "Row swap multiplies det by $-1$."),
    ("Adding 3 times row 1 to row 2 multiplies the determinant by 3.", False, "Row replacement leaves det unchanged."),
    ("The row echelon form of a matrix is unique.", False, "Different elimination steps give different echelon forms (e.g. scale a row)."),
    ("The reduced row echelon form of a matrix is unique.", True, "Standard theorem: RREF is unique."),
    ("A system with 3 equations and 4 unknowns can have a unique solution.", False, "At most 3 pivots, so at least one free variable if consistent."),
    ("If a square system $Ax = b$ has two different solutions, then $\\det A = 0$.", True, "Two solutions give a non-zero null vector, so A is singular."),
    ("Cramer's rule applies to every square system $Ax = b$.", False, "It needs $\\det A \\neq 0$."),
]


def theory_pq(rng, diff="medium"):
    want = rng.choice([(True, False), (False, True), (True, True), (False, False)])
    p = rng.choice([s for s in THEORY if s[1] == want[0]])
    q = rng.choice([s for s in THEORY if s[1] == want[1] and s is not p])
    tp = pq_topics(W, THEORY, p, q)
    stem = f"Let $A$ be an $n \\times n$ real matrix unless stated otherwise.\n\n- P: {p[0]}\n- Q: {q[0]}\n\nWhich option is correct?"
    m = meta(W, tp, "theory of linear systems", "m2w2-theory-pq", diff, conf="inferred", source="independent_solve_match",
             hint="Test each statement against a small example (b = 0, a 2 x 3 system, ...).",
             expl=f"P is {'true' if p[1] else 'false'}: {p[2]} Q is {'true' if q[1] else 'false'}: {q[2]}")
    return mcq_fixed(m, stem, PQ_OPTIONS, truth_label(p[1], q[1]))


def comp_group(rng):
    a, bb = sp.symbols("a b")
    while True:
        p, q = rng.randint(1, 3), rng.randint(-2, 3)
        A = sp.Matrix([[1, 1, 1], [1, 2, p], [2, 3, a]])
        a0 = sp.solve(A.det(), a)
        if len(a0) == 1:
            a0 = a0[0]
            break
    r1, r2 = rng.randint(1, 5), rng.randint(-3, 6)
    rhs = sp.Matrix([r1, r2, bb])
    b0 = sp.solve(sp.Eq(bb, r1 + r2), bb)[0]  # row3 = row1 + row2 when a = a0
    assert A.subs(a, a0).row_join(rhs.subs(bb, b0)).rank() == 2 and A.subs(a, a0).row_join(rhs.subs(bb, b0 + 1)).rank() == 3
    A0 = A.subs(a, a0)
    free = 3 - A0.rank()
    shared = f"Consider the system in $x, y, z$:\n\n{system_tex(A, rhs)}\n\nwhere $a$ and $b$ are real parameters."
    pm = meta(W, "system-solution-types", "parametric system", "m2w2-comp-system", "hard", conf="inferred",
              hint="The determinant of the coefficient matrix decides uniqueness; ranks decide the rest.",
              expl=f"$\\det A = {sp.latex(sp.factor(A.det()))}$.")
    c1 = nat(meta(W, "system-solution-types", "parametric system", "m2w2-comp-system-a", "medium",
                  hint="Unique solution fails exactly when det A = 0.", expl=f"$\\det A = {sp.latex(sp.expand(A.det()))} = 0$ at $a = {fmt(a0)}$."),
             "Find the value of $a$ for which the system does **not** have a unique solution.", a0)
    c2 = nat(meta(W, "system-solution-types", "parametric system", "m2w2-comp-system-b", "hard", trap="choosing b that makes the system inconsistent",
                  hint="At that a, row 3 of the coefficient matrix is row 1 + row 2.", expl=f"At $a = {fmt(a0)}$ row 3 $=$ row 1 $+$ row 2, so consistency needs $b = {r1} + ({r2}) = {fmt(b0)}$."),
             "For that value of $a$, find the value of $b$ for which the system is consistent.", b0)
    c3 = mcq(meta(W, "system-solution-types", "parametric system", "m2w2-comp-system-c", "medium",
                  hint="Free variables = number of unknowns - rank.", expl=f"rank $= {A0.rank()}$ with 3 unknowns, so {free} free variable: infinitely many solutions."),
             "With these values of $a$ and $b$, how many solutions does the system have?",
             "Infinitely many, with one free variable", ["Exactly one", "None", "Infinitely many, with two free variables", "Exactly two"], rng)
    return comprehension(pm, shared, [c1, c2, c3])


def generate(rng: random.Random) -> list[dict]:
    items = [
        det_rowops(rng, False), det_rowops(rng, True), det_rowops(rng, False, "easy"),
        cramer_value(rng, "easy"), cramer_value(rng, "medium"), cramer_which(rng),
        inverse_entry(rng, 2), inverse_entry(rng, 3), inverse_pick(rng), solve_inverse(rng),
        gauss_solve(rng, "medium"), gauss_solve(rng, "medium"),
        pivots(rng),
        echelon_msq(rng, "easy"), echelon_msq(rng, "medium"),
        rref_pick(rng), rref_pick(rng),
        elementary(rng, ("swap",), "easy"), elementary(rng, ("add",), "medium"),
        rowop_which(rng),
        solution_type_k(rng, "infinite"), solution_type_k(rng, "none"),
        consistency_b(rng),
        invertible_msq(rng), invertible_msq(rng),
        ref_statements(rng), ref_statements(rng),
        theory_pq(rng), theory_pq(rng, "hard"),
    ]
    items += comp_group(rng)
    return items
