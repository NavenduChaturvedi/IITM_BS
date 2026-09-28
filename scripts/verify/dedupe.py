"""Dedupe within the dataset (DATASET_SPEC step 9).

- exact: normalized stem+options hash
- same template AND same numbers: number-masked text identical and number multiset identical
- near-duplicate: token-set Jaccard >= 0.9 on the full text (catches small rewordings)
Same template with different numbers is a *variant*, not a duplicate; variants are capped by the generator.
"""
from __future__ import annotations

from .common import item_text, masked, numbers, stem_hash, tokens

JACCARD_MAX = 0.90


def _sig(q: dict):
    t = item_text(q)
    return stem_hash(q), masked(t), tuple(numbers(t)), frozenset(tokens(t))


def find_duplicates(new: list[dict], existing: list[dict]) -> dict[str, str]:
    """Return {new_id: reason} for items in `new` that duplicate `existing` or an earlier `new` item."""
    seen = [(q["id"], *_sig(q)) for q in existing]
    out: dict[str, str] = {}
    for q in new:
        h, m, nums, toks = _sig(q)
        for oid, oh, om, onums, otoks in seen:
            if h == oh:
                out[q["id"]] = f"exact duplicate of {oid}"
            elif m == om and nums == onums:
                out[q["id"]] = f"same template and numbers as {oid}"
            elif toks and otoks and len(toks & otoks) / len(toks | otoks) >= JACCARD_MAX and nums == onums:
                out[q["id"]] = f"near-duplicate of {oid}"
            if q["id"] in out:
                break
        if q["id"] not in out:
            seen.append((q["id"], h, m, nums, toks))
    return out
