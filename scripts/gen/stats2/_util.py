"""Shared helpers for stats-2 generators: meta, exact fractions, joint PMF tables, P/Q items."""
from __future__ import annotations

from fractions import Fraction as Fr

from scripts.gen.lib import Meta, mcq_fixed

SUBJECT = "stats-2"
KNOW = "independent_solve_match"
PQ_OPTIONS = ["Only P is true", "Only Q is true", "Both P and Q are true", "Neither P nor Q is true"]


def meta(week, topic, sub_topic, arch, diff, *, conf="inferred", methods=None, trap=None, hint, expl, source="computed") -> Meta:
    return Meta(subject=SUBJECT, week=week, topic_ids=[topic] if isinstance(topic, str) else topic, sub_topic=sub_topic,
                archetype=arch, difficulty=diff, methods=methods or [], syllabus_confidence=conf, trap=trap,
                hint=hint, explanation=expl, answer_source=source)


def ftex(x: Fr) -> str:
    x = Fr(x)
    return str(x.numerator) if x.denominator == 1 else f"\\frac{{{x.numerator}}}{{{x.denominator}}}"


def dec(x: Fr, dp: int = 4) -> float:
    return round(float(x), dp)


def joint_md(xs, ys, P, xname="X", yname="Y") -> str:
    """P[(x, y)] -> Fraction. Rows are x values, columns y values; cells in LaTeX fractions."""
    head = f"| ${xname} \\backslash {yname}$ | " + " | ".join(f"${y}$" for y in ys) + " |\n|" + "---|" * (len(ys) + 1) + "\n"
    return head + "\n".join(f"| ${x}$ | " + " | ".join(f"${ftex(P[(x, y)])}$" for y in ys) + " |" for x in xs)


def truth_label(p: bool, q: bool) -> str:
    return {(True, False): PQ_OPTIONS[0], (False, True): PQ_OPTIONS[1], (True, True): PQ_OPTIONS[2], (False, False): PQ_OPTIONS[3]}[(p, q)]


class Week:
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
        m = meta(self.week, topic, sub, arch, diff, source=KNOW, hint="Judge each statement separately: prove it from the definitions, or find one counterexample.",
                 expl=f"P is {'true' if p[1] else 'false'}: {p[2]} Q is {'true' if q[1] else 'false'}: {q[2]}")
        return mcq_fixed(m, f"- P: {p[0]}\n- Q: {q[0]}\n\nWhich option is correct?", PQ_OPTIONS, truth_label(p[1], q[1]))
