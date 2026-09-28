"""Shared helpers for DBMS generators: meta, FD algorithms, schedule analysis, SQL helpers."""
from __future__ import annotations

import itertools
import random

from scripts.gen.lib import Meta
from scripts.gen.dbms.schemas import DESCRIBE, SCHEMAS
from scripts.verify.runners import run_sql

SUBJECT = "dbms"


def meta(week, topic, sub_topic, arch, diff, *, conf="inferred", methods=None, trap=None, hint, expl, source="computed") -> Meta:
    m = Meta(subject=SUBJECT, week=week, topic_ids=[topic] if isinstance(topic, str) else topic, sub_topic=sub_topic,
             archetype=arch, difficulty=diff, methods=methods or [], syllabus_confidence=conf, trap=trap,
             hint=hint, explanation=expl, answer_source=source)
    return m


PQ_OPTIONS = ["Only P is true", "Only Q is true", "Both P and Q are true", "Neither P nor Q is true"]


def truth_label(p: bool, q: bool) -> str:
    return {(True, False): PQ_OPTIONS[0], (False, True): PQ_OPTIONS[1], (True, True): PQ_OPTIONS[2], (False, False): PQ_OPTIONS[3]}[(p, q)]


# ---------------------------------------------------------------- functional dependencies
FD = tuple  # (frozenset lhs, frozenset rhs)


def fd(lhs: str, rhs: str) -> FD:
    return (frozenset(lhs), frozenset(rhs))


def fd_tex(f: FD) -> str:
    return "".join(sorted(f[0])) + " \\to " + "".join(sorted(f[1]))


def fds_tex(F) -> str:
    return "$\\{" + ",\\ ".join(fd_tex(f) for f in F) + "\\}$"


def closure(attrs, F) -> frozenset:
    c = set(attrs)
    changed = True
    while changed:
        changed = False
        for l, r in F:
            if l <= c and not r <= c:
                c |= r
                changed = True
    return frozenset(c)


def implies(F, f: FD) -> bool:
    return f[1] <= closure(f[0], F)


def candidate_keys(R: str, F) -> list[frozenset]:
    R = frozenset(R)
    keys = []
    for k in range(1, len(R) + 1):
        for combo in itertools.combinations(sorted(R), k):
            s = frozenset(combo)
            if closure(s, F) == R and not any(key <= s for key in keys):
                keys.append(s)
    return keys


def prime_attrs(R, F) -> frozenset:
    return frozenset().union(*candidate_keys(R, F))


def canonical_cover(F) -> list[FD]:
    G = [(l, frozenset([a])) for l, r in F for a in r]  # singleton right sides
    changed = True
    while changed:
        changed = False
        for i, (l, r) in enumerate(G):  # remove extraneous lhs attributes
            for a in sorted(l):
                if len(l) > 1 and r <= closure(l - {a}, G):
                    G[i] = (l - {a}, r)
                    changed = True
                    break
        for i, f in enumerate(G):  # remove redundant dependencies
            rest = G[:i] + G[i + 1:]
            if implies(rest, f):
                G = rest
                changed = True
                break
    out: dict = {}
    for l, r in G:
        out[l] = out.get(l, frozenset()) | r
    return [(l, r) for l, r in out.items()]


def is_bcnf(R, F) -> bool:
    R = frozenset(R)
    return all(f[1] <= f[0] or closure(f[0], F) >= R for f in F)


def is_3nf(R, F) -> bool:
    R = frozenset(R)
    primes = prime_attrs(R, F)
    for l, r in F:
        for a in r - l:
            if not (closure(l, F) >= R or a in primes):
                return False
    return True


def is_2nf(R, F) -> bool:
    """No non-prime attribute depends on a proper subset of a candidate key."""
    R = frozenset(R)
    keys = candidate_keys(R, F)
    primes = prime_attrs(R, F)
    for key in keys:
        for k in range(1, len(key)):
            for sub in itertools.combinations(sorted(key), k):
                if (closure(frozenset(sub), F) - frozenset(sub)) - primes:
                    return False
    return True


def highest_nf(R, F) -> str:
    if is_bcnf(R, F):
        return "BCNF"
    if is_3nf(R, F):
        return "3NF"
    if is_2nf(R, F):
        return "2NF"
    return "1NF"


def project_fds(F, S) -> list[FD]:
    """FDs of F^+ restricted to attribute set S (non-trivial, singleton right sides)."""
    S = frozenset(S)
    out = []
    for k in range(1, len(S)):
        for lhs in itertools.combinations(sorted(S), k):
            l = frozenset(lhs)
            for a in (closure(l, F) & S) - l:
                out.append((l, frozenset(a)))
    return out


def lossless_binary(R1, R2, F) -> bool:
    common = frozenset(R1) & frozenset(R2)
    c = closure(common, F)
    return c >= frozenset(R1) or c >= frozenset(R2)


def dependency_preserving(parts, F) -> bool:
    G = [f for p in parts for f in project_fds(F, p)]
    return all(implies(G, f) for f in F)


# ---------------------------------------------------------------- schedules
def sched_tex(S) -> str:
    """S = [(txn, op, item)] with op in 'R','W','C'."""
    return ",\\ ".join(f"{op}_{t}" + (f"({x})" if x else "") for t, op, x in S)


def conflicts(S):
    out = []
    for i, (t1, o1, x1) in enumerate(S):
        for t2, o2, x2 in S[i + 1:]:
            if t1 != t2 and x1 and x1 == x2 and "W" in (o1, o2):
                out.append((t1, t2))
    return out


def precedence_graph(S):
    return sorted(set(conflicts(S)))


def has_cycle(nodes, edges) -> bool:
    adj = {n: [b for a, b in edges if a == n] for n in nodes}
    state = {n: 0 for n in nodes}

    def dfs(n):
        state[n] = 1
        for m in adj[n]:
            if state[m] == 1 or (state[m] == 0 and dfs(m)):
                return True
        state[n] = 2
        return False
    return any(state[n] == 0 and dfs(n) for n in nodes)


def conflict_serializable(S) -> bool:
    txns = sorted({t for t, _, _ in S})
    return not has_cycle(txns, precedence_graph(S))


def serial_orders(S) -> list[tuple]:
    txns = sorted({t for t, _, _ in S})
    edges = precedence_graph(S)
    return [p for p in itertools.permutations(txns) if all(p.index(a) < p.index(b) for a, b in edges)]


def recoverability(S) -> str:
    """'strict-ish' classes used in the course: cascadeless, recoverable, not recoverable (commits marked op 'C')."""
    commit = {t: i for i, (t, o, _) in enumerate(S) if o == "C"}
    last_writer = {}
    reads_from = []
    for i, (t, o, x) in enumerate(S):
        if o == "W":
            last_writer[x] = (t, i)
        elif o == "R" and x in last_writer and last_writer[x][0] != t:
            reads_from.append((t, last_writer[x][0], i))
    recoverable = all(commit.get(w, 10 ** 9) < commit.get(r, 10 ** 9) or r not in commit for r, w, _ in reads_from)
    cascadeless = all(commit.get(w, 10 ** 9) < i for r, w, i in reads_from)
    if cascadeless:
        return "cascadeless"
    return "recoverable" if recoverable else "not recoverable"


# ---------------------------------------------------------------- SQL
def sql(schema_id: str, query: str):
    return run_sql(SCHEMAS[schema_id], query)


def schema_line(schema_id: str) -> str:
    return f"Schema: `{DESCRIBE[schema_id]}`."


def table_md(schema_id: str, table: str, cols: str = "*") -> str:
    rows = sql(schema_id, f"SELECT {cols} FROM {table}")
    import sqlite3
    con = sqlite3.connect(":memory:")
    con.executescript(SCHEMAS[schema_id])
    cur = con.execute(f"SELECT {cols} FROM {table}")
    names = [d[0] for d in cur.description]
    con.close()
    fmt = lambda v: "NULL" if v is None else str(v)
    head = "| " + " | ".join(names) + " |\n|" + "---|" * len(names) + "\n"
    return f"`{table}`:\n\n" + head + "\n".join("| " + " | ".join(fmt(v) for v in r) + " |" for r in rows)


def pick(rng: random.Random, seq, k):
    return rng.sample(list(seq), k)
