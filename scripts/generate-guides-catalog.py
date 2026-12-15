#!/usr/bin/env python3
"""Generate guides-catalog.json from index.md cards, use-case trees, redirects, and git authors.

Re-run when adding/renaming guides or promoting WIP -> published.
Owner values are seeded from git (file-add author) and may be edited by hand in the JSON afterward.
co_owners is hand-maintained and is not seeded from git.
If you re-run this script after hand-edits, pass --keep-owners to preserve owner and co_owners.
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
from collections import Counter
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INDEX = ROOT / "index.md"
OUT = ROOT / "guides-catalog.json"
BASE_URL = "https://ansible-tmm.github.io/solution-guides"

# name/email (lower) -> GitHub login
OWNER_MAP = {
    "sean cavanaugh": "IPvSean",
    "ipvsean": "IPvSean",
    "sean@cavanaugh.pro": "IPvSean",
    "6537680+ipvsean@users.noreply.github.com": "IPvSean",
    "chad ferman": "chadmf",
    "cferman@redhat.com": "chadmf",
    "nuno martins": "nmartins0611",
    "nmartins@redhat.com": "nmartins0611",
    "leo gallego": "leogallego",
    "leonardo gallego": "leogallego",
    "993814+leogallego@users.noreply.github.com": "leogallego",
    "lgallego@redhat.com": "leogallego",
    "warren zweigart": "wazzaz",
    "wzweigar@redhat.com": "wazzaz",
    "matthew packer": "packermatt",
    "mpacker@redhat.com": "packermatt",
    "lenny shirley": "lennysh",
    "lennysh": "lennysh",
    "lshirley@redhat.com": "lennysh",
    "1304756+lennysh@users.noreply.github.com": "lennysh",
    "steve fulmer": "stevefulme1",
    "sfulmer": "stevefulme1",
    "sfulmer@redhat.com": "stevefulme1",
    "59585501+stevefulme1@users.noreply.github.com": "stevefulme1",
    "aubrey trotter": "amoyament",
    "amoyament": "amoyament",
    "amoyamen44@gmail.com": "amoyament",
    "129310912+amoyament@users.noreply.github.com": "amoyament",
    "anshulbehl": "anshulbehl",
    "anshulbehl.19@gmail.com": "anshulbehl",
    "ron reed": "roreed33",
    "rreed@redhat.com": "roreed33",
    "roreed33": "roreed33",
    "roreed33@yahoo.com": "roreed33",
    "karen medlin": "kkmedlin",
    "k medlin": "kkmedlin",
    "kmedlin@redhat.com": "kkmedlin",
    "38513661+kkmedlin@users.noreply.github.com": "kkmedlin",
    "alex walczyk": "abwalczyk",
    "abwalczyk@gmail.com": "abwalczyk",
    "89880863+abwalczyk@users.noreply.github.com": "abwalczyk",
    "andrew block": "aBlock",
    "andy.block@gmail.com": "aBlock",
    "david danielsson": "dsdanielsson",
    "ddaniels@redhat.com": "dsdanielsson",
    "elijah delee": "kdelee",
    "kdelee@redhat.com": "kdelee",
    "matthew yee": "mattyee",
    "yee.matthew@gmail.com": "mattyee",
    "todd ruch": "toddruch",
    "toddruch@me.com": "toddruch",
    "sarath p": "spadakan",
    "spadakan@redhat.com": "spadakan",
    "em-lm": "EM-LM",
    "edward.mcgowan@logicmonitor.com": "EM-LM",
}

AIOPS_CHILDREN = [
    "README-AIOps-Use-Case-01-Incident-Ticket-Enrichment",
    "README-AIOps-Use-Case-02-Cost-Resource-Optimization",
    "README-AIOps-Use-Case-03-Intelligent-Capacity-Orchestration",
    "README-AIOps-Use-Case-04-Curated-Automation-Remediation",
    "README-AIOps-Use-Case-05-System-Drift-Policy-Enforcement",
    "README-AIOps-Use-Case-06-Self-Healing-Infrastructure",
]
NETWORK_CHILDREN = [
    "README-Network-Use-Case-01-Config-Backup-Restore",
    "README-Network-Use-Case-02-Inventory-Audits-Reports",
    "README-Network-Use-Case-03-Configuration-Hygiene",
    "README-Network-Use-Case-04-Compliance-Drift",
    "README-Network-Use-Case-05-Sources-of-Truth",
    "README-Network-Use-Case-06-Network-Health-Checks",
    "README-Network-Use-Case-07-Network-OS-Upgrades",
    "README-Network-Use-Case-08-Event-Driven-Troubleshooting",
    "README-Network-Use-Case-09-Provisioning-Retirement-Migration",
]
SECURITY_CHILDREN = [
    "README-Security-Use-Case-01-Compliance",
    "README-Exposure-Reporting",  # Implementation Guide; old UC02 path redirects here
    "README-Security-Use-Case-03-Patching",
    "README-Security-Use-Case-04-Mitigation-Before-Patching",
    "README-Security-Use-Case-05-Hardening-Baselines",
    "README-Security-Use-Case-06-Zero-Trust-App-Deployment",
    "README-Security-Use-Case-07-Orchestrated-Incident-Response",
    "README-Security-Use-Case-08-Orchestrated-Patching",
]
VIRT_CHILDREN = [
    "README-Virtualization-Use-Case-01-Discover-and-Analyze",
    "README-Virtualization-Use-Case-02-Pre-Migration-Validation",
    "README-Virtualization-Use-Case-03-MTV-Migration-Orchestration",
    "README-Virtualization-Use-Case-04-VM-Provisioning",
    "README-Virtualization-Use-Case-05-Guest-OS-and-Apps",
    "README-Virtualization-Use-Case-06-Snapshot-and-Backup",
    "README-Virtualization-Use-Case-07-Patch-and-Package-Management",
    "README-Virtualization-Use-Case-08-Lifecycle-Management",
    "README-Virtualization-Use-Case-09-Event-Driven-Remediation",
]
CHILDREN = {
    "README-AIOps": AIOPS_CHILDREN,
    "README-Network-Automation": NETWORK_CHILDREN,
    "README-Security-Automation": SECURITY_CHILDREN,
    "README-Virtualization": VIRT_CHILDREN,
}


def normalize_owner(name: str, email: str) -> str | None:
    for key in (email.lower().strip(), name.lower().strip()):
        if key in OWNER_MAP:
            return OWNER_MAP[key]
    if "github-actions" in email.lower() or "github-actions" in name.lower():
        return None
    # last resort: camel-ish from name is avoided; use email local-part
    local = email.split("@", 1)[0].split("+", 1)[0]
    if local and local != "users":
        return local
    cleaned = re.sub(r"[^a-zA-Z0-9_-]", "", name)
    return cleaned or None


def git_first_author(path: str) -> str | None:
    out = subprocess.check_output(
        ["git", "log", "--follow", "--diff-filter=A", "--format=%an|%ae", "--", path],
        text=True,
        cwd=ROOT,
    ).strip().splitlines()
    if out:
        name, email = out[-1].split("|", 1)
        owner = normalize_owner(name, email)
        if owner:
            return owner
    lines = subprocess.check_output(
        ["git", "log", "--follow", "--format=%an|%ae", "--", path],
        text=True,
        cwd=ROOT,
    ).strip().splitlines()
    if not lines:
        return None
    top = Counter(lines).most_common(1)[0][0]
    name, email = top.split("|", 1)
    return normalize_owner(name, email)


def card_type(tags: list[str]) -> str:
    if "foundational" in tags:
        return "foundational"
    if "implementation" in tags:
        return "implementation"
    if "solution" in tags:
        return "solution"
    return "solution"


def detect_redirects() -> dict[str, str]:
    redirects = {
        "README-ZTA": "README-ZTA-with-AAP",
        "README-ServiceNow-ITSM": "README-AIOps-ServiceNow",
        "README-NetBox-SoT-EDA-Config": "README-NetBox-EDA",
        "README-NetBox-WAN-EDA-Failover": "README-NetBox-EDA",
        "README-BruteForce-AAP": "README-Splunk-Security-EDA",
        "README-CVE-defend-contain-comply": "README-Splunk-Security-EDA",
        "README-AIOps-Ticket-Enrichment": "README-AIOps-Use-Case-01-Incident-Ticket-Enrichment",
        "README-best-practices": "best-practices",
        "README-Lightwell-Neuromancer-CVE-Routing": "README-AO-driven-CVE-routing",
    }
    for path in ROOT.glob("README*.md"):
        head = path.read_text(errors="ignore")[:800]
        if 'http-equiv="refresh"' not in head:
            continue
        match = re.search(r'url=([^"#\s>]+)', head)
        if not match:
            continue
        target = match.group(1).replace(".html", "").replace(".md", "")
        redirects[path.stem] = target
    return redirects


def parse_cards() -> tuple[dict[str, str], dict[str, list[str]]]:
    text = INDEX.read_text()
    cards = re.findall(r'<a href="\{\{ \'/([^\']+)\'[^>]*data-tags="([^"]*)"', text)
    status: dict[str, str] = {}
    tags_map: dict[str, list[str]] = {}
    for href, tags_raw in cards:
        tags = [x.strip() for x in tags_raw.split(",") if x.strip()]
        tags_map[href] = tags
        if "published" in tags:
            status[href] = "published"
        elif "wip" in tags:
            status[href] = "wip"
        else:
            status[href] = "meta"
    return status, tags_map


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--keep-owners",
        action="store_true",
        help="Preserve owner and co_owners from an existing guides-catalog.json",
    )
    args = parser.parse_args()

    existing_owners: dict[str, str | None] = {}
    existing_co_owners: dict[str, list[str]] = {}
    if args.keep_owners and OUT.exists():
        prev = json.loads(OUT.read_text())
        for g in prev.get("guides", []):
            existing_owners[g["slug"]] = g.get("owner")
            existing_co_owners[g["slug"]] = list(g.get("co_owners") or [])

    card_status, card_tags = parse_cards()
    redirects = detect_redirects()
    parent_of = {child: parent for parent, kids in CHILDREN.items() for child in kids}

    guides: list[dict] = []
    seen: set[str] = set()

    def add(entry: dict) -> None:
        slug = entry["slug"]
        if slug in seen:
            return
        seen.add(slug)
        if args.keep_owners and slug in existing_owners:
            entry["owner"] = existing_owners[slug]
            entry["co_owners"] = existing_co_owners.get(slug, [])
        guides.append(entry)

    for slug, status in sorted(card_status.items()):
        path = f"{slug}.md"
        if not (ROOT / path).exists():
            raise SystemExit(f"catalog card path missing on disk: {path}")
        add(
            {
                "slug": slug,
                "path": path,
                "url": f"{BASE_URL}/{slug}",
                "status": status,
                "type": card_type(card_tags[slug]),
                "owner": git_first_author(path),
                "co_owners": [],
                "parent": parent_of.get(slug),
                "children": CHILDREN.get(slug, []),
                "redirects_to": None,
            }
        )

    for parent, kids in CHILDREN.items():
        parent_status = card_status.get(parent, "wip")
        child_status = "published" if parent_status == "published" else "wip"
        for slug in kids:
            path = f"{slug}.md"
            if not (ROOT / path).exists():
                raise SystemExit(f"use-case path missing on disk: {path}")
            add(
                {
                    "slug": slug,
                    "path": path,
                    "url": f"{BASE_URL}/{slug}",
                    "status": child_status,
                    "type": "use-case",
                    "owner": git_first_author(path),
                    "co_owners": [],
                    "parent": parent,
                    "children": [],
                    "redirects_to": None,
                }
            )

    for slug, target in sorted(redirects.items()):
        path = f"{slug}.md"
        if not (ROOT / path).exists():
            continue
        add(
            {
                "slug": slug,
                "path": path,
                "url": f"{BASE_URL}/{slug}",
                "status": "redirect",
                "type": "redirect",
                "owner": None,
                "co_owners": [],
                "parent": None,
                "children": [],
                "redirects_to": target,
            }
        )

    for path in sorted(ROOT.glob("README*.md")):
        slug = path.stem
        if slug in seen:
            continue
        head = path.read_text(errors="ignore")[:800]
        if 'http-equiv="refresh"' in head:
            match = re.search(r'url=([^"#\s>]+)', head)
            target = match.group(1).replace(".html", "").replace(".md", "") if match else None
            add(
                {
                    "slug": slug,
                    "path": path.name,
                    "url": f"{BASE_URL}/{slug}",
                    "status": "redirect",
                    "type": "redirect",
                    "owner": None,
                    "co_owners": [],
                    "parent": None,
                    "children": [],
                    "redirects_to": target,
                }
            )
            continue
        add(
            {
                "slug": slug,
                "path": path.name,
                "url": f"{BASE_URL}/{slug}",
                "status": "meta",
                "type": "meta",
                "owner": git_first_author(path.name),
                "co_owners": [],
                "parent": None,
                "children": [],
                "redirects_to": None,
            }
        )

    order = {"published": 0, "wip": 1, "redirect": 2, "meta": 3}
    guides.sort(key=lambda g: (order.get(g["status"], 9), g["slug"]))

    previous: dict | None = None
    if OUT.exists():
        previous = json.loads(OUT.read_text())

    # Keep generated date stable when the guides payload is unchanged so
    # scheduled CI does not create no-op commits.
    generated = str(date.today())
    if previous is not None and previous.get("guides") == guides:
        generated = previous.get("generated", generated)

    catalog = {
        "version": 1,
        "generated": generated,
        "base_url": BASE_URL,
        "ingestion": {
            "include": ["published"],
            "exclude": ["wip", "redirect", "meta"],
            "note": (
                "Ingest every entry where status == published. "
                "Owner and co_owners are for TMM ops and may be edited by hand."
            ),
        },
        "guides": guides,
    }

    OUT.write_text(json.dumps(catalog, indent=2) + "\n")
    counts = Counter(g["status"] for g in guides)
    changed = previous is None or previous != catalog
    print(
        f"Wrote {OUT.relative_to(ROOT)} ({len(guides)} entries) {dict(counts)}"
        f"{'' if changed else ' (unchanged)'}"
    )


if __name__ == "__main__":
    main()
