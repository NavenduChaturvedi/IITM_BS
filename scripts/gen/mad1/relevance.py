"""Exam relevance of MAD I archetypes (used to keep the best 15 per week).

There is no "[seen]" list for MAD I yet: docs/QUESTION_STYLES.md marks the MAD I style line [inferred]
("HTTP/HTML/CSS basics (selectors, box model); Jinja template output; Flask route/method behaviour; REST semantics and
status codes; SQL/ORM mapping; auth and security (XSS, CSRF, hashing); testing; deployment concepts").
3 = pattern named in that line, 2 = core item of the week (default), 1 = warm-up / peripheral.
Suffix names are the archetype id without the "m1wN-" prefix; comprehension children inherit from their group.
"""
EXAM = {
    # W1
    "status", "status-class", "idempotent-methods", "safe-methods", "comp-url",
    # W2
    "selector-count", "specificity", "spec-value", "box-content-box", "box-border-box", "box-space", "comp-css",
    # W3
    "jinja-output", "jinja-loop", "jinja-filter", "jinja-inherit", "jinja-escape", "jinja-nested", "comp-jinja",
    # W4-W6
    "orm-query", "orm-relationship", "session", "sql-orm", "constraints", "comp-orm", "route-match", "route-method", "request-data", "status", "body", "url-for", "methods", "comp-flask", "rest-status", "rest-method", "idempotent", "comp-rest", "seq-count", "seq-status", "repeat", "repeat-codes",
    # W7-W8
    "session", "lru", "eff-time", "js-output", "event-order", "dom-count", "fetch", "comp-js",
    # W10
    "pytest-fail", "coverage", "bva", "client", "comp-test",
    # W9
    "xss", "csrf", "sqli", "hashing", "comp-sec", "brute-count", "brute-time", "defence", "authn-authz",
}
PERIPHERAL = {"count-elements", "url-host", "throughput"}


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
