# Handover LS: submission zip

Branch `ls-submission` (from `main` at `d8b03a2`) · date 2026-12-29.

## What it is

- `tools/build_submission_zip.py`: builds `data/export/materials_group_03.zip` (git-ignored,
  never committed). Run from the repo root with the `.venv` active:
  `python -m tools.build_submission_zip` (option `--data-dir data/export/data-v2` for a
  newer release).
- `docs/submission-readme.md`: guide for the lecturer (what is where, how to open and run,
  data sources with mandatory citations). The script also copies it to the top of the zip
  as `README_SUBMISSION.md`.

Content of the zip (one top folder `materials_group_03/`): `README_SUBMISSION.md`, all
notebooks with outputs (`notebooks/`) plus HTML copies (`notebooks_html/`, converted from
the saved outputs, not re-run), `src/`, `tests/`, `docs/`, `results/`, `README.md`,
`requirements.txt`, `docker-compose.yml`, `.env.example`, `data/data-v1/` (6 Parquet files
+ `manifest.csv`), optionally `data/raw_samples/` from `data/export/raw_samples/`.

Never in the zip: `.env`, `*.sqlite`/`*.sqlite3`/`*.db`, `.git`, `.venv`/`venv`,
`CLAUDE.local.md`, `settings.local.json` (the script refuses to add them and checks the
finished zip again). Clutter (`__pycache__`, `.ipynb_checkpoints`, `.DS_Store`, `*.etag`)
is skipped.

Missing expected items are printed under "MISSING / PROBLEMS" and the script exits with
code 1. The zip is still written so it can be inspected, but it is then **not complete**.

## Test results (2026-12-29)

| State | Zip size | Result |
|---|---|---|
| `main` at `d8b03a2` (this branch, after excluding `docs/handover/` and `docs/claude/`) | **84.9 MB** | missing: notebooks 04 and 08 and `results/er/` (ER, not merged), `notebooks/05_classification_ls.ipynb` and `results/ls/` (PR #53, not merged); exit 1 |
| `main` + `ls-models` merged in a temporary worktree (not committed; before ER's files were added to the expected list and before the docs exclusion) | **86.3 MB** | all items expected at that time present; exit 0 |

Both runs: `unzip -t` without errors, no forbidden file in the zip, row counts read from
the Parquet metadata inside the zip match `manifest.csv` for all 6 tables
(`analysis_base` 10,104,173 · `stops` 182 · `weather_stations` 26 · `stop_station` 182 ·
`weather_hourly` 548,955 · `calendar_days` 883). Build time about 2–3 s.

Notes printed in both runs:
- `notebooks/01_first_eda_er.ipynb` has no outputs: ER should run it before the
  submission (or the team decides to leave it out).
- No raw-data samples exist (`data/export/raw_samples/` not present). The brief listed
  them as optional; nobody has exported any yet.

## Assumptions

- `EXPECTED_NOTEBOOKS` lists the notebooks on `main` plus `04_hypothesis_tests_er.ipynb`,
  `05_classification_ls.ipynb` and `08_postgresql_er.ipynb`; `EXPECTED_RESULTS` lists
  `results/er`, `results/lk` and `results/ls` (names from the team, 2026-12-29). Every
  notebook in `notebooks/` is added anyway; the list only makes missing ones visible.
- `docs/handover/` and `docs/claude/` are left out of the zip (internal working notes,
  team decision 2026-12-29); `docs/ai-log.md` and the other docs stay in.
- `presentation/` is not in the zip (not in the brief; the PDF and the video go to Moodle
  as separate files).
- Parquet and PNG files are stored without extra compression (already compressed). This
  also lets the row-count check read only the Parquet footer.
- HTML export uses `nbconvert`, which comes with the `jupyter` package in
  `requirements.txt`; no new dependency.

## Open points for the team

1. Merge order: build the final zip only after the branches of ER and LK and PR #53 are
   merged, then check that the script ends with "All expected items present".
2. ER: run `01_first_eda_er.ipynb` (it has no outputs). Your notebooks 04 and 08 and
   `results/er/` are expected by the script and reported as missing until merged.
3. If `data-v2` (with the 4 missing days) is published before the submission: build with
   `--data-dir data/export/data-v2` and update the row counts and "450 of 454 days" in
   `docs/submission-readme.md`.
4. Moodle file size limit: not known to me. 85–86 MB may be too large for one upload;
   check the limit on Moodle before the deadline.
5. Raw-data samples: decide whether we want them (CLAUDE.md asks for "a raw-data sample"
   in the export). If yes, someone writes them to `data/export/raw_samples/`; the script
   picks them up automatically.

## AI log entry (proposal for `docs/ai-log.md`, not added by me)

| Date | Who | Tool | Task | Result | What went wrong / what we had to fix |
|---|---|---|---|---|---|
| 2026-12-29 | LS | Claude Code | Script for the submission zip (`tools/build_submission_zip.py`), submission readme with source citations | used; tested on `main` and on `main` + `ls-models` in a temporary worktree | First draft had an unused helper function and a comment that claimed only the Parquet footer was read while the code read the whole 79 MB file; both fixed before the first commit. ER's notebook names are unknown, so the expected-notebook list is incomplete (open point). |
