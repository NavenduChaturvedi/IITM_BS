"""Originality check vs every file under data/raw (DATASET_SPEC step 8).

Two tests per generated item:
1. 5-gram overlap: share of the item's word 5-grams found anywhere in the corpus. Reject if > 0.30.
2. Numeric signature: the item has >= 3 numbers, some corpus window contains all of them,
   and that window shares > 0.5 of the item's number-masked 5-grams (same numbers + same structure). Reject.

The corpus index is cached in data/interim/originality_index.pkl, keyed by the corpus file hashes.
If data/raw is empty the check still runs but says so (corpus_files = 0): it proves nothing then.
"""
from __future__ import annotations

import hashlib
import pickle
from collections import Counter, defaultdict
from pathlib import Path

from .common import INTERIM, RAW, item_text, masked, normalize, numbers

OVERLAP_MAX = 0.30
STRUCT_MIN = 0.50
WINDOW, STEP = 150, 75
TEXT_EXT = {".txt", ".md", ".tex", ".csv"}


def _file_text(p: Path) -> str:
    if p.suffix.lower() == ".pdf":
        import pymupdf

        with pymupdf.open(p) as doc:
            return "\n".join(page.get_text() for page in doc)
    if p.suffix.lower() in TEXT_EXT:
        return p.read_text(encoding="utf-8", errors="ignore")
    return ""


def _grams(toks: list[str], n: int = 5) -> set[tuple]:
    return {tuple(toks[i:i + n]) for i in range(len(toks) - n + 1)}


def corpus_files(raw: Path = RAW) -> list[Path]:
    if not raw.exists():
        return []
    return sorted(p for p in raw.rglob("*") if p.is_file() and (p.suffix.lower() == ".pdf" or p.suffix.lower() in TEXT_EXT))


class Corpus:
    def __init__(self, raw: Path = RAW, cache: Path | None = INTERIM / "originality_index.pkl"):
        files = corpus_files(raw)
        key = hashlib.sha1("|".join(f"{p}:{p.stat().st_size}:{p.stat().st_mtime_ns}" for p in files).encode()).hexdigest()
        if cache and cache.exists():
            try:
                data = pickle.loads(cache.read_bytes())
                if data["key"] == key:
                    self.__dict__.update(data["state"])
                    return
            except Exception:
                pass
        self.n_files = len(files)
        self.grams: set[tuple] = set()
        self.windows: list[tuple[str, Counter, set]] = []  # (ref, number counter, masked 5-grams)
        self.num_index: dict[str, list[int]] = defaultdict(list)
        for p in files:
            text = _file_text(p)
            toks = normalize(text).split()
            self.grams |= _grams(toks)
            mtoks = masked(text).split()
            for start in range(0, max(1, len(toks) - WINDOW + STEP), STEP):
                w = toks[start:start + WINDOW]
                nums = Counter(t for t in w if any(c.isdigit() for c in t))
                idx = len(self.windows)
                self.windows.append((f"{p.relative_to(raw).as_posix()}@{start}", nums, _grams(mtoks[start:start + WINDOW])))
                for n in nums:
                    self.num_index[n].append(idx)
        if cache:
            cache.parent.mkdir(parents=True, exist_ok=True)
            cache.write_bytes(pickle.dumps({"key": key, "state": self.__dict__}))

    def check(self, q: dict) -> dict:
        text = item_text(q)
        g = _grams(normalize(text).split())
        overlap = len(g & self.grams) / len(g) if g else 0.0
        nums = Counter(normalize(" ".join(numbers(q.get("stem_md", "")))).split())
        numeric_hit = None
        if sum(nums.values()) >= 3 and self.windows:
            rarest = min(nums, key=lambda n: len(self.num_index.get(n, [])))
            mg = _grams(masked(text).split())
            for idx in self.num_index.get(rarest, []):
                ref, wn, wg = self.windows[idx]
                if all(wn[n] >= c for n, c in nums.items()) and mg and len(mg & wg) / len(mg) > STRUCT_MIN:
                    numeric_hit = ref
                    break
        ok = overlap <= OVERLAP_MAX and numeric_hit is None
        reason = None if ok else (f"5-gram overlap {overlap:.2f}" if overlap > OVERLAP_MAX else f"numbers+structure match {numeric_hit}")
        return {"ok": ok, "overlap5": round(overlap, 3), "numeric_match": numeric_hit, "corpus_files": self.n_files, "reason": reason}
