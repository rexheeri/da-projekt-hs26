# Submission materials, group 3

ZHAW School of Management and Law · BSc Business Information Technology · Module Data
Analytics (3DA), HS 2026 · Group 3: Erion Rexhepi, Lorenzo Salce, Levin Kuhn

**Research question:** Does precipitation (rain or snow) increase the probability of an
arrival delay of 3 minutes or more more strongly in regional rail traffic than in
long-distance rail traffic in the Greater Zurich area?

Public repository: https://github.com/rexheeri/da-projekt-hs26

This file is also at the top of `materials_group_03.zip` as `README_SUBMISSION.md`.

## 1. What is where

| Path in the zip | Content |
|---|---|
| `README_SUBMISSION.md` | this file |
| `notebooks/` | all Jupyter notebooks, **with their outputs** (`NN_topic_initials.ipynb`, one owner each) |
| `notebooks_html/` | the same notebooks as HTML, readable in any browser without Python |
| `data/data-v1/` | the data used for all analyses: 6 Parquet tables + `manifest.csv` (row counts) |
| `src/` | Python code: data collection (APIs), cleaning, SQL join, database access, export/loader |
| `tests/` | checks for time zones (DST), weather completeness and the entry-delay rule |
| `results/` | small result tables (CSV) written by the notebooks |
| `docs/` | research design, decisions, integration log, AI log, grading, work plan (internal working notes in `docs/handover/` and `docs/claude/` are left out) |
| `README.md` | the repository README (structure, team rules) |
| `requirements.txt`, `docker-compose.yml`, `.env.example` | Python packages, PostgreSQL setup, settings template |
| `data/raw_samples/` | raw-data samples of the three original sources, unchanged rows (Ist-Daten of 08.01.2026 for trains at ZH stops, one MeteoSwiss hourly file, service points of canton ZH) with a `README.txt` on sources and filters; written by `python -m src.export_raw_samples` |

Notebooks by owner (initials ER = Erion Rexhepi, LS = Lorenzo Salce, LK = Levin Kuhn): the suffix of each
file name shows its owner. `04_hypothesis_tests_er.ipynb` contains the hypothesis tests
and `08_postgresql_er.ipynb` the PostgreSQL part (ER), `05_classification_ls.ipynb` the
models (classification tree, random forest); the EDA, map and k-means notebooks are by LK.

### The data in `data/data-v1/`

A fixed snapshot of the team database (release `data-v1`, also on the GitHub release page).

| Table | Rows | Content |
|---|---|---|
| `analysis_base` | 10,104,173 | one row per train arrival at a stop in canton Zurich, with delay, traffic type, weather of the last full hour before the scheduled arrival, calendar controls |
| `stops` | 182 | train stops in canton Zurich with coordinates |
| `weather_stations` | 26 | MeteoSwiss stations used, with coordinates |
| `stop_station` | 182 | nearest precipitation and temperature station per stop, with distance |
| `weather_hourly` | 548,955 | hourly precipitation and temperature per station (UTC) |
| `calendar_days` | 883 | public holidays, school holidays, winter, month |

Period: winter half-years (November–March) 2023/24, 2024/25, 2025/26; **450 of 454 days**
(28.–31.01.2025 are not loaded: the archive uses Deflate64 compression, which Python's standard library cannot read; an alternative package was tested but not added to the pipeline). The column definitions are in `docs/onboarding.md` § 9 and
`docs/research-design.md` § 2; all joins and cleaning steps with row counts before and
after are in `docs/integration-log.md`.

## 2. How to open it

**Just read:** open the files in `notebooks_html/` in a web browser. They show code,
tables and figures as they were when the notebooks were last run.

**Open the notebooks:** in VS Code (with the Python and Jupyter extensions) or in
JupyterLab (`jupyter lab`). The saved outputs are shown without running anything.

## 3. How to run it

Requires Python 3.10 or newer. In a terminal, inside the unzipped folder
`materials_group_03/`:

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate      macOS / Linux: source .venv/bin/activate
pip install -r requirements.txt
python -m src.check_setup                  # must end with "Setup OK."
python -m src.load_shared data/data-v1     # loads the 6 tables, checks row counts (about 3 min)
```

`load_shared` writes the tables into a local SQLite database
(`data/processed/project.sqlite`, about 2.4 GB). After that every notebook can be run from
top to bottom (in Jupyter: "Restart Kernel and Run All").

**PostgreSQL instead of SQLite** (same code, needs Docker): copy `.env.example` to `.env`,
uncomment the `DATABASE_URL` line, run `docker compose up -d`, then `load_shared` as above.
Loading into PostgreSQL takes about 45 minutes (row-by-row inserts); notebook
`08_postgresql_er.ipynb` shows that it gives the same counts as SQLite.
All SQL goes through `src/db.py` and is written to run on both databases.

**Rebuild everything from the original sources** (about 17 GB download, about 2 hours):

```bash
python -m src.build_db --study-period
python -m src.quality_report
python -m tests.test_dst && python -m tests.test_weather_complete && python -m tests.test_entry_delay
```

The data are collected by our own scripts via the web APIs of opentransportdata.swiss and
MeteoSwiss (`src/download.py`, `src/istdaten.py`, `src/weather.py`, `src/stops.py`).
`tests/test_weather_complete.py` and `tests/test_entry_delay.py` need this full rebuild;
they do not run on the snapshot alone.

## 4. Data sources and mandatory citations

| Data | Source | Terms |
|---|---|---|
| Actual train times ("Ist-Daten") and service point directory (stops, coordinates) | **opentransportdata.swiss** (source of the raw data) | https://opentransportdata.swiss/en/terms-of-use/ ; processed data and analyses are published under our name |
| Hourly precipitation and temperature (`ogd-smn`, `ogd-smn-precip`), fresh snow for validation (`ogd-nime`) | **Source: MeteoSwiss** | CC BY 4.0, https://opendatadocs.meteoswiss.ch/general/terms-of-use |

The processed data in `data/data-v1/` are published under CC BY 4.0; the source citations
above are required as well. MeteoSwiss and the operators of opentransportdata.swiss do not
endorse this work. This is a fixed snapshot of historical archive data and is not updated.
Details: `docs/data-releases.md`.

## 5. What is not in the zip

- No secrets or local files: no `.env`, no database files (`*.sqlite`), no `.git`, no
  virtual environment, no personal settings.
- The raw downloads (about 17 GB): they can be rebuilt with the scripts above.
- The presentation PDF and the video are uploaded to Moodle as separate files.
