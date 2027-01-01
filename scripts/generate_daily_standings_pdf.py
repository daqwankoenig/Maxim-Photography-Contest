#!/usr/bin/env python3
"""Generate daily standings PDFs from data/snapshots.csv. MIT (LICENSE-CODE).

Pure standard library: PDFs are written by hand, no pip installs needed.

    python3 scripts/generate_daily_standings_pdf.py [--date YYYY-MM-DD]
            [--output-dir DIR] [--output PATH] [--repo-root PATH]

Outputs a bundled standings-<date>.pdf plus one
standings-<date>-<competition>.pdf per competition with confirmed
standings, so readers can download only the competition they want.

Neutral public release: every listed contestant in each confirmed pool
(latest snapshot per pool, earlier rounds of the same pool superseded),
including ranks outside the top 10 (wild-card routes can still move
them up). Each competition opens with a "Pool leaders" podium
infographic -- 1st/2nd/3rd of every pool as medal cards -- followed by
the full standings tables. Pool names from the data are never printed;
groups get neutral numbered labels. No vote gaps or totals (absolute
totals are not published by Maxim). Competitions with no confirmed
standings are omitted and noted on the bundled cover.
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
COLUMNS = [("Rank", 56), ("Contestant", 190), ("Profile", 270)]
COMPETITION_URLS = {
    "paradise-in-frame": "https://maxim-competitions.com/paradise-in-frame",
    "flash": "https://maxim-flash.com/",
    "contrast": "https://maxim-competitions.com/contrast",
    "passport": "https://maxim-competitions.com/passport",
    "focus": "https://maxim-competitions.com/focus",
}
# Palette (RGB 0-1)
NAVY = (0.10, 0.14, 0.20)
GOLD = (0.78, 0.62, 0.25)
WHITE = (1, 1, 1)
INK = (0.12, 0.12, 0.14)
MUTED = (0.42, 0.45, 0.50)
ROW_ALT = (0.95, 0.96, 0.97)
HEADER_BG = (0.16, 0.21, 0.29)
LINK_BLUE = (0.10, 0.32, 0.62)
RULE_GREY = (0.82, 0.84, 0.87)
CARD_BG = (0.97, 0.97, 0.98)
# Podium medal colors: rank -> (fill, dark ink for text on the fill)
MEDALS = {
    1: ((0.85, 0.68, 0.28), (0.30, 0.22, 0.04)),   # gold
    2: ((0.76, 0.78, 0.82), (0.25, 0.27, 0.32)),   # silver
    3: ((0.76, 0.52, 0.34), (0.32, 0.18, 0.08)),   # bronze
}
MEDAL_LABELS = {1: "1ST", 2: "2ND", 3: "3RD"}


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
        if self.y - height < MARGIN + 30:
            self.new_page()
            return True
        return False

    @staticmethod
    def esc(text):
        return (str(text).encode("cp1252", "replace").decode("cp1252")
                .replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)"))

    @staticmethod
    def _color(c, stroke=False):
        return f"{c[0]:.3f} {c[1]:.3f} {c[2]:.3f} {'RG' if stroke else 'rg'}"

    def rect(self, x, y_top, w, h, color):
        self.ops.append(f"{self._color(color)} {x:.1f} {y_top - h:.1f} "
                        f"{w:.1f} {h:.1f} re f")

    def stroke_rect(self, x, y_top, w, h, color, weight=0.7):
        self.ops.append(f"{self._color(color, stroke=True)} {weight} w "
                        f"{x:.1f} {y_top - h:.1f} {w:.1f} {h:.1f} re S")

    def segment(self, x1, y1, x2, y2, color=RULE_GREY, weight=0.8):
        self.ops.append(f"{self._color(color, stroke=True)} {weight} w "
                        f"{x1:.1f} {y1:.1f} m {x2:.1f} {y2:.1f} l S")

    def circle(self, cx, cy, r, color):
        k = 0.5523 * r  # bezier approximation constant
        self.ops.append(
            f"{self._color(color)} {cx + r:.1f} {cy:.1f} m "
            f"{cx + r:.1f} {cy + k:.1f} {cx + k:.1f} {cy + r:.1f} "
            f"{cx:.1f} {cy + r:.1f} c {cx - k:.1f} {cy + r:.1f} "
            f"{cx - r:.1f} {cy + k:.1f} {cx - r:.1f} {cy:.1f} c "
            f"{cx - r:.1f} {cy - k:.1f} {cx - k:.1f} {cy - r:.1f} "
            f"{cx:.1f} {cy - r:.1f} c {cx + k:.1f} {cy - r:.1f} "
            f"{cx + r:.1f} {cy - k:.1f} {cx + r:.1f} {cy:.1f} c f")

    @staticmethod
    def text_w(s, size, bold=False):
        return len(str(s)) * size * (0.58 if bold else 0.52)

    def text_center(self, cx, y, s, size=10, bold=False, color=INK,
                    max_w=None):
        s = str(s)
        if max_w and self.text_w(s, size, bold) > max_w:
            while s and self.text_w(s + "~", size, bold) > max_w:
                s = s[:-1]
            s += "~"
        self.text(cx - self.text_w(s, size, bold) / 2, y, s, size, bold,
                  color)
        return s

    def text(self, x, y, s, size=10, bold=False, color=INK):
        font = "F2" if bold else "F1"
        self.ops.append(
            f"{self._color(color)} BT /{font} {size} Tf "
            f"{x:.1f} {y:.1f} Td ({self.esc(s)}) Tj ET")

    def line(self, s="", size=10, bold=False, space_before=0, x=MARGIN,
             color=INK):
        self.ensure(size + space_before + 4)
        self.y -= space_before
        if s:
            self.text(x, self.y, s, size, bold, color)
        self.y -= size + 5

    def rule(self, weight=0.7, color=RULE_GREY):
        self.ensure(10)
        self.y -= 3
        self.ops.append(
            f"{self._color(color, stroke=True)} {weight} w {MARGIN} "
            f"{self.y:.1f} m {PAGE_W - MARGIN} {self.y:.1f} l S")
        self.y -= 8

    def link(self, x, y, w, url, h=12):
        self.links[-1].append((x, y - 2, x + w, y + h, url))

    def header_band(self, kicker, title, subtitle):
        """Full-bleed navy band with gold accent at top of current page."""
        band_h = 104
        top = PAGE_H
        self.rect(0, top, PAGE_W, band_h, NAVY)
        self.rect(0, top - band_h + 4, PAGE_W, 4, GOLD)
        self.text(MARGIN, top - 34, kicker.upper(), 8.5, bold=True, color=GOLD)
        self.text(MARGIN, top - 62, title, 22, bold=True, color=WHITE)
        self.text(MARGIN, top - 82, subtitle, 10, color=(0.85, 0.88, 0.92))
        self.y = top - band_h - 26

    def table_header(self):
        self.ensure(26)
        h = 20
        self.rect(MARGIN, self.y + 9, CONTENT_W, h, HEADER_BG)
        x = MARGIN
        for label, width in COLUMNS:
            self.text(x + 8, self.y, label.upper(), 8.5, bold=True, color=WHITE)
            x += width
        self.y -= h + 2

    def table_row(self, cells, alt=False, profile_url=""):
        if self.ensure(20):
            self.table_header()
        h = 17
        if alt:
            self.rect(MARGIN, self.y + 10, CONTENT_W, h, ROW_ALT)
        x = MARGIN
        for i, ((_, width), cell) in enumerate(zip(COLUMNS, cells)):
            max_chars = max(4, int((width - 14) / 5.0))
            s = str(cell)
            if len(s) > max_chars:
                s = s[:max_chars - 1] + "~"
            color = LINK_BLUE if i == 2 else INK
            self.text(x + 8, self.y, s, 9.5, bold=(i == 0), color=color)
            x += width
        if profile_url:
            lx = MARGIN + COLUMNS[0][1] + COLUMNS[1][1]
            self.link(lx, self.y - 3, COLUMNS[2][1], profile_url, h=14)
        self.y -= h

    def podium_card(self, title, subtitle, rows):
        """Bracket/podium card: 2nd | 1st | 3rd steps for one pool.

        rows are the pool's standings sorted by rank; only ranks 1-3 are
        shown. Each step is clickable through to the public profile.
        """
        card_h = 186
        self.ensure(card_h + 10)
        top = self.y + 2
        self.rect(MARGIN, top, CONTENT_W, card_h, CARD_BG)
        self.stroke_rect(MARGIN, top, CONTENT_W, card_h, RULE_GREY)
        self.rect(MARGIN, top, 4, card_h, GOLD)
        self.text(MARGIN + 14, top - 20, title, 11.5, bold=True, color=NAVY)
        self.text(MARGIN + 14, top - 34, subtitle, 8, color=MUTED)
        by_rank = {int(r["rank"]): r for r in rows}
        # Podium order left->right: 2nd, 1st, 3rd; 1st step tallest.
        steps = [(2, 54), (1, 78), (3, 40)]
        gap = 14
        step_w = (CONTENT_W - 28 - 2 * gap) / 3
        base = top - card_h + 44  # shared podium floor; names sit below
        centers = [MARGIN + 14 + i * (step_w + gap) + step_w / 2
                   for i in range(3)]
        # Bracket rail under the title, dropping to each medal.
        self.segment(centers[0], top - 44, centers[2], top - 44,
                     color=RULE_GREY, weight=0.7)
        self.segment(MARGIN + 14, base - 4, MARGIN + CONTENT_W - 14,
                     base - 4, color=RULE_GREY, weight=1.0)
        for i, (rank, step_h) in enumerate(steps):
            r = by_rank.get(rank)
            x = MARGIN + 14 + i * (step_w + gap)
            cx = centers[i]
            fill, medal_ink = MEDALS[rank]
            step_top = base + step_h
            self.segment(cx, top - 44, cx, step_top + 25,
                         color=RULE_GREY, weight=0.7)
            self.rect(x, step_top, step_w, step_h, fill)
            self.text_center(cx, step_top - 22, str(rank), 17, bold=True,
                             color=medal_ink)
            self.text_center(cx, step_top - 34, MEDAL_LABELS[rank], 7.5,
                             bold=True, color=medal_ink)
            if r is None:
                self.text_center(cx, step_top + 16, "Not listed", 9,
                                 color=MUTED)
                continue
            # Medal disc above the step, then name + profile link.
            self.circle(cx, step_top + 15, 10, fill)
            self.text_center(cx, step_top + 11.5, str(rank), 10, bold=True,
                             color=medal_ink)
            self.text_center(cx, base - 16, r["contestant"], 10.5,
                             bold=True, color=INK, max_w=step_w + gap)
            profile = r.get("profile_url") or ""
            if profile:
                self.text_center(cx, base - 28,
                                 profile.replace("https://", ""), 7,
                                 color=LINK_BLUE, max_w=step_w + gap)
                self.link(x, base - 32, step_w, profile,
                          h=step_h + 58)
        self.y = top - card_h - 14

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
        page_ids, content_ids = [], []
        for i, ops in enumerate(self.pages):
            footer = f"{self.footer}  |  Page {i + 1} of {len(self.pages)}"
            ops = ops + [
                f"{self._color(RULE_GREY, stroke=True)} 0.6 w {MARGIN} "
                f"{MARGIN - 2} m {PAGE_W - MARGIN} {MARGIN - 2} l S",
                f"{self._color(MUTED)} BT /F1 7.5 Tf {MARGIN} {MARGIN - 16} Td "
                f"({self.esc(footer)}) Tj ET"]
            stream = "\n".join(ops).encode("cp1252", "replace")
            content_ids.append(add(b"<< /Length " + str(len(stream)).encode()
                                   + b" >>\nstream\n" + stream + b"\nendstream"))
            page_ids.append(None)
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


def pools_by_competition(pools):
    by_comp = defaultdict(list)
    for item in current_pools(pools):
        by_comp[item[0][0]].append(item)
    for comp_id in by_comp:
        by_comp[comp_id].sort(key=lambda p: (-len(p[2]), p[0][1]))
    return by_comp


def add_competition(pdf, comp_id, comp_pools, comp_by_id, date_str,
                    first_page=False):
    name = comp_by_id.get(comp_id, {}).get("name", comp_id)
    url = COMPETITION_URLS.get(comp_id, "")
    total = sum(len(rows) for _, _, rows in comp_pools)
    latest = max(checked for _, checked, _ in comp_pools)
    if not first_page:
        pdf.new_page()
    pdf.header_band("Maxim Photography Competitions", name,
                    f"Confirmed standings  -  {date_str} (America/New_York)")
    pdf.line(f"{len(comp_pools)} pool(s)  -  {total} contestant(s) listed  -  "
             f"latest check {latest:%Y-%m-%d %H:%M} ET", 9.5, color=MUTED)
    if url:
        pdf.link(MARGIN, pdf.y - 13, 360, url)
        pdf.line(url, 8.5, color=LINK_BLUE)
    # Neutral group labels, shared by podium cards and tables below.
    group_no = defaultdict(int)
    labeled = []
    for item in comp_pools:
        group_no[item[0][1]] += 1
        labeled.append((f"{item[0][1]} - Group {group_no[item[0][1]]}",
                        item))
    pdf.line("Pool leaders", 15, bold=True, space_before=16, color=NAVY)
    pdf.line("1st, 2nd, and 3rd in each pool - full standings follow. "
             "Steps link to public profiles.", 8.5, color=MUTED)
    for label, ((cid, rnd, pool), checked, rows) in labeled:
        pdf.podium_card(
            label,
            f"Checked {checked:%Y-%m-%d %H:%M} ET  -  "
            f"{len(rows)} contestant(s) listed",
            rows)
    pdf.line("Full standings", 15, bold=True, space_before=10, color=NAVY)
    for label, ((cid, rnd, pool), checked, rows) in labeled:
        pdf.ensure(80)
        pdf.line(label, 13, bold=True, space_before=14, color=NAVY)
        pdf.line(f"Checked {checked:%Y-%m-%d %H:%M} ET  -  "
                 f"{len(rows)} contestant(s) listed", 8.5, color=MUTED)
        cut = cutoff_rank(rows)
        max_rank = max(int(r["rank"]) for r in rows)
        pdf.table_header()
        for i, r in enumerate(rows):
            rank = int(r["rank"])
            profile = r.get("profile_url") or ""
            pdf.table_row([rank, r["contestant"],
                           profile.replace("https://", "")],
                          alt=(i % 2 == 1), profile_url=profile)
            if cut and rank == cut and rank < max_rank:
                pdf.rule(1.4, color=GOLD)
                pdf.line(f"Cutoff after rank {cut} (places below may still "
                         f"advance via wild-card routes)", 7.5, color=MUTED)


FOOTER = ("Source: public Maxim profiles/leaderboards  |  "
          "Vote totals not published by Maxim")


def build_bundled(date_str, competitions, pools):
    comp_by_id = {c["competition_id"]: c for c in competitions}
    by_comp = pools_by_competition(pools)
    pdf = Pdf(FOOTER)
    pdf.header_band("Maxim Photography Competitions", "Confirmed Standings",
                    f"{date_str} (America/New_York)  -  all competitions")
    total = sum(len(r) for ps in by_comp.values() for _, _, r in ps)
    npools = sum(len(ps) for ps in by_comp.values())
    pdf.line("Public standings snapshot: every listed contestant in each",
             10.5, space_before=6)
    pdf.line("confirmed pool, including ranks outside the top 10.", 10.5)
    pdf.line("Each competition opens with pool-leader podiums (1st/2nd/3rd),",
             10.5)
    pdf.line("then full standings: rank, contestant, profile link.", 10.5)
    pdf.line("Vote totals and gaps are not published in this release.",
             10.5, color=MUTED)
    pdf.line(f"{len(by_comp)} competition(s)  -  {npools} pool(s)  -  "
             f"{total} contestant(s) listed", 11, bold=True,
             space_before=14, color=NAVY)
    for comp_id in sorted(by_comp):
        name = comp_by_id.get(comp_id, {}).get("name", comp_id)
        ps = by_comp[comp_id]
        cnt = sum(len(r) for _, _, r in ps)
        latest = max(c for _, c, _ in ps)
        pdf.line(f"{name}: {len(ps)} pool(s), {cnt} contestant(s), "
                 f"checked {latest:%Y-%m-%d %H:%M} ET", 10, space_before=4)
        pdf.line(f"Also available separately: "
                 f"standings-{date_str}-{comp_id}.pdf", 8.5, color=MUTED)
    omitted = [c["name"] for c in competitions
               if c["competition_id"] not in by_comp]
    if omitted:
        pdf.line("Omitted (no confirmed standings yet): " +
                 ", ".join(omitted), 10, space_before=12, color=MUTED)
    pdf.line("Source: public Maxim profiles/leaderboards; see repository",
             9, space_before=16, color=MUTED)
    pdf.line("data/snapshots.csv for checked times and confidence grades.",
             9, color=MUTED)
    for comp_id in sorted(by_comp):
        add_competition(pdf, comp_id, by_comp[comp_id], comp_by_id, date_str)
    return pdf.render()


def build_competition(date_str, competitions, pools, comp_id):
    comp_by_id = {c["competition_id"]: c for c in competitions}
    by_comp = pools_by_competition(pools)
    pdf = Pdf(FOOTER)
    add_competition(pdf, comp_id, by_comp[comp_id], comp_by_id, date_str,
                    first_page=True)
    return pdf.render()


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--date", help="Standings date YYYY-MM-DD "
                    "(default: today in America/New_York)")
    ap.add_argument("--output-dir", help="Directory for bundled + "
                    "per-competition PDFs (default: releases/ under repo root)")
    ap.add_argument("--output", help="Bundled PDF path (legacy); "
                    "per-competition PDFs are written beside it")
    ap.add_argument("--repo-root", default=str(Path(__file__).resolve().parent.parent),
                    help="Repository root containing data/")
    args = ap.parse_args(argv)

    root = Path(args.repo_root)
    date_str = args.date or datetime.now(ET).strftime("%Y-%m-%d")
    try:
        datetime.strptime(date_str, "%Y-%m-%d")
    except ValueError:
        ap.error("--date must be YYYY-MM-DD")
    if args.output:
        bundled = Path(args.output)
        out_dir = Path(args.output_dir) if args.output_dir else bundled.parent
    else:
        out_dir = Path(args.output_dir) if args.output_dir else root / "releases"
        bundled = out_dir / f"standings-{date_str}.pdf"
    out_dir.mkdir(parents=True, exist_ok=True)
    bundled.parent.mkdir(parents=True, exist_ok=True)

    competitions = read_csv(root / "data" / "competitions.csv")
    pools = latest_pools(read_csv(root / "data" / "snapshots.csv"))
    if not pools:
        print("No snapshots found; nothing to generate.", file=sys.stderr)
        return 1
    by_comp = pools_by_competition(pools)
    bundled.write_bytes(build_bundled(date_str, competitions, pools))
    print(f"Wrote {bundled} ({bundled.stat().st_size} bytes, bundled)")
    for comp_id in sorted(by_comp):
        path = out_dir / f"standings-{date_str}-{comp_id}.pdf"
        path.write_bytes(build_competition(date_str, competitions, pools,
                                           comp_id))
        rows = sum(len(r) for _, _, r in by_comp[comp_id])
        print(f"Wrote {path} ({path.stat().st_size} bytes, "
              f"{len(by_comp[comp_id])} pools, {rows} rows)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
