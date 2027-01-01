# Maxim Photography Contest

Independent, evidence-graded research documenting how Maxim's photography competitions work — and, over time, whether they deliver what they advertise.

**Status as of January 1, 2027:** Paradise in Frame, Contrast, Flash, Maxim Passport, and Focus were all still running, with no Maxim photography grand-prize winner found yet. This repository tracks the system as results come in.

## Purpose

Maxim's photography competitions (Paradise in Frame, Flash, Contrast, Passport, Focus) are new, vote-driven, and thinly documented in public. Entrants reasonably ask: Is this real? How does advancement actually work? Who are the judges? Has anyone won? What happens to my photos?

This repo collects **confirmed information** — dated, sourced, and graded by confidence — so anyone can check the platform against its own claims over time. It is maintained by an entrant (competing as **igzakt** in Paradise in Frame) with research assistance, from public sources only.

## How to read this repo

Every factual claim carries, where feasible, a **value, source, date/time checked (America/New_York), and confidence grade**:

| Grade | Meaning |
|---|---|
| **Confirmed** | Official source, or a person's own public link/statement tying the account/fact to the contest |
| **Exact-handle likely** | Handle exactly matches the contest display name; no official cross-link found |
| **Name-match possible** | Same name and plausible context; identity **not** established |
| **Weak** | A lead only; do not rely on it |
| **No candidate found** | Searches stated found nothing — not proof of absence |
| **Failed-blocked** | The check itself failed (login wall, fetch error); logged as failed, never as absence |

**Unknown stays Unknown.** Possible matches are never presented as confirmed identities. Snapshots are append-only; corrections are new dated entries, not edits to history. Discrepancies between sources are preserved, not averaged away.

## Index

### Competitions

One page per competition — prize, dates, tracked pools, and unknowns:

- [Paradise in Frame — competition page](docs/paradise-in-frame.md) — prize, judges summary, tracked pools, unknowns
- [Flash — competition page](docs/flash.md) — prize, dates, tracked pools, unknowns
- [Contrast — competition page](docs/contrast.md) — prize, dates, tracked pools, unknowns
- [Passport — competition page](docs/passport.md) — prize, status, unknowns (no confirmed standings yet)
- [Focus — competition page](docs/focus.md) — prize, status, unknowns (no confirmed standings yet)

### Research

- [How it works](docs/how-it-works.md) — competitions, rounds, voting, paid votes, parallel pools, gaps, prizes, dates
- [Legitimacy assessment](docs/legitimacy.md) — evidence for and against, dated verdict
- [Legal & ethics](docs/legal-and-ethics.md) — contest law, disclosure, photo rights, ethics framework, options for entrants (not legal advice)
- [Judges](docs/judges.md) — panels by competition, individual judge pages with confirmed social/website links
- [Judges & brands](docs/judges-and-brands.md) — verified judges, Maxim, Maxim Next, IVY Swimwear
- [Timeline](docs/timeline.md) — dated research log
- [Community reports](docs/community-reports.md) — entrant/voter allegations and counter-reports, labeled as such
- [Unknowns & open questions](docs/unknowns-and-questions.md)

### Reference

- [Participants & standings data](docs/participants.md) — how participants/snapshots data works, coverage, privacy rules
- [Historical results](docs/history.md) — machine-readable archive in `data/`: snapshots, round results, final placements, winners
- [Data dictionary](docs/data-dictionary.md) — columns, types, coverage, and JSON exports in `data/json/` (`python3 scripts/export_json.py`)
- [Methodology](docs/methodology.md) — evidence standards and privacy rules
- [Research tools](research/research-snippet.md) — read-only payload research snippet and safety notes
- [MCP server](mcp/README.md) — query standings, dates, judges, and winner status from Claude Desktop, Cursor, or any MCP client (read-only, stdlib only)

### Contributing

- [Contributing](CONTRIBUTING.md) — how to collaborate, evidence and privacy standards
- [Repository workflow](docs/repository-workflow.md) — branch, pull request, checks, merge, verify

## Daily standings PDF

Each daily GitHub Release carries a bundled standings PDF plus a separate
PDF per competition with confirmed standings, so readers can download only
the competition they want:

- `standings-YYYY-MM-DD.pdf` — all competitions
- `standings-YYYY-MM-DD-paradise-in-frame.pdf`
- `standings-YYYY-MM-DD-flash.pdf`
- `standings-YYYY-MM-DD-contrast.pdf`
- (Passport/Focus files appear once confirmed standings exist)

Each competition opens with a "Pool leaders" podium infographic showing
1st, 2nd, and 3rd in every pool, followed by full listed standings for
every tracked pool, including ranks outside the top 10: rank, contestant,
and a clickable public profile link. Generate
them with the standard-library-only script — no pip installs:

```bash
python3 scripts/generate_daily_standings_pdf.py            # today (ET), releases/
python3 scripts/generate_daily_standings_pdf.py --date 2027-01-01 --output-dir releases
```

Absolute vote totals are **not published** by Maxim, and vote gaps are not
included in the PDFs.

## Standings dashboard

The same confirmed standings as a searchable web page — pool leaders plus
full standings with contestant search and competition filter:
[daqwankoenig.github.io/Maxim-Photography-Contest](https://daqwankoenig.github.io/Maxim-Photography-Contest/)
(GitHub Pages, served from `docs/`). Machine-readable data:
[`docs/standings.json`](docs/standings.json). Regenerate both after a new
snapshot capture:

```bash
python3 scripts/build_dashboard.py
```

## Disclaimer

This is **independent research, not affiliated with, endorsed by, or sponsored by Maxim, Maxim Next, or IVY Swimwear**. Contest details change; judges are listed by Maxim as "subject to change." Standings are dated snapshots. Nothing here is legal or financial advice. Corrections with sources are welcome — see [CONTRIBUTING.md](CONTRIBUTING.md).

## License

Documentation and research content: [Creative Commons Attribution 4.0
International (CC BY 4.0)](LICENSE) — share and adapt with credit and a note
of changes. Code (including the research snippet): [MIT](LICENSE-CODE).
