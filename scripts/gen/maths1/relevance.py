"""Exam relevance of Maths 1 archetypes. 3 = pattern in QUESTION_STYLES [seen: practice papers] and recurring across
NV's practice sheets (data/raw/maths-1/sheets: sets/Venn, lines, line fit, function tests, exp/log, limits, continuity,
derivatives); 2 = default; 1 = warm-up."""
EXAM = {
    "set-count", "venn-3", "relation-props", "function-count",
    "slope-line", "perp-parallel", "line-distance", "intersection", "line-fit",
    "vertex", "quad-extremum", "discriminant", "poly-mult", "end-behaviour", "poly-remainder",
    "inverse", "composite", "domain", "hlt",
    "log-solve", "log-props", "exp-solve",
    "limit-eval", "piecewise-k", "discontinuities",
    "derivative-at", "tangent-line", "critical", "lhopital",
    "area-integral", "definite-integral",
    "bfs-order", "dfs-order", "toposort", "dijkstra", "bellman-ford", "floyd", "mst-weight", "prim-order", "longest-path",
}
PERIPHERAL = {"theory-pq"}


def weight(archetype: str) -> int:
    suffix = archetype.split("-", 1)[1]
    base = suffix[:-2] if suffix[-2:] in ("-a", "-b", "-c") and suffix.startswith("comp-") else suffix
    return 3 if base in EXAM else 1 if base in PERIPHERAL else 2
