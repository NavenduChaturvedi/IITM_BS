# Runs a student's function against the stored tests (same rules as tests/test_python_bank.py).
import json


def _same(out, exp):
    return out == exp or (isinstance(out, (list, tuple)) and isinstance(exp, (list, tuple)) and list(out) == list(exp))


def run_tests(code, tests_json):
    tests = json.loads(tests_json)
    ns = {}
    try:
        exec(code, ns)
    except BaseException as e:  # SyntaxError, NameError at import, ...
        return json.dumps([{"ok": False, "error": f"{type(e).__name__}: {e}"}])
    results = []
    for t in tests:
        fn = ns.get(t["function"])
        if not callable(fn):
            results.append({"ok": False, "args": t["args"], "error": f"function {t['function']}() is not defined"})
            continue
        try:
            args = eval(t["args"])
            exp = eval(t["expected"])
            out = fn(*args)
            if t.get("compare") == "mutated_arg0":
                out = args[0]
            results.append({"ok": _same(out, exp), "args": t["args"], "expected": t["expected"], "got": repr(out)})
        except BaseException as e:
            results.append({"ok": False, "args": t["args"], "expected": t["expected"], "error": f"{type(e).__name__}: {e}"})
    return json.dumps(results)
