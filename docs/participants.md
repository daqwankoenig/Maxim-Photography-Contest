# Participants & standings data

How participant and standings data in this repo works. This repo documents
**public Maxim leaderboards only** — display names, ranks, rounds/pools, and
public profile links. It does not publish social-media identity research,
personal contact details, or locations for contestants.

## Where the data lives

- [`data/participants.csv`](../data/participants.csv) — one row per public
  Maxim profile seen on a tracked leaderboard: display name, profile ID,
  profile URL (`https://photography.maxim.com/t/<id>`), competitions seen
  in, first/last seen dates. A display name is a leaderboard label; identity
  beyond the Maxim profile is not implied.
- [`data/snapshots.csv`](../data/snapshots.csv) — append-only standings
  snapshots: checked time (America/New_York), competition, round, pool,
  rank, contestant display name, profile link, cutoff, source, confidence.
  Corrections are new dated rows, never edits to history.
- [Daily standings Releases](https://github.com/daqwankoenig/Maxim-Photography-Contest/releases)
  — bundled and per-competition PDFs generated from `snapshots.csv`, with
  pool-leader podiums and full listed standings including ranks outside the
  top 10. Absolute vote totals are not published by Maxim and are not in
  the PDFs.

## Coverage and limits

- Tracked pools are captured from public profile/leaderboard data via the
  entry profiles listed in the research tools; other parallel pools may
  exist and are not included until captured. Partial captures are labeled
  partial with counts.
- Leaderboards sometimes list more contestants than the stated group size
  (e.g. 25 listed vs "out of 10"); both figures are preserved as observed.
- Ranks move between checks; every snapshot carries its checked time.
  Standings are a record of what was public at that moment, not a final
  result. Final placements and winners, when announced, go in
  [`data/final_results.csv`](../data/final_results.csv) and
  [`data/winners.csv`](../data/winners.csv) from official sources only.

## Privacy rules

Public information only. No private personal data, no location tracking, no
contacting contestants or judges, and no presenting a possible identity
match as confirmed. See [Methodology](methodology.md) and
[CONTRIBUTING](../CONTRIBUTING.md).
