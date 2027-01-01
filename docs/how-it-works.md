# How Maxim's photography competitions work

Checked December 30, 2026 – January 1, 2027 (EST), from official contest pages, public profiles, entrant screenshots, and public posts. Grades per the [README](../README.md).

## The competitions

Maxim runs several photography competitions concurrently, alongside its longer-running model competitions (Cover Girl, Centerfold, Radiance, etc. — a separate category with named past winners).

| Competition | Advertised grand prize (as checked) | Status Dec 30, 2026–Jan 1, 2027 |
|---|---|---|
| **Paradise in Frame** (IVY Swimwear) | $20,000 professional contract, IVY Swimwear photoshoot, portfolio package, 1-on-1 masterclass, Bali trip for two | Running; no winner announced |
| **Flash** | $20,000 + Italy trip (billed by Maxim as its "first ever photographer competition") | Running; no winner announced |
| **Contrast** | $15,000 + Paris trip + camera gear + Maxim feature (black-and-white) | Running; no winner announced |
| **Passport** | $15,000 + travel assignments (Fiji/London/Dubai as advertised) | Running; no winner announced |
| **Focus** | $25,000 freelance contract + Iceland/Reykjavik travel assignment (found Jan 1, 2027) | Page live; registration status Unknown; no winner announced |

Sources: maxim-competitions.com competition pages, checked Dec 30, 2026–Jan 1, 2027. Passport and Focus were not listed on the photography overview page when checked Jan 1, 2027. Prize figures vary between banners/pages in some cases — see [Legitimacy](legitimacy.md) and [Unknowns](unknowns-and-questions.md).

Entrants commonly compete in several of these at once; a single public profile can show standings in Paradise, Flash, and Contrast simultaneously (observed Dec 30, 2026 – Jan 1, 2027).

## Competition dates

Official landing pages publish **no dates** (checked Jan 1, 2027). The dates below come from competition objects in the page data Maxim's server sent an entrant's browser, captured Jan 1, 2027 (`registrationStart`, `registrationEnd`, `winnerAnnouncedDate`), converted to America/New_York. **Confidence: high for the payload values; medium that the fields mean exactly their names and will not change.** Flash dates are corroborated by an entrant's rules screenshot; Paradise's April 10, 2027 end matches an entrant app recording.

| Competition | Registration start | Registration close | Winner announced |
|---|---|---|---|
| Paradise in Frame | Nov 18, 2026, 9:00 PM ET | Apr 10, 2027, 9:00 PM ET | Aug 1, 2027 |
| Flash | Aug 24, 2026, 9:00 PM ET | Jan 10, 2027, 9:00 PM ET | Apr 22, 2027 |
| Contrast | Oct 23, 2026, 9:00 PM ET | Mar 14, 2027, 9:00 PM ET | Jul 4, 2027 |
| Passport | Unknown | Unknown | Unknown |
| Focus | Unknown | Unknown | Unknown |

Winner announcement falls months after registration close in every dated case — registration close is **not** the winner date. Voting start dates are Unknown; rounds were already running by December 2026. Passport and Focus were absent from the payload, so their dates remain Unknown. Machine-readable version: [`data/competitions.csv`](../data/competitions.csv).

## Round structure (Paradise in Frame)

From an entrant's rounds-screen screenshot shared Dec 30, 2026:

**Top 20 → Top 15 → Top 10 → Entry Round Finals → Entry Round Victory Lap → Quarterfinals → Semi-Finals → Finals → Championship Interview**

- Wild-card rounds (Quarterfinals / Semi-Final / Finals Wild Card, plus a Round 2 path) let losers fight back in, stretching the contest over months.
- Entry Round Finals: top 5 advance to Entry Round Victory Lap (observed Dec 30–31, 2026).
- A public "see all rounds" dialog observed Dec 31, 2026 listed a simplified sequence with dates (Entry Round Finals Dec 31, 2026–Jan 6, 2027; Round 2 Jan 7–13; Round 3 Jan 14–20; Finals Jan 21–27) that does not fully match the detailed roadmap. **Discrepancy unresolved.**
- An entrant's screen recording of the Maxim Photographers app listed Paradise in Frame ending **April 10, 2027**, winner announcement on/after that date. No exact public announcement date was found. Grade: single-source, medium confidence.

## Parallel pools

Paradise in Frame does **not** run as one leaderboard. Multiple groups compete at the same stage in parallel (confirmed Jan 1, 2027): one Entry Round Finals group, a separate Round 2 pool, another Entry Round Finals group, and a Top 15 group were all live simultaneously, each with its own rankings. How and when pools merge in later rounds is **Unknown**.

Related display anomaly: profiles have said "2nd out of 15" while the leaderboard listed 25 ranked contestants plus a pending placeholder (observed repeatedly Dec 30–31, 2026). Unexplained by Maxim publicly.

## Voting

- Everything before the Championship Interview is decided by **public voting**, not portfolio judging.
- **Free daily votes** exist. Supporters can also **buy extra votes**, bundled with Maxim NEXT digital issues (about $10 for an issue granting extra votes, larger bundles available; checked Dec 30, 2026).
- Intermediate "Winner Prize Boxes" mainly award Extra Life Points and Award Votes rather than money.
- Maxim's FAQ lists **self-voting** and **paying others to vote** as disqualifying (checked Dec 30, 2026).
- Eligibility observed in public payload data (Jan 1, 2027): US (50 states + DC) and Canada excluding Quebec, 18+. Verify against current official rules before relying on this.
- Vote counts reportedly reset when new groups form (per Maxim competition FAQ, Dec 30, 2026).

## Vote totals, gaps, and Hot Streak

- **Absolute vote totals are not publicly displayed.** Leaderboards show rank and name; a profile shows only how many votes the *viewing account* has cast. Verified Dec 30–31, 2026 across the top 10 of one pool.
- The page data sent to the browser does contain an **adjacent-rank gap** field (`voteGapToAdjacentRank`). Extracted read-only on Jan 1, 2027 — see the [gap map](paradise-in-frame.md#vote-gap-map-january-1-2027) and the [research snippet](../research/research-snippet.md). Gaps are relative differences, not totals; no absolute total for any contestant was found in the payload (`totalVotesCount` was null in sampled entries).
- **Hot Streak** fire icons are qualitative momentum only, not vote counts.
- Vote types observed in payload data: Free, Credit, Paid, with multiplier/boost fields. A challenge observed Jan 1, 2027: earn 10 public votes in 3 days to receive 15 award votes (fraudulent votes excluded).

## Judging

Public votes decide the opening rounds; **judges interview finalists and select the winner** at the Championship Interview stage. The Paradise in Frame panel (subject to change) is documented in [Judges & brands](judges-and-brands.md). Judging criteria beyond the judges' public quotes are **Unknown**; no scoring rubric was found publicly as of Jan 1, 2027.

## Photo rights

The full official rules text was **not retrieved** as of Jan 1, 2027. The only statement found was a Maxim AI-agent bot answer pasted by a commenter on Jan 1, 2027: entrants maintain ownership/copyright; submitting grants Maxim a license to use content in marketing/promotion without extra pay; not being selected does not change ownership. Grade: **medium confidence — bot answer via commenter, not official rules text.** Verify in the official rules before uploading valuable commercial work.
