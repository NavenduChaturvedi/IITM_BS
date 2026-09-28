"""Shared helpers for Maths 1 generators: meta, P/Q theory items, case draws without repeats."""
from __future__ import annotations

from scripts.gen.lib import Meta, mcq_fixed

SUBJECT = "maths-1"
KNOW = "independent_solve_match"
PQ_OPTIONS = ["Only P is true", "Only Q is true", "Both P and Q are true", "Neither P nor Q is true"]


def meta(week, topic, sub_topic, arch, diff, *, conf="official", methods=None, trap=None, hint, expl, source="computed") -> Meta:
    return Meta(subject=SUBJECT, week=week, topic_ids=[topic] if isinstance(topic, str) else topic, sub_topic=sub_topic,
                archetype=arch, difficulty=diff, methods=methods or [], syllabus_confidence=conf, trap=trap,
                hint=hint, explanation=expl, answer_source=source)


def truth_label(p: bool, q: bool) -> str:
    return {(True, False): PQ_OPTIONS[0], (False, True): PQ_OPTIONS[1], (True, True): PQ_OPTIONS[2], (False, False): PQ_OPTIONS[3]}[(p, q)]


class Week:
    """Per-week state so two items never reuse the same case or theory statement."""

    def __init__(self, week: int):
        self.week = week
        self.used: list = []

    def draw(self, rng, seq):
        c = rng.choice([x for x in seq if x not in self.used] or list(seq))
        self.used.append(c)
        return c

    def theory_pq(self, rng, diff, theory, topic, sub, arch):
        free = [s for s in theory if s not in self.used]
        combos = [(a, b) for a in (True, False) for b in (True, False)
                  if sum(s[1] == a for s in free) >= 1 and sum(s[1] == b for s in free) >= (2 if a == b else 1)]
        want = rng.choice(combos)
        p = rng.choice([s for s in free if s[1] == want[0]])
        q = rng.choice([s for s in free if s[1] == want[1] and s is not p])
        self.used.extend([p, q])
        m = meta(self.week, topic, sub, arch, diff, source=KNOW, hint="One counterexample makes a statement false.",
                 expl=f"P is {'true' if p[1] else 'false'}: {p[2]} Q is {'true' if q[1] else 'false'}: {q[2]}")
        return mcq_fixed(m, f"- P: {p[0]}\n- Q: {q[0]}\n\nWhich option is correct?", PQ_OPTIONS, truth_label(p[1], q[1]))


def run_py(code: str) -> str:
    """Execute a snippet in a fresh namespace and return what it prints."""
    import contextlib
    import io
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        exec(code, {})
    return buf.getvalue().strip()


def code_md(code: str) -> str:
    return f"```python\n{code}\n```"


def near(val: int, rng, k: int = 3) -> list:
    """Plausible off-by-small distractors for an integer answer."""
    cands = [val + d for d in (-2, -1, 1, 2, 3) if val + d >= 0 and val + d != val]
    rng.shuffle(cands)
    return cands[:k]


def tex(e) -> str:
    """sympy expression -> LaTeX without the dx-style clutter sympy sometimes adds."""
    import sympy as sp
    return sp.latex(e)


def frac(v) -> str:
    """Exact value for an explanation: 3/2 stays 3/2, integers stay integers."""
    import sympy as sp
    v = sp.nsimplify(v)
    return str(v)


def relabel(items: list[dict], week: int, topic_map: dict[str, str] | None = None, sub_prefix: str | None = None) -> list[dict]:
    """Re-home items built by another course's generator (the PDSA graph weeks) as Maths 1 items: subject, level, week,
    archetype prefix 'm1-', optional topic remap; ids are recomputed from the stem and archetype (parent links kept)."""
    from scripts.gen.lib import LEVEL
    from scripts.verify.common import make_id
    ids = {}
    for q in items:
        suffix = q["archetype"].split("-", 1)[1]
        q["subject"], q["level"], q["week"] = SUBJECT, LEVEL[SUBJECT], week
        q["archetype"] = f"m1-{suffix}"
        q["syllabus_confidence"] = "official"
        if topic_map:
            q["topic_ids"] = [topic_map.get(t, t) for t in q["topic_ids"]]
        if sub_prefix:
            q["sub_topic"] = f"{sub_prefix}{q['sub_topic']}"
        key = q["stem_md"] + "|" + "|".join(sorted(o["text_md"] for o in q.get("options") or []))
        new = make_id(q["subject"], key, q["archetype"])
        ids[q["id"]] = new
        q["id"] = new
    for q in items:
        if q.get("parent_id"):
            q["parent_id"] = ids[q["parent_id"]]
    return items
