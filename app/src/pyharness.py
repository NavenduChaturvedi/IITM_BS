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


def _norm(s):
    # same rule as scripts/gen/python/io_build.py: ignore trailing spaces per line and trailing blank lines
    return "\n".join(l.rstrip() for l in s.replace("\r\n", "\n").split("\n")).rstrip("\n")


def run_io(code, tests_json):
    """stdin/stdout problems: run the whole program once per test with that test's input."""
    import io, sys
    tests = json.loads(tests_json)
    try:
        compiled = compile(code, "<your code>", "exec")
    except SyntaxError as e:
        return json.dumps([{"ok": False, "error": f"SyntaxError: {e}"}])
    results = []
    for t in tests:
        out = io.StringIO()
        old_in, old_out = sys.stdin, sys.stdout
        sys.stdin, sys.stdout = io.StringIO(t["stdin"]), out
        err = None
        try:
            exec(compiled, {"__name__": "__main__"})
        except SystemExit:
            pass
        except BaseException as e:
            err = "reading past the end of the input" if isinstance(e, EOFError) else f"{type(e).__name__}: {e}"
        finally:
            sys.stdin, sys.stdout = old_in, old_out
        got = _norm(out.getvalue())
        r = {"ok": err is None and got == t["expected"], "stdin": t["stdin"], "expected": t["expected"], "got": got}
        if err:
            r["error"] = err
        results.append(r)
    return json.dumps(results)
