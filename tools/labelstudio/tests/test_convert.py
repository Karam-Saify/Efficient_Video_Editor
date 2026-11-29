import copy
import json
from pathlib import Path

import convert
import jsonschema
import pytest

HERE = Path(__file__).parent
SCHEMA = json.loads((HERE.parents[2] / "schemas" / "annotation.schema.json").read_text(encoding="utf-8"))
REC = json.loads((HERE / "fixtures" / "source.json").read_text(encoding="utf-8"))
EXPORT = json.loads((HERE / "fixtures" / "export.json").read_text(encoding="utf-8"))


def valid(r):
    jsonschema.Draft202012Validator(SCHEMA).validate(r)


def test_fixture_valid():
    valid(REC)


def test_config_is_wellformed_xml_with_all_names():
    import xml.etree.ElementTree as ET
    root = ET.parse(HERE.parent / "config.xml").getroot()
    names = {e.get("name") for e in root.iter() if e.get("name")}
    assert {"machine_text", "text", "language", "role", "description"} <= names


def test_tasks_carry_machine_predictions():
    t = convert.to_tasks(REC)
    assert len(t) == 4
    assert t[0]["data"]["start_ms"] == 0 and t[0]["predictions"][0]["result"][1]["value"]["choices"] == ["ar"]
    assert convert.to_tasks(REC) == t  # deterministic


def test_apply_sets_origin_and_keeps_machine_value():
    out = convert.apply_export(REC, EXPORT)
    valid(out)
    s0 = out["transcript"]["segments"][0]
    assert s0["text"] == {"value": "مرحبا بكم جميعا", "label_origin": "human_verified", "machine_value": "مرحبا بكم"}
    assert s0["language"]["label_origin"] == "human_verified" and s0["language"]["machine_value"] == "ar"
    assert s0["label_origin"] == "human_verified"
    sc0 = out["scenes"][0]
    assert sc0["role"] == {"value": "hook", "label_origin": "human_verified", "machine_value": "other"}
    assert sc0["description"]["label_origin"] == "machine"  # untouched field stays machine


def test_cancelled_and_empty_annotations_stay_machine():
    out = convert.apply_export(REC, EXPORT)
    assert out["transcript"]["segments"][1] == REC["transcript"]["segments"][1]
    assert out["scenes"][1] == REC["scenes"][1]


def test_times_and_input_untouched_and_idempotent():
    before = copy.deepcopy(REC)
    out = convert.apply_export(REC, EXPORT)
    assert REC == before
    assert [s["start_ms"] for s in out["scenes"]] == [s["start_ms"] for s in REC["scenes"]]
    again = convert.apply_export(out, EXPORT)
    assert again == out  # machine_value preserved, not overwritten


def test_wrong_video_rejected():
    bad = copy.deepcopy(EXPORT)
    bad[0]["data"]["video_id"] = "other"
    with pytest.raises(ValueError):
        convert.apply_export(REC, bad)


def test_job_record_rejected():
    with pytest.raises(ValueError):
        convert.to_tasks({"record_type": "job"})
