"""The in-browser Python harness (app/src/pyharness.py) grades every stored reference solution as correct,
and a wrong or broken submission as incorrect."""
import json
from pathlib import Path

from scripts.verify.common import QUESTIONS, load_jsonl

ns: dict = {}
exec((Path(__file__).resolve().parent.parent / "app" / "src" / "pyharness.py").read_text(), ns)
run_tests = ns["run_tests"]
run_io = ns["run_io"]


def test_reference_solutions_pass_in_harness():
    bad = []
    for q in load_jsonl(QUESTIONS / "python.jsonl"):
        run = run_io if q["answer"].get("mode") == "io" else run_tests
        res = json.loads(run(q["answer"]["reference_solution"], json.dumps(q["answer"]["tests"])))
        if not all(r["ok"] for r in res):
            bad.append(q["id"])
    assert bad == []


def test_wrong_and_broken_code_fail():
    tests = json.dumps([{"function": "f", "args": "(2,)", "expected": "4", "compare": "return"}])
    assert json.loads(run_tests("def f(x):\n    return x * 2", tests))[0]["ok"]
    assert not json.loads(run_tests("def f(x):\n    return x + 3", tests))[0]["ok"]
    assert "SyntaxError" in json.loads(run_tests("def f(x) return x", tests))[0]["error"]
    assert "not defined" in json.loads(run_tests("def g(x):\n    return 4", tests))[0]["error"]


def test_io_mode_compares_printed_output():
    tests = json.dumps([{"stdin": "3\n1 2 3\n", "expected": "6"}])
    good = "n = int(input())\nprint(sum(map(int, input().split())))"
    assert json.loads(run_io(good, tests))[0]["ok"]
    assert json.loads(run_io(good.replace("print(", "print('', "), tests))[0]["ok"] is False  # leading space is a real difference
    assert json.loads(run_io("n = int(input())\nprint(sum(map(int, input().split())), end='  \\n\\n')", tests))[0]["ok"]  # trailing whitespace ignored
    assert "end of the input" in json.loads(run_io("input(); input(); input()", tests))[0]["error"]
    assert "SyntaxError" in json.loads(run_io("print(", tests))[0]["error"]
