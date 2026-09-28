"""app/public/data must match a fresh export of data/questions (re-run scripts/export_app_data.py after any dataset change)."""
import filecmp
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from export_app_data import export  # noqa: E402


def test_app_data_in_sync(tmp_path):
    out = tmp_path / "data"
    export(out, include_private=False)
    committed = ROOT / "app" / "public" / "data"
    names = sorted(p.name for p in out.iterdir())
    assert names == sorted(p.name for p in committed.iterdir())
    _, mismatch, errors = filecmp.cmpfiles(out, committed, names, shallow=False)
    assert mismatch == [] and errors == [], f"stale app data: {mismatch or errors}; run python scripts/export_app_data.py"


def test_public_export_has_no_private_items(tmp_path):
    out = tmp_path / "data"
    r = export(out, include_private=False)
    assert not (out / "python.json").exists()
    assert r["items"] > 800
