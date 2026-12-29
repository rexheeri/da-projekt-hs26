"""Write a small raw-data sample to data/export/raw_samples/ for the submission zip.

Why: Moodle asks for "all data" in the zip, but the raw Ist-Daten are about 17 GB. This
script copies small, unchanged extracts of the three original sources so the raw
structure (all original columns, separator, encoding) can be inspected. The full raw
data is rebuilt by `python -m src.build_db --study-period`.

What it writes (data/export/ is git-ignored, nothing here is ever committed):
1. istdaten_2026-01-08_zh_trains.csv: the original Ist-Daten file of 08.01.2026 (from the
   monthly archive ZIP), only rows that are trains (PRODUKT_ID = 'Zug') at one of the 182
   ZH train stops of the project (table `stops`).
2. ogd-smn_sma_h_historical_2020-2029.csv: one original MeteoSwiss hourly file (station
   SMA, Zurich / Fluntern), copied byte for byte.
3. service_points_zh.csv: the service point directory, only rows of canton Zurich
   (cantonAbbreviation = 'ZH').
4. README.txt: sources, filters, row counts and the mandatory citations.

Rows are filtered line by line on the raw text, so every kept line is byte-identical to
the source; no column is changed, added or removed.

Needs: the raw files in data/raw/ (from `python -m src.build_db`) and the `stops` table
in the database (any backend, via src/db.py).

Usage (from the repo root):
    python -m src.export_raw_samples
"""
import csv
import io
import shutil
import zipfile

from src.db import query
from src.paths import DATA_DIR, RAW_DIR

OUT_DIR = DATA_DIR / "export" / "raw_samples"

# Source files (as downloaded by src/istdaten.py, src/weather.py and src/stops.py)
IST_ZIP = RAW_DIR / "istdaten" / "archive" / "ist-daten-2026-01.zip"
IST_MEMBER = "2026-01-08_IstDaten.csv"
WEATHER_FILE = "ogd-smn_sma_h_historical_2020-2029.csv"
WEATHER_SRC = RAW_DIR / "weather" / "hourly" / WEATHER_FILE
SERVICE_POINTS_SRC = RAW_DIR / "stops" / "full-swiss-service-point.csv"

# Output names
IST_OUT = "istdaten_2026-01-08_zh_trains.csv"
SP_OUT = "service_points_zh.csv"

MAX_TOTAL_MB = 20   # size budget for the samples in the zip


def zh_train_stops():
    """Return the BPUIC numbers (as text) of the 182 ZH train stops in table `stops`."""
    return set(query("SELECT bpuic FROM stops")["bpuic"].astype(str))


def export_istdaten(zh_bpuic):
    """Copy the Ist-Daten lines of 08.01.2026 for trains at ZH stops.

    Returns (kept rows, total rows, number of distinct stops with rows).
    """
    kept = total = 0
    stops_seen = set()
    with zipfile.ZipFile(IST_ZIP) as z, z.open(IST_MEMBER) as raw, open(OUT_DIR / IST_OUT, "wb") as out:
        # newline="" keeps the original line endings, so the written lines are unchanged
        lines = io.TextIOWrapper(raw, encoding="utf-8", newline="")
        header = next(lines)
        out.write(header.encode("utf-8"))
        cols = header.rstrip("\r\n").lstrip("\ufeff").split(";")
        i_prod, i_bpuic = cols.index("PRODUKT_ID"), cols.index("BPUIC")
        for line in lines:
            total += 1
            # Ist-Daten fields contain no quoted ';', so a plain split is safe here
            fields = line.split(";")
            if fields[i_prod] == "Zug" and fields[i_bpuic] in zh_bpuic:
                out.write(line.encode("utf-8"))
                kept += 1
                stops_seen.add(fields[i_bpuic])
    return kept, total, len(stops_seen)


def export_weather():
    """Copy one MeteoSwiss hourly file unchanged."""
    shutil.copyfile(WEATHER_SRC, OUT_DIR / WEATHER_FILE)


def export_service_points():
    """Copy the service point lines of canton ZH (header kept); return (kept, total) rows."""
    kept = total = 0
    with open(SERVICE_POINTS_SRC, encoding="utf-8-sig", newline="") as fin, \
            open(OUT_DIR / SP_OUT, "w", encoding="utf-8-sig", newline="") as fout:
        header = fin.readline()
        fout.write(header)
        i_canton = header.rstrip("\r\n").split(";").index("cantonAbbreviation")
        for line in fin:
            total += 1
            # csv only to split safely (quoted names may contain ';'); the original line is written
            row = next(csv.reader([line], delimiter=";"))
            if len(row) > i_canton and row[i_canton] == "ZH":
                fout.write(line)
                kept += 1
    return kept, total


def write_readme(ist_counts, sp_counts):
    """Write README.txt with sources, filters, row counts and the mandatory citations."""
    sizes = {p.name: p.stat().st_size / 1e6 for p in OUT_DIR.iterdir() if p.name != "README.txt"}
    text = f"""Raw data samples - DA group project HS 2026, group 03
=====================================================

Purpose: the full raw data (about 17 GB of Ist-Daten ZIPs) is too large for the
submission zip. These three files are unchanged samples of the original source
files, so the raw structure (all original columns, separators, encoding) can be
inspected. The full raw data is rebuilt by the scripts in src/
(python -m src.build_db --study-period). This folder is written by
python -m src.export_raw_samples.

Kept rows are byte-identical copies of the source lines; only rows were filtered,
no column was changed, added or removed.

1. {IST_OUT}  ({ist_counts[0]:,} rows + header, {sizes[IST_OUT]:.1f} MB)
   Source: opentransportdata.swiss, dataset "Ist-Daten" (actual data), monthly
   archive ist-daten-2026-01.zip, member {IST_MEMBER}
   ({ist_counts[1]:,} rows for all of Switzerland, operating day 08.01.2026).
   Filter: PRODUKT_ID = "Zug" (trains only) AND BPUIC is one of the 182 train
   stops in the canton of Zurich used in the project (table `stops`).
   {ist_counts[2]} of the 182 stops have rows; the others are Forchbahn S18 stops,
   which the source codes as PRODUKT_ID = "Tram" (excluded in the project).
   No other filter: all train categories, cancelled trips, extra trips and all
   prognosis statuses are still included (the analysis keeps only status REAL,
   S + long-distance categories, no cancellations; see docs/research-design.md).
   Format: semicolon-separated, UTF-8, 22 original columns.

2. {WEATHER_FILE}  ({sizes[WEATHER_FILE]:.1f} MB)
   Source: MeteoSwiss Open Data, STAC collection ogd-smn, station SMA
   (Zuerich / Fluntern), hourly values ("h"), historical file 2020-2029.
   Copied unchanged (one of the 26 weather stations used in the project).
   Format: semicolon-separated, original MeteoSwiss parameter codes as columns
   (rre150h0 = precipitation sum in mm, tre200h0 = air temperature 2 m in deg C;
   all codes in ogd-smn_meta_parameters.csv of the same collection).
   Timestamps are in UTC and mark the END of the hour.

3. {SP_OUT}  ({sp_counts[0]:,} rows + header, {sizes[SP_OUT]:.1f} MB)
   Source: opentransportdata.swiss, dataset "service-point-v2" (service point
   directory), file full-swiss-service-point.csv ({sp_counts[1]:,} rows).
   Filter: cantonAbbreviation = "ZH". All service points in the canton (not only
   train stops), all original columns, all validity versions.
   Format: semicolon-separated, UTF-8 with BOM.

Sources and terms (mandatory citation)
- Ist-Daten and service points: source of raw data opentransportdata.swiss
  (terms: https://opentransportdata.swiss/en/terms-of-use/).
- Weather: Source: MeteoSwiss, CC BY 4.0
  (https://opendatadocs.meteoswiss.ch/general/terms-of-use).
  MeteoSwiss does not endorse this work.
"""
    (OUT_DIR / "README.txt").write_text(text, encoding="utf-8")


def main():
    """Write all samples and the README, print row counts and sizes, check the size budget."""
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    zh_bpuic = zh_train_stops()
    print(f"ZH train stops: {len(zh_bpuic)}")

    ist_counts = export_istdaten(zh_bpuic)
    print(f"Ist-Daten 08.01.2026: {ist_counts[0]:,} of {ist_counts[1]:,} rows kept, {ist_counts[2]} stops")
    export_weather()
    print(f"MeteoSwiss: {WEATHER_FILE} copied")
    sp_counts = export_service_points()
    print(f"Service points: {sp_counts[0]:,} of {sp_counts[1]:,} rows kept")
    write_readme(ist_counts, sp_counts)

    total = 0
    for p in sorted(OUT_DIR.iterdir()):
        total += p.stat().st_size
        print(f"  {p.name:45s} {p.stat().st_size / 1e6:6.2f} MB")
    print(f"Total {total / 1e6:.2f} MB in {OUT_DIR}")
    if total / 1e6 > MAX_TOTAL_MB:
        raise SystemExit(f"Samples are larger than {MAX_TOTAL_MB} MB")


if __name__ == "__main__":
    main()
