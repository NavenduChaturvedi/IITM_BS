import copy
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import validate_taxonomy as vt  # noqa: E402

TAX = json.loads(vt.TAX.read_text())
SEED = json.loads(vt.SEED.read_text())
SCHEMA = json.loads(vt.SCHEMA.read_text())


def test_committed_taxonomy_passes():
    assert vt.validate(TAX, SEED, SCHEMA) == []


def _subj(tax, sid):
    return next(s for s in tax["subjects"] if s["id"] == sid)


def test_catches_empty_week():
    t = copy.deepcopy(TAX)
    _subj(t, "maths-2")["weeks"][0]["topics"] = []
    assert any("no topics" in e for e in vt.validate(t, SEED, SCHEMA))


def test_catches_bad_id_and_dropped_seed_id():
    t = copy.deepcopy(TAX)
    _subj(t, "maths-2")["weeks"][0]["topics"][0]["id"] = "Vector_Basics"
    errs = vt.validate(t, SEED, SCHEMA)
    assert any("kebab" in e or "pattern" in e for e in errs)
    assert any("seed topic id dropped: vector-basics-norm" in e for e in errs)


def test_catches_unflagged_derived_node():
    t = copy.deepcopy(TAX)
    _subj(t, "stats-2")["weeks"][0]["topics"][0]["taxonomy_source"] = "official"
    assert any("not flagged derived" in e for e in vt.validate(t, SEED, SCHEMA))


def test_official_nodes_cite_the_official_syllabus():
    """CLAUDE.md rule 9: a node may only be official if it comes from syllabus/official_syllabus.json."""
    for s in TAX["subjects"]:
        for w in s.get("weeks", []):
            nodes = [w] + w.get("topics", [])
            for n in nodes:
                if n.get("taxonomy_source") == "official":
                    assert n.get("derived_from", "").startswith("official: syllabus/official_syllabus.json"), n
