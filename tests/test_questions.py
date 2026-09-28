import copy
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import sample_review as sr  # noqa: E402
import validate_questions as vq  # noqa: E402

SCHEMA = json.loads(vq.SCHEMA.read_text())


def q(id_, kind="mcq", src="official_exam", **kw):
    base = {
        "id": id_, "subject": "maths-2", "level": "foundation", "kind": kind,
        "stem_md": f"stem {id_}", "source": {"type": src, "official_question_id": None},
        "license_status": "private_reference_only",
        "answer": {"type": "options", "option_ids": ["a"]},
        "options": [{"id": "a", "text_md": "1", "is_correct": True}, {"id": "b", "text_md": "2", "is_correct": False}],
        "answer_source": "official_key", "answer_verified": "official",
        "topic_ids": ["basis"], "status": "tagged",
    }
    if kind == "nat":
        base.pop("options")
        base["answer"] = {"type": "numeric", "value": 3.5}
    base.update(kw)
    return base


def test_valid_items_pass():
    assert vq.check_items([q("1"), q("2", kind="nat")], SCHEMA) == []


def test_mcq_two_correct_fails():
    x = q("1")
    x["options"][1]["is_correct"] = True
    x["answer"]["option_ids"] = ["a", "b"]
    assert any("2 correct" in e for e in vq.check_items([x], SCHEMA))


def test_nat_non_numeric_fails():
    x = q("1", kind="nat", answer={"type": "numeric", "value": "abc"})
    assert any("not numeric" in e for e in vq.check_items([x], SCHEMA))


def test_copyright_guard():
    x = q("1", license_status="publishable")
    assert any("private_reference_only" in e for e in vq.check_items([x], SCHEMA))
    y = q("2", status="published", answer_verified="unverified")
    assert any("unverified" in e for e in vq.check_items([y], SCHEMA))


def test_dedupe_and_orphan_child():
    a = q("1", source={"type": "official_exam", "official_question_id": "640653"})
    b = q("2", source={"type": "official_exam", "official_question_id": "640653"}, stem_md="other")
    c = q("3", stem_md="STEM 1!")  # same normalized stem as a
    d = q("4", stem_md="child", parent_id="nope")
    errs = vq.check_items([a, b, c, d], SCHEMA)
    assert any("duplicate official_question_id" in e for e in errs)
    assert any("duplicate normalized stem" in e for e in errs)
    assert any("parent_id nope not found" in e for e in errs)


def test_sample_is_stratified_and_deterministic():
    items = [q(f"b{i}") for i in range(10)] + [q(f"n{i}", kind="nat", src="third_party_bank") for i in range(10)] \
        + [q(f"a{i}", src="third_party_bank") for i in range(40)]
    s1, s2 = sr.draw(items), sr.draw(copy.deepcopy(items))
    assert [x["id"] for x in s1] == [x["id"] for x in s2]
    assert len(s1) == 30
    assert sum(x["source"]["type"] == "official_exam" for x in s1) >= 8
    assert sum(x["kind"] in ("nat", "msq") for x in s1) >= 8
