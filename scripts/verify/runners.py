"""Executable-answer helpers: SQL on sqlite, Python in a subprocess, KaTeX via node."""
from __future__ import annotations

import json
import sqlite3
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def run_sql(schema_sql: str, query: str) -> list[tuple]:
    con = sqlite3.connect(":memory:")
    try:
        con.executescript(schema_sql)
        return con.execute(query).fetchall()
    finally:
        con.close()


def same_result(a: list[tuple], b: list[tuple], order_matters: bool = False) -> bool:
    return a == b if order_matters else sorted(map(repr, a)) == sorted(map(repr, b))


def run_python(code: str, stdin: str = "", timeout: float = 5.0) -> tuple[int, str, str]:
    """Run code in a fresh interpreter (isolated mode). Returns (returncode, stdout, stderr)."""
    try:
        r = subprocess.run([sys.executable, "-I", "-c", code], input=stdin, capture_output=True, text=True, timeout=timeout)
        return r.returncode, r.stdout, r.stderr
    except subprocess.TimeoutExpired:
        return -1, "", "timeout"


def katex_check(items: list[dict]) -> dict[str, dict]:
    """{id: {"blocks": n, "errors": [...]}} using the vendored KaTeX. Raises if node is missing."""
    payload = "".join(json.dumps(q, ensure_ascii=False) + "\n" for q in items)
    r = subprocess.run(["node", str(HERE / "katex_check.js")], input=payload, capture_output=True, text=True, timeout=120)
    if r.returncode != 0:
        raise RuntimeError(r.stderr)
    return {d["id"]: d for d in map(json.loads, r.stdout.splitlines())}
