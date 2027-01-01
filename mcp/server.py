#!/usr/bin/env python3
"""Read-only MCP server for the Maxim Photography Contest research archive.

Serves only this repository's public, sanitized data (data/*.csv and
docs/judges.md) over MCP (JSON-RPC 2.0 on stdio). Standard library only —
no pip installs. No vote totals or vote-gap values are served: Maxim does
not publish totals, and gap values are excluded from this public archive.
Unknown stays "Unknown".

Usage:  python3 mcp/server.py
Env:    MAXIM_REPO_DIR  path to a checkout of this repo (default: the
                        parent directory of this file's directory)
"""
import csv
import json
import os
import re
import sys
from pathlib import Path

SERVER_NAME = "maxim-photography-contest"
SERVER_VERSION = "1.0.0"
DEFAULT_PROTOCOL = "2025-03-26"

REPO_DIR = Path(os.environ.get(
    "MAXIM_REPO_DIR", Path(__file__).resolve().parent.parent))
DATA_DIR = REPO_DIR / "data"
DOCS_DIR = REPO_DIR / "docs"

# Defensive: never serve fields that could carry vote-gap / private data.
BLOCKED_KEY = re.compile(r"gap|token|cookie|session|email|phone", re.I)


def read_csv(name):
    path = DATA_DIR / name
    if not path.exists():
        return []
    with path.open(newline="", encoding="utf-8") as fh:
        return [{k: v for k, v in row.items() if not BLOCKED_KEY.search(k or "")}
                for row in csv.DictReader(fh)]


def competitions():
    return read_csv("competitions.csv")


def find_competition(query):
    """Match by id or name, case-insensitive, partial allowed."""
    if not query:
        return None
    q = str(query).strip().lower()
    rows = competitions()
    for row in rows:
        if q in (row.get("competition_id", "").lower(),
                 row.get("name", "").lower()):
            return row
    for row in rows:
        if q in row.get("competition_id", "").lower() or \
                q in row.get("name", "").lower():
            return row
    return None


def latest_snapshots():
    """Rows from the most recent checked_at_et per competition+round+pool."""
    rows = read_csv("snapshots.csv")
    best = {}
    for row in rows:
        key = (row.get("competition_id"), row.get("round"), row.get("pool"))
        if key not in best or row.get("checked_at_et", "") > best[key]:
            best[key] = row.get("checked_at_et", "")
    current = [r for r in rows
               if r.get("checked_at_et") == best.get(
                   (r.get("competition_id"), r.get("round"),
                    r.get("pool")))]
    # Drop superseded rounds: keep only pools captured on the most recent
    # capture date for their competition (pool labels are reused across
    # rounds, e.g. group-1 in both Top 10 and Entry Round Finals).
    latest_date = {}
    for r in current:
        cid, day = r.get("competition_id"), r.get("checked_at_et", "")[:10]
        latest_date[cid] = max(latest_date.get(cid, ""), day)
    return [r for r in current
            if r.get("checked_at_et", "")[:10]
            == latest_date.get(r.get("competition_id"))]


# ---------------------------------------------------------------- tools

def tool_list_competitions(_args):
    return {"competitions": [{
        "competition_id": r.get("competition_id"),
        "name": r.get("name"),
        "status": r.get("status") or "Unknown",
        "prize_advertised": r.get("prize_advertised") or "Unknown",
        "source": r.get("source"),
        "checked_at_et": r.get("checked_at_et"),
    } for r in competitions()]}


def tool_get_standings(args):
    comp = find_competition(args.get("competition"))
    if comp is None:
        known = [r.get("competition_id") for r in competitions()]
        return {"error": f"Unknown competition {args.get('competition')!r}. "
                         f"Known: {known}"}
    cid = comp["competition_id"]
    pool = (args.get("pool") or "").strip().lower()
    rows = [r for r in latest_snapshots() if r.get("competition_id") == cid]
    if pool:
        rows = [r for r in rows
                if pool in (r.get("pool", "").lower(),
                            r.get("round", "").lower())
                or pool in r.get("pool", "").lower()
                or pool in r.get("round", "").lower()]
    if not rows:
        return {"competition": cid, "standings": [],
                "note": "No confirmed standings captured for this "
                        "competition/pool yet. Unknown, not empty by proof."}
    pools = {}
    for r in rows:
        key = f"{r.get('round')} / {r.get('pool')}"
        pools.setdefault(key, {
            "round": r.get("round"), "pool": r.get("pool"),
            "checked_at_et": r.get("checked_at_et"),
            "cutoff": r.get("cutoff"), "source": r.get("source"),
            "confidence": r.get("confidence"), "entries": []})
        pools[key]["entries"].append({
            "rank": int(r["rank"]) if str(r.get("rank", "")).isdigit()
                    else r.get("rank"),
            "contestant": r.get("contestant"),
            "profile_url": r.get("profile_url")})
    for p in pools.values():
        p["entries"].sort(key=lambda e: e["rank"]
                          if isinstance(e["rank"], int) else 9999)
    return {"competition": cid, "name": comp.get("name"),
            "pools": list(pools.values()),
            "note": "Latest captured snapshot per pool. Maxim does not "
                    "publish absolute vote totals."}


def tool_search_participant(args):
    name = (args.get("name") or "").strip().lower()
    if not name:
        return {"error": "name is required"}
    matches = [r for r in read_csv("participants.csv")
               if name in (r.get("contestant") or "").lower()]
    results = []
    snaps = latest_snapshots()
    for m in matches:
        places = [{"competition_id": s.get("competition_id"),
                   "round": s.get("round"), "pool": s.get("pool"),
                   "rank": s.get("rank"),
                   "checked_at_et": s.get("checked_at_et")}
                  for s in snaps
                  if s.get("profile_id") == m.get("profile_id")]
        results.append({
            "contestant": m.get("contestant"),
            "profile_url": m.get("profile_url"),
            "competitions": [c for c in
                             (m.get("competitions") or "").split(";") if c],
            "first_seen": m.get("first_seen"),
            "last_seen": m.get("last_seen"),
            "latest_placements": places,
            "note": "Leaderboard display name only; identity beyond the "
                    "Maxim profile is not implied."})
    return {"query": args.get("name"), "matches": results}


def tool_get_competition_dates(args):
    rows = competitions()
    if args.get("competition"):
        comp = find_competition(args["competition"])
        rows = [comp] if comp else []
        if not rows:
            return {"error": f"Unknown competition {args['competition']!r}"}
    return {"dates": [{
        "competition_id": r.get("competition_id"), "name": r.get("name"),
        "registration_start": r.get("registration_start") or "Unknown",
        "registration_end": r.get("registration_end") or "Unknown",
        "expected_end": r.get("expected_end") or "Unknown",
        "winner_announced_date": r.get("winner_announced_date") or "Unknown",
        "source": r.get("source"), "checked_at_et": r.get("checked_at_et"),
        "notes": r.get("notes")} for r in rows]}


def tool_get_judges(args):
    """Parse the panels table in docs/judges.md (public, sourced)."""
    path = DOCS_DIR / "judges.md"
    panels = {}
    if path.exists():
        for line in path.read_text(encoding="utf-8").splitlines():
            if not line.startswith("| ["):
                continue
            cells = [c.strip() for c in line.strip("|").split("|")]
            if len(cells) < 2:
                continue
            comp = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", cells[0])
            judges = re.findall(r"\[([^\]]+)\]\(judges/[^)]+\)", cells[1])
            panels[comp] = judges
    if args.get("competition"):
        comp = find_competition(args["competition"])
        name = comp.get("name") if comp else args["competition"]
        for key, judges in panels.items():
            if key.lower() == str(name).lower():
                return {"competition": key, "judges": judges,
                        "note": "Judges subject to change per Maxim."}
        return {"competition": name, "judges": [],
                "note": "Unknown — no panel recorded for this competition."}
    return {"panels": panels,
            "note": "Judges subject to change per Maxim. See docs/judges.md "
                    "for sources and per-judge pages."}


def tool_winner_status(_args):
    winners = {r.get("competition_id"): r for r in read_csv("winners.csv")}
    out = []
    for comp in competitions():
        cid = comp.get("competition_id")
        w = winners.get(cid, {})
        announced = (w.get("winner") or comp.get("winner") or "").strip()
        out.append({
            "competition_id": cid, "name": comp.get("name"),
            "status": comp.get("status") or "Unknown",
            "grand_prize_winner": announced or None,
            "winner_announced": bool(announced),
            "scheduled_winner_announcement":
                comp.get("winner_announced_date") or "Unknown",
            "checked_at_et": w.get("checked_at_et")
                             or comp.get("checked_at_et"),
            "notes": w.get("notes") or comp.get("notes")})
    return {"winners": out,
            "note": "A winner is recorded only from an official Maxim "
                    "source. Round/pool wins are not grand prizes."}


def tool_latest_snapshot_info(_args):
    rows = read_csv("snapshots.csv")
    if not rows:
        return {"snapshots": 0, "note": "No snapshots captured yet."}
    latest = max(r.get("checked_at_et", "") for r in rows)
    pools = {(r.get("competition_id"), r.get("round"), r.get("pool"))
             for r in latest_snapshots()}
    return {
        "total_snapshot_rows": len(rows),
        "latest_checked_at_et": latest,
        "pools_in_latest_capture": len(pools),
        "competitions_tracked": sorted({r.get("competition_id")
                                         for r in rows}),
        "participants_tracked": len(read_csv("participants.csv")),
        "timezone": "America/New_York",
        "note": "Snapshots are append-only; corrections are new entries."}


TOOLS = [
    {"name": "list_competitions",
     "description": "List tracked Maxim photography competitions with "
                    "status and advertised prize.",
     "inputSchema": {"type": "object", "properties": {}},
     "fn": tool_list_competitions},
    {"name": "get_standings",
     "description": "Latest captured standings (all ranks, incl. outside "
                    "top 10) for a competition, optionally filtered by "
                    "pool or round name. No vote totals exist publicly.",
     "inputSchema": {"type": "object", "properties": {
         "competition": {"type": "string",
                         "description": "Competition id or name, e.g. "
                                        "'paradise-in-frame', 'Flash'"},
         "pool": {"type": "string",
                  "description": "Optional pool/round filter, e.g. "
                                 "'group-1' or 'Round 2'"}},
         "required": ["competition"]},
     "fn": tool_get_standings},
    {"name": "search_participant",
     "description": "Search tracked contestants by leaderboard display "
                    "name; returns public profile link and latest "
                    "placements. Identity beyond Maxim is not implied.",
     "inputSchema": {"type": "object", "properties": {
         "name": {"type": "string"}}, "required": ["name"]},
     "fn": tool_search_participant},
    {"name": "get_competition_dates",
     "description": "Registration open/close and scheduled winner-"
                    "announcement dates (America/New_York). Unknown "
                    "stays Unknown.",
     "inputSchema": {"type": "object", "properties": {
         "competition": {"type": "string",
                         "description": "Optional; omit for all"}}},
     "fn": tool_get_competition_dates},
    {"name": "get_judges",
     "description": "Judging panels by competition from docs/judges.md "
                    "(subject to change per Maxim).",
     "inputSchema": {"type": "object", "properties": {
         "competition": {"type": "string",
                         "description": "Optional; omit for all panels"}}},
     "fn": tool_get_judges},
    {"name": "winner_status",
     "description": "Whether an official grand-prize winner has been "
                    "announced for each competition.",
     "inputSchema": {"type": "object", "properties": {}},
     "fn": tool_winner_status},
    {"name": "latest_snapshot_info",
     "description": "Freshness/coverage of the standings archive: latest "
                    "capture time, pools, row and participant counts.",
     "inputSchema": {"type": "object", "properties": {}},
     "fn": tool_latest_snapshot_info},
]
TOOL_FNS = {t["name"]: t["fn"] for t in TOOLS}


# ---------------------------------------------------------------- MCP

def handle(msg):
    method = msg.get("method", "")
    msg_id = msg.get("id")
    params = msg.get("params") or {}
    if method == "initialize":
        result = {
            "protocolVersion": params.get("protocolVersion",
                                          DEFAULT_PROTOCOL),
            "capabilities": {"tools": {}},
            "serverInfo": {"name": SERVER_NAME, "version": SERVER_VERSION},
            "instructions": "Read-only public archive of Maxim photography "
                            "contest research. Unknown stays Unknown; no "
                            "vote totals are published by Maxim."}
    elif method == "ping":
        result = {}
    elif method == "tools/list":
        result = {"tools": [{k: t[k] for k in
                             ("name", "description", "inputSchema")}
                            for t in TOOLS]}
    elif method == "tools/call":
        name = params.get("name")
        fn = TOOL_FNS.get(name)
        if fn is None:
            return {"jsonrpc": "2.0", "id": msg_id,
                    "error": {"code": -32602,
                              "message": f"Unknown tool: {name}"}}
        try:
            payload = fn(params.get("arguments") or {})
            result = {"content": [{"type": "text",
                                   "text": json.dumps(payload, indent=2)}],
                      "structuredContent": payload, "isError": False}
        except Exception as exc:  # report, never crash the server
            result = {"content": [{"type": "text",
                                   "text": f"Error: {exc}"}],
                      "isError": True}
    elif method.startswith("notifications/"):
        return None
    else:
        if msg_id is None:
            return None
        return {"jsonrpc": "2.0", "id": msg_id,
                "error": {"code": -32601,
                          "message": f"Method not found: {method}"}}
    if msg_id is None:
        return None
    return {"jsonrpc": "2.0", "id": msg_id, "result": result}


def main():
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            msg = json.loads(line)
        except json.JSONDecodeError:
            continue
        response = handle(msg)
        if response is not None:
            sys.stdout.write(json.dumps(response) + "\n")
            sys.stdout.flush()


if __name__ == "__main__":
    main()
