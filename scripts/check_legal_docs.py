#!/usr/bin/env python3
"""Track changes to Maxim's public legal documents.

Fetches the public Terms of Service, Official Rules, and Privacy Policy
pages (no login, no cookies), normalizes the visible text, hashes it
(SHA-256), and writes a dated snapshot under legal/snapshots/<doc>/
only when the hash differs from the latest existing snapshot.

The archived texts are Maxim's own legal documents, reproduced verbatim
with attribution for change-tracking / research purposes. They are not
altered. This repository's licenses do not apply to Maxim's texts.

Usage:
    python3 scripts/check_legal_docs.py [--dry-run] [--delay SECONDS]

Exit code 0 = checked (changed or not); 1 = a fetch failed (logged,
nothing fabricated). A 429 response is a hard stop.
"""
import argparse
import hashlib
import html
import re
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parent.parent
ET = ZoneInfo("America/New_York")
USER_AGENT = "Maxim-Photography-Contest-research/1.0 (legal-doc change tracking)"

DOCS = {
    "tos": ("Terms of Service",
            "https://photography.maxim.com/profile/tos?fid=FVQNUSLC"),
    "official-rules": ("Official Rules",
                       "https://photography.maxim.com/profile/official-rules?fid=FVQNUSLC"),
    "privacy-policy": ("Privacy Policy",
                       "https://photography.maxim.com/profile/privacy-policy?fid=FVQNUSLC"),
}


def normalize(raw_html: str) -> str:
    """Extract visible text, collapse whitespace. Deterministic."""
    text = re.sub(r"(?is)<(script|style|noscript).*?</\1>", " ", raw_html)
    text = re.sub(r"(?i)<br\s*/?>", "\n", text)
    text = re.sub(r"(?i)</(p|div|li|h[1-6]|tr|section|article)>", "\n", text)
    text = re.sub(r"(?s)<[^>]+>", " ", text)
    text = html.unescape(text)
    lines = [re.sub(r"\s+", " ", ln).strip() for ln in text.splitlines()]
    lines = [ln for ln in lines if ln]
    return "\n\n".join(lines) + "\n"


def sha256(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def fetch(url: str) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=30) as resp:  # noqa: S310 public URL
        charset = resp.headers.get_content_charset() or "utf-8"
        return resp.read().decode(charset, errors="replace")


def latest_snapshot(doc: str):
    folder = ROOT / "legal" / "snapshots" / doc
    files = sorted(folder.glob("*.md")) if folder.exists() else []
    return files[-1] if files else None


def snapshot_hash(path: Path):
    m = re.search(r"SHA-256 \(normalized text\): `([0-9a-f]{64})`",
                  path.read_text(encoding="utf-8"))
    return m.group(1) if m else None


def render(doc: str, title: str, url: str, text: str, digest: str,
           checked: datetime) -> str:
    return (
        f"# Maxim {title} — snapshot {checked:%Y-%m-%d}\n\n"
        f"- Source: {url}\n"
        f"- Checked: {checked:%Y-%m-%d %H:%M %Z} (America/New_York)\n"
        f"- SHA-256 (normalized text): `{digest}`\n"
        "- Attribution: © Maxim / its operator. Reproduced verbatim below "
        "for change-tracking and research; not altered. This repository's "
        "licenses do not apply to this text.\n\n"
        "---\n\n"
        f"{text}"
    )


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--dry-run", action="store_true",
                    help="fetch and compare, write nothing")
    ap.add_argument("--delay", type=float, default=2.0,
                    help="seconds between requests (default 2)")
    args = ap.parse_args()

    checked = datetime.now(ET)
    failures = 0
    for i, (doc, (title, url)) in enumerate(DOCS.items()):
        if i:
            time.sleep(args.delay)
        try:
            text = normalize(fetch(url))
        except urllib.error.HTTPError as e:
            print(f"{doc}: FAILED HTTP {e.code} {url}")
            failures += 1
            if e.code == 429:
                print("429 rate limit — hard stop.")
                return 1
            continue
        except Exception as e:  # noqa: BLE001 - log and continue honestly
            print(f"{doc}: FAILED {type(e).__name__}: {e}")
            failures += 1
            continue
        digest = sha256(text)
        prev = latest_snapshot(doc)
        prev_hash = snapshot_hash(prev) if prev else None
        if prev_hash == digest:
            print(f"{doc}: unchanged sha256={digest[:12]}…")
            continue
        out = ROOT / "legal" / "snapshots" / doc / f"{checked:%Y-%m-%d}.md"
        print(f"{doc}: {'CHANGED' if prev else 'NEW'} sha256={digest[:12]}… "
              f"-> {out.relative_to(ROOT)}")
        if not args.dry_run:
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_text(render(doc, title, url, text, digest, checked),
                           encoding="utf-8")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
