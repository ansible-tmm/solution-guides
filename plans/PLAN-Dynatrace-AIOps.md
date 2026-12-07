# PLAN: Dynatrace + Event-Driven Ansible Solution Guide

Working document for `README-Dynatrace-AIOps.md`. Excluded from Jekyll and from the lychee link check.

## Context

Partner Solution Guide pairing Dynatrace with Event-Driven Ansible, intended for promotion through Red Hat sales and reseller channels. Before this work the repo had no Dynatrace content: no guide, no catalog entry, no logo asset, no partner filter, only seven incidental name-drops in other guides.

Modelled on `README-Instana-AIOps.md` at the user's request, with three deliberate deviations where the published review of that guide recorded a weakness.

### Decisions

| Decision | Choice | Rationale |
|---|---|---|
| Focus | Event-Driven Ansible, not the generic AAP integration | User direction |
| Paths | Both push and pull | Dynatrace genuinely supports both; mirrors the dual-path structure that scored Instana 5/5 on Architecture Clarity |
| Use cases | Three, low/medium difficulty | Predictive capacity and Kubernetes rollback need a Davis forecast analyzer and an SRG-configured cluster respectively; both were cut to narrative to keep the guide reproducible |
| Logo | Official SVG lockups from the Dynatrace brand guidelines | Unmodified vendor artwork; see Open Questions |
| Catalog status | `wip` | User reviews before promotion to `published` |

## Terminology Reference

### Red Hat

| Official Term | Capitalization | Avoid |
|---|---|---|
| automation controller | lowercase | "AAP Controller", "Automation Controller" |
| job template / workflow job template | lowercase | "Job Template" |
| rulebook activation | lowercase | "Rulebook Activation" |
| decision environment / execution environment | lowercase | "Decision Environment" |
| credential | lowercase | "Credential" |
| Event-Driven Ansible | Title case | "EDA Controller" as a standalone noun |
| Ansible Content Collections / Ansible Certified Content | Title case | -- |
| Automation orchestrator (AO) | lowercase o | "Automation Orchestrator" |
| Automation code assistant / Automation intelligent assistant | only "Automation" capitalized | "Ansible Lightspeed Code Assistant" |
| Red Hat Lightspeed | Title case; *curates/publishes*, never "generates with AI" | "Red Hat Insights" |

### Dynatrace

| Official Term | Notes | Avoid |
|---|---|---|
| Dynatrace Intelligence | Current umbrella term for all AI in the platform | Using "Davis AI" as the umbrella |
| Davis | The causal + predictive engine; persists in APIs, scopes, Grail fields | Dropping it entirely |
| Dynatrace Assist | Generative assistant | "Davis CoPilot" (renamed Jan 2026) |
| Dynatrace Security Score | Exposure-aware risk score | "Davis Security Score" |
| OneAgent, Smartscape, Grail, DQL, OpenPipeline, AutomationEngine | Product names, as written | -- |
| problem | Dynatrace's term for a correlated incident | "alert", "incident" when referring to the Dynatrace object |
| Site Reliability Guardian | Title case | "SRG" on first use |

## Research Corrections

Items where an initial assumption or a secondary source was wrong, corrected against primary sources before writing.

| Item | Wrong | Correct | Source |
|---|---|---|---|
| Problems API comment body | `{"comment": "..."}` or `{"content": ..., "context": ...}` | `{"message": "...", "context": "..."}` | Dynatrace Problems API v2 POST comment reference |
| `send-event-to-eda` input key | Unverified inference | `eventData`, alongside `connectionId` | `Dynatrace/community-examples` workflow template |
| `eventData` payload shape | Assumed fixed by Dynatrace | **Author-defined.** Whatever the preceding workflow task returns. This is why the guide pins the contract in a `build_payload` task | Same template; its rulebook matches `event.payload.eventData.problemTitle`, while the collection README matches `event.payload.eventData["event.name"]` |
| AI branding | "Davis AI" as current umbrella | "Dynatrace Intelligence" is the umbrella; Davis is the engine | `docs.dynatrace.com/docs/discover-dynatrace/what-is-dynatrace` |
| Workflow billing | Assumed per-execution | Per **workflow-hour**, accruing from creation whether or not it runs | Dynatrace Automation Workflow consumption docs |
| Integration count | Two, per the user's two doc links | Three. `dt_esa_api` polling is a separate path on neither page | `Dynatrace/Dynatrace-EventDrivenAnsible` README |

The `eventData` finding is the most consequential. Dynatrace's own two published examples use *different* field paths for the same action, because the shape is whatever the workflow author emits. The guide addresses this by defining the contract explicitly and keeping a catch-all debug rule.

## Deviations from the Instana template

Each one targets a weakness recorded against Instana in `opus-review-solution.md`.

| Instana weakness | This guide |
|---|---|
| Section 6 named "Integration Architecture", off-framework | Named `## Dynatrace and Event-Driven Ansible Workflow` |
| PNG diagrams, no Mermaid | Three Mermaid diagrams, no PNGs, no `classDef` |
| DB playbook excerpt stopped short of the fix | Every excerpt runs end to end, including the feedback call |

Plus the three cross-cutting gaps the reviewer flagged across all guides: a companion source repo (Dynatrace's own public examples), cost estimates (DPS workflow-hours, and the fact Path B avoids them), and `ansible-output` syntax highlighting.

## Best Practices Compliance

| # | Framework requirement | Status |
|---|---|---|
| 1 | Outcome-oriented title, type in badge not `<h1>` | Done |
| 2.1 | Problem statement, 2-4 sentences, quantified | Done |
| 2.2 | Hero callout | Partner hero, `--dynatrace` modifier |
| 3 | Background with domain context | Four subsections |
| 4.1 | Components list | AAP / Dynatrace / Optional |
| 4.2 | Who Benefits persona table | Three personas |
| 4.3 | Demos and labs | Five links; no iframe (see Open Questions) |
| 5.1 | AAP version stated | 2.5+, with the reason |
| 5.2 | Collections table with Automation Hub links | Five rows, all linked |
| 5.3 | External systems table | Six rows |
| 5.5 | Operational Impact rating | Medium, plus a per-stage table |
| 5.7 | Cost and resource notes | DPS workflow-hours quantified |
| 6.1 | At least one diagram | Three Mermaid |
| 6.2 | Narrative walkthrough | Per path, plus a comparison table |
| 7.1 | Featured code, not a repo dump | 11 YAML blocks |
| 7.3 | Job template config tables | Three, one per use case |
| 7.4 | Credential and RBAC callouts | Custom credential type + RBAC blockquote |
| 8.1 | Executable test | `curl` against the event stream |
| 8.2 | Verbatim expected output | Two `ansible-output` blocks |
| 8.3 | Troubleshooting, 2-3 minimum | Ten rows |
| 9.1 | Crawl / Walk / Run | Done, with "what to build" |
| 9.2 | Summary | ROI Recap + Measuring Success |
| 9.3 | Next Steps only, no Related Guides | Done |
| -- | No em dashes | Verified |
| -- | Blockquote first line under 12 words | Verified |

## Depth

| Indicator | Minimum | Ideal | This guide | Instana |
|---|---|---|---|---|
| Walkthrough steps | 3 | 5-8 | 9 + 3 use cases | 7 + 3 |
| YAML blocks | 2 | 4-6 | 11 | 8 |
| Diagrams | 1 | 2-3 | 3 Mermaid | 2 PNG |
| Validation scenarios | 1 | 2-3 | 2 paths + 11-row checklist + 10-row troubleshooting | 1 + 9 + 7 |
| Prose words | ~800 | 1500-2500 | ~6,600 | ~5,500 |

Prose runs long. The guide carries two integration paths, two Path A transports, nine setup steps, and three use cases. Every section is load-bearing, but a future pass could tighten Background and the ROI Recap.

## Incorporated review: PR #126

`ansible-tmm/solution-guides#126` (wazzaz) proposed a separate file, `README-AIOps-Dynatrace.md`, containing this guide with an AAP-first naming pass. Stated goal: position AAP as the subscribed product and Event-Driven Ansible as a capability inside it. The positioning changes were merged into this branch and that PR closed with credit.

| Change | Verdict | Note |
|---|---|---|
| AAP-first Overview; EDA named as a capability inside AAP | Adopted | Reworded to avoid ` -- `, which kramdown renders as an en dash |
| "not a separate SKU" in Prerequisites | Adopted | Prevents a licensing misread by resellers |
| "AAP credential" on the rulebook activation | Adopted, corrected | The credential type is literally named `Red Hat Ansible Automation Platform` |
| "Controller URL" marked as a Dynatrace UI label | Adopted | Applied in Step 5 and Step 7b |
| "Event-Driven Ansible controller" as a standalone noun | Removed | Already banned by the terminology table above; the PR caught a live violation |
| Title dropping "Event-Driven Ansible" | Rejected | Guide is scoped to the EDA integration; both paths are EDA paths |
| `automation controller` replaced wholesale with `AAP` | Rejected | Kept where it is the precise component name |
| "Event-Driven Ansible in AAP" in headings | Rejected | Clunky at heading length |
| PNG logos replacing the SVG lockups | Rejected | SVGs are the official unmodified lockups and scale cleanly |
| "Interactive Arcade demo, coming soon" | Rejected | No forward promises in a published guide |

The PR shipped three files against this branch's eight. It omitted the `index.md` card, the `guides-catalog.json` entry, the `.guide-hero-partner--dynatrace` CSS, the `README.md` row, and the AIOps hub row. `scripts/check-guides-catalog.py` would still have passed, because it only validates card-to-catalog agreement and neither was present. The guide would have had no index card and would have been classified `meta`, excluding it from RAG ingestion. Worth remembering: that gap is invisible to CI.

## Open Questions

1. **Logo licensing.** The SVGs are the official unmodified horizontal lockups from `live.standards.site/dynatrace/logo`. Dynatrace's published trademark guidelines state third-party logo use requires express authorization. Route past partner marketing before external promotion.
2. **Demo assets.** Dynatrace hosts its demo videos on `video.dynatrace.com`, not YouTube, so they are text links. The repo's `<iframe>` pattern is YouTube-specific. If Red Hat produces a YouTube or Arcade demo, embed it under `### Demos and Labs`.
3. **Owner.** Promotion to `published` requires a GitHub login in `OWNER_MAP` in `scripts/generate-guides-catalog.py`.
4. **Untested end to end.** Every API shape, field name, and action ID is sourced from vendor documentation or Dynatrace's own published examples, but the full chain has not been run against a live Dynatrace tenant and AAP deployment.

## Future Work

- Predictive remediation as a full use case once a reproducible Davis forecast analyzer setup exists. Currently narrative only, in Background and the Maturity Path "Run" row.
- Site Reliability Guardian post-remediation gate as a worked example rather than a paragraph.
- A companion Red Hat demo repository, which the review notes as the single most common gap across all guides.
