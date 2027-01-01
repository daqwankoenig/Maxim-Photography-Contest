#!/usr/bin/env python3
"""Validate the historical-results CSV archive. MIT licensed (LICENSE-CODE)."""
import csv, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EXPECTED = {
    "data/competitions.csv": ["competition_id","name","brand_partner","prize_advertised","status","registration_start","registration_end","expected_end","winner","winner_announced_date","source","checked_at_et","notes"],
    "data/participants.csv": ["contestant","profile_id","profile_url","competitions","first_seen","last_seen","notes"],
    "data/snapshots.csv": ["snapshot_id","checked_at_et","competition_id","round","pool","rank","contestant","profile_id","profile_url","gap_to_rank_above","votes_behind_first","cutoff","source","confidence","notes","supersedes"],
    "data/round_results.csv": ["competition_id","round","pool","contestant","final_rank","advanced_to","eliminated","round_ended_et","source","checked_at_et","confidence","notes","supersedes"],
    "data/final_results.csv": ["competition_id","contestant","profile_id","profile_url","final_placement","furthest_round","eliminated_round","prize_won","source","checked_at_et","confidence","notes","supersedes"],
    "data/winners.csv": ["competition_id","winner","profile_id","profile_url","announced_date","prize","prize_fulfilled","fulfillment_evidence","source","checked_at_et","confidence","notes"],
}
EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+")
PHONE = re.compile(r"(?<!\d)(?:\+?1[-. ]?)?\(?\d{3}\)?[-. ]\d{3}[-. ]\d{4}(?!\d)")
errors = []

for rel, header in EXPECTED.items():
    path = ROOT / rel
    if not path.exists():
        errors.append(f"{rel}: missing"); continue
    with path.open(newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        if reader.fieldnames != header:
            errors.append(f"{rel}: header mismatch {reader.fieldnames}")
            continue
        rows = list(reader)
    for n, row in enumerate(rows, start=2):
        for value in row.values():
            if value and (EMAIL.search(value) or PHONE.search(value)):
                errors.append(f"{rel}:{n}: possible private contact data")
    if rel.endswith("snapshots.csv"):
        seen = set()
        for n, row in enumerate(rows, start=2):
            key = (row["snapshot_id"], row["rank"])
            if key in seen:
                errors.append(f"{rel}:{n}: duplicate snapshot/rank {key}")
            seen.add(key)
            if not row["rank"].isdigit() or int(row["rank"]) < 1:
                errors.append(f"{rel}:{n}: rank must be a positive integer")
            for field in ("gap_to_rank_above", "votes_behind_first"):
                if row[field] and not row[field].isdigit():
                    errors.append(f"{rel}:{n}: {field} must be a non-negative integer or blank")
    print(f"{rel}: {len(rows)} rows")

if errors:
    print("\n".join("ERROR: " + e for e in errors)); sys.exit(1)
print("Data archive OK")
