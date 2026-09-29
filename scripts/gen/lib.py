"""Builders used by per-unit generator modules (scripts/gen/<course>/wNN.py).

Every generator computes its answer with code (sympy/numpy/...) and passes the computed value in.
The builders only format; they never decide what is correct.
"""
from __future__ import annotations

import datetime as dt
import random
from dataclasses import dataclass, field

import sympy as sp

from scripts.verify.common import make_id

LEVEL = {"maths-1": "foundation", "maths-2": "foundation", "stats-2": "foundation", "dbms": "diploma", "mad-1": "diploma", "pdsa": "diploma", "python": "foundation", "sql": "diploma"}
TODAY = dt.date.today().isoformat()


@dataclass
class Meta:
    subject: str
    week: int
    topic_ids: list[str]
    sub_topic: str
    archetype: str
    difficulty: str  # easy | medium | hard
    methods: list[str] = field(default_factory=list)
    syllabus_confidence: str = "official"
    trap: str | None = None
    hint: str | None = None
    explanation: str | None = None
    marks: float | None = None
    answer_source: str = "computed"  # "independent_solve_match" for theory items whose key is not fully code-proved


def _base(m: Meta, kind: str, stem: str) -> dict:
    assert m.difficulty in ("easy", "medium", "hard")
    assert m.hint and m.explanation, f"{m.archetype}: hint and explanation are required"
    return {
        "id": None, "subject": m.subject, "level": LEVEL.get(m.subject, "foundation"), "kind": kind,
        "parent_id": None, "order_in_parent": None, "stem_md": stem, "options": None,
        "answer": None, "answer_source": m.answer_source, "answer_verified": "unverified",
        "marks": m.marks, "topic_ids": m.topic_ids, "week": m.week, "methods": m.methods,
        "difficulty": m.difficulty, "confidence": None, "tagger_rationale": None,
        "hint_md": m.hint, "explanation_md": m.explanation,
        "source": {"type": "generated", "file": None, "page": None, "publisher": None, "term": None,
                   "official_question_id": None, "parent_seed_id": None},
        "license_status": "publishable",
        "extraction": {"method": "generated", "model": None, "cost_usd_est": None},
        "status": "raw", "created_at": TODAY,
        "syllabus_confidence": m.syllabus_confidence, "sub_topic": m.sub_topic,
        "trap": m.trap, "archetype": m.archetype,
    }


def _finish(q: dict) -> dict:
    key = q["stem_md"] + "|" + "|".join(sorted(o["text_md"] for o in q.get("options") or []))
    q["id"] = make_id(q["subject"], key, q["archetype"])
    if not q["options"]:
        q.pop("options")
    return q


def _ids(n: int) -> list[str]:
    return [chr(ord("a") + i) for i in range(n)]


def pick(correct: str, candidates: list[str], k: int = 3) -> list[str]:
    """First k distinct candidates that differ from the correct text (order = mistake priority)."""
    out = [c for c in dict.fromkeys(candidates) if c != correct][:k]
    if len(out) < k:
        raise ValueError(f"not enough distinct distractors for {correct!r}: {candidates}")
    return out


def mcq(m: Meta, stem: str, correct: str, distractors: list[str], rng: random.Random, keep_order: bool = False) -> dict:
    texts = [correct] + list(dict.fromkeys(d for d in distractors if d != correct))
    if len(texts) < 4:
        raise ValueError(f"{m.archetype}: need 3 distinct distractors, got {texts}")
    texts = texts[:4] if len(texts) < 5 else texts[:5]
    order = list(range(len(texts)))
    if not keep_order:
        rng.shuffle(order)
    opts = [{"id": i, "text_md": texts[k], "is_correct": k == 0} for i, k in zip(_ids(len(texts)), order)]
    q = _base(m, "mcq", stem)
    q["options"] = opts
    q["answer"] = {"type": "options", "option_ids": [o["id"] for o in opts if o["is_correct"]]}
    return _finish(q)


def mcq_fixed(m: Meta, stem: str, options: list[str], correct: str) -> dict:
    """MCQ whose option order is meaningful (e.g. Only P / Only Q / Both / Neither)."""
    assert correct in options and len(set(options)) == len(options)
    opts = [{"id": i, "text_md": t, "is_correct": t == correct} for i, t in zip(_ids(len(options)), options)]
    q = _base(m, "mcq", stem)
    q["options"] = opts
    q["answer"] = {"type": "options", "option_ids": [o["id"] for o in opts if o["is_correct"]]}
    return _finish(q)


def msq(m: Meta, stem: str, options: list[tuple[str, bool]], rng: random.Random, keep_order: bool = False) -> dict:
    texts = [t for t, _ in options]
    if len(set(texts)) != len(texts):
        raise ValueError(f"{m.archetype}: duplicate option texts {texts}")
    if not any(c for _, c in options):
        raise ValueError(f"{m.archetype}: msq with no correct option")
    order = list(range(len(options)))
    if not keep_order:
        rng.shuffle(order)
    opts = [{"id": i, "text_md": options[k][0], "is_correct": bool(options[k][1])} for i, k in zip(_ids(len(options)), order)]
    q = _base(m, "msq", stem)
    q["options"] = opts
    q["answer"] = {"type": "options", "option_ids": [o["id"] for o in opts if o["is_correct"]]}
    return _finish(q)


def nat(m: Meta, stem: str, value, tolerance: float = 0.0, rng=None) -> dict:
    v = float(sp.N(value)) if not isinstance(value, (int, float)) else value
    if isinstance(v, float) and v.is_integer() and tolerance == 0:
        v = int(v)
    q = _base(m, "nat", stem)
    q["answer"] = {"type": "numeric", "value": v, "tolerance": tolerance}
    return _finish(q)


def nat_range(m: Meta, stem: str, lo: float, hi: float) -> dict:
    q = _base(m, "nat", stem)
    q["answer"] = {"type": "range", "min": lo, "max": hi}
    return _finish(q)


def sql_task(m: Meta, stem: str, schema_id: str, reference_query: str, order_matters: bool = False) -> dict:
    """Write-a-query item: graded by comparing result sets on the named sample database (scripts/gen/dbms/schemas.py)."""
    q = _base(m, "sql", stem)
    q["answer"] = {"type": "sql", "reference_query": reference_query, "schema_id": schema_id, "order_matters": order_matters}
    return _finish(q)


def comprehension(m: Meta, stem: str, children: list[dict]) -> list[dict]:
    """Parent + children. Children are built with mcq/msq/nat using their own Meta."""
    p = _base(m, "comprehension_parent", stem)
    p["answer"] = {"type": "none"}
    p["answer_source"] = "none"
    p["answer_verified"] = "not_applicable"
    p = _finish(p)
    for i, c in enumerate(children, 1):
        c["parent_id"] = p["id"]
        c["order_in_parent"] = i
    return [p, *children]


# ---------------------------------------------------------------- LaTeX formatting
def tex(x) -> str:
    """LaTeX for a sympy expression / number, without $."""
    return sp.latex(sp.nsimplify(x) if isinstance(x, float) else x)


def mat(M) -> str:
    M = sp.Matrix(M)
    rows = [" & ".join(tex(M[i, j]) for j in range(M.cols)) for i in range(M.rows)]
    return r"\begin{pmatrix} " + r" \\ ".join(rows) + r" \end{pmatrix}"


def vec(v) -> str:
    return "(" + ", ".join(tex(x) for x in v) + ")"


def num(x, dp: int | None = None) -> str:
    """Plain number text for options/answers."""
    x = sp.nsimplify(x) if isinstance(x, float) else sp.sympify(x)
    if dp is not None:
        return f"{float(x):.{dp}f}"
    return tex(x)
