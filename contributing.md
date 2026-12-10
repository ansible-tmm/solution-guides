---
layout: default
title: How to contribute
permalink: /contributing/
inline_edit: true
---

<div class="hub-intro-row">
  <p class="guide-types-lead"><strong>Docs as code.</strong> These guides live as markdown in GitHub, the same way software does. You propose a change, preview it on a site built from your fork, and maintainers merge it into the live catalog. No emailed Word files.</p>
  <div class="edit-link-wrap edit-link-wrap--catalog">
    <a href="https://github.com/ansible-tmm/solution-guides/edit/main/{{ page.path }}"
       target="_blank" class="edit-link">
      <i class="fas fa-pencil-alt" aria-hidden="true"></i>
      Edit on GitHub
    </a>
  </div>
</div>

<details class="contribute-details">
  <summary>Why contribute this way? (optional background)</summary>

  | Old habit | This repo |
  |-----------|-----------|
  | Email a `.docx` or PDF | Edit markdown in GitHub; history and review stay with the content |
  | One person holds the "latest" file | People from different companies work in parallel on branches |
  | Preview is "trust me" | You publish a personal [GitHub Pages preview from your fork](#3-preview-on-your-github-pages-fork) |
  | Tool lock-in | Framework files work with Cursor (now Grok Build), Claude Code, Codex, and plain GitHub |

  **Advantages**

  - **Shared source of truth** -- the live site is built from `main`. What you see in the catalog is what reviewers approved.
  - **Company-agnostic** -- partners and Red Hat use the same pull request path. No special portal for attachments.
  - **AI-friendly** -- best practices and catalog rules live in the repo. Point an AI client at this project and ask it to draft or fix a guide against the framework.
  - **Reviewable** -- every change shows a diff. Discuss line by line instead of comparing two emailed documents.
  - **Safe to experiment** -- forks and branches do not change production until a maintainer merges.

</details>

<details class="contribute-details">
  <summary>Source control in plain language (optional background)</summary>

  You do not need to be a developer. These terms are enough to follow the steps below:

  | Term | Meaning |
  |------|---------|
  | **Repository (repo)** | The project on GitHub that holds every guide and the site. |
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

</details>

## How this documentation system works

Reference -- read once, then follow the numbered steps.

1. **Two guide types** -- [Solution Guides]({{ '/guide-types/' | relative_url }}#solution-guides) (AAP + partner / outcome) and [Implementation Guides]({{ '/guide-types/' | relative_url }}#implementation-guides) (platform deploy, tune, day-2). Pick the type first on the [Best Practices hub]({{ '/best-practices/' | relative_url }}).
2. **Catalog** -- cards on the [home page]({{ '/' | relative_url }}) are the human browse UI. [`guides-catalog.json`]({{ '/guides-catalog/' | relative_url }}) is the machine list for RAG and automation (`published` vs `wip`).
3. **WIP vs published** -- Work in Progress guides can land early with an orange label. Published guides are what downstream tools should ingest.
4. **Pull requests** -- all content changes land through a PR into `ansible-tmm/solution-guides`. Maintainers review structure, links, and validation depth before merge.
5. **GitHub Pages** -- the official site is [ansible-tmm.github.io/solution-guides](https://ansible-tmm.github.io/solution-guides/). Your fork can run the same Jekyll workflow so you see a full prototype before asking for merge. See [step 3](#3-preview-on-your-github-pages-fork).

You do not need to invent a third guide type. If the work does not fit Solution or Implementation, talk to a maintainer before scaffolding.

## Use AI clients (Cursor / Grok Build, Claude Code, Codex, and others)

This framework is **tool-agnostic**. **Cursor** (the desktop app is also branded **Grok Build**), **Claude Code**, **Codex**, and similar agents all work if they can read the repo. Point the agent at this project and paste a prompt that names the framework files.

**What to load into context**

- [Best Practices hub]({{ '/best-practices/' | relative_url }}) -- which rubric to use
- [Solution Guide framework]({{ '/README-best-practices' | relative_url }}) or [Implementation Guide framework]({{ '/README-best-practices-implementation' | relative_url }})
- [Guide types]({{ '/guide-types/' | relative_url }}) -- Solution vs Implementation
- [Guides catalog]({{ '/guides-catalog/' | relative_url }}) -- when you add or promote a guide
- An existing guide that looks like yours (copy structure, not marketing fluff)

### Example prompts

Copy one of these into your AI client. Replace the bracketed placeholders.

```text
Read best-practices.md and README-best-practices.md. Draft a new Solution Guide for [partner / outcome] as README-[Topic].md using the starter template. Include a Mermaid workflow, at least two YAML blocks, Validation with expected output, Maturity Path, and Next Steps. Do not invent a third guide type.
```

```text
Review README-[Topic].md against the Solution Guide rubric. List strengths, weaknesses, and a score table. Fix only the must-fix items (badge, blockquotes, Validation, catalog card tags).
```

```text
Retag this guide as an Implementation Guide: update the badge, move the catalog card under Implementation Guides in index.md, set type to implementation in guides-catalog.json, and add a Day-2 / Next Steps section if missing.
```

```text
Open a PR from my fork branch that only changes the guide markdown and the catalog card. Summarize the diff for reviewers in the PR body. Include my fork Pages preview URL.
```

```text
Compare my draft to README-AIOps-ServiceNow.md and make the Overview use-case table and Validation section match that depth without copying partner-specific content.
```

**Tips**

- Ask the agent to **follow repo rules** (no em dashes; short blockquote labels; Automation orchestrator spelling; Lightspeed terminology).
- Prefer **small PRs** (one guide or one focused fix) over giant dumps.
- Always [preview on your fork Pages](#3-preview-on-your-github-pages-fork) before you request review.

## 1. Fork and create a branch

1. **Fork** [ansible-tmm/solution-guides](https://github.com/ansible-tmm/solution-guides) to your GitHub account (keep the name `solution-guides`).
2. Create a branch for your change (for example `docs/add-partner-guide` or `docs/fix-validation`).
3. Edit the guide markdown (and catalog card when needed) on that branch.

## 2. Edit the guide (with or without AI)

Follow the framework for your type on the [Best Practices hub]({{ '/best-practices/' | relative_url }}). Use an AI client with the [example prompts](#example-prompts) if you want help drafting or reviewing. Keep commits focused and explain *why* in the commit message.

## 3. Preview on your GitHub Pages fork

The site builds with the **Deploy Jekyll with GitHub Pages** workflow on pushes to `main`. Run the same workflow on your fork so reviewers get a real prototype URL.

1. On the fork, open **Settings → Actions → General** and allow Actions.
2. Open **Settings → Pages**. Under **Build and deployment**, set **Source** to **GitHub Actions** (not "Deploy from a branch").
3. Push your work to the fork’s `main`, or open **Actions**, select **Deploy Jekyll with GitHub Pages dependencies preinstalled**, and run **workflow_dispatch**.
4. When the workflow succeeds, open:

   `https://<your-github-username>.github.io/solution-guides/`

5. Put that URL in your pull request description.

**Notes**

- `_config.yml` uses `baseurl: /solution-guides`, which matches that URL when the fork keeps the same repo name.
- If Pages shows a 404, wait for the workflow to finish, confirm **Source** is GitHub Actions, and hard-refresh.
- Prefer a public fork preview so partners and reviewers can open the same link.

Most contributors push preview commits to fork `main` and open the PR against `ansible-tmm/solution-guides` from a topic branch.

## 4. Open a pull request against ansible-tmm

1. Push your topic branch to **your fork**.
2. On GitHub, open **Compare & pull request** into `ansible-tmm/solution-guides` `main`.
3. In the PR body, say what changed, link your [fork Pages preview](#3-preview-on-your-github-pages-fork), and whether the guide is **WIP** or ready to publish.
4. Update or add the catalog card in [`index.md`]({{ '/' | relative_url }}) and keep [`guides-catalog.json`]({{ '/guides-catalog/' | relative_url }}) in sync (`wip` or `published`).
5. Respond to review comments with new commits on the same branch.

When a maintainer merges, GitHub Pages on `ansible-tmm` redeploys and the guide is live.

## 5. Before you click Create pull request

Concentrate on these three. Full writing and scoring rules live on the framework pages -- do not treat this list as the whole rubric.

1. **Right type and card** -- Solution vs Implementation badge matches the catalog card (`wip` or `published` as appropriate). See [guide types]({{ '/guide-types/' | relative_url }}) and [guides catalog]({{ '/guides-catalog/' | relative_url }}).
2. **Framework depth** -- Validation with expected output; Solution Guides include Maturity Path; Implementation Guides include Day-2 / Next Steps. See the [Best Practices hub]({{ '/best-practices/' | relative_url }}).
3. **Preview URL in the PR** -- You built the site on [your fork Pages](#3-preview-on-your-github-pages-fork) and linked that URL in the PR description.

## Where to go next

| Resource | Use it for |
|----------|------------|
| [Best Practices hub]({{ '/best-practices/' | relative_url }}) | Choose Solution vs Implementation and open the rubric |
| [Guide types]({{ '/guide-types/' | relative_url }}) | Explain the two types to stakeholders |
| [I need help -- open an issue](https://github.com/ansible-tmm/solution-guides/issues/new) | Questions are welcome before you invest in a large draft |
