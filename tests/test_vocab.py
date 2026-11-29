"""Arabic Creative Vocabulary v0 (ADR-0028 item 1): schema, uniqueness, size and op-name checks."""
import json
from pathlib import Path

import jsonschema
import pytest

DIR = Path(__file__).resolve().parent.parent / "data" / "vocabulary"
REAL_OPS = {"trim", "delete_words", "set_caption_style", "add_zoom", "set_duration",
            "auto_edit", "auto_zoom", "apply_recipe", "set_look", "set_caption_position"}


@pytest.fixture(scope="module")
def entries():
    schema = json.loads((DIR / "vocab.schema.json").read_text(encoding="utf-8"))
    data = json.loads((DIR / "arabic_creative_vocab.json").read_text(encoding="utf-8"))
    jsonschema.validate(data, schema)
    return data["entries"]


def test_size_and_unique_ids(entries):
    assert len(entries) >= 50
    ids = [e["id"] for e in entries]
    assert len(ids) == len(set(ids))


def test_lebanese_entries_flagged_for_founder(entries):
    lb = [e for e in entries if "lb" in e["dialect"] and e["founder_review"]]
    assert len(lb) >= 20
    assert all("lb" in e["dialect"] for e in entries if e["founder_review"])


def test_non_future_ops_are_real(entries):
    for e in entries:
        for op in e["candidate_ops"]:
            if not op.get("future"):
                assert op["op"] in REAL_OPS, (e["id"], op["op"])


def test_every_entry_has_arabic_script(entries):
    for e in entries:
        assert e["surface_forms"]["arabic"], e["id"]
