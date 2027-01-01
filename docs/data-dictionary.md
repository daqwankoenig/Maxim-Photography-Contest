# Data dictionary

Column definitions for the machine-readable archive in [`data/`](../data/README.md).
The CSV files are the source of truth; [`data/json/`](../data/json/manifest.json)
holds generated JSON exports of the same rows.

Regenerate the JSON after any CSV change:

```bash
python3 scripts/export_json.py
```

Export rules: one JSON array of row objects per CSV, keys in CSV column
order; empty cells become `null`; `rank`, `final_rank`, and
`final_placement` become JSON numbers; every other value is preserved as
the exact recorded string (including dates — see formats below).
`data/json/manifest.json` records generation time (America/New_York),
row counts, columns, and the SHA-256 of each source CSV.

## Conventions (all files)

- **Times** are America/New_York. `checked_at_et` is `YYYY-MM-DD HH:MM`
  (some early rows are date-only `YYYY-MM-DD`); other date columns are
  `YYYY-MM-DD` unless a time/`ET` suffix is shown in the value itself.
- **Unknown stays blank/`null`** or the literal string `Unknown` where the
  column records a checked-and-unknown fact. Blank never means zero.
- **`competition_id`** is a stable slug: `paradise-in-frame`, `flash`,
  `contrast`, `passport`, `focus`.
- **`contestant`** is the Maxim leaderboard display name. It does not
  claim a real-world identity. **`profile_id`** is the public ID in the
  profile URL `https://photography.maxim.com/t/<profile_id>`.
- **`confidence`** grades evidence (Confirmed, Exact-handle likely,
  Name-match possible, Weak, No candidate found, Failed-blocked — see
  [README](../README.md#how-to-read-this-repo)).
- **Append-only:** snapshots are never edited; a correction is a new row
  whose `supersedes` names the `snapshot_id` it replaces.
- **Not recorded:** absolute vote totals (not published by Maxim),
  vote-gap values, personal emails/phones, or precise locations.

## Coverage (as of 2027-01-01 export)

| File | Rows | Coverage |
|---|---:|---|
| `competitions.csv` | 5 | All five known competitions; Passport/Focus dates partly Unknown |
| `participants.csv` | 293 | Known public profiles across Paradise/Flash/Contrast; none yet for Passport/Focus |
| `snapshots.csv` | 342 | 21 snapshot checks, 2026-12-30 to 2027-01-01, 3 competitions, 12 tracked pools in latest capture; other parallel pools may exist |
| `round_results.csv` | 0 | Schema only — filled when rounds close |
| `final_results.csv` | 0 | Schema only — filled when competitions end |
| `winners.csv` | 3 | "No winner announced" checks; Passport/Focus rows not yet added |

## `competitions.csv` — one row per competition

| Column | Type | Meaning |
|---|---|---|
| `competition_id` | string (slug) | Stable identifier used across files |
| `name` | string | Display name |
| `brand_partner` | string | Partner brand, or `Unknown` |
| `prize_advertised` | string | Advertised prize as listed, discrepancies noted inline |
| `status` | string | e.g. `running` |
| `registration_start` / `registration_end` | string datetime ET | Registration window; `Unknown` if undocumented |
| `expected_end` | string date | Expected promotion end, or `Unknown` |
| `winner` | string | Grand-prize winner display name; blank until announced |
| `winner_announced_date` | string date | Scheduled/actual announcement; `Unknown` if undocumented |
| `source` | string URL | Official page the row rests on |
| `checked_at_et` | string date | When last checked |
| `notes` | string | Evidence notes, date provenance, discrepancies |

## `participants.csv` — one row per known public profile

| Column | Type | Meaning |
|---|---|---|
| `contestant` | string | Leaderboard display name |
| `profile_id` | string | Public Maxim profile ID (unique key) |
| `profile_url` | string URL | Public profile link |
| `competitions` | string | Semicolon-separated `competition_id` list the profile was seen in |
| `first_seen` / `last_seen` | string date | First/latest snapshot date containing this profile |
| `notes` | string | Standard identity disclaimer |

## `snapshots.csv` — append-only leaderboard observations

One row per contestant per check (long format).

| Column | Type | Meaning |
|---|---|---|
| `snapshot_id` | string | Check identifier; rows sharing it are one leaderboard capture |
| `checked_at_et` | string datetime | When the leaderboard was observed |
| `competition_id` | string (slug) | Competition |
| `round` | string | Round name as shown (e.g. `Entry Round Finals`) |
| `pool` | string | Neutral pool label (`group-1`…, `round-2`); ranks are only comparable within one pool |
| `rank` | integer | Rank within round+pool at check time |
| `contestant` / `profile_id` / `profile_url` | string | Display name and public profile |
| `cutoff` | string | Advancement cutoff label if known (e.g. `top-5`); blank if unknown |
| `source` | string | Where observed (public leaderboard/profile payload) |
| `confidence` | string | Evidence grade |
| `notes` | string | Partial-capture labels, listed-vs-stated size discrepancies |
| `supersedes` | string | `snapshot_id` this row corrects; blank normally |

## `round_results.csv` — final outcome per round/pool (schema only)

| Column | Type | Meaning |
|---|---|---|
| `competition_id` / `round` / `pool` | string | Round instance |
| `contestant` | string | Display name |
| `final_rank` | integer | Rank when the round closed |
| `advanced_to` | string | Next round reached; blank if eliminated |
| `eliminated` | string | Elimination marker/round; blank if advanced |
| `round_ended_et` | string datetime | Round close time |
| `source` / `checked_at_et` / `confidence` / `notes` / `supersedes` | string | As above |

## `final_results.csv` — end-of-competition placements (schema only)

| Column | Type | Meaning |
|---|---|---|
| `competition_id` | string (slug) | Competition |
| `contestant` / `profile_id` / `profile_url` | string | Display name and public profile |
| `final_placement` | integer | Overall placement once known |
| `furthest_round` / `eliminated_round` | string | Deepest round reached / round eliminated in |
| `prize_won` | string | Prize actually received, with evidence in `notes` |
| `source` / `checked_at_et` / `confidence` / `notes` / `supersedes` | string | As above |

## `winners.csv` — grand-prize winners and fulfillment

| Column | Type | Meaning |
|---|---|---|
| `competition_id` | string (slug) | Competition |
| `winner` / `profile_id` / `profile_url` | string | Winner; blank until officially announced |
| `announced_date` | string date | Announcement date |
| `prize` | string | Prize as announced |
| `prize_fulfilled` | string | `Unknown` until delivery is evidenced |
| `fulfillment_evidence` | string | Source showing prize was delivered |
| `source` / `checked_at_et` / `confidence` / `notes` | string | As above; current rows record "no winner announced" checks |

A winner is recorded only from an official Maxim source. See
[Participants & standings data](participants.md) for coverage and privacy
rules, and [Methodology](methodology.md) for evidence standards.
