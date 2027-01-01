# Maxim legal documents — change tracking

Daily snapshots of Maxim's public legal texts, so changes to the terms
entrants agree to are visible and dated instead of silently replaced.

Related analysis: [Legal and ethical implications](../docs/legal-and-ethics.md)
and [Legitimacy assessment](../docs/legitimacy.md), which cross-link here.

## Source

The real source is **https://photography.maxim.com/terms** — one page
containing the Site Terms, Privacy Policy, and Official Rules (page
states "Last Updated: Dec 31, 2026" as of the 2027-01-01 capture).
The `/profile/tos`, `/profile/official-rules`, and
`/profile/privacy-policy` URLs are JavaScript shells that return only
a "Loading..." placeholder to a plain fetch; an initial capture
attempt against them produced bogus identical snapshots, which were
deleted before ever being committed. They are not used.

## Documents tracked

| Document | Section of https://photography.maxim.com/terms | Snapshots |
|---|---|---|
| Site Terms (Terms of Service) | first section | `snapshots/site-terms/` |
| Privacy Policy | middle section | `snapshots/privacy-policy/` |
| Official Rules | final section | `snapshots/official-rules/` |

## Key clauses (2027-01-01 capture)

Summary of the operative text in the snapshots below — read the
snapshots for exact wording; this is not legal advice.

- **Photo/content license:** entrants grant an "unlimited, worldwide,
  irrevocable, perpetual, royalty-free, fully paid-up, subliscensable"
  [sic] license. This is far broader than the earlier bot answer
  ("marketing/promotion license") suggested.
- **Self-voting forbidden:** votes obtained through self-voting,
  compensating others to vote, or impersonation are illicit/cheated
  votes; Media Votes cast using a competitor's own financial means
  are Cheated Votes.
- **Votes cannot be purchased:** the rules state votes cannot be
  purchased and purchasing votes results in disqualification; extra
  votes are framed as **Media Votes** earned by acquiring media
  (e.g. magazine issues) featuring a competitor.
- **Sales final:** "All Magazine sales are final"; no refunds based
  on an entrant's performance, disqualification, or account deletion,
  with only a narrow refund exception; chargebacks can forfeit
  associated Media Votes and may lead to disqualification, and the
  sponsor reserves the right to pursue chargeback litigation.
- **Winner verification:** an entrant is not officially a winner
  until eligibility and claim forms are verified; validated winners
  receive formal written notice; the sponsor may disqualify a
  potential winner who is ineligible or violated the rules.
- **Eligibility:** participants/voters must be at least 18 (and of
  majority age in their jurisdiction); competitions are for the
  US 50 states + DC and Canada excluding Quebec.

## How it works

`scripts/check_legal_docs.py` fetches https://photography.maxim.com/terms
once (no login, no cookies), normalizes the visible text, splits it
into the three sections at stable anchor phrases (falling back to a
single `snapshots/terms/` snapshot if the anchors disappear), and
computes each section's SHA-256. A new dated snapshot
`snapshots/<doc>/YYYY-MM-DD.md` is written **only when the hash
changes**; unchanged documents produce no file. Each snapshot records
its source URL, check time (America/New_York), and hash. A
suspiciously short fetch (JS shell) is refused rather than archived.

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
| 2027-01-01 | all three | Tracking set up against /profile/* URLs; fetch blocked in setup environment, initial capture pending (logged, not fabricated) | — |
| 2027-01-01 | all three | Source corrected to https://photography.maxim.com/terms (Last Updated Dec 31, 2026); bogus local "Loading..." snapshots deleted uncommitted; initial capture split into Site Terms / Privacy Policy / Official Rules | `snapshots/site-terms/2027-01-01.md`, `snapshots/privacy-policy/2027-01-01.md`, `snapshots/official-rules/2027-01-01.md` |
