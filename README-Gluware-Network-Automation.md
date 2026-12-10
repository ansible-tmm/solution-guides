{% raw %}
<div class="guide-header">

<h1>Intelligent Network Automation with Gluware and Ansible</h1>

<span class="guide-type-badge guide-type-badge--solution"><i class="fas fa-check-circle" aria-hidden="true"></i> Solution Guide</span>

</div>

<style>
  div#toc {
    display: none;
  }
</style>

> **Work in Progress.**
>
> This guide is a draft reformatted from the Gluware Ansible Certified Collection Solution Guide (v1.1, December 2026). Partner logos, Arcade demos, and additional validation detail are expected in a future revision.

<div class="guide-hero-callout guide-hero-partner guide-hero-partner--gluware" role="img" aria-label="Ansible Automation Platform and Gluware">
  <img src="assets/images/logos/aap-ansible-icon.png" alt="" class="guide-hero-callout__icon" width="36" height="36">
  <span class="guide-hero-partner__plus" aria-hidden="true">+</span>
  <span class="guide-hero-partner__partner card-partner-logo-set">
    <img src="assets/images/logos/glueware-light.png" alt="Gluware" class="card-partner-logo card-partner-logo--light" width="113" height="32">
    <img src="assets/images/logos/glueware-dark.png" alt="" class="card-partner-logo card-partner-logo--dark" aria-hidden="true" width="113" height="32">
  </span>
</div>

## Overview

Enterprise network teams manage thousands of devices across dozens of vendors. Configuration drift introduces security and compliance risk. OS upgrade campaigns stretch into weeks of manual effort. Complex deployments like Network Access Control (NAC) break connectivity when partially applied. Each problem demands vendor-specific knowledge that is hard to script and harder to maintain.

**Red Hat Ansible Automation Platform (AAP)** is the automation control plane -- workflow sequencing, approvals, audit trails, and orchestration across the full IT stack. **Gluware** is an intelligent network automation platform with deep, intent-based capabilities for configuration management, OS lifecycle management, and multi-vendor provisioning. The **Gluware Ansible Certified Collection** bridges these two platforms with 14 modules and 2 plugins, letting Ansible playbooks call Gluware operations as native tasks.

This guide demonstrates how to integrate the collection for three high-value network operations use cases:

- **Use Case A: Configuration compliance with remediation** -- continuously audit device configs against policy and automatically remediate drift, then verify closure
- **Use Case B: OS upgrades and validation** -- orchestrate multi-vendor OS upgrades end to end, coordinating network and server dependencies with guaranteed service recovery
- **Use Case C: Complex network configuration deployments (NAC)** -- safely deploy complex configs with backup, dry-run preflight, approval gate, intent-based provisioning, and post-change verification

## Background

**Ansible Automation Platform** provides a unified framework for automating IT tasks across infrastructure, applications, and networks. Its agentless architecture, rich module ecosystem, and Event-Driven Ansible (EDA) capabilities make it the default choice for enterprise automation orchestration. AAP excels at coordinating multi-system workflows, enforcing execution policies, and providing a governed, auditable automation pipeline.

<img src="https://cdn.jsdelivr.net/gh/twitter/twemoji@14.0.2/assets/72x72/1f4d6.png" width="20" style="vertical-align:text-bottom;"> <a target="_blank" href="https://www.redhat.com/en/technologies/management/ansible">Ansible Automation Platform -- redhat.com</a>

**Gluware** is an intelligent network automation platform purpose-built for multi-vendor enterprise networks -- both brownfield and greenfield. Key capabilities include:

- **Device Interaction and Automation Layer (DIAL)** -- a multi-vendor semantic translation layer that understands, interprets, and normalizes network-wide intent, device configurations, and operational state across 56+ OS types and 22+ vendors. DIAL provides bi-directional validation to ensure accuracy of intent data modeling, network discovery, and configuration changes.
- **Device Manager** -- multi-vendor network device inventory and source of truth with full device discovery, grouping, and attribute management.
- **Config Drift and Audit** -- automated configuration capture (snapshot), drift detection, and compliance auditing against intent-defined policies.
- **OS Manager (OSM)** -- inventory, planning, and execution of multi-vendor OS upgrades using tested, vendor-validated upgrade workflows.
- **Config Model Editor** -- intent-based network configuration management using structured data models deployed at scale across device groups.
- **Network RPA** -- customizable, drag-and-drop workflow automation to orchestrate Gluware applications and third-party integrations for complex multi-step network operations.
- **GluAPI** -- a comprehensive REST API that enables programmatic integration with external systems, including Ansible.

<img src="https://cdn.jsdelivr.net/gh/twitter/twemoji@14.0.2/assets/72x72/1f4d6.png" width="20" style="vertical-align:text-bottom;"> <a target="_blank" href="https://gluware.com/ansible/">Gluware Ansible Certified Collection -- gluware.com</a>

The **Gluware Ansible Certified Collection** (`gluware_inc.control`) bridges these two platforms. With 14 modules and 2 plugins, it allows Ansible playbooks to directly invoke Gluware operations -- device inventory sync, configuration snapshots, audit execution, OS upgrade workflows, config model deployments, and RPA workflow triggers -- as native Ansible tasks.

The collection is available from <a target="_blank" href="https://console.redhat.com/ansible/automation-hub/repo/published/gluware_inc/control/">Red Hat Automation Hub</a>, <a target="_blank" href="https://galaxy.ansible.com/ui/repo/published/gluware_inc/control/">Ansible Galaxy</a>, and the <a target="_blank" href="https://github.com/gluware/gluware_ansible_collection">Gluware GitHub</a> repository.

## Solution

Ansible Automation Platform acts as the **orchestration layer** while Gluware handles **network-specific intelligence and execution**. This division of labor is intentional:

| Layer | Platform | Responsibilities |
|-------|----------|------------------|
| **Orchestration and control plane** | Red Hat AAP | Workflow sequencing, server operations, non-network tasks, approvals, audit trail |
| **Network intelligence and execution** | Gluware | Device source of truth, config capture, drift audit, OS upgrade, config deployment, RPA workflows, validation powered by DIAL |
| **Integration bridge** | Gluware Ansible Collection | 14 modules + 2 plugins connecting AAP to Gluware's REST API |

### Components

- <img src="https://cdn.jsdelivr.net/gh/twitter/twemoji@14.0.2/assets/72x72/1f50d.png" width="20" style="vertical-align:text-bottom;"> **Red Hat Ansible Automation Platform 2.5+** -- automation control plane, job templates, workflow orchestration <a target="_blank" href="https://www.redhat.com/en/technologies/management/ansible">[Link]</a>
- <img src="https://cdn.jsdelivr.net/gh/twitter/twemoji@14.0.2/assets/72x72/1f310.png" width="20" style="vertical-align:text-bottom;"> **Gluware Control** -- intelligent network automation platform: Device Manager, Config Drift and Audit, OS Manager, Config Modeling, Network RPA <a target="_blank" href="https://gluware.com/">[Link]</a>
- <img src="https://cdn.jsdelivr.net/gh/twitter/twemoji@14.0.2/assets/72x72/1f517.png" width="20" style="vertical-align:text-bottom;"> **Gluware Ansible Certified Collection** -- certified modules and plugins for AAP / Galaxy / Automation Hub <a target="_blank" href="https://console.redhat.com/ansible/automation-hub/repo/published/gluware_inc/control/">[Link]</a>
- <img src="https://cdn.jsdelivr.net/gh/twitter/twemoji@14.0.2/assets/72x72/1f4e1.png" width="20" style="vertical-align:text-bottom;"> **Multi-vendor network devices** -- Cisco IOS/IOS-XE/NX-OS, Arista EOS, Juniper JunOS, Aruba, and other Gluware-supported platforms
- <img src="https://cdn.jsdelivr.net/gh/twitter/twemoji@14.0.2/assets/72x72/1f427.png" width="20" style="vertical-align:text-bottom;"> **Linux servers** (Use Cases B and C) -- servers with services dependent on network device availability

### Who Benefits

| Persona | Challenge | What They Gain |
|---------|-----------|---------------|
| <img src="https://cdn.jsdelivr.net/gh/twitter/twemoji@14.0.2/assets/72x72/1f6e0.png" width="20" style="vertical-align:text-bottom;"> **Network Automation Engineer** | Writing custom scripts to connect Ansible with network-specific operations like config auditing and OS upgrades | A certified, supported integration with ready-to-use modules that call Gluware's full platform from Ansible playbooks |
| <img src="https://cdn.jsdelivr.net/gh/twitter/twemoji@14.0.2/assets/72x72/1f310.png" width="20" style="vertical-align:text-bottom;"> **Network Operations Engineer** | Manually auditing configurations, chasing drift, and running multi-vendor OS upgrades one device at a time | Fully automated compliance-audit-remediate cycles and OS upgrade workflows with pre/post validation |
| <img src="https://cdn.jsdelivr.net/gh/twitter/twemoji@14.0.2/assets/72x72/1f5fa.png" width="20" style="vertical-align:text-bottom;"> **Automation Architect** | Designing a unified automation pipeline that spans servers and network infrastructure without bespoke glue code | A reference architecture that positions AAP as the control plane and Gluware as the network intelligence layer |
| <img src="https://cdn.jsdelivr.net/gh/twitter/twemoji@14.0.2/assets/72x72/1f4ca.png" width="20" style="vertical-align:text-bottom;"> **IT Manager / Director** | Compliance risk from configuration drift, long change windows for OS upgrades, and inability to enforce policy at scale | Continuous compliance enforcement, accelerated and validated OS upgrades, and full audit trail from AAP workflows |

Recommended demos and resources:

- <img src="https://cdn.jsdelivr.net/gh/twitter/twemoji@14.0.2/assets/72x72/1f3a5.png" width="20" style="vertical-align:text-bottom;"> <a target="_blank" href="https://gluware.com/ansible/">Gluware + Ansible Demo -- gluware.com/ansible</a>
- <img src="https://cdn.jsdelivr.net/gh/twitter/twemoji@14.0.2/assets/72x72/1f4cb.png" width="20" style="vertical-align:text-bottom;"> <a target="_blank" href="https://console.redhat.com/ansible/automation-hub/repo/published/gluware_inc/control/">Gluware Certified Collection on Automation Hub</a>

## Prerequisites

### Ansible Automation Platform

- **Ansible Automation Platform 2.5+** -- required for enterprise workflow support, dynamic inventory integration, and certified collection access via Automation Hub
- The Gluware Collection should be installed from <a target="_blank" href="https://console.redhat.com/ansible/automation-hub/repo/published/gluware_inc/control/">Red Hat Automation Hub</a> (certified) or <a target="_blank" href="https://galaxy.ansible.com/ui/repo/published/gluware_inc/control/">Ansible Galaxy</a> for development use
- An AAP inventory configured to use the Gluware dynamic inventory plugin, or a static inventory synced from Gluware
- Credentials configured in AAP for Gluware API access using a **custom credential type**. Credentials are never written into playbooks, inventory files, or job template extra vars (see [Credentials and TLS configuration](#credentials-and-tls-configuration))
- An execution environment (EE) that includes the Gluware collection and the vendor collections listed below (see [Installation and tested versions](#installation-and-tested-versions))

### Featured Ansible Content Collections

| Collection | Type | Purpose |
|-----------|------|---------|
| <a target="_blank" href="https://console.redhat.com/ansible/automation-hub/repo/published/gluware_inc/control/">gluware_inc.control</a> | Certified | Core collection -- 14 modules for Device Manager, Config Drift and Audit, OS Manager, Config Modeling, and Network RPA; 2 plugins for dynamic inventory and API utilities |
| <a target="_blank" href="https://console.redhat.com/ansible/automation-hub/repo/published/cisco/ios/">cisco.ios</a> | Certified | Cisco IOS/IOS-XE device management -- used for atomic config push in Use Case A |
| <a target="_blank" href="https://console.redhat.com/ansible/automation-hub/repo/published/arista/eos/">arista.eos</a> | Certified | Arista EOS device management -- alternative for Use Case A in Arista environments |
| <a target="_blank" href="https://console.redhat.com/ansible/automation-hub/repo/published/junipernetworks/junos/">junipernetworks.junos</a> | Certified | Juniper JunOS device management -- used in Use Case B OS upgrade validation |
| <a target="_blank" href="https://console.redhat.com/ansible/automation-hub/repo/published/cisco/nxos/">cisco.nxos</a> | Certified | Cisco NX-OS device management -- used in Use Case B OS upgrade validation |
| <a target="_blank" href="https://console.redhat.com/ansible/automation-hub/repo/published/ansible/netcommon/">ansible.netcommon</a> | Certified | `network_cli` connection plugin required by the cisco.*, arista.eos, and junipernetworks.junos modules |
| <a target="_blank" href="https://console.redhat.com/ansible/automation-hub/repo/published/ansible/controller/">ansible.controller</a> | Certified | AAP configuration as code -- job templates, workflows, credentials |
| ansible.builtin | Built-in | Core modules -- ping, service, command, assert, fail, debug, set_stats for server operations and workflow control |

### Gluware platform

The following Gluware components are required. Each maps to specific modules in the Ansible collection:

| Gluware Component | Required For | Key Ansible Modules |
|-------------------|-------------|-------------------|
| **Device Manager** | All use cases | `gluware_inc.control.inventory`, `gluware_inc.control.device_manager` |
| **Config Drift and Audit** | Use Case A | `gluware_inc.control.snapshot`, `gluware_inc.control.audit` |
| **OS Manager (OSM)** | Use Case B | `gluware_inc.control.osm` |
| **Network RPA** | Use Case B | `gluware_inc.control.rpa_workflow` |
| **Config Model Editor** | Use Case C | `gluware_inc.control.config_model` |
| **GluAPI** | All use cases | `gluware_inc.control.api` |

**Minimum Gluware version:** Gluware Control 6.1 or later (verify with your Gluware account team for the current certified version matrix).

### Network connectivity

- AAP execution nodes must have HTTPS access to the Gluware Control REST API endpoint
- Gluware must have SSH/NETCONF access to managed network devices
- For Use Cases B and C, Ansible execution nodes need SSH access to Linux servers
- For Use Case A remediation and Use Case B version checks, Ansible execution nodes need SSH access to the network devices (`network_cli`)

### Installation and tested versions

The examples in this guide were validated against the versions below. Pin collection versions in `requirements.yml` so that execution environments are reproducible.

| Component | Version |
|-----------|---------|
| Red Hat Ansible Automation Platform | 2.5 |
| ansible-core | 2.16 (ships with AAP 2.5) |
| Gluware Control | 6.1+ |
| gluware_inc.control | 2.0.4+ |
| cisco.ios / cisco.nxos / arista.eos / junipernetworks.junos | Versions included in the AAP 2.5 supported EE, or later |
| ansible.netcommon | Version included in the AAP 2.5 supported EE, or later |
| ansible.controller | Version matching your AAP 2.5 controller |

**1. Define collection requirements:**

```yaml
# collections/requirements.yml
collections:
  - name: gluware_inc.control
    version: "2.0.4"            # pin to the certified version on Automation Hub
  - name: ansible.netcommon
  - name: cisco.ios
  - name: cisco.nxos
  - name: arista.eos
  - name: junipernetworks.junos
  - name: ansible.controller
```

**2. Point ansible-galaxy at Automation Hub (for certified builds):**

```ini
# ansible.cfg
[galaxy]
server_list = automation_hub, galaxy

[galaxy_server.automation_hub]
url = https://console.redhat.com/api/automation-hub/content/published/
auth_url = https://sso.redhat.com/auth/realms/redhat-external/protocol/openid-connect/token
# Token supplied at build time through the
# ANSIBLE_GALAXY_SERVER_AUTOMATION_HUB_TOKEN environment variable -- never commit it.

[galaxy_server.galaxy]
url = https://galaxy.ansible.com/
```

For local development outside an EE:

```bash
ansible-galaxy collection install -r collections/requirements.yml
```

**3. Build an execution environment with ansible-builder:**

```yaml
# execution-environment.yml
version: 3
images:
  base_image:
    name: registry.redhat.io/ansible-automation-platform-25/ee-minimal-rhel9:latest
dependencies:
  galaxy: collections/requirements.yml
  python:
    - requests          # confirm against the gluware_inc.control requirements.txt
```

```bash
ansible-builder build -t <registry>/network/gluware-ee:1.0 -f execution-environment.yml
podman push <registry>/network/gluware-ee:1.0
```

Register the image in AAP under **Infrastructure → Execution Environments** and select it on every job template in this guide.

### Credentials and TLS configuration

Gluware credentials are stored in AAP and injected at runtime. They never appear in playbooks, inventory source files, or job template extra vars. TLS certificate verification stays enabled in every example.

**1. Create a custom credential type** (Administration → Credential Types):

Input configuration:

```yaml
fields:
  - id: gluware_host
    type: string
    label: Gluware Control URL
    help_text: "e.g. https://yourinstance.gluware.com"
  - id: gluware_username
    type: string
    label: Username
  - id: gluware_password
    type: string
    label: Password
    secret: true
  - id: gluware_ca_bundle
    type: string
    label: CA certificate bundle (PEM)
    multiline: true
    help_text: "Only needed if Gluware Control uses a certificate from a private/internal CA"
required:
  - gluware_host
  - gluware_username
  - gluware_password
```

Injector configuration:

```yaml
env:
  GLUWARE_HOST: "{{ gluware_host }}"
  GLUWARE_USER: "{{ gluware_username }}"
  GLUWARE_PASSWORD: "{{ gluware_password }}"
  GLUWARE_CA_BUNDLE: "{{ tower.filename.ca_bundle }}"
file:
  template.ca_bundle: "{{ gluware_ca_bundle }}"
```

Values are injected as environment variables rather than extra vars, so they are masked in job output and are not shown in the job's variable view.

**2. Create a credential** of this type (for example, `Gluware Control - Prod`). Attach it to the Gluware inventory source and to every job template that calls Gluware modules. Grant **Use** permission to the teams that run those templates; they don't need Admin.

**3. Set connection defaults once per play.** Every Gluware task in this guide inherits connection and TLS settings from a `module_defaults` block, so individual tasks carry no credential parameters:

```yaml
module_defaults:
  gluware_inc.control.snapshot: &gluware_conn
    gluware_host: "{{ lookup('ansible.builtin.env', 'GLUWARE_HOST') }}"
    gluware_username: "{{ lookup('ansible.builtin.env', 'GLUWARE_USER') }}"
    gluware_password: "{{ lookup('ansible.builtin.env', 'GLUWARE_PASSWORD') }}"
    validate_certs: true
    # ca_path: "{{ lookup('ansible.builtin.env', 'GLUWARE_CA_BUNDLE') }}"   # private CA only
  gluware_inc.control.audit: *gluware_conn
  gluware_inc.control.rpa_workflow: *gluware_conn
  gluware_inc.control.config_model: *gluware_conn
```

> **TLS guidance.**
>
> Leave `validate_certs: true` in every environment, including labs. If Gluware Control uses a certificate from an internal CA, either add the CA to the execution environment's system trust store (`/etc/pki/ca-trust/source/anchors/` + `update-ca-trust` in the EE build) or supply it through the credential's CA bundle field and uncomment `ca_path`. Do not use `validate_certs: false` or `curl -k` as a workaround for certificate errors.

> **Verify parameter names.**
>
> Confirm the connection and TLS option names (`validate_certs`, `ca_path`) and any native environment-variable support with `ansible-doc gluware_inc.control.snapshot`. If the modules read `GLUWARE_*` environment variables natively, the `module_defaults` block can be reduced to `validate_certs` only.

For CLI users outside AAP, keep credentials in an Ansible Vault-encrypted vars file or export them in the shell session. Never put them in playbooks or inventory files:

```bash
export GLUWARE_HOST=https://yourinstance.gluware.com
export GLUWARE_USER=svc-ansible
read -rsp "Gluware password: " GLUWARE_PASSWORD && export GLUWARE_PASSWORD
```

### Module return structures

The playbooks in this guide branch on the values the Gluware modules return. The structures below show the fields the examples use.

> **Confirm before production use.**
>
> The field names below are illustrative of the collection's return data. Confirm them against the RETURN section of `ansible-doc gluware_inc.control.<module>` for your installed collection version, and adjust the playbook conditions if they differ.

**`gluware_inc.control.snapshot`**

```json
{
  "changed": true,
  "status": "completed",
  "snapshot_id": "snp-20261209-0412",
  "snapshot_label": "pre-nac-deployment-2026-12-09",
  "device_group": "Campus-Switches",
  "summary": { "total": 48, "succeeded": 48, "failed": 0 },
  "failed_devices": []
}
```

**`gluware_inc.control.audit`**

```json
{
  "changed": false,
  "status": "completed",
  "audit_id": "aud-20261209-0007",
  "audit_policy": "Corp-Baseline-v3",
  "summary": { "total": 48, "compliant": 45, "non_compliant": 3 },
  "results": [
    {
      "hostname": "campus-sw-014",
      "os_type": "ios",
      "compliant": false,
      "violations": [
        { "rule": "NTP servers", "detail": "Missing ntp server 10.10.1.5" }
      ],
      "remediation_config": [ "ntp server 10.10.1.5" ]
    }
  ]
}
```

`results[].hostname` must match the Ansible `inventory_hostname` produced by the Gluware inventory plugin. Use Case A targets remediation by this name. `remediation_config` is only filled in when the audit policy defines corrective configuration.

**`gluware_inc.control.rpa_workflow`**

```json
{
  "changed": true,
  "status": "succeeded",
  "execution_id": "rpa-88213",
  "workflow_name": "NXOS-Upgrade-Standard",
  "device_results": [
    { "hostname": "dc-core-01", "status": "succeeded" }
  ],
  "error_message": null
}
```

**`gluware_inc.control.config_model`**

```json
{
  "changed": false,
  "status": "completed",
  "dry_run": true,
  "changed_devices": [ "acc-sw-101", "acc-sw-102" ],
  "failed_devices": [],
  "generated_config": {
    "acc-sw-101": [ "aaa new-model", "radius server RAD-PRI", "..." ]
  }
}
```

## Gluware Network Automation Workflow

The integration follows a consistent pattern across all three use cases: **AAP orchestrates the workflow end to end**, calling Gluware modules for network-specific operations (inventory, snapshots, audits, upgrades, config deployments) and using vendor collections or built-in modules for everything else (remediation push, server services, connectivity checks).

### Use Case A -- Configuration compliance with remediation

Continuously monitor and audit device configurations against policy and automatically remediate drift in a closed-loop **audit-detect-remediate-verify** cycle.

```mermaid
graph LR
  A([Populate inventory]) --> B[Trigger snapshot]
  B --> C[Trigger audit]
  C --> D{Non-compliant?}
  D -->|Yes| E[Push remediation]
  E --> F[Rerun snapshot]
  F --> G[Rerun audit]
  G --> H([All compliant])
  D -->|No| H
```

### Use Case B -- OS upgrades and validation

Orchestrate multi-vendor OS upgrades end to end, coordinating server service dependencies with Gluware's proven N-RPA upgrade workflows. On failure, an optional Gluware rollback runs and dependent services always restart.

```mermaid
graph LR
  A([Populate inventory]) --> B[Validate current OS]
  B --> C[Stop dependent services]
  C --> D[Trigger Gluware N-RPA upgrade]
  D --> E[Verify new OS version]
  E --> F[Start dependent services]
  F --> G([Upgrade complete])
  D -.->|on failure| R[Optional Gluware rollback]
  R --> F
  E -.->|on failure| R
```

### Use Case C -- Complex configuration deployments (NAC)

Safely deploy complex configurations like Network Access Control with pre-change backup, Config Model dry-run preflight, AAP approval gate, intent-based provisioning, and post-change connectivity verification.

```mermaid
graph LR
  A([Populate inventory]) --> B[Verify host connectivity]
  B --> C[Backup config via Gluware]
  C --> D[Config Model dry run]
  D --> E{Approval gate}
  E -->|approved| F[Config Model commit]
  F --> G[Verify connectivity restored]
  G --> H([NAC deployed])
  E -->|denied| X([No change])
```

### Architecture overview

All three use cases share the same layered architecture:

```mermaid
graph TD
  AAP["Ansible Automation Platform"]
  GC["Gluware Control"]
  ND["Network Devices"]
  LS["Linux Servers"]

  AAP -->|"gluware_inc.control modules"| GC
  AAP -->|"ansible.builtin, vendor collections"| ND
  AAP -->|"ansible.builtin.service, ping"| LS
  GC -->|"SSH / NETCONF via DIAL"| ND
```

## Solution Walkthrough

### Use Case A -- Configuration compliance with remediation

Configuration drift is one of the most persistent challenges in enterprise network operations. Engineers make manual changes during incidents, vendors push updates, and migrations leave inconsistencies. Over time, running configurations diverge from policy -- creating security risk, compliance exposure, and operational unpredictability.

This use case demonstrates a fully automated **audit-detect-remediate-verify** cycle. Ansible orchestrates the end-to-end workflow. Gluware handles the network-specific intelligence -- storing configuration state, applying compliance rules, and providing structured audit results that Ansible can act on.

| Platform | Contribution |
|----------|--------------|
| Ansible | Orchestration, atomic configuration push, integration with ITSM/notifications |
| Gluware | Device source of truth, configuration capture (snapshot), compliance audit engine |

#### A1. Populate inventory from Gluware

The Gluware dynamic inventory plugin (`gluware_inc.control.inventory`) queries Gluware's Device Manager via GluAPI and returns all managed devices, their attributes, device groups, and metadata as an Ansible inventory. This makes Gluware the **source of truth** for network device inventory. New devices onboarded into Gluware are automatically available to Ansible without manual inventory file updates.

```yaml
# inventory.gluware.yml
# Connection details and credentials come from the Gluware credential attached to
# this inventory source in AAP (GLUWARE_HOST / GLUWARE_USER / GLUWARE_PASSWORD).
plugin: gluware_inc.control.inventory
validate_certs: true
device_groups:
  - "Campus-Switches"
  - "Data-Center-Core"
```

In AAP, create the inventory source with **Source: Sourced from a Project** and point it at this file. Attach the Gluware Control credential and select the Gluware execution environment.

The plugin populates Ansible host variables from Gluware device attributes, including device type, OS, site, and any custom attributes defined in Device Manager. These variables can be used as conditions in later playbook tasks (for example, selecting the correct network module per vendor).

Network modules used for remediation (A4) and version checks (Use Case B) also need `ansible_connection` and `ansible_network_os` on each host. If the inventory plugin doesn't set these from Gluware's OS attribute, map them in group vars or with the plugin's `keyed_groups` / `compose` options:

```yaml
# group_vars/all/network.yml
ansible_connection: ansible.netcommon.network_cli
ansible_network_os: >-
  {{ {'ios': 'cisco.ios.ios', 'nxos': 'cisco.nxos.nxos',
      'eos': 'arista.eos.eos', 'junos': 'junipernetworks.junos.junos'}[gluware_os_type] }}
```

Device SSH credentials come from a separate AAP Network or Machine credential attached to the job template.

> **Note:** `gluware_os_type` placeholder.
>
> `gluware_os_type` is a placeholder for the host variable your inventory plugin version exposes. Check with `ansible-inventory -i inventory.gluware.yml --host <device>`.

#### A2. Trigger Gluware configuration snapshot

Before an audit can be run, Gluware needs the current running configuration from each device. Ansible invokes the Gluware snapshot module to initiate a configuration capture across the target device group.

**Key module:** `gluware_inc.control.snapshot`

```yaml
- name: Trigger Gluware configuration snapshot
  gluware_inc.control.snapshot:
    # connection settings inherited from module_defaults
    device_group: "{{ target_device_group }}"
    wait_for_completion: true
    timeout: 300
  register: snapshot_result

- name: Verify snapshot completed successfully
  ansible.builtin.assert:
    that:
      - snapshot_result.status == "completed"
      - snapshot_result.failed_devices | length == 0
    fail_msg: >-
      Snapshot failed for group {{ target_device_group }}.
      Failed devices: {{ snapshot_result.failed_devices | join(', ') }}
```

Gluware connects to each device, retrieves the running configuration, stores it in its configuration database, and computes drift against the previously stored baseline. The `wait_for_completion: true` parameter ensures Ansible pauses until all devices have completed the snapshot before proceeding to the audit step.

#### A3. Trigger configuration audit

With current configurations captured, Ansible triggers the Gluware audit module to run compliance checks against the predefined audit policies configured in Gluware's Config Drift and Audit application.

**Key module:** `gluware_inc.control.audit`

```yaml
- name: Trigger Gluware configuration audit
  gluware_inc.control.audit:
    audit_policy: "{{ audit_policy_name }}"
    device_group: "{{ target_device_group }}"
    wait_for_completion: true
    timeout: 600
  register: audit_result

- name: Verify audit completed
  ansible.builtin.assert:
    that:
      - audit_result.status == "completed"
    fail_msg: "Audit '{{ audit_policy_name }}' did not complete (status: {{ audit_result.status }})."

- name: Extract non-compliant devices
  ansible.builtin.set_fact:
    non_compliant_devices: >-
      {{ audit_result.results | selectattr('compliant', 'equalto', false) | list }}

- name: Report audit summary
  ansible.builtin.debug:
    msg: >-
      Audit complete. Compliant: {{ audit_result.summary.compliant }},
      Non-compliant: {{ audit_result.summary.non_compliant }}

- name: Add non-compliant devices to an in-memory remediation group
  ansible.builtin.add_host:
    name: "{{ item.hostname }}"
    groups: gluware_non_compliant
    remediation_config: "{{ item.remediation_config | default([]) }}"
  loop: "{{ non_compliant_devices }}"
  loop_control:
    label: "{{ item.hostname }}"
```

Gluware evaluates each device's captured configuration against the defined compliance rules (for example, required NTP servers, required AAA configuration, banned protocol versions). The audit result contains a per-device compliance status and the specific violations (see [Module return structures](#module-return-structures)).

The final task places each non-compliant device into an in-memory group, `gluware_non_compliant`, and attaches its remediation lines as a host variable. Because the device already exists in the Gluware-sourced inventory, `add_host` keeps its existing connection variables. The remediation play in A4 can then connect to exactly those devices.

#### A4. Push remediation to non-compliant devices

For non-compliant devices identified in the audit, Ansible uses the appropriate vendor collection (`cisco.ios`, `arista.eos`, `cisco.nxos`) to push targeted remediation configuration. The specific configuration to push is derived from the audit violations returned by Gluware.

**Key modules:** `cisco.ios.ios_config`, `arista.eos.eos_config`, `cisco.nxos.nxos_config` (vendor-dependent)

Remediation runs as a separate play against the `gluware_non_compliant` group, so each vendor module connects to the device it is changing:

```yaml
- name: "A4 | Push remediation to non-compliant devices"
  hosts: gluware_non_compliant
  gather_facts: false
  ignore_unreachable: true         # an unreachable device must not stop A5/A6 from running
  vars:
    remediation_dry_run: false     # set true at the "Walk" stage to preview changes only
  tasks:
    - name: Skip devices with no remediation content
      ansible.builtin.meta: end_host
      when: remediation_config | length == 0

    - name: Apply vendor-specific remediation
      block:
        - name: Remediate Cisco IOS / IOS-XE
          cisco.ios.ios_config:
            lines: "{{ remediation_config }}"
            save_when: changed
          check_mode: "{{ remediation_dry_run }}"
          diff: true
          when: ansible_network_os == "cisco.ios.ios"

        - name: Remediate Cisco NX-OS
          cisco.nxos.nxos_config:
            lines: "{{ remediation_config }}"
            save_when: changed
          check_mode: "{{ remediation_dry_run }}"
          diff: true
          when: ansible_network_os == "cisco.nxos.nxos"

        - name: Remediate Arista EOS
          arista.eos.eos_config:
            lines: "{{ remediation_config }}"
            save_when: changed
          check_mode: "{{ remediation_dry_run }}"
          diff: true
          when: ansible_network_os == "arista.eos.eos"
      rescue:
        - name: Record remediation failure (reported in A6; does not stop the workflow)
          ansible.builtin.set_fact:
            remediation_error: "{{ ansible_failed_result.msg | default('unknown error') }}"
```

A failed or unreachable device never stops the workflow. Config push errors are caught by `rescue` and recorded as `remediation_error` on that host. Unreachable devices are tolerated by `ignore_unreachable`. Without these, a run where remediation failed on every non-compliant device would end before A5/A6 and never produce a verification result. The post-remediation audit in A6 is the authoritative outcome: it reports every device still out of compliance and lists the push errors. Devices for which the audit returned no `remediation_config` are skipped and remain non-compliant until handled manually.

> **Tip:** Remediation content source.
>
> The specific remediation configuration lines are typically derived from the Gluware audit result payload, which identifies the non-compliant configuration elements and (when configured in Gluware's audit policies) can provide the corrective configuration. Consult your Gluware audit policy design for how remediation content is structured.

#### A5. Rerun Gluware configuration capture

After remediation is applied, Ansible triggers another Gluware snapshot to capture the updated running configurations. This is essential -- the audit in step A6 must compare against the post-remediation state, not the pre-remediation snapshot.

```yaml
- name: Trigger post-remediation Gluware snapshot
  gluware_inc.control.snapshot:
    device_group: "{{ target_device_group }}"
    wait_for_completion: true
    timeout: 300
  register: post_remediation_snapshot

- name: Verify post-remediation snapshot completed
  ansible.builtin.assert:
    that:
      - post_remediation_snapshot.status == "completed"
      - post_remediation_snapshot.failed_devices | length == 0
    fail_msg: >-
      Post-remediation snapshot incomplete. Failed devices:
      {{ post_remediation_snapshot.failed_devices | join(', ') }}.
      The A6 audit would evaluate stale configuration, so the workflow stops here.
```

#### A6. Rerun Gluware configuration audit

The final step re-runs the same audit policy to verify that all previously non-compliant devices are now compliant. The result provides a closed-loop confirmation and can be used to trigger notifications, update ITSM tickets, or feed compliance dashboards.

```yaml
- name: Trigger post-remediation audit
  gluware_inc.control.audit:
    audit_policy: "{{ audit_policy_name }}"
    device_group: "{{ target_device_group }}"
    wait_for_completion: true
    timeout: 600
  register: post_remediation_audit

- name: Verify post-remediation audit completed
  ansible.builtin.assert:
    that:
      - post_remediation_audit.status == "completed"
    fail_msg: "Post-remediation audit did not complete (status: {{ post_remediation_audit.status }})."

- name: Compare pre- and post-remediation results
  ansible.builtin.set_fact:
    still_non_compliant: >-
      {{ post_remediation_audit.results
         | selectattr('compliant', 'equalto', false)
         | map(attribute='hostname') | list }}
    remediated_devices: >-
      {{ non_compliant_devices | map(attribute='hostname') | list
         | difference(post_remediation_audit.results
                      | selectattr('compliant', 'equalto', false)
                      | map(attribute='hostname') | list) }}

- name: Publish results for downstream workflow nodes (ITSM, notifications)
  ansible.builtin.set_stats:
    data:
      compliance_audit_policy: "{{ audit_policy_name }}"
      compliance_remediated: "{{ remediated_devices }}"
      compliance_still_non_compliant: "{{ still_non_compliant }}"
      compliance_post_audit_id: "{{ post_remediation_audit.audit_id }}"

- name: Report remediation outcome
  ansible.builtin.debug:
    msg:
      - "Remediated and now compliant: {{ remediated_devices | join(', ') | default('none', true) }}"
      - "Still non-compliant: {{ still_non_compliant | join(', ') | default('none', true) }}"

- name: Report devices where the remediation push failed
  ansible.builtin.debug:
    msg: >-
      {% for h in groups['gluware_non_compliant'] | default([])
         if hostvars[h].remediation_error is defined %}{{ h }}: {{ hostvars[h].remediation_error }}; {% endfor %}
  when: groups['gluware_non_compliant'] | default([])
        | map('extract', hostvars) | selectattr('remediation_error', 'defined') | list | length > 0

- name: Assert all devices are now compliant
  ansible.builtin.assert:
    that:
      - still_non_compliant | length == 0
    fail_msg: >-
      Post-remediation audit still shows {{ still_non_compliant | length }} non-compliant
      device(s): {{ still_non_compliant | join(', ') }}. Manual review required
      (Gluware audit ID {{ post_remediation_audit.audit_id }}).
    success_msg: "All devices are compliant. Remediation cycle complete."
```

`set_stats` publishes the outcome as artifacts. When this playbook runs as a node in an AAP workflow, a downstream job template can use those artifacts to update a ServiceNow or Jira ticket or to send a notification. The nodes run on success or failure as needed.

#### Use Case A: Complete playbook

The full workflow below runs end to end as written once the prerequisites are in place. Run it from a job template that uses the Gluware inventory, the Gluware execution environment, the Gluware Control credential, and a Network credential for device SSH access.

```yaml
# playbooks/compliance_remediation.yml
- name: "A2-A3 | Snapshot and audit in Gluware"
  hosts: localhost
  connection: local
  gather_facts: false
  vars:
    target_device_group: "Campus-Switches"
    audit_policy_name: "Corp-Baseline-v3"
  module_defaults:
    gluware_inc.control.snapshot: &gluware_conn
      gluware_host: "{{ lookup('ansible.builtin.env', 'GLUWARE_HOST') }}"
      gluware_username: "{{ lookup('ansible.builtin.env', 'GLUWARE_USER') }}"
      gluware_password: "{{ lookup('ansible.builtin.env', 'GLUWARE_PASSWORD') }}"
      validate_certs: true
    gluware_inc.control.audit: *gluware_conn
  tasks:
    - name: Trigger Gluware configuration snapshot
      gluware_inc.control.snapshot:
        device_group: "{{ target_device_group }}"
        wait_for_completion: true
        timeout: 300
      register: snapshot_result

    - name: Verify snapshot completed successfully
      ansible.builtin.assert:
        that:
          - snapshot_result.status == "completed"
          - snapshot_result.failed_devices | length == 0
        fail_msg: "Snapshot failed: {{ snapshot_result.failed_devices | join(', ') }}"

    - name: Trigger Gluware configuration audit
      gluware_inc.control.audit:
        audit_policy: "{{ audit_policy_name }}"
        device_group: "{{ target_device_group }}"
        wait_for_completion: true
        timeout: 600
      register: audit_result

    - name: Verify audit completed
      ansible.builtin.assert:
        that:
          - audit_result.status == "completed"

    - name: Extract non-compliant devices
      ansible.builtin.set_fact:
        non_compliant_devices: >-
          {{ audit_result.results | selectattr('compliant', 'equalto', false) | list }}

    - name: Report audit summary
      ansible.builtin.debug:
        msg: >-
          Compliant: {{ audit_result.summary.compliant }},
          Non-compliant: {{ audit_result.summary.non_compliant }}

    - name: Add non-compliant devices to remediation group
      ansible.builtin.add_host:
        name: "{{ item.hostname }}"
        groups: gluware_non_compliant
        remediation_config: "{{ item.remediation_config | default([]) }}"
      loop: "{{ non_compliant_devices }}"
      loop_control:
        label: "{{ item.hostname }}"

- name: "A4 | Push remediation to non-compliant devices"
  hosts: gluware_non_compliant
  gather_facts: false
  ignore_unreachable: true
  vars:
    remediation_dry_run: false
  tasks:
    - name: Skip devices with no remediation content
      ansible.builtin.meta: end_host
      when: remediation_config | length == 0

    - name: Apply vendor-specific remediation
      block:
        - name: Remediate Cisco IOS / IOS-XE
          cisco.ios.ios_config:
            lines: "{{ remediation_config }}"
            save_when: changed
          check_mode: "{{ remediation_dry_run }}"
          diff: true
          when: ansible_network_os == "cisco.ios.ios"

        - name: Remediate Cisco NX-OS
          cisco.nxos.nxos_config:
            lines: "{{ remediation_config }}"
            save_when: changed
          check_mode: "{{ remediation_dry_run }}"
          diff: true
          when: ansible_network_os == "cisco.nxos.nxos"

        - name: Remediate Arista EOS
          arista.eos.eos_config:
            lines: "{{ remediation_config }}"
            save_when: changed
          check_mode: "{{ remediation_dry_run }}"
          diff: true
          when: ansible_network_os == "arista.eos.eos"
      rescue:
        - name: Record remediation failure (reported in A6; does not stop the workflow)
          ansible.builtin.set_fact:
            remediation_error: "{{ ansible_failed_result.msg | default('unknown error') }}"

- name: "A5-A6 | Re-snapshot and verify compliance"
  hosts: localhost
  connection: local
  gather_facts: false
  vars:
    target_device_group: "Campus-Switches"
    audit_policy_name: "Corp-Baseline-v3"
  module_defaults:
    gluware_inc.control.snapshot: &gluware_conn2
      gluware_host: "{{ lookup('ansible.builtin.env', 'GLUWARE_HOST') }}"
      gluware_username: "{{ lookup('ansible.builtin.env', 'GLUWARE_USER') }}"
      gluware_password: "{{ lookup('ansible.builtin.env', 'GLUWARE_PASSWORD') }}"
      validate_certs: true
    gluware_inc.control.audit: *gluware_conn2
  tasks:
    - name: Trigger post-remediation Gluware snapshot
      gluware_inc.control.snapshot:
        device_group: "{{ target_device_group }}"
        wait_for_completion: true
        timeout: 300
      register: post_remediation_snapshot

    - name: Verify post-remediation snapshot completed
      ansible.builtin.assert:
        that:
          - post_remediation_snapshot.status == "completed"
          - post_remediation_snapshot.failed_devices | length == 0

    - name: Trigger post-remediation audit
      gluware_inc.control.audit:
        audit_policy: "{{ audit_policy_name }}"
        device_group: "{{ target_device_group }}"
        wait_for_completion: true
        timeout: 600
      register: post_remediation_audit

    - name: Verify post-remediation audit completed
      ansible.builtin.assert:
        that:
          - post_remediation_audit.status == "completed"

    - name: Compare pre- and post-remediation results
      ansible.builtin.set_fact:
        still_non_compliant: >-
          {{ post_remediation_audit.results
             | selectattr('compliant', 'equalto', false)
             | map(attribute='hostname') | list }}
        remediated_devices: >-
          {{ non_compliant_devices | map(attribute='hostname') | list
             | difference(post_remediation_audit.results
                          | selectattr('compliant', 'equalto', false)
                          | map(attribute='hostname') | list) }}

    - name: Publish results for downstream workflow nodes
      ansible.builtin.set_stats:
        data:
          compliance_audit_policy: "{{ audit_policy_name }}"
          compliance_remediated: "{{ remediated_devices }}"
          compliance_still_non_compliant: "{{ still_non_compliant }}"
          compliance_post_audit_id: "{{ post_remediation_audit.audit_id }}"

    - name: Report devices where the remediation push failed
      ansible.builtin.debug:
        msg: >-
          {% for h in groups['gluware_non_compliant'] | default([])
             if hostvars[h].remediation_error is defined %}{{ h }}: {{ hostvars[h].remediation_error }}; {% endfor %}
      when: groups['gluware_non_compliant'] | default([])
            | map('extract', hostvars) | selectattr('remediation_error', 'defined') | list | length > 0

    - name: Assert all devices are now compliant
      ansible.builtin.assert:
        that:
          - still_non_compliant | length == 0
        fail_msg: >-
          Still non-compliant: {{ still_non_compliant | join(', ') }}.
          Manual review required (audit ID {{ post_remediation_audit.audit_id }}).
        success_msg: "All devices are compliant. Remediation cycle complete."
```

`non_compliant_devices` is set on `localhost` in the first play and persists into the third play, which also runs on `localhost`. For production use, move `target_device_group` and `audit_policy_name` into job template survey variables rather than hard-coding them.

---

### Use Case B -- OS upgrades and validation

OS upgrade campaigns are among the most operationally intensive activities for network teams. A multi-vendor environment with hundreds or thousands of devices requires careful image management, pre-upgrade validation, coordinated service impacts, and post-upgrade verification.

This use case demonstrates how Ansible and Gluware together automate the full OS upgrade lifecycle. Ansible manages the IT orchestration layer: populating inventory, validating current state, coordinating server service impacts, and performing pre/post OS version checks. Gluware's Network RPA (N-RPA) module handles the specialized, multi-step network OS upgrade process -- including image transfer, image validation, upgrade execution, and rollback logic.

| Platform | Contribution |
|----------|--------------|
| Ansible | Orchestration of full workflow, server service management (start/stop), pre/post OS validation |
| Gluware | Multi-vendor OS upgrade process automation via N-RPA (image transfer, validation, upgrade, rollback) |

#### B1. Populate inventory from Gluware

Same dynamic inventory plugin as Use Case A, scoped to the upgrade wave's device group:

```yaml
# Scope inventory to a specific upgrade wave
plugin: gluware_inc.control.inventory
validate_certs: true          # credentials injected by the AAP Gluware credential
device_groups:
  - "DC-Core-Upgrade-Wave-1"
```

The Linux servers that host dependent services come from a separate AAP inventory group (shown here as `dependent_servers`). Services are described as a list of server/service pairs, so every stop, start, and verification step targets the right host:

```yaml
# group_vars/all/upgrade_wave.yml
target_device_group: "DC-Core-Upgrade-Wave-1"
expected_pre_upgrade_version: "9.3(10)"
target_os_version: "10.2(7)"
os_upgrade_workflow_name: "NXOS-Upgrade-Standard"
upgrade_image_repository: "scp://images.example.com/nxos/"
dependent_services:
  - { server: app-srv-01.example.com, name: order-api }
  - { server: app-srv-01.example.com, name: order-worker }
  - { server: app-srv-02.example.com, name: inventory-sync }
```

#### B2. Validate current OS version

Before executing any upgrade, Ansible gathers the current OS version from each target device and validates it against the expected pre-upgrade baseline. This ensures no device has already been upgraded (idempotency check) and that devices are in the expected pre-upgrade state.

**Key modules:** `cisco.nxos.nxos_facts`, `junipernetworks.junos.junos_facts`

This check runs as its own play against the upgrade targets with `any_errors_fatal: true`. If any device fails validation, the whole run stops before any services are touched.

```yaml
- name: Gather OS version facts from NX-OS devices
  cisco.nxos.nxos_facts:
    gather_subset:
      - min          # the minimum subset includes ansible_net_version
  when: ansible_network_os == "cisco.nxos.nxos"

- name: Gather OS version facts from JunOS devices
  junipernetworks.junos.junos_facts:
    gather_subset:
      - min
  when: ansible_network_os == "junipernetworks.junos.junos"

- name: Validate current OS version is expected pre-upgrade version
  ansible.builtin.assert:
    that:
      - ansible_net_version == expected_pre_upgrade_version
    fail_msg: >-
      {{ inventory_hostname }} is running {{ ansible_net_version }},
      expected {{ expected_pre_upgrade_version }}. Halting.
    success_msg: >-
      {{ inventory_hostname }} confirmed at pre-upgrade version {{ ansible_net_version }}.
```

#### B3. Stop dependent services on Linux servers

Before network devices are upgraded and potentially taken offline or rebooted, Ansible stops dependent application services on Linux servers. This prevents application errors, failed connections, or data corruption that can occur when the network path is temporarily disrupted during an upgrade.

**Key module:** `ansible.builtin.service`

```yaml
- name: Record that services are being stopped (drives restart in 'always')
  ansible.builtin.set_fact:
    services_stop_attempted: true

- name: Stop application services dependent on network devices
  ansible.builtin.service:
    name: "{{ item.name }}"
    state: stopped
  delegate_to: "{{ item.server }}"
  become: true
  loop: "{{ dependent_services }}"
  loop_control:
    label: "{{ item.name }} on {{ item.server }}"

- name: Verify services are stopped
  ansible.builtin.command: systemctl is-active {{ item.name }}
  delegate_to: "{{ item.server }}"
  loop: "{{ dependent_services }}"
  loop_control:
    label: "{{ item.name }} on {{ item.server }}"
  register: stop_check
  changed_when: false
  failed_when: stop_check.stdout not in ['inactive', 'failed']
```

The `services_stop_attempted` flag is set before the first service is stopped. If a stop partially succeeds and then fails, the recovery logic still knows it must restart services (see [Failure handling and rollback](#failure-handling-and-rollback)).

> **Tip:** Prefer per-server checks.
>
> When delegated to several servers in a loop, `service_facts` writes every result to the same host's facts. Running `systemctl is-active` per server/service pair gives an unambiguous result for each.

#### B4. Trigger Gluware N-RPA OS upgrade workflow

This is the core network automation step. Ansible triggers a Gluware Network RPA (N-RPA) workflow via the `gluware_inc.control.rpa_workflow` module. The N-RPA workflow is pre-built and configured in Gluware and handles the full, multi-vendor OS upgrade process -- including image staging, pre-upgrade checks, upgrade execution, and post-upgrade device reachability validation.

**Key module:** `gluware_inc.control.rpa_workflow`

```yaml
- name: Trigger Gluware N-RPA OS upgrade workflow
  gluware_inc.control.rpa_workflow:
    # connection settings inherited from module_defaults
    workflow_name: "{{ os_upgrade_workflow_name }}"
    device_group: "{{ target_device_group }}"
    workflow_variables:
      target_os_version: "{{ target_os_version }}"
      upgrade_image_path: "{{ upgrade_image_repository }}"
    wait_for_completion: true
    timeout: 7200   # 2 hour timeout for large device groups
  register: rpa_result

- name: Evaluate RPA workflow result
  ansible.builtin.assert:
    that:
      - rpa_result.status == "succeeded"
    fail_msg: >-
      Gluware N-RPA upgrade workflow failed: {{ rpa_result.error_message | default('No details') }}.
      Rollback may be required. Review Gluware console for device-level details.
```

> **Tip:** Gluware N-RPA workflows.
>
> N-RPA workflows encapsulate vendor-specific OS upgrade procedures -- image copy, MD5 verification, boot statement modification, reload scheduling, and post-reload reachability checks. These workflows are authored and tested in Gluware before being triggered from Ansible, ensuring that the complex network logic is abstracted away from the Ansible playbook.

#### B5. Validate new OS version

After the Gluware RPA workflow completes, Ansible re-queries each device's OS version to confirm the upgrade succeeded and the expected target version is now running. These tasks run inside the orchestration play (on `localhost`), so they delegate to each upgrade target and read the version from the registered result:

```yaml
- name: Gather post-upgrade OS version facts (NX-OS)
  cisco.nxos.nxos_facts:
    gather_subset:
      - min
  delegate_to: "{{ item }}"
  loop: "{{ groups['upgrade_targets'] }}"
  when: hostvars[item].ansible_network_os == "cisco.nxos.nxos"
  register: post_nxos_facts

- name: Gather post-upgrade OS version facts (JunOS)
  junipernetworks.junos.junos_facts:
    gather_subset:
      - min
  delegate_to: "{{ item }}"
  loop: "{{ groups['upgrade_targets'] }}"
  when: hostvars[item].ansible_network_os == "junipernetworks.junos.junos"
  register: post_junos_facts

- name: Validate OS upgraded to target version
  ansible.builtin.assert:
    that:
      - item.ansible_facts.ansible_net_version == target_os_version
    fail_msg: >-
      {{ item.item }} reports version {{ item.ansible_facts.ansible_net_version }},
      expected {{ target_os_version }}. Upgrade may not have completed.
    success_msg: "{{ item.item }} successfully upgraded to {{ target_os_version }}."
  loop: "{{ (post_nxos_facts.results + post_junos_facts.results) | rejectattr('skipped', 'defined') | list }}"
  loop_control:
    label: "{{ item.item }}"
```

In a mixed-vendor wave, `target_os_version` differs per platform. Define it as a host or group variable per platform (for example in `group_vars/nxos.yml` and `group_vars/junos.yml`) and compare against `hostvars[item.item].target_os_version`.

#### B6. Start dependent services

Ansible restarts the application services that were stopped in step B3. This step runs in the `always` section of the orchestration block, so it runs whether the upgrade succeeded or failed. Dependent services are never left stopped.

```yaml
- name: Start application services on dependent servers
  ansible.builtin.service:
    name: "{{ item.name }}"
    state: started
  delegate_to: "{{ item.server }}"
  become: true
  loop: "{{ dependent_services }}"
  loop_control:
    label: "{{ item.name }} on {{ item.server }}"
  register: start_result
  ignore_errors: true          # attempt every service even if one fails to start
  when: services_stop_attempted | default(false)

- name: Verify services have started successfully
  ansible.builtin.command: systemctl is-active {{ item.name }}
  delegate_to: "{{ item.server }}"
  loop: "{{ dependent_services }}"
  loop_control:
    label: "{{ item.name }} on {{ item.server }}"
  register: start_check
  changed_when: false
  failed_when: false
  when: services_stop_attempted | default(false)

- name: Report services that did not start
  ansible.builtin.set_fact:
    services_not_running: >-
      {{ start_check.results | default([]) | rejectattr('skipped', 'defined')
         | rejectattr('stdout', 'equalto', 'active')
         | map(attribute='item') | map(attribute='name') | list }}
```

Instead of asserting immediately, the services that didn't come back are collected in `services_not_running`. The final task in the `always` section reports them together with any upgrade failure, so neither problem hides the other.

#### Failure handling and rollback

An OS upgrade can fail at several points: a service doesn't stop cleanly, the N-RPA workflow fails or times out, or a device comes back on the wrong version. In every case the workflow must leave the environment in a known state. Steps B3-B6 are wrapped in a `block` / `rescue` / `always` structure:

| Section | Runs when | What it does |
|---------|-----------|--------------|
| `block` | Always (first) | B3 stop services → B4 N-RPA upgrade → B5 version validation |
| `rescue` | Any task in block fails | Records the failure. If the N-RPA workflow was started, optionally triggers a Gluware rollback workflow, then re-checks the device version |
| `always` | After block (and rescue, if it ran) | B6 restarts dependent services. If the run failed, the job is then marked failed so AAP reports it accurately |

```yaml
- name: "B3-B6 | Upgrade window with guaranteed service recovery"
  block:
    # B3, B4, B5 tasks (see above)
  rescue:
    - name: Record failure details
      ansible.builtin.set_fact:
        upgrade_failed: true
        upgrade_failure_task: "{{ ansible_failed_task.name }}"
        upgrade_failure_msg: >-
          {{ (ansible_failed_result.results | default([]) | selectattr('failed', 'defined')
              | selectattr('failed') | map(attribute='msg') | join('; '))
             or ansible_failed_result.msg | default('see job output') }}

    - name: Trigger Gluware rollback workflow (if upgrade had started)
      gluware_inc.control.rpa_workflow:
        workflow_name: "{{ os_rollback_workflow_name }}"
        device_group: "{{ target_device_group }}"
        workflow_variables:
          rollback_os_version: "{{ expected_pre_upgrade_version }}"
        wait_for_completion: true
        timeout: 7200
      register: rollback_result
      when:
        - rpa_result is defined
        - os_rollback_workflow_name | default('') | length > 0
      ignore_errors: true      # services must still be restarted in 'always'
  always:
    # B6 tasks (see above)
    - name: Fail the job if the upgrade or service recovery did not complete
      ansible.builtin.fail:
        msg: >-
          {% if upgrade_failed | default(false) %}OS upgrade failed at
          '{{ upgrade_failure_task }}': {{ upgrade_failure_msg }}. {% endif %}
          {% if rollback_result is defined and rollback_result is not skipped %}Gluware
          rollback workflow status: {{ rollback_result.status | default('unknown') }}. {% endif %}
          {% if services_not_running | length > 0 %}Services not running:
          {{ services_not_running | join(', ') }}. {% endif %}
          Review job output and the Gluware console.
      when: (upgrade_failed | default(false)) or (services_not_running | length > 0)
```

Key design points:

- **The failure flag is set before the first stop.** `services_stop_attempted` is set at the start of B3, so a partial stop still triggers a full restart in `always`.
- **Restart failures don't mask the original error.** The start task uses `ignore_errors` so every service gets a restart attempt. The final `fail` task still marks the job failed and reports the original failure point.
- **Rollback is a Gluware-side operation.** N-RPA workflows often include their own device-level rollback (for example, reverting the boot statement and reloading). The optional `os_rollback_workflow_name` step covers cases where rollback is authored as a separate workflow. Leave the variable undefined if the upgrade workflow already rolls back internally.
- **Rescue doesn't hide the failure.** `rescue` marks the block as recovered, so the explicit `fail` in `always` makes sure the AAP job (and any workflow failure path) still sees the run as failed.

> **Tip:** AAP workflow alternative.
>
> You can also implement recovery at the AAP workflow level. Split the steps into job templates (Stop services, Upgrade, Validate, Start services) and connect a Start services node to the On Failure path of the upgrade and validation nodes. The in-playbook `block`/`rescue`/`always` shown here keeps recovery inside a single job, so it also runs from the CLI.

#### Use Case B: Complete playbook

```yaml
# playbooks/os_upgrade.yml
- name: "B2 | Validate current OS on upgrade targets"
  hosts: upgrade_targets
  gather_facts: false
  any_errors_fatal: true         # one bad device stops the run before anything changes
  tasks:
    - name: Gather OS version facts (NX-OS)
      cisco.nxos.nxos_facts:
        gather_subset: [min]
      when: ansible_network_os == "cisco.nxos.nxos"

    - name: Gather OS version facts (JunOS)
      junipernetworks.junos.junos_facts:
        gather_subset: [min]
      when: ansible_network_os == "junipernetworks.junos.junos"

    - name: Validate current OS version is expected pre-upgrade version
      ansible.builtin.assert:
        that:
          - ansible_net_version == expected_pre_upgrade_version
        fail_msg: >-
          {{ inventory_hostname }} is running {{ ansible_net_version }},
          expected {{ expected_pre_upgrade_version }}. Halting.

- name: "B3-B6 | Orchestrate upgrade window"
  hosts: localhost             # no play-level 'connection: local' -- delegated tasks must use
  gather_facts: false          # each target's own connection (ssh / network_cli)
  module_defaults:
    gluware_inc.control.rpa_workflow:
      gluware_host: "{{ lookup('ansible.builtin.env', 'GLUWARE_HOST') }}"
      gluware_username: "{{ lookup('ansible.builtin.env', 'GLUWARE_USER') }}"
      gluware_password: "{{ lookup('ansible.builtin.env', 'GLUWARE_PASSWORD') }}"
      validate_certs: true
  tasks:
    - name: Upgrade window with guaranteed service recovery
      block:
        # ---- B3: stop dependent services ----
        - name: Record that services are being stopped
          ansible.builtin.set_fact:
            services_stop_attempted: true

        - name: Stop application services
          ansible.builtin.service:
            name: "{{ item.name }}"
            state: stopped
          delegate_to: "{{ item.server }}"
          become: true
          loop: "{{ dependent_services }}"
          loop_control:
            label: "{{ item.name }} on {{ item.server }}"

        - name: Verify services are stopped
          ansible.builtin.command: systemctl is-active {{ item.name }}
          delegate_to: "{{ item.server }}"
          loop: "{{ dependent_services }}"
          loop_control:
            label: "{{ item.name }} on {{ item.server }}"
          register: stop_check
          changed_when: false
          failed_when: stop_check.stdout not in ['inactive', 'failed']

        # ---- B4: Gluware N-RPA upgrade ----
        - name: Trigger Gluware N-RPA OS upgrade workflow
          gluware_inc.control.rpa_workflow:
            workflow_name: "{{ os_upgrade_workflow_name }}"
            device_group: "{{ target_device_group }}"
            workflow_variables:
              target_os_version: "{{ target_os_version }}"
              upgrade_image_path: "{{ upgrade_image_repository }}"
            wait_for_completion: true
            timeout: 7200
          register: rpa_result

        - name: Evaluate RPA workflow result
          ansible.builtin.assert:
            that:
              - rpa_result.status == "succeeded"
            fail_msg: "N-RPA upgrade failed: {{ rpa_result.error_message | default('No details') }}"

        # ---- B5: validate new OS ----
        - name: Gather post-upgrade facts (NX-OS)
          cisco.nxos.nxos_facts:
            gather_subset: [min]
          delegate_to: "{{ item }}"
          loop: "{{ groups['upgrade_targets'] }}"
          when: hostvars[item].ansible_network_os == "cisco.nxos.nxos"
          register: post_nxos_facts

        - name: Gather post-upgrade facts (JunOS)
          junipernetworks.junos.junos_facts:
            gather_subset: [min]
          delegate_to: "{{ item }}"
          loop: "{{ groups['upgrade_targets'] }}"
          when: hostvars[item].ansible_network_os == "junipernetworks.junos.junos"
          register: post_junos_facts

        - name: Validate OS upgraded to target version
          ansible.builtin.assert:
            that:
              - item.ansible_facts.ansible_net_version == target_os_version
            fail_msg: >-
              {{ item.item }} reports {{ item.ansible_facts.ansible_net_version }},
              expected {{ target_os_version }}.
          loop: "{{ (post_nxos_facts.results + post_junos_facts.results) | rejectattr('skipped', 'defined') | list }}"
          loop_control:
            label: "{{ item.item }}"

      rescue:
        - name: Record failure details
          ansible.builtin.set_fact:
            upgrade_failed: true
            upgrade_failure_task: "{{ ansible_failed_task.name }}"
            upgrade_failure_msg: >-
              {{ (ansible_failed_result.results | default([]) | selectattr('failed', 'defined')
                  | selectattr('failed') | map(attribute='msg') | join('; '))
                 or ansible_failed_result.msg | default('see job output') }}

        - name: Trigger Gluware rollback workflow (if upgrade had started)
          gluware_inc.control.rpa_workflow:
            workflow_name: "{{ os_rollback_workflow_name }}"
            device_group: "{{ target_device_group }}"
            workflow_variables:
              rollback_os_version: "{{ expected_pre_upgrade_version }}"
            wait_for_completion: true
            timeout: 7200
          register: rollback_result
          when:
            - rpa_result is defined
            - os_rollback_workflow_name | default('') | length > 0
          ignore_errors: true

      always:
        # ---- B6: restart dependent services, success or failure ----
        - name: Start application services
          ansible.builtin.service:
            name: "{{ item.name }}"
            state: started
          delegate_to: "{{ item.server }}"
          become: true
          loop: "{{ dependent_services }}"
          loop_control:
            label: "{{ item.name }} on {{ item.server }}"
          ignore_errors: true
          when: services_stop_attempted | default(false)

        - name: Verify services have started
          ansible.builtin.command: systemctl is-active {{ item.name }}
          delegate_to: "{{ item.server }}"
          loop: "{{ dependent_services }}"
          loop_control:
            label: "{{ item.name }} on {{ item.server }}"
          register: start_check
          changed_when: false
          failed_when: false
          when: services_stop_attempted | default(false)

        - name: Report services that did not start
          ansible.builtin.set_fact:
            services_not_running: >-
              {{ start_check.results | default([]) | rejectattr('skipped', 'defined')
                 | rejectattr('stdout', 'equalto', 'active')
                 | map(attribute='item') | map(attribute='name') | list }}

        - name: Fail the job if the upgrade or service recovery did not complete
          ansible.builtin.fail:
            msg: >-
              {% if upgrade_failed | default(false) %}OS upgrade failed at
              '{{ upgrade_failure_task }}': {{ upgrade_failure_msg }}. {% endif %}
              {% if rollback_result is defined and rollback_result is not skipped %}Gluware
              rollback workflow status: {{ rollback_result.status | default('unknown') }}. {% endif %}
              {% if services_not_running | length > 0 %}Services not running:
              {{ services_not_running | join(', ') }}. {% endif %}
              Review job output and the Gluware console.
          when: (upgrade_failed | default(false)) or (services_not_running | length > 0)
```

Run this from a job template that includes the Gluware inventory (with an `upgrade_targets` group for the wave), the `dependent_servers` hosts, a Machine credential with privilege escalation for the Linux servers, a Network credential for the devices, and the Gluware Control credential.

---

### Use Case C -- Complex configuration deployments (NAC)

Some network configuration changes are complex enough that they cannot be safely handled by a simple config push. Network Access Control (NAC) deployment modifies authentication and authorization behavior on switch ports -- a wrong or partially applied configuration can break network connectivity for hosts on those ports. Any error could isolate servers or endpoints mid-change.

This use case demonstrates how Ansible and Gluware together enable safe, validated, complex configuration deployments. The workflow includes pre-change verification of connectivity, a Gluware-managed backup of device configurations (enabling rollback), a Config Model dry-run preflight with an approval gate so that generated configuration is reviewed before anything is committed, Gluware Config Model-based provisioning, and post-change verification that connectivity has been restored.

| Platform | Contribution |
|----------|--------------|
| Ansible | Orchestration, connectivity pre/post verification from Linux hosts, change coordination |
| Gluware | Configuration backup (rollback safety net), Config Model-based provisioning at scale |

#### C1. Populate inventory from Gluware

The Gluware dynamic inventory plugin populates AAP with the access and distribution switches targeted for NAC configuration. Device attributes from Gluware (site, role, access tier) can be used in the playbook to scope which Config Model to apply per device group.

#### C2. Verify pre-change connectivity from Linux hosts

Before any network changes are made, Ansible verifies that the Linux hosts that will be affected by the NAC deployment are currently reachable. This establishes a pre-change baseline and ensures the workflow will not proceed if there is a pre-existing connectivity problem.

**Key module:** `ansible.builtin.ping`

```yaml
- name: Verify pre-change connectivity from Linux hosts
  ansible.builtin.ping:
  delegate_to: "{{ item }}"
  loop: "{{ linux_hosts_to_verify }}"
  register: pre_change_ping
  ignore_errors: true

- name: Assert all Linux hosts are reachable pre-change
  ansible.builtin.assert:
    that:
      - pre_change_ping.results | selectattr('failed', 'equalto', true) | list | length == 0
    fail_msg: >-
      Pre-change connectivity check failed for one or more Linux hosts.
      Resolve connectivity issues before proceeding with NAC deployment.
```

#### C3. Trigger Gluware configuration backup

Before making any changes, Ansible triggers a Gluware configuration backup. This creates a restorable snapshot of each device's configuration in Gluware, providing an easy rollback path if the NAC deployment causes unexpected issues.

**Key module:** `gluware_inc.control.snapshot`

```yaml
- name: Trigger pre-change configuration backup in Gluware
  gluware_inc.control.snapshot:
    # connection settings inherited from module_defaults
    device_group: "{{ nac_target_device_group }}"
    snapshot_label: "pre-nac-deployment-{{ now(utc=true, fmt='%Y-%m-%d-%H%M') }}"
    wait_for_completion: true
    timeout: 300
  register: backup_result

- name: Confirm backup completed
  ansible.builtin.assert:
    that:
      - backup_result.status == "completed"
      - backup_result.failed_devices | length == 0
    fail_msg: >-
      Configuration backup failed or incomplete
      ({{ backup_result.failed_devices | join(', ') }}). Halting NAC deployment.
    success_msg: >-
      Configuration backup complete. Snapshot ID: {{ backup_result.snapshot_id }}.
      Rollback available in Gluware if needed.
```

`now()` is used instead of `ansible_date_time` because these plays run with `gather_facts: false`.

#### C4. Config Model dry-run preflight and approval gate

Before anything is committed to a device, Ansible runs the same Config Model deployment in dry-run mode. Gluware renders the complete NAC configuration for every target device and validates it against the model without pushing it. The preflight fails the workflow if any device can't be rendered. It then publishes the generated configuration and the list of devices that would change, for a human to review.

**Key module:** `gluware_inc.control.config_model` (with `dry_run: true`)

```yaml
- name: "PREFLIGHT | Render NAC configuration without committing (dry run)"
  gluware_inc.control.config_model:
    config_model_name: "{{ nac_config_model_name }}"
    device_group: "{{ nac_target_device_group }}"
    model_variables:
      radius_server_primary: "{{ radius_primary }}"
      radius_server_secondary: "{{ radius_secondary }}"
      dot1x_policy: "{{ dot1x_policy_name }}"
    dry_run: true
    wait_for_completion: true
    timeout: 600
  register: nac_preflight

- name: "PREFLIGHT | Gate -- rendering must succeed for every device"
  ansible.builtin.assert:
    that:
      - nac_preflight.status == "completed"
      - nac_preflight.failed_devices | length == 0
      - nac_preflight.changed_devices | length > 0
    fail_msg: >-
      Dry-run preflight FAILED -- nothing has been committed.
      Status: {{ nac_preflight.status }};
      devices that failed to render: {{ nac_preflight.failed_devices | join(', ') | default('none', true) }};
      devices that would change: {{ nac_preflight.changed_devices | length }}.
    success_msg: >-
      Dry-run preflight passed. {{ nac_preflight.changed_devices | length }} device(s)
      will be changed. Review the generated configuration before approving.

- name: "PREFLIGHT | Show generated configuration for review"
  ansible.builtin.debug:
    msg: "{{ nac_preflight.generated_config }}"

- name: "PREFLIGHT | Publish preflight results to the workflow"
  ansible.builtin.set_stats:
    data:
      nac_preflight_passed: true
      nac_preflight_changed_devices: "{{ nac_preflight.changed_devices | sort }}"
      nac_backup_snapshot_id: "{{ backup_result.snapshot_id }}"
```

The last condition, `changed_devices | length > 0`, makes sure an empty change set is caught. That usually means the wrong device group or model, and it shouldn't go to approval as a no-op.

**Approval gate.** In AAP, the preflight (C2-C4) and the commit (C5-C6) run as two job templates, connected by a Workflow Approval node. An approver reviews the dry-run output in the preflight job, then approves or denies. If the approval is denied or times out, the deploy job never runs. The workflow can be defined as code with `ansible.controller`:

```yaml
- name: Create gated NAC deployment workflow
  ansible.controller.workflow_job_template:
    name: "NAC Deployment (gated)"
    organization: "Network Operations"
    inventory: "Gluware Inventory"
    state: present
    workflow_nodes:
      - identifier: nac-preflight
        unified_job_template:
          name: "NAC - Preflight (backup + dry run)"
          type: job_template
        related:
          success_nodes:
            - identifier: nac-approval
      - identifier: nac-approval
        unified_job_template:
          name: "Approve NAC change"
          description: "Review the dry-run configuration in the preflight job output before approving."
          type: workflow_approval
          timeout: 14400            # 4 hours; denied automatically on timeout
        related:
          success_nodes:
            - identifier: nac-deploy
      - identifier: nac-deploy
        unified_job_template:
          name: "NAC - Deploy and verify"
          type: job_template
```

> **Tip:** Running outside AAP.
>
> For CLI runs, run `nac_preflight.yml` and review the output. Then run `nac_deploy.yml` separately with `-e nac_preflight_passed=true -e nac_backup_snapshot_id=<id> -e '{"nac_preflight_changed_devices": [...]}'`.

#### C5. Provision NAC configuration via Gluware Config Model

After approval, the deploy job invokes the Gluware Config Model module to commit the NAC configuration. Gluware's Config Model Editor uses intent-based, structured data models to generate and push vendor-correct, consistent configuration across all target devices -- ensuring that the complex NAC configuration (802.1X settings, RADIUS server definitions, port authentication parameters, fallback policies) is applied correctly across multi-vendor access switches without hand-crafted per-device configuration.

**Key module:** `gluware_inc.control.config_model`

The deploy job first checks that the preflight actually passed. It then re-runs the dry run and confirms that the set of devices to be changed matches what was approved. This catches drift, such as someone changing a device or the model, between approval and commit.

```yaml
- name: "GATE | Require a passed preflight from this workflow"
  ansible.builtin.assert:
    that:
      - nac_preflight_passed | default(false) | bool
      - nac_backup_snapshot_id is defined
    fail_msg: >-
      No passed dry-run preflight found. Run the 'NAC - Preflight' job and obtain
      approval before deploying. Nothing has been committed.

- name: "GATE | Re-check change set immediately before commit"
  gluware_inc.control.config_model:
    config_model_name: "{{ nac_config_model_name }}"
    device_group: "{{ nac_target_device_group }}"
    model_variables:
      radius_server_primary: "{{ radius_primary }}"
      radius_server_secondary: "{{ radius_secondary }}"
      dot1x_policy: "{{ dot1x_policy_name }}"
    dry_run: true
    wait_for_completion: true
    timeout: 600
  register: nac_recheck

- name: "GATE | Change set must match what was approved"
  ansible.builtin.assert:
    that:
      - nac_recheck.failed_devices | length == 0
      - (nac_recheck.changed_devices | sort) == nac_preflight_changed_devices
    fail_msg: >-
      The change set differs from the approved preflight
      (approved: {{ nac_preflight_changed_devices | join(', ') }};
      now: {{ nac_recheck.changed_devices | sort | join(', ') }}). Re-run preflight and approval.

- name: Commit Gluware Config Model deployment for NAC
  gluware_inc.control.config_model:
    config_model_name: "{{ nac_config_model_name }}"
    device_group: "{{ nac_target_device_group }}"
    model_variables:
      radius_server_primary: "{{ radius_primary }}"
      radius_server_secondary: "{{ radius_secondary }}"
      dot1x_policy: "{{ dot1x_policy_name }}"
    dry_run: false
    wait_for_completion: true
    timeout: 600
  register: config_model_result

- name: Evaluate Config Model deployment result
  ansible.builtin.assert:
    that:
      - config_model_result.status == "completed"
      - config_model_result.failed_devices | length == 0
    fail_msg: >-
      Config Model deployment failed on {{ config_model_result.failed_devices | length }} device(s):
      {{ config_model_result.failed_devices | join(', ') }}.
      Use Gluware backup (Snapshot ID: {{ nac_backup_snapshot_id }}) to rollback if needed.
```

#### C6. Verify post-change connectivity

After the NAC configuration is deployed, Ansible re-runs the connectivity verification from the Linux hosts. This confirms that NAC is working correctly and that the newly authenticated hosts can reach the network.

```yaml
- name: Wait briefly for 802.1X authentication to complete
  ansible.builtin.wait_for:
    timeout: 60

- name: Verify post-change connectivity from Linux hosts
  ansible.builtin.ping:
  delegate_to: "{{ item }}"
  loop: "{{ linux_hosts_to_verify }}"
  register: post_change_ping
  retries: 5
  delay: 15
  until: post_change_ping is succeeded

- name: Assert all Linux hosts are reachable post-change
  ansible.builtin.assert:
    that:
      - post_change_ping.results | selectattr('failed', 'equalto', true) | list | length == 0
    fail_msg: >-
      Post-change connectivity check FAILED. NAC deployment may have caused connectivity issues.
      Initiate rollback using Gluware snapshot ID: {{ nac_backup_snapshot_id }}.
    success_msg: >-
      Post-change connectivity verified. NAC deployment successful.
      All {{ linux_hosts_to_verify | length }} Linux hosts are reachable.
```

## Validation

### Verify integration setup

After completing any of the three use cases, the following steps confirm the end-to-end integration is functioning correctly.

**1. Verify dynamic inventory population**

Run the Gluware inventory plugin standalone to confirm devices are returned:

```bash
# GLUWARE_HOST / GLUWARE_USER / GLUWARE_PASSWORD exported as shown in
# "Credentials and TLS configuration" -- in AAP, sync the inventory source instead.
ansible-inventory -i inventory.gluware.yml --list
```

Expected: JSON output containing all devices from the specified Gluware device groups.

**2. Verify Gluware API connectivity and TLS**

Confirm the execution environment can reach the Gluware API endpoint with certificate verification enabled. In AAP, run this as a job template that uses the Gluware Control credential and the Gluware EE, so the test covers the same credential injection and trust store as production jobs:

```yaml
# playbooks/validate_gluware_api.yml
- name: Validate Gluware API connectivity, authentication, and TLS
  hosts: localhost
  connection: local
  gather_facts: false
  tasks:
    - name: Query Gluware device API
      ansible.builtin.uri:
        url: "{{ lookup('ansible.builtin.env', 'GLUWARE_HOST') }}/api/v1/devices"
        method: GET
        url_username: "{{ lookup('ansible.builtin.env', 'GLUWARE_USER') }}"
        url_password: "{{ lookup('ansible.builtin.env', 'GLUWARE_PASSWORD') }}"
        force_basic_auth: true
        validate_certs: true
        # ca_path: "{{ lookup('ansible.builtin.env', 'GLUWARE_CA_BUNDLE') }}"   # private CA only
        status_code: 200
      register: api_check
      no_log: true

    - name: Report result
      ansible.builtin.debug:
        msg: "Gluware API reachable over verified TLS. Devices returned: {{ api_check.json | length }}"
```

From a shell, the same check, without credentials on the command line or `-k`:

```bash
curl --fail --silent --show-error \
     --cacert "${GLUWARE_CA_BUNDLE:-/etc/pki/tls/certs/ca-bundle.crt}" \
     --user "${GLUWARE_USER}:${GLUWARE_PASSWORD}" \
     "${GLUWARE_HOST}/api/v1/devices" | head -c 500
```

Expected: HTTP 200 with a JSON array of devices. A certificate error means the Gluware CA isn't trusted by the EE or host. Fix the trust store or CA bundle as described in [Credentials and TLS configuration](#credentials-and-tls-configuration); don't disable verification.

Confirm the API path (`/api/v1/devices`) and authentication scheme against the GluAPI reference for your Gluware Control version.

**3. Verify collection installation and return data**

Confirm the collection is installed in the correct execution environment, at the pinned version:

```bash
ansible-galaxy collection list gluware_inc.control
ansible-doc gluware_inc.control.audit      # review the RETURN section
```

Expected: `gluware_inc.control` at the version pinned in `requirements.yml`, and return fields that match [Module return structures](#module-return-structures).

### Per-use-case validation

| Use Case | What to Verify | Success Indicator |
|----------|----------------|-------------------|
| **A -- Compliance** | Post-remediation audit shows full compliance | Gluware Config Drift and Audit console shows 100% compliance for the target device group; `set_stats` artifacts list remediated vs still-non-compliant devices |
| **B -- OS Upgrade** | OS versions match target after upgrade; services restored on failure | `ansible_net_version == target_os_version` on all devices; Gluware Device Manager reflects updated OS; on failure, dependent services are running and the job is marked failed |
| **C -- NAC** | Dry-run approved, change set unchanged at commit, host connectivity restored | Preflight shows expected `changed_devices`; deploy re-check matches approved set; all `ansible.builtin.ping` checks pass post-change |

**Use Case C -- Rollback test (pre-production):** Before running NAC deployment in production, test the rollback procedure in a lab by intentionally failing step C6 and confirming that the Gluware snapshot can be used to restore the pre-change configuration.

### Troubleshooting

| Symptom | Likely Cause | Fix |
|---------|-------------|-----|
| Dynamic inventory returns empty or partial device list | Credentials misconfigured or device group name mismatch | Verify credentials in AAP; confirm device group name matches exactly in Gluware Device Manager |
| `gluware_inc.control.snapshot` times out | Large device group or slow device responses | Increase `timeout` parameter; consider splitting into smaller device groups |
| `gluware_inc.control.audit` returns unexpected failures | Audit policy not configured or name mismatch | Verify audit policy name in Gluware Config Drift and Audit; run audit manually in Gluware console first |
| `gluware_inc.control.rpa_workflow` fails immediately | Workflow name not found or N-RPA not enabled | Confirm workflow name matches exactly; verify RPA workflow is published in Gluware |
| Post-remediation audit still shows non-compliant devices | Remediation config lines incorrect or device refused change | Review device-level audit detail in Gluware; check AAP job output for config push errors |
| Linux host ping fails post-NAC deployment | 802.1X authentication delay or RADIUS misconfiguration | Increase `wait_for` timeout; verify RADIUS server reachability from devices; initiate rollback if needed |
| AAP cannot reach Gluware API | Network ACL or firewall blocking HTTPS | Confirm HTTPS (TCP 443) is permitted from AAP execution nodes to Gluware Control IP |
| `CERTIFICATE_VERIFY_FAILED` / SSL errors from Gluware modules | Gluware Control certificate issued by a CA the EE doesn't trust | Add the CA to the EE trust store or the credential's CA bundle field (see [Credentials and TLS configuration](#credentials-and-tls-configuration)). Don't set `validate_certs: false` |
| NAC preflight gate fails with 0 devices to change | Wrong device group or Config Model name, or the configuration is already applied | Confirm `nac_target_device_group` and `nac_config_model_name`; review the Config Model in Gluware |
| NAC deploy job fails "change set differs from the approved preflight" | Devices or model changed between approval and commit | Re-run the preflight job and obtain a new approval |
| OS upgrade job fails but services show running | Expected: `always` restarted services after an upgrade failure | Review the reported failure task and the Gluware N-RPA execution; check the rollback workflow status in the job output |

## Maturity Path

| Maturity | Capability | Description |
|----------|-----------|-------------|
| <img src="https://cdn.jsdelivr.net/gh/twitter/twemoji@14.0.2/assets/72x72/1f6b6.png" width="20" style="vertical-align:text-bottom;"> **Crawl** | Dynamic inventory + snapshots | Use Gluware as Ansible's network inventory source of truth. Trigger config snapshots on demand from Ansible. Low risk, immediate value. |
| <img src="https://cdn.jsdelivr.net/gh/twitter/twemoji@14.0.2/assets/72x72/1f3c3.png" width="20" style="vertical-align:text-bottom;"> **Walk** | Audit-driven reporting | Run compliance audits from Ansible workflows. Export results to ITSM (ServiceNow, Jira). Build visibility before adding remediation. |
| <img src="https://cdn.jsdelivr.net/gh/twitter/twemoji@14.0.2/assets/72x72/1f680.png" width="20" style="vertical-align:text-bottom;"> **Run** | Full closed-loop automation | Remediate drift automatically, trigger OS upgrades from pipelines, deploy complex configs with dry-run gates and pre/post validation. EDA can initiate workflows from observability alerts. |
| <img src="https://cdn.jsdelivr.net/gh/twitter/twemoji@14.0.2/assets/72x72/2708.png" width="20" style="vertical-align:text-bottom;"> **Fly** | AI-augmented network ops | Integrate Gluware's data with Red Hat AI / **Automation code assistant** for natural-language-driven network operations and AI-generated remediation playbooks. |

> **Tip:** Start at Walk.
>
> Begin with Use Case A at the Walk stage -- use the audit module to generate compliance reports without auto-remediation (`remediation_dry_run: true`). Once audit policies are validated and teams trust the results, enable automated remediation for Run.

## Summary

The Gluware Ansible Certified Collection enables enterprise network teams to combine the orchestration power of Red Hat Ansible Automation Platform with the deep, intent-based network automation capabilities of Gluware -- without custom scripting or bespoke API integrations.

The three use cases in this guide represent the highest-value, highest-frequency network operations workflows:

- **Configuration compliance with remediation (Use Case A)** delivers continuous compliance -- automatically capturing config state, auditing against policy, remediating drift, verifying closure, and publishing results for ITSM and notifications. A failed or unreachable device no longer stops verification.
- **OS upgrades and validation (Use Case B)** automates the full multi-vendor OS upgrade lifecycle -- coordinating server dependencies, leveraging Gluware's proven upgrade workflows, verifying success at every step, and guaranteeing dependent services are restored if any step fails.
- **Complex configuration deployments -- NAC (Use Case C)** enables safe, intent-driven deployment of complex configurations with pre-change backup, a dry-run preflight and approval gate, structured provisioning via Config Model, and post-change connectivity verification.

Together, these workflows reduce manual toil, improve compliance posture, shrink change windows, and give network and operations teams a consistent, auditable, and scalable automation pipeline.

## Next Steps

- Start a <a target="_blank" href="https://www.redhat.com/en/technologies/management/ansible/try-it">Red Hat Ansible Automation Platform trial</a>
- Explore the <a target="_blank" href="https://console.redhat.com/ansible/automation-hub/repo/published/gluware_inc/control/">Gluware Ansible Certified Collection on Automation Hub</a>
- Review the <a target="_blank" href="https://gluware.com/ansible/">Gluware + Ansible demo and documentation</a>
- Contact your Gluware account team for a certified version matrix and onboarding support

<span class="guide-closing-logo-set">
<img class="guide-closing-logo guide-closing-logo--light" src="assets/images/logos/aap_logo.png" alt="Red Hat Ansible Automation Platform">
<img class="guide-closing-logo guide-closing-logo--dark" src="assets/images/logos/redhat-ansible-logo.svg" alt="" aria-hidden="true">
</span>
{% endraw %}
