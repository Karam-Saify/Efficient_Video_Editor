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
1. **Intake.** Founder hands over 20 tagged clips + hand-corrected labels. Assurance assigns the 10/10 dev/held-out
   split (stratified by tag) and stores the held-out clips + labels outside the repo, on a custody path read via
   `VAC_TESTSET_DIR`. Log: Purpose "intake + split", the file count and the tag counts. Builders receive the dev half only.
2. **Freeze.** Assurance runs `python -m bench.testset.freeze --testset <dir>` and then `--check`. Log the full hash.
   Commit `FROZEN.sha256` only (hash, no text). Re-freezing is a new logged row stating why; never to make a run pass.
3. **Held-out run (baseline and each R-experiment keep/drop).** Only Assurance runs `--split heldout`, at the
   experiment's decision point, which counts as a gate for I-6. Log the git SHA, the experiment name and the testset
   hash printed by `run_all`. Builders tune with `--split dev` on the dev-only test set.
4. **Private Kaggle upload (H-0052).** Before upload: a DATA_RIGHTS row for the clips (owner = Founder, purpose =
   internal benchmark, third-party compute = Kaggle) and Founder consent recorded; no partner footage. Upload as a
   PRIVATE dataset `vac-testset`, not shared with any collaborator. Log the dataset slug, its visibility, the file
   list hash (= FROZEN.sha256 recomputed on the uploaded copy) and who has access. On Kaggle the notebook runs the
   hash check first. Downloaded results go to `bench/results/`; their `private/` part stays git-ignored.
5. **Deletion.** When ADR-0030 closes, or on Founder request, delete the Kaggle dataset and its versions and log it.
