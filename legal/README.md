# Maxim legal documents — change tracking

Daily snapshots of Maxim's public legal texts, so changes to the terms
entrants agree to are visible and dated instead of silently replaced.

## Documents tracked

| Document | Source | Snapshots |
|---|---|---|
| Terms of Service | https://photography.maxim.com/profile/tos?fid=FVQNUSLC | `snapshots/tos/` |
| Official Rules | https://photography.maxim.com/profile/official-rules?fid=FVQNUSLC | `snapshots/official-rules/` |
| Privacy Policy | https://photography.maxim.com/profile/privacy-policy?fid=FVQNUSLC | `snapshots/privacy-policy/` |

## How it works

`scripts/check_legal_docs.py` fetches each public page (no login, no
cookies), normalizes the visible text, and computes its SHA-256. A new
dated snapshot `snapshots/<doc>/YYYY-MM-DD.md` is written **only when
the hash changes**; unchanged documents produce no file. Each snapshot
records its source URL, check time (America/New_York), and hash.

Run manually:

```bash
python3 scripts/check_legal_docs.py            # write on change
python3 scripts/check_legal_docs.py --dry-run  # compare only
```

A failed fetch is logged and writes nothing — a missing snapshot means
"not captured", never "unchanged". HTTP 429 is a hard stop.

## Copyright / attribution

The snapshot texts are Maxim's own legal documents (© Maxim / its
operator), reproduced verbatim with source attribution for
change-tracking and research. They are not altered, and this
repository's CC BY / MIT licenses do **not** apply to them.

## Change log

| Date (ET) | Document | Change | Snapshot |
|---|---|---|---|
| 2027-01-01 | all three | Tracking set up; initial capture pending first successful script run (fetch was blocked in the setup environment — logged, not fabricated) | — |
