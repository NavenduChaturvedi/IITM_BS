"""Exam relevance of maths-2 archetypes (used to keep the best 15 per week).

3 = pattern SEEN in IITM exam papers (docs/QUESTION_STYLES.md, Maths 2 "[seen]" list) or its direct twin
2 = core computation of the week (default)
1 = warm-up / peripheral (keep only to fill gaps)
Suffix names are the archetype id without the "m2wN-" prefix; comprehension children inherit from their group.
"""
SEEN = {
    # W1
    "pq", "det-poly", "det-scaled", "comp-param", "solution-check",
    # W2
    "consistency-b", "soltype-infinite", "soltype-none", "theory-pq", "comp-system", "det-rowops",
    # W3
    "subspace-msq", "independent-msq", "dependent-k", "span-param", "comp-dep",
    # W4
    "basis-msq", "rank-param", "dim-solution", "basis-of-span", "comp-span",
    # W5
    "std-matrix", "null-param", "rank-nullity-onto", "from-basis", "comp-rn",
    # W6
    "ker-basis", "im-basis", "inverse-mcq", "mat-basis", "one-one-onto", "comp-ki",
    # W7
    "affine-dim", "equivalent-mcq", "similar-mcq", "similar-msq", "ip-mcq", "comp-ip",
    # W8
    "rotation-sum", "proj-plane", "gs-output", "orthonormal-mcq", "comp-gs",
    # W9
    "limit-sentinel", "continuity-const", "comp-origin", "domain", "limit-msq", "dir-deriv",
    # W10
    "steepest-up", "steepest-down", "tangent-plane-eq", "tangent-line-dir", "critical-set", "comp-crit",
    # W11
    "classify", "classify3", "lagrange", "comp-cubic", "differentiable-mcq", "count-saddle",
}
PERIPHERAL = {
    "vec-combo", "order-which", "order-abc", "augmented", "det2", "vec-norm",
    "rowop-which", "cramer-which", "pivots",
    "matrix-coeff", "poly-coeff",
    "basis-count",
    "matrix-entry", "image-of-vector", "image-dim",
    "geom-ker", "geom-im", "dim-im",
    "ip-value", "affine-map", "angle-type",
    "orth-k", "ortho-scale",
    "level-value", "grad-component", "partial-value",
    "surface-normal", "level-normal",
    "clairaut", "second-xx", "second-xy", "mixed-expr",
}


def weight(archetype: str) -> int:
    suffix = archetype.split("-", 1)[1]
    base = suffix
    for tail in ("-a", "-b", "-c"):
        if suffix.endswith(tail) and suffix[:-2] in SEEN | PERIPHERAL | {"comp-param", "comp-system", "comp-dep", "comp-span", "comp-rn", "comp-ki", "comp-ip", "comp-gs", "comp-origin", "comp-crit", "comp-cubic"}:
            base = suffix[:-2]
    if base in SEEN:
        return 3
    if base in PERIPHERAL:
        return 1
    return 2
