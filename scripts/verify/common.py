"""Shared helpers for the generation/verification harness."""
from __future__ import annotations

import hashlib
import json
import re
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
QUESTIONS = ROOT / "data" / "questions"
REVIEW = ROOT / "data" / "review"
INTERIM = ROOT / "data" / "interim"
RAW = ROOT / "data" / "raw"
SCHEMA = ROOT / "schema" / "question.schema.json"

NUM_RE = re.compile(r"-?\d+(?:\.\d+)?")
TEX_CMD = re.compile(r"\\[a-zA-Z]+")


def load_jsonl(path: Path) -> list[dict]:
    if not path.exists():
        return []
    return [json.loads(l) for l in path.read_text(encoding="utf-8").splitlines() if l.strip()]


def write_jsonl(path: Path, items: list[dict], append: bool = False) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a" if append else "w", encoding="utf-8") as f:
        for q in items:
            f.write(json.dumps(q, ensure_ascii=False) + "\n")


def item_text(q: dict) -> str:
    """Stem plus option texts: the part a student reads."""
    parts = [q.get("stem_md") or ""]
    parts += [o.get("text_md") or "" for o in q.get("options") or []]
    return "\n".join(parts)


RELATIONS = [(r"\\leq?(?![a-z])|≤|<=", " rel_le "), (r"\\geq?(?![a-z])|≥|>=", " rel_ge "), (r"\\neq?(?![a-z])|≠|!=", " rel_ne "),
             (r"\\lt(?![a-z])|<", " rel_lt "), (r"\\gt(?![a-z])|>", " rel_gt "), (r"==|=", " rel_eq ")]


def normalize(text: str) -> str:
    """NFKC, lowercase, relations to words, drop TeX command names, keep alphanumerics and numbers."""
    t = unicodedata.normalize("NFKC", text).lower()
    for pat, word in RELATIONS:  # keep relations: "max = 3" and "max \le 3" are different questions
        t = re.sub(pat, word, t)
    t = TEX_CMD.sub(" ", t)
    t = re.sub(r"[^a-z0-9.\-]+", " ", t)
    t = re.sub(r"(?<![0-9])[.\-]|[.\-](?![0-9])", " ", t)
    return re.sub(r"\s+", " ", t).strip()


def tokens(text: str) -> list[str]:
    return normalize(text).split()


def numbers(text: str) -> list[str]:
    return sorted(NUM_RE.findall(unicodedata.normalize("NFKC", text)))


def masked(text: str) -> str:
    return NUM_RE.sub("#", normalize(text))


def stem_hash(q: dict) -> str:
    return hashlib.sha1(re.sub(r"[^a-z0-9]", "", normalize(item_text(q))).encode()).hexdigest()[:16]


def make_id(subject: str, stem: str, salt: str = "") -> str:
    return hashlib.sha1(f"{subject}|generated|{salt}|{stem}".encode()).hexdigest()[:16]
