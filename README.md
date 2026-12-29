# Data Analytics – Group Project HS 2026

ZHAW School of Management and Law · BSc Business Information Technology · Module Data Analytics (3DA), HS 2026

> **Status (29.12.2026):** analysis complete. Data collection, database (SQLite and PostgreSQL), EDA, hypothesis tests, classification models, map and k-means are done and merged. Open until the submission on 10.01.2027: presentation PDF and video.

## Research question

Does precipitation (rain or snow) increase the probability of an arrival delay of 3 minutes or more more strongly in regional rail traffic than in long-distance rail traffic in the Greater Zurich area?

## Results in three sentences

With precipitation, the share of arrivals at least 3 minutes late rises clearly in both groups: from 4.1 % to 9.2 % in regional traffic (+5.1 percentage points) and from 7.1 % to 13.4 % in long-distance traffic (+6.3 pp), and wetter days go together with more delays (r ≈ 0.4). The pre-specified one-sided z-test does not support the hypothesis that the increase is larger in regional traffic (difference −1.24 pp, 95 % CI −1.49 to −1.00); the robustness checks agree, and the random forest gains the same predictive information from the weather in both groups (AUC +0.014 each). Only in relative terms (risk ratio 2.24 vs. 1.88) is the increase larger in regional traffic, because it starts from a lower baseline; all results are associations from 10.1 million arrivals on 450 winter days, not causal effects.

## Data sources

| Source | Access (by script) | Content |
|---|---|---|
| Ist-Daten, opentransportdata.swiss | monthly ZIPs from the archive (`archive.opentransportdata.swiss/actual_data_archive.htm`), recent days via the portal's DCAT catalogue | scheduled vs. actual arrival/departure per stop and day |
| MeteoSwiss Open Data, STAC API | `ch.meteoschweiz.ogd-smn`, `ogd-smn-precip` (hourly), `ogd-nime` (daily fresh snow, validation only) | precipitation, temperature, snow |
| Service point directory (atlas), opentransportdata.swiss | `service-point-v2` | stop number (BPUIC), coordinates, canton |

Study area: canton of Zurich (182 train stops). Study period: winter half-year (Nov–Mar) 2023/24, 2024/25, 2025/26: 450 of 454 days. 28.–31.01.2025 are not loaded: the archive uses Deflate64 compression, which Python's standard library cannot read; an alternative package was tested but not added to the pipeline (final limitation).

Raw data is **not** committed (too large). Every script under `src/` must be able to rebuild `data/` from scratch.

## Repository structure

```
.claude/        shared Claude Code setup (agents, slash commands, permissions)
data/           (all git-ignored)
  raw/          downloaded source files
  processed/    cleaned / joined data, SQLite database
  export/       team export (data-v1), raw-data samples, submission zip
docs/
  project-state.md     shared project state: roles, decisions, open questions, timeline
  grading.md           all grading criteria (presentation, final project, submission)
  research-design.md   research question, variables, hypotheses, tests, limitations
  workplan.md          roles, phases, dates, how we work
  concept-presentation.md  slide plan for 17.11.
  onboarding.md        checklist for new team members
  ai-log.md            log of AI usage (required for grading)
  integration-log.md   keys, joins, inconsistencies, records lost/gained (required for grading)
  data-releases.md     data release data-v1, terms of use, citations
  submission-readme.md guide for the lecturer (copied into the submission zip)
  handover/            working notes per person (not in the submission zip)
  claude/              how to use Claude in this project, prompts
notebooks/      Jupyter notebooks, one owner per notebook (initials at the end), saved with outputs
  01_first_eda_er          first EDA (ER)
  02_eda_lk, 03_slide_figures_lk   EDA and concept slide figures (LK)
  04_hypothesis_tests_er   H1 Chi², H2 z-test on risk differences + robustness checks, H3 correlation (ER)
  05_classification_ls     classification tree + random forest, with/without weather (LS)
  06_eda_final_lk          final EDA (LK)
  07_map_kmeans_lk         map (geodata) and k-means on stops (LK)
  08_postgresql_er         the database on PostgreSQL: SQL joins, aggregations, count checks (ER)
results/        small result tables (CSV) written by the notebooks: er/, ls/, lk/
presentation/   slides (pptx + PDF) and figures/ (PNG written by the notebooks)
tools/          build_submission_zip.py (Moodle zip), create_issues.py, make_er_diagram.py
src/            reusable Python code (every file starts with a docstring)
  paths.py, db.py, check_setup.py   paths, database access (SQLite or PostgreSQL), setup check
  download.py   shared downloader (resume, retries with backoff + jitter, ETag)
  istdaten.py, weather.py, stops.py, calendar_zh.py   the sources
  arrivals.py   one row per train arrival (times in UTC, delays, filters)
  schema.sql, analysis_base.sql     tables and the SQL join
  build_db.py   builds the whole database (resumable)
  quality_report.py, snow_validation.py   checks
  export_shared.py, load_shared.py  team export (Parquet) and loader
  export_raw_samples.py   raw-data sample for the submission zip
tests/          python -m tests.test_dst / test_weather_complete / test_entry_delay
.env.example    template for .env (database URL, credentials)
docker-compose.yml   PostgreSQL (PostGIS) + pgAdmin
CLAUDE.md       rules for Claude (grading criteria, guardrails, repo rules)
```

## Setup

New in the team? Start with **[docs/onboarding.md](docs/onboarding.md)**.

Requires Python 3.10 or newer.

```bash
git clone https://github.com/rexheeri/da-projekt-hs26.git
cd da-projekt-hs26
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS / Linux:
source .venv/bin/activate
pip install -r requirements.txt
python -m src.check_setup
```

In VS Code: select the interpreter from `.venv` (Ctrl+Shift+P → "Python: Select Interpreter").

### Database

The code works with SQLite and PostgreSQL alike (`src/db.py`, SQLAlchemy). Target for the submission is PostgreSQL.

- **SQLite (default, no setup):** nothing to do. The database is created at `data/processed/project.sqlite`.
- **PostgreSQL:** requires Docker Desktop (or a GitHub Codespace).
  ```bash
  copy .env.example .env        # macOS/Linux: cp .env.example .env
  # in .env: uncomment the DATABASE_URL line for PostgreSQL
  docker compose up -d
  python -m src.check_setup     # should report "Database works: postgresql"
  ```
  pgAdmin runs at http://localhost:5050.

## Rebuild the data

### Get the data in 2 steps (option A, recommended)

The prepared tables are attached to the GitHub release `data-v1` (Parquet, about
78 MB, about 3 min to load). Release notes and [docs/data-releases.md](docs/data-releases.md)
list period, row counts, pipeline commit and the mandatory source citations.

```bash
gh release download data-v1 --repo rexheeri/da-projekt-hs26 --dir data/export/data-v1   # 1. download
python -m src.load_shared data/export/data-v1                                            # 2. load and check row counts
# or both in one step, without gh:  python -m src.load_shared --release data-v1
```

What `analysis_base` contains (one row = one train arrival at a stop in canton ZH,
column by column): see [docs/onboarding.md § 9](docs/onboarding.md#9-get-the-data-in-2-steps).

### Rebuild from the sources (option B)

From scratch (downloads about 17 GB, runs about 2 hours, resumable):

```bash
python -m src.build_db --reset --days 2026-01-08      # test with one day first (~1.4 GB download)
python -m src.build_db --study-period > data/processed/build_run.log 2>&1
python -m src.quality_report                          # completeness and losses
python -m tests.test_dst && python -m tests.test_weather_complete && python -m tests.test_entry_delay
python -m src.export_shared                           # team export -> data/export/team/
```

A broken run can simply be started again: finished days are skipped.

### Submission package

```bash
python -m src.export_raw_samples        # raw-data sample -> data/export/raw_samples/ (needs data/raw/)
python -m tools.build_submission_zip    # -> data/export/materials_group_03.zip (never committed)
```

## Working with Claude

The repo contains a shared Claude setup (`CLAUDE.md`, `.claude/`, `docs/claude/`) so that every team member's Claude knows the same rules, grading criteria and project state. Setup and usage: **[docs/claude/README.md](docs/claude/README.md)**.

## How we work together

1. **Pull before you start.** `git pull` every time you open the project.
2. **One notebook, one owner.** Notebooks merge badly in Git. Never edit someone else's notebook. Name them `NN_topic_initials.ipynb`, e.g. `02_eda_weather_er.ipynb`.
3. **Shared code goes into `src/`.** As soon as two notebooks need the same function, move it to `src/` and import it.
4. **Always comment your code.** Every file and function gets a docstring, every non-obvious step a comment saying what happens and why. Every notebook cell is preceded by a short markdown explanation. Uncommented code is not done.
5. **Final notebooks are committed with their outputs** (tables and figures must be visible in the submission). Run them top to bottom before committing.
6. **Small commits with a clear message**, e.g. `Add MeteoSwiss STAC download for Zurich stations`.
7. **Never commit data, the database, `.env` or API keys.** `.gitignore` covers the usual paths – check `git status` before committing.
8. **Log AI usage immediately** in `docs/ai-log.md` – reconstructing it at the end does not work.

## Group

Group 3

| Name | GitHub | Role |
|---|---|---|
| Erion Rexhepi | [@rexheeri](https://github.com/rexheeri) | data collection, pipeline, database (SQLite, PostgreSQL), hypothesis tests |
| Lorenzo Salce | [@desalce](https://github.com/desalce) | classification models, submission zip |
| Levin Kuhn | [@lvnkhn](https://github.com/lvnkhn) | EDA, map, k-means, slides |

## Deliverables

| What | Due |
|---|---|
| Concept presentation (10 min, on site) | 17.11.2026 |
| Final project: video, materials (zip), presentation (pdf) | 10.01.2027, 23:59 |
