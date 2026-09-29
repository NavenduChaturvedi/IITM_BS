"""Every code_python item's reference solution must pass its own tests (run in a fresh interpreter)."""
import json

from scripts.verify.common import QUESTIONS, load_jsonl
from scripts.verify.runners import run_python

HARNESS = """
import json, sys
items = json.loads(sys.stdin.read())
bad = []
for it in items:
    for t in it["tests"]:
        ns = {}
        exec(it["code"], ns)
        args = eval(t["args"])
        out = ns[t["function"]](*args)
        if t["compare"] == "mutated_arg0":
            out = args[0]
        exp = eval(t["expected"])
        if not (out == exp or (isinstance(out, (list, tuple)) and isinstance(exp, (list, tuple)) and list(out) == list(exp))):
            bad.append(it["id"])
print(json.dumps(bad))
"""


def test_reference_solutions_pass_their_tests():
    items = [q for q in load_jsonl(QUESTIONS / "python.jsonl") if q["kind"] == "code_python" and q["answer"].get("mode") != "io"]
    assert items
    assert all(q["answer"]["tests"] for q in items)
    assert all(q["license_status"] == "private_reference_only" for q in items if q["source"]["type"] == "third_party_bank")
    payload = json.dumps([{"id": q["id"], "code": q["answer"]["reference_solution"], "tests": q["answer"]["tests"]} for q in items])
    rc, out, err = run_python(HARNESS, stdin=payload, timeout=60)
    assert rc == 0, err
    assert json.loads(out) == []


def test_io_reference_solutions_print_their_expected_output():
    """I/O half (D44): the bank program, run in a fresh interpreter, prints each stored expected output."""
    from scripts.gen.python.io_build import norm
    items = [q for q in load_jsonl(QUESTIONS / "python.jsonl") if q["answer"].get("mode") == "io"]
    assert items
    assert all(q["license_status"] == "private_reference_only" and q["answer_verified"] == "independent_solve_match" for q in items)
    bad = []
    for q in items:
        for t in q["answer"]["tests"]:
            rc, out, err = run_python(q["answer"]["reference_solution"], stdin=t["stdin"], timeout=10)
            if rc != 0 or norm(out) != t["expected"]:
                bad.append(q["id"])
    assert bad == []
