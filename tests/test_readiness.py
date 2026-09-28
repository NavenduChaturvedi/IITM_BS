"""D4 publish check: flags an unverified or third-party item marked publishable; the real dataset passes."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
from build_index import publish_problems  # noqa: E402

from scripts.verify.common import QUESTIONS, load_jsonl


def _q(**kw):
    q = {"license_status": "publishable", "answer_verified": "computed_match", "kind": "nat", "source": {"type": "generated"}, "status": "verified"}
    q.update(kw)
    return q


def test_publish_problems_flags_bad_items():
    assert publish_problems(_q()) == []
    assert publish_problems(_q(answer_verified="unverified"))
    assert publish_problems(_q(source={"type": "third_party_bank"}))
    assert publish_problems(_q(license_status="private_reference_only", answer_verified="unverified")) == []


def test_dataset_passes_publish_check():
    bad = [(f.stem, q["id"]) for f in QUESTIONS.glob("*.jsonl") for q in load_jsonl(f) if publish_problems(q)]
    assert bad == []
