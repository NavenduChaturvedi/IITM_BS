#!/usr/bin/env python3
"""Build a single self-contained review page for CHECKPOINT D (phone friendly, works offline).

  python scripts/build_review.py maths-2 --n 20

Samples N random answerable items (fixed seed) from data/questions/<course>.jsonl, adds the
comprehension parents they need, and writes data/review/checkpoint_<course>_<date>.html with
review.html + vendored KaTeX (fonts as data URIs) + the items all inlined.
"""
from __future__ import annotations

import argparse
import base64
import datetime as dt
import json
import random
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
KX = ROOT / "scripts" / "vendor" / "katex"


def inline_css() -> str:
    css = (KX / "katex.min.css").read_text(encoding="utf-8")

    def font(m: re.Match) -> str:
        name = m.group(1)
        f = KX / "fonts" / name
        if not f.exists():
            return ""
        return f"url(data:font/woff2;base64,{base64.b64encode(f.read_bytes()).decode()}) format(\"woff2\")"

    css = re.sub(r"url\(fonts/([\w\-]+\.woff2)\) format\(\"woff2\"\)", font, css)
    css = re.sub(r",\s*url\(fonts/[\w\-]+\.(?:woff|ttf)\) format\(\"(?:woff|truetype)\"\)", "", css)
    return css


def sample(items: list[dict], n: int, seed: int) -> list[dict]:
    answerable = sorted((q for q in items if q["kind"] != "comprehension_parent"), key=lambda q: q["id"])
    picked = random.Random(seed).sample(answerable, min(n, len(answerable)))
    by_id = {q["id"]: q for q in items}
    parents = {q["parent_id"] for q in picked if q.get("parent_id")}
    return [by_id[p] for p in sorted(parents)] + picked


def artifact_body(html: str) -> str:
    """The Artifact publisher wraps pages in its own doctype/head/body: keep <title>, <style>, <script> and the body content."""
    head = html.split("<head>", 1)[1].split("</head>", 1)[0]
    head = re.sub(r"<meta[^>]*>\s*", "", head)
    head = re.sub(r"<!--.*?-->\s*", "", head, flags=re.S)
    body = html.split("<body>", 1)[1].rsplit("</body>", 1)[0]
    return head.strip() + "\n" + body.strip() + "\n"


def build(course: str, n: int, seed: int, out_dir: Path) -> Path:
    items = [json.loads(l) for l in (ROOT / "data" / "questions" / f"{course}.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
    chosen = sample(items, n, seed)
    html = (ROOT / "scripts" / "review.html").read_text(encoding="utf-8")
    html = html.replace('<link rel="stylesheet" href="vendor/katex/katex.min.css">', f"<style>{inline_css()}</style>")
    html = html.replace('<script defer src="vendor/katex/katex.min.js"></script>',
                        f"<script>{(KX / 'katex.min.js').read_text(encoding='utf-8')}</script>")
    html = html.replace('<script defer src="vendor/katex/contrib/auto-render.min.js"></script>',
                        f"<script>{(KX / 'contrib' / 'auto-render.min.js').read_text(encoding='utf-8')}</script>")
    date = dt.date.today().isoformat()
    payload = json.dumps(chosen, ensure_ascii=False).replace("</", "<\\/")
    html = html.replace('<script id="embedded" type="application/json"></script>',
                        f'<script id="embedded" type="application/json" data-name="{course}-{date}-seed{seed}">{payload}</script>')
    out_dir.mkdir(parents=True, exist_ok=True)
    out = out_dir / f"checkpoint_{course}_{date}.html"
    out.write_text(html, encoding="utf-8")
    (out_dir / f"checkpoint_{course}_{date}.artifact.html").write_text(artifact_body(html), encoding="utf-8")
    (out_dir / f"review_{course}_{date}.jsonl").write_text("".join(json.dumps(q, ensure_ascii=False) + "\n" for q in chosen), encoding="utf-8")
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("course")
    ap.add_argument("--n", type=int, default=20)
    ap.add_argument("--seed", type=int, default=20260928)
    a = ap.parse_args()
    out = build(a.course, a.n, a.seed, ROOT / "data" / "review")
    print(f"wrote {out.relative_to(ROOT)} ({out.stat().st_size // 1024} KB)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
