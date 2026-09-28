"""Dedupe within the dataset (DATASET_SPEC step 9).

- exact: normalized stem+options hash
- same template AND same numbers: number-masked text identical and number multiset identical
- near-duplicate: token-set Jaccard >= 0.9 AND token-sequence similarity (difflib ratio) >= 0.9 on the full text (catches
  small rewordings; the sequence test stops letter-heavy items such as two different FD sets or schedules, which share
  almost all their tokens, from matching on the token set alone)
Same template with different numbers is a *variant*, not a duplicate; variants are capped by the generator.
"""
from __future__ import annotations

import difflib

from .common import item_text, masked, numbers, stem_hash, tokens

JACCARD_MAX = 0.90
SEQ_MIN = 0.90


def _seq(a: tuple, b: tuple) -> float:
    return difflib.SequenceMatcher(None, a, b, autojunk=False).ratio()


def _jac(a, b) -> float:
    return len(a & b) / len(a | b) if a and b else 0.0


def _sig(q: dict):
    t = item_text(q)
    return stem_hash(q), masked(t), tuple(numbers(t)), frozenset(tokens(t)), tuple(tokens(t))


def in_context(items: list[dict]) -> list[dict]:
    """Answerable items, with each comprehension child's shared stem prepended (a child like "Find E[X]." is only
    a duplicate if its context is too). Parents are dropped; ids are kept."""
    parents = {q["id"]: q for q in items if q["kind"] == "comprehension_parent"}
    out = []
    for q in items:
        if q["kind"] == "comprehension_parent":
            continue
        if q.get("parent_id") in parents:
            q = {**q, "stem_md": parents[q["parent_id"]]["stem_md"] + "\n" + q["stem_md"]}
        out.append(q)
    return out


def find_duplicates(new: list[dict], existing: list[dict]) -> dict[str, str]:
    """Return {new_id: reason} for items in `new` that duplicate `existing` or an earlier `new` item.
    Pass items through in_context() first so comprehension children are compared with their shared stem."""
    seen = [(q["id"], q.get("parent_id"), *_sig(q)) for q in existing]
    out: dict[str, str] = {}
    for q in new:
        h, m, nums, toks, bis = _sig(q)
        for oid, opar, oh, om, onums, otoks, obis in seen:
            if opar and opar == q.get("parent_id"):
                continue  # siblings share their context on purpose
            if h == oh:
                out[q["id"]] = f"exact duplicate of {oid}"
            elif m == om and nums == onums:
                out[q["id"]] = f"same template and numbers as {oid}"
            elif _jac(toks, otoks) >= JACCARD_MAX and _seq(bis, obis) >= SEQ_MIN and nums == onums:
                out[q["id"]] = f"near-duplicate of {oid}"
            if q["id"] in out:
                break
        if q["id"] not in out:
            seen.append((q["id"], q.get("parent_id"), h, m, nums, toks, bis))
    return out
