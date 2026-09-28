"""Exam relevance of PDSA archetypes. 3 = pattern in the real papers per the notes' "Exam radar"
(data/raw/pdsa/notes: Quiz 2 Jan/May/Sep 2025, End Term Jan 2025 FN/AN, May 2025 AN); 2 = default; 1 = warm-up."""
EXAM = {
    "growth-order", "bsearch-iters", "insertion-sort", "selection-sort", "nested-loop", "recurrence",
    "probe-orders", "probe-table", "quicksort-pivot", "quicksort-worst", "linked-list-cost",
    "graph-count", "bfs-order", "dfs-order", "toposort", "dijkstra", "bellman-ford", "mst-weight", "prim-order",
    "heap-ops", "heap-index", "tree-count", "bst-depth", "avl-count", "avl-insert", "huffman", "merge-pattern", "rooms", "max-meetings",
    "master", "inversions", "grid-paths", "matrix-chain", "lcs", "kmp-fail", "vc-is", "lp-constraint",
}
PERIPHERAL = {"theory-pq", "gcd-trace"}


def weight(archetype: str) -> int:
    suffix = archetype.split("-", 1)[1]
    base = suffix[:-2] if suffix[-2:] in ("-a", "-b", "-c") and suffix.startswith("comp-") else suffix
    return 3 if base in EXAM else 1 if base in PERIPHERAL else 2
