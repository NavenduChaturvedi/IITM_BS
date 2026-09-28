"""Maths 2, Week 1: Vectors and matrices; systems of linear equations; determinants (parts 1, 2).

Sub-topics (syllabus_confidence):
  vector operations and norm (official: vectors) | matrix products and orders (official: matrices)
  matrix algebra identities (inferred) | systems in matrix form (official) | 2x2 / 3x3 determinants (official)
  determinant properties (inferred: det(kA), det(AB), det(A^T)) | structured determinants (inferred)
  determinants of polynomials in A (inferred) | symmetric matrices (inferred)
Every answer below is computed with sympy on the generated numbers.
"""
from __future__ import annotations

import random

import sympy as sp

from scripts.gen.lib import comprehension, mat, mcq, mcq_fixed, msq, nat, pick
from scripts.gen.maths2._util import PQ_OPTIONS, dollars, fmt, identity_holds, meta, nonsingular, rmat, rvec, truth_label

W = 1


def vec_tex(v) -> str:
    return "(" + ", ".join(fmt(x) for x in v) + ")"


# ---------------------------------------------------------------- vectors
def vec_combo(rng, diff):
    u, v = rvec(rng, 3), rvec(rng, 3)
    a, b = rng.choice([2, 3, -2, 4]), rng.choice([-1, 2, -3, 5])
    w = a * u + b * v
    k = rng.randrange(3)
    ask = rng.choice(["sum", "comp"])
    if ask == "sum":
        stem = f"Let $u = {vec_tex(u)}$ and $v = {vec_tex(v)}$ be vectors in $\\mathbb{{R}}^3$. Find the sum of the components of ${a}u {'+' if b > 0 else '-'} {abs(b)}v$."
        ans = sum(w)
    else:
        stem = f"For $u = {vec_tex(u)}$ and $v = {vec_tex(v)}$, what is component number {k + 1} of the vector ${a}u {'+' if b > 0 else '-'} {abs(b)}v$?"
        ans = w[k]
    m = meta(W, "vector-basics-norm", "vector addition and scalar multiplication", "m2w1-vec-combo", diff,
             hint="Scale each vector component-wise first, then add.",
             expl=f"${a}u {'+' if b > 0 else '-'} {abs(b)}v = {vec_tex(w)}$, computed component by component. " + (f"Sum of components $= {fmt(sum(w))}$." if ask == "sum" else f"Component {k + 1} is ${fmt(w[k])}$."))
    return nat(m, stem, ans)


def vec_norm(rng, diff, dim):
    u, v = rvec(rng, dim, -4, 5), rvec(rng, dim, -4, 5)
    a, b = rng.choice([1, 2, 3]), rng.choice([1, 2, -1])
    w = a * u - b * v
    val = sp.sqrt(sum(x ** 2 for x in w))
    if val.is_integer:  # force a genuinely decimal answer
        return vec_norm(rng, diff, dim)
    stem = (f"Let $u = {vec_tex(u)}$ and $v = {vec_tex(v)}$. Find the length (Euclidean norm) of "
            f"${'' if a == 1 else a}u {'-' if b > 0 else '+'} {'' if abs(b) == 1 else abs(b)}v$, correct to two decimal places.")
    m = meta(W, "vector-basics-norm", "length of a vector", "m2w1-vec-norm", diff,
             hint="Form the vector first; the norm is the square root of the sum of squares of all components.",
             expl=f"The vector is ${vec_tex(w)}$, so its norm is $\\sqrt{{{sum(x ** 2 for x in w)}}} \\approx {float(val):.2f}$.")
    return nat(m, stem, float(val), tolerance=0.01)


# ---------------------------------------------------------------- matrices
def prod_entry(rng):
    A, B = rmat(rng, 2, 3, -3, 4), rmat(rng, 3, 2, -3, 4)
    i, j = rng.randrange(2), rng.randrange(2)
    C = A * B
    stem = f"Let $A = {mat(A)}$ and $B = {mat(B)}$. Find the entry in row {i + 1}, column {j + 1} of $AB$."
    m = meta(W, "matrix-multiplication", "matrix product entries", "m2w1-prod-entry", "easy",
             hint="Entry (i, j) of AB is row i of A dotted with column j of B.",
             expl=f"Row {i + 1} of $A$ dotted with column {j + 1} of $B$: " + " + ".join(f"({fmt(A[i, k])})({fmt(B[k, j])})" for k in range(3)) + f" $= {fmt(C[i, j])}$.")
    return nat(m, stem, C[i, j])


def trace_ba(rng):
    A, B = rmat(rng, 2, 3, -3, 4), rmat(rng, 3, 2, -3, 4)
    t = (B * A).trace()
    stem = f"Let $A = {mat(A)}$ ($2 \\times 3$) and $B = {mat(B)}$ ($3 \\times 2$). Find the sum of the diagonal entries of $BA$."
    m = meta(W, "matrix-multiplication", "matrix product entries", "m2w1-trace-ba", "medium", trap="BA is 3x3 even though AB is 2x2",
             hint="Check the order of BA first; it is defined here.",
             expl=f"$BA$ is $3 \\times 3$ with diagonal ${', '.join(fmt((B * A)[k, k]) for k in range(3))}$, so the sum is ${fmt(t)}$ (it also equals $\\operatorname{{tr}}(AB)$).")
    return nat(m, stem, t)


def order_question(rng, variant):
    while True:
        m_, n_, p_, q_ = rng.sample(range(2, 7), 4)
        dims = {"A": (m_, n_), "B": (n_, p_), "C": (p_, q_)}
        prods = {"AB": ("A", "B"), "BA": ("B", "A"), "AC": ("A", "C"), "CB": ("C", "B"), "BC": ("B", "C"), "CA": ("C", "A")}
        defined = [k for k, (x, y) in prods.items() if dims[x][1] == dims[y][0]]
        if variant == "which" and len(defined) >= 1:
            good = rng.choice(defined)
            bad = [k for k in prods if k not in defined]
            if len(bad) >= 3:
                break
        if variant == "order":
            break
    desc = f"$A$ is ${m_} \\times {n_}$, $B$ is ${n_} \\times {p_}$ and $C$ is ${p_} \\times {q_}$"
    if variant == "which":
        stem = f"Suppose {desc}. Which of the following products is defined?"
        m = meta(W, "matrix-multiplication", "order of a matrix product", "m2w1-order-which", "easy",
                 hint="XY is defined only when the number of columns of X equals the number of rows of Y.",
                 expl=f"Only ${good}$ matches inner dimensions ({dims[prods[good][0]][1]} columns against {dims[prods[good][1]][0]} rows).")
        return mcq(m, stem, f"${good}$", [f"${b}$" for b in rng.sample(bad, 3)], rng)
    r, c = m_, q_
    stem = f"Suppose {desc}. What is the order of $ABC$?"
    m = meta(W, "matrix-multiplication", "order of a matrix product", "m2w1-order-abc", "easy",
             hint="Chain the orders: inner dimensions cancel, outer ones remain.",
             expl=f"$({m_} \\times {n_})({n_} \\times {p_})({p_} \\times {q_})$ gives ${r} \\times {c}$.")
    return mcq(m, stem, f"${r} \\times {c}$", pick(f"${r} \\times {c}$", [f"${c} \\times {r}$", f"${m_} \\times {p_}$", f"${n_} \\times {q_}$", f"${n_} \\times {p_}$"]), rng)


def commute_msq(rng):
    while True:
        A, B = rmat(rng, 2, 2, -3, 4), rmat(rng, 2, 2, -3, 4)
        if A * B != B * A and A.det() != 0 and B.det() != 0:
            break
    I = sp.eye(2)
    facts = [
        ("$AB = BA$", A * B == B * A),
        ("$(A+B)^2 = A^2 + 2AB + B^2$", (A + B) ** 2 == A ** 2 + 2 * A * B + B ** 2),
        ("$(AB)^T = B^T A^T$", (A * B).T == B.T * A.T),
        ("$(AB)^T = A^T B^T$", (A * B).T == A.T * B.T),
        ("$(A+B)(A-B) = A^2 - B^2$", (A + B) * (A - B) == A ** 2 - B ** 2),
        ("$\\det(AB) = \\det(BA)$", (A * B).det() == (B * A).det()),
        ("$(A + I)^2 = A^2 + 2A + I$", (A + I) ** 2 == A ** 2 + 2 * A + I),
    ]
    chosen = rng.sample(facts, 4)
    if not any(c for _, c in chosen):
        return commute_msq(rng)
    trapped = any("(A+B)^2" in t or "(A+B)(A-B)" in t for t, _ in chosen)
    stem = f"Let $A = {mat(A)}$ and $B = {mat(B)}$. Select all statements that are true for these matrices."
    m = meta(W, "matrix-multiplication", "matrix algebra identities", "m2w1-commute-msq", "medium", conf="inferred",
             trap="expanding (A+B)^2 as if AB = BA" if trapped else None,
             hint="Compute AB and BA once; most statements hinge on whether they are equal.",
             expl=f"Here $AB = {mat(A * B)}$ and $BA = {mat(B * A)}$ differ, so identities that need $AB = BA$ fail; transpose-reversal and $\\det(AB)=\\det(BA)$ always hold.")
    return msq(m, stem, chosen, rng)


# ---------------------------------------------------------------- systems
def solution_check(rng):
    A = nonsingular(rng, 3, -2, 3)
    x0 = rvec(rng, 3, -3, 4)
    b = A * x0
    cands = []
    for k in range(3):
        for d in (1, -1):
            y = x0.copy()
            y[k] += d
            cands.append(y)
    cands += [-x0, sp.Matrix([x0[1], x0[0], x0[2]]), sp.Matrix([x0[0], x0[2], x0[1]])]
    rng.shuffle(cands)
    wrong = [c for c in cands if A * c != b and c != x0]
    xs = ["x", "y", "z"]
    eqs = []
    for i in range(3):
        terms = ""
        for j in range(3):
            c = A[i, j]
            if c == 0:
                continue
            coef = "" if abs(c) == 1 else str(abs(c))
            if not terms:
                terms = f"{'-' if c < 0 else ''}{coef}{xs[j]}"
            else:
                terms += f" {'-' if c < 0 else '+'} {coef}{xs[j]}"
        eqs.append(f"{terms.strip()} &= {fmt(b[i])}")
    stem = "Which of the following is a solution of the system\n\n$$\\begin{aligned} " + " \\\\ ".join(eqs) + " \\end{aligned}$$\n\nwritten as $(x, y, z)$?"
    m = meta(W, "linear-systems", "checking a solution of a linear system", "m2w1-solution-check", "medium",
             trap="a candidate that satisfies some but not all equations",
             hint="Substitute into every equation, not just the first one.",
             expl=f"$(x, y, z) = {vec_tex(x0)}$ satisfies all three equations (check $A\\mathbf{{x}} = \\mathbf{{b}}$); each other option fails at least one equation.")
    return mcq(m, stem, f"${vec_tex(x0)}$", [f"${vec_tex(c)}$" for c in wrong[:6]], rng)


def augmented(rng):
    items = rng.choice([(("pen", "pens"), ("notebook", "notebooks"), ("eraser", "erasers")),
                        (("apple", "apples"), ("banana", "bananas"), ("mango", "mangoes")),
                        (("ticket for show A", "tickets for show A"), ("ticket for show B", "tickets for show B"), ("ticket for show C", "tickets for show C"))])
    nm = lambda j, q: f"{q} {items[j][0] if q == 1 else items[j][1]}"
    price = rvec(rng, 3, 5, 30)
    Q = rmat(rng, 3, 3, 1, 5)
    while Q.det() == 0:
        Q = rmat(rng, 3, 3, 1, 5)
    tot = Q * price
    lines = "\n".join(f"- Order {i + 1}: {nm(0, Q[i, 0])}, {nm(1, Q[i, 1])}, {nm(2, Q[i, 2])}, total {tot[i]} rupees." for i in range(3))
    stem = (f"Unit prices $x, y, z$ (in rupees) of {items[0][1]}, {items[1][1]} and {items[2][1]} are unknown. Three orders cost:\n\n{lines}\n\n"
            "Which augmented matrix $[A \\mid b]$ represents this system with unknowns ordered $(x, y, z)$?")
    aug = lambda M, v: mat(M.row_join(v))
    correct = f"${aug(Q, tot)}$"
    d = [f"${aug(Q.T, tot)}$", f"${aug(Q[:, [1, 0, 2]], tot)}$", f"${aug(Q, sp.Matrix([tot[2], tot[1], tot[0]]))}$", f"${aug(Q[:, [0, 2, 1]], tot)}$"]
    m = meta(W, "linear-systems", "writing a system in matrix form", "m2w1-augmented", "easy",
             hint="Each order is one equation, so each order becomes one row.",
             expl="Row $i$ holds the quantities in order $i$ (columns in the order $x, y, z$) followed by that order's total.")
    return mcq(m, stem, correct, pick(correct, d), rng)


# ---------------------------------------------------------------- determinants
def det2(rng):
    A = rmat(rng, 2, 2, -7, 9, nonzero=True)
    stem = f"Find $\\det {mat(A)}$."
    m = meta(W, "determinant-cofactor", "2x2 determinant", "m2w1-det2", "easy",
             hint="ad minus bc.", expl=f"${fmt(A[0, 0])}\\cdot{fmt(A[1, 1])} - ({fmt(A[0, 1])})({fmt(A[1, 0])}) = {fmt(A.det())}$.")
    return nat(m, stem, A.det())


def det2_param(rng):
    k = sp.Symbol("k")
    while True:
        r1, r2 = rng.randint(1, 7), -rng.randint(1, 6)
        prod = -r1 * r2
        divs = [d for d in range(1, prod + 1) if prod % d == 0]
        a = rng.choice(divs)
        b = prod // a
        s = r1 + r2
        A = sp.Matrix([[k, a], [b, k - s]])
        roots = sp.solve(A.det(), k)
        if sorted(roots) == sorted([r1, r2]) and a != b:
            break
    stem = f"The matrix $A = {mat(A)}$ is singular for exactly two real values of $k$. Enter the positive one."
    m = meta(W, "determinant-cofactor", "singular 2x2 matrix with a parameter", "m2w1-det2-param", "medium",
             hint="Singular means det A = 0; solve the quadratic in k.",
             expl=f"$\\det A = {sp.latex(sp.expand(A.det()))} = 0$ gives $k = {r1}$ or $k = {r2}$; the positive value is ${r1}$.")
    return nat(m, stem, r1)


def det3(rng):
    while True:
        A = rmat(rng, 3, 3, -3, 4)
        d = A.det()
        if d != 0 and A[0, 1] != 0:
            break
    wrong_sign = A[0, 0] * A.minor(0, 0) + A[0, 1] * A.minor(0, 1) + A[0, 2] * A.minor(0, 2)
    diag = A[0, 0] * A[1, 1] * A[2, 2]
    stem = f"Compute $\\det A$ for $A = {mat(A)}$."
    m = meta(W, "determinant-cofactor", "3x3 determinant by cofactor expansion", "m2w1-det3", "medium", methods=["cofactor-expansion"],
             hint="Signs alternate + - + along the first row.",
             expl=f"Expanding along row 1: ${fmt(A[0, 0])}({fmt(A.minor(0, 0))}) - ({fmt(A[0, 1])})({fmt(A.minor(0, 1))}) + ({fmt(A[0, 2])})({fmt(A.minor(0, 2))}) = {fmt(d)}$.")
    return mcq(m, stem, dollars(d), pick(dollars(d), [dollars(wrong_sign), dollars(-d), dollars(diag), dollars(d + 2), dollars(d - 3)]), rng)


def det_scaled(rng, fmt_kind):
    n = rng.choice([3, 4])
    d = rng.choice([-3, -2, 2, 3, 4, 5])
    A = None
    while A is None:
        B = rmat(rng, n, n, -2, 3)
        if B.det() == d:
            A = B
    k = rng.choice([2, 3, -2])
    expr_kind = rng.choice(["kAT", "kAinv", "AkAT"])
    if expr_kind == "kAT":
        val, tex_, name = (k * A.T).det(), f"{k}A^T", "k^n det A"
    elif expr_kind == "kAinv":
        val, tex_, name = (k * A.inv()).det(), f"{k}A^{{-1}}", "k^n / (det A)"
    else:
        val, tex_, name = (A * (k * A.T)).det(), f"A\\,({k}A^T)", "k^n (det A)^2"
    formula = {"kAT": f"({k})^{n} \\cdot ({d})", "kAinv": f"\\frac{{({k})^{n}}}{{{d}}}", "AkAT": f"({k})^{n} \\cdot ({d})^2"}[expr_kind]
    stem = f"$A$ is a ${n} \\times {n}$ matrix with $\\det A = {d}$. Find $\\det({tex_})$."
    m = meta(W, "determinant-properties", "det(kA), det(A^T), det(A^{-1})", "m2w1-det-scaled", "hard" if expr_kind != "kAT" else "medium",
             conf="inferred", methods=[], trap="using k instead of k^n",
             hint="Scaling an n x n matrix by k scales its determinant by k to the power n.",
             expl=f"$\\det({tex_}) = {formula} = {fmt(val)}$ (checked on a concrete matrix with determinant ${d}$).")
    if fmt_kind == "nat":
        return nat(m, stem, val)
    naive = k * d if expr_kind == "kAT" else (sp.Rational(k, d) if expr_kind == "kAinv" else k * d ** 2)
    return mcq(m, stem, dollars(val), pick(dollars(val), [dollars(naive), dollars(-val), dollars(val * k), dollars(k ** (n - 1) * d)]), rng)


def det_structure(rng, variant):
    if variant == "triangular":
        n = 4
        A = sp.zeros(n)
        for i in range(n):
            A[i, i] = rng.choice([-3, -2, -1, 1, 2, 3])
            for j in range(i + 1, n):
                A[i, j] = rng.randint(-5, 6)
        d = A.det()
        stem = f"Find $\\det {mat(A)}$."
        m = meta(W, "determinant-properties", "determinant of a triangular matrix", "m2w1-det-triangular", "easy", conf="inferred",
                 hint="What is special about a matrix with zeros below the diagonal?",
                 expl=f"The matrix is upper triangular, so the determinant is the product of the diagonal entries: ${fmt(d)}$.")
        tr = sum(A[i, i] for i in range(n))
        return mcq(m, stem, dollars(d), pick(dollars(d), [dollars(tr), "$0$", dollars(-d), dollars(d * 2)]), rng)
    r1 = rvec(rng, 3, -4, 5)
    k = rng.choice([2, -2, 3, -1])
    r3 = rvec(rng, 3, -4, 5)
    rows = [r1.T, r3.T, (k * r1).T]
    rng.shuffle(rows)
    A = sp.Matrix.vstack(*rows)
    d = A.det()
    assert d == 0
    stem = f"Find $\\det {mat(A)}$."
    m = meta(W, "determinant-properties", "determinant with dependent rows", "m2w1-det-dependent", "easy", conf="inferred",
             methods=["row-proportionality-rank"], trap="a row that is a multiple of another",
             hint="Look at the rows before expanding anything.",
             expl=f"One row is ${k}$ times another, so the rows are dependent and the determinant is $0$.")
    diag = A[0, 0] * A[1, 1] * A[2, 2]
    return mcq(m, stem, "$0$", pick("$0$", [dollars(diag), dollars(A[0, 0] * A.minor(0, 0)), "$1$", dollars(k)]), rng)


def det_poly(rng):
    x = sp.Symbol("x")
    A = rmat(rng, 2, 2, -3, 4, nonzero=True)
    c, e = rng.choice([1, 2, 3, -2]), rng.choice([0, 1, 2, -1])
    P = A ** 2 - c * A + e * sp.eye(2)
    val = P.det()
    etex = "" if e == 0 else (f" {'+' if e > 0 else '-'} {'' if abs(e) == 1 else abs(e)}I")
    stem = f"Let $A = {mat(A)}$. Find $\\det(A^2 {'-' if c > 0 else '+'} {abs(c) if abs(c) != 1 else ''}A{etex})$."
    m = meta(W, "determinant-properties", "determinant of a polynomial in A", "m2w1-det-poly", "hard", conf="inferred",
             hint="Build the matrix first (or factor it), then take one determinant.",
             expl=f"$A^2 {'-' if c > 0 else '+'} {abs(c) if abs(c) != 1 else ''}A{etex} = {mat(P)}$, whose determinant is ${fmt(val)}$.")
    return nat(m, stem, val)


STATEMENTS = [  # (text, predicate on generic A, B, n)
    ("$\\det(A + B) = \\det A + \\det B$", lambda A, B: (A + B).det() - A.det() - B.det()),
    ("$\\det(AB) = \\det A \\, \\det B$", lambda A, B: (A * B).det() - A.det() * B.det()),
    ("$\\det(A^T) = \\det A$", lambda A, B: A.T.det() - A.det()),
    ("$\\det(2A) = 2\\det A$", lambda A, B: (2 * A).det() - 2 * A.det()),
    ("$\\det(-A) = \\det A$", lambda A, B: (-A).det() - A.det()),
    ("$(AB)^T = A^T B^T$", lambda A, B: (A * B).T - A.T * B.T),
    ("$AB = BA$", lambda A, B: A * B - B * A),
    ("$\\det(AB) = \\det(BA)$", lambda A, B: (A * B).det() - (B * A).det()),
    ("$\\operatorname{tr}(AB) = \\operatorname{tr}(BA)$", lambda A, B: (A * B).trace() - (B * A).trace()),
    ("$(A + B)^T = A^T + B^T$", lambda A, B: (A + B).T - A.T - B.T),
]


def pq_statements(rng, n):
    want = rng.choice([(True, False), (False, True), (True, True), (False, False)])
    truth = {t: identity_holds(f, n) for t, f in STATEMENTS}
    tp = rng.choice([t for t in truth if truth[t] == want[0]])
    tq = rng.choice([t for t in truth if truth[t] == want[1] and t != tp])
    p, q = truth[tp], truth[tq]
    stem = f"Let $A$ and $B$ be arbitrary ${n} \\times {n}$ real matrices.\n\n- P: {tp}\n- Q: {tq}\n\nWhich option is correct?"
    m = meta(W, "determinant-properties", "matrix and determinant identities", "m2w1-pq", "hard" if n == 3 else "medium", conf="inferred",
             trap="det(A+B) / det(2A) look linear but are not" if any(x in tp + tq for x in ("\\det(A + B)", "\\det(2A)")) else None,
             hint="A statement 'for all matrices' is false if a single counterexample exists; watch the size n.",
             expl=f"P is {'true' if p else 'false'} and Q is {'true' if q else 'false'} for all ${n}\\times{n}$ matrices (verified symbolically on generic matrices).")
    return mcq_fixed(m, stem, PQ_OPTIONS, truth_label(p, q))


def identities_msq(rng):
    n = rng.choice([2, 3])
    chosen = rng.sample(STATEMENTS, 4)
    opts = [(t, identity_holds(f, n)) for t, f in chosen]
    if not any(c for _, c in opts):
        return identities_msq(rng)
    stem = f"Select all statements that hold for **every** pair of ${n} \\times {n}$ real matrices $A$ and $B$."
    m = meta(W, "determinant-properties", "matrix and determinant identities", "m2w1-identities-msq", "hard", conf="inferred",
             trap="det(-A) and det(kA) depend on n" if any("-A" in t or "2A" in t for t, _ in opts) else None,
             hint="Test a suspicious identity on a small counterexample; remember det(kA) = k^n det A.",
             expl="True ones: " + (", ".join(t for t, c in opts if c) or "none") + f". Each was checked symbolically on generic ${n}\\times{n}$ matrices.")
    return msq(m, stem, opts, rng)


def symmetric_msq(rng):
    while True:
        A = rmat(rng, 3, 3, -3, 4)
        if A != A.T and (A ** 2) != (A ** 2).T:
            break
    facts = [
        ("$A + A^T$ is symmetric", (A + A.T) == (A + A.T).T),
        ("$A - A^T$ is symmetric", (A - A.T) == (A - A.T).T),
        ("$AA^T$ is symmetric", (A * A.T) == (A * A.T).T),
        ("$A^2$ is symmetric", (A ** 2) == (A ** 2).T),
        ("$A^T A = A A^T$", A.T * A == A * A.T),
        ("$A - A^T$ has zero diagonal", all((A - A.T)[i, i] == 0 for i in range(3))),
    ]
    opts = rng.sample(facts, 4)
    if not any(c for _, c in opts):
        return symmetric_msq(rng)
    stem = f"Let $A = {mat(A)}$. Select all true statements."
    m = meta(W, "matrix-multiplication", "transpose and symmetric matrices", "m2w1-symmetric-msq", "medium", conf="inferred",
             hint="A matrix S is symmetric when S^T = S; use (XY)^T = Y^T X^T.",
             expl="Checked on this $A$: " + "; ".join(f"{t}: {'true' if c else 'false'}" for t, c in opts) + ".")
    return msq(m, stem, opts, rng)


def comp_group(rng):
    t = sp.Symbol("t")
    while True:
        a, b, c = rng.randint(1, 3), rng.randint(-3, 3), rng.randint(-2, 3)
        A = sp.Matrix([[1, t, a], [b, 2, t], [c, 1, 1]])
        dt = sp.expand(A.det())
        poly = sp.Poly(dt, t)
        roots = sp.solve(dt, t)
        if poly.degree() == 2 and all(r.is_real for r in roots) and len(roots) == 2:
            break
    t0 = rng.choice([v for v in range(-2, 4) if dt.subs(t, v) != 0])
    d0 = dt.subs(t, t0)
    total = sum(roots)
    shared = f"Let $A(t) = {mat(A)}$, where $t$ is a real number."
    pm = meta(W, "determinant-cofactor", "determinant with a parameter", "m2w1-comp-param", "hard",
              hint="Expand det A(t) once as a polynomial in t; every sub-question uses it.",
              expl=f"$\\det A(t) = {sp.latex(dt)}$.")
    c1 = nat(meta(W, "determinant-cofactor", "determinant with a parameter", "m2w1-comp-param-a", "easy",
                  hint="Substitute t first, then expand.", expl=f"$\\det A({t0}) = {fmt(d0)}$."),
             f"Find $\\det A({t0})$.", d0)
    c2 = nat(meta(W, "determinant-cofactor", "determinant with a parameter", "m2w1-comp-param-b", "hard",
                  hint="Singular means det A(t) = 0: a quadratic in t.",
                  expl=f"$\\det A(t) = {sp.latex(dt)} = 0$ has roots whose sum is ${fmt(total)}$ (Vieta), correct to two decimals ${float(total):.2f}$."),
             "Find the sum of all real values of $t$ for which $A(t)$ is singular (correct to two decimal places if needed).", float(total), tolerance=0.01)
    k = 2
    val = (k * A.subs(t, t0).T).det()
    c3 = mcq(meta(W, "determinant-properties", "det(kA^T)", "m2w1-comp-param-c", "medium", conf="inferred", trap="using k instead of k^3",
                  hint="How does multiplying every entry of a 3 x 3 matrix by 2 change its determinant?", expl=f"$\\det(2A({t0})^T) = 2^3 \\cdot {fmt(d0)} = {fmt(val)}$."),
             f"Find $\\det\\big(2\\,A({t0})^T\\big)$.", dollars(val), pick(dollars(val), [dollars(2 * d0), dollars(-val), dollars(4 * d0), dollars(d0)]), rng)
    return comprehension(pm, shared, [c1, c2, c3])


def generate(rng: random.Random) -> list[dict]:
    items = [
        vec_combo(rng, "easy"), vec_combo(rng, "easy"),
        vec_norm(rng, "easy", 2), vec_norm(rng, "medium", 3),
        prod_entry(rng), trace_ba(rng),
        order_question(rng, "which"), order_question(rng, "order"),
        commute_msq(rng), commute_msq(rng),
        solution_check(rng), solution_check(rng),
        augmented(rng),
        det2(rng), det2_param(rng),
        det3(rng), det3(rng),
        det_scaled(rng, "nat"), det_scaled(rng, "mcq"),
        det_structure(rng, "triangular"), det_structure(rng, "dependent"),
        det_poly(rng), det_poly(rng),
        pq_statements(rng, 2), pq_statements(rng, 3),
        identities_msq(rng), identities_msq(rng),
        symmetric_msq(rng), symmetric_msq(rng),
    ]
    items += comp_group(rng)
    return items
