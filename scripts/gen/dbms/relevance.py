"""Exam relevance of DBMS archetypes (used to keep the best 15 per week).

There is no "[seen]" list for DBMS yet: docs/QUESTION_STYLES.md marks the DBMS style line [inferred].
3 = pattern named in that style line (query output with NULL/join/GROUP BY traps, pick the correct query,
    relational algebra, ER mapping, closure / candidate keys, normal forms, decompositions, schedules,
    B+ tree sizing, hashing, recovery logs)
2 = core item of the week (default)
1 = warm-up / peripheral
Suffix names are the archetype id without the "dwN-" prefix; comprehension children inherit from their group.
"""
EXAM = {
    # W2 / W3 query output and query choice
    "count-null", "avg-null", "where-null", "group-having", "union", "comp-orders", "not-in-null", "join-count",
    "left-join", "equiv-query", "exists", "comp-league", "which-query", "all", "some", "scalar-sub", "scalar-sub-corr",
    # W4 relational algebra / calculus, ER
    "ra-output", "ra-equiv", "division", "er-tables", "er-card", "comp-ra", "ra-msq", "card-bounds", "er-key",
    # W5-W6 functional dependencies and normalisation
    "closure", "cand-keys", "prime-count", "implied-fd", "canon-cover", "highest-nf", "lossless", "dep-pres",
    "bcnf-decomp", "comp-fd", "superkeys", "cand-keys-msq", "extraneous", "redundant",
    "lossless-dp", "chase", "bcnf-count", "lost-count", "preserved", "bcnf-violators", "parts-bcnf", "comp-dec", "not-key",
    # W8-W10 storage, indexing
    "raid", "raid-capacity", "raid-tolerance", "mttf", "access-time", "blocking-factor", "blocks", "search-cost", "comp-file", "bplus-order", "bplus-height", "bplus-keys", "hash-bucket", "index-cost", "comp-idx", "leaf-capacity", "occupancy", "dense-index", "sparse-index", "multilevel", "static-hash", "extendible",
    # W11-W12 transactions and recovery
    "conflict-ser", "prec-edges", "serial-orders", "recoverable", "2pl", "conflict-pairs", "deadlock", "log-redo-undo", "comp-sched", "undo-list", "redo-list", "value-after", "comp-log", "earliest-line",
    "join-cost", "comp-cost", "join-cost-nl", "join-cost-bnl", "join-cost-bnlM", "join-cost-hash", "sort-passes", "sort-runs",
    "join-est", "sel-est", "best-outer",
}
PERIPHERAL = {"level", "degree", "cardinality", "ddl-count", "file-problem", "orm", "backup"}


def weight(archetype: str) -> int:
    suffix = archetype.split("-", 1)[1]
    base = suffix
    for tail in ("-a", "-b", "-c", "-d"):
        if suffix.endswith(tail) and suffix[:-2].startswith("comp-"):
            base = suffix[:-2]
    if base in EXAM:
        return 3
    if base in PERIPHERAL:
        return 1
    return 2
