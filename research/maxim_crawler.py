#!/usr/bin/env python3
"""Targeted, polite, read-only crawler for Maxim photography contest research.

Fetches only public pages Maxim sends to any visitor:
  * /profile/competitions?fid=<public profile id>  (rank blocks, dates)
  * a small list of public competition/FAQ/terms pages (title + text hash only)

Never logs in, never sends cookies/tokens, never votes or contacts anyone.
Account identifiers in payloads are never parsed or saved. Stops on HTTP 429.

Usage:
  python3 maxim_crawler.py --dry-run
  python3 maxim_crawler.py                 # tracked IDs, 2s delay
  python3 maxim_crawler.py --ids FVQNUSLC SH8YX5ZL
  python3 maxim_crawler.py --ids-file ids.txt --delay 3 --no-pages

Output: research/snapshots/crawl-YYYY-MM-DD-HHMM.json (America/New_York)
Pure standard library. See README-crawler.md for ethics/terms notes.
"""
import argparse, hashlib, json, re, sys, time, urllib.error, urllib.request
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

ET = ZoneInfo("America/New_York")
UA = "MaximContestResearch/1.0 (independent public research; read-only; contact via github.com/daqwankoenig/Maxim-Photography-Contest)"
BASE = "https://photography.maxim.com/profile/competitions?fid={id}"

TRACKED = {  # public leaderboard display name -> public profile id
    "bykanieshhh": "SH8YX5ZL", "igzakt": "FVQNUSLC", "Catrinea28": "L8GDLY99",
    "Biljana": "ALATUFKK", "Trinity": "G6QHDU7J", "Rebecca": "7QHB4QCR",
    "Heather": "RHDFU6P7", "Clayton": "5AGMDZQE", "Holley": "BDLJ5C9F",
    "Samuel": "AUK9F5EF", "NotHuman": "XXJXRD2W", "DaveSterling": "5WT75ULK",
    "MonicaAutumn": "CYAHHX7D", "Thessinite": "C43KW97Q",
}
PUBLIC_PAGES = [
    "https://maxim-competitions.com/paradise-in-frame",
    "https://maxim-competitions.com/flash",
    "https://maxim-competitions.com/contrast",
    "https://maxim-competitions.com/passport",
    "https://maxim-competitions.com/focus",
    "https://maxim-competitions.com/faq",
    "https://photography.maxim.com/terms",
]

RANK_RE = re.compile(
    r'numContestantsInRound\\?":(\d+),\\?"contestantRank\\?":(\d+),'
    r'\\?"shouldRevealRankings\\?":(true|false),\\?"isRaceWinner\\?":(true|false),'
    r'\\?"voteGapToAdjacentRank\\?":(\d+)')
DATE_RE = {k: re.compile(k + r'\\?":\\?"([^"\\]+)') for k in
           ("registrationStart", "registrationEnd", "winnerAnnouncedDate")}
# Full public leaderboard embedded per competition instance:
# "round":{"title":"Top 15","name":"Paradise in Frame Top 15",...}
# ..."noOfWinners":15,...,"roundInstanceCompetitors":[{... "profileUrlId2":..,
# "profile":{"nickname":..},"placeholder":null|{...},"rank":N}, ...]
ROUND_RE = re.compile(r'"round":\{"id":"[^"]+","title":"([^"]+)","name":"([^"]+)"')
WINNERS_RE = re.compile(r'"noOfWinners":(\d+)')
ENTRY_RE = re.compile(
    r'"profileUrlId2":"([A-Za-z0-9]+)"\},"profile":\{"nickname":"([^"]*)"\},'
    r'"placeholder":(null|\{[^}]*\}),"rank":(\d+)')
COMPETITIONS = {"Paradise in Frame": "paradise-in-frame", "Flash": "flash",
                "Contrast": "contrast", "Passport": "passport", "Focus": "focus"}


def fetch(url, timeout, rsc=False):
    headers = {"User-Agent": UA, "Accept": "text/html,*/*"}
    if rsc:
        headers["RSC"] = "1"
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=timeout) as r:  # noqa: S310 public https only
        return r.status, r.read().decode("utf-8", "replace")


def parse_leaderboards(text):
    """All full public leaderboards in a profile payload.

    Returns [{competition_id, competition, round, round_name, cutoff,
    entries:[{rank, contestant, profile_id, profile_url, eliminated}]}].
    Only public display name / profile id / rank are kept; internal
    account identifiers in the payload are never parsed or saved.
    """
    boards = []
    starts = [m.start() for m in re.finditer(r'"roundInstanceCompetitors":\[', text)]
    for i, start in enumerate(starts):
        end = starts[i + 1] if i + 1 < len(starts) else len(text)
        segment = text[start:end]
        entries = [{"rank": int(rank), "contestant": name.strip(),
                    "profile_id": pid,
                    "profile_url": f"https://photography.maxim.com/t/{pid}",
                    "eliminated": '"eliminated":true' in ph}
                   for pid, name, ph, rank in ENTRY_RE.findall(segment)]
        if not entries:
            continue
        entries.sort(key=lambda e: e["rank"])
        # Round object sits just before roundInstanceCompetitors.
        before = text[max(0, start - 8000):start]
        rounds = ROUND_RE.findall(before)
        title, round_name = rounds[-1] if rounds else (None, None)
        comp_name = next((c for c in COMPETITIONS
                          if round_name and round_name.startswith(c)), None)
        winners = WINNERS_RE.findall(before)
        boards.append({
            "competition_id": COMPETITIONS.get(comp_name),
            "competition": comp_name, "round": title,
            "round_name": round_name,
            "cutoff": int(winners[-1]) if winners else None,
            "entries": entries})
    return boards


def parse_profile(text):
    blocks = [{"num_contestants_in_round": int(a), "contestant_rank": int(b),
               "should_reveal_rankings": c == "true", "is_race_winner": d == "true",
               "vote_gap_to_adjacent_rank": int(e)}
              for a, b, c, d, e in RANK_RE.findall(text)]
    dates = {}
    for k, rx in DATE_RE.items():
        vals = sorted(set(rx.findall(text)))
        if vals:
            dates[k] = vals
    return blocks, dates


def page_fingerprint(text):
    m = re.search(r"<title[^>]*>(.*?)</title>", text, re.I | re.S)
    title = re.sub(r"\s+", " ", m.group(1)).strip()[:200] if m else None
    visible = re.sub(r"<[^>]+>", " ", text)
    visible = re.sub(r"\s+", " ", visible).strip()
    return {"title": title, "text_sha256": hashlib.sha256(visible.encode()).hexdigest(),
            "text_chars": len(visible)}


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--ids", nargs="*", help="profile IDs (replaces tracked list)")
    ap.add_argument("--ids-file", help="file with 'name id' or 'id' per line (# comments ok)")
    ap.add_argument("--delay", type=float, default=2.0, help="seconds between requests (default 2)")
    ap.add_argument("--timeout", type=float, default=20.0)
    ap.add_argument("--no-pages", action="store_true", help="skip public pages list")
    ap.add_argument("--dry-run", action="store_true", help="list URLs, fetch nothing")
    ap.add_argument("--output", help="output JSON path (default research/snapshots/crawl-<ET>.json)")
    args = ap.parse_args()

    tracked = dict(TRACKED)
    if args.ids_file:
        tracked = {}
        for line in Path(args.ids_file).read_text().splitlines():
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            parts = line.split()
            tracked[parts[0] if len(parts) > 1 else parts[0]] = parts[-1]
    if args.ids:
        tracked = {i: i for i in args.ids}

    urls = [(name, BASE.format(id=pid)) for name, pid in tracked.items()]
    pages = [] if args.no_pages else PUBLIC_PAGES
    if args.dry_run:
        print("DRY RUN — would fetch:")
        for name, url in urls:
            print(f"  profile {name}: {url}")
        for url in pages:
            print(f"  page: {url}")
        print(f"delay={args.delay}s timeout={args.timeout}s")
        return 0

    now = datetime.now(ET)
    snapshot = {"checked_at_et": now.strftime("%Y-%m-%d %H:%M %Z"),
                "tool": "research/maxim_crawler.py", "profiles": {}, "pages": {},
                "notes": "Public read-only; gaps relative, totals not published; no account IDs saved."}
    stopped = False
    for name, url in urls + [(u, u) for u in pages]:
        if stopped:
            break
        is_page = url in pages
        try:
            status, text = fetch(url, args.timeout, rsc=not is_page)
            if is_page:
                snapshot["pages"][url] = {"status": status, **page_fingerprint(text)}
                print(f"page {url} -> {status} {snapshot['pages'][url]['title']!r}")
            else:
                blocks, dates = parse_profile(text)
                boards = parse_leaderboards(text)
                snapshot["profiles"][name] = {"profile_id": tracked[name], "status": status,
                                              "rank_blocks": blocks, "dates": dates,
                                              "leaderboards": boards}
                print(f"{name}: {len(blocks)} rank block(s); leaderboards " +
                      ", ".join(f"{b['competition']}/{b['round']}={len(b['entries'])}"
                                for b in boards))
        except urllib.error.HTTPError as e:
            print(f"{name}: HTTP {e.code}", file=sys.stderr)
            (snapshot["pages"] if is_page else snapshot["profiles"])[name if not is_page else url] = \
                {"status": e.code, "error": "http_error"}
            if e.code == 429:
                print("429 rate limited — stopping, as designed.", file=sys.stderr)
                stopped = True
        except Exception as e:  # network/DNS/timeout: log honestly, continue
            print(f"{name}: FAILED {type(e).__name__}: {e}", file=sys.stderr)
            (snapshot["pages"] if is_page else snapshot["profiles"])[name if not is_page else url] = \
                {"status": None, "error": f"{type(e).__name__}: {e}"}
        time.sleep(max(0.0, args.delay))

    out = Path(args.output) if args.output else \
        Path(__file__).parent / "snapshots" / f"crawl-{now.strftime('%Y-%m-%d-%H%M')}.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(snapshot, indent=2) + "\n")
    print(f"\nSnapshot written: {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
