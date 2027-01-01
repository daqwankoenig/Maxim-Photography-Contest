#!/usr/bin/env python3
"""Generate a daily standings PDF from data/snapshots.csv. MIT (LICENSE-CODE).

Pure standard library: the PDF is written by hand, no pip installs needed.

    python3 scripts/generate_daily_standings_pdf.py [--date YYYY-MM-DD]
            [--output PATH] [--repo-root PATH]

Neutral public release: a cover page plus a section per competition with
confirmed standings in data/snapshots.csv (latest snapshot per pool,
earlier rounds of the same pool superseded), paginating as needed so
every listed contestant appears, including ranks outside the top 10
(wild-card routes can still move them up). Pool names from the data are
never printed; groups get neutral numbered labels. No contestant is
highlighted. Rank, contestant, and profile link only -- no vote gaps or
totals (absolute totals are not published by Maxim). Competitions with
no confirmed standings are omitted and noted on the cover.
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
# rank, contestant, profile link, gap to rank above, votes behind first
COLUMNS = [("Rank", 48), ("Contestant", 180), ("Profile", 288)]
COMPETITION_URLS = {
    "paradise-in-frame": "https://maxim-competitions.com/paradise-in-frame",
    "flash": "https://maxim-competitions.com/flash",
    "contrast": "https://maxim-competitions.com/contrast",
    "passport": "https://maxim-competitions.com/passport",
    "focus": "https://maxim-competitions.com/focus",
}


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



class Pdf:
    """Minimal multi-page PDF writer (Helvetica / Helvetica-Bold)."""

    def __init__(self, footer):
        self.pages = []
        self.links = []
        self.footer = footer
        self.new_page()

    def new_page(self):
        self.ops = []
        self.y = PAGE_H - MARGIN
        self.pages.append(self.ops)
        self.links.append([])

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

    def link(self, x, y, w, url, h=12):
        self.links[-1].append((x, y - 2, x + w, y + h, url))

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
        # Page objects reference the Pages object; reserve its id by
        # counting annot+page objects that will be added before it.
        annot_count = sum(len(l) for l in self.links)
        pages_id = len(objects) + annot_count + len(page_ids) + 1
        for i, cid in enumerate(content_ids):
            annots = ""
            if self.links[i]:
                refs = []
                for x1, y1, x2, y2, url in self.links[i]:
                    refs.append(add(
                        f"<< /Type /Annot /Subtype /Link /Rect [{x1:.1f} {y1:.1f} {x2:.1f} {y2:.1f}] "
                        f"/Border [0 0 0] /A << /S /URI /URI ({self.esc(url)}) >> >>"))
                annots = " /Annots [" + " ".join(f"{r} 0 R" for r in refs) + "]"
            page_ids[i] = add(
                f"<< /Type /Page /Parent {pages_id} 0 R "
                f"/MediaBox [0 0 {PAGE_W} {PAGE_H}] "
                f"/Resources << /Font << /F1 {font1} 0 R /F2 {font2} 0 R >> >> "
                f"/Contents {cid} 0 R{annots} >>")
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


STAGE_ORDER = ["Top 20", "Top 15", "Top 10", "Entry Round Finals",
               "Entry Round Victory Lap", "Round 2", "Quarterfinals",
               "Quarterfinals Wild Card", "Semi-Finals",
               "Semi-Finals Wild Card", "Finals", "Finals Wild Card",
               "Championship Interview"]


def current_pools(pools):
    """Drop earlier-round snapshots of a pool once a later round exists."""
    best = {}
    for item in pools:
        (comp, rnd, pool), checked, rows = item
        norm = rnd.replace("Semi-Final ", "Semi-Finals ").replace(
            "Quarterfinal ", "Quarterfinals ")
        stage = STAGE_ORDER.index(norm) if norm in STAGE_ORDER else -1
        key = (comp, pool)
        if key not in best or stage > best[key][0]:
            best[key] = (stage, item)
    return [item for _, item in best.values()]


def build_pdf(date_str, competitions, pools):
    comp_by_id = {c["competition_id"]: c for c in competitions}
    pools = current_pools(pools)
    by_comp = defaultdict(list)
    for item in pools:
        by_comp[item[0][0]].append(item)
    pdf = Pdf("Confirmed standings")
    pdf.line("Maxim Photography Competitions", 19, bold=True, space_before=60)
    pdf.line("Confirmed Standings", 19, bold=True)
    pdf.line(f"{date_str} (America/New_York)", 11, space_before=10)
    pdf.rule(1.2)
    pdf.line("Public standings snapshot: every listed contestant in each", 10.5, space_before=8)
    pdf.line("confirmed pool, including ranks outside the top 10. Rank,", 10.5)
    pdf.line("contestant, and profile link only.", 10.5)
    pdf.line("Vote totals and gaps are not published in this release.", 10.5)
    omitted = [c["name"] for c in competitions if c["competition_id"] not in by_comp]
    if omitted:
        pdf.line("Omitted (no confirmed standings yet): " + ", ".join(omitted), 10.5, space_before=10)
    pdf.line("Source: public Maxim profiles/leaderboards; see repository", 9.5, space_before=16)
    pdf.line("data/snapshots.csv for checked times and confidence grades.", 9.5)
    for comp_id in sorted(by_comp):
        comp_pools = sorted(by_comp[comp_id], key=lambda p: (-len(p[2]), p[0][1]))
        name = comp_by_id.get(comp_id, {}).get("name", comp_id)
        url = COMPETITION_URLS.get(comp_id, "")
        pdf.new_page()
        pdf.line(name, 17, bold=True)
        pdf.line(f"Confirmed standings - {date_str} (America/New_York)", 10)
        if url:
            pdf.link(MARGIN, pdf.y - 13, 340, url)
            pdf.line(url, 8.5)
        pdf.rule(1.2)
        group_no = defaultdict(int)
        for (cid, rnd, pool), checked, rows in comp_pools:
            group_no[rnd] += 1
            pdf.ensure(60)
            pdf.line(f"{rnd} - Group {group_no[rnd]}", 12.5, bold=True, space_before=12)
            pdf.line(f"Checked {checked:%Y-%m-%d %H:%M} ET - {len(rows)} contestant(s) listed", 8.5)
            cut = cutoff_rank(rows)
            pdf.table_header()
            for r in rows:
                rank = int(r["rank"])
                profile = r.get("profile_url") or ""
                row_y = pdf.y
                pdf.table_row([rank, r["contestant"], profile.replace("https://", "")])
                if profile:
                    pdf.link(MARGIN + 228, row_y - 15, 288, profile)
                if cut and rank == cut and rank < max(int(x["rank"]) for x in rows):
                    pdf.rule(1.4)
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
        print(f"  {comp_id} / {rnd}: {len(rows)} rows, "
              f"checked {checked:%Y-%m-%d %H:%M} ET")
    return 0


if __name__ == "__main__":
    sys.exit(main())
