---
title: PQC Discovery: Crypto Agility Automated
tags: [ansible, pqc, cryptography, crypto-agility, security, rhel, solution-guide]
---

{% raw %}

<div class="guide-header">

<h1>PQC Discovery: Crypto Agility Automated</h1>

<span class="guide-type-badge guide-type-badge--solution"><i class="fas fa-check-circle" aria-hidden="true"></i> Solution Guide</span>

</div>

<!-- tags: ansible, pqc, cryptography, crypto-agility, security, rhel, solution-guide -->

<div class="guide-hero-callout guide-hero-partner guide-hero-partner--rhel" role="img" aria-label="Ansible Automation Platform and Red Hat Enterprise Linux">
  <img src="assets/images/logos/aap-ansible-icon.png" alt="" class="guide-hero-callout__icon" width="36" height="36">
  <span class="guide-hero-partner__plus" aria-hidden="true">+</span>
  <span class="guide-hero-partner__partner card-partner-logo-set card-partner-logo-set--rhel">
    <img src="assets/images/logos/rhel-logo.png" alt="Red Hat Enterprise Linux" class="card-partner-logo card-partner-logo--light">
    <img src="assets/images/logos/rhel-logo-dark.png" alt="" class="card-partner-logo card-partner-logo--dark" aria-hidden="true">
  </span>
</div>

## Overview

Crypto agility is the ability to change algorithms across a fleet without rewriting each application. That ability is lost when every nginx and sshd configuration carries its own algorithm list, and when nobody can show which hosts still use classical public-key cryptography. Recorded traffic can be kept now and read later. This guide uses Ansible Automation Platform to find where the fleet is stuck, judge each host against the policy for its inventory group, and move the RHEL crypto-policy in one checked change.

<div class="guide-outcome">
<strong>Outcome:</strong> One scheduled discovery job writes a Cryptography Bill of Materials (CBOM) and a verdict per host. A later job changes the system crypto-policy and restarts <code>sshd</code>. Application algorithm lines are left untouched on hosts that already follow that policy, so the next algorithm change is still one policy change.
</div>

**Business value**

- Treat cryptographic change as an inventory operation you can run again, not a one-time migration project.
- Keep a human review in front of the first policy change. Dry-run is the default path in this guide.
- Show which inventory group, and therefore which bar, a host was judged against.

**Technical value**

- Read certificates, SSH, TLS listeners, and the system crypto-policy without changing the host.
- Judge one CBOM with more than one profile. The inventory group selects the scope.
- On RHEL, `update-crypto-policies` stays the single control. Do not pin nginx or sshd algorithms over that policy.

> **Warning:** The automation content in this guide is the `pqc.ansible` collection, an unsupported demonstration. It is not a Red Hat product, it does not ship in Ansible Automation Platform, and Red Hat Support does not cover it. Validate every host yourself.

## Table of Contents

- [Background](#background)
- [Solution](#solution)
- [Prerequisites](#prerequisites)
- [PQC discovery workflow](#pqc-discovery-workflow)
- [Solution Walkthrough](#solution-walkthrough)
- [Validation](#validation)
- [Maturity Path](#maturity-path)
- [Summary](#summary)
- [Next Steps](#next-steps)

## Background

Crypto agility fails in two places. The first is visibility: operators cannot change what they cannot name. The second is control: an algorithm pinned in an application configuration no longer follows the system policy, so the next change means editing that application again.

A cryptographically relevant quantum computer is not a date this guide will predict. The pressure on agility is already here. Sessions and certificates that still use classical public-key algorithms can be recorded now. NIST has standardized ML-KEM for key establishment and ML-DSA and SLH-DSA for signatures. The move is a multi-year program, and the standards do not share one bar. A hybrid key agreement can satisfy one profile and fail another. CNSA 2.0 rejects ML-KEM-768. A negotiated hybrid group is not a post-quantum certificate, and it is not a FIPS 140 validation claim. An agile fleet can adopt the next required algorithm by changing policy and rescanning, which is why this guide refuses to hard-code algorithm lists into nginx and sshd on RHEL.

RHEL already has the control. `update-crypto-policies` configures the libraries used for TLS, IPsec, DNSSEC, Kerberos, and OpenSSH. An application algorithm line leaves that policy. RHEL 10.1 and later already prefer a hybrid ML-KEM group for TLS and SSH. RHEL 9.7 and later opt in with `DEFAULT:PQ`. On RHEL 9.7 that subpolicy covers hybrid TLS only. OpenSSH ML-KEM through the subpolicy starts in RHEL 9.8. RHEL 8 and RHEL 9.6 and earlier have no such policy. Processes started after the change pick it up, so a long-running service still needs a restart.

## Solution

Ansible Automation Platform runs two jobs against the same inventory. The first job finds where crypto agility is blocked: classical algorithms, a `NO-PQ` policy, and application lines that have left the system policy. The second job moves the policy only after a dry-run review.

- **Ansible Automation Platform** holds the inventory, the machine credential, RBAC, the survey, and the job history. The same inventory can change the policy again when the bar moves.
- **Red Hat Enterprise Linux** supplies the agile control. The crypto-policy covers TLS and OpenSSH so each application does not carry its own algorithm list.
- **[pqc.ansible](https://github.com/ansible-tmm/pqc.ansible)** is the unsupported demonstration content. `playbooks/discover_and_qualify.yml` writes one CycloneDX 1.6 CBOM per host and a fleet report. `playbooks/remediate_framework.yml` applies one profile. `playbooks/remediate.yml` sets the crypto-policy and, only where crypto-policies are absent, an SSH or nginx algorithm list.

### Who Benefits

| Persona | Challenge | What They Gain |
|---------|-----------|----------------|
| IT Ops Engineer / SRE | Algorithm lists copied into every service, and a change that can drop SSH | One policy change, a dry-run, and a failed `sshd -t` or `nginx -t` that removes the drop-in |
| Automation Architect | The next standard will not match the algorithm pinned last year | Inventory groups as scope, and one CBOM that can be judged again when the milestone changes |
| IT Manager / Director | A migration story with no proof the fleet can change again | A published report, a job record, and certificates called out as the part this guide cannot rotate yet |

**Recommended demos and self-paced labs**

- [Ansible self-paced labs](https://www.redhat.com/en/interactive-labs/ansible)
- Worked example and source: [pqc.ansible](https://github.com/ansible-tmm/pqc.ansible)

There is no supported lab for this collection. Treat a local run as a demonstration, and keep the first remediation launch in dry-run.

## Prerequisites

### Ansible Automation Platform

**Red Hat Ansible Automation Platform 2.5 or newer.** The collection requires Ansible 2.16 or newer. Use one job for discovery so the CBOM, the verdicts, and the published report come from the same run. On Automation Controller the execution-node copy under `/tmp/pqc-reports` does not outlive the job. Set `pqc_report_host` to an inventory host that will serve the report.

### Featured Ansible Content Collections

`pqc.ansible` is not published on Automation Hub. Install it from Git. `galaxy.yml` on `main` declares no dependencies. Installing the collection does not install another collection. `playbooks/discover_and_qualify.yml` and `playbooks/remediate_framework.yml` use `ansible.builtin` and this collection.

`ee/requirements.yml` is the execution environment for discovery, the verdict, and the crypto-policy change.

| Collection | Type | When this guide needs it |
|-----------|------|--------------------------|
| [pqc.ansible](https://github.com/ansible-tmm/pqc.ansible) | Unsupported demonstration | Always. Discovery, the CBOM, the verdict, and the checked change |
| [ansible.posix](https://console.redhat.com/ansible/automation-hub/repo/published/ansible/posix/) | Certified | The report host opens port 8080 with `ansible.posix.firewalld`. Remove this row when `pqc_report_host` is empty |

`ee/requirements-optional.yml` is a catalog. Copy one row into `ee/requirements.yml` for the feature you turn on. Copying the whole file installs every row. This guide leaves those features off.

| Collection | Type | When this guide needs it |
|-----------|------|--------------------------|
| [community.crypto](https://console.redhat.com/ansible/automation-hub/repo/published/community/crypto/) | Community | Copy this row only when `pqc_collect_nginx_certs` is true. Leave that variable false. System certificates are read with OpenSSL |
| [ansible.windows](https://console.redhat.com/ansible/automation-hub/repo/published/ansible/windows/) | Certified | Copy this row for the Windows read-only role, and install `pywinrm`. `playbooks/discover_and_qualify.yml` does not call that role |
| [community.hashi_vault](https://console.redhat.com/ansible/automation-hub/repo/published/community/hashi_vault/) | Community | Copy this row for Vault roles, and install `hvac`. This guide does not run those roles |
| [community.general](https://console.redhat.com/ansible/automation-hub/repo/published/community/general/) | Community | Copy this row for the Vault install path. This guide does not run that path |

Do not infer certification from the `pqc` namespace. The GitHub README is the contract for what the demonstration will and will not change.

Build the execution environment from `ee/execution-environment.yml`. That file installs the collections in `ee/requirements.yml`. On `main`, that requirements file already sets the `pqc.ansible` source to `https://github.com/ansible-tmm/pqc.ansible.git` and leaves `version` at `main`. Keep both. `ansible.posix` is included for the report host. Remove that row when `pqc_report_host` stays empty.

```yaml
---
collections:
  - name: pqc.ansible
    source: https://github.com/ansible-tmm/pqc.ansible.git
    type: git
    version: main
  - name: ansible.posix
    version: ">=1.5.0"
```

```bash
ansible-builder build -f ee/execution-environment.yml -t pqc-ansible-ee:latest -v3
```

Point the job templates at `pqc-ansible-ee:latest`. A project sync does not install these collections into the default execution environment.

### External Systems

| System | Required | Examples |
|--------|----------|----------|
| RHEL inventory | Yes | RHEL 8, 9, or 10. RHEL 8 and RHEL 9.6 and earlier have no PQ crypto-policy |
| Report host | Optional | An inventory host that can run nginx and is not itself scanned |
| Windows hosts | Optional | WinRM for a read-only Schannel, OpenSSH, and certificate-store scan. No Windows change role |
| HashiCorp Vault | No | Leave it out of this workflow. Issuance in the collection is classical |

> **Warning:** Dedicate the report host.
>
> The report role installs nginx, replaces `/etc/nginx/nginx.conf`, and adds a site on port 8080. A server block that lived in the main nginx file is removed. Files already in `/etc/nginx/conf.d/` stay.

**Cost and resource notes.** No GPU, paid API, or extra subscription is required beyond Ansible Automation Platform and the RHEL systems you already operate. Discovery is a short SSH job. Budget a change window when you later restart `sshd`. `httpd`, `nginx`, and any other long-running consumer of the crypto-policy still need their own restart. The role does not reboot the host.

**Operational impact**

| Step | Impact | What changes |
|------|--------|----------------|
| Discovery | **None** | Reads the scanned hosts. Writes the report on the execution node, and on the report host when you set one |
| Remediation dry-run | **None** | Assesses the crypto-policy, SSH, and nginx. Does not write |
| Apply on RHEL | **Medium** | Sets the crypto-policy and restarts `sshd` only |
| Apply where crypto-policies are absent | **Medium** | Writes an SSH drop-in or an nginx snippet, then runs `sshd -t` or `nginx -t` |
| FIPS hosts | **High** if you opt in | Skipped unless `remediate_crypto_allow_fips` is true. That opt-in is not a FIPS 140 validation claim |

### Credentials and RBAC

Use a Machine credential with privilege escalation. The discovery job needs it to read system paths. The change job needs it to write policy and restart `sshd`.

> **RBAC:** Split the two templates.
>
> Grant `Execute` on the discovery template to the team that reviews exposure. Grant `Execute` on the remediation template only to the team allowed to change crypto-policy during a window. Keep `Admin` on the templates with the automation architects.

## PQC discovery workflow

```mermaid
graph LR
  A[Scheduled job] --> B[Read-only scan]
  B --> C[One CBOM per host]
  C --> D[Verdict by inventory group]
  D --> E[Dry-run review]
  E --> F[Crypto-policy and sshd restart]
  F --> G[Scan again]
```

The scan runs over SSH. The report is written on the execution node, then copied when `pqc_report_host` names a host.

```mermaid
graph TD
  A[Controller job] --> B[Execution node]
  B -->|SSH read| C[RHEL hosts]
  B -->|Copy report| D[Report host]
```

The execution node copy is `/tmp/pqc-reports`, and that copy disappears when the job ends. The report host keeps `/var/www/pqc-reports`. nginx serves `profile-report.html` on port 8080.

### Narrative Walkthrough

A schedule or an operator launches the discovery job to see whether the fleet can still change algorithms from one place. The job skips `localhost` and skips `pqc_report_host` when that variable names a host in the inventory. Every other host is read with the tools already on the system: OpenSSL, `sshd -T`, `update-crypto-policies` when it exists, and the certificate stores.

The execution node writes one CycloneDX 1.6 CBOM per host and compares it with the profiles selected for that run. A host outside a profile's groups is `not_applicable`. A host in scope receives `allow`, `deprecated`, or `deny`. `allow` means nothing is disallowed at the date you chose. An acceptable gap is still visible. In 2026, a classical public key is still acceptable under the NIST profile in this content. It is not evidence that the host is post-quantum ready. Pass `pqc_as_of` when you want the job to judge a later milestone now.

The remediation job is separate. For a NIST profile it appends `:PQ` where that module exists, and on RHEL 10.1 and later it removes `NO-PQ` from `DEFAULT`, `LEGACY`, `FUTURE`, or `FIPS`. It restarts `sshd`. It does not write `KexAlgorithms` or `ssl_ecdh_curve` when `update-crypto-policies` is installed, including on SUSE and Amazon Linux. Where that tool is absent, it writes an SSH drop-in named `10-pqc-kex.conf` only for a key exchange OpenSSH actually lists, and an nginx curve list only when OpenSSL advertises a hybrid group. A failed `sshd -t` or `nginx -t` removes that file.

Run discovery again after the change. The new CBOM is the proof that the policy moved and that application configurations were not pinned over it. Classical certificates remain in it until a CA can issue a post-quantum certificate. This workflow does not issue one. Certificate rotation is the part of crypto agility this guide leaves for later.

## Solution Walkthrough

### Step 1: Import the project

**Operational impact:** None

In automation controller, add a project.

| Field | Value |
|-------|-------|
| **Name** | `PQC discovery content` |
| **Source control type** | Git |
| **Source control URL** | `https://github.com/ansible-tmm/pqc.ansible` |
| **Source control branch** | `main` |
| **Options** | Update revision on launch |

Sync the project and confirm `playbooks/discover_and_qualify.yml` and `playbooks/remediate_framework.yml` are in the project. `playbooks/pqc_pipeline.yml` is not part of this collection. Do not point a job template at it.

Point each job template at `pqc-ansible-ee:latest` from Prerequisites. A project sync does not install those collections into the default execution environment.

### Step 2: Run discovery

**Operational impact:** None

Create a job template.

| Field | Value |
|-------|-------|
| **Name** | `PQC discovery` |
| **Job type** | Run |
| **Inventory** | The RHEL inventory, including the report host if you publish the report |
| **Project** | `PQC discovery content` |
| **Playbook** | `playbooks/discover_and_qualify.yml` |
| **Credentials** | Machine credential with privilege escalation |
| **Verbosity** | 1 |
| **Extra variables** | See the survey below |

Survey fields, with these defaults:

```yaml
pqc_report_dir: /tmp/pqc-reports
pqc_report_host: ""
pqc_as_of: ""
pqc_profiles: nist-ir-8547,nist-ir-8547-high-impact,cnsa-2.0,bsi-tr-02102-1,eu-pqc-high-risk,pci-dss-12.3.3
pqc_collect_nginx_certs: false
```

Leave `pqc_report_host` empty to keep the report on the execution node for the life of the job. Set it to the exact inventory hostname of a host that should serve the report. The job prints `http://<that-host>:8080/profile-report.html`. That host is not scanned. Leave `pqc_as_of` empty to judge each profile at the scan date. Set `2036-01-01` only when you intend to see which hosts a later milestone would deny. `pqc_profiles` lists the six profiles shipped with the collection. Pass a shorter comma-separated list to judge a subset. `pqc_collect_nginx_certs: false` is the role default. Leave it false. System certificates are read with OpenSSL. Set it to true only when nginx certificates should appear in the CBOM, and copy the `community.crypto` row from `ee/requirements-optional.yml` into `ee/requirements.yml` before you rebuild the execution environment.

A host is judged only against profiles whose groups contain it. Any other profile returns `not_applicable`.

| Profile | Inventory group | In scope when |
|---------|-----------------|---------------|
| `nist-ir-8547` | `all` | Every scanned host. Classical public keys stay acceptable at the current milestone |
| `nist-ir-8547-high-impact` | `high-impact` or `hva` | The host is in one of those groups. The same public-key rule, plus TLS 1.3 |
| `bsi-tr-02102-1` | `all` | Every scanned host. Key agreement must be hybrid. A pure post-quantum key agreement fails this profile |
| `eu-pqc-high-risk` | `finance` or `critical-infrastructure` | The host is in one of those groups |
| `cnsa-2.0` | `all` | Every scanned host. ML-KEM-768 fails. The change job does not modify the host |
| `pci-dss-12.3.3` | `cardholder` or `pci` | The host is in one of those groups. The profile checks the inventory, and the change job does not modify the host |

`playbooks/discover_and_qualify.yml` writes one CBOM per host. The task delegates to localhost, which on Automation Controller is the execution node:

```yaml
- name: Write the CBOM on the controller
  pqc.ansible.generate_cbom:
    crypto_report: "{{ pqc_crypto_report }}"
    output_file: "{{ pqc_report_dir }}/{{ pqc_cbom_stem }}.cbom.json"
  delegate_to: localhost
```

`pqc_cbom_stem` is the inventory hostname, with every character outside `A-Za-z0-9._-` replaced by `_`. The same play writes `profile-report.html` and publishes `pqc_verdicts` through `set_stats`. You do not need `pqc_write_cbom` or `pqc_write_html_report` for this template. Set `pqc_collect_system_certs: false` only when a host has a certificate store large enough to blow the job timeout. Those certificates then stay out of the CBOM.

Launch the template. A successful job prints a readiness line per host and a verdict per host and profile.

> **Tip:** Put the report host in the inventory and in the job limit.
>
> If the limit is only `localhost`, the play fails with "No host produced a cryptographic posture report."

### Step 3: Dry-run one profile

**Operational impact:** None while `pqc_safe_dry_run` stays true

Create a second job template.

| Field | Value |
|-------|-------|
| **Name** | `PQC checked change` |
| **Job type** | Run |
| **Inventory** | The same inventory |
| **Project** | `PQC discovery content` |
| **Playbook** | `playbooks/remediate_framework.yml` |
| **Credentials** | The same Machine credential |
| **Extra variables** | Survey, defaulting to dry-run |

```yaml
pqc_remediate_profile: nist-ir-8547
pqc_safe_dry_run: true
remediate_crypto_allow_fips: false
```

`pqc_remediate_profile` must be one of `nist-ir-8547`, `nist-ir-8547-high-impact`, `bsi-tr-02102-1`, `eu-pqc-high-risk`, `cnsa-2.0`, or `pci-dss-12.3.3`. Only the two NIST profiles change the system crypto-policy.

Launch with `pqc_safe_dry_run: true`. Read the job output before you change the survey answer. A NIST dry-run names the crypto-policy it would apply, prints `Current policy`, and does not write an SSH or nginx algorithm line on a crypto-policy host. Copy the `Current policy` value. [Validation](#validation) uses it to revert.

### Step 4: Apply the crypto-policy

**Operational impact:** Medium. High on a FIPS host if you opt in.

Relaunch the same template with `pqc_safe_dry_run: false`. Leave `remediate_crypto_allow_fips` false unless a reviewed change has accepted `FIPS:PQ` on RHEL 9.7 or later. Applying that subpolicy is not a FIPS 140 validation claim.

What `nist-ir-8547` writes:

| Host | Change |
|------|--------|
| RHEL 10.1 and later | Removes `NO-PQ` from `DEFAULT`, `LEGACY`, `FUTURE`, or `FIPS`. Does not require `PQ.pmod`. Restarts `sshd` |
| RHEL 9.7 and later, `PQ.pmod` installed | Appends `:PQ`. On 9.7 this is hybrid TLS only. OpenSSH `mlkem768x25519-sha256` starts in 9.8. Restarts `sshd` |
| FIPS, opt-in false | No change |
| `update-crypto-policies` absent | SSH drop-in `/etc/ssh/sshd_config.d/10-pqc-kex.conf` when OpenSSH lists a hybrid key exchange. nginx curve list only when OpenSSL advertises a hybrid group |

`nist-ir-8547-high-impact` uses that same crypto-policy change. Where `update-crypto-policies` is absent, it also holds nginx to TLS 1.3.

`bsi-tr-02102-1` and `eu-pqc-high-risk` do not change a host that has `update-crypto-policies`. They write the SSH drop-in or the nginx curve list only where that tool is absent.

`cnsa-2.0` and `pci-dss-12.3.3` record the gap and do not change the host.

On a NIST profile, `roles/remediate_crypto_policy/tasks/apply.yml` sets the policy chosen during assess. The survey does not set `_target_policy`. `playbooks/remediate_framework.yml` selects the NIST role, and that role includes this file only when `pqc_safe_dry_run` is false:

```yaml
- name: Set system-wide crypto policy
  ansible.builtin.command:
    cmd: "update-crypto-policies --set {{ _target_policy }}"
  register: _policy_set_result
  when:
    - _crypto_policy_skip_reason | length == 0
    - _crypto_assessment.policy_needs_update | bool
  changed_when: "'Setting system policy' in (_policy_set_result.stdout | default(''))"
```

The role then restarts `sshd` and waits for SSH to return. `httpd` and `nginx` do not restart in this job. Restart them in the same window if they must present the new policy. Then launch **PQC discovery** again.

> **Warning:** Do not add `ssl_ecdh_curve` or `KexAlgorithms` on a host that uses crypto-policies.
>
> Those lines replace the policy, including hybrid groups the policy already offers. The roles skip them on purpose.

## Validation

### Test

**Discovery**

Read the job log. When `pqc_report_host` is set, the same log prints the report URL. Confirm the file is served:

```bash
curl -fsS -o /dev/null -w '%{http_code}\n' http://<report-host>:8080/profile-report.html
curl -fsS -o /dev/null -w '%{http_code}\n' http://<report-host>:8080/
```

**Crypto-policy, after a NIST apply**

On a host the change job marked as updated, run the checks that match that host. Do not expect one output on every release.

Record `update-crypto-policies --show` from the dry-run `Current policy` line before the apply, and run it again after:

```bash
update-crypto-policies --show
```

**SSH, after `sshd` has restarted**

```bash
sshd -T | tr ' ' '\n' | grep -i -E '^kexalgorithms|mlkem'
```

**Confirm the job did not leave an application override on RHEL**

```bash
test ! -f /etc/ssh/sshd_config.d/10-pqc-kex.conf && echo "no ssh drop-in"
test ! -f /etc/nginx/conf.d/pqc-tls.conf && echo "no nginx snippet"
```

**Where crypto-policies are absent and a snippet was written**

```bash
sshd -t
nginx -t
```

### Expected Result

Discovery prints one readiness line per host and one verdict line per host and profile. Counts and the score come from that host. The shape of the line is stable:

```text
rhel01.example.com: 40% (8 pass / 12 fail). CBOM /tmp/pqc-reports/rhel01.example.com.cbom.json
rhel01.example.com nist-ir-8547 as of 2026-12-09: allow (milestone now)
```

A classical certificate can still sit beside verdict `allow`. With a report host, both `curl` commands print `200`. `http://<report-host>:8080/` serves `profile-report.html` because that file is the nginx index.

These examples show `update-crypto-policies --show` after a NIST apply. The first host started with `DEFAULT:NO-PQ`, the second with `DEFAULT`:

```text
# RHEL 10.1 and later, NO-PQ removed
DEFAULT

# RHEL 9.7 or 9.8 and later, PQ module installed
DEFAULT:PQ
```

Do not expect `DEFAULT:TEST-PQ`. `TEST-PQ` is the older preview module. The job prefers `PQ`.

On RHEL 9.8 and later, and on RHEL 10.1 and later, `sshd -T` includes `mlkem768x25519-sha256` after `sshd` restarts. On RHEL 9.7, `DEFAULT:PQ` does not add that OpenSSH key exchange. A missing name there is the expected result, not a failed job.

On any host where `update-crypto-policies` exists, both `test` commands print `no ssh drop-in` and `no nginx snippet`. `nginx -t` is the check only after a snippet was written on a host without crypto-policies.

The next discovery job writes a new CBOM. A classical certificate is still present. Verdict `allow` at today's date still allows gaps the current milestone calls acceptable.

### Field example: RHEL 10.3 after a LEAPP upgrade

One host reported `LEGACY` and OpenSSL `3.5.10` after the upgrade. Without a pre-upgrade policy record, we cannot tell when or why `LEGACY` was selected. These anonymized observations are a discovery baseline, not the expected result of a NIST apply.

| Known service | Observed connection | What to record separately |
|---|---|---|
| SSH | Authenticated session negotiated `mlkem768x25519-sha256` | Ed25519 host key and RSA user key were both classical |
| Cockpit on localhost | TLS 1.3 negotiated `X25519MLKEM768` | Classical RSA-PSS handshake signature. The client could not establish trust in the certificate chain |
| CUPS on loopback | Classical `X25519` key exchange | Loopback binding limits exposure. This session does not establish which other groups CUPS accepts |
| Ollama | Plain HTTP | No TLS key exchange on this connection. Check the listener scope before assessing exposure |

**Repeat the checks on known services**

Run locally as an authorized user. Confirm the service assignments and listener addresses first. Skip absent services and substitute the configured ports where needed. Keep verbose logs local; report only the algorithms, authentication outcome, trust result and listener scope.

```bash
cat /etc/redhat-release
update-crypto-policies --show
openssl version
ss -ltn '( sport = :22 or sport = :9090 or sport = :631 or sport = :11434 )'
```

For SSH, use an approved account with an already verified `localhost` host key and an authorized user key. Start a fresh connection so the client logs the handshake:

```bash
ssh -vvv -S none -o BatchMode=yes -o StrictHostKeyChecking=yes \
  -o ConnectTimeout=5 -o PreferredAuthentications=publickey localhost true
```

Look for `kex: algorithm: mlkem768x25519-sha256`, `Server host key: ssh-ed25519`, the RSA key on `Server accepts key:` and successful authentication using `publickey`. An offered key or a handshake followed by a denied login is insufficient.

For Cockpit and a CUPS listener configured for direct TLS, inspect the handshake without sending application data. For a known HTTP Ollama listener, request only the version endpoint:

```bash
timeout 10 openssl s_client -connect 127.0.0.1:9090 -servername localhost \
  -verify_hostname localhost </dev/null
timeout 10 openssl s_client -connect 127.0.0.1:631 -servername localhost \
  -verify_hostname localhost </dev/null
curl -q --noproxy '*' --max-time 5 -fsS -o /dev/null -w '%{http_code}\n' \
  http://127.0.0.1:11434/api/version
```

Read the TLS version, negotiated group or temporary key, peer signature type and `Verify return code` separately. `s_client` normally continues after verification errors. Check the error detail for chain trust versus a hostname mismatch. An HTTP `200` confirms the version request succeeded over HTTP.

**Negotiation versus enforcement.** `sshd -T` describes configuration. A successful handshake shows what one client and server selected. To claim hybrid-only enforcement, also verify that the effective policy excludes classical alternatives and that a compatible classical-only client is rejected for lack of a shared group in a controlled test.

**Advisory versus remediation.** Record the policy, trust and transport findings for the service owners. Compare `LEGACY` with the approved baseline and review the Cockpit trust chain independently. Removing `NO-PQ` does not switch `LEGACY` to `DEFAULT`, repair certificates or enable TLS for Ollama. Use a separate reviewed change for each applicable finding, then repeat the same checks.

### Revert

Use the `Current policy` value copied from the dry-run. From a console on the host, if SSH did not return:

```bash
update-crypto-policies --set '<value recorded before the job>'
systemctl restart sshd
```

On RHEL 10.1 the recorded value may be `DEFAULT:NO-PQ`. On RHEL 9.7, before `:PQ` is appended, it is often `DEFAULT`. Set the recorded value.

### Troubleshooting

| Symptom | Likely Cause | Fix |
|---------|--------------|-----|
| `No host produced a cryptographic posture report` | The job limit was `localhost`, or every host was the report host | Limit the job to the systems you want to scan, and keep the report host in the inventory without making it the only host |
| Report disappears when the job ends | `pqc_report_host` was empty, so the files stayed on the execution node | Set `pqc_report_host` to the exact inventory hostname and open `http://<that-host>:8080/profile-report.html` |
| SSH does not return after the policy job | `sshd` restarted into a policy the client cannot negotiate | From a console, set the crypto-policy recorded before the job, then `systemctl restart sshd` |
| SSH drop-in was not written on RHEL | `update-crypto-policies` is installed, so the role refuses the drop-in | Read `update-crypto-policies --show`. Fix the policy. Do not add a `KexAlgorithms` line |
| `sshd -T` has no ML-KEM name on RHEL 9.7 | `:PQ` on 9.7 is hybrid TLS only | Plan the OpenSSH change for 9.8 or later. Restarting `sshd` on 9.7 does not add `mlkem768x25519-sha256` |
| `sshd -t` or `nginx -t` failed | The drop-in named a group the local build does not have | The role deletes that file. Leave the host unchanged until OpenSSH or nginx and OpenSSL advertise the hybrid name |
| FIPS host was skipped | `remediate_crypto_allow_fips` is false | Keep it false unless the `FIPS:PQ` change has been reviewed. The skip is not a failed job |
| Verdict stays `allow` while certificates are classical | The milestone still calls that gap acceptable | Read the milestone in the report. Set `pqc_as_of` to the date you mean to enforce. A post-quantum certificate is still not issued by this job |
| Job template cannot find `playbooks/pqc_pipeline.yml` | That file is not in the collection | Use `playbooks/discover_and_qualify.yml` |

## Maturity Path

| Maturity | What you run | How much autonomy |
|----------|----------------|-------------------|
| **Crawl** | Scheduled `playbooks/discover_and_qualify.yml`, report published, no remediation template shared with operators | None. The job only reads |
| **Walk** | `playbooks/remediate_framework.yml` with `pqc_safe_dry_run: true`, then a reviewed apply that sets the crypto-policy and restarts `sshd` | A person approves the survey before anything is written |
| **Run** | A workflow template: discover, fail the promotion when the chosen profile's verdict is `deny` at the `pqc_as_of` date you enforce, then the checked change, then discover again | The workflow stops a system that fails the bar you chose. It still cannot issue a post-quantum certificate |

Crawl shows where agility is blocked and does not change a host. Walk is the first policy move, inside a change window. Run refuses to deploy a system that fails the milestone you chose, then scans again so the next algorithm change uses the same path. A 2026 `allow` will not stop a classical system. Point the gate at the milestone you are willing to enforce.

## Summary

Crypto agility on RHEL means the crypto-policy stays the only algorithm list that matters, and Ansible Automation Platform is how that list is read, changed, and read again. The discovery job writes a CBOM and a verdict per inventory group. The change job moves the policy, restarts `sshd`, and leaves nginx and sshd algorithm lines off any host that already uses `update-crypto-policies`. The next discovery job is the proof the fleet can take another change the same way. Certificates stay classical until a CA can issue a post-quantum certificate, and this demonstration does not do that.

## Next Steps

Run Crawl on a non-production inventory and read the verdicts before you share the remediation template. When you want this operated as a supported practice, that is a conversation about Ansible Automation Platform, not about adopting this repository as a product.

- [Try Ansible Automation Platform](https://www.redhat.com/en/technologies/management/ansible)
- [Ansible self-paced labs](https://www.redhat.com/en/interactive-labs/ansible)

{% endraw %}
