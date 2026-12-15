---
layout: default
title: AAP Guides
patternfly: true
---

<div class="cards-layout">
  <aside class="cards-sidebar">
    <div class="cards-sidebar__header">
      <span>Filter by</span>
      <button id="filter-clear" class="cards-sidebar__clear">Clear filters</button>
    </div>
    <div class="cards-sidebar__body">
    <div class="cards-sidebar__section">
      <h4 class="cards-sidebar__title">Browse</h4>
      <nav class="cards-sidebar__nav" aria-label="Guide sections">
        <a href="#solution-guides" class="cards-sidebar__jump">
          <i class="fas fa-chevron-right cards-sidebar__jump-icon" aria-hidden="true"></i>
          Solution Guides
        </a>
        <a href="#implementation-guides" class="cards-sidebar__jump">
          <i class="fas fa-chevron-right cards-sidebar__jump-icon" aria-hidden="true"></i>
          Implementation Guides
        </a>
      </nav>
      <p class="cards-sidebar__learn-more">
        <a href="{{ '/guide-types' | relative_url }}">About guide types</a>
      </p>
    </div>
    <div class="cards-sidebar__section">
      <h4 class="cards-sidebar__title">Categories</h4>
      <label class="cards-sidebar__checkbox cards-sidebar__checkbox--track">
        <input type="radio" name="guide-category" value="aiops"> AIOps
      </label>
      <label class="cards-sidebar__checkbox cards-sidebar__checkbox--track">
        <input type="radio" name="guide-category" value="network"> Network automation
      </label>
      <label class="cards-sidebar__checkbox cards-sidebar__checkbox--track">
        <input type="radio" name="guide-category" value="security"> Security automation
      </label>
      <label class="cards-sidebar__checkbox cards-sidebar__checkbox--track">
        <input type="radio" name="guide-category" value="virtualization"> Virtualization
      </label>
    </div>
    <div class="cards-sidebar__section">
      <h4 class="cards-sidebar__title">Partners</h4>
      <label class="cards-sidebar__checkbox cards-sidebar__checkbox--partner">
        <input type="checkbox" value="aws"> AWS
      </label>
      <label class="cards-sidebar__checkbox cards-sidebar__checkbox--partner">
        <input type="checkbox" value="azure"> Azure
      </label>
      <label class="cards-sidebar__checkbox cards-sidebar__checkbox--partner">
        <input type="checkbox" value="cisco"> Cisco
      </label>
      <label class="cards-sidebar__checkbox cards-sidebar__checkbox--partner">
        <input type="checkbox" value="dynatrace"> Dynatrace
      </label>
      <label class="cards-sidebar__checkbox cards-sidebar__checkbox--partner">
        <input type="checkbox" value="instana"> IBM Instana
      </label>
      <label class="cards-sidebar__checkbox cards-sidebar__checkbox--partner">
        <input type="checkbox" value="logicmonitor"> LogicMonitor
      </label>
      <label class="cards-sidebar__checkbox cards-sidebar__checkbox--partner">
        <input type="checkbox" value="redhat"> Red Hat
      </label>
      <label class="cards-sidebar__checkbox cards-sidebar__checkbox--partner">
        <input type="checkbox" value="servicenow"> ServiceNow
      </label>
      <label class="cards-sidebar__checkbox cards-sidebar__checkbox--partner">
        <input type="checkbox" value="splunk"> Splunk
      </label>
      <label class="cards-sidebar__checkbox cards-sidebar__checkbox--partner">
        <input type="checkbox" value="windows"> Windows
      </label>
    </div>
    </div>
    <div class="cards-sidebar__section cards-sidebar__section--status">
      <h4 class="cards-sidebar__title">Status</h4>
      <label class="cards-sidebar__checkbox cards-sidebar__checkbox--status">
        <input type="checkbox" value="published" checked> Published
      </label>
      <label class="cards-sidebar__checkbox cards-sidebar__checkbox--status">
        <input type="checkbox" value="wip" checked> Work in Progress
      </label>
    </div>
  </aside>

  <div class="cards-main">
    <p id="guide-search-count" class="cards-search__count"></p>

    <section id="solution-guides" class="cards-guide-section">
      <div class="cards-guide-section__heading cards-guide-section__heading--catalog-top">
        <div class="cards-guide-section__heading-group">
          <h2 class="cards-guide-section__title">Solution Guides</h2>
          <a href="{{ '/guide-types' | relative_url }}#solution-guides" class="guide-section__info" data-tooltip="Partner-focused guides that show how AAP solves business problems with integrated technologies." aria-label="Learn about Solution Guides">
            <i class="fas fa-info-circle" aria-hidden="true"></i>
          </a>
        </div>
        <div class="edit-link-wrap edit-link-wrap--catalog">
          <a href="https://github.com/ansible-tmm/solution-guides/edit/main/{{ page.path }}"
             target="_blank" class="edit-link">
            <i class="fas fa-pencil-alt" aria-hidden="true"></i>
            Edit on GitHub
          </a>
        </div>
      </div>

      <div id="aiops-solutions" class="cards-track-section">
        <div class="cards-track-section__heading">
          <h3 class="cards-track-section__title">AIOps Solutions</h3>
          <a href="{{ '/guide-types' | relative_url }}#aiops-solutions" class="guide-section__info" data-tooltip="Partner integrations where AI inference, Automation code assistant, or MCP augments detection, diagnosis, and remediation." aria-label="Learn about AIOps Solutions">
            <i class="fas fa-info-circle" aria-hidden="true"></i>
          </a>
        </div>
        <p class="cards-track-section__intro">Closed-loop automation with AI-assisted diagnosis and remediation across observability, ITSM, and cloud event sources. Start with the foundational guide below (Crawl/Walk/Run and six use cases live there), then explore the guides in this category.</p>
        <a href="{{ '/README-AIOps' | relative_url }}" id="aiops-foundational-hero" class="card-link card-link--foundational-hero" data-tags="aiops,solution,published">
          <div class="pf-v6-c-card card-foundational card-foundational--hero">
            <div class="pf-v6-c-card__header card-header--labels">
              <span class="pf-v6-c-label pf-m-green">
                <span class="pf-v6-c-label__content">
                  <i class="fas fa-check-circle pf-v6-c-label__icon"></i>
                  Solution Guide
                </span>
              </span>
              <span class="pf-v6-c-label card-label-style card-label-style--foundational">
                <span class="pf-v6-c-label__content">Foundational</span>
              </span>
            </div>
            <div class="pf-v6-c-card__main card-foundational--hero__main">
              <div class="pf-v6-c-card__title">
                <h3 class="pf-v6-c-card__title-text">AIOps automation with Ansible</h3>
              </div>
              <div class="pf-v6-c-card__body">
                Foundational reference for Crawl/Walk/Run, six operational use cases, and governed automation with EDA and observability or ITSM. Start here before the guides below.
              </div>
            </div>
          </div>
        </a>
        <div class="pf-v6-l-gallery pf-m-gutter cards-gallery" id="aiops-gallery">
      <a href="{{ '/README-Instana-AIOps' | relative_url }}" class="card-link" data-tags="instana,aiops,solution,published">
        <div class="pf-v6-c-card">
          <div class="pf-v6-c-card__header card-header--labels">
            <span class="pf-v6-c-label pf-m-green">
              <span class="pf-v6-c-label__content">
                <i class="fas fa-check-circle pf-v6-c-label__icon"></i>
                Solution Guide
              </span>
            </span>
            <span class="pf-v6-c-label card-label-track card-label-track--aiops">
              <span class="pf-v6-c-label__content">AIOps</span>
            </span>
          </div>
          <div class="pf-v6-c-card__title">
            <h3 class="pf-v6-c-card__title-text">Automated Incident Remediation with IBM Instana</h3>
          </div>
          <div class="pf-v6-c-card__body">
            Closed-loop incident remediation integrating IBM Instana observability with Event-Driven Ansible for automatic detection, AI-driven job template routing, and self-healing infrastructure.
          </div>
          <div class="pf-v6-c-card__footer">
            <span class="card-partner-logo-set">
              <img src="{{ '/assets/images/logos/instana-logo.png' | relative_url }}" alt="Instana" class="card-partner-logo card-partner-logo--light">
              <img src="{{ '/assets/images/logos/instana-logo-dark.png' | relative_url }}" alt="" class="card-partner-logo card-partner-logo--dark" aria-hidden="true">
            </span>
          </div>
        </div>
      </a>

      <a href="{{ '/README-AIOps-ServiceNow' | relative_url }}" class="card-link" data-tags="servicenow,aiops,solution,published">
        <div class="pf-v6-c-card">
          <div class="pf-v6-c-card__header card-header--labels">
            <span class="pf-v6-c-label pf-m-green">
              <span class="pf-v6-c-label__content">
                <i class="fas fa-check-circle pf-v6-c-label__icon"></i>
                Solution Guide
              </span>
            </span>
            <span class="pf-v6-c-label card-label-track card-label-track--aiops">
              <span class="pf-v6-c-label__content">AIOps</span>
            </span>
          </div>
          <div class="pf-v6-c-card__title">
            <h3 class="pf-v6-c-card__title-text">ServiceNow ITSM automation with Ansible</h3>
          </div>
          <div class="pf-v6-c-card__body">
            Enrich ServiceNow incidents with Red Hat Lightspeed CVE context, then unlock governed AIOps: LEAP maps opportunities, the Ansible MCP server surfaces approved playbooks, and AAP remediates with full audit trail.
          </div>
          <div class="pf-v6-c-card__footer">
            <span class="card-partner-logo-set">
              <img src="{{ '/assets/images/logos/servicenow-logo.png' | relative_url }}" alt="ServiceNow" class="card-partner-logo card-partner-logo--light">
              <img src="{{ '/assets/images/logos/servicenow-logo-dark.png' | relative_url }}" alt="" class="card-partner-logo card-partner-logo--dark" aria-hidden="true">
            </span>
          </div>
        </div>
      </a>

      <a href="{{ '/README-AIOps-Splunk-ITSI' | relative_url }}" class="card-link" data-tags="splunk,aiops,solution,published">
        <div class="pf-v6-c-card">
          <div class="pf-v6-c-card__header card-header--labels">
            <span class="pf-v6-c-label pf-m-green">
              <span class="pf-v6-c-label__content">
                <i class="fas fa-check-circle pf-v6-c-label__icon"></i>
                Solution Guide
              </span>
            </span>
            <span class="pf-v6-c-label card-label-track card-label-track--aiops">
              <span class="pf-v6-c-label__content">AIOps</span>
            </span>
          </div>
          <div class="pf-v6-c-card__title">
            <h3 class="pf-v6-c-card__title-text">AIOps with Splunk and Event-Driven Ansible</h3>
          </div>
          <div class="pf-v6-c-card__body">
            Three use cases for closed-loop AIOps: ITSI predictive anomaly detection with MLTK, RHEL server remediation with AI-enriched diagnostics, and network OSPF remediation with Automation code assistant-generated playbooks.
          </div>
          <div class="pf-v6-c-card__footer">
            <span class="card-partner-logo-set">
              <img src="{{ '/assets/images/logos/splunk-logo.png' | relative_url }}" alt="Splunk" class="card-partner-logo card-partner-logo--light">
              <img src="{{ '/assets/images/logos/splunk-logo-dark.png' | relative_url }}" alt="" class="card-partner-logo card-partner-logo--dark" aria-hidden="true">
            </span>
          </div>
        </div>
      </a>

      <a href="{{ '/README-AIOps-Windows-Cert-Rotation' | relative_url }}" class="card-link" data-tags="windows,aiops,security,solution,published">
        <div class="pf-v6-c-card">
          <div class="pf-v6-c-card__header card-header--labels">
            <span class="pf-v6-c-label pf-m-green">
              <span class="pf-v6-c-label__content">
                <i class="fas fa-check-circle pf-v6-c-label__icon"></i>
                Solution Guide
              </span>
            </span>
            <span class="pf-v6-c-label card-label-track card-label-track--aiops">
              <span class="pf-v6-c-label__content">AIOps</span>
            </span>
            <span class="pf-v6-c-label card-label-track card-label-track--security">
              <span class="pf-v6-c-label__content">Security</span>
            </span>
          </div>
          <div class="pf-v6-c-card__title">
            <h3 class="pf-v6-c-card__title-text">Windows Certificate Rotation with AI Risk Analysis</h3>
          </div>
          <div class="pf-v6-c-card__body">
            Automate Windows certificate rotation end-to-end: Event-Driven Ansible detects expiring certs, AI evaluates risk and timing, Ansible performs the rotation, and ITSM documents the full audit trail.
          </div>
          <div class="pf-v6-c-card__footer">
            <span class="card-partner-logo-set">
              <img src="{{ '/assets/images/logos/windows-logo.png' | relative_url }}" alt="Windows" class="card-partner-logo card-partner-logo--light">
              <img src="{{ '/assets/images/logos/windows-logo-dark.png' | relative_url }}" alt="" class="card-partner-logo card-partner-logo--dark" aria-hidden="true">
            </span>
          </div>
        </div>
      </a>

      <a href="{{ '/README-Dynatrace-AIOps' | relative_url }}" class="card-link" data-tags="dynatrace,aiops,solution,wip">
        <div class="pf-v6-c-card">
          <div class="pf-v6-c-card__header card-header--labels">
            <span class="pf-v6-c-label pf-m-orange">
              <span class="pf-v6-c-label__content">
                <i class="fas fa-exclamation-triangle pf-v6-c-label__icon"></i>
                Work in Progress
              </span>
            </span>
            <span class="pf-v6-c-label card-label-track card-label-track--aiops">
              <span class="pf-v6-c-label__content">AIOps</span>
            </span>
          </div>
          <div class="pf-v6-c-card__title">
            <h3 class="pf-v6-c-card__title-text">Automated Incident Remediation with Dynatrace</h3>
          </div>
          <div class="pf-v6-c-card__body">
            Turn Davis root-cause analysis into governed remediation with Event-Driven Ansible, using either Dynatrace Workflows push or Problems API polling, with entity-tag guardrails and a closed feedback loop onto the Dynatrace timeline.
          </div>
          <div class="pf-v6-c-card__footer">
            <span class="card-partner-logo-set">
              <img src="{{ '/assets/images/logos/dynatrace-logo.svg' | relative_url }}" alt="Dynatrace" class="card-partner-logo card-partner-logo--light">
              <img src="{{ '/assets/images/logos/dynatrace-logo-dark.svg' | relative_url }}" alt="" class="card-partner-logo card-partner-logo--dark" aria-hidden="true">
            </span>
          </div>
        </div>
      </a>

      <a href="{{ '/README-SQS' | relative_url }}" class="card-link" data-tags="aws,aiops,solution,wip">
        <div class="pf-v6-c-card">
          <div class="pf-v6-c-card__header card-header--labels">
            <span class="pf-v6-c-label pf-m-orange">
              <span class="pf-v6-c-label__content">
                <i class="fas fa-exclamation-triangle pf-v6-c-label__icon"></i>
                Work in Progress
              </span>
            </span>
            <span class="pf-v6-c-label card-label-track card-label-track--aiops">
              <span class="pf-v6-c-label__content">AIOps</span>
            </span>
          </div>
          <div class="pf-v6-c-card__title">
            <h3 class="pf-v6-c-card__title-text">AIOps with AWS SQS and Event-Driven Ansible</h3>
          </div>
          <div class="pf-v6-c-card__body">
            Connect Amazon SQS to Event-Driven Ansible so CloudWatch, EventBridge, and other AWS events trigger AI diagnosis and automated remediation without custom polling or Lambda glue code.
          </div>
          <div class="pf-v6-c-card__footer">
            <span class="card-partner-logo-set">
              <img src="{{ '/assets/images/logos/aws-logo.png' | relative_url }}" alt="AWS" class="card-partner-logo card-partner-logo--light">
              <img src="{{ '/assets/images/logos/aws-logo-dark.png' | relative_url }}" alt="" class="card-partner-logo card-partner-logo--dark" aria-hidden="true">
            </span>
          </div>
        </div>
      </a>

      <a href="{{ '/README-AIOps-Azure-Service-Bus' | relative_url }}" class="card-link" data-tags="azure,aiops,solution,wip">
        <div class="pf-v6-c-card">
          <div class="pf-v6-c-card__header card-header--labels">
            <span class="pf-v6-c-label pf-m-orange">
              <span class="pf-v6-c-label__content">
                <i class="fas fa-exclamation-triangle pf-v6-c-label__icon"></i>
                Work in Progress
              </span>
            </span>
            <span class="pf-v6-c-label card-label-track card-label-track--aiops">
              <span class="pf-v6-c-label__content">AIOps</span>
            </span>
          </div>
          <div class="pf-v6-c-card__title">
            <h3 class="pf-v6-c-card__title-text">Event-Driven Remediation with Azure Service Bus</h3>
          </div>
          <div class="pf-v6-c-card__body">
            Connect Azure Service Bus Queues to Event-Driven Ansible for real-time event consumption, AI-driven diagnosis, and automated remediation across hybrid Azure infrastructure.
          </div>
          <div class="pf-v6-c-card__footer">
            <span class="card-partner-logo-set">
              <img src="{{ '/assets/images/logos/azure-logo.png' | relative_url }}" alt="Azure" class="card-partner-logo card-partner-logo--light">
              <img src="{{ '/assets/images/logos/azure-logo-darkmode.png' | relative_url }}" alt="" class="card-partner-logo card-partner-logo--dark" aria-hidden="true">
            </span>
          </div>
        </div>
      </a>

      <a href="{{ '/README-Patching-RHEL' | relative_url }}" class="card-link" data-tags="redhat,aiops,solution,wip">
        <div class="pf-v6-c-card">
          <div class="pf-v6-c-card__header card-header--labels">
            <span class="pf-v6-c-label pf-m-orange">
              <span class="pf-v6-c-label__content">
                <i class="fas fa-exclamation-triangle pf-v6-c-label__icon"></i>
                Work in Progress
              </span>
            </span>
            <span class="pf-v6-c-label card-label-track card-label-track--aiops">
              <span class="pf-v6-c-label__content">AIOps</span>
            </span>
          </div>
          <div class="pf-v6-c-card__title">
            <h3 class="pf-v6-c-card__title-text">RHEL Patching with Red Hat Lightspeed and Ansible MCP Server</h3>
          </div>
          <div class="pf-v6-c-card__body">
            Collapse CVE patching from days to minutes: Red Hat Lightspeed MCP identifies vulnerable RHEL VMs on OpenShift Virtualization, the AAP MCP server surfaces approved remediation, and governed execution patches the fleet with full audit trail.
          </div>
          <div class="pf-v6-c-card__footer">
            <span class="card-partner-logo-set card-partner-logo-set--redhat-ai">
              <img src="{{ '/assets/images/logos/redhat-ai-logo.png' | relative_url }}" alt="Red Hat AI" class="card-partner-logo card-partner-logo--light">
              <img src="{{ '/assets/images/logos/redhat-ai-logo-dark.png' | relative_url }}" alt="" class="card-partner-logo card-partner-logo--dark" aria-hidden="true">
            </span>
          </div>
        </div>
      </a>

      <a href="{{ '/README-OpenShift-EDA-Kafka' | relative_url }}" class="card-link" data-tags="kafka,aiops,solution,published">
        <div class="pf-v6-c-card">
          <div class="pf-v6-c-card__header card-header--labels">
            <span class="pf-v6-c-label pf-m-green">
              <span class="pf-v6-c-label__content">
                <i class="fas fa-check-circle pf-v6-c-label__icon"></i>
                Solution Guide
              </span>
            </span>
            <span class="pf-v6-c-label card-label-track card-label-track--aiops">
              <span class="pf-v6-c-label__content">AIOps</span>
            </span>
          </div>
          <div class="pf-v6-c-card__title">
            <h3 class="pf-v6-c-card__title-text">Consuming OpenShift API Resources with EDA and Kafka</h3>
          </div>
          <div class="pf-v6-c-card__body">
            Capture OpenShift Namespace lifecycle events via Knative APIServerSource, stream them through Kafka, and surface them in Event-Driven Ansible for logging and downstream automation.
          </div>
          <div class="pf-v6-c-card__footer">
            <span class="card-partner-logo-set">
              <img src="{{ '/assets/images/logos/kafka_logo.webp' | relative_url }}" alt="Kafka" class="card-partner-logo card-partner-logo--light">
              <img src="{{ '/assets/images/logos/kafka_logo_dark.png' | relative_url }}" alt="" class="card-partner-logo card-partner-logo--dark" aria-hidden="true">
            </span>
          </div>
        </div>
      </a>

      <a href="{{ '/README-AO-driven-CVE-routing' | relative_url }}" class="card-link" data-tags="redhat,aiops,security,solution,published">
        <div class="pf-v6-c-card">
          <div class="pf-v6-c-card__header card-header--labels">
            <span class="pf-v6-c-label pf-m-green">
              <span class="pf-v6-c-label__content">
                <i class="fas fa-check-circle pf-v6-c-label__icon"></i>
                Solution Guide
              </span>
            </span>
            <span class="pf-v6-c-label card-label-track card-label-track--aiops">
              <span class="pf-v6-c-label__content">AIOps</span>
            </span>
            <span class="pf-v6-c-label card-label-track card-label-track--security">
              <span class="pf-v6-c-label__content">Security</span>
            </span>
          </div>
          <div class="pf-v6-c-card__title">
            <h3 class="pf-v6-c-card__title-text">AI-Driven CVE Routing and Remediation with Automation orchestrator</h3>
          </div>
          <div class="pf-v6-c-card__body">
            One Automation orchestrator workflow handles every CVE type. An AI triage step reads SBOM correlation results and routes to OS patch, app container rebuild, compensating controls, or log-only, with human approval before any production change.
          </div>
          <div class="pf-v6-c-card__footer">
            <span class="card-partner-logo-set card-partner-logo-set--automation-orchestrator">
              <img src="{{ '/assets/images/logos/automation-orchestrator-logo.png' | relative_url }}" alt="" class="card-partner-logo card-partner-logo--light" aria-hidden="true">
              <img src="{{ '/assets/images/logos/automation-orchestrator-logo.png' | relative_url }}" alt="" class="card-partner-logo card-partner-logo--dark" aria-hidden="true">
              <span class="card-partner-logo-label">Automation orchestrator</span>
            </span>
          </div>
        </div>
      </a>

      </div>
      </div>

      <div id="network-automation" class="cards-track-section">
        <div class="cards-track-section__heading">
          <h3 class="cards-track-section__title">Network automation</h3>
          <a href="{{ '/guide-types' | relative_url }}#network-automation" class="guide-section__info" data-tooltip="Partner integrations for network source of truth, configuration, and failover with Ansible Automation Platform." aria-label="Learn about Network automation">
            <i class="fas fa-info-circle" aria-hidden="true"></i>
          </a>
        </div>
        <p class="cards-track-section__intro">Network source of truth, configuration, and failover patterns. Start with the foundational guide below, then explore NetBox, Gluware, and related partner guides. Event-Driven Ansible applies where state changes should trigger governed execution.</p>
        <a href="{{ '/README-Network-Automation' | relative_url }}" id="network-foundational-hero" class="card-link card-link--foundational-hero" data-tags="network,solution,foundational,wip">
          <div class="pf-v6-c-card card-foundational card-foundational--hero">
            <div class="pf-v6-c-card__header card-header--labels">
              <span class="pf-v6-c-label pf-m-orange">
                <span class="pf-v6-c-label__content">
                  <i class="fas fa-exclamation-triangle pf-v6-c-label__icon"></i>
                  Work in Progress
                </span>
              </span>
              <span class="pf-v6-c-label pf-m-green">
                <span class="pf-v6-c-label__content">
                  <i class="fas fa-check-circle pf-v6-c-label__icon"></i>
                  Solution Guide
                </span>
              </span>
              <span class="pf-v6-c-label card-label-style card-label-style--foundational">
                <span class="pf-v6-c-label__content">Foundational</span>
              </span>
            </div>
            <div class="pf-v6-c-card__main card-foundational--hero__main">
              <div class="pf-v6-c-card__title">
                <h3 class="pf-v6-c-card__title-text">Network automation with Ansible</h3>
              </div>
              <div class="pf-v6-c-card__body">
                Foundational NetOps as Code reference: nine use cases from backup and facts through SoT, compliance, health checks, NOS upgrades, Event-Driven Ansible troubleshooting, and device lifecycle. Start here before the guides below.
              </div>
            </div>
          </div>
        </a>
        <div class="pf-v6-l-gallery pf-m-gutter cards-gallery" id="network-gallery">

      <a href="{{ '/README-NetBox-EDA' | relative_url }}" class="card-link" data-tags="netbox,network,solution,published">
        <div class="pf-v6-c-card">
          <div class="pf-v6-c-card__header card-header--labels">
            <span class="pf-v6-c-label pf-m-green">
              <span class="pf-v6-c-label__content">
                <i class="fas fa-check-circle pf-v6-c-label__icon"></i>
                Solution Guide
              </span>
            </span>
            <span class="pf-v6-c-label card-label-track card-label-track--network">
              <span class="pf-v6-c-label__content">Network</span>
            </span>
          </div>
          <div class="pf-v6-c-card__title">
            <h3 class="pf-v6-c-card__title-text">Event-Driven Network Automation with NetBox and AAP</h3>
          </div>
          <div class="pf-v6-c-card__body">
            Keep devices aligned with NetBox as the source of truth -- dynamic inventory, event-driven NTP and banner config, and zero-touch provisioning -- then automate WAN circuit failover with backup discovery, router reconfiguration, and incident reports.
          </div>
          <div class="pf-v6-c-card__footer">
            <span class="card-partner-logo-set card-partner-logo-set--netbox">
              <img src="{{ '/assets/images/logos/logo_netboxlabs_dark_teal-scaled.png' | relative_url }}" alt="NetBox Labs" class="card-partner-logo card-partner-logo--light">
              <img src="{{ '/assets/images/logos/logo_netboxlabs_dark_teal-scaled-darkmode.png' | relative_url }}" alt="" class="card-partner-logo card-partner-logo--dark" aria-hidden="true">
            </span>
          </div>
        </div>
      </a>

      <a href="{{ '/README-Gluware-Network-Automation' | relative_url }}" class="card-link" data-tags="gluware,cisco,network,solution,published">
        <div class="pf-v6-c-card">
          <div class="pf-v6-c-card__header card-header--labels">
            <span class="pf-v6-c-label pf-m-green">
              <span class="pf-v6-c-label__content">
                <i class="fas fa-check-circle pf-v6-c-label__icon"></i>
                Solution Guide
              </span>
            </span>
            <span class="pf-v6-c-label card-label-track card-label-track--network">
              <span class="pf-v6-c-label__content">Network</span>
            </span>
          </div>
          <div class="pf-v6-c-card__title">
            <h3 class="pf-v6-c-card__title-text">Intelligent Network Automation with Gluware and Ansible</h3>
          </div>
          <div class="pf-v6-c-card__body">
            Configuration compliance with closed-loop remediation, multi-vendor OS upgrades, and complex NAC deployments. AAP is the orchestration plane and Gluware is the network intelligence layer.
          </div>
          <div class="pf-v6-c-card__footer">
            <span class="card-partner-logo-set">
              <img src="{{ '/assets/images/logos/glueware-light.png' | relative_url }}" alt="Gluware" class="card-partner-logo card-partner-logo--light">
              <img src="{{ '/assets/images/logos/glueware-dark.png' | relative_url }}" alt="" class="card-partner-logo card-partner-logo--dark" aria-hidden="true">
            </span>
          </div>
        </div>
      </a>

      <a href="{{ '/README-AIOps-LogicMonitor' | relative_url }}" class="card-link" data-tags="logicmonitor,aiops,network,solution,published">
        <div class="pf-v6-c-card">
          <div class="pf-v6-c-card__header card-header--labels">
            <span class="pf-v6-c-label pf-m-green">
              <span class="pf-v6-c-label__content">
                <i class="fas fa-check-circle pf-v6-c-label__icon"></i>
                Solution Guide
              </span>
            </span>
            <span class="pf-v6-c-label card-label-track card-label-track--aiops">
              <span class="pf-v6-c-label__content">AIOps</span>
            </span>
            <span class="pf-v6-c-label card-label-track card-label-track--network">
              <span class="pf-v6-c-label__content">Network</span>
            </span>
          </div>
          <div class="pf-v6-c-card__title">
            <h3 class="pf-v6-c-card__title-text">Closed-Loop Network Remediation with LogicMonitor and Edwin AI</h3>
          </div>
          <div class="pf-v6-c-card__body">
            A crawl-walk-run maturity model for closed-loop network remediation: LogicMonitor Envision maps approved playbooks for manual execution, Edwin AI correlates alerts into Insights for operator-initiated automation, and validated procedures promote to rule-triggered EDA remediation with human approval before writes. Edwin AI chat complements the stages for conversational investigation.
          </div>
          <div class="pf-v6-c-card__footer">
            <span class="card-partner-logo-set card-partner-logo-set--logicmonitor">
              <img src="{{ '/assets/images/logos/logic-monitor-light-mode.png' | relative_url }}" alt="LogicMonitor" class="card-partner-logo card-partner-logo--light">
              <img src="{{ '/assets/images/logos/logic-monitor-dark-mode.png' | relative_url }}" alt="" class="card-partner-logo card-partner-logo--dark" aria-hidden="true">
            </span>
          </div>
        </div>
      </a>
      </div>
      </div>
      
      <div id="security-automation" class="cards-track-section">
        <div class="cards-track-section__heading">
          <h3 class="cards-track-section__title">Security automation</h3>
          <a href="{{ '/guide-types' | relative_url }}#security-automation" class="guide-section__info" data-tooltip="Partner integrations for security response, compliance, and threat mitigation." aria-label="Learn about Security automation">
            <i class="fas fa-info-circle" aria-hidden="true"></i>
          </a>
        </div>
        <p class="cards-track-section__intro">Automated security response, compliance enforcement, and threat mitigation using Ansible Automation Platform. Start with the foundational guide below, then explore SIEM, runtime, vulnerability, and compliance partner guides.</p>
        <a href="{{ '/README-Security-Automation' | relative_url }}" id="security-foundational-hero" class="card-link card-link--foundational-hero" data-tags="security,solution,foundational,wip">
          <div class="pf-v6-c-card card-foundational card-foundational--hero">
            <div class="pf-v6-c-card__header card-header--labels">
              <span class="pf-v6-c-label pf-m-orange">
                <span class="pf-v6-c-label__content">
                  <i class="fas fa-exclamation-triangle pf-v6-c-label__icon"></i>
                  Work in Progress
                </span>
              </span>
              <span class="pf-v6-c-label pf-m-green">
                <span class="pf-v6-c-label__content">
                  <i class="fas fa-check-circle pf-v6-c-label__icon"></i>
                  Solution Guide
                </span>
              </span>
              <span class="pf-v6-c-label card-label-style card-label-style--foundational">
                <span class="pf-v6-c-label__content">Foundational</span>
              </span>
            </div>
            <div class="pf-v6-c-card__main card-foundational--hero__main">
              <div class="pf-v6-c-card__title">
                <h3 class="pf-v6-c-card__title-text">Security automation with Ansible</h3>
              </div>
              <div class="pf-v6-c-card__body">
                Foundational Security automation in the AI era reference: eight use cases from compliance and exposure reporting through mitigation, hardening, Zero Trust deploy, orchestrated incident response, and orchestrated patching. Start here before the guides below.
              </div>
            </div>
          </div>
        </a>
        <div class="pf-v6-l-gallery pf-m-gutter cards-gallery" id="security-gallery">

      <a href="{{ '/README-Satellite-CVE-Remediation' | relative_url }}" class="card-link" data-tags="redhat,security,solution,published">
        <div class="pf-v6-c-card">
          <div class="pf-v6-c-card__header card-header--labels">
            <span class="pf-v6-c-label pf-m-green">
              <span class="pf-v6-c-label__content">
                <i class="fas fa-check-circle pf-v6-c-label__icon"></i>
                Solution Guide
              </span>
            </span>
            <span class="pf-v6-c-label card-label-track card-label-track--security">
              <span class="pf-v6-c-label__content">Security</span>
            </span>
          </div>
          <div class="pf-v6-c-card__title">
            <h3 class="pf-v6-c-card__title-text">Proactive Vulnerability Remediation with Satellite and Event-Driven Ansible</h3>
          </div>
          <div class="pf-v6-c-card__body">
            Closed-loop CVE detection and remediation: a Satellite webhook triggers Event-Driven Ansible, which launches an AAP job to scan on-premises Lightspeed Vulnerability data and install Critical/Important fixes across the fleet. The pattern is fully air-gap capable.
          </div>
          <div class="pf-v6-c-card__footer">
            <span class="card-partner-logo-set card-partner-logo-set--satellite">
              <img src="{{ '/assets/images/logos/satellite-logo.png' | relative_url }}" alt="Red Hat Satellite" class="card-partner-logo card-partner-logo--light">
              <img src="{{ '/assets/images/logos/satellite-logo-dark.png' | relative_url }}" alt="" class="card-partner-logo card-partner-logo--dark" aria-hidden="true">
            </span>
          </div>
        </div>
      </a>

      <a href="{{ '/README-Splunk-Security-EDA' | relative_url }}" class="card-link" data-tags="splunk,security,solution,published">
        <div class="pf-v6-c-card">
          <div class="pf-v6-c-card__header card-header--labels">
            <span class="pf-v6-c-label pf-m-green">
              <span class="pf-v6-c-label__content">
                <i class="fas fa-check-circle pf-v6-c-label__icon"></i>
                Solution Guide
              </span>
            </span>
            <span class="pf-v6-c-label card-label-track card-label-track--security">
              <span class="pf-v6-c-label__content">Security</span>
            </span>
          </div>
          <div class="pf-v6-c-card__title">
            <h3 class="pf-v6-c-card__title-text">Security automation with Splunk and Event-Driven Ansible</h3>
          </div>
          <div class="pf-v6-c-card__body">
            Closed-loop security from Splunk alerts: revoke Vault credentials and stop compromised services on brute-force detection, contain CVEs with OPA-gated patching and compliance evidence, and manage Splunk ES correlation searches, findings, and response plans as code.
          </div>
          <div class="pf-v6-c-card__footer">
            <span class="card-partner-logo-set">
              <img src="{{ '/assets/images/logos/splunk-logo.png' | relative_url }}" alt="Splunk" class="card-partner-logo card-partner-logo--light">
              <img src="{{ '/assets/images/logos/splunk-logo-dark.png' | relative_url }}" alt="" class="card-partner-logo card-partner-logo--dark" aria-hidden="true">
            </span>
          </div>
        </div>
      </a>

      <a href="{{ '/README-AAP-LightWell-AO' | relative_url }}" class="card-link" data-tags="security,solution,published">
        <div class="pf-v6-c-card">
          <div class="pf-v6-c-card__header card-header--labels">
            <span class="pf-v6-c-label pf-m-green">
              <span class="pf-v6-c-label__content">
                <i class="fas fa-check-circle pf-v6-c-label__icon"></i>
                Solution Guide
              </span>
            </span>
            <span class="pf-v6-c-label card-label-track card-label-track--security">
              <span class="pf-v6-c-label__content">Security</span>
            </span>
          </div>
          <div class="pf-v6-c-card__title">
            <h3 class="pf-v6-c-card__title-text">Automated Vulnerability Remediation with Lightwell and Ansible</h3>
          </div>
          <div class="pf-v6-c-card__body">
            Event-driven CVE-to-patch pipeline. Lightwell events trigger EDA, which correlates CVEs against RHTPA SBOMs and automatically patches OS packages or triggers application container rebuilds.
          </div>
          <div class="pf-v6-c-card__footer">
            <span class="card-partner-logo-set card-partner-logo-set--lightwell">
              <img src="{{ '/assets/images/logos/lightwell-logo.png' | relative_url }}" alt="IBM Lightwell" class="card-partner-logo card-partner-logo--light">
              <img src="{{ '/assets/images/logos/lightwell-logo-dark.png' | relative_url }}" alt="" class="card-partner-logo card-partner-logo--dark" aria-hidden="true">
            </span>
          </div>
        </div>
      </a>

      <a href="{{ '/README-STIG-CIS-compliance' | relative_url }}" class="card-link" data-tags="redhat,security,solution,published">
        <div class="pf-v6-c-card">
          <div class="pf-v6-c-card__header card-header--labels">
            <span class="pf-v6-c-label pf-m-green">
              <span class="pf-v6-c-label__content">
                <i class="fas fa-check-circle pf-v6-c-label__icon"></i>
                Solution Guide
              </span>
            </span>
            <span class="pf-v6-c-label card-label-track card-label-track--security">
              <span class="pf-v6-c-label__content">Security</span>
            </span>
          </div>
          <div class="pf-v6-c-card__title">
            <h3 class="pf-v6-c-card__title-text">RHEL 9 STIG and CIS Compliance Scanning with Ansible</h3>
          </div>
          <div class="pf-v6-c-card__body">
            Agentless OpenSCAP scanning against DISA STIG V2R8 and CIS Benchmarks Level 1 and Level 2. No permanent scanner footprint, per-host NDJSON findings to a dashboard, and tag-scoped remediation that applies only the rules you choose.
          </div>
          <div class="pf-v6-c-card__footer">
            <span class="card-partner-logo-set card-partner-logo-set--rhel9">
              <img src="{{ '/assets/images/logos/rhel9-logo.png' | relative_url }}" alt="Red Hat Enterprise Linux 9" class="card-partner-logo card-partner-logo--light">
              <img src="{{ '/assets/images/logos/rhel9-logo-dark.png' | relative_url }}" alt="" class="card-partner-logo card-partner-logo--dark" aria-hidden="true">
            </span>
          </div>
        </div>
      </a>

      <a href="{{ '/README-PQC-Discovery' | relative_url }}" class="card-link" data-tags="redhat,pqc,security,solution,published">
        <div class="pf-v6-c-card">
          <div class="pf-v6-c-card__header card-header--labels">
            <span class="pf-v6-c-label pf-m-green">
              <span class="pf-v6-c-label__content">
                <i class="fas fa-check-circle pf-v6-c-label__icon"></i>
                Solution Guide
              </span>
            </span>
            <span class="pf-v6-c-label card-label-track card-label-track--security">
              <span class="pf-v6-c-label__content">Security</span>
            </span>
          </div>
          <div class="pf-v6-c-card__title">
            <h3 class="pf-v6-c-card__title-text">PQC Discovery: Crypto Agility Automated</h3>
          </div>
          <div class="pf-v6-c-card__body">
            One discovery job writes a CBOM and a verdict per host. A later job changes the RHEL crypto-policy, restarts sshd, and leaves application algorithm lines untouched where that policy already applies.
          </div>
          <div class="pf-v6-c-card__footer">
            <span class="card-partner-logo-set card-partner-logo-set--rhel">
              <img src="{{ '/assets/images/logos/rhel-logo.png' | relative_url }}" alt="Red Hat Enterprise Linux" class="card-partner-logo card-partner-logo--light">
              <img src="{{ '/assets/images/logos/rhel-logo-dark.png' | relative_url }}" alt="" class="card-partner-logo card-partner-logo--dark" aria-hidden="true">
            </span>
          </div>
        </div>
      </a>
      </div>
      </div>

      <div id="virtualization" class="cards-track-section">
        <div class="cards-track-section__heading">
          <h3 class="cards-track-section__title">Virtualization</h3>
          <a href="{{ '/guide-types' | relative_url }}#virtualization" class="guide-section__info" data-tooltip="VM lifecycle and self-healing patterns with Ansible Automation Platform and OpenShift Virtualization." aria-label="Learn about Virtualization">
            <i class="fas fa-info-circle" aria-hidden="true"></i>
          </a>
        </div>
        <p class="cards-track-section__intro">Automate from migration to production on OpenShift Virtualization. Start with the foundational guide below, then explore event-driven remediation and related VM lifecycle guides.</p>
        <a href="{{ '/README-Virtualization' | relative_url }}" id="virtualization-foundational-hero" class="card-link card-link--foundational-hero" data-tags="virtualization,solution,foundational,published">
          <div class="pf-v6-c-card card-foundational card-foundational--hero">
            <div class="pf-v6-c-card__header card-header--labels">
              <span class="pf-v6-c-label pf-m-green">
                <span class="pf-v6-c-label__content">
                  <i class="fas fa-check-circle pf-v6-c-label__icon"></i>
                  Solution Guide
                </span>
              </span>
              <span class="pf-v6-c-label card-label-style card-label-style--foundational">
                <span class="pf-v6-c-label__content">Foundational</span>
              </span>
            </div>
            <div class="pf-v6-c-card__main card-foundational--hero__main">
              <div class="pf-v6-c-card__title">
                <h3 class="pf-v6-c-card__title-text">Virtualization automation with Ansible</h3>
              </div>
              <div class="pf-v6-c-card__body">
                Foundational AAP for OpenShift Virtualization reference: nine use cases from VMware discovery and MTV orchestration through provisioning, snapshots, patching, lifecycle, and event-driven remediation. Start here before the guides below.
              </div>
            </div>
          </div>
        </a>
        <div class="pf-v6-l-gallery pf-m-gutter cards-gallery" id="virtualization-gallery">

      <a href="{{ '/README-Self-Healing-VMs-OpenShift' | relative_url }}" class="card-link" data-tags="redhat,virtualization,solution,published">
        <div class="pf-v6-c-card">
          <div class="pf-v6-c-card__header card-header--labels">
            <span class="pf-v6-c-label pf-m-green">
              <span class="pf-v6-c-label__content">
                <i class="fas fa-check-circle pf-v6-c-label__icon"></i>
                Solution Guide
              </span>
            </span>
            <span class="pf-v6-c-label card-label-track card-label-track--virtualization">
              <span class="pf-v6-c-label__content">Virtualization</span>
            </span>
          </div>
          <div class="pf-v6-c-card__title">
            <h3 class="pf-v6-c-card__title-text">Self-healing VMs on OpenShift</h3>
          </div>
          <div class="pf-v6-c-card__body">
            Closed-loop VM recovery on OpenShift Virtualization: Ansible Automation Platform turns health signals into governed remediations such as configuration re-apply, patching, and controlled restarts, with RBAC, approval gates, and snapshot rollback.
          </div>
          <div class="pf-v6-c-card__footer">
            <span class="card-partner-logo-set card-partner-logo-set--openshift">
              <img src="{{ '/assets/images/logos/openshift-icon.png' | relative_url }}" alt="Red Hat OpenShift" class="card-partner-logo">
            </span>
          </div>
        </div>
      </a>

        </div>
      </div>

    </section>

    <section id="implementation-guides" class="cards-guide-section">
      <div class="cards-guide-section__heading">
        <h2 class="cards-guide-section__title">Implementation Guides</h2>
        <a href="{{ '/guide-types' | relative_url }}#implementation-guides" class="guide-section__info" data-tooltip="How to deploy and configure AAP for reliability, performance, and production outcomes." aria-label="Learn about Implementation Guides">
          <i class="fas fa-info-circle" aria-hidden="true"></i>
        </a>
      </div>
      <div class="cards-track-section cards-track-section--flat">
      <div class="pf-v6-l-gallery pf-m-gutter cards-gallery" id="implementation-gallery">
      <a href="{{ '/README-EDB' | relative_url }}" class="card-link" data-tags="edb,implementation,published">
        <div class="pf-v6-c-card">
          <div class="pf-v6-c-card__header">
            <span class="pf-v6-c-label pf-m-blue">
              <span class="pf-v6-c-label__content">
                <i class="fas fa-cogs pf-v6-c-label__icon"></i>
                Implementation Guide
              </span>
            </span>
          </div>
          <div class="pf-v6-c-card__title">
            <h3 class="pf-v6-c-card__title-text">High-Availability AAP with EDB PostgreSQL DR</h3>
          </div>
          <div class="pf-v6-c-card__body">
            Multi-datacenter Active-Passive disaster recovery for Ansible Automation Platform using EDB Postgres Advanced Server and EDB Failover Manager with sub-5-minute RTO.
          </div>
        </div>
      </a>

      <a href="{{ '/README-IA' | relative_url }}" class="card-link" data-tags="redhat,aiops,implementation,published">
        <div class="pf-v6-c-card">
          <div class="pf-v6-c-card__header card-header--labels">
            <span class="pf-v6-c-label pf-m-blue">
              <span class="pf-v6-c-label__content">
                <i class="fas fa-cogs pf-v6-c-label__icon"></i>
                Implementation Guide
              </span>
            </span>
            <span class="pf-v6-c-label card-label-track card-label-track--aiops">
              <span class="pf-v6-c-label__content">AIOps</span>
            </span>
          </div>
          <div class="pf-v6-c-card__title">
            <h3 class="pf-v6-c-card__title-text">AI Infrastructure automation with Ansible</h3>
          </div>
          <div class="pf-v6-c-card__body">
            Provision and configure Red Hat AI infrastructure, from GPU instances to serving models, using the infra.ai and redhat.ai collections.
          </div>
        </div>
      </a>

      <a href="{{ '/README-Intelligent-Assistant-RHAIIS' | relative_url }}" class="card-link" data-tags="redhat,aiops,implementation,published">
        <div class="pf-v6-c-card">
          <div class="pf-v6-c-card__header card-header--labels">
            <span class="pf-v6-c-label pf-m-blue">
              <span class="pf-v6-c-label__content">
                <i class="fas fa-cogs pf-v6-c-label__icon"></i>
                Implementation Guide
              </span>
            </span>
            <span class="pf-v6-c-label card-label-track card-label-track--aiops">
              <span class="pf-v6-c-label__content">AIOps</span>
            </span>
          </div>
          <div class="pf-v6-c-card__title">
            <h3 class="pf-v6-c-card__title-text">Intelligent Assistant with Red Hat AI Inference Server</h3>
          </div>
          <div class="pf-v6-c-card__body">
            Deploy and configure a self-hosted LLM using Red Hat AI Inference Server on RHEL with GPU acceleration to power the Automation intelligent assistant in AAP.
          </div>
        </div>
      </a>

      <a href="{{ '/README-Ansible-DevTools' | relative_url }}" class="card-link" data-tags="redhat,aiops,implementation,published">
        <div class="pf-v6-c-card">
          <div class="pf-v6-c-card__header card-header--labels">
            <span class="pf-v6-c-label pf-m-blue">
              <span class="pf-v6-c-label__content">
                <i class="fas fa-cogs pf-v6-c-label__icon"></i>
                Implementation Guide
              </span>
            </span>
            <span class="pf-v6-c-label card-label-track card-label-track--aiops">
              <span class="pf-v6-c-label__content">AIOps</span>
            </span>
          </div>
          <div class="pf-v6-c-card__title">
            <h3 class="pf-v6-c-card__title-text">AI-Assisted Ansible Developer Experience</h3>
          </div>
          <div class="pf-v6-c-card__body">
            Standardize your automation developer experience across the organization using Ansible Development Tools, from individual uv/pip installs to enterprise-governed Dev Spaces with 5-minute onboarding.
          </div>
        </div>
      </a>

      <a href="{{ '/README-Ansible-DevSpaces' | relative_url }}" class="card-link" data-tags="redhat,implementation,wip">
        <div class="pf-v6-c-card">
          <div class="pf-v6-c-card__header card-header--labels">
            <span class="pf-v6-c-label pf-m-orange">
              <span class="pf-v6-c-label__content">
                <i class="fas fa-exclamation-triangle pf-v6-c-label__icon"></i>
                Work in Progress
              </span>
            </span>
            <span class="pf-v6-c-label pf-m-blue">
              <span class="pf-v6-c-label__content">
                <i class="fas fa-cogs pf-v6-c-label__icon"></i>
                Implementation Guide
              </span>
            </span>
          </div>
          <div class="pf-v6-c-card__title">
            <h3 class="pf-v6-c-card__title-text">Ansible Development Workspaces</h3>
          </div>
          <div class="pf-v6-c-card__body">
            Tiered image layering strategy for Ansible Dev Spaces on OpenShift. Deliver governed, customizable development environments across multiple automation domains using standard BuildConfigs and ImageStreams.
          </div>
        </div>
      </a>

      <a href="{{ '/README-Windows-Estate-Onboarding' | relative_url }}" class="card-link" data-tags="windows,implementation,wip">
        <div class="pf-v6-c-card">
          <div class="pf-v6-c-card__header card-header--labels">
            <span class="pf-v6-c-label pf-m-orange">
              <span class="pf-v6-c-label__content">
                <i class="fas fa-exclamation-triangle pf-v6-c-label__icon"></i>
                Work in Progress
              </span>
            </span>
            <span class="pf-v6-c-label pf-m-blue">
              <span class="pf-v6-c-label__content">
                <i class="fas fa-cogs pf-v6-c-label__icon"></i>
                Implementation Guide
              </span>
            </span>
          </div>
          <div class="pf-v6-c-card__title">
            <h3 class="pf-v6-c-card__title-text">Standardize Windows server onboarding</h3>
          </div>
          <div class="pf-v6-c-card__body">
            Move a Windows server from directory onboarding through baseline configuration, IIS deployment, and management registration with a consistent, auditable readiness record.
          </div>
        </div>
      </a>

      <a href="{{ '/README-Windows-IIS-Deployment' | relative_url }}" class="card-link" data-tags="windows,implementation,wip">
        <div class="pf-v6-c-card">
          <div class="pf-v6-c-card__header card-header--labels">
            <span class="pf-v6-c-label pf-m-orange">
              <span class="pf-v6-c-label__content">
                <i class="fas fa-exclamation-triangle pf-v6-c-label__icon"></i>
                Work in Progress
              </span>
            </span>
            <span class="pf-v6-c-label pf-m-blue">
              <span class="pf-v6-c-label__content">
                <i class="fas fa-cogs pf-v6-c-label__icon"></i>
                Implementation Guide
              </span>
            </span>
          </div>
          <div class="pf-v6-c-card__title">
            <h3 class="pf-v6-c-card__title-text">Deploy and validate IIS web applications</h3>
          </div>
          <div class="pf-v6-c-card__body">
            Deploy an IIS application with a dedicated identity, HTTPS binding, and an application health gate, replacing independent scripts and manual cutovers.
          </div>
        </div>
      </a>

      <a href="{{ '/README-Windows-SCOM-Remediation' | relative_url }}" class="card-link" data-tags="windows,implementation,wip">
        <div class="pf-v6-c-card">
          <div class="pf-v6-c-card__header card-header--labels">
            <span class="pf-v6-c-label pf-m-orange">
              <span class="pf-v6-c-label__content">
                <i class="fas fa-exclamation-triangle pf-v6-c-label__icon"></i>
                Work in Progress
              </span>
            </span>
            <span class="pf-v6-c-label pf-m-blue">
              <span class="pf-v6-c-label__content">
                <i class="fas fa-cogs pf-v6-c-label__icon"></i>
                Implementation Guide
              </span>
            </span>
          </div>
          <div class="pf-v6-c-card__title">
            <h3 class="pf-v6-c-card__title-text">Resolve known Windows service incidents from SCOM alerts</h3>
          </div>
          <div class="pf-v6-c-card__body">
            Route a known SCOM incident through Event-Driven Ansible, controlled remediation, health verification, and escalation instead of manual triage.
          </div>
        </div>
      </a>

      <a href="{{ '/README-Windows-SCVMM-HyperV-Provisioning' | relative_url }}" class="card-link" data-tags="windows,implementation,wip">
        <div class="pf-v6-c-card">
          <div class="pf-v6-c-card__header card-header--labels">
            <span class="pf-v6-c-label pf-m-orange">
              <span class="pf-v6-c-label__content">
                <i class="fas fa-exclamation-triangle pf-v6-c-label__icon"></i>
                Work in Progress
              </span>
            </span>
            <span class="pf-v6-c-label pf-m-blue">
              <span class="pf-v6-c-label__content">
                <i class="fas fa-cogs pf-v6-c-label__icon"></i>
                Implementation Guide
              </span>
            </span>
          </div>
          <div class="pf-v6-c-card__title">
            <h3 class="pf-v6-c-card__title-text">Provision Windows virtual machines with SCVMM and Hyper-V</h3>
          </div>
          <div class="pf-v6-c-card__body">
            Provision a template-based Windows VM and bring it into domain inventory and baseline management, instead of leaving it ready in the virtualization platform but not in operations.
          </div>
        </div>
      </a>

      <a href="{{ '/README-Windows-Patching-Pipeline' | relative_url }}" class="card-link" data-tags="windows,implementation,wip">
        <div class="pf-v6-c-card">
          <div class="pf-v6-c-card__header card-header--labels">
            <span class="pf-v6-c-label pf-m-orange">
              <span class="pf-v6-c-label__content">
                <i class="fas fa-exclamation-triangle pf-v6-c-label__icon"></i>
                Work in Progress
              </span>
            </span>
            <span class="pf-v6-c-label pf-m-blue">
              <span class="pf-v6-c-label__content">
                <i class="fas fa-cogs pf-v6-c-label__icon"></i>
                Implementation Guide
              </span>
            </span>
          </div>
          <div class="pf-v6-c-card__title">
            <h3 class="pf-v6-c-card__title-text">Patch Windows servers in stages with health checks</h3>
          </div>
          <div class="pf-v6-c-card__body">
            Apply approved Windows updates in controlled rings with reboot coordination, health checks, and compliance evidence.
          </div>
        </div>
      </a>

      <a href="{{ '/README-AAP-Performance-Capacity-Automation-Design' | relative_url }}" class="card-link" data-tags="ansible,aap,performance,capacity,reliability,implementation,wip">
        <div class="pf-v6-c-card">
          <div class="pf-v6-c-card__header card-header--labels">
            <span class="pf-v6-c-label pf-m-orange">
              <span class="pf-v6-c-label__content">
                <i class="fas fa-exclamation-triangle pf-v6-c-label__icon"></i>
                Work in Progress
              </span>
            </span>
            <span class="pf-v6-c-label pf-m-blue">
              <span class="pf-v6-c-label__content">
                <i class="fas fa-cogs pf-v6-c-label__icon"></i>
                Implementation Guide
              </span>
            </span>
          </div>
          <div class="pf-v6-c-card__title">
            <h3 class="pf-v6-c-card__title-text">Designing a reliable, measurable Ansible Automation Platform workload</h3>
          </div>
          <div class="pf-v6-c-card__body">
            Assess AAP workload shape, isolate limiting dependencies, choose targeted remediations, and validate performance and capacity changes with comparable evidence.
          </div>
        </div>
      </a>

      <a href="{{ '/README-AAP-HA-DR-OpenShift' | relative_url }}" class="card-link" data-tags="cloudnativepg,implementation,published">
        <div class="pf-v6-c-card">
          <div class="pf-v6-c-card__header">
            <span class="pf-v6-c-label pf-m-blue">
              <span class="pf-v6-c-label__content">
                <i class="fas fa-cogs pf-v6-c-label__icon"></i>
                Implementation Guide
              </span>
            </span>
          </div>
          <div class="pf-v6-c-card__title">
            <h3 class="pf-v6-c-card__title-text">AAP HA/DR on OpenShift with CloudNativePG</h3>
          </div>
          <div class="pf-v6-c-card__body">
            Two-site active-passive disaster recovery for Ansible Automation Platform 2.7 on OpenShift using CloudNativePG cross-cluster replication, shared secrets, and controlled switchover procedures.
          </div>
        </div>
      </a>

      <a href="{{ '/README-AAP-PostgreSQL-Autovacuum-Tuning' | relative_url }}" class="card-link" data-tags="implementation,published">
        <div class="pf-v6-c-card">
          <div class="pf-v6-c-card__header">
            <span class="pf-v6-c-label pf-m-blue">
              <span class="pf-v6-c-label__content">
                <i class="fas fa-cogs pf-v6-c-label__icon"></i>
                Implementation Guide
              </span>
            </span>
          </div>
          <div class="pf-v6-c-card__title">
            <h3 class="pf-v6-c-card__title-text">PostgreSQL Autovacuum Tuning for AAP</h3>
          </div>
          <div class="pf-v6-c-card__body">
            Three targeted autovacuum parameter changes, tested in order of impact, keep large AAP tables continuously clean at enterprise scale.
          </div>
        </div>
      </a>

      <a href="{{ '/README-Falco-runtime-mitigation' | relative_url }}" class="card-link" data-tags="security,implementation,published">
        <div class="pf-v6-c-card">
          <div class="pf-v6-c-card__header card-header--labels">
            <span class="pf-v6-c-label pf-m-blue">
              <span class="pf-v6-c-label__content">
                <i class="fas fa-cogs pf-v6-c-label__icon"></i>
                Implementation Guide
              </span>
            </span>
            <span class="pf-v6-c-label card-label-track card-label-track--security">
              <span class="pf-v6-c-label__content">Security</span>
            </span>
          </div>
          <div class="pf-v6-c-card__title">
            <h3 class="pf-v6-c-card__title-text">Automated runtime mitigation for Linux OT hosts</h3>
          </div>
          <div class="pf-v6-c-card__body">
            Closed-loop automated enforcement architecture using Falco for runtime syscall monitoring and Event-Driven Ansible to dynamically apply MITRE ATT&CK mitigation policies.
          </div>
        </div>
      </a>

      <a href="{{ '/README-Exposure-Reporting' | relative_url }}" class="card-link" data-tags="redhat,security,implementation,published">
        <div class="pf-v6-c-card">
          <div class="pf-v6-c-card__header card-header--labels">
            <span class="pf-v6-c-label pf-m-blue">
              <span class="pf-v6-c-label__content">
                <i class="fas fa-cogs pf-v6-c-label__icon"></i>
                Implementation Guide
              </span>
            </span>
            <span class="pf-v6-c-label card-label-track card-label-track--security">
              <span class="pf-v6-c-label__content">Security</span>
            </span>
          </div>
          <div class="pf-v6-c-card__title">
            <h3 class="pf-v6-c-card__title-text">Exposure Reporting: Map CVE notifications to inventory</h3>
          </div>
          <div class="pf-v6-c-card__body">
            Query Red Hat Trusted Profile Analyzer for a CVE, match the SBOMs that contain the vulnerable package to Ansible inventory hosts, and publish an exposure report plus a Controller inventory that remediation jobs can target.
          </div>
        </div>
      </a>

      <a href="{{ '/README-Compliance-Governance-with-policy' | relative_url }}" class="card-link" data-tags="security,implementation,published">
        <div class="pf-v6-c-card">
          <div class="pf-v6-c-card__header card-header--labels">
            <span class="pf-v6-c-label pf-m-blue">
              <span class="pf-v6-c-label__content">
                <i class="fas fa-cogs pf-v6-c-label__icon"></i>
                Implementation Guide
              </span>
            </span>
            <span class="pf-v6-c-label card-label-track card-label-track--security">
              <span class="pf-v6-c-label__content">Security</span>
            </span>
          </div>
          <div class="pf-v6-c-card__title">
            <h3 class="pf-v6-c-card__title-text">Enforcing Compliance and Network Governance</h3>
          </div>
          <div class="pf-v6-c-card__body">
            Continuous compliance monitoring with EDA drift remediation, OPA contextual change-control gates (blast radius, change windows, ITSM tickets), and SPIFFE/SPIRE workload identity, with a full audit trail in AAP Controller.
          </div>
        </div>
      </a>

      <a href="{{ '/README-ZTA-with-AAP' | relative_url }}" class="card-link" data-tags="security,implementation,published">
        <div class="pf-v6-c-card">
          <div class="pf-v6-c-card__header card-header--labels">
            <span class="pf-v6-c-label pf-m-blue">
              <span class="pf-v6-c-label__content">
                <i class="fas fa-cogs pf-v6-c-label__icon"></i>
                Implementation Guide
              </span>
            </span>
            <span class="pf-v6-c-label card-label-track card-label-track--security">
              <span class="pf-v6-c-label__content">Security</span>
            </span>
          </div>
          <div class="pf-v6-c-card__title">
            <h3 class="pf-v6-c-card__title-text">Zero Trust Architecture Infrastructure with Ansible Automation Platform</h3>
          </div>
          <div class="pf-v6-c-card__body">
            AAP 2.6 as the NIST SP 800-207 Policy Enforcement Point. Identity (IdM), policy (OPA), secrets (Vault), workload identity (SPIFFE/SPIRE), and network enforcement (Arista) wire into one auditable automation fabric.
          </div>
        </div>
      </a>

      <a href="{{ '/README-CME' | relative_url }}" class="card-link" data-tags="redhat,security,implementation,published">
        <div class="pf-v6-c-card">
          <div class="pf-v6-c-card__header card-header--labels">
            <span class="pf-v6-c-label pf-m-blue">
              <span class="pf-v6-c-label__content">
                <i class="fas fa-cogs pf-v6-c-label__icon"></i>
                Implementation Guide
              </span>
            </span>
            <span class="pf-v6-c-label card-label-track card-label-track--security">
              <span class="pf-v6-c-label__content">Security</span>
            </span>
          </div>
          <div class="pf-v6-c-card__title">
            <h3 class="pf-v6-c-card__title-text">Automated CVE Response and Compliance Verification with CME</h3>
          </div>
          <div class="pf-v6-c-card__body">
            Automate the full CVE response lifecycle with 118 compliance-as-code controls. CME maps CVEs to defensive controls, verifies fleet posture, remediates automatically, and calculates CVSS score attenuation.
          </div>
        </div>
      </a>

      </div>
      </div>
    </section>

    <div class="cards-contributing">
      <h2>Contributing</h2>
      <p>Writing a new guide? Start with <a href="{{ '/contributing/' | relative_url }}">How to contribute</a> (pull requests, fork preview, AI prompts), then the <a href="{{ '/best-practices/' | relative_url }}">Best Practices hub</a> for the Solution Guide or Implementation Guide framework and rubric.</p>
    </div>

  </div>
</div>

<script>
(function () {
  var headerInput = document.getElementById('header-search');
  var filterClearBtn = document.getElementById('filter-clear');
  var countEl = document.getElementById('guide-search-count');
  var allCards = document.querySelectorAll('.card-link');
  var legacyDetails = document.querySelector('details.legacy-guides');
  var statusCheckboxes = document.querySelectorAll('.cards-sidebar__checkbox--status input');
  var trackCheckboxes = document.querySelectorAll('.cards-sidebar__checkbox--track input');
  var partnerCheckboxes = document.querySelectorAll('.cards-sidebar__checkbox--partner input');
  var publishedCheckbox = document.querySelector('.cards-sidebar__checkbox--status input[value="published"]');
  var wipCheckbox = document.querySelector('.cards-sidebar__checkbox--status input[value="wip"]');
  var cardsMain = document.querySelector('.cards-main');
  var solutionGuidesSection = document.getElementById('solution-guides');
  var sectionConfigs = [
    { section: document.getElementById('aiops-solutions'), gallery: document.getElementById('aiops-gallery'), hero: document.getElementById('aiops-foundational-hero') },
    { section: document.getElementById('network-automation'), gallery: document.getElementById('network-gallery'), hero: document.getElementById('network-foundational-hero') },
    { section: document.getElementById('security-automation'), gallery: document.getElementById('security-gallery'), hero: document.getElementById('security-foundational-hero') },
    { section: document.getElementById('virtualization'), gallery: document.getElementById('virtualization-gallery'), hero: document.getElementById('virtualization-foundational-hero') },
    { section: document.getElementById('implementation-guides'), gallery: document.getElementById('implementation-gallery') }
  ];
  var trackSectionIds = {
    aiops: 'aiops-solutions',
    network: 'network-automation',
    security: 'security-automation',
    virtualization: 'virtualization'
  };
  var solutionTrackOrder = ['aiops-solutions', 'network-automation', 'security-automation', 'virtualization']
    .map(function (id) { return document.getElementById(id); })
    .filter(Boolean);

  if (!headerInput) return;

  function restoreTrackSectionOrder() {
    if (!solutionGuidesSection || !solutionTrackOrder.length) return;
    var heading = solutionGuidesSection.querySelector('.cards-guide-section__heading');
    var anchor = heading || null;
    solutionTrackOrder.forEach(function (el) {
      if (anchor) {
        solutionGuidesSection.insertBefore(el, anchor.nextSibling);
        anchor = el;
      } else {
        solutionGuidesSection.appendChild(el);
      }
    });
  }

  function promoteHomeTrackSection(track) {
    if (!solutionGuidesSection || !trackSectionIds[track]) return;
    var home = document.getElementById(trackSectionIds[track]);
    if (!home) return;
    var heading = solutionGuidesSection.querySelector('.cards-guide-section__heading');
    solutionGuidesSection.insertBefore(home, heading ? heading.nextSibling : solutionGuidesSection.firstChild);
  }

  function getCardText(card) {
    var title = card.querySelector('.pf-v6-c-card__title-text');
    var body = card.querySelector('.pf-v6-c-card__body');
    var labels = card.querySelectorAll('.pf-v6-c-label__content');
    var text = '';
    if (title) text += ' ' + title.textContent;
    if (body) text += ' ' + body.textContent;
    labels.forEach(function (l) { text += ' ' + l.textContent; });
    return text.toLowerCase();
  }

  function getCardTags(card) {
    return (card.getAttribute('data-tags') || '').split(',').map(function (s) { return s.trim(); });
  }

  function getActiveStatus() {
    var active = [];
    statusCheckboxes.forEach(function (cb) {
      if (cb.checked) active.push(cb.value);
    });
    return active;
  }

  function getActivePartners() {
    var active = [];
    partnerCheckboxes.forEach(function (cb) {
      if (cb.checked) active.push(cb.value);
    });
    return active;
  }

  function getActiveTracks() {
    var active = [];
    trackCheckboxes.forEach(function (cb) {
      if (cb.checked) active.push(cb.value);
    });
    return active;
  }

  function isDefaultStatusFilter() {
    return publishedCheckbox && publishedCheckbox.checked && wipCheckbox && wipCheckbox.checked;
  }

  function hasActiveFilters(query, activePartners, activeTracks) {
    return query || activePartners.length || activeTracks.length || !isDefaultStatusFilter();
  }

  function countVisibleCards(container) {
    var count = 0;
    if (!container) return 0;
    container.querySelectorAll('.card-link').forEach(function (card) {
      if (card.style.display !== 'none') count++;
    });
    return count;
  }

  function updateSectionVisibility(filterContext) {
    var onlyPublishedDefault = filterContext && filterContext.onlyPublishedDefault;
    var hasOtherFilters = filterContext && filterContext.hasOtherFilters;

    sectionConfigs.forEach(function (cfg) {
      if (!cfg.section || !cfg.gallery) return;
      var visibleInGallery = countVisibleCards(cfg.gallery);
      var totalInGallery = cfg.gallery.querySelectorAll('.card-link').length;
      var heroVisible = cfg.hero && cfg.hero.style.display !== 'none' ? 1 : 0;
      var sectionVisible = visibleInGallery + heroVisible;

      if (cfg.emptyState) {
        var showEmpty = visibleInGallery === 0 && totalInGallery > 0 && onlyPublishedDefault && !hasOtherFilters;
        cfg.emptyState.hidden = !showEmpty;
        cfg.gallery.style.display = showEmpty ? 'none' : '';
        cfg.section.style.display = sectionVisible > 0 || showEmpty ? '' : 'none';
        return;
      }

      if (cfg.hero) {
        cfg.section.style.display = sectionVisible === 0 ? 'none' : '';
        return;
      }

      cfg.section.style.display = visibleInGallery === 0 ? 'none' : '';
    });

    if (solutionGuidesSection) {
      var aiopsSection = document.getElementById('aiops-solutions');
      var networkSection = document.getElementById('network-automation');
      var securitySection = document.getElementById('security-automation');
      var virtualizationSection = document.getElementById('virtualization');
      var solutionVisible = (aiopsSection && aiopsSection.style.display !== 'none')
        || (networkSection && networkSection.style.display !== 'none')
        || (securitySection && securitySection.style.display !== 'none')
        || (virtualizationSection && virtualizationSection.style.display !== 'none');
      solutionGuidesSection.style.display = solutionVisible ? '' : 'none';
    }
  }

  function filterCards() {
    var query = headerInput.value.toLowerCase().trim();
    var activeStatus = getActiveStatus();
    var activePartners = getActivePartners();
    var activeTracks = getActiveTracks();
    var showClear = hasActiveFilters(query, activePartners, activeTracks);
    filterClearBtn.style.display = showClear ? 'inline' : 'none';

    var visible = 0;
    var legacyHasMatch = false;

    allCards.forEach(function (card) {
      var cardTags = getCardTags(card);
      var textMatch = !query || getCardText(card).indexOf(query) !== -1;
      var statusMatch = !activeStatus.length || activeStatus.some(function (s) { return cardTags.indexOf(s) !== -1; });
      var partnerMatch = !activePartners.length || activePartners.some(function (p) { return cardTags.indexOf(p) !== -1; });
      // Category filters apply to every card type (Solution and Implementation).
      var trackMatch = !activeTracks.length || activeTracks.some(function (t) { return cardTags.indexOf(t) !== -1; });
      var show = textMatch && statusMatch && partnerMatch && trackMatch;
      card.style.display = show ? '' : 'none';
      if (show) {
        visible++;
        if (legacyDetails && legacyDetails.contains(card)) legacyHasMatch = true;
      }
    });

    // Cross-listed guides appear in multiple galleries unfiltered. When any
    // search/partner/track filter is on, keep one card per href so counts stay sane.
    var filtersActive = !!(query || activePartners.length || activeTracks.length);
    if (filtersActive) {
      var seenHrefs = {};
      visible = 0;
      legacyHasMatch = false;
      allCards.forEach(function (card) {
        if (card.style.display === 'none') return;
        var href = card.getAttribute('href') || '';
        if (seenHrefs[href]) {
          card.style.display = 'none';
          return;
        }
        seenHrefs[href] = true;
        visible++;
        if (legacyDetails && legacyDetails.contains(card)) legacyHasMatch = true;
      });
    }

    updateSectionVisibility({
      onlyPublishedDefault: isDefaultStatusFilter(),
      hasOtherFilters: filtersActive
    });

    if (legacyDetails) {
      var legacyVisible = 0;
      legacyDetails.querySelectorAll('.card-link').forEach(function (card) {
        if (card.style.display !== 'none') legacyVisible++;
      });
      legacyDetails.style.display = legacyVisible === 0 ? 'none' : '';
      if (legacyHasMatch) legacyDetails.setAttribute('open', '');
      else if (hasActiveFilters(query, activePartners, activeTracks)) legacyDetails.removeAttribute('open');
    }

    if (hasActiveFilters(query, activePartners, activeTracks)) {
      countEl.textContent = visible === 0
        ? 'No guides match your filters.'
        : visible + ' guide' + (visible !== 1 ? 's' : '') + ' found.';
    } else {
      countEl.textContent = '';
    }

    if (cardsMain) {
      cardsMain.classList.toggle('cards-main--partner-filter', activePartners.length > 0);
      cardsMain.classList.toggle('cards-main--category-filter', activeTracks.length > 0);
    }

    // Single category selected: put that category's foundational section first so
    // cross-listed cards from earlier galleries (e.g. AIOps+Security) cannot sit above it.
    if (activeTracks.length === 1) {
      promoteHomeTrackSection(activeTracks[0]);
    } else {
      restoreTrackSectionOrder();
    }
  }

  headerInput.addEventListener('input', filterCards);

  statusCheckboxes.forEach(function (cb) {
    cb.addEventListener('change', filterCards);
  });

  // Categories are radios (one at a time). Click the selected one again to clear it.
  // Partners stay multi-select checkboxes.
  trackCheckboxes.forEach(function (cb) {
    cb.addEventListener('click', function () {
      if (cb.getAttribute('data-selected') === 'true') {
        cb.checked = false;
        cb.removeAttribute('data-selected');
      } else {
        trackCheckboxes.forEach(function (other) { other.removeAttribute('data-selected'); });
        if (cb.checked) cb.setAttribute('data-selected', 'true');
      }
      filterCards();
    });
  });

  partnerCheckboxes.forEach(function (cb) {
    cb.addEventListener('change', filterCards);
  });

  filterClearBtn.addEventListener('click', function () {
    trackCheckboxes.forEach(function (cb) {
      cb.checked = false;
      cb.removeAttribute('data-selected');
    });
    partnerCheckboxes.forEach(function (cb) { cb.checked = false; });
    if (publishedCheckbox) publishedCheckbox.checked = true;
    if (wipCheckbox) wipCheckbox.checked = true;
    headerInput.value = '';
    restoreTrackSectionOrder();
    filterCards();
  });

  filterClearBtn.style.display = 'none';
  filterCards();
})();
</script>
