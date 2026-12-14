---
layout: default
title: What's New
permalink: /updates/
---

<div class="hub-intro-row">
  <p class="guide-types-lead">Automated release notes for this site -- new solution guides, notable guide updates, and site changes from the last 30 days. Regenerated weekly from git history.</p>
</div>

<!-- BEGIN:AUTO-UPDATES -->
*Rolling window: 2026-11-14 to 2026-12-14. Regenerated weekly from git history.*

### New guides

- [Designing a reliable, measurable Ansible Automation Platform workload]({{ "/README-AAP-Performance-Capacity-Automation-Design" | relative_url }}) -- docs: add AAP performance capacity solution guide
- [Automated Incident Remediation with Dynatrace and Event-Driven Ansible]({{ "/README-Dynatrace-AIOps" | relative_url }}) -- Add Dynatrace and Event-Driven Ansible solution guide
- [Standardize Windows server onboarding]({{ "/README-Windows-Estate-Onboarding" | relative_url }}) -- docs: re-add Windows guides from PRs #98-102
- [Deploy and validate IIS web applications]({{ "/README-Windows-IIS-Deployment" | relative_url }}) -- docs: re-add Windows guides from PRs #98-102
- [Patch Windows servers in stages with health checks]({{ "/README-Windows-Patching-Pipeline" | relative_url }}) -- docs: re-add Windows guides from PRs #98-102
- [Resolve known Windows service incidents from SCOM alerts]({{ "/README-Windows-SCOM-Remediation" | relative_url }}) -- docs: re-add Windows guides from PRs #98-102
- [Provision Windows virtual machines with SCVMM and Hyper-V]({{ "/README-Windows-SCVMM-HyperV-Provisioning" | relative_url }}) -- docs: re-add Windows guides from PRs #98-102
- [ZTA]({{ "/README-ZTA" | relative_url }}) -- Add machine-readable guides catalog for RAG ingestion.

### Guide updates

- [PostgreSQL Autovacuum Tuning Guide for Ansible Automation Platform]({{ "/README-AAP-PostgreSQL-Autovacuum-Tuning" | relative_url }}): Fix root-relative home link in Autovacuum guide. (#105)
- [Event-Driven Remediation with Azure Service Bus and Ansible]({{ "/README-AIOps-Azure-Service-Bus" | relative_url }}): Point guide outbound links at their final redirect destinations. (#106)
- [LogicMonitor + Ansible Automation Platform: AIOps Solution Guide]({{ "/README-AIOps-LogicMonitor" | relative_url }}): docs: rename CyberArk vault example to Idira
- [AIOps with Splunk and Event-Driven Ansible]({{ "/README-AIOps-Splunk-ITSI" | relative_url }}): Point guide outbound links at their final redirect destinations. (#106)
- [Incident and Ticket Enrichment]({{ "/README-AIOps-Use-Case-01-Incident-Ticket-Enrichment" | relative_url }}): Fix RHAIIS product link in Incident Ticket Enrichment. (#113)
- [Self-healing infrastructure: From EDA to Orchestrated Automation]({{ "/README-AIOps-Use-Case-06-Self-Healing-Infrastructure" | relative_url }}): Point guide outbound links at their final redirect destinations. (#106)
- [Windows Certificate Rotation with AI Risk Analysis]({{ "/README-AIOps-Windows-Cert-Rotation" | relative_url }}): Point guide outbound links at their final redirect destinations. (#106)
- [AIOps automation with Ansible]({{ "/README-AIOps" | relative_url }}): Add Dynatrace and Event-Driven Ansible solution guide
- [Ansible Development Workspaces]({{ "/README-Ansible-DevSpaces" | relative_url }}): Point guide outbound links at their final redirect destinations. (#106)
- [AI-Assisted Ansible Developer Experience]({{ "/README-Ansible-DevTools" | relative_url }}): Point guide outbound links at their final redirect destinations. (#106)
- [High-Availability Ansible Automation Platform with EDB PostgreSQL Active-Passive DR]({{ "/README-EDB" | relative_url }}): Point guide outbound links at their final redirect destinations. (#106)
- [Intelligent Network Automation with Gluware and Ansible]({{ "/README-Gluware-Network-Automation" | relative_url }}): Publish the Gluware Network Automation Solution Guide.
- [AI Infrastructure Automation with Ansible]({{ "/README-IA" | relative_url }}): Point guide outbound links at their final redirect destinations. (#106)
- [Automated Incident Remediation with IBM Instana and Ansible Automation Platform]({{ "/README-Instana-AIOps" | relative_url }}): Point guide outbound links at their final redirect destinations. (#106)
- [Configuring Ansible Lightspeed intelligent assistant with Red Hat AI Inference Server on RHEL]({{ "/README-Intelligent-Assistant-RHAIIS" | relative_url }}): Point guide outbound links at their final redirect destinations. (#106)
- [Using Event-Driven Ansible to Consume OpenShift API Resources With Kafka]({{ "/README-OpenShift-EDA-Kafka" | relative_url }}): Fix OpenShift EDA validation naming and callout typos.
- [PQC Discovery: Crypto Agility Automated]({{ "/README-PQC-Discovery" | relative_url }}): docs: retitle the PQC guide to PQC Discovery: Crypto Agility Automated
- [RHEL Patching with Red Hat Lightspeed and Ansible MCP Server]({{ "/README-Patching-RHEL" | relative_url }}): Point guide outbound links at their final redirect destinations. (#106)
- [AIOps with AWS SQS and Event-Driven Ansible]({{ "/README-SQS" | relative_url }}): Point guide outbound links at their final redirect destinations. (#106)
- [RHEL 9 STIG and CIS compliance scanning with Ansible]({{ "/README-STIG-CIS-compliance" | relative_url }}): Fix STIG guide page metadata
- [Compliance]({{ "/README-Security-Use-Case-01-Compliance" | relative_url }}): docs: retitle the PQC guide to PQC Discovery: Crypto Agility Automated
- [Self-healing VMs on OpenShift]({{ "/README-Self-Healing-VMs-OpenShift" | relative_url }}): docs: use the OpenShift technology icon in hero and catalog card
- [Zero Trust Architecture infrastructure with Ansible Automation Platform]({{ "/README-ZTA-with-AAP" | relative_url }}): Point guide outbound links at their final redirect destinations. (#106)

### Site and tooling

- Publish the Gluware Network Automation Solution Guide.
- Remove the blank band above the contribute overview card.
- Tighten contribute hub structure after layout polish.
- Polish contribute expanders: spacing, hierarchy, and quiet chrome.
- Revise contribute hub: docs-as-code intro, expanders, fixed prompts.
- Add How to contribute hub for PRs, fork preview, and AI prompts.
- docs: retitle the PQC guide to PQC Discovery: Crypto Agility Automated
- docs: align the PQC guide with the current collection and catalog
- Retag performance capacity guide as Implementation WIP.
- docs: mark performance guide WIP in catalog
- docs: use the OpenShift technology icon in hero and catalog card
- docs: promote Virtualization guides from WIP to Published
- docs: mark Windows guides WIP, reclassify as Implementation Guides
- docs: re-add Windows guides from PRs #98-102
- Revert "Merge pull request #98 from stevefulme1/docs/windows-staged-patching"

_…and 8 more site commits in this window._

<!-- END:AUTO-UPDATES -->

<p class="guide-types-lead" style="margin-top: 2rem;">Want to contribute a guide? Start with the <a href="{{ '/best-practices/' | relative_url }}">Best Practices hub</a>.</p>
