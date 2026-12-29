# Project state

Shared team memory. Keep it short and current. Claude reads this file in every
session. Anything not written here is unknown in the next session.

**Last updated:** 2026-12-29 (ER)

**Status:** analysis done and merged on `main` (notebooks 01–08, results in `results/`, final slides in
`presentation/`). Open until 10.01.2027: presentation PDF, video, Moodle upload (#24–#27).

## Group 3

Moodle group number **3** → file names `…_group_03`. Presentation slot: morning
class, **Tue 17.11.2026, 11:00–12:45, SW301**.

| Name | GitHub | Initials | Role |
|---|---|---|---|
| Erion Rexhepi | rexheeri | ER | A: data collection (Ist-Daten, MeteoSwiss, service points), pipeline, database (SQLite + PostgreSQL); hypothesis tests H1–H3 (notebooks 01, 04, 08) |
| Lorenzo Salce | desalce | LS | C: classification tree + random forest (notebook 05); submission zip script |
| Levin Kuhn | lvnkhn | LK | B: EDA, map (geodata), k-means (notebooks 02, 03, 06, 07); slides |

Roles A/B/C as in `docs/workplan.md`, assigned as the work was actually done (the hypothesis tests, part of
role C in the plan, were done by ER). Cross-cutting, each person takes a share: GitHub, AI log, slides, video.

## Topic

- **Working title:** Weather and punctuality in Swiss public transport
- **Research question:** Does the probability of a delay ≥ 3 min increase more
  strongly in regional traffic than in long-distance traffic when it rains or
  snows?
- **Scope:** canton of Zurich (182 train stops), **winter half-year (Nov–Mar)**
  2023/24, 2024/25, 2025/26 (15 months, 454 days, 17.05 GB of Ist-Daten ZIPs).
- **Lecturer feedback (Gellrich, reply to email of 2026-10-13):** topic and
  data "exciting and suitable", classification "suitable". Formal approval
  was planned for the concept presentation on 17.11. (outcome not recorded here).

## Data

| Source | Access | Status |
|---|---|---|
| Ist-Daten (daily files) | **by script**: portal (DCAT catalogue, last ~30 days) + archive (monthly ZIPs since 2016) | **done** for 450 of 454 days: 10,104,173 arrivals in `analysis_base` (SQLite, 5.0 GB; PostgreSQL, identical counts). 28.–31.01.2025 not loaded: the archive uses Deflate64 compression, which Python's standard library cannot read; an alternative package was tested but not added to the pipeline: **final limitation, no `data-v2`** (decided 2026-12-29). Team export = GitHub release `data-v1` (2026-11-09, `docs/data-releases.md`); it is the data of the submission |
| MeteoSwiss Open Data – STAC API | Web API (`ogd-smn` + `ogd-smn-precip`) | 26 stations used, hourly, complete for all 15 study months (`tests/test_weather_complete.py`) |
| Service point directory (stop coordinates) | download by script (`service-point-v2`) | 182 ZH train stops; table `stop_station` (precipitation median 3.6 km, temperature 7.4 km) |

Join: stop → nearest weather station (coordinates) + timestamp. Storage: SQLite and PostgreSQL 17.5 / PostGIS
(Docker), same code via `src/db.py`; notebook 08 shows the joins and aggregations on PostgreSQL and checks that
all counts equal SQLite. Raw-data sample for the zip: `python -m src.export_raw_samples` (16.6 MB, git-ignored).

## Methods (done)

| Method | Notebook | Owner |
|---|---|---|
| EDA (tables + figures) | 01, 02, 06 (03: slide figures) | ER, LK |
| Chi² per traffic type (H1), one-sided z-test on the difference of risk differences (H2), Pearson per day (H3), robustness checks | 04 | ER |
| Classification tree + random forest per traffic type, with/without weather; confusion matrix, recall, precision, ROC-AUC, AUC gain with day bootstrap | 05 | LS |
| Map (geodata), k-means on stops | 07 | LK |
| PostgreSQL: SQL joins + GROUP BY from Python, count check vs. SQLite and vs. notebooks 05/07 | 08 | ER |

Bonus points: all six aimed for (creativity, PostgreSQL, geodata, Chi²/correlation with p-value, k-means,
public repo).

## Timeline

Fixed: **17.11.2026** concept presentation · **10.01.2027, 23:59** submission.
Everything else is a planned value. Full plan: `docs/workplan.md`, tasks: GitHub issues (M1/M2).

| By | What | Done |
|---|---|---|
| 30.10. | Roles assigned, onboarding done | ☑ roles recorded 29.12. (see above) |
| 04.11. | Data prototypes (1 day each), study period, variable definitions | ☑ 03.11. |
| 06.11. | Prototype data in the database, join tested | ☑ 03.11. |
| 08.11. | First EDA | ☑ 03.11. / 09.11. |
| 12.11. | Slides draft | ☑ 10.11. |
| 16.11. | Dry run with stopwatch | not recorded here |
| 17.11. | **Concept presentation**, upload PDF to Moodle afterwards | not recorded here (#15) |
| 13.12. | Full pipeline on PostgreSQL, tests, models, map, k-means | ☑ 29.12. (later than planned) |
| 14.–27.12. | Buffer | – |
| 08.01. | Presentation PDF, appendix, video, zip | ☐ zip script ready, zip builds (29.12.); PDF, video open |
| 10.01. | **Submission** | ☐ |

## Questions for the lecturer

| Question | Answer (Gellrich) |
|---|---|
| Does downloading the Ist-Daten daily files by script count as own data collection? | **Yes**, it's an API. |
| Does PostgreSQL replace the SQLite requirement? | **Yes**, PostgreSQL replaces SQLite (and earns the bonus point). |
| Max. 16 or 22 points? Conversion to grade? | **22 points** (9 + 6 + 7). Grade conversion after all projects are assessed, i.e. relative. |
| Where did we see "16 points"? | Found: Moodle course index (left navigation) says "Project evaluation (max. 16 points)", the section says 22. Reply to the lecturer still open (#4). |

Full Moodle text captured 2026-10-28 → `docs/grading.md`.

## Decisions

| Date | Decision | Reason |
|---|---|---|
| 2026-10-28 | Repo public from day one | bonus point; raw data and keys are never committed |
| 2026-10-28 | One notebook = one owner; shared code in `src/` | notebooks cannot be merged reliably |
| 2026-10-28 | Code, docs and deliverables in English | language of instruction and assessment |
| 2026-10-28 | Target database PostgreSQL (PostGIS image), SQLite as fallback, same code via SQLAlchemy | PostgreSQL replaces SQLite and earns a bonus point; fallback keeps us working if Docker causes trouble before 17.11. |
| 2026-10-28 | Code is always commented (docstrings + comments on non-obvious steps) | everyone must understand and explain every part in the video |
| 2026-10-28 | Joins and aggregations in SQL (via `src/db.query`), not only pandas | PostgreSQL bonus explicitly asks for "SQL joins and aggregations from within Python" |
| 2026-10-28 | Submission zip contains a compact data export (analysis tables + raw samples) | Moodle requires "all data"; raw Ist-Daten are too large |
| 2026-10-28 | Ist-Daten only via scripted API download | condition for counting as own data collection |
| 2026-11-03 | Delay = arrival ≥ 3:00 min late; only status REAL; cancellations excluded (count reported, robustness check) | SBB definition (reporting.sbb.ch/punctuality) |
| 2026-11-03 | Regional = S; long-distance = IC, IR, RE, EC, ICE, TGV, RJX, NJ; EXT and Forchbahn S18 excluded | SBB's long-distance list; in ZH "regional" is in practice the S-Bahn |
| 2026-11-03 | dry / rain / snow by hourly precipitation and temperature (0.0 mm; ≥ 0.1 mm and > 0 °C; ≥ 0.1 mm and ≤ 0 °C); main comparison precipitation vs. dry, snow as sub-analysis | snow is rare (~93 snow hours) |
| 2026-11-03 | Weather hour = last full hour before the scheduled arrival; UTC internally, local time for hour/rush_hour | no leakage; verified time zones |
| 2026-11-03 | Precipitation from SMN + `ogd-smn-precip`, temperature from SMN, HOE excluded | median distance 7.4 → 3.6 km |
| 2026-11-03 | Effect measure: absolute (pp) primary, risk ratio as robustness check | intuitive |
| 2026-11-03 | Study period: winter half-year (Nov–Mar) 2023/24–2025/26 | more dry/rain hours, three winters |
| 2026-11-03 | Controls: winter, month, holiday, hour, weekday, rush_hour (Mon–Fri 06:00–08:59, 16:00–18:59 local) | confounding |
| 2026-11-03 | holiday = legal public holidays + Christmas school holidays (2023/24, 2024/25 derived from the canton rule KW 52 + 1); Sportferien not modelled (limitation) | only Christmas holidays are binding canton-wide |
| 2026-11-03 | Night S-Bahn `SN` excluded; `RJ` = long-distance; delays outside −15 … +300 min removed | night hours exist only for regional traffic; data errors |
| 2026-11-03 | `entry_delay_min` = departure delay at the last stop before the area (NULL if the trip starts inside); `delay_gain_min` = outcome, never a feature | no leakage (tested) |
| 2026-11-03 | Raw ZIPs kept until after submission; `analysis_base` as table built by SQL | reproducibility; SQL join provable and fast |
| 2026-11-04 | Effect measure stays as decided on 03.11. (absolute pp primary, risk ratio robustness), not changed after seeing the data | decided before the data; switching now would be choosing the measure by the result |
| 2026-11-04 | `entry_delay_min` usable as a control for long-distance traffic only | NULL for 60.3 % of regional arrivals (trip starts inside ZH); open point in #20 |
| 2026-11-04 | Team data shared as GitHub release (`data-v1`, `data-v2`, … old ones stay), never committed; GitHub is the only thing LS/LK need | one place for code, docs, slides and data; terms of both sources allow publishing derived data with citation (`docs/data-releases.md`) |
| 2026-11-04 | Slides (`presentation/*.pptx`): one editor at a time, announced in #13, PDF export at each milestone | binary file, cannot be merged |
| 2026-11-04 | Phase 4 (PostgreSQL, submission export) starts on 18.11. at the earliest | concept presentation first |
| 2026-11-09 | `data-v1` published with 450 of 454 days (28.–31.01.2025 → `data-v2`, superseded 2026-12-29: no `data-v2`); licence CC BY 4.0; tag on `main` `5167de1`, pipeline commit `c79b133` in the notes | LS/LK need the data now; 4 of 454 days do not change the EDA; the gap is stated in the release notes |
| 2026-11-09 | opentransportdata § 5.2 ("regular updates") left unresolved, risk knowingly accepted | release is a labelled fixed snapshot of historical archive data; taken down if the provider objects |
| 2026-12-29 | **Answer to H2 = the pre-specified one-sided z-test on the pooled absolute risk differences.** Robustness checks: day-cluster bootstrap, stratified by rush hour × day type, the 35 stops with both traffic types (≥ 1 arrival each), without RE, risk ratio. Exploratory, not pre-specified: week bootstrap, 11 stops with ≥ 1,000 arrivals of each type (threshold chosen after seeing the data), adjusted LPM, "left previous stop < 3 min late" (not used for any conclusion) | the test was fixed on 03.11. before the data; checks added later must not decide the answer |
| 2026-12-29 | Wording: "The pre-specified one-sided z-test does not support H2." The −1.24 pp is an estimate with a 95 % CI, not a test of the reverse direction | the reverse direction was never hypothesised |
| 2026-12-29 | H3 daily precipitation = mean over the precipitation stations of the local-day sum of hourly values; station-days with missing hours dropped (61 of 21,159) | definition was open; a per-arrival variant gives the same result |
| 2026-12-29 | 28.–31.01.2025 are not loaded: the archive uses Deflate64 compression, which Python's standard library cannot read; an alternative package was tested but not added to the pipeline: **final limitation, no `data-v2`** | 4 of 454 days; effect on the results not tested. The approved package `zipfile-deflate64` cannot be installed on Python 3.13/Windows |
| 2026-12-29 | Submission data = release `data-v1` + raw-data sample (`src/export_raw_samples.py`: Ist-Daten 08.01.2026 for ZH trains, one MeteoSwiss hourly file, service points ZH); `docs/handover/` and `docs/claude/` not in the zip | Moodle "all data"; raw data too large; handovers are internal working notes |
| 2026-12-29 | Notebooks are committed **with outputs** (tables and figures visible for the submission) | replaces the earlier rule "clear outputs before committing" for the final notebooks |
| 2026-12-29 | Stop-level rates (map, k-means) only with ≥ 500 arrivals in each cell (dry, precipitation): 157 regional stops, 9 long-distance hubs; k-means k = 3 (interpretability, silhouette prefers 2) | LK, notebook 07; descriptive only |

## Findings (final, 2026-12-29)

All on release `data-v1` (10,104,173 arrivals, 450 days). Associations, no causal claims. Details:
`results/er/`, `results/ls/`, `results/lk/` and the notebooks.

| Topic | Result | Source |
|---|---|---|
| H1 | Delay and weather class are related in both traffic types: χ² 86,244 (regional) and 5,379 (long-distance), df 2, p < 0.001, Cramér's V 0.095 each; also after a rough correction for day-level dependence (χ² 173 / 160). Delay rate dry / rain / snow: 4.1 / 8.5 / 19.8 % regional, 7.1 / 12.6 / 28.2 % long-distance | notebook 04 |
| H2 (answer) | RD precipitation vs. dry: regional **+5.06 pp** [5.01, 5.11] (4.09 % → 9.15 %), long-distance **+6.30 pp** [6.06, 6.54] (7.14 % → 13.44 %). D = RD_reg − RD_ld = **−1.24 pp** [−1.49, −1.00], z = −9.92, one-sided p ≈ 1. **The pre-specified one-sided z-test does not support H2.** | notebook 04 |
| H2 robustness | Day bootstrap D [−1.82, −0.68]; stratified −1.30; 35 stops −0.82 [−1.37, −0.28]; without RE −1.28; all negative. Risk ratio 2.24 vs. 1.88, ratio 1.19 [1.12, 1.25]: **relative** effect larger in regional traffic | notebook 04 |
| H3 | Daily precipitation vs. daily delay rate: Pearson r = 0.39 [0.31, 0.47] regional, 0.40 [0.32, 0.47] long-distance, p < 0.001; slopes 0.30 vs. 0.39 pp per mm: positive, not stronger for regional | notebook 04 |
| Model | Random forest, test winter 2025/26: AUC gain from weather +0.014 [+0.005, +0.023] regional, +0.014 [+0.007, +0.022] long-distance, difference −0.001 [−0.007, +0.007]; depth-4 tree: no clear gain (CIs include 0). Accuracy below the majority baseline (95.7 / 92.6 %), recall 58 / 48 %, precision ≈ 10 % | notebook 05 |
| EDA / map | Higher delay rate with precipitation at 155 of 157 regional stops and 9 of 9 long-distance hubs; stop-level difference regional mean +4.8 pp (IQR 2.8–6.2); confounding by hour, weekday and month is large | notebooks 06, 07 |
| k-means | k = 3, silhouette 0.39 (weak structure); clusters mainly reflect stop size and delay level, 8 of 9 hubs in the middle cluster | notebook 07 |
| PostgreSQL | All H1/H2 counts identical to SQLite; core queries of notebooks 05 and 07 give identical results on PostgreSQL | notebook 08 |

Until 11.11. the preliminary finding row showed the rain-only rates (8.5 % / 12.6 %) next to the rain + snow
differences (found by LK in #3, corrected by ER).

## Change log

- 2026-10-28 ER: repo, Claude configuration and team rules created
- 2026-10-28 ER: lecturer's answers added; database layer switched to SQLAlchemy (SQLite/PostgreSQL), docker-compose added
- 2026-10-28 ER: grading.md (full presentation criteria + scale), research-design.md (hypotheses), workplan.md, concept-presentation.md, onboarding.md, issue script added
- 2026-10-28 ER: full Moodle text in grading.md (video criteria, PDF structure, zip with all data, SQL joins/aggregations)
- 2026-10-28 ER: group number 3, GitHub handles, presentation slot added
- 2026-11-03 ER: Claude Code brief for data collection added (`docs/claude/prompt-data-collection.md`). Phase 0 done: `.venv` set up, `check_setup` OK. Docker not installed on ER's laptop → SQLite until the PostgreSQL switch (issue "Switch to PostgreSQL (bonus)"). `pyarrow` missing in `requirements.txt` (needed for Parquet).
- 2026-11-03 ER: concept presentation skeleton (`presentation/concept_presentation_group_03.pptx`) and checklist (`docs/concept-presentation-checklist.md`) added. Dry run moved from Sun 15.11. to Mon 16.11. (ER away 07.–15.11.), slide draft stays with LS and LK.
- 2026-11-03 ER: data collection Phase 1 (sources explored, VERIFY results in `research-design.md`, logs). Waiting at Checkpoint 1 for the DECIDE items and the study period.
- 2026-11-03 ER: Checkpoint 1 decisions recorded (#5, #9 closed). Phase 2 prototype end-to-end: schema, week 05.–11.01.2026 in SQLite, SQL join `analysis_base`, DST and weather tests, first EDA (preliminary). PRs #35–#38 open. Waiting at Checkpoint 2 (open: school holidays, `SN`/`RJ`, plausibility limits, rush hour definition, OK for the full download).
- 2026-11-04 ER: Checkpoint 2 decisions recorded (SN excluded, RJ long-distance, holidays, rush hour, plausibility, entry_delay before the area). Phase 3 full build done in 62 min: 450/454 days, 10.1 million arrivals, quality report, tests pass, snow definition validated (hit rate 75 %), team export 78 MB (Parquet, OneDrive/Teams, not on GitHub). Waiting at Checkpoint 3 (open: Deflate64 package for 4 days).
- 2026-11-04 ER: Checkpoint 3 decisions recorded. PRs #40–#42 merged. Effect measure confirmed (absolute primary), finding in "Findings (preliminary)". `entry_delay_min` only for long-distance traffic (#20). Data shared via GitHub release (terms of both sources checked, `docs/data-releases.md`), `load_shared --release`, onboarding "Get the data in 2 steps", slide editing rule (#13). Deflate64: `zipfile-deflate64` cannot be installed on Python 3.13/Windows; `inflate64` tested, waiting for ER. Phase 4 from 18.11.
- 2026-11-09 ER: **Correction:** the entry above and the data table said `data-v1` was a "draft". It did not exist at all (no release, no tag), so `load_shared --release` gave 404. Created and **published** `data-v1` (tag on `main` `5167de1`, 7 assets, size + SHA-256 checked, notes in `docs/data-releases.md`, CC BY 4.0). Tested without login: all 7 URLs 200; `load_shared --release data-v1` in a fresh clone loads all tables with the manifest counts. Open: 28.–31.01.2025 (Deflate64) → `data-v2`; `test_weather_complete` and `test_entry_delay` only run after a full rebuild (not with the release); `python -m pytest` finds 0 tests (#45); manifest without checksums (#46). Upload of the 79 MB file failed on the home connection (connection reset), worked on another network.
- 2026-11-11 ER: status run (ER away until 15.11.). PRs #47 and #48 had been merged by LK on 10.11. without review, followed by two direct pushes to `main` (deck renamed to `DA_conceptual_presentation_group03.pptx`); post-merge review of #48 posted (one non-portable `ROUND` for PostgreSQL, slide 11 shapes duplicated, slide 2 says "sample", stale pptx links, no PDF yet). Findings row corrected (rain + snow rates 9.2 % / 13.4 %, LK's point 3 in #3). `.gitignore` covers `data/export/` (incl. `csv/`); no large or data file in any branch. Draft of the data part (role A) in `docs/concept-presentation.md`; open: speaker split on slide 2 gives ER slides 9–12, not the data slides. Answers to LK's 7 points in #3 drafted, not posted.
- 2026-12-29 ER, LS, LK: final analysis. Notebooks 04 (tests H1–H3, ER), 05 (classification, LS), 06/07 (EDA, map, k-means, LK) and 08 (PostgreSQL, ER) added; PRs #53, #55, #56 merged by ER with the team's OK (#57 merged by LK). PostgreSQL 17.5/PostGIS in Docker: `data-v1` loaded in 45 min, all counts identical to SQLite and to the CSVs of notebooks 05/07. Final findings, roles and decisions recorded above; 28.–31.01.2025 closed as a final limitation (no `data-v2`). `src/export_raw_samples.py` added (raw-data sample for the zip). Submission zip built with `tools/build_submission_zip.py`. Open: presentation PDF, video, Moodle upload (#24–#27), reply on "16 points" (#4).
