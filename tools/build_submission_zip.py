"""Build the Moodle submission archive data/export/materials_group_03.zip.

Moodle asks for a "Zip file with all data and your Jupyter notebook(s)". This script
collects everything into one zip so that nothing is forgotten on the last evening:

- README_SUBMISSION.md at the top (a copy of docs/submission-readme.md),
- all notebooks (with their saved outputs) plus an HTML copy of each one,
- the code and documentation (src/, tests/, docs/, results/, README.md,
  requirements.txt, docker-compose.yml, .env.example); the internal working notes in
  docs/handover/ and docs/claude/ are left out,
- the data of release data-v1 (6 Parquet files + manifest.csv),
- optionally a folder with raw-data samples (data/export/raw_samples/), if it exists.

It never adds secrets or large local files (.env, *.sqlite, .git, .venv,
CLAUDE.local.md, settings.local.json). Missing items are reported clearly and make the
script exit with code 1 (the zip is still written, so it can be inspected). At the end it
prints the content list, the size and a check that the Parquet row counts inside the zip
match manifest.csv.

The zip lands in data/export/, which is git-ignored: it is never committed.

Usage (from the repo root, with the .venv active):
    python -m tools.build_submission_zip
    python -m tools.build_submission_zip --data-dir data/export/data-v2   # newer release
"""
import argparse
import csv
import fnmatch
import sys
import zipfile
from pathlib import Path

import nbformat
import pyarrow.parquet as pq
from nbconvert import HTMLExporter

from src.paths import ROOT

ZIP_NAME = "materials_group_03.zip"
OUT_PATH = ROOT / "data" / "export" / ZIP_NAME
TOP = "materials_group_03"   # one top folder inside the zip, so unzipping makes no mess

# Notebooks we expect for the submission (update when a team member adds one).
# Every notebook found in notebooks/ is added; this list only makes missing ones visible.
EXPECTED_NOTEBOOKS = [
    "01_first_eda_er.ipynb",
    "02_eda_lk.ipynb",
    "03_slide_figures_lk.ipynb",
    "04_hypothesis_tests_er.ipynb",
    "05_classification_ls.ipynb",
    "06_eda_final_lk.ipynb",
    "07_map_kmeans_lk.ipynb",
    "08_postgresql_er.ipynb",
]
# Result folders we expect inside results/ (one per person who saves result tables)
EXPECTED_RESULTS = ["er", "lk", "ls"]

# Folders and single files copied as they are (paths relative to the repo root)
FOLDERS = ["src", "tests", "docs", "results"]
FILES = ["README.md", "requirements.txt", "docker-compose.yml", ".env.example"]
# Guide for the lecturer: docs/submission-readme.md, also copied to the top of the zip
SUBMISSION_README = "docs/submission-readme.md"

# The 6 tables of the team export plus the manifest with the expected row counts
DATA_TABLES = ["analysis_base", "stops", "weather_stations", "stop_station",
               "weather_hourly", "calendar_days"]
RAW_SAMPLES_DIR = ROOT / "data" / "export" / "raw_samples"   # optional

# Never put these into the zip (matched against every part of the path)
FORBIDDEN = [".env", "*.sqlite", "*.sqlite3", "*.db", ".git", ".venv", "venv",
             "CLAUDE.local.md", "settings.local.json"]
# Internal working notes, left out on purpose (docs/ai-log.md and the other docs stay in)
EXCLUDED_DIRS = ["docs/handover", "docs/claude"]
# Clutter that is skipped silently (not secret, just useless)
CLUTTER = ["__pycache__", "*.pyc", ".ipynb_checkpoints", ".DS_Store", "Thumbs.db", "*.etag"]

# Already compressed formats are stored as they are (deflating them again costs time, saves nothing)
STORED_SUFFIXES = {".parquet", ".png", ".jpg", ".zip", ".pdf"}


def matches(path, patterns):
    """True if any part of the path (folder or file name) matches one of the patterns."""
    return any(fnmatch.fnmatch(part, pat) for part in Path(path).parts for pat in patterns)


def add_file(zf, src, arcname):
    """Add one file to the zip, after the safety check, and return its size in bytes."""
    if matches(arcname, FORBIDDEN):
        raise RuntimeError(f"refusing to add forbidden file: {arcname}")
    method = zipfile.ZIP_STORED if Path(src).suffix in STORED_SUFFIXES else zipfile.ZIP_DEFLATED
    zf.write(src, f"{TOP}/{arcname}", compress_type=method)
    return Path(src).stat().st_size


def notebook_to_html(nb_path):
    """Convert a notebook to HTML with its saved outputs (it is not re-run)."""
    nb = nbformat.read(nb_path, as_version=4)
    body, _ = HTMLExporter().from_notebook_node(nb)
    has_outputs = any(cell.get("outputs") for cell in nb.cells if cell.cell_type == "code")
    return body, has_outputs


def read_manifest(path):
    """Read manifest.csv into {table: expected row count}."""
    with open(path, newline="", encoding="utf-8") as f:
        return {row["table"]: int(row["rows"]) for row in csv.DictReader(f)}


def check_zip(zip_path, data_prefix, manifest):
    """Open the finished zip, count Parquet rows from the file metadata, compare with the manifest."""
    problems = []
    with zipfile.ZipFile(zip_path) as zf:
        names = zf.namelist()
        # Safety net: nothing forbidden may be inside, whatever happened above
        bad = [n for n in names if matches(n, FORBIDDEN)]
        if bad:
            problems.append(f"forbidden files in zip: {bad}")
        print("\nRow counts (Parquet metadata inside the zip vs. manifest.csv):")
        for table, expected in manifest.items():
            name = f"{TOP}/{data_prefix}/{table}.parquet"
            if name not in names:
                problems.append(f"{table}.parquet not in zip")
                print(f"  {table:18s} MISSING in zip")
                continue
            # Parquet files are stored uncompressed in the zip, so the file inside is seekable
            # and only its footer (metadata with the row count) has to be read
            with zf.open(name) as f:
                rows = pq.ParquetFile(f).metadata.num_rows
            ok = rows == expected
            print(f"  {table:18s} {rows:>12,} rows  manifest {expected:>12,}  {'OK' if ok else 'MISMATCH'}")
            if not ok:
                problems.append(f"{table}: {rows} rows, manifest says {expected}")
    return problems


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--data-dir", default="data/export/data-v1",
                        help="folder with the release files (default: data/export/data-v1)")
    args = parser.parse_args()
    data_dir = (ROOT / args.data_dir).resolve()
    data_prefix = f"data/{data_dir.name}"      # e.g. data/data-v1 inside the zip

    missing = []                  # required things that are not there
    notes = []                    # optional things / warnings
    summary = {}                  # zip folder -> (files, bytes)

    def count(group, size):
        files, total = summary.get(group, (0, 0))
        summary[group] = (files + 1, total + size)

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(OUT_PATH, "w") as zf:
        # 1) Notebooks with outputs, plus HTML copies
        nb_dir = ROOT / "notebooks"
        found = sorted(p.name for p in nb_dir.glob("*.ipynb"))
        for name in EXPECTED_NOTEBOOKS:
            if name not in found:
                missing.append(f"notebooks/{name} (expected, not in this branch yet?)")
        for name in found:
            path = nb_dir / name
            count("notebooks", add_file(zf, path, f"notebooks/{name}"))
            html, has_outputs = notebook_to_html(path)
            zf.writestr(f"{TOP}/notebooks_html/{Path(name).stem}.html", html,
                        compress_type=zipfile.ZIP_DEFLATED)
            count("notebooks_html", len(html.encode("utf-8")))
            if not has_outputs:
                notes.append(f"notebooks/{name} has no outputs (run it before submitting)")

        # 2) Code and documentation folders
        for folder in FOLDERS:
            if not (ROOT / folder).is_dir():
                missing.append(f"{folder}/ (folder not found)")
                continue
            before = summary.get(folder, (0, 0))
            for path in sorted((ROOT / folder).rglob("*")):
                rel = path.relative_to(ROOT)
                if not path.is_file() or matches(rel, CLUTTER):
                    continue
                # Skip internal working notes (whole folders, see EXCLUDED_DIRS)
                if any(rel.as_posix().startswith(d + "/") for d in EXCLUDED_DIRS):
                    continue
                count(folder, add_file(zf, path, rel.as_posix()))
            if summary.get(folder, (0, 0)) == before:
                missing.append(f"{folder}/ (folder is empty)")

        for sub in EXPECTED_RESULTS:
            if not (ROOT / "results" / sub).is_dir():
                missing.append(f"results/{sub}/ (expected, not in this branch yet?)")

        # 3) Single files in the repo root
        for name in FILES:
            if (ROOT / name).is_file():
                count("(root files)", add_file(zf, ROOT / name, name))
            else:
                missing.append(name)

        if (ROOT / SUBMISSION_README).is_file():
            count("(root files)", add_file(zf, ROOT / SUBMISSION_README, "README_SUBMISSION.md"))
        else:
            missing.append(SUBMISSION_README)

        # 4) Data of the release: 6 Parquet files + manifest
        manifest_path = data_dir / "manifest.csv"
        if manifest_path.is_file():
            count(data_prefix, add_file(zf, manifest_path, f"{data_prefix}/manifest.csv"))
        else:
            missing.append(f"{args.data_dir}/manifest.csv (load the release first: "
                           f"python -m src.load_shared --release data-v1)")
        for table in DATA_TABLES:
            path = data_dir / f"{table}.parquet"
            if path.is_file():
                count(data_prefix, add_file(zf, path, f"{data_prefix}/{table}.parquet"))
            else:
                missing.append(f"{args.data_dir}/{table}.parquet")

        # 5) Optional raw-data samples
        if RAW_SAMPLES_DIR.is_dir() and any(RAW_SAMPLES_DIR.iterdir()):
            for path in sorted(RAW_SAMPLES_DIR.rglob("*")):
                if path.is_file() and not matches(path.name, CLUTTER):
                    count("data/raw_samples", add_file(
                        zf, path, f"data/raw_samples/{path.relative_to(RAW_SAMPLES_DIR).as_posix()}"))
        else:
            notes.append("optional data/export/raw_samples/ not present: no raw-data samples in the zip")

    # Content list and size
    print(f"\nWrote {OUT_PATH.relative_to(ROOT)}")
    print(f"\n{'Folder in zip':28s} {'files':>6s} {'MB (uncompressed)':>18s}")
    for group, (files, size) in sorted(summary.items()):
        print(f"  {group:26s} {files:>6d} {size / 1e6:>18.2f}")
    print(f"\nZip size: {OUT_PATH.stat().st_size / 1e6:.1f} MB")

    # Row-count check against the manifest (only possible if the manifest exists)
    if manifest_path.is_file():
        missing += check_zip(OUT_PATH, data_prefix, read_manifest(manifest_path))

    for note in notes:
        print(f"NOTE: {note}")
    if missing:
        print("\nMISSING / PROBLEMS (the zip is NOT complete):")
        for item in missing:
            print(f"  - {item}")
        return 1
    print("\nAll expected items present, row counts match the manifest.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
