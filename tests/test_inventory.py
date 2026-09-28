import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import inventory as inv  # noqa: E402


def test_norm_title_strips_copy_suffixes():
    assert inv.norm_title("Sem2_Maths2 (1).pdf") == inv.norm_title("Sem2_Maths2.pdf")
    assert inv.norm_title("Sem2_Maths2_(3).pdf") == "sem2 maths2"


def test_tier_b_from_official_labels():
    text = "Question Number : 12 Question Id : 640653 Question Type : MCQ Correct Marks : 3"
    assert inv.guess_tier("maths-2/papers/x.pdf", text, "skeleton", 5, 5)[0] == "B"


def test_tier_b_from_filename():
    assert inv.guess_tier("maths-2/papers/Sem2_Maths2.pdf", "", "none", 3, 3)[0] == "B"


def test_tier_c_and_s_and_a():
    assert inv.guess_tier("maths-2/notes/anything.pdf", "x" * 999, "yes", 1, 0)[0] == "C"
    assert inv.guess_tier("maths-2/papers/M2_Formula_Sheet.pdf", "x" * 999, "yes", 1, 0)[0] == "C"
    assert inv.guess_tier("stats-2/papers/mock.pdf", "", "none", 3, 3)[0] == "S"
    assert inv.guess_tier("stats-2/banks/bank.pdf", "Q1. " * 300, "yes", 1, 0)[0] == "A"


def test_text_layer_thresholds():
    assert inv.text_layer(0, 5000) == "none"
    assert inv.text_layer(3, 100) == "skeleton"
    assert inv.text_layer(3, 1500) == "yes"


def test_answer_heuristic():
    assert inv.answer_heuristic("Answer: 3. Answer: 4. Solution: ...", "A")["verdict"] == "likely"
    assert inv.answer_heuristic("nothing here", "A")["verdict"] == "none_found"
    assert inv.answer_heuristic("", "B")["verdict"].startswith("icons_in_images")


def _fake_tree(tmp_path: Path) -> Path:
    raw = tmp_path / "raw"
    (raw / "maths-2" / "papers").mkdir(parents=True)
    (raw / "maths-2" / "papers" / "a.txt").write_text("hello")
    (raw / "maths-2" / "papers" / "b.txt").write_text("hello")  # exact duplicate
    (raw / "stats-2" / "banks").mkdir(parents=True)
    (raw / "stats-2" / "banks" / "c.txt").write_text("other")
    return raw


def test_build_and_check_roundtrip(tmp_path):
    raw = _fake_tree(tmp_path)
    data = inv.build(raw)
    assert data["file_count"] == 3
    assert data["duplicates"]["exact"] == [["maths-2/papers/a.txt", "maths-2/papers/b.txt"]]
    assert inv.check(data, raw) == []


def test_check_catches_missing_extra_and_double(tmp_path):
    raw = _fake_tree(tmp_path)
    data = inv.build(raw)
    (raw / "stats-2" / "banks" / "new.txt").write_text("new")
    errs = inv.check(data, raw)
    assert any("not in inventory" in e for e in errs)
    data2 = json.loads(json.dumps(data))
    data2["files"].append(dict(data2["files"][0]))
    data2["file_count"] += 1
    assert any("more than once" in e for e in inv.check(data2, raw))


def test_check_catches_stale_hash(tmp_path):
    raw = _fake_tree(tmp_path)
    data = inv.build(raw)
    (raw / "stats-2" / "banks" / "c.txt").write_text("changed")
    assert any("stale" in e for e in inv.check(data, raw))


def test_pdf_probe_on_generated_pdf(tmp_path):
    fitz = pytest.importorskip("pymupdf")
    raw = tmp_path / "raw" / "maths-2" / "banks"
    raw.mkdir(parents=True)
    doc = fitz.open()
    for i in range(2):
        page = doc.new_page()
        for line in range(20):
            page.insert_text((72, 72 + 14 * line), f"Q{i+1}.{line} What is 2+2? Choose one option.")
        page.insert_text((72, 400), "Answer: 4")
    doc.save(raw / "bank.pdf")
    data = inv.build(tmp_path / "raw")
    e = data["files"][0]
    assert e["pages"] == 2 and e["tier"] == "A" and e["text_layer"] == "yes"
    assert inv.check(data, tmp_path / "raw") == []


def test_write_sources_replaces_between_markers(tmp_path):
    raw = _fake_tree(tmp_path)
    data = inv.build(raw)
    src = tmp_path / "SOURCES.md"
    src.write_text(f"# S\n\nintro\n\n{inv.MARK_BEGIN}\nold\n{inv.MARK_END}\n\ntail\n")
    inv.write_sources(data, src)
    t = src.read_text()
    assert "old" not in t and "tail" in t and "intro" in t and "c.txt" in t
