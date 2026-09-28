"""MAD I Week 10: Testing of web applications (official title).

Derived sub-topics: unit / integration / system testing | pytest (assertions, fixtures, Flask test client) |
test design (boundary values, equivalence classes, coverage).
Pass/fail counts are computed by running pytest on the code shown; statement coverage by tracing executed lines;
boundary-value sets from the stated range.
"""
from __future__ import annotations

import random
import subprocess
import sys
import tempfile
import textwrap
from pathlib import Path

from scripts.gen.lib import comprehension, mcq, mcq_fixed, msq, nat
from scripts.gen.mad1._util import KNOW, Week, meta

W = 10
wk = Week(W)

FUNCS = [
    ('''def grade(marks):
    if marks >= 90:
        return "S"
    elif marks > 75:
        return "A"
    elif marks >= 40:
        return "B"
    return "U"''', "grade", [("90", '"S"'), ("75", '"A"'), ("76", '"A"'), ("40", '"B"'), ("39", '"U"'), ("100", '"S"'), ("0", '"U"'), ("89", '"A"')]),
    ('''def shipping(total):
    if total > 500:
        return 0
    if total >= 200:
        return 40
    return 80''', "shipping", [("500", "0"), ("501", "0"), ("200", "40"), ("199", "80"), ("0", "80"), ("250", "40"), ("499", "40")]),
    ('''def is_leap(y):
    return y % 4 == 0 and y % 100 != 0''', "is_leap", [("2024", "True"), ("1900", "False"), ("2000", "True"), ("2023", "False"), ("2100", "False")]),
    ('''def discount(qty):
    if qty >= 10:
        return 0.1
    if qty > 5:
        return 0.05
    return 0''', "discount", [("10", "0.1"), ("5", "0.05"), ("6", "0.05"), ("1", "0"), ("9", "0.05")]),
]


def run_pytest(src: str, tests: list[str]) -> tuple[int, int]:
    body = src + "\n\n" + "\n\n".join(tests) + "\n"
    with tempfile.TemporaryDirectory() as d:
        p = Path(d) / "test_unit.py"
        p.write_text(body)
        r = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", str(p)], capture_output=True, text=True, cwd=d)
    import re
    passed = int((re.search(r"(\d+) passed", r.stdout) or [0, 0])[1])
    failed = int((re.search(r"(\d+) failed", r.stdout) or [0, 0])[1])
    return passed, failed


def pytest_fail(rng, diff):
    src, fn, cases = wk.draw(rng, FUNCS)
    chosen = rng.sample(cases, min(len(cases), rng.choice([4, 5])))
    tests = [f"def test_{i + 1}():\n    assert {fn}({a}) == {e}" for i, (a, e) in enumerate(chosen)]
    passed, failed = run_pytest(src, tests)
    g: dict = {}
    exec(src, g)
    fails = [f"test_{i + 1} ({fn}({a}) returns {g[fn](eval(a))!r}, expected {e})" for i, (a, e) in enumerate(chosen) if g[fn](eval(a)) != eval(e)]
    m = meta(W, "pytest-basics", "reading pytest results", "m1w10-pytest-fail", diff,
             trap="years divisible by 400 are leap years; this function misses that" if fn == "is_leap" else "check each boundary carefully: > and >= differ exactly at the boundary",
             hint="Evaluate the function for each test input and compare with the expected value.", expl=f"pytest reports {passed} passed, {failed} failed" + (": " + "; ".join(fails) + "." if fails else "."))
    return nat(m, f"```python\n{src}\n\n" + "\n\n".join(tests) + f"\n```\n\nHow many of these tests **fail** when `pytest` runs this file?", failed)


def bva(rng, diff):
    lo, hi = rng.choice([(18, 60), (1, 100), (10, 50), (0, 255), (5, 20)])
    good = f"${lo - 1}, {lo}, {hi}, {hi + 1}$"
    wrong = [f"${lo}, {(lo + hi) // 2}, {hi}$", f"${lo + 1}, {hi - 1}$", f"${lo - 1}, {hi + 1}$"]
    m = meta(W, "test-coverage", "boundary value analysis", "m1w10-bva", diff, source="computed", trap="test both sides of each boundary",
             hint="Take each boundary and the value just outside it.", expl=f"Valid range [{lo}, {hi}]: test {lo - 1}, {lo}, {hi}, {hi + 1}.")
    return mcq(m, f"A form accepts an integer age from {lo} to {hi} inclusive. Which set of test inputs is the standard boundary-value set (each boundary and its nearest invalid neighbour)?",
               good, wrong, rng)


def partitions(rng, diff):
    cuts = sorted(rng.sample(range(10, 100, 10), rng.choice([2, 3])))
    n = len(cuts) + 1 + 1  # valid classes between cut points, plus the invalid class below 0
    desc = ", ".join(f"marks ≥ {c}" for c in cuts[::-1])
    m = meta(W, "test-coverage", "equivalence classes", "m1w10-partitions", diff, trap="do not forget the invalid class",
             hint="Each output band is one valid class; negative marks form an invalid class.", expl=f"{len(cuts) + 1} valid bands + 1 invalid (negative) = {n}.")
    return nat(m, f"A function maps marks (integers ≥ 0, no upper limit) to grades with thresholds {desc}, and rejects negative marks. "
                  f"How many equivalence classes (valid and invalid) are there?", n)


def coverage_pct(src: str, fn: str, calls: list[str]) -> float:
    g: dict = {}
    code_obj = compile(src, "<cov>", "exec")
    exec(code_obj, g)
    body_lines = {i + 1 for i, ln in enumerate(src.splitlines()) if ln.strip() and not ln.strip().startswith("def ")}
    hit: set = set()

    def tr(frame, event, arg):
        if frame.f_code.co_filename == "<cov>" and event == "line":
            hit.add(frame.f_lineno)
        return tr
    sys.settrace(tr)
    try:
        for c in calls:
            eval(c, g)
    finally:
        sys.settrace(None)
    return round(100 * len(hit & body_lines) / len(body_lines), 2), len(hit & body_lines), len(body_lines)


def coverage_q(rng, diff):
    src, fn, cases = wk.draw(rng, [f for f in FUNCS if f[1] != "is_leap"])
    k = rng.choice([1, 2])
    calls = [f"{fn}({a})" for a, _ in rng.sample(cases, k)]
    pct, h, tot = coverage_pct(src, fn, calls)
    m = meta(W, "test-coverage", "statement coverage", "m1w10-coverage", diff, trap="an `if`/`elif` line counts as executed when its condition is evaluated",
             hint="Count the body lines (excluding the `def` line) executed by at least one call.", expl=f"{h} of {tot} body lines run: {pct}%.")
    return nat(m, f"```python\n{src}\n```\n\nThe tests call only {', '.join(f'`{c}`' for c in calls)}. What percentage of the function's body lines "
                  f"(every non-blank line except the `def` line) is executed? Give the answer to two decimal places.", pct, tolerance=0.01)


LEVELS = [
    ("Testing `grade()` on its own with pytest assertions", "Unit test"),
    ("Using the Flask test client to POST a form and check that a row is saved in the test database", "Integration test"),
    ("A tester clicks through sign-up, login and checkout in a browser on the deployed site", "System test"),
    ("Checking that the `Book` model's `price` property rounds correctly, with no database", "Unit test"),
]


def level_mcq(rng, diff):
    case, ans = wk.draw(rng, LEVELS)
    m = meta(W, "testing-levels", "levels of testing", "m1w10-level", diff, source=KNOW, hint="Unit: one function. Integration: components together. System: the whole app as a user sees it.",
             expl=f"{ans}.")
    return mcq_fixed(m, f"Which level of testing is this?\n\n> {case}", ["Unit test", "Integration test", "System test"], ans)


def client_q(rng, diff):
    app = '''from flask import Flask, jsonify

app = Flask(__name__)

@app.route("/health")
def health():
    return jsonify(ok=True)

@app.route("/admin")
def admin():
    return "forbidden", 403'''
    tests = [("client.get('/health').status_code == 200", True), ("client.get('/health').get_json() == {'ok': True}", True), ("client.get('/admin').status_code == 200", False),
             ("client.post('/health').status_code == 405", True), ("client.get('/missing').status_code == 404", True), ("b'forbidden' in client.get('/admin').data", True)]
    chosen = rng.sample(tests, 4)
    g: dict = {"__name__": "mad1_w10_app"}
    exec(app, g)
    c = g["app"].test_client()
    flags = [bool(eval(t, {"client": c})) for t, _ in chosen]
    if all(flags) or not any(flags):
        return client_q(rng, diff)
    m = meta(W, "pytest-basics", "Flask test client", "m1w10-client", diff, trap="a route without methods= answers POST with 405",
             hint="The test client returns a response with status_code, data and get_json().", expl="True: " + ", ".join(f"`{t}`" for (t, _), f in zip(chosen, flags) if f) + ".")
    return msq(m, f"```python\n{app}\n```\n\nWith `client = app.test_client()`, select all expressions that evaluate to **True**.", [(f"`{t}`", f) for (t, _), f in zip(chosen, flags)], rng)


THEORY = [
    ("A pytest fixture provides set-up (and tear-down) that tests receive as a function argument.", True, "That is what `@pytest.fixture` does."),
    ("100% statement coverage guarantees that the code has no bugs.", False, "Coverage shows what ran, not that results were checked or that all cases were tried."),
    ("pytest collects functions whose names start with `test_` in files named `test_*.py` or `*_test.py`.", True, "Default discovery rules."),
    ("A failing `assert` inside a test makes pytest report that test as failed.", True, "pytest rewrites assertions to report the values."),
    ("Tests should share a single real production database so they see realistic data.", False, "Use an isolated test database so tests are repeatable and safe."),
    ("Regression tests are re-run after changes to catch bugs reintroduced into working code.", True, "That is their purpose."),
    ("The Flask test client sends requests to the app without starting a real server.", True, "It calls the WSGI app directly."),
]


def comp_group(rng):
    src, fn, cases = FUNCS[0]
    chosen = [("75", '"A"'), ("90", '"S"'), ("40", '"B"'), ("39", '"U"')]
    tests = [f"def test_{i + 1}():\n    assert {fn}({a}) == {e}" for i, (a, e) in enumerate(chosen)]
    passed, failed = run_pytest(src, tests)
    calls = [f"{fn}({a})" for a, _ in chosen[:2]]
    pct, h, tot = coverage_pct(src, fn, calls)
    pm = meta(W, "pytest-basics", "testing one function", "m1w10-comp-test", "medium", hint="Trace the function for each input.", expl="Computed by running pytest and tracing.")
    shared = f"```python\n{src}\n\n" + "\n\n".join(tests) + "\n```"
    c1 = nat(meta(W, "pytest-basics", "reading pytest results", "m1w10-comp-test-a", "medium", trap="75 is not > 75", hint="Evaluate grade(75).",
                  expl=f"{failed} test fails: test_1 expects 'A' but grade(75) returns 'B' because 75 > 75 is false."), "How many tests fail?", failed)
    c2 = nat(meta(W, "test-coverage", "statement coverage", "m1w10-comp-test-b", "hard", hint="Trace lines for the first two tests only.",
                  expl=f"{h} of {tot} body lines run: {pct}%."), "If only test_1 and test_2 are run, what percentage of the lines of `grade()` (its non-blank lines except the `def` line) is executed (two decimals)?",
             pct, tolerance=0.01)
    c3 = mcq(meta(W, "test-coverage", "boundary value analysis", "m1w10-comp-test-c", "medium", source=KNOW, hint="Which boundary of the A band is untested?",
                  expl="75/76 is the A boundary; adding 76 (expected 'A') and 89 (expected 'A') tests both edges of the band."),
             "Which extra test best checks the lower edge of the 'A' band?", "`assert grade(76) == \"A\"`",
             ["`assert grade(80) == \"A\"`", "`assert grade(100) == \"S\"`", "`assert grade(20) == \"U\"`"], rng)
    return comprehension(pm, shared, [c1, c2, c3])


def generate(rng: random.Random) -> list[dict]:
    wk.used.clear()
    items = [
        pytest_fail(rng, "medium"), pytest_fail(rng, "hard"), pytest_fail(rng, "easy"), bva(rng, "easy"), partitions(rng, "medium"), coverage_q(rng, "hard"), coverage_q(rng, "medium"),
        level_mcq(rng, "easy"), level_mcq(rng, "medium"), client_q(rng, "medium"),
        wk.theory_pq(rng, "easy", THEORY, "pytest-basics", "testing facts", "m1w10-theory-pq"),
        wk.theory_pq(rng, "medium", THEORY, "test-coverage", "testing facts", "m1w10-theory-pq"),
    ]
    items += comp_group(rng)
    return items
