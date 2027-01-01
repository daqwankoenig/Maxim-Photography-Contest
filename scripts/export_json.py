#!/usr/bin/env python3
"""Export data/*.csv to data/json/*.json. MIT licensed (LICENSE-CODE).

Pure standard library. Empty CSV cells become JSON null; known integer
columns become JSON numbers; all other values are preserved as strings
exactly as recorded (dates/times stay in their documented ET formats).
Also writes data/json/manifest.json with row counts and SHA-256 of each
source CSV so consumers can tell which snapshot an export came from.
"""
import argparse
import csv
import hashlib
import json
import sys
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parent.parent
INT_COLUMNS = {"rank", "final_rank", "final_placement"}


def convert(column, value):
    if value is None or value == "":
        return None
    if column in INT_COLUMNS:
        try:
            return int(value)
        except ValueError:
            return value
    return value


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", default=str(ROOT / "data"))
    parser.add_argument("--output-dir", default=None,
                        help="default: <data-dir>/json")
    args = parser.parse_args()
    data_dir = Path(args.data_dir)
    output_dir = Path(args.output_dir) if args.output_dir else data_dir / "json"
    output_dir.mkdir(parents=True, exist_ok=True)

    csv_files = sorted(data_dir.glob("*.csv"))
    if not csv_files:
        print(f"No CSV files in {data_dir}", file=sys.stderr)
        return 1

    manifest = {
        "generated_at_et": datetime.now(ZoneInfo("America/New_York"))
        .strftime("%Y-%m-%d %H:%M %Z"),
        "generator": "scripts/export_json.py",
        "files": {},
    }
    for csv_path in csv_files:
        raw = csv_path.read_bytes()
        with csv_path.open(newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            rows = [
                {col: convert(col, row.get(col)) for col in reader.fieldnames}
                for row in reader
            ]
        out_path = output_dir / (csv_path.stem + ".json")
        out_path.write_text(
            json.dumps(rows, indent=2, ensure_ascii=False) + "\n",
            encoding="utf-8",
        )
        manifest["files"][out_path.name] = {
            "source": csv_path.name,
            "source_sha256": hashlib.sha256(raw).hexdigest(),
            "rows": len(rows),
            "columns": reader.fieldnames,
        }
        print(f"{csv_path.name} -> {out_path.name}: {len(rows)} rows")

    (output_dir / "manifest.json").write_text(
        json.dumps(manifest, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    print(f"manifest.json: {len(manifest['files'])} files")
    return 0


if __name__ == "__main__":
    sys.exit(main())
