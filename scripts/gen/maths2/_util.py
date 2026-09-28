"""Shared helpers for maths-2 generators."""
from __future__ import annotations

import random

import sympy as sp

from scripts.gen.lib import Meta

SUBJECT = "maths-2"


def meta(week, topic, sub_topic, arch, diff, *, conf="official", methods=None, trap=None, hint, expl, marks=None) -> Meta:
    return Meta(subject=SUBJECT, week=week, topic_ids=[topic] if isinstance(topic, str) else topic, sub_topic=sub_topic,
                archetype=arch, difficulty=diff, methods=methods or [], syllabus_confidence=conf, trap=trap,
                hint=hint, explanation=expl, marks=marks)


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
