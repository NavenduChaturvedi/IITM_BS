"""Parse the two third-party Python OPPE banks (data/raw/python/banks) into raw problem records.

PDF text extraction drops indentation, so code lines are rebuilt from each monospace line's x position
(one level = 21.05 pt from the def column). Output: data/interim/python_bank_raw.jsonl (private, never published).
"""
from __future__ import annotations

import json
import re
from pathlib import Path

import pymupdf

RAW = Path("data/raw/python/banks")
OUT = Path("data/interim/python_bank_raw.jsonl")
BANKS = {"OPPE1_top200_unknowniitians.pdf": "oppe1", "OPPE2_top200_unknowniitians.pdf": "oppe2"}
SKIP = re.compile(r"^(Python OPPE —|Unknown IITians|Page \d+ of|unknowniitians\.com|EASY|MEDIUM|HARD)")
QHEAD = re.compile(r"^Q(\d+)\.\s*(\[PYQ\])?\s*(.+)$")
ASCII = str.maketrans({"”": '"', "“": '"', "’": "'", "‘": "'", "‐": "-", "−": "-", "–": "-", "×": "*"})


def lines(pdf: Path):
    with pymupdf.open(pdf) as doc:
        for pno, page in enumerate(doc, 1):
            for b in page.get_text("dict")["blocks"]:
                for l in b.get("lines", []):
                    text = "".join(s["text"] for s in l["spans"])
                    if text.strip():
                        yield pno, l["bbox"][0], l["spans"][0]["font"], text


def parse(pdf: Path, bank: str):
    items, cur, section = [], None, None
    for pno, x, font, text in lines(pdf):
        t = text.strip()
        if SKIP.match(t):
            continue
        if t.startswith("Section ") and ":" in t and "Bold" in font:
            section = t.split(":", 1)[1].strip()
            continue
        m = QHEAD.match(t) if "Bold" in font and "Ita" not in font else None
        if m:
            cur = {"bank": bank, "q": int(m.group(1)), "pyq": bool(m.group(2)), "title": m.group(3).translate(ASCII), "section": section, "page": pno,
                   "difficulty": None, "statement": [], "code": [], "note": [], "state": "stmt"}
            items.append(cur)
            continue
        if cur is None:
            continue
        if "BoldIta" in font and t in ("Easy", "Medium", "Hard"):
            cur["difficulty"] = t.lower()
        elif t == "Answer:":
            cur["state"] = "code"
        elif "Mono" in font:
            if cur["state"] == "code":
                cur["code"].append((x, text.rstrip().translate(ASCII)))
        elif cur["state"] == "code" and "Italic" in font:
            cur["note"].append(t)
        elif cur["state"] == "stmt":
            cur["statement"].append(t)
    for it in items:
        base = min((x for x, _ in it["code"]), default=0)
        it["code"] = "\n".join("    " * round((x - base) / 21.05) + s.strip() for x, s in it["code"])
        it["statement"] = " ".join(it["statement"]).translate(ASCII)
        it["note"] = " ".join(it["note"])
        del it["state"]
    return items


def main():
    out = []
    for f, bank in BANKS.items():
        out += parse(RAW / f, bank)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("w") as fh:
        for it in out:
            fh.write(json.dumps(it, ensure_ascii=False) + "\n")
    print(f"{len(out)} problems -> {OUT}")


if __name__ == "__main__":
    main()
