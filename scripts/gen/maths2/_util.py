"""Shared helpers for maths-2 generators."""
from __future__ import annotations

import random

import sympy as sp

from scripts.gen.lib import Meta

SUBJECT = "maths-2"


def meta(week, topic, sub_topic, arch, diff, *, conf="official", methods=None, trap=None, hint, expl, marks=None, source="computed") -> Meta:
    return Meta(subject=SUBJECT, week=week, topic_ids=[topic] if isinstance(topic, str) else topic, sub_topic=sub_topic,
                archetype=arch, difficulty=diff, methods=methods or [], syllabus_confidence=conf, trap=trap,
                hint=hint, explanation=expl, marks=marks, answer_source=source)


def row_op_tex(op) -> str:
    kind = op[0]
    if kind == "swap":
        return f"R_{op[1] + 1} \\leftrightarrow R_{op[2] + 1}"
    if kind == "scale":
        c = op[2]
        return f"R_{op[1] + 1} \\to {'-' if c == -1 else c}R_{op[1] + 1}"
    c = op[3]
    return f"R_{op[1] + 1} \\to R_{op[1] + 1} {'+' if c > 0 else '-'} {'' if abs(c) == 1 else abs(c)}R_{op[2] + 1}"


def apply_op(A: sp.Matrix, op) -> sp.Matrix:
    B = A.copy()
    if op[0] == "swap":
        B.row_swap(op[1], op[2])
    elif op[0] == "scale":
        B[op[1], :] = op[2] * B[op[1], :]
    else:
        B[op[1], :] = B[op[1], :] + op[3] * B[op[2], :]
    return B


def is_ref(M: sp.Matrix) -> bool:
    """Row echelon form: zero rows at bottom, each leading entry strictly right of the one above."""
    last = -1
    seen_zero = False
    for i in range(M.rows):
        nz = [j for j in range(M.cols) if M[i, j] != 0]
        if not nz:
            seen_zero = True
            continue
        if seen_zero or nz[0] <= last:
            return False
        last = nz[0]
    return True


def is_rref(M: sp.Matrix) -> bool:
    if not is_ref(M):
        return False
    for i in range(M.rows):
        nz = [j for j in range(M.cols) if M[i, j] != 0]
        if nz:
            j = nz[0]
            if M[i, j] != 1 or any(M[r, j] != 0 for r in range(M.rows) if r != i):
                return False
    return True


def lin_tex(coeffs, names) -> str:
    """Linear form in the given variable order, e.g. 2x - y + 3z (no sympy reordering)."""
    out = ""
    for c, v in zip(coeffs, names):
        c = sp.sympify(c)
        if c == 0:
            continue
        if not c.is_number:
            t = sp.latex(c)
            t = f"({t})" if c.is_Add else t
            out = f"{t}{v}" if not out else f"{out} + {t}{v}"
            continue
        coef = "" if abs(c) == 1 else fmt(abs(c))
        out = f"{'-' if c < 0 else ''}{coef}{v}" if not out else f"{out} {'-' if c < 0 else '+'} {coef}{v}"
    return out or "0"


def system_tex(A: sp.Matrix, b, names=("x", "y", "z", "w")) -> str:
    eqs = []
    for i in range(A.rows):
        terms = ""
        for j in range(A.cols):
            c = sp.sympify(A[i, j])
            if c == 0:
                continue
            if not c.is_number:  # symbolic coefficient such as k or a
                t = sp.latex(c)
                t = f"({t})" if c.is_Add else t
                terms = f"{terms} + {t}{names[j]}" if terms else f"{t}{names[j]}"
                continue
            coef = "" if abs(c) == 1 else fmt(abs(c))
            if not terms:
                terms = f"{'-' if c < 0 else ''}{coef}{names[j]}"
            else:
                terms += f" {'-' if c < 0 else '+'} {coef}{names[j]}"
        rhs = sp.sympify(b[i])
        eqs.append(f"{terms or '0'} &= {fmt(rhs) if rhs.is_number else sp.latex(rhs)}")
    return "$$\\begin{aligned} " + " \\\\ ".join(eqs) + " \\end{aligned}$$"


def rmat(rng: random.Random, r: int, c: int, lo: int = -4, hi: int = 5, nonzero: bool = False) -> sp.Matrix:
    def v():
        while True:
            x = rng.randint(lo, hi)
            if x or not nonzero:
                return x
    return sp.Matrix(r, c, lambda i, j: v())


def nonsingular(rng: random.Random, n: int, lo: int = -3, hi: int = 4, det_max: int | None = None) -> sp.Matrix:
    while True:
        A = rmat(rng, n, n, lo, hi)
        d = A.det()
        if d != 0 and (det_max is None or abs(d) <= det_max):
            return A


def rvec(rng: random.Random, n: int, lo: int = -5, hi: int = 6, nonzero: bool = True) -> sp.Matrix:
    while True:
        v = sp.Matrix([rng.randint(lo, hi) for _ in range(n)])
        if not nonzero or any(v):
            return v


def fmt(x) -> str:
    """Integer or simplified rational as LaTeX."""
    return sp.latex(sp.nsimplify(x))


def dollars(x) -> str:
    return f"${fmt(x)}$"


def generic(n: int, name: str) -> sp.Matrix:
    return sp.Matrix(n, n, lambda i, j: sp.Symbol(f"{name}{i}{j}"))


def identity_holds(f, n: int = 2, trials: int = 0) -> bool:
    """True iff f(A, B) is the zero matrix / zero for generic symbolic n x n A, B."""
    A, B = generic(n, "a"), generic(n, "b")
    val = f(A, B)
    val = sp.simplify(sp.expand(val)) if not isinstance(val, sp.MatrixBase) else val.applyfunc(lambda e: sp.simplify(sp.expand(e)))
    return (val == sp.zeros(*val.shape)) if isinstance(val, sp.MatrixBase) else val == 0


def truth_label(p: bool, q: bool) -> str:
    return {(True, False): "Only P is true", (False, True): "Only Q is true", (True, True): "Both P and Q are true", (False, False): "Neither P nor Q is true"}[(p, q)]


PQ_OPTIONS = ["Only P is true", "Only Q is true", "Both P and Q are true", "Neither P nor Q is true"]


# Topic of each theory statement, by week and index in that week's THEORY list (P/Q items get both topics).
THEORY_TOPICS = {
    2: ["system-solution-types", "system-solution-types", "inverse-solve", "det-row-operations", "det-row-operations",
        "gaussian-elimination", "gaussian-elimination", "system-solution-types", "system-solution-types", "cramers-rule"],
    3: ["linear-independence", "linear-independence", "linear-independence", "linear-independence", "linear-independence",
        "subspace-test", "subspace-test", "linear-independence", "subspace-test", "subspace-test"],
    4: ["basis", "basis", "basis", "basis", "dimension", "rank-basics", "rank-basics", "rank-basics", "dimension", "basis"],
    5: ["linear-map-definition", "rank-nullity", "rank-nullity", "null-space", "null-space", "transformation-to-matrix",
        "linear-map-definition", "rank-nullity", "linear-map-definition", "null-space"],
    6: ["injective-surjective", "kernel-image", "injective-surjective", "matrix-representation-basis", "kernel-image",
        "injective-surjective", "matrix-representation-basis", "injective-surjective", "kernel-image", "injective-surjective"],
    7: ["equivalent-matrices", "similar-matrices", "similar-matrices", "norm-angle-cauchy-schwarz", "affine-subspaces",
        "inner-product-axioms", "norm-angle-cauchy-schwarz", "similar-matrices", "affine-subspaces", "norm-angle-cauchy-schwarz"],
    8: ["orthogonality", "orthogonality", "orthogonality", "geometric-transformations", "gram-schmidt", "projection",
        "orthonormal-basis", "orthogonality", "orthogonality", "projection"],
    9: ["continuity-two-variables", "limits-two-variables", "directional-derivative", "directional-derivative", "limits-two-variables",
        "continuity-two-variables", "directional-derivative", "partial-derivatives", "limits-two-variables", "domain-range-level-curves"],
    10: ["steepest-ascent-descent", "critical-points", "tangent-plane", "gradient", "steepest-ascent-descent", "steepest-ascent-descent",
         "steepest-ascent-descent", "critical-points", "steepest-ascent-descent", "tangent-plane"],
    11: ["differentiability", "differentiability", "second-derivative-test", "second-derivative-test", "higher-order-partials",
         "hessian", "second-derivative-test", "second-derivative-test", "differentiability", "second-derivative-test"],
}


def pq_topics(week, theory, p, q) -> list[str]:
    tp, tq = THEORY_TOPICS[week][theory.index(p)], THEORY_TOPICS[week][theory.index(q)]
    return [tp] if tp == tq else [tp, tq]
