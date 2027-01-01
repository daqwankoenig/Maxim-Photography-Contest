# MCP server — query this archive from your AI assistant

A read-only [Model Context Protocol](https://modelcontextprotocol.io) server
that lets AI assistants (Claude Desktop, Cursor, and other MCP clients)
answer questions from this repository's public research archive — standings,
dates, judges, winner status — with sources and checked dates, instead of
scraping Maxim or guessing.

- **Read-only.** It serves only the public, sanitized data already in this
  repo (`data/*.csv`, `docs/judges.md`). Nothing is written, no network
  calls, no credentials.
- **No vote totals or vote gaps.** Maxim does not publish absolute vote
  totals, and gap values are not part of this public archive.
- **Unknown stays Unknown**, exactly as in the docs.
- **Standard library only** — Python 3.9+, no `pip install`.

## Tools

| Tool | Arguments | Returns |
|---|---|---|
| `list_competitions` | — | Tracked competitions, status, advertised prize |
| `get_standings` | `competition` (id or name), optional `pool` | Latest captured standings per pool, all ranks incl. outside top 10, profile links, checked time |
| `search_participant` | `name` | Contestants matching a leaderboard display name, public profile link, latest placements |
| `get_competition_dates` | optional `competition` | Registration open/close, scheduled winner announcement (America/New_York) |
| `get_judges` | optional `competition` | Judging panels (subject to change per Maxim) |
| `winner_status` | — | Whether an official grand-prize winner has been announced |
| `latest_snapshot_info` | — | Archive freshness: latest capture, pools, counts |

Example questions: *"Who leads each Paradise in Frame pool?"* · *"When does
Flash registration close?"* · *"Has any Maxim photography winner been
announced?"* · *"Where is Catrinea28 placed right now?"*

## Setup

Clone the repo (the server reads the checkout's `data/` files, so
`git pull` keeps it current):

```bash
git clone https://github.com/daqwankoenig/Maxim-Photography-Contest.git
```

### Claude Desktop

Add to `claude_desktop_config.json` (Settings → Developer → Edit Config),
using your clone's absolute path:

```json
{
  "mcpServers": {
    "maxim-photography-contest": {
      "command": "python3",
      "args": ["/absolute/path/to/Maxim-Photography-Contest/mcp/server.py"]
    }
  }
}
```

Restart Claude Desktop; the seven tools appear under the tools menu.

### Cursor

Add to `.cursor/mcp.json` in your project (or Cursor Settings → MCP):

```json
{
  "mcpServers": {
    "maxim-photography-contest": {
      "command": "python3",
      "args": ["/absolute/path/to/Maxim-Photography-Contest/mcp/server.py"]
    }
  }
}
```

### Any other MCP client

The server speaks MCP over stdio (JSON-RPC 2.0): run
`python3 mcp/server.py` and point your client at it. Set `MAXIM_REPO_DIR`
if the server file lives outside the checkout.

## Try it by hand

```bash
printf '%s\n%s\n%s\n' \
  '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2025-03-26","capabilities":{},"clientInfo":{"name":"test","version":"0"}}}' \
  '{"jsonrpc":"2.0","method":"notifications/initialized"}' \
  '{"jsonrpc":"2.0","id":2,"method":"tools/call","params":{"name":"winner_status","arguments":{}}}' \
  | python3 mcp/server.py
```

## Boundaries

Same rules as the rest of the repo: public sources only, evidence-graded,
allegations labeled, no private competitor research, nobody contacted.
Standings are dated snapshots, not live data — check
`latest_snapshot_info` for freshness. Independent research, not affiliated
with Maxim. Code: MIT (see `LICENSE-CODE`).
