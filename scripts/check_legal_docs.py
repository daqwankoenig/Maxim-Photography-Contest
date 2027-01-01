#!/usr/bin/env python3
"""Track changes to Maxim's public legal documents.

The real source is https://photography.maxim.com/terms (page states
"Last Updated: Dec 31, 2026" as of the 2027-01-01 capture), which
renders the full Site Terms, Privacy Policy, and Official Rules in one
page. The /profile/tos, /profile/official-rules, and
/profile/privacy-policy URLs are JavaScript shells that return only a
"Loading..." placeholder to a plain fetch, so they are not used.

Fetches /terms once (no login, no cookies), normalizes the visible
text, splits it into Site Terms / Privacy Policy / Official Rules at
stable anchor phrases when present (otherwise a single "terms"
snapshot), hashes each part (SHA-256), and writes a dated snapshot
under legal/snapshots/<doc>/ only when the hash differs from the
latest existing snapshot.

The archived texts are Maxim's own legal documents, reproduced
verbatim with attribution for change-tracking / research purposes.
They are not altered. This repository's licenses do not apply to
Maxim's texts.

Usage:
    python3 scripts/check_legal_docs.py [--dry-run]

Exit code 0 = checked (changed or not); 1 = fetch failed (logged,
nothing fabricated). A 429 response is a hard stop.
"""
import argparse
import hashlib
import html
import re
import sys
import urllib.error
import urllib.request
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parent.parent
ET = ZoneInfo("America/New_York")
USER_AGENT = "Maxim-Photography-Contest-research/1.0 (legal-doc change tracking)"
SOURCE_URL = "https://photography.maxim.com/terms"

# Anchor phrases marking where each section starts in the normalized
# /terms text. If any anchor is missing, fall back to one snapshot.
PRIVACY_ANCHOR = "This Privacy Policy applies to information that identifies"
RULES_ANCHOR = "This document outlines the terms for all four"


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


def split_sections(text: str):
    """Return {doc: (title, section_text)} or None if anchors absent."""
    lines = text.split("\n\n")
    priv = next((i for i, ln in enumerate(lines) if PRIVACY_ANCHOR in ln), None)
    rules = next((i for i, ln in enumerate(lines) if RULES_ANCHOR in ln), None)
    if priv is None or rules is None or not (0 < priv < rules):
        return None
    # The privacy section heading line precedes its anchor line.
    return {
        "site-terms": ("Site Terms (Terms of Service)",
                       "\n\n".join(lines[:priv]) + "\n"),
        "privacy-policy": ("Privacy Policy",
                           "\n\n".join(lines[priv:rules]) + "\n"),
        "official-rules": ("Official Rules",
                           "\n\n".join(lines[rules:]) + "\n"),
    }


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


def render(title: str, text: str, digest: str, checked: datetime) -> str:
    return (
        f"# Maxim {title} — snapshot {checked:%Y-%m-%d}\n\n"
        f"- Source: {SOURCE_URL} (section of the combined Terms page)\n"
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
    args = ap.parse_args()

    checked = datetime.now(ET)
    try:
        text = normalize(fetch(SOURCE_URL))
    except urllib.error.HTTPError as e:
        print(f"terms: FAILED HTTP {e.code} {SOURCE_URL}")
        if e.code == 429:
            print("429 rate limit — hard stop.")
        return 1
    except Exception as e:  # noqa: BLE001 - log honestly
        print(f"terms: FAILED {type(e).__name__}: {e}")
        return 1

    if len(text) < 10000:
        print(f"terms: FAILED suspiciously short ({len(text)} chars) — "
              "likely a JS shell, not writing a bogus snapshot.")
        return 1

    sections = split_sections(text)
    if sections is None:
        print("terms: section anchors not found — single snapshot fallback.")
        sections = {"terms": ("Terms and Official Rules (combined)", text)}

    for doc, (title, section_text) in sections.items():
        digest = sha256(section_text)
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
            out.write_text(render(title, section_text, digest, checked),
                           encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
