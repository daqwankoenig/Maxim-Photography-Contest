# Targeted crawler — `maxim_crawler.py`

A polite, read-only snapshot tool for the public data Maxim sends any visitor's
browser. It does **not** mirror the site: photography.maxim.com is a dynamic app,
and the useful research data (rank, adjacent vote gap, competition dates) lives
in the profile payload, not in static HTML.

## Usage

```bash
python3 research/maxim_crawler.py --dry-run        # list URLs, fetch nothing
python3 research/maxim_crawler.py                  # tracked contestants + public pages
python3 research/maxim_crawler.py --ids FVQNUSLC SH8YX5ZL
python3 research/maxim_crawler.py --ids-file ids.txt --delay 3 --no-pages
```

- Default tracked IDs: the Paradise Entry Round Finals top 10 pool plus
  Not Human, Dave Sterling, Monica Autumn, Thessinite (public leaderboard IDs).
- `--ids-file`: one `name id` (or just `id`) per line, `#` comments allowed.
- Output: `research/snapshots/crawl-YYYY-MM-DD-HHMM.json` (America/New_York)
  with rank blocks (`contestant_rank`, `num_contestants_in_round`,
  `vote_gap_to_adjacent_rank`, `should_reveal_rankings`), any
  `registrationStart`/`registrationEnd`/`winnerAnnouncedDate` values, and for
  public pages only a title + SHA-256 of visible text (change detection, no
  content dump).

## Ethics and limits

- **Public information only, read-only.** No login, no cookies, no tokens, no
  HAR files. It never votes, messages, or contacts anyone.
- **Account identifiers are never parsed or saved**, even though payloads
  contain them. Share only the JSON snapshot.
- **Polite pace:** 2-second default delay, identifying User-Agent, hard stop on
  HTTP 429. Do not lower the delay to hammer the site; respect Maxim's terms.
- Gaps are relative differences between adjacent ranks, **not vote totals**
  (totals are not published). A contestant in several competitions returns
  several rank blocks; match by round size/rank. `should_reveal_rankings:
  false` = hidden round.
- Failed fetches are recorded as errors in the snapshot — never treated as
  absence of data.

## Sending a snapshot

Run the crawler, then send the JSON file (or paste its contents) to Daqwan /
Muse, or open a pull request adding it under `research/snapshots/`. Note the
date/time you ran it; snapshots are append-only and corrections are new files.
