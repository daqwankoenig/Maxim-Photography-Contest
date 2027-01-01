#!/usr/bin/env python3
"""Generate a daily standings PDF from data/snapshots.csv. MIT (LICENSE-CODE).

Pure standard library: the PDF is written by hand, no pip installs needed.

    python3 scripts/generate_daily_standings_pdf.py [--date YYYY-MM-DD]
            [--output PATH] [--repo-root PATH]

Reads the latest snapshot per competition/round/pool from
data/snapshots.csv and competition dates from data/competitions.csv.

Absolute vote totals are NOT published by Maxim (totalVotesCount is null
in the profile payload), so the Total votes column always reads
"Not published". Only relative gaps are shown; never invent totals.
Unknown stays Unknown.
"""
import argparse
import csv
import re
import sys
from collections import defaultdict
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

ET = ZoneInfo("America/New_York")
PAGE_W, PAGE_H = 612, 792  # US Letter, points
MARGIN = 48
CONTENT_W = PAGE_W - 2 * MARGIN
# rank, contestant, gap to rank above, votes behind first, total votes
COLUMNS = [("Rank", 40), ("Contestant", 176), ("Gap to above", 92),
           ("Behind 1st", 92), ("Total votes", 116)]


def parse_checked(value):
    for fmt in ("%Y-%m-%d %H:%M", "%Y-%m-%d"):
        try:
            return datetime.strptime(value.strip(), fmt)
        except (ValueError, AttributeError):
            continue
    return datetime.min


def read_csv(path):
    with path.open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def latest_pools(rows):
    """Latest snapshot per (competition, round, pool), superseded excluded."""
    superseded = {r["supersedes"] for r in rows if r.get("supersedes")}
    rows = [r for r in rows if r["snapshot_id"] not in superseded]
    groups = defaultdict(list)
    for r in rows:
        groups[(r["competition_id"], r["round"], r["pool"])].append(r)
    pools = []
    for key, group in groups.items():
        latest = max(parse_checked(r["checked_at_et"]) for r in group)
        current = [r for r in group if parse_checked(r["checked_at_et"]) == latest]
        # If two snapshot_ids share the latest time, keep the fuller one.
        by_id = defaultdict(list)
        for r in current:
            by_id[r["snapshot_id"]].append(r)
        current = max(by_id.values(), key=len)
        current.sort(key=lambda r: int(r["rank"]))
        pools.append((key, latest, current))
    pools.sort(key=lambda p: (p[0][0], p[0][1], p[0][2]))
    return pools


def cutoff_rank(rows):
    for r in rows:
        m = re.match(r"top-(\d+)$", (r.get("cutoff") or "").strip())
        if m:
            return int(m.group(1))
    return None


def fmt_gap(value, rank):
    if value is None or str(value).strip() == "":
        return "-" if rank == 1 else "Unknown"
    return str(value).strip()


class Pdf:
    """Minimal multi-page PDF writer (Helvetica / Helvetica-Bold)."""

    def __init__(self, footer):
        self.pages = []
        self.footer = footer
        self.new_page()

    def new_page(self):
        self.ops = []
        self.y = PAGE_H - MARGIN
        self.pages.append(self.ops)

    def ensure(self, height):
        if self.y - height < MARGIN + 28:
            self.new_page()
            return True
        return False

    @staticmethod
    def esc(text):
        return (str(text).encode("cp1252", "replace").decode("cp1252")
                .replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)"))

    def text(self, x, s, size=10, bold=False):
        font = "F2" if bold else "F1"
        self.ops.append(
            f"BT /{font} {size} Tf {x:.1f} {self.y:.1f} Td ({self.esc(s)}) Tj ET")

    def line(self, s="", size=10, bold=False, space_before=0, x=MARGIN):
        self.ensure(size + space_before + 4)
        self.y -= space_before
        if s:
            self.text(x, s, size, bold)
        self.y -= size + 5

    def rule(self, weight=0.7):
        self.ensure(10)
        self.y -= 3
        self.ops.append(
            f"{weight} w {MARGIN} {self.y:.1f} m {PAGE_W - MARGIN} {self.y:.1f} l S")
        self.y -= 8

    def table_header(self):
        self.ensure(22)
        x = MARGIN
        for label, width in COLUMNS:
            self.text(x, label, 9.5, bold=True)
            x += width
        self.y -= 5
        self.rule(0.7)

    def table_row(self, cells, bold=False):
        if self.ensure(18):
            self.table_header()
        x = MARGIN
        for (_, width), cell in zip(COLUMNS, cells):
            # Rough truncation so long names never overrun the next column.
            max_chars = max(4, int(width / 5.2))
            s = str(cell)
            if len(s) > max_chars:
                s = s[:max_chars - 1] + "~"
            self.text(x, s, 10, bold)
            x += width
        self.y -= 15

    def render(self):
        objects = []

        def add(body):
            objects.append(body if isinstance(body, bytes)
                           else body.encode("cp1252", "replace"))
            return len(objects)

        font1 = add("<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica "
                    "/Encoding /WinAnsiEncoding >>")
        font2 = add("<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold "
                    "/Encoding /WinAnsiEncoding >>")
        page_ids = []
        content_ids = []
        for i, ops in enumerate(self.pages):
            footer = f"{self.footer}  |  Page {i + 1} of {len(self.pages)}"
            ops = ops + [
                f"BT /F1 7.5 Tf {MARGIN} {MARGIN - 14} Td "
                f"({self.esc(footer)}) Tj ET"]
            stream = "\n".join(ops).encode("cp1252", "replace")
            content_ids.append(add(b"<< /Length " + str(len(stream)).encode()
                                   + b" >>\nstream\n" + stream + b"\nendstream"))
            page_ids.append(None)  # filled below, after Pages object exists
        pages_id = len(objects) + len(page_ids) + 1
        for i, cid in enumerate(content_ids):
            page_ids[i] = add(
                f"<< /Type /Page /Parent {pages_id} 0 R "
                f"/MediaBox [0 0 {PAGE_W} {PAGE_H}] "
                f"/Resources << /Font << /F1 {font1} 0 R /F2 {font2} 0 R >> >> "
                f"/Contents {cid} 0 R >>")
        kids = " ".join(f"{pid} 0 R" for pid in page_ids)
        assert add(f"<< /Type /Pages /Kids [{kids}] /Count {len(page_ids)} >>") == pages_id
        catalog = add(f"<< /Type /Catalog /Pages {pages_id} 0 R >>")

        out = bytearray(b"%PDF-1.4\n")
        offsets = []
        for i, body in enumerate(objects, start=1):
            offsets.append(len(out))
            out += f"{i} 0 obj\n".encode() + body + b"\nendobj\n"
        xref = len(out)
        out += f"xref\n0 {len(objects) + 1}\n".encode()
        out += b"0000000000 65535 f \n"
        for off in offsets:
            out += f"{off:010d} 00000 n \n".encode()
        out += (f"trailer\n<< /Size {len(objects) + 1} /Root {catalog} 0 R >>\n"
                f"startxref\n{xref}\n%%EOF\n").encode()
        return bytes(out)


def build_pdf(date_str, competitions, pools):
    comp_by_id = {c["competition_id"]: c for c in competitions}
    pdf = Pdf("Source: data/snapshots.csv + data/competitions.csv | "
              "Absolute vote totals are not published by Maxim")
    pdf.line("Maxim Photography Contest - Daily Standings", 17, bold=True)
    pdf.line(f"{date_str} (America/New_York)", 11)
    pdf.line("Latest recorded snapshot per competition / round / pool. "
             "Gaps are relative votes; total votes are not published.", 9.5)
    pdf.rule(1.2)

    pdf.line("Competition dates", 13, bold=True, space_before=4)
    for c in competitions:
        dates = (f"Registration {c.get('registration_start') or 'Unknown'} to "
                 f"{c.get('registration_end') or 'Unknown'}; winner announced "
                 f"{c.get('winner_announced_date') or 'Unknown'}; "
                 f"status {c.get('status') or 'Unknown'}")
        pdf.line(c["name"], 10.5, bold=True, space_before=3)
        pdf.line(dates, 9.5, x=MARGIN + 14)

    for (comp_id, rnd, pool), checked, rows in pools:
        comp = comp_by_id.get(comp_id, {})
        name = comp.get("name", comp_id)
        pdf.line(f"{name} - {rnd} - {pool}", 13, bold=True, space_before=14)
        sources = sorted({r["source"] for r in rows if r.get("source")})
        confidences = sorted({r["confidence"] for r in rows if r.get("confidence")})
        pdf.line(f"Checked {checked:%Y-%m-%d %H:%M} ET | "
                 f"Source: {'; '.join(sources) or 'Unknown'} | "
                 f"Confidence: {'; '.join(confidences) or 'Unknown'}", 8.5)
        cut = cutoff_rank(rows)
        if cut:
            pdf.line(f"Cutoff: top {cut} advance (line below rank {cut}).", 9)
        pdf.table_header()
        for r in rows:
            rank = int(r["rank"])
            pdf.table_row([
                rank,
                r["contestant"],
                fmt_gap(r.get("gap_to_rank_above"), rank),
                fmt_gap(r.get("votes_behind_first"), rank),
                "Not published",
            ], bold=(rank == 1))
            if cut and rank == cut and rank < max(int(x["rank"]) for x in rows):
                pdf.rule(1.4)
                pdf.line(f"--- top-{cut} cutoff ---", 8.5, x=MARGIN + 40)
        notes = sorted({r["notes"] for r in rows if r.get("notes")})
        for note in notes:
            pdf.line(f"Note: {note}", 8.5)

    pdf.line("Unknown stays Unknown. Possible matches are never presented as "
             "confirmed identities. Independent research; not affiliated with "
             "Maxim, Maxim Next, or IVY Swimwear.", 8.5, space_before=14)
    return pdf.render()


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--date", help="Standings date YYYY-MM-DD "
                    "(default: today in America/New_York)")
    ap.add_argument("--output", help="Output PDF path "
                    "(default: releases/standings-<date>.pdf under repo root)")
    ap.add_argument("--repo-root", default=str(Path(__file__).resolve().parent.parent),
                    help="Repository root containing data/")
    args = ap.parse_args(argv)

    root = Path(args.repo_root)
    date_str = args.date or datetime.now(ET).strftime("%Y-%m-%d")
    try:
        datetime.strptime(date_str, "%Y-%m-%d")
    except ValueError:
        ap.error("--date must be YYYY-MM-DD")
    output = Path(args.output) if args.output else \
        root / "releases" / f"standings-{date_str}.pdf"

    competitions = read_csv(root / "data" / "competitions.csv")
    pools = latest_pools(read_csv(root / "data" / "snapshots.csv"))
    if not pools:
        print("No snapshots found; nothing to generate.", file=sys.stderr)
        return 1
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_bytes(build_pdf(date_str, competitions, pools))
    print(f"Wrote {output} ({output.stat().st_size} bytes, {len(pools)} pools)")
    for (comp_id, rnd, pool), checked, rows in pools:
        print(f"  {comp_id} / {rnd} / {pool}: {len(rows)} rows, "
              f"checked {checked:%Y-%m-%d %H:%M} ET")
    return 0


if __name__ == "__main__":
    sys.exit(main())
