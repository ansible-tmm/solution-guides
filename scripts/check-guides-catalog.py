#!/usr/bin/env python3
"""Validate guides-catalog.json against index.md cards and the filesystem."""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INDEX = ROOT / "index.md"
CATALOG = ROOT / "guides-catalog.json"


def parse_cards() -> dict[str, str]:
    text = INDEX.read_text()
    cards = re.findall(r'<a href="\{\{ \'/([^\']+)\'[^>]*data-tags="([^"]*)"', text)
    status: dict[str, str] = {}
    for href, tags_raw in cards:
        tags = {x.strip() for x in tags_raw.split(",") if x.strip()}
        if "published" in tags:
            status[href] = "published"
        elif "wip" in tags:
            status[href] = "wip"
        else:
            status[href] = "meta"
    return status


def main() -> int:
    errors: list[str] = []
    if not CATALOG.exists():
        print("ERROR: guides-catalog.json missing", file=sys.stderr)
        return 1

    catalog = json.loads(CATALOG.read_text())
    guides = {g["slug"]: g for g in catalog.get("guides", [])}
    cards = parse_cards()

    for slug, card_status in sorted(cards.items()):
        entry = guides.get(slug)
        if entry is None:
            errors.append(f"index.md card {slug} missing from guides-catalog.json")
            continue
        if entry.get("status") != card_status:
            errors.append(
                f"{slug}: index.md={card_status} catalog={entry.get('status')}"
            )

    for slug, entry in sorted(guides.items()):
        path = ROOT / entry.get("path", f"{slug}.md")
        if not path.exists():
            errors.append(f"{slug}: path missing on disk ({path.name})")
        if entry.get("status") == "published" and not entry.get("owner"):
            errors.append(f"{slug}: published entry missing owner")
        co_owners = entry.get("co_owners", [])
        if not isinstance(co_owners, list) or any(
            not isinstance(person, str) or not person for person in co_owners
        ):
            errors.append(f"{slug}: co_owners must be a list of GitHub logins")
        if entry.get("status") == "redirect" and not entry.get("redirects_to"):
            errors.append(f"{slug}: redirect missing redirects_to")

    if errors:
        print(f"guides-catalog check failed ({len(errors)} issue(s)):", file=sys.stderr)
        for err in errors:
            print(f"  - {err}", file=sys.stderr)
        return 1

    published = sum(1 for g in guides.values() if g.get("status") == "published")
    print(f"OK: {len(guides)} catalog entries, {published} published, cards in sync")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
