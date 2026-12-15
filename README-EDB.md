{% raw %}
<div class="guide-header">

<h1>High-Availability Ansible Automation Platform with EDB PostgreSQL Active-Passive DR</h1>

<span class="guide-type-badge guide-type-badge--implementation"><i class="fas fa-cogs" aria-hidden="true"></i> Implementation Guide</span>

</div>

<style>
  div#toc {
    display: none;
  }
</style>

<div class="guide-hero-callout guide-hero-partner guide-hero-partner--edb" role="img" aria-label="Ansible Automation Platform and EDB">
  <img src="assets/images/logos/aap-ansible-icon.png" alt="" class="guide-hero-callout__icon" width="36" height="36">
  <span class="guide-hero-partner__plus" aria-hidden="true">+</span>
  <span class="guide-hero-partner__partner card-partner-logo-set">
    <img src="assets/images/logos/edb.png" alt="EDB" class="card-partner-logo card-partner-logo--light" width="120" height="28">
    <img src="assets/images/logos/edb-dark.png" alt="" class="card-partner-logo card-partner-logo--dark" aria-hidden="true" width="120" height="28">
  </span>
</div>

## Overview

When Ansible Automation Platform becomes mission-critical infrastructure -- orchestrating network changes, managing security compliance, or coordinating multi-cloud deployments -- downtime is not an option. A database failure, datacenter outage, or unplanned maintenance window can halt automation across the enterprise, blocking change tickets, delaying deployments, and leaving teams unable to respond to incidents.

This guide demonstrates how to deploy Red Hat Ansible Automation Platform 2.6 with a **multi-datacenter Active-Passive disaster recovery architecture** using EDB Postgres Advanced Server and EDB Failover Manager (EFM). The result is a resilient automation platform capable of surviving datacenter failures with **Recovery Time Objective (RTO) under 5 minutes** and **Recovery Point Objective (RPO) under 5 seconds** -- ensuring automation continuity for mission-critical operations.

**Implementation approach:** This solution leverages Red Hat's AAP 2.6 Container Enterprise Topology deployed via a **single unified installation** across both datacenters, with DC2 AAP services intentionally stopped post-installation to maintain the Active-Passive configuration. The database layer is **fully supported by EDB**, while each datacenter's AAP platform is based on Red Hat's tested container enterprise topology (with two dedicated execution nodes per datacenter and no hop nodes).

**Business value:** Guaranteed automation availability for mission-critical workflows. Reduced risk of extended outages blocking change management, compliance enforcement, or incident response. Automated failover eliminates manual intervention during datacenter failures, reducing downtime from hours (manual DR procedures) to minutes (automated database promotion and AAP activation).

**Technical value:** Proven enterprise topology for production AAP deployments. Streaming replication with sub-5-second RPO protects against data loss. EFM-managed automated failover orchestrates database promotion and AAP service activation without operator intervention. Full implementation roadmap from infrastructure provisioning through testing and production cutover.

---

## Background

### Why Disaster Recovery Matters for Automation Platforms

Ansible Automation Platform has evolved from a convenient automation tool to mission-critical enterprise infrastructure. Organizations use AAP to orchestrate network changes across thousands of devices, enforce compliance policies on production servers, coordinate multi-cloud deployments, and automate incident response. When AAP is unavailable, these critical workflows stop.

A database failure in a single-datacenter AAP deployment creates cascading impact:

- **Change management blocked** -- teams cannot execute approved automation, delaying deployments and configuration changes
- **Compliance drift** -- scheduled enforcement playbooks do not run, allowing systems to drift out of policy
- **Incident response delayed** -- on-call engineers cannot trigger remediation playbooks during outages
- **Audit trail interrupted** -- automation activity logs are incomplete, creating compliance gaps

Traditional backup-and-restore approaches offer Recovery Time Objectives measured in hours, not minutes. Restoring a multi-database AAP deployment from backup requires coordinating database recovery, verifying data consistency across four separate databases (controller, hub, EDA, gateway), and validating service health before resuming automation. This is unacceptable for platforms supporting mission-critical workflows.

### Active-Passive Multi-Datacenter DR Architecture

Active-Passive disaster recovery deploys a complete AAP stack in two datacenters:

- **Active site (DC1)** -- production AAP services handle all automation traffic; PostgreSQL primary database serves all read-write operations
- **Passive site (DC2)** -- AAP services remain stopped; PostgreSQL designated primary receives streaming replication from DC1 and stays read-only (in recovery) until it is promoted

Every AAP node in both datacenters connects to the database through one **global read-write endpoint** (`pg-rw.example.com` in this guide). That DNS name always resolves to the EFM virtual IP of whichever datacenter holds the current primary.

When DC1 fails, EDB Failover Manager (EFM) promotes the DC2 database to primary and triggers a post-promotion script. The script points `pg-rw.example.com` at the DC2 database VIP, then runs an Ansible playbook that starts AAP services on the DC2 nodes. The global load balancer detects DC2 health checks passing and redirects traffic. Total failover time: under 5 minutes.

This architecture extends Red Hat's tested Container Enterprise Topology -- a multi-component design for high-scale AAP deployments with dedicated control and execution nodes -- into a multi-datacenter configuration. Each datacenter follows the single-datacenter component layout (two each of gateway, controller, hub, EDA, and execution nodes; no hop nodes, because all nodes share one network), and the multi-datacenter layer is added on top, with cross-datacenter database replication and automated failover orchestration providing disaster recovery capability.

### EDB Postgres: Enterprise-Grade Database Platform

[EDB Postgres Advanced Server](https://www.enterprisedb.com/products/database) extends PostgreSQL with enterprise features required for mission-critical AAP deployments:

- **Streaming replication** with synchronous local standbys and asynchronous cross-datacenter standbys delivers sub-5-second RPO
- **EDB Failover Manager (EFM)** provides automated database promotion, virtual IP failover, and post-promotion script execution for application service activation
- **Barman backup integration** supports point-in-time recovery and WAL archiving to S3/NFS for disaster scenarios requiring historical data restoration
- **Performance optimizations** including connection pooling compatibility, query tuning extensions, and workload profiling tools
- **Oracle compatibility** (optional) for organizations migrating from Oracle-based automation platforms

EDB is a trusted PostgreSQL partner with deep integration into Red Hat's ecosystem. EFM's post-promotion script capability enables coordinated database-and-application failover, ensuring AAP services start only after the database is ready to accept connections.

---

## Solution

### Components

**Ansible Automation Platform -- the automation layer:**

- **[Red Hat Ansible Automation Platform 2.6+](https://www.redhat.com/en/technologies/management/ansible)** -- containerized deployment on RHEL 9.6+ using Podman
- **AAP Container Enterprise Topology** -- 10-VM component architecture per datacenter (2 gateway, 2 controller, 2 hub, 2 EDA, 2 execution)
- **Redis cluster** -- colocated on gateway, hub, and EDA nodes (`redis_mode='cluster'`) as the platform gateway's shared cache and the multi-node EDA task queue (the controller and hub use a local `redis-unix` instance instead; user sessions are stored in the database)

**EDB PostgreSQL -- the database layer:**

- **[EDB Postgres Advanced Server 16](https://www.enterprisedb.com/products/database)** -- 3-node cluster per datacenter with streaming replication
- **[EDB Failover Manager (EFM)](https://www.enterprisedb.com/docs/efm/latest/)** -- automated database promotion, VIP management, and post-promotion script execution
- **[Barman](https://pgbarman.org/)** -- continuous WAL archiving and point-in-time recovery to S3/NFS

**Infrastructure:**

- **Global Load Balancer** -- F5, AWS Route53, or Azure Traffic Manager with health-check-based routing to active datacenter
- **Global database endpoint** -- a DNS record (`pg-rw.example.com`) with a low TTL that resolves to the active datacenter's EFM database VIP; updated during cross-datacenter failover and failback
- **Ansible control point** -- `ansible-core` on the DC2 PostgreSQL nodes (for the EFM post-promotion script) and on an administrator host, used to run the datacenter state playbook in this guide
- **Site-to-site VPN or Direct Connect** -- low-latency WAN connectivity between datacenters (< 100ms latency required)

### Who Benefits

| Persona | Challenge | What They Gain |
|---------|-----------|---------------|
| **IT Ops Engineer / SRE** | AAP downtime blocks critical automation; manual DR procedures require coordinating database restore, service startup, and health validation across 20+ AAP VMs | Automated failover orchestration via EFM; tested recovery procedures with concrete validation commands; complete operational runbook for daily health checks and emergency failover |
| **Automation Architect** | Uncertainty about how to design production-ready AAP for mission-critical use cases; existing single-datacenter deployments lack disaster recovery capability | Reference architecture based on Red Hat's Container Enterprise Topology; detailed component specifications, network topology, and firewall rules; complete implementation guidance for this 28-VM enterprise design |
| **IT Manager / Director** | Business justification required for DR investment; inability to commit to SLA targets without proven recovery procedures | Measurable RTO/RPO targets (5 minutes / 5 seconds); infrastructure scale and resource planning guidance; implementation roadmap with clear phase gates from planning through production cutover |

### Recommended Demos and Self-Paced Labs

- [Red Hat Ansible Automation Platform Documentation](https://docs.redhat.com/en/documentation/red_hat_ansible_automation_platform/)
- [EDB Failover Manager Documentation](https://www.enterprisedb.com/docs/efm/latest/)

---

## Prerequisites

### Red Hat Ansible Automation Platform

**Ansible Automation Platform 2.6+** -- required for Container Enterprise Topology support and unified containerized installer.

### Operating System and Runtime

- **RHEL 9.6+** on all AAP component VMs and PostgreSQL database nodes
- **Podman** (bundled with RHEL) for AAP container runtime
- **Python >= 3.12** for Ansible Core
- **ansible-core** (RHEL 9 AppStream) on the DC2 PostgreSQL nodes and on an administrator host for the datacenter state playbook; the playbook uses only `ansible.builtin` modules

### External Systems

| System | Required | Examples |
|--------|----------|----------|
| EDB Postgres Advanced Server | Yes | EDB subscription or trial license |
| EDB Failover Manager (EFM) | Yes | Bundled with EDB Postgres Advanced Server |
| Global Load Balancer | Yes | F5 BIG-IP, AWS Route53, Azure Traffic Manager |
| DNS with dynamic updates for `pg-rw` | Yes | BIND (`nsupdate`), Infoblox, Route53, F5 GTM |
| WAL Archive Storage | Yes | S3, Azure Blob, NFS |
| Automation hub content storage | Yes | Replicated NFS share, S3, Azure Blob (see [Automation hub shared storage](#automation-hub-shared-storage)) |
| Site-to-site connectivity | Yes | VPN or Direct Connect with < 100ms latency |

**Operational Impact:** High during implementation phases; Medium for ongoing operations; High during failover/failback procedures.

### Infrastructure Requirements

**Total Resource Footprint:**

- **28 VMs** total (14 per datacenter)
  - 10 AAP component VMs per DC (2 gateway, 2 controller, 2 hub, 2 EDA, 2 execution)
  - 3 PostgreSQL VMs per DC
  - 1 Barman per DC
- **74 vCPU, 296GB RAM per datacenter**
- **500GB SSD per PostgreSQL node** (3000 IOPS minimum)
- **WAN bandwidth:** 100 Mbps minimum, 1 Gbps recommended for replication

### Cost and Resource Notes

- **EDB licensing:** Contact EDB for Advanced Server and EFM pricing
- **AAP subscription:** Standard AAP pricing applies; no additional cost for multi-datacenter deployment
- **Infrastructure:** VM costs scale linearly -- this is a 2x infrastructure investment compared to single-datacenter deployment
- **Storage:** S3/Azure Blob for WAL archiving incurs storage and transfer costs

---

## Multi-Datacenter DR Architecture

### High-Level Architecture

![High-Level Active-Passive DR Architecture](assets/images/AAP_EDB-EDB_AAP.drawio.png)

```
┌────────────────────────────────────────────────────────────────────────┐
│                        GLOBAL LOAD BALANCER                            │
│                      (F5 / Route53 / Azure TM)                         │
│                    https://aap.example.com                             │
│                                                                        │
│  Health Checks: /api/gateway/v1/ping/ every 10s                        │
│  Active-Passive Routing: DC1 (Priority 100) → DC2 (Priority 50)        │
└──────────────┬────────────────────────────────┬────────────────────────┘
               │ (Active - 100% traffic)        │ (Passive - 0% traffic)
               │                                │
┌──────────────▼─────────────────┐   ┌──────────▼──────────────────────┐
│      DATACENTER 1 (Active)     │   │    DATACENTER 2 (Standby)       │
│                                │   │                                 │
│  ┌──────────────────────────┐  │   │  ┌──────────────────────────┐   │
│  │  AAP Component Layer     │  │   │  │  AAP Component Layer     │   │
│  │  (10 VMs - Active)       │  │   │  │  (10 VMs - STOPPED)      │   │
│  │                          │  │   │  │                          │   │
│  │  gateway1-dc1            │  │   │  │  gateway1-dc2            │   │
│  │  gateway2-dc1            │  │   │  │  gateway2-dc2            │   │
│  │    + Redis colocated     │  │   │  │    + Redis (stopped)     │   │
│  │                          │  │   │  │                          │   │
│  │  controller1-dc1         │  │   │  │  controller1-dc2         │   │
│  │  controller2-dc1         │  │   │  │  controller2-dc2         │   │
│  │    (control nodes)       │  │   │  │    (stopped)             │   │
│  │                          │  │   │  │                          │   │
│  │  exec1-dc1               │  │   │  │  exec1-dc2               │   │
│  │  exec2-dc1               │  │   │  │  exec2-dc2               │   │
│  │    (run automation jobs) │  │   │  │    (stopped)             │   │
│  │                          │  │   │  │                          │   │
│  │  hub1-dc1                │  │   │  │  hub1-dc2                │   │
│  │  hub2-dc1                │  │   │  │  hub2-dc2                │   │
│  │    + Redis colocated     │  │   │  │    + Redis (stopped)     │   │
│  │                          │  │   │  │                          │   │
│  │  eda1-dc1                │  │   │  │  eda1-dc2                │   │
│  │  eda2-dc1                │  │   │  │  eda2-dc2                │   │
│  │    + Redis colocated     │  │   │  │    + Redis (stopped)     │   │
│  └──────────┬───────────────┘  │   │  └──────────┬───────────────┘   │
│             │                  │   │             │                   │
│  ┌──────────▼─────────────────┐│   │  ┌──────────▼─────────────────┐ │
│  │ PostgreSQL Cluster (3)     ││   │  │ PostgreSQL Cluster (3)     │ │
│  │ (EDB Postgres Advanced 16) ││   │  │ (EDB Postgres Advanced 16) │ │
│  │                            ││   │  │                            │ │
│  │ pg-dc1-1 (PRIMARY)         ││   │  │ pg-dc2-1 (STANDBY/DP)      │ │
│  │   - awx                    ││   │  │   - awx (replica)          │ │
│  │   - automationhub          ││   │  │   - automationhub          │ │
│  │   - automationedacontroller││   │  │   - automationedacontroller│ │
│  │   - automationgateway      ││   │  │   - automationgateway      │ │
│  │                            ││   │  │                            │ │
│  │ pg-dc1-2 (STANDBY)         ││   │  │ pg-dc2-2 (STANDBY)         │ │
│  │ pg-dc1-3 (STANDBY)         ││   │  │ pg-dc2-3 (STANDBY)         │ │
│  │                            ││   │  │                            │ │
│  │ VIP: 10.1.2.100 (EFM)      ││   │  │ VIP: 10.2.2.100 (EFM)      │ │
│  └────────┬───────────────────┘│   │  └────────┬───────────────────┘ │
│           │                    │   │           │                     │
│  ┌────────▼──────────────────┐ │   │  ┌────────▼───────────────────┐ │
│  │ Barman Backup Server      │ │   │  │ Barman Backup Server       │ │
│  │ + WAL Archive (NFS/S3)    │ │   │  │ + WAL Archive (NFS/S3)     │ │
│  └───────────────────────────┘ │   │  └────────────────────────────┘ │
└───────────┬────────────────────┘   └────────────┬────────────────────┘
            │                                     │
            │      Streaming Replication (SSL)    │
            │      5432 (direct or VPN tunnel)    │
            └─────────────────────────────────────┘
                     (Asynchronous)
```

#### Interactive Failover Sequence Diagram

For an interactive, step-by-step walkthrough of the 7-scene automated failover sequence (from Day 1 provisioning through restored operations), open the interactive diagram:

[**View Interactive Failover Diagram** (HTML)](assets/interactive/failover-sequence-diagram.html)


### Data Flow During Normal Operations (DC1 Active)

```mermaid
flowchart LR
    User --> GLB["Global LB"] --> AAP["AAP\n(DC1)"] --> PGRW["pg-rw.example.com\n(global RW endpoint)"] --> VIP["VIP\n(DC1)"] --> PG1["PostgreSQL\nPRIMARY (DC1)"]

    PG1 --> PG1S2["PG Standby\nDC1-2"]
    PG1 --> PG1S3["PG Standby\nDC1-3"]
    PG1 --> BAR1["S3 / Barman"]

    PG1 -- "Streaming Replication\n(WAN)" --> PG2DP["PG Designated\nPrimary DC2-1"]

    PG2DP --> PG2S2["PG Standby\nDC2-2"]
    PG2DP --> PG2S3["PG Standby\nDC2-3"]
    PG2DP --> BAR2["S3 / Barman"]
```

### Automated Failover Sequence (DC1 Failure)

```mermaid
sequenceDiagram
    participant EFM as EFM Agent
    participant DC2PG as pg-dc2-1 (Designated Primary)
    participant DC2VIP as VIP (DC2)
    participant PGRW as pg-rw.example.com
    participant DC2AAP as AAP Containers (DC2)
    participant GLB as Global Load Balancer
    participant DNS as DNS / Clients

    Note over EFM: T+0s — Detects primary failure (pg-dc1-1)
    EFM->>DC2PG: pg_ctl promote
    Note over DC2PG: T+15s — Promoted to PRIMARY
    EFM->>DC2VIP: Move VIP 10.2.2.100 to pg-dc2-1
    Note over DC2VIP: T+20s -- VIP updated
    EFM->>PGRW: Post-promotion script points pg-rw at 10.2.2.100
    Note over PGRW: T+20s-T+50s -- DNS update plus record TTL (30s)
    EFM->>DC2AAP: Post-promotion script runs aap-dc-state.yml (target_dc=dc2, started)
    Note over DC2AAP: T+50s-T+180s -- Containers starting
    GLB->>GLB: Health checks to DC2: PASSING
    Note over GLB: T+200s — Route traffic to DC2
    DNS->>DNS: Clients resolve aap.example.com to DC2
    Note over DNS: T+200s–T+260s — DNS TTL expiration (60s)
    Note over GLB,DNS: Failover complete · Platform RTO ~240s (4 min) · User-facing RTO ~300s (5 min)
```

**Important operational impacts:**

- **User sessions lost** -- all users must re-authenticate after failover; browser sessions tied to DC1 will be invalidated
- **In-flight jobs lost** -- any jobs running at failover time will be marked as failed and must be manually resubmitted
- **EDA activations require manual restart** -- rulebook activations must be manually restarted in DC2 after failover (not automated by post-promotion script)
- **DNS propagation affects user experience** -- actual user-facing downtime = platform failover time + DNS TTL (recommend 30-60s TTL for GLB)

### Component Specifications

**Quick reference:** 28 VMs total (14 per datacenter), 74 vCPU / 296GB RAM per datacenter

<details markdown="1">
<summary><strong>View detailed component specifications →</strong></summary>

#### AAP Component VMs (Per Datacenter)

| Component | Specification | Count | Resource per VM | Total Resources |
|-----------|--------------|-------|-----------------|-----------------|
| **Platform Gateway** | RHEL 9.6+, Podman + Redis | 2 | 4 vCPU, 16GB RAM, 60GB disk | 8 vCPU, 32GB RAM |
| **Automation Controller** | RHEL 9.6+, Podman | 2 | 4 vCPU, 16GB RAM, 60GB disk | 8 vCPU, 32GB RAM |
| **Automation Hub** | RHEL 9.6+, Podman + Redis | 2 | 4 vCPU, 16GB RAM, 60GB disk | 8 vCPU, 32GB RAM |
| **Event-Driven Ansible** | RHEL 9.6+, Podman + Redis | 2 | 4 vCPU, 16GB RAM, 60GB disk | 8 vCPU, 32GB RAM |
| **Execution Node** | RHEL 9.6+, Podman, Receptor | 2 | 4 vCPU, 16GB RAM, 60GB disk (size to your job forks and execution environments) | 8 vCPU, 32GB RAM |
| **Total AAP Infrastructure** | - | **10 VMs** | - | **40 vCPU, 160GB RAM** |

#### PostgreSQL Database Cluster (Per Datacenter)

| Role | Count | Specification |
|------|-------|---------------|
| **Primary + 2 Standby (DC1)** | 3 | 8 vCPU, 32GB RAM, 500GB SSD |
| **Designated Primary + 2 Standby (DC2)** | 3 | 8 vCPU, 32GB RAM, 500GB SSD |

**EFM Quorum Requirements:**

- **Minimum cluster size:** 3 nodes (1 primary + 2 standbys) to achieve quorum for automated failover
- **Witness node:** Optional dedicated witness node recommended for production deployments to prevent split-brain scenarios during network partitions
- **Quorum calculation:** Majority of configured nodes must be reachable for failover to proceed (e.g., 2 of 3 nodes, or 3 of 5 with witness)
- **Split-brain prevention:** EFM requires majority consensus before promoting a standby to prevent multiple primaries

> **Production recommendation:** Use a witness node outside a failed DC for quorum.
>
> Deploy a lightweight witness node (2 vCPU, 4GB RAM) in a third location or availability zone to maintain quorum during single-datacenter failures. This guide uses 3-node clusters per DC for simplicity; add witness nodes for production deployments requiring maximum availability.

#### AAP Databases (4 databases per PostgreSQL instance)

```sql
-- Database layout (names are set explicitly in the installer inventory;
-- the installer's own defaults would be awx, pulp, eda, and gateway)
CREATE DATABASE awx OWNER aap_controller;                    -- 50GB (main controller database)
CREATE DATABASE automationhub OWNER aap_hub;                 -- 20GB (content/collections)
CREATE DATABASE automationedacontroller OWNER aap_eda;       -- 10GB (event-driven automation)
CREATE DATABASE automationgateway OWNER aap_gateway;         -- 5GB (platform gateway)
```

#### Network Topology

```
DC1 Network:
  - AAP Subnet:       10.1.1.0/24
    - gateway1-dc1:     10.1.1.11    gateway2-dc1:     10.1.1.12
    - controller1-dc1:  10.1.1.13    controller2-dc1:  10.1.1.14
    - hub1-dc1:         10.1.1.15    hub2-dc1:         10.1.1.16
    - eda1-dc1:         10.1.1.17    eda2-dc1:         10.1.1.18
    - exec1-dc1:        10.1.1.19    exec2-dc1:        10.1.1.20

  - Database Subnet:  10.1.2.0/24
    - pg-dc1-1:         10.1.2.21    pg-dc1-2:         10.1.2.22
    - pg-dc1-3:         10.1.2.23
    - Database VIP:     10.1.2.100 (EFM managed)

DC2 Network:
  - AAP Subnet:       10.2.1.0/24
    - gateway1-dc2:     10.2.1.11    gateway2-dc2:     10.2.1.12
    - controller1-dc2:  10.2.1.13    controller2-dc2:  10.2.1.14
    - hub1-dc2:         10.2.1.15    hub2-dc2:         10.2.1.16
    - eda1-dc2:         10.2.1.17    eda2-dc2:         10.2.1.18
    - exec1-dc2:        10.2.1.19    exec2-dc2:        10.2.1.20

  - Database Subnet:  10.2.2.0/24
    - pg-dc2-1:         10.2.2.21    pg-dc2-2:         10.2.2.22
    - pg-dc2-3:         10.2.2.23
    - Database VIP:     10.2.2.100 (EFM managed)

Global Database Endpoint:
  - pg-rw.example.com  A record, TTL 30s
    - Normal operations:  10.1.2.100 (DC1 VIP)
    - After DC2 failover: 10.2.2.100 (DC2 VIP)
  - Used by every AAP node in both datacenters

WAN Connectivity:
  - Type: Site-to-Site VPN or Direct Connect
  - Bandwidth: 100 Mbps minimum, 1 Gbps recommended
  - Latency: < 100ms required for streaming replication
  - Encryption: IPsec or TLS
```

**Important notes on hostname conventions:**

- **DC-specific hostnames are intentional:** Hostnames like `gateway1-dc1` and `pg-dc2-1` explicitly identify which datacenter hosts each VM
- **User-facing endpoint is datacenter-agnostic:** Users access `https://aap.example.com` (GLB manages routing)
- **During failover, DC2 hostnames remain unchanged:** When DC2 becomes active, nodes retain their `-dc2` suffix -- this is expected and correct
- **Database connections use one global name:** Every AAP component in both datacenters connects to `pg-rw.example.com`, which resolves to the EFM-managed VIP of the datacenter holding the current primary. The containerized installer requires all nodes to reach the same read-write database during installation and upgrade, and a single name means a DC2 node can never be pointed at a stale or diverged database.
- **Why not use datacenter-agnostic names?** Explicit DC identifiers in hostnames aid troubleshooting, capacity planning, and operational awareness of which datacenter is serving traffic

> **Production consideration:** Hostname style is an operational tradeoff.
>
> Some organizations prefer datacenter-agnostic hostnames (e.g., `gateway1-a`, `gateway1-b`) to avoid confusion. This guide uses explicit DC identifiers for operational clarity, but either approach works as long as the GLB provides the user-facing abstraction.

> **Why not pgBouncer for connection pooling?**
>
> AAP 2.6 has specific connection pooling requirements that make direct connections to the PostgreSQL primary the recommended approach. pgBouncer's transaction-level pooling can interfere with AAP's connection state management, particularly for long-running automation jobs and EDA rulebook activations. Direct connections through `pg-rw.example.com` to the EFM-managed VIP ensure full connection lifecycle control while maintaining automatic failover capability.

</details>

---

## Solution Walkthrough

### Phase 1: Infrastructure Preparation

**Operational Impact:** None -- provisioning and configuration only

**Duration:** Week 1-2

**Tasks:**

1. Provision VMs (28 total)
   - DC1: 10 AAP VMs + 3 PostgreSQL + 1 Barman
   - DC2: 10 AAP VMs + 3 PostgreSQL + 1 Barman
2. Install RHEL 9.6+ on all nodes
3. Configure network (VLANs, firewall rules, VPN between DCs)
4. Configure storage (SSD for databases, ensure 3000 IOPS minimum)
5. Provision shared storage for automation hub (see [Automation hub shared storage](#automation-hub-shared-storage))

The containerized installer installs and configures Podman and the other container tooling on each AAP node, and enables user lingering for the install user, so none of that needs a manual step. Run the installer as a non-root user with sudo access (the installer rejects `root`).

**Network firewall rules required:**

```bash
# User Access (GLB → Platform Gateway)
Source: 0.0.0.0/0
Dest: 10.1.1.11-12, 10.2.1.11-12
Port: 443/tcp

# Platform Gateway → AAP Components
Source: 10.1.1.11-12, 10.2.1.11-12
Dest: 10.1.1.13-18, 10.2.1.13-18
Port: 8080/8443 (Controller), 8081/8444 (Hub), 8082/8445 (EDA)

# AAP Components → PostgreSQL VIP (via pg-rw.example.com)
# Both AAP subnets must reach both VIPs: DC2 nodes use the DC1 VIP
# during install/upgrade, and DC1 nodes use the DC2 VIP after failover
Source: 10.1.1.0/24, 10.2.1.0/24
Dest: 10.1.2.100, 10.2.2.100
Port: 5432/tcp

# Receptor mesh (controllers peer with each other and with EVERY execution node,
# including the other datacenter's, so this rule spans both datacenters)
Source: 10.1.1.13-14, 10.1.1.19-20, 10.2.1.13-14, 10.2.1.19-20
Dest: 10.1.1.13-14, 10.1.1.19-20, 10.2.1.13-14, 10.2.1.19-20
Port: 27199/tcp

# Execution nodes → managed hosts (SSH 22/tcp, WinRM 5986/tcp, etc. per your inventory)
# and → the platform gateway / registry to pull execution environment images

# Redis cluster (all [redis] nodes: gateway, hub, and EDA, in BOTH datacenters)
Source: 10.1.1.11-12, 10.1.1.15-18, 10.2.1.11-12, 10.2.1.15-18
Dest: 10.1.1.11-12, 10.1.1.15-18, 10.2.1.11-12, 10.2.1.15-18
Port: 6379/tcp (client), 16379/tcp (cluster bus)

# Datacenter state playbook (DC2 PostgreSQL nodes and admin host → AAP nodes)
Source: 10.2.2.21-23, <admin host>
Dest: 10.1.1.0/24, 10.2.1.0/24
Port: 22/tcp

# PostgreSQL Replication (DC1 ↔ DC2)
Source: 10.1.2.21-23
Dest: 10.2.2.21-23
Port: 5432/tcp

# EFM Cluster Communication
Source: 10.1.2.0/24, 10.2.2.0/24
Dest: 10.1.2.0/24, 10.2.2.0/24
Port: 7800-7810/tcp
```

#### Automation hub shared storage

Two automation hub nodes in one installation must share content storage, and the installer's preflight check fails if you do not configure it. Set one of the following in the Step 9 inventory:

| Option | Inventory variables | Notes |
|--------|---------------------|-------|
| NFS share | `hub_shared_data_path=nfs.example.com:/exports/hub` | `host:/path` format; mounted on every hub node |
| S3-compatible object storage | `hub_storage_backend=s3`, `hub_s3_access_key`, `hub_s3_secret_key` | Preferred for DR because the bucket can replicate across regions |
| Azure Blob | `hub_storage_backend=azure`, `hub_azure_account_name`, `hub_azure_account_key` | Same replication considerations as S3 |

> **Warning:** Hub storage must survive the loss of DC1.
>
> The hub database is replicated to DC2, but the collection and container content it points to is not. If the share or bucket lives only in DC1, hub in DC2 will start after failover but fail to serve content. Use object storage with cross-region replication, or an NFS share that is replicated to DC2 and reachable from the DC2 hub nodes.

---

### Phase 2: Database Cluster Setup

**Operational Impact:** Low -- database installation and replication setup, no production traffic

**Duration:** Week 3-4

**Key tasks:** Install EDB Postgres Advanced Server, configure primary database with streaming replication, initialize AAP databases, set up local and cross-datacenter standbys, install and configure EDB Failover Manager

<details markdown="1">
<summary><strong>View detailed database setup steps →</strong></summary>

#### Step 1: Install EDB Postgres Advanced Server

```bash
# On all PostgreSQL nodes (pg-dc1-1, pg-dc1-2, pg-dc1-3, pg-dc2-1, pg-dc2-2, pg-dc2-3)

# Add EDB repository
sudo dnf -y install https://dl.enterprisedb.com/default/release/get/16/rpm

# Install EDB Postgres Advanced Server
sudo dnf -y install edb-as16-server edb-as16-contrib

# Initialize database cluster
sudo /usr/edb/as16/bin/edb-as-16-setup initdb

# Start and enable service
sudo systemctl start edb-as-16
sudo systemctl enable edb-as-16
```

#### Step 2: Configure primary database (DC1)

**postgresql.conf (pg-dc1-1):**

```ini
listen_addresses = '*'
port = 5432
max_connections = 1500
shared_buffers = 8GB
effective_cache_size = 24GB
work_mem = 64MB
maintenance_work_mem = 2GB

# Replication Settings
wal_level = replica
max_wal_senders = 10
max_replication_slots = 10
wal_keep_size = 1GB
hot_standby = on
hot_standby_feedback = on
synchronous_standby_names = 'pg-dc1-2'  # Local sync standby
synchronous_commit = on

# Archive Settings
archive_mode = on
archive_command = 'barman-cloud-wal-archive --cloud-provider aws-s3 --endpoint-url https://s3.us-east-1.amazonaws.com s3://aap-wal-dc1 edb-cluster %p'
archive_timeout = 60

# Performance Tuning
checkpoint_timeout = 15min
checkpoint_completion_target = 0.9
random_page_cost = 1.1  # For SSD
effective_io_concurrency = 200
```

**pg_hba.conf additions (pg-dc1-1):**

```
# TYPE  DATABASE        USER            ADDRESS                 METHOD
host    replication     replicator      10.1.2.22/32            scram-sha-256  # pg-dc1-2
host    replication     replicator      10.1.2.23/32            scram-sha-256  # pg-dc1-3
host    replication     replicator      10.2.2.21/32            scram-sha-256  # pg-dc2-1 (cross-DC)

# AAP database access (both datacenters' AAP subnets)
host    awx                     aap_controller  10.1.1.0/24             scram-sha-256
host    automationhub           aap_hub         10.1.1.0/24             scram-sha-256
host    automationedacontroller aap_eda         10.1.1.0/24             scram-sha-256
host    automationgateway       aap_gateway     10.1.1.0/24             scram-sha-256
host    awx                     aap_controller  10.2.1.0/24             scram-sha-256
host    automationhub           aap_hub         10.2.1.0/24             scram-sha-256
host    automationedacontroller aap_eda         10.2.1.0/24             scram-sha-256
host    automationgateway       aap_gateway     10.2.1.0/24             scram-sha-256
```

> **Why allow the DC2 AAP subnet on the DC1 primary?**
>
> AAP is installed once across all 20 AAP nodes, and every node connects through `pg-rw.example.com`. During installation and upgrades, DC2 AAP nodes connect to the DC1 primary. Use the same `pg_hba.conf` entries on every PostgreSQL node so the rules are already correct on whichever node becomes primary.

#### Step 3: Initialize AAP databases

```sql
-- On pg-dc1-1
-- One role per component. Each *_pg_password in the installer inventory must
-- match its role here; the installer resets these passwords from the inventory.
CREATE ROLE aap_gateway LOGIN PASSWORD 'SCRAM-SHA-256$...' ENCRYPTED;
CREATE ROLE aap_controller LOGIN PASSWORD 'SCRAM-SHA-256$...' ENCRYPTED;
CREATE ROLE aap_hub LOGIN PASSWORD 'SCRAM-SHA-256$...' ENCRYPTED;
CREATE ROLE aap_eda LOGIN PASSWORD 'SCRAM-SHA-256$...' ENCRYPTED;
CREATE ROLE replicator REPLICATION LOGIN PASSWORD 'SCRAM-SHA-256$...' ENCRYPTED;

CREATE DATABASE awx OWNER aap_controller;
CREATE DATABASE automationhub OWNER aap_hub;
CREATE DATABASE automationedacontroller OWNER aap_eda;
CREATE DATABASE automationgateway OWNER aap_gateway;

-- automation_hub requires hstore extension
\c automationhub
CREATE EXTENSION IF NOT EXISTS hstore;
```

#### Step 4: Set up local standbys (DC1-2, DC1-3)

```bash
# On pg-dc1-2
sudo systemctl stop edb-as-16
sudo -u enterprisedb rm -rf /var/lib/edb/as16/data/*
sudo -u enterprisedb pg_basebackup -h pg-dc1-1 -U replicator \
  -D /var/lib/edb/as16/data -P -Xs -R --slot=pg_dc1_2_slot -C

# Start standby
sudo systemctl start edb-as-16

# Verify replication
psql -h pg-dc1-1 -U postgres -c "SELECT * FROM pg_stat_replication;"
```

Repeat for pg-dc1-3 with slot `pg_dc1_3_slot`.

#### Step 5: Set up cross-datacenter standby (DC2-1)

```bash
# On pg-dc2-1
sudo systemctl stop edb-as-16
sudo -u enterprisedb rm -rf /var/lib/edb/as16/data/*
sudo -u enterprisedb pg_basebackup -h pg-dc1-1 -U replicator \
  -D /var/lib/edb/as16/data -P -Xs -R --slot=pg_dc2_1_slot -C

# Start designated primary (currently in standby role)
sudo systemctl start edb-as-16

# Verify cross-DC replication
psql -h pg-dc1-1 -U postgres -c "SELECT application_name, state, sync_state FROM pg_stat_replication WHERE application_name='pg-dc2-1';"
```

Set up pg-dc2-2 and pg-dc2-3 as standbys of pg-dc2-1.

#### Step 6: Install and configure EDB Failover Manager (EFM)

```bash
# On all PostgreSQL nodes
sudo dnf -y install edb-efm47

# Configure EFM properties
sudo vi /etc/edb/efm-4.7/efm.properties
```

**/etc/edb/efm-4.7/efm.properties (pg-dc1-1):**

```ini
# Database Configuration
db.user=efm
db.password.encrypted=<encrypted_password>
db.port=5432
db.database=postgres

# Node Configuration
bind.address=10.1.2.21:7800
is.witness=false
db.service.owner=enterprisedb
db.service.name=edb-as-16
db.bin=/usr/edb/as16/bin

# Membership (all nodes in DC1 cluster)
nodes=10.1.2.21:7800 10.1.2.22:7800 10.1.2.23:7800

# Auto-failover Settings
auto.failover=true
auto.reconfigure=true
failover.timeout=60
node.timeout=60

# Virtual IP (for AAP connection)
virtual.ip=10.1.2.100
virtual.ip.interface=eth0
virtual.ip.prefix=24
virtual.ip.single=true

# Post-promotion Script (AAP integration)
script.post.promotion=/usr/edb/efm-4.7/bin/efm-orchestrated-failover.sh %h %s %a %v
enable.custom.scripts=true
script.timeout=600

# Notification
notification.level=WARNING
user.email=ops@example.com
```

Start EFM:

```bash
sudo systemctl start edb-efm-4.7
sudo systemctl enable edb-efm-4.7

# Verify cluster status
/usr/edb/efm-4.7/bin/efm cluster-status efm
```

#### Step 7: Configure WAL archiving to S3

```bash
# Install barman-cli on all PostgreSQL nodes
sudo dnf -y install barman-cli

# Configure S3 credentials
cat > ~/.aws/credentials <<EOF
[default]
aws_access_key_id = YOUR_ACCESS_KEY
aws_secret_access_key = YOUR_SECRET_KEY
EOF

# Test WAL archiving
barman-cloud-wal-archive --cloud-provider aws-s3 \
  --endpoint-url https://s3.us-east-1.amazonaws.com \
  s3://aap-wal-dc1 edb-cluster /tmp/test.wal
```

</details>

---

### Phase 3: AAP Installation

**Operational Impact:** Medium -- installs AAP services, requires database connectivity

**Duration:** Week 5-6

**Key tasks:** Download AAP containerized installer, configure one inventory for 20 AAP VMs across both datacenters (including `dc1` and `dc2` groups), run the installer once against the global database endpoint, place DC2 in standby with the datacenter state playbook, verify database connectivity

<details markdown="1">
<summary><strong>View detailed AAP installation steps →</strong></summary>

#### Step 8: Download AAP containerized installer

```bash
# On a controller node in DC1
# Extract into a version-independent directory (drops the versioned top-level folder)
sudo mkdir -p /opt/aap
sudo chown "$(id -un):" /opt/aap
tar -xzf ansible-automation-platform-containerized-setup-2.6-1.tar.gz -C /opt/aap --strip-components=1
cd /opt/aap
```

> **Tip:** `/opt/aap` is only an example path.
>
> This guide uses `/opt/aap` for the extracted installer directory, which holds `inventory` and `aap-dc-state.yml`. If you extract elsewhere or keep the default versioned folder name (for example `ansible-automation-platform-containerized-setup-2.6-1`), substitute your path wherever this guide shows `/opt/aap`.

#### Step 9: Create unified inventory file

This single inventory drives both the containerized installer and the datacenter state playbook in Step 11. The installer only reads its own groups (`automationgateway`, `automationcontroller`, `automationhub`, `automationeda`, `redis`). The `dc1` and `dc2` groups record which datacenter each node lives in, so the playbook knows where to act; on each node it discovers which AAP services the installer created. You do not need to keep a separate list of services per server.

**/opt/aap/inventory:**

```ini
# Red Hat Ansible Automation Platform 2.6 - Container Enterprise Topology
# Multi-Datacenter Active/Passive Configuration
# Used by the containerized installer AND by aap-dc-state.yml

# Platform Gateway (4 VMs - 2 per DC with colocated Redis)
[automationgateway]
gateway1-dc1.example.com
gateway2-dc1.example.com
gateway1-dc2.example.com
gateway2-dc2.example.com

# Automation Controller (4 VMs - 2 per DC, control plane only; see receptor_type below)
[automationcontroller]
controller1-dc1.example.com
controller2-dc1.example.com
controller1-dc2.example.com
controller2-dc2.example.com

# Controllers only run the control plane; jobs run on the execution nodes below
[automationcontroller:vars]
receptor_type=control

# Execution nodes (4 VMs - 2 per DC). These run automation jobs.
[execution_nodes]
exec1-dc1.example.com
exec2-dc1.example.com
exec1-dc2.example.com
exec2-dc2.example.com

# Automation Hub (4 VMs - 2 per DC with colocated Redis)
[automationhub]
hub1-dc1.example.com
hub2-dc1.example.com
hub1-dc2.example.com
hub2-dc2.example.com

# Event-Driven Ansible (4 VMs - 2 per DC with colocated Redis)
[automationeda]
eda1-dc1.example.com
eda2-dc1.example.com
eda1-dc2.example.com
eda2-dc2.example.com

# Redis cluster (redis-tcp colocated on gateway, hub, and EDA nodes)
# Controller and hub nodes also run a local redis-unix unit
[redis]
gateway1-dc1.example.com
gateway2-dc1.example.com
hub1-dc1.example.com
hub2-dc1.example.com
eda1-dc1.example.com
eda2-dc1.example.com
gateway1-dc2.example.com
gateway2-dc2.example.com
hub1-dc2.example.com
hub2-dc2.example.com
eda1-dc2.example.com
eda2-dc2.example.com

# Datacenter membership (ignored by the installer; used by aap-dc-state.yml)
[dc1]
gateway1-dc1.example.com
gateway2-dc1.example.com
controller1-dc1.example.com
controller2-dc1.example.com
exec1-dc1.example.com
exec2-dc1.example.com
hub1-dc1.example.com
hub2-dc1.example.com
eda1-dc1.example.com
eda2-dc1.example.com

[dc2]
gateway1-dc2.example.com
gateway2-dc2.example.com
controller1-dc2.example.com
controller2-dc2.example.com
exec1-dc2.example.com
exec2-dc2.example.com
hub1-dc2.example.com
hub2-dc2.example.com
eda1-dc2.example.com
eda2-dc2.example.com

[all:vars]
# Install user: AAP containers run as user systemd units owned by this account
# ansible_user=<install user>

# Common variables
postgresql_admin_username=postgres
postgresql_admin_password='<set your own>'

# Red Hat Registry Credentials
registry_username='<your RHN username>'
registry_password='<your RHN password>'

# Redis Configuration (cluster across all [redis] hosts)
redis_mode='cluster'

# Database endpoint: every node in BOTH datacenters uses the global
# read-write name, which always resolves to the current primary's VIP
gateway_pg_host='pg-rw.example.com'
gateway_pg_port=5432
controller_pg_host='pg-rw.example.com'
controller_pg_port=5432
hub_pg_host='pg-rw.example.com'
hub_pg_port=5432
eda_pg_host='pg-rw.example.com'
eda_pg_port=5432

# Platform Gateway Configuration
gateway_admin_password='<set your own>'
gateway_pg_database='automationgateway'
gateway_pg_username='aap_gateway'
gateway_pg_password='<set your own>'
gateway_main_url='https://aap.example.com'

# Automation Controller Configuration
controller_admin_password='<set your own>'
controller_pg_database='awx'
controller_pg_username='aap_controller'
controller_pg_password='<set your own>'

# Automation Hub Configuration
hub_admin_password='<set your own>'
hub_pg_database='automationhub'
hub_pg_username='aap_hub'
hub_pg_password='<set your own>'

# Event-Driven Ansible Configuration
eda_admin_password='<set your own>'
eda_pg_database='automationedacontroller'
eda_pg_username='aap_eda'
eda_pg_password='<set your own>'

# Automation Hub shared content storage (required with two hub nodes).
# Choose ONE option; see "Automation hub shared storage" in Phase 1.
hub_shared_data_path='nfs.example.com:/exports/hub'
# hub_storage_backend='s3'
# hub_s3_access_key='<set your own>'
# hub_s3_secret_key='<set your own>'

# Optional: worker counts (installer defaults shown). aap-dc-state.yml
# discovers the resulting worker units on each node, so no change is needed there.
# hub_workers=2
# eda_workers=2
# eda_activation_workers=2
```

> **Critical:** Point every node at the global endpoint.
>
> Do not give DC1 and DC2 nodes different database hosts. The containerized installer must reach the same read-write primary from every node during installation and upgrade, and DC2 PostgreSQL is a read-only standby until it is promoted. Because this is one installation, admin passwords, database credentials, and internal secret keys are shared by both datacenters automatically.

> **Tip:** Containerized AAP uses user systemd.
>
> The installer enables lingering for the install user on every node it manages, so user services survive logout. You only need to check it (`loginctl show-user <install_user> | grep Linger`) if the datacenter state playbook reports `Failed to connect to bus`, which non-interactive SSH sessions hit when lingering is off. The playbook sets `XDG_RUNTIME_DIR` for `systemctl --user` itself.

#### Step 10: Install AAP across both datacenters (single run)

Before you install, confirm that `pg-rw.example.com` resolves to the DC1 database VIP (`10.1.2.100`) from every AAP node.

```bash
cd /opt/aap

# Confirm the global endpoint points at the DC1 primary
dig +short pg-rw.example.com
# Expected: 10.1.2.100

# Install all 20 AAP nodes (both datacenters) in one run
ansible-playbook -i inventory ansible.containerized_installer.install
```

The installer enables and starts every AAP service on all 20 AAP nodes, all connected to the DC1 primary through `pg-rw.example.com`. DC1 now serves traffic. Step 11 returns DC2 to standby.

#### Step 11: Create the datacenter state playbook and place DC2 in standby

One playbook starts or stops every AAP service in one datacenter. The `dc1` and `dc2` groups from Step 9 decide which nodes it acts on. On each node it asks systemd which AAP units the containerized installer created (`automation-*`, `receptor`, `redis-*`) and manages exactly those, so it stays correct across AAP releases and worker-count changes.

For reference, these are the units the 2.6 containerized installer creates on each node type:

| Node is in group | Units managed |
|------------------|---------------|
| `automationgateway` | `automation-gateway`, `automation-gateway-proxy` |
| `automationcontroller` | `automation-controller-task`, `automation-controller-web`, `automation-controller-rsyslog`, `receptor` |
| `execution_nodes` | `receptor` |
| `automationhub` | `automation-hub-api`, `automation-hub-content`, `automation-hub-web`, `automation-hub-worker-1..N` (`hub_workers`) |
| `automationeda` | `automation-eda-api`, `automation-eda-web`, `automation-eda-daphne`, `automation-eda-worker-1..N` (`eda_workers`), `automation-eda-activation-worker-1..N` (`eda_activation_workers`), `automation-eda-scheduler` |
| `redis` | `redis-tcp` |
| `automationcontroller` or `automationhub` | `redis-unix` (also on EDA when there is a single EDA node) |

> **Note:** Unit names can vary between installer releases and settings.
>
> For example, not every installer build creates `automation-eda-scheduler`, and the numbered worker units follow `hub_workers`, `eda_workers`, and `eda_activation_workers`. Because the playbook discovers units on each host instead of using a fixed list, you do not need to edit it when the unit set changes.

When starting, Redis units start first. When stopping, they stop last, and the playbook then clears any `failed` state that container units report after a normal stop. When starting, the playbook waits until the platform gateway and automation controller APIs answer on every gateway node in that datacenter.

**Redis is handled separately.** The installer joins all 12 `[redis]` nodes into one cluster, and because the inventory lists DC1 first, every master lands in DC1 and every replica in DC2. Redis Cluster promotes a replica only when a majority of masters agree, so if DC1 is lost no replica can be promoted and the cluster in DC2 stays down.

Two components use this cluster. The controller and automation hub use the local `redis-unix` instance on their own node, which needs no rebuild.

- **Platform gateway:** it keeps working without Redis. It logs `Primary cache unavailable, switching to fallback cache` and switches to a local file cache on each gateway node. User sessions are stored in the database, not in Redis, so they are not affected. What you lose is the cache shared between the gateway nodes, plus a short delay on requests while the gateway keeps retrying Redis. When Redis answers again the gateway clears both caches and switches back on its own (`Primary cache recovered`).
- **Event-Driven Ansible:** with more than one EDA node (as in this guide) the installer points EDA's background task queue at the cluster. EDA uses that queue to start, stop and monitor rulebook activations and to sync projects. It has no fallback, so it needs a working cluster.

A healthy Redis cluster in the surviving datacenter is therefore required for EDA after a failover, and restores the shared cache for the gateway.

To get that, whenever the playbook starts a datacenter it rebuilds the Redis cluster entirely inside that datacenter: each node is emptied and reset, then the six nodes of that datacenter are joined into their own cluster, and the playbook waits until every node reports it healthy. This needs at least six `[redis]` nodes per datacenter (the topology in this guide has exactly six). It rebuilds when the Redis units were just started, when the cluster spans anything other than the target datacenter, or when you pass `-e aap_redis_rebuild=true`. If EDA units were already running when it rebuilt the cluster (they normally are not, except on the active datacenter right after an installer run), it restarts them, because the EDA scheduler registers its periodic activation and project monitoring jobs in Redis only when it starts. It leaves a healthy, already-running cluster alone, and it skips Redis entirely when you use `--limit` to act on part of a datacenter, so rolling maintenance never resets it.

> **Note:** Placing masters in both datacenters does not fix this. With three masters in each datacenter, losing one datacenter leaves three of six masters, which is not a majority, so no replica is promoted.
>
> The gateway and EDA settings still list all 12 `[redis]` nodes as startup nodes, DC1 first. After a failover they reach the DC2 cluster through the DC2 entries. While DC1 drops packets instead of refusing connections, each new cluster connection can first wait out the connect timeout on every unreachable DC1 node: 1 second per node for the gateway and 10 seconds per node for EDA.

**/opt/aap/aap-dc-state.yml:**

```yaml
---
# Start or stop every AAP service in one datacenter.
#
#   ansible-playbook -i inventory aap-dc-state.yml -e target_dc=dc2 -e aap_state=stopped
#   ansible-playbook -i inventory aap-dc-state.yml -e target_dc=dc2 -e aap_state=started
#
# Optional extra vars:
#   aap_enabled=true|false   enable/disable units at boot (default: true when started)
#   aap_wait_for_api=false   skip the API health wait after starting
#   aap_redis_manage=false   do not touch the Redis cluster (default: keep it inside target_dc)
#   aap_redis_rebuild=true   rebuild the Redis cluster even if it looks healthy
#   redis_cluster_ip=<ip>    (inventory host variable, the installer's own) address a
#                            node uses in the cluster; default is its default IPv4
#   --limit <host>           act on a single node (rolling maintenance)

- name: Validate input
  hosts: localhost
  gather_facts: false
  tasks:
    - name: Require target datacenter and desired state
      ansible.builtin.assert:
        that:
          - target_dc is defined and target_dc in ['dc1', 'dc2']
          - aap_state is defined and aap_state in ['started', 'stopped']
        fail_msg: "Usage: -e target_dc=dc1|dc2 -e aap_state=started|stopped"

- name: Set AAP services to {{ aap_state }} in {{ target_dc }}
  hosts: "{{ target_dc }}"
  gather_facts: true
  gather_subset:
    - min
    - network
  become: false
  vars:
    _enabled: "{{ aap_enabled | default(aap_state == 'started') | bool }}"
  environment:
    XDG_RUNTIME_DIR: "/run/user/{{ ansible_facts['user_uid'] | default('') }}"
  tasks:
    - name: Discover AAP units the installer created on this host
      ansible.builtin.command:
        argv:
          - systemctl
          - --user
          - list-unit-files
          - --type=service
          - --no-legend
          - automation-*
          - receptor.service
          - redis-*
      register: _unit_files
      changed_when: false
      failed_when: _unit_files.rc not in [0, 1]  # rc=1 only means no matches
      check_mode: false                          # also discover during --check runs

    - name: Split Redis units from component units
      ansible.builtin.set_fact:
        _redis_units: "{{ _all_units | select('match', '^redis-') | list }}"
        _app_units: "{{ _all_units | reject('match', '^redis-') | list }}"
      vars:
        _all_units: >-
          {{ _unit_files.stdout_lines | map('split') | map('first')
             | map('regex_replace', '\.service$', '') | list }}

    - name: Fail if no AAP units were found
      ansible.builtin.assert:
        that: (_redis_units + _app_units) | length > 0
        fail_msg: >-
          No AAP user units found for {{ ansible_facts['user_id'] }} on {{ inventory_hostname }}.
          Connect as the AAP install user (ansible_user) and confirm AAP is installed on this node.

    - name: Show the units this host will manage
      ansible.builtin.debug:
        msg: "{{ aap_state }}: {{ (_redis_units + _app_units) | join(', ') }}"

    - name: Record EDA units that are already running
      ansible.builtin.command:
        argv:
          - systemctl
          - --user
          - list-units
          - --type=service
          - --state=active
          - --no-legend
          - --plain
          - automation-eda-*
      register: _eda_active
      changed_when: false
      failed_when: _eda_active.rc not in [0, 1]
      check_mode: false
      when: aap_state == 'started'

    - name: Manage AAP user systemd units
      block:
        - name: Start Redis units before components
          ansible.builtin.systemd_service:
            name: "{{ item }}"
            scope: user
            state: started
            enabled: "{{ _enabled }}"
          loop: "{{ _redis_units }}"
          register: _redis_start
          when: aap_state == 'started'

        # The installer builds ONE Redis cluster across both datacenters, with
        # every master in the first one. That cluster cannot fail over when that
        # datacenter is lost (no master majority), so keep the cluster entirely
        # inside the datacenter being started. Redis holds only cache and queue
        # data (sessions live in the database), so rebuilding it is safe.
        - name: Converge the Redis cluster onto {{ target_dc }}
          when:
            - aap_state == 'started'
            - aap_redis_manage | default(true) | bool
            - redis_mode | default('cluster') == 'cluster'
            - "'redis-tcp' in _redis_units"
            - _redis_dc_hosts | difference(ansible_play_hosts_all) | length == 0
          vars:
            _redis_dc_hosts: "{{ groups['redis'] | intersect(groups[target_dc]) }}"
            _redis_leader: "{{ _redis_dc_hosts | sort | first }}"
            _redis_replicas: "{{ redis_cluster_replicas | default(1) | int }}"
            _redis_port: "{{ redis_port | default(6379) | string }}"
            _redis_cli: >-
              {{ ['podman', 'exec', aap_redis_container | default('redis-tcp'), 'redis-cli',
                  '-h', aap_redis_host | default(routable_hostname | default(ansible_host | default(inventory_hostname))),
                  '-p', _redis_port]
                 + ([] if redis_disable_tls | default(false) | bool else
                    ['--tls', '--cert', '/var/lib/redis/server.crt',
                     '--key', '/var/lib/redis/server.key']) }}
          block:
            - name: Check that this datacenter can hold a cluster of its own
              ansible.builtin.assert:
                that: _redis_dc_hosts | length >= 3 * (_redis_replicas + 1)
                fail_msg: >-
                  {{ target_dc }} has {{ _redis_dc_hosts | length }} [redis] nodes; a cluster with
                  {{ _redis_replicas }} replica(s) per master needs at least {{ 3 * (_redis_replicas + 1) }}.

            - name: Wait for Redis to answer on this node
              ansible.builtin.command:
                argv: "{{ _redis_cli + ['ping'] }}"
              register: _redis_ping
              until: _redis_ping.stdout | default('') | trim == 'PONG'
              retries: 30
              delay: 2
              changed_when: false
              check_mode: false

            - name: Record this node's Redis address
              ansible.builtin.set_fact:
                _redis_ip: "{{ redis_cluster_ip | default(ansible_facts['default_ipv4']['address']) }}"
                # True when this run just started Redis, so any data it holds is stale
                _redis_fresh: "{{ _redis_start.changed | default(false) | bool }}"

            - name: Read the current Redis cluster state from the first node
              when: inventory_hostname == _redis_leader
              block:
                - name: Read cluster info
                  ansible.builtin.command:
                    argv: "{{ _redis_cli + ['cluster', 'info'] }}"
                  register: _redis_info
                  changed_when: false
                  check_mode: false

                - name: Read cluster nodes
                  ansible.builtin.command:
                    argv: "{{ _redis_cli + ['cluster', 'nodes'] }}"
                  register: _redis_nodes
                  changed_when: false
                  check_mode: false

                - name: Decide whether the cluster must be rebuilt
                  ansible.builtin.set_fact:
                    _redis_rebuild: >-
                      {{ (aap_redis_rebuild | default(false) | bool)
                         or (_redis_dc_hosts | map('extract', hostvars, '_redis_fresh') | select | list | length > 0)
                         or 'cluster_state:ok' not in _redis_info.stdout
                         or _members != _wanted }}
                  vars:
                    _members: >-
                      {{ _redis_nodes.stdout_lines | map('split') | map(attribute=1)
                         | map('regex_replace', ':[0-9]+@.*$', '') | sort | list }}
                    _wanted: "{{ _redis_dc_hosts | map('extract', hostvars, '_redis_ip') | sort | list }}"

                - name: Report the Redis decision
                  ansible.builtin.debug:
                    msg: >-
                      {{ 'Rebuilding the Redis cluster inside ' ~ target_dc
                         if _redis_rebuild | bool else
                         'Redis was already running and the cluster is healthy and limited to ' ~ target_dc ~ '; leaving it alone' }}

            - name: Reset Redis on every node in {{ target_dc }}
              when: hostvars[_redis_leader]._redis_rebuild | bool
              block:
                # Replicas refuse FLUSHALL (READONLY), which is fine: CLUSTER RESET
                # HARD empties them. A master refuses CLUSTER RESET while it holds
                # keys, and a running gateway can write one between the two
                # commands, so empty and reset together and retry the pair.
                - name: Empty the node and remove it from any existing cluster
                  ansible.builtin.shell: |
                    {{ _redis_cli | map('quote') | join(' ') }} flushall >/dev/null 2>&1 || true
                    {{ _redis_cli | map('quote') | join(' ') }} cluster reset hard
                  register: _redis_reset
                  until: _redis_reset.rc == 0
                  retries: 5
                  delay: 3
                  changed_when: true

            - name: Create the cluster from the {{ target_dc }} nodes
              when:
                - inventory_hostname == _redis_leader
                - _redis_rebuild | bool
              block:
                - name: Create the Redis cluster
                  ansible.builtin.command:
                    argv: >-
                      {{ _redis_cli + ['--cluster', 'create']
                         + (_redis_dc_hosts | map('extract', hostvars, '_redis_ip')
                            | map('regex_replace', '$', ':' ~ _redis_port) | list)
                         + ['--cluster-replicas', _redis_replicas | string, '--cluster-yes'] }}
                  changed_when: true

            # Every node computes its own view of the cluster, so wait on all of
            # them, not just the one that created it.
            - name: Wait for every node to report the cluster ok
              when: hostvars[_redis_leader]._redis_rebuild | bool
              ansible.builtin.command:
                argv: "{{ _redis_cli + ['cluster', 'info'] }}"
              register: _redis_after
              until: >-
                'cluster_state:ok' in _redis_after.stdout
                and ('cluster_known_nodes:' ~ (_redis_dc_hosts | length)) in _redis_after.stdout
              retries: 30
              delay: 2
              changed_when: false

        - name: Set component units to {{ aap_state }}
          ansible.builtin.systemd_service:
            name: "{{ item }}"
            scope: user
            state: "{{ aap_state }}"
            enabled: "{{ _enabled }}"
          loop: "{{ _app_units }}"

        # The EDA scheduler writes its periodic jobs (activation and project
        # monitoring) into Redis only when it starts, so EDA units that were
        # already running when the cluster was rebuilt lost them. Units this
        # run started came up after the rebuild and need nothing.
        - name: Restart EDA units that were running when Redis was rebuilt
          ansible.builtin.systemd_service:
            name: "{{ item }}"
            scope: user
            state: restarted
          loop: >-
            {{ _eda_active.stdout_lines | default([]) | map('split') | map('first')
               | map('regex_replace', '\.service$', '') | list }}
          when:
            - aap_state == 'started'
            - _redis_leader | length > 0
            - hostvars[_redis_leader]._redis_rebuild | default(false) | bool
          vars:
            _redis_leader: >-
              {{ groups['redis'] | default([]) | intersect(groups[target_dc])
                 | sort | first | default('') }}

        - name: Stop Redis units after components
          ansible.builtin.systemd_service:
            name: "{{ item }}"
            scope: user
            state: stopped
            enabled: "{{ _enabled }}"
          loop: "{{ _redis_units }}"
          when: aap_state == 'stopped'

        # Some containers (for example receptor) exit non-zero on SIGTERM, so
        # systemd marks the unit failed after a normal stop. Clear that state.
        - name: Clear failed state left by stopped container units
          ansible.builtin.command:
            argv: "{{ ['systemctl', '--user', 'reset-failed'] + _app_units + _redis_units }}"
          changed_when: false
          failed_when: false
          when: aap_state == 'stopped'

- name: Wait for AAP APIs in {{ target_dc }}
  hosts: "automationgateway:&{{ target_dc }}"
  gather_facts: false
  tasks:
    - name: Wait for platform gateway and automation controller to answer
      ansible.builtin.uri:
        url: "https://{{ inventory_hostname }}{{ item }}"
        validate_certs: "{{ aap_validate_certs | default(false) }}"
        status_code: 200
      loop:
        - /api/gateway/v1/ping/
        - /api/controller/v2/ping/
      register: _ping
      until: _ping.status == 200
      retries: 60
      delay: 10
      delegate_to: localhost
      when:
        - aap_state == 'started'
        - aap_wait_for_api | default(true) | bool
```

Place DC2 in standby, then converge Redis onto DC1:

```bash
cd /opt/aap

ansible-playbook -i inventory aap-dc-state.yml -e target_dc=dc2 -e aap_state=stopped

# Services in DC1 are already running, so this leaves them alone. It does
# rebuild Redis inside DC1, replacing the installer's 12-node cluster.
ansible-playbook -i inventory aap-dc-state.yml -e target_dc=dc1 -e aap_state=started
```

> **Critical:** Re-run this after every installer run.
>
> Each run of the containerized installer, including upgrades and configuration changes, enables and starts AAP services on all 20 AAP nodes. Immediately afterward, run `aap-dc-state.yml -e target_dc=<standby dc> -e aap_state=stopped` to return the standby datacenter to standby, then `-e target_dc=<active dc> -e aap_state=started`. The installer creates the 12-node Redis cluster only when the first `[redis]` host has no `~/aap/redis/cluster.init` file, so an upgrade normally keeps the cluster you already rebuilt. The second run confirms that, and rebuilds the cluster inside the active datacenter if the installer changed it (for example after a fresh install, or after the first `[redis]` host was reinstalled).

> **Tip:** Keep copies where failover runs.
>
> Copy `inventory` and `aap-dc-state.yml` to `/etc/aap-dr/` on each DC2 PostgreSQL node (the EFM post-promotion script in Step 13 uses them) and on your administrator host. Keep the copies in sync with the installer inventory, ideally from version control.

#### Step 12: Verify AAP database connectivity through the global endpoint

```bash
# From any AAP node (both datacenters), confirm the global name resolves to the DC1 VIP
dig +short pg-rw.example.com
# Expected: 10.1.2.100

# Verify the endpoint reaches a read-write primary (from any host with the psql client)
psql -h pg-rw.example.com -U aap_controller -d awx -c "SELECT pg_is_in_recovery();"
# Expected: f (false - this is the primary)

# Verify DC2 is in standby (run from the administrator host)
ansible dc2 -i inventory -m ansible.builtin.shell \
  -a 'XDG_RUNTIME_DIR=/run/user/$(id -u) systemctl --user list-units "automation-*" "redis-*" receptor.service --state=running --no-legend'
# Expected: no output from any DC2 node
```

</details>

---

### Phase 4: Integration and Automation

**Operational Impact:** Medium -- failover automation configuration

**Duration:** Week 7-8

**Key tasks:** Create EFM post-promotion script that moves the global database endpoint and runs the datacenter state playbook, configure global load balancer, set up monitoring and alerting, create operational runbooks

<details markdown="1">
<summary><strong>View detailed integration and automation steps →</strong></summary>

#### Step 13: Create EFM post-promotion script for AAP activation

**/usr/edb/efm-4.7/bin/efm-orchestrated-failover.sh:**

The script does not hardcode any AAP host or service names. It moves the global database endpoint, waits for DNS to follow, and then calls the datacenter state playbook from Step 11.

```bash
#!/bin/bash
# EFM Post-Promotion Script: move pg-rw to this datacenter and start AAP here
# Arguments (from script.post.promotion): %h %s %a %v

set -euo pipefail

NODE_ADDRESS="$3"
DR_DIR=/etc/aap-dr
PG_RW_NAME=pg-rw.example.com
DNS_WAIT=180

log() { logger -t efm-failover "$*"; echo "$*"; }

# Map the promoted node to its datacenter
case "$NODE_ADDRESS" in
    10.2.2.*) TARGET_DC=dc2; DC_VIP=10.2.2.100 ;;
    10.1.2.*)
        # Local failover inside DC1: EFM moved the DC1 VIP, pg-rw already
        # points at it, and AAP in DC1 reconnects on its own. Nothing to do.
        log "Promotion within DC1 ($NODE_ADDRESS); AAP and pg-rw unchanged"
        exit 0 ;;
    *) log "ERROR: unknown node address $NODE_ADDRESS"; exit 1 ;;
esac

# 1. Point the global read-write endpoint at this datacenter's VIP
log "Updating $PG_RW_NAME to $DC_VIP"
"$DR_DIR/update-pg-rw-dns.sh" "$DC_VIP"

# 2. Wait until DNS returns the new address
for ((i = 0; i < DNS_WAIT; i += 5)); do
    [[ "$(dig +short "$PG_RW_NAME" | tail -n1)" == "$DC_VIP" ]] && break
    sleep 5
done
[[ "$(dig +short "$PG_RW_NAME" | tail -n1)" == "$DC_VIP" ]] || {
    log "ERROR: $PG_RW_NAME does not resolve to $DC_VIP after ${DNS_WAIT}s"; exit 1; }

# 3. Start every AAP service in this datacenter and wait for the APIs
log "Starting AAP in $TARGET_DC"
ansible-playbook -i "$DR_DIR/inventory" "$DR_DIR/aap-dc-state.yml" \
    -e target_dc="$TARGET_DC" -e aap_state=started

log "AAP activated in $TARGET_DC"
log "WARNING: EDA rulebook activations require MANUAL restart via AAP UI or API"
```

**/etc/aap-dr/update-pg-rw-dns.sh** (environment-specific; BIND `nsupdate` example):

```bash
#!/bin/bash
# Usage: update-pg-rw-dns.sh <new VIP>
set -euo pipefail
nsupdate -k /etc/aap-dr/pg-rw.key <<EOF
server ns1.example.com
zone example.com
update delete pg-rw.example.com A
update add pg-rw.example.com 30 A $1
send
EOF
```

Replace the body with your DNS provider's equivalent (Infoblox WAPI, Route53 `change-resource-record-sets`, F5 GTM pool change). If your GSLB health-checks the database and moves `pg-rw` on its own, make this script a no-op and let step 2 of the post-promotion script wait for the GSLB.

Place the post-promotion script on every PostgreSQL node referenced by `script.post.promotion` (on DC1 nodes it exits without action). Then set up the playbook and its dependencies on each DC2 PostgreSQL node:

```bash
sudo dnf -y install ansible-core bind-utils
sudo install -d -m 0750 -o efm -g efm /etc/aap-dr
# Copy inventory, aap-dc-state.yml, update-pg-rw-dns.sh (and any DNS key) into /etc/aap-dr/
sudo chmod +x /usr/edb/efm-4.7/bin/efm-orchestrated-failover.sh /etc/aap-dr/update-pg-rw-dns.sh

# The account EFM runs scripts as needs key-based SSH to every AAP node as the
# AAP install user (ansible_user in the inventory). Test it:
sudo -u efm ansible -i /etc/aap-dr/inventory dc2 -m ansible.builtin.ping
```

#### Step 14: Configure Global Load Balancer

**Critical DNS Configuration:**

- **TTL recommendation:** 30-60 seconds for the GLB record
  - Lower TTL (30s) = faster client failover, higher DNS query load
  - Higher TTL (60s) = reduced DNS queries, slower client convergence after failover
- **User-facing RTO calculation:** Platform failover time (4 min) + DNS TTL (30-60s) = ~5 minutes total
- **Health check interval:** 10 seconds with 2 consecutive failures before marking unhealthy
- **Health check timeout:** 5 seconds
- **Global database endpoint:** keep the `pg-rw.example.com` TTL at 30 seconds. AAP services in the failover datacenter start only after that record resolves to the new VIP, so its TTL adds directly to platform RTO.

Example Route53 configuration:

```json
{
  "HostedZoneId": "Z1234567890ABC",
  "ChangeBatch": {
    "Changes": [
      {
        "Action": "CREATE",
        "ResourceRecordSet": {
          "Name": "aap.example.com",
          "Type": "A",
          "TTL": 60,
          "SetIdentifier": "DC1-Primary",
          "Failover": "PRIMARY",
          "HealthCheckId": "health-check-dc1",
          "ResourceRecords": [{"Value": "10.1.1.100"}]
        }
      },
      {
        "Action": "CREATE",
        "ResourceRecordSet": {
          "Name": "aap.example.com",
          "Type": "A",
          "TTL": 60,
          "SetIdentifier": "DC2-Secondary",
          "Failover": "SECONDARY",
          "HealthCheckId": "health-check-dc2",
          "ResourceRecords": [{"Value": "10.2.1.100"}]
        }
      }
    ]
  }
}
```

**Health check configuration:**

```json
{
  "Type": "HTTPS",
  "ResourcePath": "/api/gateway/v1/ping/",
  "FullyQualifiedDomainName": "aap-dc1.example.com",
  "Port": 443,
  "RequestInterval": 10,
  "FailureThreshold": 2,
  "MeasureLatency": true
}
```

> **Important:** DNS TTL directly affects client failover timing.
>
> A 60-second TTL means clients may continue attempting to reach DC1 for up to 60 seconds after GLB has switched to DC2. For mission-critical deployments, consider 30-second TTL or client-side connection retry logic.

#### Step 15: Set up monitoring and alerting

**Prometheus alert rules:**

```yaml
# /etc/prometheus/alert-rules.yml

groups:
  - name: aap_alerts
    interval: 30s
    rules:
      - alert: AAPAPIDown
        expr: probe_success{job="aap-api"} == 0
        for: 3m
        labels:
          severity: critical
        annotations:
          summary: "AAP API is down on {{ $labels.instance }}"

      - alert: PostgreSQLReplicationLagHigh
        expr: pg_replication_lag_seconds > 30
        for: 2m
        labels:
          severity: warning
        annotations:
          summary: "High replication lag on {{ $labels.instance }}"

      - alert: PostgreSQLReplicationStopped
        expr: pg_replication_is_replica == 1 and pg_replication_lag_seconds == -1
        for: 1m
        labels:
          severity: critical
        annotations:
          summary: "Replication stopped on {{ $labels.instance }}"
```

</details>

---

### Phase 5: Testing and Validation

**Operational Impact:** High during failover tests -- production traffic should be drained before testing

**Duration:** Week 9-10

**Key tasks:** Test local database failover, test cross-datacenter failover, test AAP failover activation, test failback procedure, measure and validate RTO/RPO targets

<details markdown="1">
<summary><strong>View detailed testing and validation steps →</strong></summary>

#### Step 16: Test local database failover (within DC1)

```bash
# Simulate primary failure
ssh pg-dc1-1 "sudo systemctl stop edb-as-16"

# EFM should automatically promote pg-dc1-2
# Monitor with:
/usr/edb/efm-4.7/bin/efm cluster-status efm

# Verify VIP moved
ping 10.1.2.100

# Verify new primary
psql -h 10.1.2.100 -U postgres -c "SELECT pg_is_in_recovery();"
# Expected: f (false)

# Verify the global endpoint did not move and AAP is still healthy
dig +short pg-rw.example.com
# Expected: 10.1.2.100
grep efm-failover /var/log/messages | tail -n1
# Expected: "Promotion within DC1 (...); AAP and pg-rw unchanged"
curl -k https://aap.example.com/api/gateway/v1/ping/
```

#### Step 17: Test cross-datacenter failover (DC1 → DC2)

Run from the administrator host, in the directory holding `inventory` and `aap-dc-state.yml`:

```bash
# 1. Stop (and disable) AAP in DC1
ansible-playbook -i inventory aap-dc-state.yml -e target_dc=dc1 -e aap_state=stopped

# 2. Promote DC2 database to primary
ssh pg-dc2-1 "sudo -u enterprisedb /usr/edb/as16/bin/pg_ctl promote -D /var/lib/edb/as16/data"

# 3. Run the post-promotion script by hand. pg_ctl promote bypasses EFM, so
#    EFM does not call it. It moves pg-rw and starts AAP in DC2.
ssh pg-dc2-1 "sudo -u efm /usr/edb/efm-4.7/bin/efm-orchestrated-failover.sh efm primary 10.2.2.21 10.2.2.100"

# 4. Verify
dig +short pg-rw.example.com
# Expected: 10.2.2.100
curl -k https://gateway1-dc2.example.com/api/gateway/v1/ping/
```

To test the fully automated path instead, let EFM perform the promotion (for example `efm promote` on the DC2 cluster) and watch `grep efm-failover /var/log/messages` on pg-dc2-1.

Then run a job template and confirm it executes on `exec1-dc2` or `exec2-dc2`.

> **Warning:** Check execution capacity after failover.
>
> The installer registers the execution nodes of both datacenters in the same `default` instance group, and each controller peers with every execution node. After failover, the stopped DC1 execution nodes show as unavailable in the Instances page, which is expected. Confirm that jobs are scheduled only on the DC2 nodes and do not queue waiting for DC1. If you see queued jobs, use dedicated instance groups per datacenter and point your job templates at the active one. This guide has not tested that scenario, so verify it during this test.

#### Step 18: Test failback procedure (DC2 → DC1)

See [Validation](#validation) section for complete failback procedure.

#### Step 19: Measure RTO/RPO

Document actual failover times:

- Database promotion: ~15 seconds
- AAP startup: ~3 minutes
- GLB detection: ~30 seconds
- **Total RTO:** ~240 seconds (under 5-minute target)

</details>

---

### Phase 6: Production Cutover

**Operational Impact:** High -- production migration

**Duration:** Week 11-12

**Key tasks:** Final configuration review, production data migration, user acceptance testing, go-live planning

#### Step 20: Final configuration review

- Security hardening (TLS, firewall rules, credential rotation)
- RBAC configuration in automation controller
- Backup validation (test restore from Barman)
- Documentation review (runbooks, escalation procedures)

#### Step 21: Production data migration

- Export automation controller data from existing deployment
- Import to new multi-DC deployment
- Validate projects, inventories, credentials, job templates

#### Step 22: User acceptance testing

- Execute critical job templates
- Verify workflow templates
- Test EDA rulebook activations
- Validate RBAC policies

#### Step 23: Go-live

- Update DNS to point to Global Load Balancer
- Monitor health checks and replication lag
- Execute daily health check runbook (see [Operational Runbook](#operational-runbook))

---

## Validation

### Per-Stage Validation Checklist

| Stage | What to Verify | Success Indicator |
|-------|---------------|-------------------|
| **Infrastructure** | All VMs provisioned and accessible | SSH connectivity from provisioning host |
| **Network** | Firewall rules configured | `nc -zv <ip> <port>` succeeds for all required ports |
| **PostgreSQL Primary** | Database service running | `systemctl status edb-as-16` shows active |
| **AAP Databases** | Four databases created | `psql -l` shows awx, automationhub, automationedacontroller, automationgateway |
| **Local Replication** | Standbys replicating from primary | `SELECT * FROM pg_stat_replication;` shows pg-dc1-2, pg-dc1-3 |
| **Cross-DC Replication** | DC2 replicating from DC1 | `SELECT * FROM pg_stat_replication;` shows pg-dc2-1 |
| **EFM Cluster** | Cluster status healthy | `/usr/edb/efm-4.7/bin/efm cluster-status efm` shows all nodes |
| **VIP** | Virtual IP assigned to primary | `ping 10.1.2.100` resolves to pg-dc1-1 |
| **Global DB Endpoint** | `pg-rw` follows the primary | `dig +short pg-rw.example.com` returns `10.1.2.100` from every AAP node |
| **AAP DC1** | Services running | `podman ps` shows all containers on all DC1 AAP nodes |
| **AAP DC2** | Services stopped and disabled | `aap-dc-state.yml -e target_dc=dc2 -e aap_state=stopped` reports no changes; `podman ps` shows no containers on DC2 AAP nodes |
| **Execution Nodes** | Job capacity available in the active DC | In the platform UI under Automation Execution, Infrastructure, Instances, the active datacenter's `exec1` and `exec2` show Ready |
| **Redis** | One healthy cluster, inside the active datacenter | `podman exec redis-tcp redis-cli --tls --cert /var/lib/redis/server.crt --key /var/lib/redis/server.key cluster info` shows `cluster_state:ok` and `cluster_known_nodes:6` on every active-datacenter node |
| **Database Connectivity** | AAP can reach the primary | `psql -h pg-rw.example.com -U aap_controller -d awx -c "SELECT pg_is_in_recovery();"` returns `f` |
| **AAP API** | AAP API responding | `curl -k https://aap.example.com/api/gateway/v1/ping/` returns 200 |
| **Local Failover** | EFM promotes local standby | Stop pg-dc1-1; pg-dc1-2 becomes primary within 60s |
| **Cross-DC Failover** | EFM promotes DC2, moves `pg-rw`, and starts AAP | Promote pg-dc2-1; `pg-rw` resolves to `10.2.2.100` and AAP starts in DC2 within 5 minutes |
| **GLB Routing** | Traffic redirects to DC2 | `curl https://aap.example.com` resolves to DC2 after failover |

### Health Check Commands

**Database health check:**

```bash
#!/bin/bash
# /usr/local/bin/check-postgres-health.sh

PG_HOST="${1:-localhost}"
PG_PORT="${2:-5432}"

if ! pg_isready -h "$PG_HOST" -p "$PG_PORT" -U postgres; then
    echo "CRITICAL: PostgreSQL not accepting connections"
    exit 2
fi

IS_REPLICA=$(psql -h "$PG_HOST" -p "$PG_PORT" -U postgres -t -c "SELECT pg_is_in_recovery();")
if [ "$IS_REPLICA" = " t" ]; then
    LAG=$(psql -h "$PG_HOST" -p "$PG_PORT" -U postgres -t -c \
        "SELECT EXTRACT(EPOCH FROM (now() - pg_last_xact_replay_timestamp()));")
    if (( $(echo "$LAG > 60" | bc -l) )); then
        echo "CRITICAL: Replication lag is ${LAG}s"
        exit 2
    fi
fi

echo "OK: PostgreSQL healthy"
exit 0
```

**AAP health check:**

```bash
#!/bin/bash
# /usr/local/bin/check-aap-health.sh

AAP_URL="${1:-https://localhost}"
HTTP_CODE=$(curl -k -s -o /dev/null -w "%{http_code}" --max-time 10 "$AAP_URL/api/gateway/v1/ping/")

if [ "$HTTP_CODE" = "200" ]; then
    echo "OK: AAP API responding"
    exit 0
else
    echo "CRITICAL: AAP API returned HTTP $HTTP_CODE"
    exit 2
fi
```

### Failback Procedure (DC2 → DC1)

**When to use:** After DC1 infrastructure is restored and you want to return to normal Active-Passive configuration (DC1 active, DC2 standby)

<details markdown="1">
<summary><strong>View detailed failback procedure →</strong></summary>

```bash
# 1. Rebuild DC1 as standby of DC2
ssh pg-dc1-1 "sudo systemctl stop edb-as-16"
ssh pg-dc1-1 "sudo -u enterprisedb rm -rf /var/lib/edb/as16/data/*"
ssh pg-dc1-1 "sudo -u enterprisedb pg_basebackup -h pg-dc2-1 -U replicator \
    -D /var/lib/edb/as16/data -P -Xs -R --slot=pg_dc1_1_slot"

# 2. Start DC1 as standby
ssh pg-dc1-1 "sudo systemctl start edb-as-16"

# 3. Verify replication DC2→DC1
ssh pg-dc2-1 "psql -U postgres -c \"SELECT * FROM pg_stat_replication;\""

# 4. Wait for minimal replication lag (< 5 seconds)

# 5. Stop (and disable) AAP in DC2 -- run from the administrator host
ansible-playbook -i inventory aap-dc-state.yml -e target_dc=dc2 -e aap_state=stopped

# 6. Promote DC1 back to primary
ssh pg-dc1-1 "sudo -u enterprisedb /usr/edb/as16/bin/pg_ctl promote -D /var/lib/edb/as16/data"

# 7. Point the global endpoint back at the DC1 VIP and confirm
ssh pg-dc2-1 "sudo -u efm /etc/aap-dr/update-pg-rw-dns.sh 10.1.2.100"
dig +short pg-rw.example.com
# Expected: 10.1.2.100 (wait for the 30s TTL if needed)

# 8. Configure DC2 as standby again
ssh pg-dc2-1 "sudo systemctl stop edb-as-16"
ssh pg-dc2-1 "sudo -u enterprisedb rm -rf /var/lib/edb/as16/data/*"
ssh pg-dc2-1 "sudo -u enterprisedb pg_basebackup -h pg-dc1-1 -U replicator \
    -D /var/lib/edb/as16/data -P -Xs -R --slot=pg_dc2_1_slot"
ssh pg-dc2-1 "sudo systemctl start edb-as-16"

# 9. Start (and enable) AAP in DC1; the playbook waits for the APIs
ansible-playbook -i inventory aap-dc-state.yml -e target_dc=dc1 -e aap_state=started

# 10. Update Global Load Balancer back to DC1

# 11. Verify normal operations
curl -k https://aap.example.com/api/gateway/v1/ping/
```

</details>

### Troubleshooting

| Symptom | Likely Cause | Fix |
|---------|-------------|-----|
| Replication lag increasing | WAN bandwidth saturated or high latency | Verify network connectivity; check `pg_stat_replication` for `write_lag`, `flush_lag`, `replay_lag` |
| EFM failover does not trigger | `auto.failover=false` or insufficient quorum | Verify EFM properties; ensure majority of nodes can communicate |
| AAP containers fail to start in DC2 | `pg-rw` still resolves to the old VIP, or the database is still in recovery | Check `dig +short pg-rw.example.com` from a DC2 AAP node; test with `psql -h pg-rw.example.com -U aap_controller -d awx -c "SELECT pg_is_in_recovery();"` (expect `f`) |
| Post-promotion script exits with "does not resolve" | DNS update failed or TTL longer than `DNS_WAIT` | Run `/etc/aap-dr/update-pg-rw-dns.sh <VIP>` by hand and check the DNS server logs; lower the `pg-rw` TTL or raise `DNS_WAIT` |
| Gateway logs `Primary cache unavailable, switching to fallback cache`, is slower after failover, or EDA cannot start, stop or monitor rulebook activations | Redis cluster still spans both datacenters or has no masters, so the gateway is running on its local fallback cache and EDA has no task queue | Run `aap-dc-state.yml -e target_dc=<active dc> -e aap_state=started -e aap_redis_rebuild=true`; check `cluster info` on each Redis node. The gateway switches back on its own once Redis is healthy |
| DC2 services running after an upgrade or installer re-run | The containerized installer enables and starts services on every node | Run `aap-dc-state.yml -e target_dc=dc2 -e aap_state=stopped` after every installer run |
| `Failed to connect to bus` from the playbook | Lingering not enabled for the install user | Run `loginctl enable-linger <install_user>` on the affected AAP node |
| Playbook fails with "No AAP user units found" | Connected as a different user than the one that ran the installer | Set `ansible_user` in the inventory to the AAP install user; AAP units are per-user systemd units |
| Cross-DC replication stopped | Replication slot removed or network partition | Recreate replication slot; verify VPN/Direct Connect connectivity |
| Post-promotion script timeout | SSH keys not configured or AAP startup slow | As the EFM script account, run `ansible -i /etc/aap-dr/inventory dc2 -m ansible.builtin.ping`; increase `script.timeout` in EFM properties |

---

## Operational Runbook

### Daily Health Check

```bash
#!/bin/bash
# /usr/local/bin/daily-health-check.sh

echo "Checking AAP DC1..."
/usr/local/bin/check-aap-health.sh https://10.1.1.11

echo "Checking PostgreSQL primary through the global endpoint..."
/usr/local/bin/check-postgres-health.sh pg-rw.example.com
dig +short pg-rw.example.com   # Expected: 10.1.2.100 during normal operations

echo "Checking DC2 AAP services are still in standby (check mode, changes nothing)..."
cd /opt/aap
ansible-playbook -i inventory aap-dc-state.yml -e target_dc=dc2 -e aap_state=stopped --check
# Expected: changed=0 on every DC2 host

echo "Checking PostgreSQL DC2 replication..."
ssh pg-dc1-1 "psql -U postgres -c \"SELECT application_name, state, sync_state, write_lag, flush_lag, replay_lag FROM pg_stat_replication WHERE application_name='pg-dc2-1';\""

echo "Checking EFM cluster status..."
/usr/edb/efm-4.7/bin/efm cluster-status efm
```

### Emergency Failover to DC2

Use this when EFM did not fail over automatically (for example with `auto.failover=false` at the Walk maturity level). Run from the administrator host:

```bash
cd /opt/aap

# 1. Stop (and disable) AAP in DC1. If DC1 is down, unreachable hosts are
#    expected; confirm they are really down before continuing.
ansible-playbook -i inventory aap-dc-state.yml -e target_dc=dc1 -e aap_state=stopped

# 2. Promote DC2 database
ssh pg-dc2-1 "sudo -u enterprisedb /usr/edb/as16/bin/pg_ctl promote -D /var/lib/edb/as16/data"

# 3. Move pg-rw to the DC2 VIP and start AAP in DC2 (same script EFM runs)
ssh pg-dc2-1 "sudo -u efm /usr/edb/efm-4.7/bin/efm-orchestrated-failover.sh efm primary 10.2.2.21 10.2.2.100"

# 4. Update Global Load Balancer to route to DC2 (if it did not follow health checks)

# 5. CRITICAL: Manually restart EDA activations (see below)
```

> **Warning:** Never run both datacenters at once.
>
> With every node pointed at `pg-rw`, starting AAP in DC2 while DC1 is still running makes both sites write to the same database. Always complete step 1 (or confirm that DC1 is down) before step 3.

> **Warning:** Keep a failed datacenter fenced until it is stopped.
>
> The installer enables every AAP unit and enables lingering for the install user, so a DC1 node that reboots after an outage starts its AAP services on its own. You cannot disable those units while DC1 is down, because the stop play cannot reach it. A DC1 that comes back this way is not a data risk, because both datacenters use the same database, but it breaks the active-passive design: EDA workers can resume or restart rulebook activations that you already restarted in DC2, which can process events twice; the global load balancer can send users back to DC1 because its health check passes again; and DC1 controllers and execution nodes can pick up jobs. Keep the DC1 nodes powered off or network-isolated until you can run `aap-dc-state.yml -e target_dc=dc1 -e aap_state=stopped` against them.

### Post-Failover EDA Activation Restart

**EDA rulebook activations do NOT automatically restart after failover.** You must manually restart each activation:

```bash
# Option 1: Via AAP UI
# 1. Log in to https://aap.example.com
# 2. Navigate to Event-Driven Ansible → Rulebook Activations
# 3. For each activation that is not Running (for example "Workers offline"
#    or "Stopped"), click "Restart"

# Option 2: Via API (through the platform gateway)
AAP_TOKEN="<your_token>"
AAP_URL="https://aap.example.com"

# List all activations and their status
curl -k -H "Authorization: Bearer ${AAP_TOKEN}" \
  "${AAP_URL}/api/eda/v1/activations/" | jq '.results[] | {id, name, is_enabled, status}'

# Restart specific activation by ID
ACTIVATION_ID=42
curl -k -X POST -H "Authorization: Bearer ${AAP_TOKEN}" \
  "${AAP_URL}/api/eda/v1/activations/${ACTIVATION_ID}/restart/"

# An activation whose status is "workers offline" (its DC1 worker node is gone)
# is refused with 409 Conflict unless you force the restart
curl -k -X POST -H "Authorization: Bearer ${AAP_TOKEN}" \
  "${AAP_URL}/api/eda/v1/activations/${ACTIVATION_ID}/restart/?force=true"
```

> **Warning:** Only force-restart after DC1 is confirmed down.
>
> After a cross-datacenter failover, activations that were running on DC1 show `workers offline`, and a plain restart returns `409 Conflict`. The refusal exists because a restart can leave an orphaned container running on the old worker node. Confirm that the DC1 EDA nodes are stopped or unreachable, then restart with `?force=true`.

**Why manual restart is required:** EDA activations maintain stateful connections to event sources (webhooks, Kafka topics, etc.). Automated restart during failover could cause duplicate event processing or message loss. Manual verification ensures event source connectivity and state consistency before resuming.


### Rolling Restart of AAP Component

```bash
# Example: restart controller1-dc1 for patching

# 1. Drain jobs
# (Manual via AAP UI or API)

# 2. Stop services on that node only (the playbook works out which units)
ansible-playbook -i inventory aap-dc-state.yml -e target_dc=dc1 -e aap_state=stopped \
  --limit controller1-dc1.example.com

# 3. Perform maintenance
ssh controller1-dc1 "sudo dnf update -y && sudo reboot"

# 4. Start (and re-enable) services on that node
ansible-playbook -i inventory aap-dc-state.yml -e target_dc=dc1 -e aap_state=started \
  --limit controller1-dc1.example.com

# 5. Verify health through the platform gateway
curl -k https://aap.example.com/api/controller/v2/ping/
```

---

## Maturity Path

| Maturity | Description | What to Build |
|----------|-------------|---------------|
| **Crawl** | Single-datacenter AAP with local HA via EFM; manual failover procedures documented and tested quarterly | Deploy AAP 2.6 Container Enterprise Topology with 3-node PostgreSQL cluster and EFM in one datacenter; document manual backup/restore procedures; test restore from Barman quarterly |
| **Walk** | Multi-datacenter with manual failover procedures; cross-DC replication active; DR drills every 6 months | Deploy this full architecture; disable `auto.failover` in EFM; execute manual failover procedure during scheduled maintenance windows; measure and document actual RTO/RPO |
| **Run** | Automated failover with < 5-minute RTO; EFM orchestrates database promotion and AAP activation; continuous monitoring with alerting on replication lag and cluster health | Enable `auto.failover=true` in EFM; deploy Prometheus/Grafana with alert rules; integrate post-promotion script with ITSM/Slack for automated incident creation; quarterly DR drills with business stakeholders observing |

---

## Summary

By implementing this multi-datacenter Active-Passive DR architecture, you have deployed mission-critical Ansible Automation Platform with guaranteed automation continuity:

- **RTO < 5 minutes** -- automated failover via EFM eliminates manual intervention during datacenter failures
- **RPO < 5 seconds** -- streaming replication protects against data loss for mission-critical automation workflows
- **Tested building blocks** -- based on Red Hat's Container Enterprise Topology extended to multi-datacenter configuration
- **Complete operational runbook** -- daily health checks, emergency failover procedures, and failback validation commands
- **Automated orchestration** -- EFM post-promotion script moves the global database endpoint and runs an Ansible playbook that activates AAP in the surviving datacenter without operator intervention
- **Inventory-driven operations** -- `dc1` and `dc2` inventory groups tell one playbook which nodes to act on, and it discovers the AAP services on each node, for installs, upgrades, failover, failback, and maintenance

**Infrastructure scale:**

- **28 VMs total** (14 per datacenter)
- **74 vCPU, 296GB RAM per datacenter**
- **Conforms to Red Hat AAP 2.6 Container Enterprise Topology** for single-datacenter design
- **Extends with multi-datacenter Active-Passive DR** for mission-critical use cases

---

This architecture ensures automation availability for workflows that cannot tolerate downtime -- network orchestration, security compliance enforcement, multi-cloud deployments, and automated incident response.

---

## Next Steps

| | |
|---|---|
| <a target="_blank" href="https://www.redhat.com/en/technologies/management/ansible/trial"><strong>Try Ansible Automation Platform</strong></a> | Start a free 60-day trial and build your first automation workflows |
| <a target="_blank" href="https://www.redhat.com/en/services/consulting"><strong>Red Hat Consulting</strong></a> | Work with Red Hat experts to design, implement, and scale your automation infrastructure |
| <a target="_blank" href="https://www.redhat.com/en/services/training-and-certification"><strong>Training and Certification</strong></a> | Build team skills with hands-on courses and industry-recognized certifications |

---

**Document Version:** 1.3
**Last Review:** 2026-12-04
**Based On:** AAP Containerized Multi-Datacenter DR Architecture v2.0 (2026-03-31)

{% endraw %}
