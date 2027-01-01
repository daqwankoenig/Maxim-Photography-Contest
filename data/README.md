# Historical results archive

Machine-readable record of Maxim photography competitions over time, so that
when a competition ends we can answer: **where did everyone land?**

## Files

| File | What it holds |
|---|---|
| `competitions.csv` | One row per competition: prize advertised, status, expected end, winner |
| `participants.csv` | One row per known contestant profile (display name + public Maxim profile) |
| `snapshots.csv` | Append-only dated leaderboard observations (long format: one row per contestant per check) |
| `round_results.csv` | Final outcome of a round/pool per contestant: final rank, advanced to, eliminated |
| `final_results.csv` | End-of-competition placement for every contestant, once known |
| `winners.csv` | Grand-prize winners and prize-fulfillment evidence (or "none announced" checks) |

JSON exports of every CSV live in `json/` (regenerate with
`python3 scripts/export_json.py` after any CSV change; see the
[data dictionary](../docs/data-dictionary.md) for columns and types).

## Lifecycle

1. **While running:** add rows to `snapshots.csv` for each dated check. Never
   edit old rows; a correction is a new row with `supersedes` naming the
   snapshot it replaces.
2. **When a round closes:** add `round_results.csv` rows with each
   contestant's final rank in that round/pool and where they advanced (or
   that they were eliminated).
3. **When a competition ends:** fill `final_results.csv` with every known
   contestant's final placement and furthest round, update
   `competitions.csv` status/winner, and add the `winners.csv` row with
   fulfillment evidence when it exists. A winner is recorded only from an
   official Maxim source.
4. **Unknown stays blank/Unknown.** Partial snapshots are labeled partial in
   `notes`; do not backfill ranks that were not observed.

## Conventions

- Times are America/New_York (`checked_at_et`), `YYYY-MM-DD HH:MM`.
- `rank` is within the named round and pool. Parallel pools are separate
  `pool` values; ranks across pools are not comparable.
- Absolute vote totals are Unknown unless an official source publishes
  them; vote-gap values are not published in this archive.
- Contestant names are Maxim leaderboard display names. A row does not claim
  a real-world identity.
- Public information only: no personal emails, phones, or precise locations.

## Answering "where did everyone land?"

```bash
# Final placements for a competition
grep '^paradise-in-frame,' data/final_results.csv

# One contestant's full history
grep -i '<display-name>' data/snapshots.csv data/round_results.csv data/final_results.csv

# Validate the archive before opening a PR
python3 scripts/validate_data.py
```

Data is licensed CC BY 4.0 (see ../LICENSE); the validator script is MIT
(see ../LICENSE-CODE).
