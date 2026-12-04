---
layout: default
title: Guides catalog (RAG and automation)
permalink: /guides-catalog/
---

# Guides catalog

Machine-readable inventory of solution and implementation guides for downstream consumers (RAG ingestion, link checkers, ops).

## Source of truth

- File: [`guides-catalog.json`](guides-catalog.json)
- Raw URL: `https://raw.githubusercontent.com/ansible-tmm/solution-guides/main/guides-catalog.json`

## Ingestion rule

Include every entry where `status == "published"`.

Skip `wip`, `redirect`, and `meta`.

## Status values

| Status | Meaning |
|--------|---------|
| `published` | Validated guide (or published use-case child). Safe for RAG. |
| `wip` | Work in progress. Do not ingest. |
| `redirect` | Stub that points at a merged/renamed guide via `redirects_to`. Do not ingest. |
| `meta` | Authoring or repo docs (best practices, etc.). Do not ingest. |

## Parent / children

Foundational guides may list `children` (use-case deep dives). Each child also has its own `status`. A child is ingestible only when its own `status` is `published` (today AIOps use cases inherit published from the AIOps parent; Network / Security / Virtualization use cases stay `wip` while those parents are WIP).

## Owner

Each non-redirect entry has an `owner` (GitHub login). Owners are seeded from the git author who added the file and may be changed by hand in `guides-catalog.json` at any time.

`co_owners` is a list of additional GitHub logins. It is hand-maintained, not seeded from git. `--keep-owners` preserves both `owner` and `co_owners`.

## Auto-refresh (CI)

On `main`, GitHub Actions regenerates `guides-catalog.json` when [`index.md`](index.md) catalog cards or `README*.md` guide files change (and on a weekly schedule / manual `workflow_dispatch`). The job uses `--keep-owners`, so hand-edited owners and co-owners are preserved; new guides still get a git-seeded owner and an empty `co_owners` list. The bot commits only when the guide list actually changes (`chore: refresh guides-catalog.json`).

## Regenerating

```bash
python3 scripts/generate-guides-catalog.py
# after hand-editing owners:
python3 scripts/generate-guides-catalog.py --keep-owners
python3 scripts/check-guides-catalog.py
```

Keep [`index.md`](index.md) catalog card `published` / `wip` tags aligned with this file. CI validates that sync and auto-refreshes the JSON on `main` as described above.
