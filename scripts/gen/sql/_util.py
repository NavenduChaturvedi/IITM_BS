"""SQL practice pack (D49): one module per set; problems live in problems.py."""
from __future__ import annotations

import random

from scripts.gen.dbms.schemas import DESCRIBE
from scripts.gen.lib import Meta, sql_task
from scripts.gen.sql.problems import SETS

SUBJECT = "sql"


def build_set(n: int, rng: random.Random) -> list[dict]:
    title, topic, topic_name, probs = SETS[n]
    out = []
    for i, (sid, task, ref, diff, trap) in enumerate(probs, 1):
        m = Meta(subject=SUBJECT, week=n, topic_ids=[topic], sub_topic=topic_name, archetype=f"sql-s{n}-p{i}", difficulty=diff,
                 syllabus_confidence="inferred", trap=trap,
                 hint="Run a SELECT * on the tables first to see the data (NULLs included), then build the query step by step.",
                 # the app already shows the reference query and the trap next to this; say only how grading works
                 explanation="Graded by comparing your result rows with the reference query's on the sample data"
                             + (" (row order matters)." if "ORDER BY" in ref else " (row order does not matter)."))
        stem = (f"Database **{sid}**: `{DESCRIBE[sid]}`\n\n{task}\n\n"
                "Return exactly the columns asked for, in that order. Column names do not matter.")
        out.append(sql_task(m, stem, sid, ref, order_matters="ORDER BY" in ref))
    return out
