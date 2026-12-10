---
layout: default
title: How to contribute
permalink: /contributing/
inline_edit: true
---

<div class="hub-intro-row">
  <p class="guide-types-lead">Anyone can improve these guides -- Red Hat, partners, and customers -- by proposing changes in GitHub. You do not email Word files. You open a pull request, preview on your own GitHub Pages site, and reviewers merge into the live catalog.</p>
  <div class="edit-link-wrap edit-link-wrap--catalog">
    <a href="https://github.com/ansible-tmm/solution-guides/edit/main/{{ page.path }}"
       target="_blank" class="edit-link">
      <i class="fas fa-pencil-alt" aria-hidden="true"></i>
      Edit on GitHub
    </a>
  </div>
</div>

## Why contribute this way

| Old habit | This repo |
|-----------|-----------|
| Email a `.docx` or PDF | Edit markdown in GitHub; history and review stay with the content |
| One person holds the “latest” file | Many people from different companies can work in parallel on branches |
| Preview is “trust me” | You publish a personal GitHub Pages preview from your fork |
| Tool lock-in | Framework files and skills work with Cursor, Claude Code, Codex, and plain GitHub |

**Advantages**

- **Shared source of truth** -- the live site is built from `main`. What you see in the catalog is what reviewers approved.
- **Company-agnostic** -- partners and Red Hat use the same pull request path. No special portal for attachments.
- **AI-friendly** -- best practices, skills, and catalog rules live in the repo. Point an AI client at this project and ask it to draft or fix a guide against the framework.
- **Reviewable** -- every change shows a diff. You can discuss line by line instead of comparing two emailed documents.
- **Safe to experiment** -- forks and branches do not change production until a maintainer merges.

## How this documentation system works

1. **Two guide types** -- [Solution Guides]({{ '/guide-types/' | relative_url }}#solution-guides) (AAP + partner / outcome) and [Implementation Guides]({{ '/guide-types/' | relative_url }}#implementation-guides) (platform deploy, tune, day-2). Pick the type first on the [Best Practices hub]({{ '/best-practices/' | relative_url }}).
2. **Catalog** -- cards on the [home page]({{ '/' | relative_url }}) are the human browse UI. [`guides-catalog.json`]({{ '/guides-catalog/' | relative_url }}) is the machine list for RAG and automation (`published` vs `wip`).
3. **WIP vs published** -- Work in Progress guides can land early with an orange label. Published guides are what downstream tools should ingest.
4. **Pull requests** -- all content changes land through a PR into `ansible-tmm/solution-guides`. Maintainers review structure, links, and validation depth before merge.
5. **GitHub Pages** -- the official site is [ansible-tmm.github.io/solution-guides](https://ansible-tmm.github.io/solution-guides/). Your fork can run the same Jekyll workflow so you see a full prototype before asking for merge.

You do not need to invent a third guide type. If the work does not fit Solution or Implementation, talk to a maintainer before scaffolding.

## Source control in plain language

You do not need to be a developer. You do need these ideas:

| Term | Meaning |
|------|---------|
| **Repository (repo)** | The project folder on GitHub that holds every guide and the site. |
| **Fork** | Your copy of the repo under your GitHub account. Safe sandbox. |
| **Branch** | A named line of work (for example `docs/fix-splunk-validation`). Keeps experiments off `main`. |
| **Commit** | A saved snapshot with a short message explaining why you changed something. |
| **Pull request (PR)** | A request to merge your branch into the shared `main` branch. Reviewers comment, you update, then someone merges. |
| **Merge** | Accepting the PR so the change becomes part of the official site. |

**Typical flow**

```mermaid
graph LR
  fork[Fork the repo] --> branch[Create a branch]
  branch --> edit[Edit markdown]
  edit --> preview[Preview on your Pages]
  preview --> pr[Open a pull request]
  pr --> review[Review and revise]
  review --> merge[Maintainer merges to main]
  merge --> live[Live on ansible-tmm Pages]
```

GitHub’s UI can create the fork, branch, and PR in the browser. You can also use `git` or an AI coding client that drives those steps for you.

## Use AI clients (Cursor, Claude Code, Codex, and others)

This framework is **tool-agnostic**. Cursor, Claude Code, Codex, and similar agents all work if they can read the repo. Point the agent at this project and paste a prompt that names the framework files.

**What to load into context**

- [Best Practices hub]({{ '/best-practices/' | relative_url }}) -- which rubric to use
- [Solution Guide framework]({{ '/README-best-practices' | relative_url }}) or [Implementation Guide framework]({{ '/README-best-practices-implementation' | relative_url }})
- [Guide types]({{ '/guide-types/' | relative_url }}) -- Solution vs Implementation
- [Guides catalog]({{ '/guides-catalog/' | relative_url }}) -- when you add or promote a guide
- An existing guide that looks like yours (copy structure, not marketing fluff)

**Example prompts**

> Read `best-practices.md` and `README-best-practices.md`. Draft a new Solution Guide for [partner / outcome] as `README-[Topic].md` using the starter template. Include a Mermaid workflow, at least two YAML blocks, Validation with expected output, Maturity Path, and Next Steps. Do not invent a third guide type.

> Review `README-[Topic].md` against the Solution Guide rubric. List strengths, weaknesses, and a score table. Fix only the must-fix items (badge, blockquotes, Validation, catalog card tags).

> Retag this guide as an Implementation Guide: update the badge, move the catalog card under Implementation Guides in `index.md`, set `type` to `implementation` in `guides-catalog.json`, and add a Day-2 / Next Steps section if missing.

> Open a PR from my fork branch that only changes the guide markdown and the catalog card. Summarize the diff for reviewers in the PR body.

> Compare my draft to `README-AIOps-ServiceNow.md` and make the Overview use-case table and Validation section match that depth without copying partner-specific content.

**Tips**

- Ask the agent to **follow repo rules** (no em dashes; short blockquote labels; Automation orchestrator spelling; Lightspeed terminology).
- Prefer **small PRs** (one guide or one focused fix) over giant dumps.
- Always **preview** before you request review -- see the fork Pages section below.

## Preview on your own GitHub Pages fork

The site builds with the **Deploy Jekyll with GitHub Pages** workflow on pushes to `main`. You can run the same workflow on a fork so partners see a real prototype URL.

1. **Fork** [ansible-tmm/solution-guides](https://github.com/ansible-tmm/solution-guides) to your account (keep the repository name `solution-guides` so paths stay simple).
2. On the fork, open **Settings → Actions → General** and allow Actions (default workflow permissions are fine for Pages).
3. Open **Settings → Pages**. Under **Build and deployment**, set **Source** to **GitHub Actions** (not “Deploy from a branch”).
4. Push your work to the fork’s `main`, or open the **Actions** tab, select **Deploy Jekyll with GitHub Pages dependencies preinstalled**, and run **workflow_dispatch**.
5. When the workflow succeeds, open the deployment URL. It is usually:

   `https://<your-github-username>.github.io/solution-guides/`

6. Share that URL in the pull request so reviewers can click through diagrams, cards, and Mermaid renders.

**Notes**

- The repo `_config.yml` uses `baseurl: /solution-guides`, which matches that URL shape when the fork keeps the same repo name.
- If Pages shows a 404, wait for the workflow to finish, confirm **Source** is GitHub Actions, and hard-refresh. First enable can take a few minutes.
- Do not point a partner at a private draft site that only you can open. Public fork Pages keeps review honest.

Working on a feature branch? Merge or push that branch to your fork’s `main` when you want the prototype updated, or keep a dedicated `preview` branch and temporarily point the workflow at it (advanced). Most contributors push preview commits to fork `main` and open the PR against `ansible-tmm/solution-guides` from a topic branch.

## Open a pull request against ansible-tmm

1. Push your branch to **your fork**.
2. On GitHub, open **Compare & pull request** into `ansible-tmm/solution-guides` `main`.
3. In the PR body, say what changed, how you previewed it, and whether the guide is **WIP** or ready to publish.
4. Update or add the catalog card in [`index.md`]({{ '/' | relative_url }}) and keep [`guides-catalog.json`]({{ '/guides-catalog/' | relative_url }}) in sync (`wip` or `published`).
5. Respond to review comments with new commits on the same branch (they appear on the same PR).

When a maintainer merges, GitHub Pages on `ansible-tmm` redeploys and the guide is live.

## Before you click Create pull request

- [ ] Guide type is correct (Solution vs Implementation) -- badge matches the card.
- [ ] Structure matches the framework (Validation with expected output; Solution Guides include Maturity Path; Implementation Guides include Day-2 / Next Steps).
- [ ] At least one Mermaid diagram and enough YAML for the rubric (see the relevant best-practices doc).
- [ ] Blockquotes use a short bold label, then a blank quote line, then detail.
- [ ] External links are fine; do not invent a new catalog category without maintainer agreement.
- [ ] WIP guides say Work in Progress on the card and in the guide banner when needed.
- [ ] You previewed on fork Pages (or an equivalent full site build).
- [ ] PR description includes the preview URL.

## Where to go next

| Resource | Use it for |
|----------|------------|
| [Best Practices hub]({{ '/best-practices/' | relative_url }}) | Choose Solution vs Implementation and open the rubric |
| [Guide types]({{ '/guide-types/' | relative_url }}) | Explain the two types to stakeholders |
| [Guide Reviews]({{ '/reviews/' | relative_url }}) | See how published guides were scored |
| [Guides catalog]({{ '/guides-catalog/' | relative_url }}) | Published / WIP inventory for RAG and automation |
| [Open an issue](https://github.com/ansible-tmm/solution-guides/issues/new) | Ask a question before you invest in a large draft |
