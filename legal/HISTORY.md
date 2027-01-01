# Historical legal database

Wayback Machine history of Maxim's legal texts, retrieved 2027-01-01
(America/New_York) at a slow rate with an identifying user-agent.
Texts are Maxim's, reproduced verbatim with attribution for
change-tracking/research; repository licenses do not apply.

## photography.maxim.com/terms — complete known history

CDX query `photography.maxim.com/terms*` (collapse=digest) returned
exactly **2 captures**:

| Capture (UTC) | Archive | Site Terms | Privacy | Official Rules |
|---|---|---|---|---|
| 2026-08-09 10:19:19 | https://web.archive.org/web/20260809101919/https://photography.maxim.com/terms | [2026-08-09](snapshots/site-terms/2026-08-09.md) 28,493 chars | [2026-08-09](snapshots/privacy-policy/2026-08-09.md) 46,857 | [2026-08-09](snapshots/official-rules/2026-08-09.md) 84,474 |
| 2026-10-13 11:11:42 | https://web.archive.org/web/20261013111142/https://photography.maxim.com/terms | [2026-10-13](snapshots/site-terms/2026-10-13.md) 34,779 | [2026-10-13](snapshots/privacy-policy/2026-10-13.md) 48,497 | [2026-10-13](snapshots/official-rules/2026-10-13.md) 96,295 |
| 2027-01-01 (live) | https://photography.maxim.com/terms | [2027-01-01](snapshots/site-terms/2027-01-01.md) | [2027-01-01](snapshots/privacy-policy/2027-01-01.md) | [2027-01-01](snapshots/official-rules/2027-01-01.md) |

## What changed

- **2026-08-09 → 2026-10-13: major rewrite/expansion.** Official
  Rules grew 84,474 → 96,295 normalized chars (line similarity only
  ~0.17, i.e. heavily restructured, not just appended); Site Terms
  28,493 → 34,779 (~0.82 similarity); Privacy 46,857 → 48,497
  (~0.95). The irrevocable-license language is already present in
  the August capture.
- **2026-10-13 → 2027-01-01: essentially unchanged.** Site Terms and
  Official Rules normalized hashes are **identical** to the October
  capture. Privacy differs only by removal of a trailing
  Privacy-Officer contact block with blank address/email fields.
  Note the live page states "Last Updated: Dec 31, 2026" even though
  the operative Site Terms/Official Rules text matches October —
  the stated update date does not by itself prove a substantive
  change.

## Other domains checked

- `maxim.com/privacy*`: hundreds of captures back to 2004
  (maxim.com/privacy, /privacy-policy) — magazine-site privacy
  history, not competition rules; not mirrored here, index only.
  Sample earliest: 2004-01-06, 2014-10-21 onward /privacy-policy.
- `maxim.com/terms*`: CDX query failed (connection closed) on
  2027-01-01; logged, not retried aggressively.
- `maxim-competitions.com/*`: 92 unique captures from 2026-03-06,
  landing/competition/FAQ pages; no dedicated terms/privacy/rules
  URL found in the index — legal text lives on
  photography.maxim.com/terms.

## Method / limits

Wayback captures are sparse (2 for the competition terms): changes
between captures cannot be dated more precisely than the capture
interval. Normalized text + SHA-256 in each snapshot header;
daily live tracking continues via `scripts/check_legal_docs.py`.
