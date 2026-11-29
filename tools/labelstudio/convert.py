"""Label Studio <-> annotation record converter (S-14, ADR-0025). Pure functions; no LS install needed.

to_tasks(source_record)          -> LS import tasks, machine values as predictions (pre-annotations)
apply_export(source_record, ls)  -> new source record; fields with a submitted human annotation become
                                    label_origin=human_verified with machine_value kept; others unchanged.
Rule: human_verified iff a non-cancelled annotation holds a result for that field (even if value == machine).
Times are never touched (I-4). Keyframes/audio/transcript-level origin stay machine (schema consts).

CLI: python tools/labelstudio/convert.py tasks record.json > tasks.json
     python tools/labelstudio/convert.py apply record.json export.json > record.out.json
"""
from __future__ import annotations

import copy
import json
import sys

SEG, SCENE = "segment", "scene"


def _task_id(video_id: str, kind: str, item_id: int) -> str:
    return f"{video_id}:{kind}:{item_id}"


def _pred(_unused: str, results: list[dict]) -> dict:
    return {"model_version": "machine-annotation-v0.1", "result": results}


def _res(name: str, typ: str, value: dict) -> dict:
    return {"from_name": name, "to_name": "machine_text", "type": typ, "value": value}


def to_tasks(rec: dict) -> list[dict]:
    if rec.get("record_type") != "source":
        raise ValueError("only source records can be labelled")
    vid, tasks = rec["video_id"], []
    for s in rec["transcript"]["segments"]:
        tasks.append({"data": {"task_key": _task_id(vid, SEG, s["id"]), "video_id": vid, "item_kind": SEG,
                               "item_id": s["id"], "start_ms": s["start_ms"], "end_ms": s["end_ms"],
                               "text": s["text"]["value"] or ""},
                      "predictions": [_pred("", [
                          _res("text", "textarea", {"text": [s["text"]["value"] or ""]}),
                          _res("language", "choices", {"choices": [s["language"]["value"]]})])]})
    for s in rec["scenes"]:
        tasks.append({"data": {"task_key": _task_id(vid, SCENE, s["id"]), "video_id": vid, "item_kind": SCENE,
                               "item_id": s["id"], "start_ms": s["start_ms"], "end_ms": s["end_ms"],
                               "text": s["description"]["value"] or ""},
                      "predictions": [_pred("", [
                          _res("role", "choices", {"choices": [s["role"]["value"]]}),
                          _res("description", "textarea", {"text": [s["description"]["value"] or ""]})])]})
    return tasks


def _latest_results(task: dict) -> dict[str, dict]:
    """Field name -> result value from the most recent non-cancelled annotation (empty if none)."""
    anns = [a for a in task.get("annotations", []) if not a.get("was_cancelled") and a.get("result")]
    if not anns:
        return {}
    anns.sort(key=lambda a: (a.get("updated_at") or a.get("created_at") or "", a.get("id") or 0))
    return {r["from_name"]: r["value"] for r in anns[-1]["result"]}


def _set(label: dict, new) -> None:
    """Apply a human value to a label object, preserving the first machine value."""
    if label["label_origin"] == "machine":
        label["machine_value"] = label["value"]
    label["value"] = new
    label["label_origin"] = "human_verified"


def apply_export(rec: dict, export: list[dict]) -> dict:
    out = copy.deepcopy(rec)
    segs = {s["id"]: s for s in out["transcript"]["segments"]}
    scenes = {s["id"]: s for s in out["scenes"]}
    for task in export:
        d = task["data"]
        if d["video_id"] != out["video_id"]:
            raise ValueError(f"task for video {d['video_id']!r} applied to {out['video_id']!r}")
        res = _latest_results(task)
        if not res:
            continue
        if d["item_kind"] == SEG:
            item, fields = segs[d["item_id"]], {"text": "text", "language": "language"}
        elif d["item_kind"] == SCENE:
            item, fields = scenes[d["item_id"]], {"role": "role", "description": "description"}
        else:
            raise ValueError(f"unknown item_kind {d['item_kind']!r}")
        for name, key in fields.items():
            if name not in res:
                continue
            v = res[name]
            new = (v["choices"][0] if "choices" in v else "\n".join(v["text"]))
            if v.get("choices") == [] or v.get("text") == []:
                continue
            _set(item[key], new)
            item["label_origin"] = "human_verified"
    return out


def main(argv: list[str]) -> int:
    if len(argv) < 3 or argv[1] not in ("tasks", "apply"):
        print(__doc__)
        return 2
    rec = json.load(open(argv[2], encoding="utf-8"))
    out = to_tasks(rec) if argv[1] == "tasks" else apply_export(rec, json.load(open(argv[3], encoding="utf-8")))
    json.dump(out, sys.stdout, ensure_ascii=False, indent=2, sort_keys=True)
    print()
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
