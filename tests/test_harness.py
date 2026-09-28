"""D2 acceptance: the harness generates and verifies 5 sample questions end to end."""
import json
import random

import numpy as np
import pytest

from scripts.gen import unit
from scripts.gen.demo import w01
from scripts.verify import dedupe, originality, runners
from scripts.verify.common import load_jsonl, write_jsonl


@pytest.fixture
def sandbox(tmp_path, monkeypatch):
    monkeypatch.setattr(unit, "UNITS", tmp_path / "units")
    monkeypatch.setattr(unit, "QUESTIONS", tmp_path / "questions")
    monkeypatch.setattr(unit, "REVIEW", tmp_path / "review")
    monkeypatch.setattr(unit, "Corpus", lambda: originality.Corpus(raw=tmp_path / "raw", cache=None))
    return tmp_path


def independent_solve(v: dict):
    """Stand-in for the blind pass in tests: solves from the stem/options with different code paths."""
    import re
    import sympy as sp

    s = v["stem_md"]
    if "det" in s:
        rows = re.search(r"pmatrix\}(.*)\\end", s).group(1).split(r"\\")
        A = np.array([[float(x) for x in r.split("&")] for r in rows])
        d = round(np.linalg.det(A))
        return [o["id"] for o in v["options"] if o["text_md"] == f"${d}$"]
    if "rank" in s:
        rows = re.search(r"pmatrix\}(.*)\\end", s).group(1).split(r"\\")
        return int(sp.Matrix([[int(x) for x in r.split("&")] for r in rows]).rank())
    if "SELECT" in s:
        cut = int(re.search(r">= (\d+)", s).group(1))
        rows = re.findall(r"\| (\d+) \| (\w+) \| (\d+) \|", s)
        return len({d for _, d, m in rows if int(m) >= cut})
    if "python" in s:
        code = s.split("```python\n")[1].split("```")[0]
        return int(runners.run_python(code)[1])
    if "Select all" in s:
        return [o["id"] for o in v["options"] if any(k in o["text_md"] for k in (r"\frac{\sin{\left(x \right)}}{x}", r"\left(x + 1\right)", r"x \sin"))]
    return None


def test_demo_end_to_end(sandbox):
    assert unit.build("demo", 1) == 0
    p = unit.paths("demo", 1)
    blind = load_jsonl(p["blind"])
    assert len(blind) == 5 and all("answer" not in b for b in blind)
    write_jsonl(p["resolve"], [{"id": b["id"], "answer": independent_solve(b)} for b in blind])
    assert unit.finalize("demo", 1) == 0
    out = load_jsonl(sandbox / "questions" / "demo.jsonl")
    assert len(out) == 5
    assert all(q["answer_verified"] == "computed_match" and q["license_status"] == "publishable" for q in out)


def test_blind_disagreement_blocks_unit(sandbox):
    unit.build("demo", 1)
    p = unit.paths("demo", 1)
    blind = load_jsonl(p["blind"])
    write_jsonl(p["resolve"], [{"id": b["id"], "answer": 999} for b in blind])
    assert unit.finalize("demo", 1) == 1
    assert not (sandbox / "questions" / "demo.jsonl").exists()


def test_originality_rejects_copied_text(tmp_path):
    raw = tmp_path / "raw" / "maths-2"
    raw.mkdir(parents=True)
    src = "Let A be a three by three matrix with determinant 7. Find the determinant of 2A transpose times A inverse."
    (raw / "paper.txt").write_text("header text " + src + " footer text")
    c = originality.Corpus(raw=tmp_path / "raw", cache=None)
    copied = {"stem_md": src}
    fresh = {"stem_md": "A square matrix M of order four satisfies M squared equals M; list possible eigenvalues."}
    assert not c.check(copied)["ok"]
    assert c.check(fresh)["ok"] and c.check(fresh)["corpus_files"] == 1


def test_originality_numeric_signature(tmp_path):
    raw = tmp_path / "raw"
    raw.mkdir()
    (raw / "p.txt").write_text("Q5. Solve the system with coefficients 3 7 11 and constant 19 for the unknown vector x.")
    c = originality.Corpus(raw=raw, cache=None)
    reworded = {"stem_md": "Q9. Solve the system with coefficients 3 7 11 and constant 19 for the unknown vector y please."}
    assert not c.check(reworded)["ok"]


def test_dedupe_rules():
    a = {"id": "a", "stem_md": "Find the rank of $A$ where the entries are 1, 2, 3."}
    b = {"id": "b", "stem_md": "Find the rank of $A$ where the entries are 1, 2, 3."}
    c = {"id": "c", "stem_md": "Find the rank of $A$ where the entries are 4, 5, 6."}
    d = dedupe.find_duplicates([b, c], [a])
    assert "b" in d and "c" not in d


def test_sql_and_python_runners():
    assert runners.run_sql("CREATE TABLE t(x INT); INSERT INTO t VALUES(1),(2);", "SELECT SUM(x) FROM t") == [(3,)]
    assert runners.same_result([(1,), (2,)], [(2,), (1,)])
    assert runners.run_python("print(2**10)")[1].strip() == "1024"
    assert runners.run_python("while True: pass", timeout=1)[2] == "timeout"


def test_katex_vendored_parser():
    ok = {"id": "k1", "stem_md": r"$\det\begin{pmatrix}1&2\\3&4\end{pmatrix}$"}
    bad = {"id": "k2", "stem_md": r"$\frac{1}{$"}
    r = runners.katex_check([ok, bad])
    assert r["k1"]["errors"] == [] and r["k1"]["blocks"] == 1
    assert r["k2"]["errors"]


def test_build_review_is_self_contained(tmp_path, monkeypatch):
    import scripts.build_review as br

    qdir = tmp_path / "data" / "questions"
    qdir.mkdir(parents=True)
    unit_items = w01.generate(random.Random(1))
    write_jsonl(qdir / "demo.jsonl", unit_items)
    (tmp_path / "scripts").mkdir()
    (tmp_path / "scripts" / "review.html").write_text((br.ROOT / "scripts" / "review.html").read_text())
    monkeypatch.setattr(br, "ROOT", tmp_path)
    out = br.build("demo", 3, 1, tmp_path / "out")
    html = out.read_text()
    assert 'src="vendor' not in html and 'href="vendor' not in html and "cdn.jsdelivr" not in html
    assert "data:font/woff2;base64," in html
    embedded = html.split('type="application/json"', 1)[1].split(">", 1)[1].split("</script>", 1)[0]
    assert len(json.loads(embedded.replace("<\\/", "</"))) == 3


def test_markup_lint():
    assert unit.markup_lint({"stem_md": "Find $\\operatorname{span}$$\\{v\\}$."})
    assert unit.markup_lint({"stem_md": "Solve\n\n$$x = 1$$\n\nnow"}) is None
    assert unit.markup_lint({"stem_md": "odd $x"})


def test_option_clash():
    mk = lambda a, b: {"options": [{"id": "a", "text_md": a, "is_correct": True}, {"id": "b", "text_md": b, "is_correct": False}]}
    assert unit.option_clash(mk("$3$ and $4$", "$4$ and $3$"))
    assert unit.option_clash(mk("$x + 1$", "$x+1$"))
    assert unit.option_clash(mk("$-3$", "$3$")) is None
    assert unit.option_clash(mk("$\\begin{pmatrix} 1 & 2 \\end{pmatrix}$", "$\\begin{pmatrix} 2 & 1 \\end{pmatrix}$")) is None


def test_identical_items_keep_first(sandbox):
    unit.build("demo", 1)
    p = unit.paths("demo", 1)
    cands = load_jsonl(p["candidates"])
    write_jsonl(p["candidates"], cands + [dict(cands[0])])
    blind = load_jsonl(p["blind"])
    write_jsonl(p["resolve"], [{"id": b["id"], "answer": independent_solve(b)} for b in blind])
    assert unit.finalize("demo", 1) == 1  # 5/6 = 83% trips the 85% gate on a tiny unit
    assert unit.finalize("demo", 1, force=True) == 0
    out = load_jsonl(sandbox / "questions" / "demo.jsonl")
    assert len(out) == 5 and len({q["id"] for q in out}) == 5


def test_select_keeps_n_with_group_and_caps():
    from scripts.gen.select import select
    from scripts.gen.maths2 import w03

    pool = w03.generate(random.Random("maths-2:3"))
    s = select(pool, "maths-2", 15)
    ans = [q for q in s if q["kind"] != "comprehension_parent"]
    assert len(ans) == 15
    parents = [q for q in s if q["kind"] == "comprehension_parent"]
    assert len(parents) == 1 and all(q["parent_id"] == parents[0]["id"] for q in ans if q.get("parent_id"))
    assert sum(q["difficulty"] == "hard" for q in ans) <= 3
    assert select(pool, "maths-2", 15) == s  # deterministic


def test_sql_task_agreement_and_check():
    from scripts.gen.lib import Meta, sql_task

    m = Meta(subject="dbms", week=2, topic_ids=["sql-basic-select"], sub_topic="s", archetype="t-sql", difficulty="easy", hint="h", explanation="e")
    q = sql_task(m, "List cities of outlets opened after 2019.", "cafe", "SELECT city FROM outlet WHERE opened_year > 2019")
    assert unit.sql_check(q) is None
    assert unit.agrees(q, "select city from outlet where opened_year >= 2020")  # different text, same rows
    assert not unit.agrees(q, "SELECT city FROM outlet")
    bad = sql_task(m, "x", "cafe", "SELECT city FROM outlet WHERE opened_year > 3000")
    assert unit.sql_check(bad)


def test_dedupe_letter_heavy_variants_are_not_duplicates():
    from scripts.verify.dedupe import find_duplicates
    mk = lambda i, s: {"id": i, "stem_md": s, "options": [{"id": "a", "text_md": "Only $R_1$"}, {"id": "b", "text_md": "Both"}]}
    a = mk("a", "R(A, B, C, D, E) has F = {BC -> E, A -> B, BE -> AC}. Parts R_1(A, B, C, D), R_2(A, B, C, E). Which parts are in BCNF?")
    b = mk("b", "R(A, B, C, D, E) has F = {A -> BD, DE -> A, E -> AD}. Parts R_1(A, B, C, E), R_2(D, E). Which parts are in BCNF?")
    c = mk("c", "R(A, B, C, D, E) has F = {BC -> E, A -> B, BE -> AC}. Parts R_1(A, B, C, D), R_2(A, B, C, E). Which of the parts are in BCNF?")
    assert "b" not in find_duplicates([b], [a])
    assert "c" in find_duplicates([c], [a])


def test_dedupe_children_compared_in_context():
    from scripts.verify.dedupe import find_duplicates, in_context
    p1 = {"id": "p1", "kind": "comprehension_parent", "stem_md": "X has MGF (1/2 + 1/2 e^t)^3."}
    p2 = {"id": "p2", "kind": "comprehension_parent", "stem_md": "Y has density c x^2 on [0, 3]."}
    c1 = {"id": "c1", "kind": "nat", "parent_id": "p1", "stem_md": "Find E[X]. (Decimal, 4 places.)"}
    c1b = {"id": "c1b", "kind": "nat", "parent_id": "p1", "stem_md": "Find Var(X). (Decimal, 4 places.)"}
    c2 = {"id": "c2", "kind": "nat", "parent_id": "p2", "stem_md": "Find E[X]. (Decimal, 4 places.)"}
    assert find_duplicates(in_context([p1, c1, c1b]), []) == {}  # siblings share context on purpose
    assert "c2" not in find_duplicates(in_context([p2, c2]), in_context([p1, c1]))  # same child text, different context
