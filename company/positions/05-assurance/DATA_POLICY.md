# Data policy (owner: Assurance)
Created 2026-11-23 to hold ADR-0013; extend only by ADR.

## Sensitive personal data: edit diffs (ADR-0013)
Edit diffs = a user's ops lists, revisions, prompts, chat turns and timeline versions (`cache/<id>/edit/history/` and any future server copy).
1. Treated as sensitive personal data, at the same level as the user's footage.
2. Minimise: store only what undo/redo and the recipe backlog need; strip source paths and platform IDs when exporting.
3. Never used for model training or shared with third parties without explicit, revocable opt-in.
4. Deleted on request with the user's media; retention limit to be set before any external user (M-gate item).
5. Logs of recipe misses (`RECIPE_BACKLOG.md`) contain no user content: only recipe id, failure reason and anonymised param shapes.

## Held-out bench test set: custody procedure (H-0053, ADR-0030 Step 0)
Every step below is one row in `data/heldout/ACCESS_LOG.md` (Date · Gate · Purpose · Commands · By) **before** the step runs.
The repo is PUBLIC: no held-out or dev caption/transcript text, hypothesis text or clip enters git (results JSON keep
ids, counts and metrics; text goes to git-ignored `bench/results/private/`; `bench/testset/LABELS.csv` is git-ignored).
Two test sets, two hashes (H-0055 N1, H-0057). The **dev-only hash** covers the dev-only dir (manifest without
held-out rows, header-only `LABELS_heldout.csv`, dev clips only); it is the only hash committed, as
`bench/testset/FROZEN.sha256`, and the Kaggle notebook expects it by default. The **full custody hash** covers the
custody dir (all 20 clips, both label files); it is never committed as a `FROZEN.sha256` file and is written only in
`ACCESS_LOG.md` (and, as `testset_hash`, in the results JSON of the logged held-out run itself). The code enforces
this: an in-repo test set must be dev-only (`require_dev_only`) and `--split heldout` needs `VAC_HELDOUT_OK=1` plus the
test set from `$VAC_TESTSET_DIR`, resolved outside the repo (`require_split_access`).
1. **Intake.** Founder hands over 20 tagged clips + hand-corrected labels. Assurance assigns the 10/10 dev/held-out
   split (stratified by tag) and renames every clip to `cNN.<ext>` with clip_id `cNN` (no titles, names or caption
   words in any id or filename; `bench/testset/MANIFEST.csv` is committed). Assurance builds two dirs:
   (a) the **custody dir** outside the repo (all clips, full manifest, both label files), read only via
   `VAC_TESTSET_DIR`; (b) the **dev-only dir** `bench/testset/` (dev rows, dev clips, `LABELS_dev.csv`, header-only
   `LABELS_heldout.csv`). Log: Purpose "intake + split", the file count and the tag counts. Builders receive the
   dev-only dir only. Before the commit, check `git status --porcelain bench/testset` lists only `MANIFEST.csv` and
   `FROZEN.sha256`, and read the `clip_id,file` columns by eye.
2. **Freeze (at intake, before any non-dry Kaggle run; Operator decision H-0057).** Assurance runs
   `python -m bench.testset.freeze --testset <dir>` and then `--check` on both dirs. Log both hashes in one row.
   Commit the dev-only `bench/testset/FROZEN.sha256` (hash, no text) and the dev-only `MANIFEST.csv`; the Kaggle
   notebook refuses non-dry runs until that file exists at `REPO_SHA`. The custody `FROZEN.sha256` stays in the custody
   dir. Re-freezing either dir is a new logged row stating why; never to make a run pass.
3. **Held-out run (baseline and each R-experiment keep/drop).** Only Assurance runs `--split heldout`, at the
   experiment's decision point, which counts as a gate for I-6, with `VAC_HELDOUT_OK=1` and
   `VAC_TESTSET_DIR=<custody dir>`. Log the git SHA, the experiment name and the **full custody hash** printed by
   `run_all` (it must equal the intake row). Builders tune with `--split dev` on the dev-only dir, whose hash must equal
   the committed dev-only hash.
4. **Kaggle (H-0052, OQ2 answered in H-0055).** Before any upload: a DATA_RIGHTS row for the clips (owner = Founder,
   purpose = internal benchmark, third-party compute = Kaggle) and Founder consent recorded; no partner footage.
   (a) **Routine dataset = dev-only.** The dataset the notebook attaches for builder runs holds the dev-only dir only:
   no held-out rows, clips or labels. PRIVATE, slug `vac-testset-dev`. Log the slug, visibility, who has access and the
   **dev-only hash** recomputed on the uploaded copy. The notebook's default `EXPECTED_TESTSET_HASH` is that hash.
   (b) **Held-out dataset = separate, Assurance-owned, deleted after each run.** A separate PRIVATE dataset, owned by
   Assurance and shared with no one, attached only for one logged held-out run. Log the slug and the **full custody
   hash** recomputed on the uploaded copy (the notebook needs `EXPECTED_TESTSET_HASH` set by hand to it, or it
   refuses). After the run, delete the dataset and all its versions and log the deletion in the same row set. Reason:
   whoever runs a notebook can read every attached file, Kaggle-side reads cannot be logged, and dataset versions
   persist. Downloaded results go to `bench/results/`; their `private/` part stays git-ignored.
5. **Deletion.** When ADR-0030 closes, or on Founder request, delete the dev-only Kaggle dataset and its versions, and
   any held-out dataset left over, and log it.
