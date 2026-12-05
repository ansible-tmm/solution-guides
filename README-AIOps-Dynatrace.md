{% raw %}
<div class="guide-header">

<h1>Automated Incident Remediation with Dynatrace and Ansible Automation Platform</h1>

<span class="guide-type-badge guide-type-badge--solution"><i class="fas fa-check-circle" aria-hidden="true"></i> Solution Guide</span>

</div>

<style>
  div#toc {
    display: none;
  }
</style>

<div class="guide-hero-callout guide-hero-partner guide-hero-partner--dynatrace" role="img" aria-label="Ansible Automation Platform and Dynatrace">
  <img src="assets/images/logos/aap-ansible-icon.png" alt="" class="guide-hero-callout__icon" width="36" height="36">
  <span class="guide-hero-partner__plus" aria-hidden="true">+</span>
  <span class="guide-hero-partner__partner card-partner-logo-set">
    <img src="assets/images/logos/dynatrace-logo.png" alt="Dynatrace" class="card-partner-logo card-partner-logo--light" width="180" height="32">
    <img src="assets/images/logos/dynatrace-logo-dark.png" alt="" class="card-partner-logo card-partner-logo--dark" aria-hidden="true" width="180" height="32">
  </span>
</div>

## Overview

When a service degrades, Dynatrace does not just report that something is wrong. It correlates the symptoms across the dependency map and names the single entity that caused them, which services are affected downstream, and how severe the impact is. Detection is only half the job. In most organizations the response to a Dynatrace problem is still a page to an on-call engineer who reads the root cause, opens a playbook, and runs the same remediation they ran last month.

That remediation usually already exists as Ansible automation. Service restarts, connection-pool recycling, log reclamation, and patch runs are built by the teams who own the infrastructure, reviewed through pull requests, and promoted through change management. Customers trust **Ansible Automation Platform (AAP)** for that governed execution. **Event-Driven Ansible (EDA)** is the event-to-automation **integration pattern inside AAP** -- not a separate product -- that turns the existing library into a **governed remediation layer Dynatrace can trigger directly**. A rulebook matches the problem to the right job template, AAP executes it with full RBAC and credential isolation, and the result is posted back onto the Dynatrace problem timeline.

This guide covers both directions Dynatrace can drive the Event-Driven Ansible pattern in AAP: **Dynatrace pushes** problems into AAP through the Red Hat Ansible workflow action, or **AAP pulls** them from the Dynatrace Problems API. Both are generally available, both run the same remediation content, and both can run side by side.

**Business value:** MTTR drops from hours of manual triage to minutes of automated response. Alert fatigue falls because only novel or unresolvable problems reach a human. Every remediation carries a compliance-ready audit trail recording who triggered it, what changed, and whether it passed. For revenue-critical workloads, automated remediation converts observability spend into measurable uptime.

**Technical value:** Remediation stays governed. Job templates are RBAC-scoped so only authorized teams can trigger them, credentials are injected at runtime and never appear in playbooks or logs, and entity tags in Dynatrace act as an allowlist controlling which hosts are eligible for automated action at all. The feedback loop is closed through the Dynatrace Events and Problems APIs, so operators see remediation on the same timeline as the problem that caused it.

## Background

### The AIOps gap: detection without remediation

Modern observability platforms are very good at detecting anomalies, identifying root cause, and correlating events across a dependency graph. Without an automation layer to act on those signals, the output is dashboards and alert noise. Observability only pays for itself when it connects to remediation, and that remediation has to be governed, auditable, and identical across teams and shifts.

### Event-Driven Ansible in AAP: turning problems into governed remediation

Enterprises have already invested heavily in Ansible automation. The challenge is not writing more playbooks. It is connecting the right playbook to the right signal at the right time, without a human in the middle interpreting the alert and locating the automation that answers it.

The <a target="_blank" href="https://www.redhat.com/en/technologies/management/ansible/event-driven-ansible">Event-Driven Ansible</a> pattern in **Ansible Automation Platform** closes that gap:

- **Rulebooks** replace manual triage with deterministic routing. A condition matches the incoming Dynatrace problem on name, category, severity, or entity, and fires the matching job template. The routing logic is version-controlled in Git and reviewable like any other code.
- **Source plugins** connect EDA to the event producer. Dynatrace ships two in a certified collection, covering both the push and the pull direction.
- **Decision environments** are containerized, reproducible runtimes for rulebooks, so a rulebook behaves identically in development and production.
- **AAP** executes the remediation with RBAC, credential injection, and a full audit record. The governance is the same whether a human or Dynatrace started the job.
- **Approval nodes** in a workflow job template let high-impact remediations require human sign-off even when triggered automatically.

### Dynatrace: the detection layer

[Dynatrace](https://www.dynatrace.com/) provides the detection and causal analysis that feeds the automation layer:

- **OneAgent** auto-discovers and instruments hosts, runtimes, containers, and services without per-service configuration.
- **Smartscape** maintains a live topology of every dependency, which is what makes root-cause identification causal rather than statistical.
- **Dynatrace Intelligence** is the AI that analyzes that telemetry. Its causal AI collapses a storm of correlated symptoms into a single problem with one root-cause entity, and its predictive AI forecasts where a metric is heading, which is what makes preventive remediation possible.
- **Grail and DQL** store and query observability data, so a workflow can enrich a problem with log or metric context before handing it to automation.
- **AutomationEngine and Workflows** orchestrate what happens after detection, including the Red Hat Ansible actions this guide uses.

> **Note:** You will still see "Davis" in configuration.
>
> Dynatrace Intelligence is the current name for what was previously branded Davis AI. **Davis** remains in place throughout APIs, token scopes, Grail fields, and workflow filters such as `event.kind == "DAVIS_PROBLEM"`.

### Why Dynatrace and Ansible Automation Platform fit together

Dynatrace answers *what broke, why, and its severity*. The Event-Driven Ansible pattern in AAP answers *which trusted automation responds, and under what guardrails*.

That split matters for governance. Dynatrace is not given credentials to your fleet, and it never executes anything on a managed host. It emits a structured event. Everything that touches production runs inside **AAP** under its existing RBAC model, using credentials Dynatrace never sees. An auditor reviewing an automated remediation sees exactly the same evidence trail as for an operator-initiated job.

Dynatrace also ships and certifies the Ansible content itself. The <a target="_blank" href="https://console.redhat.com/ansible/automation-hub/collections/published/dynatrace/event_driven_ansible/details">dynatrace.event_driven_ansible</a> collection is Red Hat Ansible Certified Content, entitled to support through your Ansible Automation Platform subscription rather than only through community channels.

## Solution

### Components

**Ansible Automation Platform (AAP), the automation layer:**

- <a target="_blank" href="https://www.redhat.com/en/technologies/management/ansible">**Ansible Automation Platform API**</a>: governed job template execution with RBAC, credential injection, audit trail, and approval workflows
- <a target="_blank" href="https://www.redhat.com/en/technologies/management/ansible/event-driven-ansible">**Event-Driven Ansible pattern in AAP**</a>: rulebook conditions, event-stream ingestion, and `run_job_template` actions
- <a target="_blank" href="https://console.redhat.com/ansible/automation-hub/collections/published/dynatrace/event_driven_ansible/details">**dynatrace.event_driven_ansible**</a>: the certified collection providing the `dt_webhook` and `dt_esa_api` source plugins

**Dynatrace, the detection layer:**

- <a target="_blank" href="https://www.dynatrace.com/platform/">**Dynatrace**</a>: OneAgent instrumentation, Smartscape topology, and Dynatrace Intelligence causal and predictive AI
- <a target="_blank" href="https://docs.dynatrace.com/docs/analyze-explore-automate/workflows">**Workflows and AutomationEngine**</a>: problem-triggered orchestration, enrichment, and the Red Hat Ansible actions
- <a target="_blank" href="https://www.dynatrace.com/hub/detail/red-hat-ansible-for-workflows-preview/">**Red Hat Ansible app**</a>: the Dynatrace Hub app providing the `send-event-to-eda` workflow action

**Optional:**

- <a target="_blank" href="https://docs.dynatrace.com/docs/setup-and-configuration/edgeconnect">**EdgeConnect**</a>: outbound-only tunnel for reaching an Ansible Automation Platform deployment behind a firewall
- <a target="_blank" href="https://docs.dynatrace.com/docs/deliver/site-reliability-guardian">**Site Reliability Guardian**</a>: objective-based validation gate that confirms a remediation actually worked

### Who Benefits

| Persona | Challenge | What They Gain |
|---------|-----------|---------------|
| **IT Ops Engineer / SRE** | Paged at 3am for a Dynatrace problem whose fix is a playbook that has already run dozens of times | The same tested playbooks they already trust, triggered automatically from the problem that would have paged them. Nothing new to write, just a faster path to execution |
| **Automation Architect** | A mature automation library sits disconnected from observability, invoked only when a human decides to invoke it | Two production-ready integration patterns connecting existing job templates to Dynatrace problems, with entity-tag scoping, RBAC, credential isolation, and approval gates |
| **IT Manager / Director** | MTTR measured in hours despite owning both an observability platform and an automation platform; no audit trail linking detection to remediation | Existing investment in both platforms delivers more value. Remediations that were manual now complete in minutes with a full audit record, and uptime improvements map directly to SLA and revenue outcomes |

### Demos and Labs

- <a target="_blank" href="https://github.com/Dynatrace/community-examples/tree/main/workflows/red-hat-ansible-auto-remediation">Dynatrace community examples: Red Hat Ansible auto-remediation</a>, with importable workflow templates, a reference rulebook and playbook, and a tutorial notebook that walks the setup end to end
- <a target="_blank" href="https://github.com/Dynatrace/Dynatrace-EventDrivenAnsible">Dynatrace Event-Driven Ansible collection (GitHub)</a>, the source for both source plugins, with example rulebooks
- <a target="_blank" href="https://video.dynatrace.com/watch/RrbhswHLXuobGYi5tZ3fH2?chapter=1">Red Hat: The value of automation with Red Hat and Dynatrace</a>
- <a target="_blank" href="https://video.dynatrace.com/watch/zuNp5s6UtN9Xdfy9mW5Jvz?chapter=1">Deployment automation and self-healing with Dynatrace and Ansible</a>
- <a target="_blank" href="https://www.redhat.com/en/blog/quickly-identify-and-automatically-remediate-issues-your-it-environment">Red Hat: Quickly identify and automatically remediate issues in your IT environment</a>
- Interactive Arcade demo -- *coming soon* (Red Hat team)

## Prerequisites

### Red Hat Ansible Automation Platform

Customers need an **Ansible Automation Platform** subscription. Event-Driven Ansible capabilities used in this guide are included in that platform -- not a separate SKU.

**Ansible Automation Platform 2.5+** is required for the Event-Driven Ansible pattern in AAP and for simplified event routing (event streams), which removes the need for a custom decision environment on the push path.

### Featured Ansible Content Collections

| Collection | Source | Purpose |
|-----------|--------|---------|
| [`dynatrace.event_driven_ansible`](https://console.redhat.com/ansible/automation-hub/collections/published/dynatrace/event_driven_ansible/details) | Red Hat automation hub / Ansible Galaxy | `dt_webhook` and `dt_esa_api` EDA source plugins |
| [`ansible.eda`](https://console.redhat.com/ansible/automation-hub/repo/published/ansible/eda/) | Ansible Certified Content (bundled) | Event-stream source mapping, event filters |
| [`ansible.controller`](https://console.redhat.com/ansible/automation-hub/repo/published/ansible/controller/) | Ansible Certified Content | Job template and RBAC configuration as code |
| [`ansible.posix`](https://console.redhat.com/ansible/automation-hub/repo/published/ansible/posix/) | Ansible Certified Content | Host-level remediation tasks (Use Case 2) |
| [`dynatrace.oneagent`](https://console.redhat.com/ansible/automation-hub/collections/published/dynatrace/oneagent/details) | Red Hat automation hub | Optional Day 1 OneAgent deployment across the fleet |

### External Systems

| System | Required | Notes |
|--------|----------|-------|
| Dynatrace SaaS or Managed | Yes | Access token with `events.ingest`, `problems.read`, `problems.write` |
| Event-Driven Ansible in AAP | Yes | Rulebook activations and event streams |
| AAP job templates and API | Yes | Executes every remediation; job template execute permission for the EDA service account |
| Dynatrace Workflows | Path A only | Used to filter, enrich, and forward the problem to EDA |
| EdgeConnect | Optional | Required only if Dynatrace SaaS cannot reach your AAP gateway directly |
| Dynatrace Application Security | Use Case 3 only | Separately licensed module providing Runtime Vulnerability Analytics |

### Technical Requirements

Ansible Automation Platform supplies the entire runtime for this solution. The Event-Driven Ansible pattern, job execution, and the supported decision and execution environments all ship with the AAP subscription, so there is no separate Ansible runtime to install, patch, or support.

The component versions below are listed for completeness. The Red Hat base images already satisfy them, and they only become something you handle directly when you build the custom decision environment in Step 8.

| Component | Version | Where it comes from |
|-----------|---------|---------------------|
| Ansible Automation Platform | 2.5+ | The platform this solution runs on |
| ansible-core | 2.15+ | Supplied by the AAP decision and execution environments |
| Python | 3.9+ | Supplied by the Red Hat base images |
| `aiohttp` | Current | Added when building the custom decision environment, for the Dynatrace source plugins |

Networking: Path A needs Dynatrace SaaS to reach the AAP gateway, either directly or through EdgeConnect. Path B needs only outbound access from AAP to your Dynatrace tenant.

**Operational Impact:** Medium. Remediation playbooks modify running production services. Validate every job template in a non-production environment, and keep approval gates in place until a pattern has proven itself.

### Resource Notes

- **Event-Driven Ansible** is included in the Ansible Automation Platform subscription. Size AAP per standard <a target="_blank" href="https://docs.redhat.com/en/documentation/red_hat_ansible_automation_platform/2.5/html/planning_your_installation/">AAP planning guidance</a>.
- **Dynatrace Workflows** is used by Path A only. Path B needs nothing on the Dynatrace side beyond an access token.
- **EdgeConnect**, if required, runs comfortably in about 1 GB of memory and 1 CPU.
- No GPU or inference endpoint is required. The causal analysis that selects the remediation happens inside Dynatrace before the event ever reaches EDA.

Licensing for Dynatrace Workflows and Application Security depends on your Dynatrace subscription. Confirm entitlement with your Dynatrace account team before planning a rollout.

## Dynatrace and Ansible Automation Platform Workflow

Both paths share the same shape: Dynatrace detects, EDA decides, AAP acts, and the result returns to the Dynatrace timeline. They differ only in how the problem reaches the rulebook.

```mermaid
graph TD
  A([OneAgent telemetry]) --> B[Dynatrace causal analysis]
  B --> C{"How does EDA learn of it?"}
  C -->|Path A: push| D[Dynatrace Workflows<br/>send-event-to-eda]
  C -->|Path B: pull| E[EDA dt_esa_api<br/>polls Problems API]
  D --> F[Rulebook condition match]
  E --> F
  F --> G[AAP<br/>job template]
  G --> H([Result posted back<br/>to Dynatrace])
```

### Operational Impact per Stage

Setup differs by path, so the two are rated separately. Everything from the rulebook onward is shared.

**Path A setup**

| Stage | Impact | Why |
|-------|--------|-----|
| Dynatrace access token | None | Credential creation only |
| Job templates and RBAC scoping | None | No change to running systems |
| Event stream and credential in AAP | None | Creates an endpoint; nothing listens on a host |
| Hub app install and connection | Low | Grants the app permissions inside Dynatrace |
| Workflow with entity-tag filter | Low | Defines which problems are eligible; no production change |
| Rulebook activation | Low | Starts a listener; takes no action until a rule matches |

**Path B setup**

| Stage | Impact | Why |
|-------|--------|-----|
| Dynatrace access token | None | Credential creation only |
| Job templates and RBAC scoping | None | No change to running systems |
| Custom decision environment build | None | Builds and pushes a container image |
| Rulebook activation with `dt_esa_api` | Low | Read-only polling of the Problems API |

**Shared, once a rule matches**

| Stage | Impact | Why |
|-------|--------|-----|
| Use Case 1: Service restart | Medium | Restarts a running service, validated by health check |
| Use Case 2: CPU saturation | Medium | Restarts the offending unit, validated by load average |
| Use Case 3: Vulnerability patching | High | Patches and may reboot production hosts; keep approval gates |
| Closing the loop | None | Writes annotations and comments into Dynatrace only |

### Path A: Dynatrace Workflows pushes to Event-Driven Ansible in AAP

A Dynatrace problem triggers a workflow. The workflow can enrich the problem first by resolving the owning team, running a DQL query, or attaching entity detail, and then hands a JSON payload to EDA with the `send-event-to-eda` action.

```mermaid
graph LR
  A([Davis problem opens]) --> B[Workflow eventTrigger<br/>filters on tag and category]
  B --> C[Enrich: owners, entity, DQL]
  C --> D[send-event-to-eda]
  D --> E[EDA rulebook matches]
  E --> F([run_job_template])
```

Path A is the richer of the two, and worth the extra setup for four reasons:

- **It fires the moment the problem opens**, rather than waiting for the next poll.
- **Entity tags govern eligibility.** Only entities tagged for automated remediation are forwarded, so adding a host to the programme is a tag change owned by the observability team, reviewable and instantly reversible, with no rulebook edit and no redeployment.
- **The problem arrives enriched.** The workflow can resolve the owning team, attach entity detail, or run a DQL query first, so the rulebook and the playbook both receive context the raw problem does not carry.
- **One trigger can fan out.** The same workflow that calls EDA can open a ServiceNow incident and post to Slack, so the humans are informed in parallel with the fix rather than after it.

#### Event streams or dt_webhook

Path A has two transports. Pick one before you build the rulebook, because the activation differs.

| | Event streams (recommended) | `dt_webhook` source plugin |
|---|---|---|
| **Requires** | AAP 2.5+ | Any EDA version |
| **Decision environment** | Stock Red Hat decision environment | Custom image containing `dynatrace.event_driven_ansible` |
| **Endpoint** | `https://<aap-gateway>/eda-event-streams/api/eda/v1/external_event_stream/<uuid>/post` | `http://<eda-host>:<port>` |
| **Authentication** | `Token Event Stream` credential, `Authorization` header | `token` argument in the rulebook source |
| **Inbound port** | None beyond the existing AAP gateway | A dedicated listener port per rulebook |
| **Maintenance** | No image to rebuild when the collection updates | Rebuild and repush the decision environment |
| **Best for:** | Any AAP 2.5+ deployment | Pre-2.5 estates, or when you need a dedicated listener |

### Path B: Event-Driven Ansible in AAP pulls from Dynatrace

The `dt_esa_api` source plugin polls the Dynatrace Problems API on an interval and emits each open problem as an event. Nothing is configured on the Dynatrace side beyond an access token, and no inbound connectivity to AAP is needed at all.

```mermaid
graph LR
  A([Dynatrace problem opens]) --> B[dt_esa_api polls<br/>Problems API]
  B --> C[Rulebook condition<br/>on event.title]
  C --> D([run_job_template])
  D --> E[Comment posted<br/>to the problem]
```

Path B trades that richness for reach and independence:

- **No inbound connectivity.** EDA dials out to Dynatrace, so nothing has to reach into your network and there is no firewall rule or EdgeConnect deployment to justify.
- **It works where Path A cannot**, including Dynatrace Managed deployments and environments where the Workflows app is not in use.
- **The automation team owns the whole integration.** Routing lives entirely in the rulebook, in Git, with no dependency on configuration held in the Dynatrace tenant.

### When to Use Which Path

| Path A: Dynatrace pushes | Path B: EDA pulls |
|---|---|
| Dynatrace filters and enriches before automation sees the event | EDA receives the raw problem and does all filtering in the rulebook |
| One workflow can fan out to EDA, Slack, ServiceNow, and email together | Remediation only; notifications handled elsewhere |
| Remediation scoped by Dynatrace entity tags, managed by the observability team | Scoped by rulebook conditions, managed by the automation team |
| Fires as the problem opens | Polling interval, 60 seconds by default |
| Requires inbound reachability to the AAP gateway, or EdgeConnect | Outbound only from EDA, with no inbound exposure |
| Needs the Workflows app in the Dynatrace tenant | Needs only an access token |
| **Best for:** multi-system orchestration and tag-governed remediation | **Best for:** restricted networks and Dynatrace Managed |

**Together:** both paths run the same rulebooks and the same job templates. Build the remediation once and choose the trigger per environment.

> **Tip:** Both paths execute through AAP.
>
> RBAC policies, credential types, audit trail, and approval workflows are identical no matter which path fired the job template.

## Solution Walkthrough

### Part 1: Shared setup

#### Step 1: Create a Dynatrace access token

**Operational Impact:** None

In Dynatrace, go to **Settings > Platform > Access tokens > Generate new token** and grant the scopes you need:

| Scope | Needed for |
|-------|-----------|
| `events.ingest` | Posting remediation annotations back to Dynatrace |
| `problems.read` | Path B polling, and reading problem detail |
| `problems.write` | Commenting on and closing problems |

Store the token immediately. Dynatrace does not display it again.

#### Step 2: Create the remediation job templates and scope them with RBAC

**Operational Impact:** None

Create one job template per remediation in AAP before wiring up any event source. EDA triggers job templates **by name**, so the names must be exact and stable.

| Field | Value |
|-------|-------|
| **Name** | `Dynatrace - Service Failure Rate Remediation` |
| **Inventory** | `Application Servers` |
| **Project** | `Dynatrace AIOps Playbooks` |
| **Playbook** | `remediate_failure_rate.yml` |
| **Credentials** | Machine credential, plus the Dynatrace credential from Step 3 |
| **Execution environment** | Default, or one containing any collections your playbook needs |
| **Limit** | `{{ target_host }}`, passed at launch from the rulebook |
| **Verbosity** | `1 (Verbose)` while validating, `0 (Normal)` in production |

> **RBAC: give the EDA service account the narrowest role that works.**
>
> Create a dedicated service account for Event-Driven Ansible and grant it the **Execute** role on only the remediation job templates it is meant to trigger. Do not grant organization-wide execute. If the integration is ever compromised, the blast radius is the job templates you deliberately exposed.

#### Step 3: Store the Dynatrace token as a custom credential type

**Operational Impact:** None

So that playbooks can post back to Dynatrace without the token ever appearing in source control, create a custom credential type in **Administration > Credential Types**.

Input configuration:

```yaml
fields:
  - id: dynatrace_api_token
    type: string
    label: Dynatrace API Token
    secret: true
  - id: dynatrace_env_url
    type: string
    label: Dynatrace Environment URL
    help_text: For example https://abc12345.live.dynatrace.com
required:
  - dynatrace_api_token
  - dynatrace_env_url
```

Injector configuration:

```yaml
extra_vars:
  dynatrace_api_token: !unsafe "{{ dynatrace_api_token }}"
  dynatrace_env_url: !unsafe "{{ dynatrace_env_url }}"
```

AAP marks the token `secret`, so it is encrypted at rest and redacted from job output. Attach a credential of this type to every remediation job template.

### Part 2: Path A, pushing from Dynatrace Workflows to Event-Driven Ansible in AAP

#### Step 4: Create the event stream in Ansible Automation Platform

**Operational Impact:** Low

1. Go to **Automation Decisions > Infrastructure > Credentials > Create credential**. Set **Credential type** to `Token Event Stream`, enter a token value you generate yourself, and confirm the **HTTP Header Key** is `Authorization`.
2. Go to **Automation Decisions > Event Streams > Create event stream**. Name it `Dynatrace Problems`, set **Event stream type** to `Token Event Stream`, and select the credential from step 1.
3. Open the event stream detail page and copy the generated URL. It looks like:

```
https://<aap-gateway>/eda-event-streams/api/eda/v1/external_event_stream/<uuid>/post
```

Keep the URL and the token. Both go into the Dynatrace connection in the next step.

#### Step 5: Install the Red Hat Ansible app and create the connection

**Operational Impact:** Low

1. In Dynatrace Hub, find **Red Hat Ansible** and select **Install**.
2. Grant the app the permissions it needs under **Workflows > Settings > Authorization settings**:

```
app-settings:objects:read
state:app-states:read
state:app-states:write
state:app-states:delete
```

3. Go to **Settings > Connections > Red Hat Ansible** and open the **Event-Driven Ansible** tab. Create a connection:

| Field | Value |
|-------|-------|
| **Connection name** | `EDA - Production` |
| **Event stream** | Enabled |
| **Controller URL** (Dynatrace UI label) | The AAP event stream URL from Step 4 |
| **Token** | The `Token Event Stream` token from Step 4 |

4. If your AAP gateway is not reachable from Dynatrace SaaS, configure a tunnel at **Settings > General > External Requests > EdgeConnect** with a host pattern matching your gateway. EdgeConnect makes only an outbound WSS/443 connection, so no inbound firewall rule is needed.

> **Tip:** Scope EdgeConnect to the gateway host and nothing else.
>
> Anyone who can run a workflow or an ad hoc function can issue requests through EdgeConnect to any host matching its pattern. Use the narrowest pattern that works, and set `restrict_hosts_to` in the local configuration.

#### Step 6: Build the Dynatrace workflow

**Operational Impact:** Low

The workflow does three things: it triggers on the right problems, it builds a stable payload, and it hands that payload to EDA. This template can be imported directly through **Workflows > Upload**.

```yaml
metadata:
  version: "1"
  dependencies:
    apps:
      - id: dynatrace.automations
        version: ^1.602.0
      - id: dynatrace.redhat.ansible
        version: ^2.5.0
  inputs:
    - type: connection
      schema: app:dynatrace.redhat.ansible:eda-webhook.connection
      targets:
        - tasks.send_to_eda.connectionId
workflow:
  title: Route Davis problems to Event-Driven Ansible
  tasks:
    build_payload:
      name: build_payload
      description: Build a stable contract for the rulebook
      action: dynatrace.automations:run-javascript
      input:
        script: |-
          import { execution } from '@dynatrace-sdk/automation-utils';

          export default async function ({ execution_id }) {
            const ex = await execution(execution_id);
            const ev = ex.params.event || {};
            return {
              problemId:     ev['event.id'],
              displayId:     ev['display_id'],
              problemTitle:  ev['event.name'],
              problemStatus: ev['event.status'],
              category:      ev['event.category'],
              entityId:      (ev['affected_entity_ids'] || [])[0],
              entityName:    ev['root_cause_entity_name'],
            };
          }
      position:
        x: 0
        y: 1
      predecessors: []
    send_to_eda:
      name: send_to_eda
      description: Send the problem to Event-Driven Ansible in AAP
      action: dynatrace.redhat.ansible:send-event-to-eda
      input:
        eventData: '{{ result("build_payload") }}'
        connectionId: ""
      position:
        x: 0
        y: 2
      predecessors:
        - build_payload
      conditions:
        states:
          build_payload: OK
  trigger:
    eventTrigger:
      filterQuery: >-
        event.kind == "DAVIS_PROBLEM" AND event.status == "ACTIVE" AND
        event.status_transition == "CREATED" AND
        (event.category == "ERROR" OR event.category == "RESOURCE_CONTENTION") AND
        matchesValue(entity_tags, "remediation:eda")
      isActive: true
      uniqueExpression: '{{ event()["event.id"] }}'
  schemaVersion: 3
```

Three details in that template matter more than they look.

**The `matchesValue(entity_tags, "remediation:eda")` filter is your safety rail.** Only entities carrying the `remediation:eda` tag in Dynatrace are eligible for automated remediation. Adding a host to the automation programme becomes a tag change, reviewable and reversible, rather than a rulebook edit. Start by tagging a single non-production host.

**`build_payload` defines the contract between Dynatrace and your rulebook.** The `eventData` field accepts whatever JSON you give it, which means the rulebook condition path depends entirely on what this task returns. Pinning the shape here, rather than forwarding the raw event, keeps rulebook conditions stable when Dynatrace changes its internal field names.

**`uniqueExpression` prevents duplicate remediation.** Without it, a problem that updates several times fires the workflow several times, and you restart the same service repeatedly.

#### Step 7: Create the rulebook and rulebook activation

**Operational Impact:** Low

Rulebooks must live in a `/rulebooks` directory in the project repository. With event streams, the declared source is swapped for the event stream at activation time, so `ansible.eda.webhook` is the correct source to declare.

```yaml
---
- name: Dynatrace problem remediation
  hosts: all
  sources:
    - ansible.eda.webhook:
        host: 0.0.0.0
        port: 5000

  rules:
    - name: Service failure rate increase - restart the service
      condition: >
        event.payload.eventData.problemTitle is match(".*Failure rate increase.*", ignorecase=true) and
        event.payload.eventData.problemStatus == "ACTIVE"
      action:
        run_job_template:
          name: "Dynatrace - Service Failure Rate Remediation"
          organization: "Default"
          job_args:
            extra_vars:
              target_host: "{{ event.payload.eventData.entityName }}"
              problem_id: "{{ event.payload.eventData.problemId }}"
              display_id: "{{ event.payload.eventData.displayId }}"

    - name: Log every unmatched problem for debugging
      condition: event.payload.eventData is defined
      action:
        debug:
          msg: >
            Unmatched Dynatrace problem: {{ event.payload.eventData.problemTitle }}
            (status={{ event.payload.eventData.problemStatus }})
```

Create the rulebook activation:

| Field | Value |
|-------|-------|
| **Name** | `Dynatrace Problem Remediation` |
| **Project** | `Dynatrace AIOps` (the Git repo holding the rulebook) |
| **Rulebook** | `dynatrace_remediation.yml` |
| **Decision environment** | Stock Red Hat decision environment |
| **Credential** | AAP credential, for `run_job_template` |
| **Event streams** | Map the declared `ansible.eda.webhook` source to the `Dynatrace Problems` event stream |
| **Restart policy** | `Always` |

> **Tip:** Keep the catch-all debug rule permanently.
>
> It costs nothing and it is the fastest way to see the real payload shape when a condition silently fails to match. Read the activation log, confirm the field path, then fix the condition.

#### Step 7b (Alternative): Use the dt_webhook source plugin

**Operational Impact:** Low

On AAP releases without event streams, use the `dt_webhook` source plugin instead. Disable **Event stream** on the Dynatrace connection and set **Controller URL** (Dynatrace UI label) to `http://<aap-eda-endpoint>:<port>`.

```yaml
---
- name: Dynatrace problem remediation via dt_webhook
  hosts: all
  sources:
    - dynatrace.event_driven_ansible.dt_webhook:
        host: 0.0.0.0
        port: 5000
        token: '{{ dt_webhook_token }}'

  rules:
    - name: Service failure rate increase - restart the service
      condition: >
        event.payload.eventData.problemTitle is match(".*Failure rate increase.*", ignorecase=true)
      action:
        run_job_template:
          name: "Dynatrace - Service Failure Rate Remediation"
          organization: "Default"
```

This source needs a custom decision environment containing the collection:

```yaml
---
version: 3
images:
  base_image:
    name: registry.redhat.io/ansible-automation-platform-25/de-minimal-rhel8:latest
dependencies:
  galaxy:
    collections:
      - name: dynatrace.event_driven_ansible
  python:
    - aiohttp
```

Build and push it with `ansible-builder build -t dynatrace-de:latest`, then reference the image in the rulebook activation. Note that the conditions are unchanged between the two transports, because the payload contract was pinned in Step 6.

### Part 3: Path B, pulling from Dynatrace into Event-Driven Ansible in AAP

#### Step 8: Build the decision environment

**Operational Impact:** Low

The `dt_esa_api` source plugin always needs the collection present, so this path requires the same custom decision environment shown in Step 7b. Build it once and reuse it for both.

#### Step 9: Create the polling rulebook and activation

**Operational Impact:** Low

```yaml
---
- name: Poll Dynatrace for open problems
  hosts: all
  sources:
    - dynatrace.event_driven_ansible.dt_esa_api:
        dt_api_host: "{{ dynatrace_env_url }}"
        dt_api_token: "{{ dynatrace_api_token }}"
        delay: 60

  rules:
    - name: Host CPU saturation - reclaim capacity
      condition: >
        event.title is match(".*CPU saturation.*", ignorecase=true) and
        event.status == "OPEN"
      action:
        run_job_template:
          name: "Dynatrace - CPU Saturation Remediation"
          organization: "Default"

    - name: Log every unmatched problem for debugging
      condition: event.title is defined
      action:
        debug:
          msg: "Unmatched Dynatrace problem: {{ event.title }} (status={{ event.status }})"
```

The `delay` argument controls the polling interval and defaults to 60 seconds. Supply `dt_api_host` and `dt_api_token` through the rulebook activation's **Variables** field, backed by a credential, rather than hardcoding them.

> **Warning:** Path B sees every open problem, not a filtered subset.
>
> There is no Dynatrace-side filter on this path, so the rulebook is your only gate. Write conditions that are specific about title, status, and where possible entity, and keep the catch-all debug rule so you can see what else is arriving.

### Part 4: Use case walkthroughs

In every case, EDA passes the full event to the job template as `ansible_eda.event`, so the playbook can read problem context directly.

#### Use Case 1: Service failure rate increase

**Operational Impact:** Medium

Dynatrace detects a rising error rate on a service and opens a problem titled `Failure rate increase`. The Path A rulebook from Step 7 matches it and launches the remediation job template.

```yaml
- name: Record the Dynatrace problem being remediated
  ansible.builtin.debug:
    msg: "Remediating {{ display_id }} on {{ inventory_hostname }}"

- name: Capture service state before restart
  ansible.builtin.systemd:
    name: "{{ service_name }}"
  register: service_state

- name: Restart the service to clear the failing worker pool
  ansible.builtin.systemd:
    name: "{{ service_name }}"
    state: restarted
  when: service_state.status.ActiveState == "active"
  register: restart_result

- name: Wait for the health endpoint to return 200
  ansible.builtin.uri:
    url: "http://{{ inventory_hostname }}:{{ service_port }}/health"
    status_code: 200
  register: health_check
  until: health_check.status == 200
  retries: 10
  delay: 6

- name: Annotate the Dynatrace entity with the remediation
  ansible.builtin.uri:
    url: "{{ dynatrace_env_url }}/api/v2/events/ingest"
    method: POST
    headers:
      Authorization: "Api-Token {{ dynatrace_api_token }}"
    body_format: json
    body:
      eventType: CUSTOM_ANNOTATION
      title: "AAP remediation: {{ service_name }} restarted"
      entitySelector: "type(HOST),entityName.equals({{ inventory_hostname }})"
      properties:
        problem: "{{ display_id }}"
        outcome: "health check passed"
    status_code: [200, 201, 202]
```

| Field | Value |
|-------|-------|
| **Name** | `Dynatrace - Service Failure Rate Remediation` |
| **Inventory** | `Application Servers` |
| **Project** | `Dynatrace AIOps Playbooks` |
| **Playbook** | `remediate_failure_rate.yml` |
| **Credentials** | Machine credential + Dynatrace credential (Step 3) |
| **Extra Variables** | `service_name`, `service_port`; `target_host`, `problem_id`, `display_id` from the rulebook |
| **Limit** | `{{ target_host }}` |

The `until`/`retries` block is what makes this safe to automate. If the service does not come back healthy within 60 seconds the job fails, the failure is visible in AAP, and the problem stays open for a human.

#### Use Case 2: Host CPU saturation

**Operational Impact:** Medium

Dynatrace opens a `CPU saturation` problem on a host. The Path B rulebook from Step 9 matches on `event.title` and launches a job template that captures evidence before changing anything.

```yaml
- name: Capture the top CPU consumers for the incident record
  ansible.builtin.shell:
    cmd: ps -eo pid,comm,pcpu --sort=-pcpu | head -n 11
  changed_when: false
  register: top_consumers

- name: Restart the offending unit
  ansible.builtin.systemd:
    name: "{{ runaway_service }}"
    state: restarted
  register: restart_result

- name: Wait for the 1-minute load average to fall below the core count
  ansible.builtin.shell:
    cmd: "cat /proc/loadavg | awk '{print $1}'"
  changed_when: false
  register: loadavg
  until: loadavg.stdout | float < ansible_processor_vcpus | float
  retries: 12
  delay: 10

- name: Comment the outcome on the Dynatrace problem
  ansible.builtin.uri:
    url: "{{ dynatrace_env_url }}/api/v2/problems/{{ problem_id }}/comments"
    method: POST
    headers:
      Authorization: "Api-Token {{ dynatrace_api_token }}"
    body_format: json
    body:
      message: |
        Remediated by Ansible Automation Platform.
        Restarted {{ runaway_service }} on {{ inventory_hostname }}.
        Load average now {{ loadavg.stdout }} across {{ ansible_processor_vcpus }} vCPU.
        Top consumers before remediation:
        {{ top_consumers.stdout }}
      context: "Ansible Automation Platform"
    status_code: [200, 201]
```

| Field | Value |
|-------|-------|
| **Name** | `Dynatrace - CPU Saturation Remediation` |
| **Inventory** | `Linux Hosts` |
| **Project** | `Dynatrace AIOps Playbooks` |
| **Playbook** | `remediate_cpu_saturation.yml` |
| **Credentials** | Machine credential + Dynatrace credential (Step 3) |
| **Extra Variables** | `runaway_service`; `problem_id` from the rulebook |
| **Limit** | `{{ target_host }}` |

Capturing `ps` output *before* the restart matters. Once the process is gone, the evidence of what consumed the CPU is gone with it, and the post-incident review has nothing to work from.

#### Use Case 3: Runtime vulnerability patching

**Operational Impact:** High

Dynatrace Runtime Vulnerability Analytics observes which libraries are actually loaded and reachable at runtime, and scores each finding with a Dynatrace Security Score that factors in real internet exposure rather than CVSS alone. That score is the filter: it distinguishes the handful of CVEs that are genuinely exploitable in your estate from the hundreds that are theoretically present.

Trigger a Path A workflow on the security event and route it into the same rulebook pattern:

```yaml
    - name: Critical exploitable vulnerability - patch the affected hosts
      condition: >
        event.payload.eventData.eventType == "VULNERABILITY" and
        event.payload.eventData.riskLevel == "CRITICAL"
      action:
        run_job_template:
          name: "Dynatrace - Vulnerability Remediation"
          organization: "Default"
          job_args:
            extra_vars:
              target_host: "{{ event.payload.eventData.entityName }}"
              cve_id: "{{ event.payload.eventData.cveId }}"
```

```yaml
- name: Update the affected package
  ansible.builtin.dnf:
    name: "{{ affected_package }}"
    state: latest
  register: patch_result

- name: Check whether a reboot is required
  ansible.builtin.command:
    cmd: needs-restarting -r
  register: reboot_required
  failed_when: false
  changed_when: false

- name: Reboot the host if the kernel or core libraries changed
  ansible.builtin.reboot:
    reboot_timeout: 600
  when: reboot_required.rc == 1

- name: Report the patch to Dynatrace as a deployment event
  ansible.builtin.uri:
    url: "{{ dynatrace_env_url }}/api/v2/events/ingest"
    method: POST
    headers:
      Authorization: "Api-Token {{ dynatrace_api_token }}"
    body_format: json
    body:
      eventType: CUSTOM_DEPLOYMENT
      title: "AAP patched {{ cve_id }}"
      entitySelector: "type(HOST),entityName.equals({{ inventory_hostname }})"
      properties:
        cve: "{{ cve_id }}"
        package: "{{ affected_package }}"
        rebooted: "{{ reboot_required.rc == 1 }}"
    status_code: [200, 201, 202]
```

| Field | Value |
|-------|-------|
| **Name** | `Dynatrace - Vulnerability Remediation` |
| **Inventory** | `Linux Hosts` |
| **Project** | `Dynatrace AIOps Playbooks` |
| **Playbook** | `remediate_vulnerability.yml` |
| **Credentials** | Machine credential + Dynatrace credential (Step 3) |
| **Extra Variables** | `affected_package`; `cve_id`, `target_host` from the rulebook |
| **Limit** | `{{ target_host }}` |

> **Warning:** Patch and reboot through an approval gate first.
>
> This use case has **high** operational impact. Wrap the job template in a workflow job template with an approval node until the pattern is proven in your environment, and consider restricting it to a maintenance window.

Because OneAgent re-evaluates the runtime after the patch, Dynatrace closes the vulnerability on its own once the affected library is no longer loaded. That closure is the proof the remediation worked, and it is why reporting the patch as a `CUSTOM_DEPLOYMENT` event is worth the extra task: it puts a marker on the timeline at exactly the point the risk dropped.

For fleet-wide CVE campaigns driven from Red Hat rather than from runtime observation, see [Proactive vulnerability remediation with Red Hat Satellite](README-Satellite-CVE-Remediation.md) and [AI-driven CVE routing with Automation orchestrator](README-AO-driven-CVE-routing.md). Dynatrace tells you which CVEs are exploitable right now, while Red Hat Lightspeed provides curated remediation playbooks for the broader advisory backlog. The two are complementary inputs to the same patching automation.

### Part 5: Closing the loop back to Dynatrace

A remediation that leaves no trace in Dynatrace is invisible to the next engineer who looks at the problem. Two APIs close the loop, and the use cases above show both.

| What you want | API | Key detail |
|---|---|---|
| A marker on the entity timeline | `POST /api/v2/events/ingest` | `eventType: CUSTOM_ANNOTATION` for an action, `CUSTOM_DEPLOYMENT` for a change. Scope with `entitySelector`. Needs `events.ingest` |
| A note on the problem itself | `POST /api/v2/problems/{problemId}/comments` | Body is `{"message": "...", "context": "..."}`. Needs `problems.write` |

> **Warning:** The comments API has no idempotency key.
>
> If the `uri` task times out and Ansible retries, you get two identical comments on the problem. Either leave retries off for the comment task, or read the existing comments first and skip if yours is already there. Annotations through the events API are safe to retry.

Teams already running [Site Reliability Guardian](https://docs.dynatrace.com/docs/deliver/site-reliability-guardian) can go one step further and make the remediation prove itself. Add a guardian with availability and performance objectives for the affected service, and trigger a validation from a follow-up workflow a few minutes after the job template completes. If the objectives pass, close the problem automatically. If they fail, escalate to a human with the evidence attached. That turns "the playbook exited zero" into "the service is measurably healthy again," which is a materially stronger claim.

## Validation

### Per-Stage Checklist

| Stage | What to Verify | Success Indicator |
|-------|---------------|-------------------|
| Dynatrace access token | Token carries the right scopes | Settings > Access tokens lists `events.ingest`, `problems.read`, `problems.write` |
| Job templates | Templates exist with exact names | A manual launch with test variables completes successfully |
| EDA service account | RBAC is scoped, not org-wide | The account can execute the remediation templates and nothing else |
| Event stream (Path A) | Stream is created and credentialed | Event stream detail page shows the external URL |
| Dynatrace connection (Path A) | Connection reaches AAP | The workflow's **Run** button completes the `send_to_eda` task |
| Rulebook activation | Activation is running | AAP shows the rulebook activation status **Running** |
| Event delivery | The event reaches the rulebook | Activation log shows the received event JSON |
| Condition match | The intended rule fires | Activation log names the matched rule, not the catch-all debug rule |
| Job launch | EDA launched the template | AAP job history shows a new job with the expected extra vars |
| Remediation | The target system recovers | Health check or load average returns to normal |
| Feedback loop | Dynatrace shows the remediation | Entity timeline shows the annotation; problem shows the comment |

### Test

Validate the full chain without waiting for a real problem. Post a synthetic payload matching the contract from Step 6 directly to the event stream:

```bash
curl -X POST \
  "https://aap.example.com/eda-event-streams/api/eda/v1/external_event_stream/<uuid>/post" \
  -H "Content-Type: application/json" \
  -H "Authorization: <your-event-stream-token>" \
  -d '{
    "eventData": {
      "problemId": "-1234567890123456789_1700000000000V2",
      "displayId": "P-25010101",
      "problemTitle": "Failure rate increase",
      "problemStatus": "ACTIVE",
      "category": "ERROR",
      "entityId": "HOST-0123456789ABCDEF",
      "entityName": "app-server-01.example.com"
    }
  }'
```

For Path B, confirm the source is polling by checking that the activation log records a poll cycle every 60 seconds, then open a test problem in Dynatrace and watch it arrive.

### Expected Result

The rulebook activation log shows the rule matching:

```ansible-output
INFO - Ruleset: Dynatrace problem remediation
INFO - Rule matched: Service failure rate increase - restart the service
INFO - Calling run_job_template Dynatrace - Service Failure Rate Remediation
```

The AAP job output shows the remediation:

```ansible-output
PLAY [Remediate service failure rate] ******************************************

TASK [Record the Dynatrace problem being remediated] ***************************
ok: [app-server-01.example.com] => {
    "msg": "Remediating P-25010101 on app-server-01.example.com"
}

TASK [Capture service state before restart] ************************************
ok: [app-server-01.example.com]

TASK [Restart the service to clear the failing worker pool] ********************
changed: [app-server-01.example.com]

TASK [Wait for the health endpoint to return 200] ******************************
FAILED - RETRYING: Wait for the health endpoint to return 200 (10 retries left).
ok: [app-server-01.example.com]

TASK [Annotate the Dynatrace entity with the remediation] **********************
ok: [app-server-01.example.com]

PLAY RECAP *********************************************************************
app-server-01.example.com  : ok=5    changed=1    unreachable=0    failed=0
```

The single retry on the health check is normal and worth leaving in the expected output: the service needs a few seconds to bind its port after restart. A run that needs all ten retries is a signal the service is struggling, even though the job succeeds.

### Troubleshooting

| Symptom | Likely Cause | Fix |
|---------|-------------|-----|
| Rulebook activation will not start | `dynatrace.event_driven_ansible` missing from the decision environment | Rebuild the decision environment with the collection and `aiohttp`, or switch Path A to event streams and use the stock image |
| Events arrive but no rule fires | Condition field path does not match the payload | Read the catch-all debug rule output in the activation log and correct the path. Remember the shape is whatever `build_payload` returns |
| `send_to_eda` task fails with 401 | Event stream token mismatch | Confirm the token in the Dynatrace connection matches the `Token Event Stream` credential, and that the header key is `Authorization` |
| `send_to_eda` task fails with a timeout | Dynatrace SaaS cannot reach the AAP gateway | Configure EdgeConnect, or open inbound HTTPS from Dynatrace SaaS to the gateway |
| Workflow never triggers | Entity is not tagged, or the category filter excludes it | Confirm the affected entity carries the `remediation:eda` tag and that the problem category matches the `filterQuery` |
| The same service restarts repeatedly | `uniqueExpression` missing from the trigger | Add `uniqueExpression` so repeated problem updates do not re-fire the workflow |
| Rule fires but the job does not launch | Job template name mismatch, or RBAC too narrow | Match the name exactly, and confirm the EDA service account holds Execute on that template |
| Path B returns no events | Token lacks problem scopes, or no problems are open | Verify the token carries `Read problems` and `Write problems`, and confirm open problems exist in the Problems app |
| Duplicate comments on a problem | The comments API has no idempotency key and the task retried | Remove retries from the comment task, or read comments first and skip if already present |
| Remediation ran but the problem stays open | Dynatrace closes on metric recovery, not on job success | Wait for the Dynatrace evaluation cycle and confirm the underlying metric actually recovered |

## Maturity Path

| Maturity | Description | What to Build |
|----------|-------------|---------------|
| **Crawl** | Dynatrace problems reach the Event-Driven Ansible pattern in AAP, which enriches and routes a notification. No remediation; a human decides. Every organization should land this before going further | Dynatrace workflow -> EDA rulebook -> a job template that posts an enriched notification to Slack, email, or an ITSM ticket, carrying the problem title, root-cause entity, Dynatrace deep link, and the recommended job template. This alone cuts triage time by giving the on-call engineer everything in one place. For full ITSM enrichment see [ServiceNow ITSM automation with Ansible, Use Case A](README-AIOps-ServiceNow.md#use-case-a-servicenow-itsm-ticket-enrichment) |
| **Walk** | EDA triggers remediation, but a human approves before it runs | Wrap remediation job templates in workflow job templates with approval nodes. Scope eligibility with the `remediation:eda` entity tag and start with one non-production host. Enable `ask_variables_on_launch` so the approver can see exactly what will run where |
| **Run** | Closed loop. Dynatrace detects, EDA routes, AAP remediates, Dynatrace confirms recovery | Remove approval gates for patterns with a proven success rate. Add Site Reliability Guardian validation so remediation must prove itself against SLOs before a problem closes. Add rate-limit guardrails, for example no more than three automated remediations per service per hour. Extend into **preventive** remediation: trigger on Dynatrace predictive forecasts so capacity is added before exhaustion rather than after an outage |

## ROI Recap

Connecting Dynatrace to Ansible Automation Platform (Event-Driven Ansible pattern) turns an existing automation library into a governed, event-driven remediation pipeline:

- **Reuse, not reinvention**: the playbooks that run are the ones your teams already built and promoted. Dynatrace supplies the trigger and the root cause, EDA supplies the routing, AAP supplies the governance
- **MTTR reduction**: automated response compresses resolution from hours of triage, handoff, and manual execution into minutes of detect, route, fix, verify
- **Consistency**: the same problem triggers the same RBAC-scoped job template regardless of who is on call
- **Alert fatigue reduction**: rulebook conditions absorb the recurring, well-understood problems so only novel ones escalate
- **Root cause, not symptoms**: Dynatrace names the entity that actually failed, so remediation targets the thing that broke rather than everything that looked unhealthy
- **Audit and compliance**: every remediation is recorded in AAP with who triggered it, what changed, which hosts were affected, and whether it succeeded, then mirrored onto the Dynatrace timeline

### Measuring Success

Capture these before enabling automated remediation. A baseline is what makes the impact provable.

| Metric | What to Capture | Where to Find It |
|--------|----------------|-----------------|
| **Mean time to resolution** | Time from problem open to close, before and after automation | Dynatrace problem timeline; AAP job duration |
| **Mean time to remediate** | Time from problem open to successful job completion | EDA activation log timestamp vs. AAP job completion |
| **Problem-to-action ratio** | Share of problems that trigger automation vs. escalate to a human | EDA activation logs: matched rules vs. catch-all debug events |
| **Remediation success rate** | Share of automated remediations that resolve the problem unaided | AAP job status; whether Dynatrace auto-closed the problem |
| **Repeat problems** | Recurring problems on the same entity or of the same type | Dynatrace Problems app, filtered by entity and problem type |
| **On-call escalation volume** | Problems still needing human triage after automation is live | Notification channel delivery counts |
| **Automation coverage** | Share of entities carrying the `remediation:eda` tag | Dynatrace entity tag query |
| **SLA compliance** | Service uptime for business-critical applications | Dynatrace SLOs; Site Reliability Guardian validation history |

> **Tip:** Pick three metrics before you scale, not eight.
>
> Choose the three that matter most in your environment and baseline them during the Crawl stage. Teams that define success metrics before enabling automation can demonstrate impact inside one quarter.

## Sources

### Red Hat Ansible Automation Platform

| Resource | What you get |
|----------|-------------|
| <a target="_blank" href="https://www.redhat.com/en/technologies/management/ansible/event-driven-ansible">Event-Driven Ansible</a> | Pattern overview for the event-processing layer in AAP that both paths rely on |
| <a target="_blank" href="https://docs.redhat.com/en/documentation/red_hat_ansible_automation_platform/2.5/html/using_automation_decisions/simplified-event-routing">Simplified event routing (event streams)</a> | How to create the event stream and credential used in Path A |
| <a target="_blank" href="https://docs.redhat.com/en/documentation/red_hat_ansible_automation_platform/2.5/html/using_automation_decisions/eda-decision-environments">Decision environments</a> | Building the custom image required by `dt_webhook` and `dt_esa_api` |
| <a target="_blank" href="https://console.redhat.com/ansible/automation-hub/collections/published/dynatrace/event_driven_ansible/details">dynatrace.event_driven_ansible on automation hub</a> | Certified collection details, versions, and install instructions |
| <a target="_blank" href="https://www.redhat.com/en/blog/quickly-identify-and-automatically-remediate-issues-your-it-environment">Red Hat: identify and automatically remediate issues</a> | Joint positioning, including the Mutua Madrileña result |

### Dynatrace documentation

| Resource | What you get |
|----------|-------------|
| <a target="_blank" href="https://docs.dynatrace.com/docs/analyze-explore-automate/workflows/default-workflow-actions/actions/red-hat/redhat-even-driven-ansible">Red Hat Event-Driven Ansible workflow action</a> | Connection fields, permissions, and the `send-event-to-eda` action (Path A) |
| <a target="_blank" href="https://docs.dynatrace.com/docs/analyze-explore-automate/workflows/default-workflow-actions/actions/red-hat/redhat-ansible">Red Hat Automation Controller workflow action</a> (Dynatrace docs title) | Companion Dynatrace actions that call the **AAP API** to launch and monitor job templates |
| <a target="_blank" href="https://docs.dynatrace.com/docs/analyze-explore-automate/workflows/trigger/event-trigger">Workflow event triggers</a> | Problem and Davis event triggers, filter fields, and payload access |
| <a target="_blank" href="https://docs.dynatrace.com/docs/discover-dynatrace/references/dynatrace-api/environment-api/events-v2/post-event">Events API v2 ingest</a> | Posting `CUSTOM_ANNOTATION` and `CUSTOM_DEPLOYMENT` events back to Dynatrace |
| <a target="_blank" href="https://docs.dynatrace.com/docs/dynatrace-api/environment-api/problems-v2/comments/post-comment">Problems API v2 comments</a> | Exact request body for commenting on a problem |
| <a target="_blank" href="https://docs.dynatrace.com/docs/setup-and-configuration/edgeconnect">EdgeConnect</a> | Reaching a firewalled Ansible Automation Platform without inbound rules |

### Dynatrace detection and AI capabilities

| Resource | What you get |
|----------|-------------|
| <a target="_blank" href="https://docs.dynatrace.com/docs/discover-dynatrace/what-is-dynatrace">What is Dynatrace</a> | Platform components and current Dynatrace Intelligence naming |
| <a target="_blank" href="https://docs.dynatrace.com/docs/secure/application-security/vulnerability-analytics/third-party-vulnerabilities/davis-security-score">Dynatrace Security Score</a> | How exposure-aware risk scoring filters CVEs for Use Case 3 |
| <a target="_blank" href="https://docs.dynatrace.com/docs/deliver/site-reliability-guardian">Site Reliability Guardian</a> | Objective-based validation used as a post-remediation gate |
| <a target="_blank" href="https://www.dynatrace.com/news/blog/how-red-hat-and-dynatrace-intelligently-automate-your-production-environment/">How Red Hat and Dynatrace automate production</a> | The reference scenarios these patterns are drawn from |

### Open source and community

| Resource | What you get |
|----------|-------------|
| <a target="_blank" href="https://github.com/Dynatrace/Dynatrace-EventDrivenAnsible">Dynatrace Event-Driven Ansible collection</a> | Source for `dt_webhook` and `dt_esa_api`, with example rulebooks |
| <a target="_blank" href="https://github.com/Dynatrace/community-examples/tree/main/workflows/red-hat-ansible-auto-remediation">Red Hat Ansible auto-remediation examples</a> | Importable workflow templates, reference rulebook and playbook, tutorial notebook |
| <a target="_blank" href="https://github.com/Dynatrace/Dynatrace-OneAgent-Ansible">Dynatrace OneAgent Ansible collection</a> | Certified role for deploying OneAgent across the fleet |

## Next Steps

| | |
|---|---|
| <a target="_blank" href="https://www.redhat.com/en/technologies/management/ansible/trial"><strong>Try Ansible Automation Platform</strong></a> | Start a free 60-day trial and build your first automation workflows |
| <a target="_blank" href="https://www.redhat.com/en/services/consulting"><strong>Red Hat Consulting</strong></a> | Work with Red Hat experts to design, implement, and scale AIOps automation tailored to your environment |
| <a target="_blank" href="https://www.redhat.com/en/services/training-and-certification"><strong>Training and Certification</strong></a> | Build team skills with hands-on courses and industry-recognized certifications |

For Crawl/Walk/Run across every AIOps pattern and partner, return to [AIOps automation with Ansible](README-AIOps.md).

<span class="guide-closing-logo-set">
<img class="guide-closing-logo guide-closing-logo--light" src="assets/images/logos/aap_logo.png" alt="Red Hat Ansible Automation Platform">
<img class="guide-closing-logo guide-closing-logo--dark" src="assets/images/logos/redhat-ansible-logo.svg" alt="" aria-hidden="true">
</span>
{% endraw %}
