# Label Studio config + converter (S-14, ADR-0025/0026)

Config and converter only. `schemas/annotation.schema.json` is unchanged. No Label Studio install is needed to test.

## Files
- `config.xml`: labeling config. One task = one transcript segment or one scene (`data.item_kind`). Controls: `text`, `language` (segments); `role`, `description` (scenes).
- `convert.py`: `to_tasks(record)` makes LS import tasks with machine values as `predictions`. `apply_export(record, ls_export)` returns an updated source record.
- `tests/`: fixtures (`source.json`, `export.json`) and tests, validated against the schema.

## Workflow
1. `python tools/labelstudio/convert.py tasks record.json > tasks.json`
2. In Label Studio: create project, paste `config.xml` (Settings > Labeling Interface > Code), import `tasks.json`, annotate, export as JSON (not JSON-MIN).
3. `python tools/labelstudio/convert.py apply record.json export.json > record.labelled.json`, then validate against the schema.

## label_origin rule
- A field becomes `human_verified` iff a non-cancelled annotation holds a result for it, even when the value equals the machine value (the human checked it).
- The first machine value is stored in `machine_value` and never overwritten (re-applying is idempotent).
- Skipped/cancelled/empty tasks and untouched fields stay `machine`. The item-level `label_origin` becomes `human_verified` once any of its fields is.
- Times (`start_ms`, `end_ms`) are never edited (I-4). Keyframes, audio and transcript-level origin stay `machine` (schema consts).

## Limits
- Source records only; job records come from the partner feedback form, not LS.
- Languages offered: ar, en, fr (edit `config.xml` to add). Tasks show text only, no media (I-3, rights).
- Config tested as well-formed XML only; NOT loaded in a real Label Studio (UNVERIFIED against the live UI).

Run tests: `.venv/bin/python -m pytest -q tools/labelstudio`
