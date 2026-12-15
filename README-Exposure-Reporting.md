{% raw %}
<div class="guide-header">
<h1>Exposure Reporting: Map CVE notifications to inventory</h1>
<span class="guide-type-badge guide-type-badge--implementation"><i class="fas fa-cogs" aria-hidden="true"></i> Implementation Guide</span>
</div>

<!-- tags: ansible, aap, rhtpa, sbom, cve, exposure-reporting -->

## Overview

When a CVE lands, security teams have to answer one question before anything else: which of our hosts run the vulnerable component? Answering it by hand means searching SBOMs, matching names to inventory, and building a target list for remediation, which takes hours and drifts from the inventory that automation actually runs against. This guide produces that list as an Ansible inventory, so the remediation job targets exactly the hosts the SBOMs say are exposed.

Correlation is how Ansible turns a CVE stored in Red Hat Trusted Profile Analyzer (RHTPA) into a list of inventory hosts. The play asks RHTPA which stored SBOMs contain the vulnerable package, then keeps the SBOM names that equal `ansible_host` for a host in the `targets` group. It writes that list to an exposure report and creates a Controller inventory from the same hosts.

<div class="guide-outcome">
<strong>Outcome:</strong> An exposure report for <code>CVE-2026-51234</code> whose <code>affected_hosts</code> are Ansible inventory names, and a Controller inventory <code>affected_hosts-CVE-2026-51234</code> that contains those hosts.
</div>

Run `playbooks/correlate_cve.yml` from <a target="_blank" href="https://github.com/nmartins0611/lightwell-patch-to-production">lightwell-patch-to-production</a>. The pipeline that consumes this report is [Automated vulnerability remediation with Lightwell and Ansible](README-AAP-LightWell-AO.md).

**In scope:** querying RHTPA for a CVE, mapping SBOM names to inventory hosts, writing the exposure report, and creating the Controller inventory. **Out of scope:** installing RHTPA, generating or uploading SBOMs, loading advisories, standing up the report web server, and remediating hosts.

> **Tip:** The same pattern works for containers and applications.
>
> This guide maps CVEs to inventory hosts, but RHTPA answers the by-package query for any SBOM it stores, including container images and application builds. If those SBOMs are in RHTPA, the same correlation can tell you which images or applications carry the vulnerable component. Change the join so the SBOM name maps to an image reference or application name instead of `ansible_host`, and feed the result into a rebuild pipeline instead of a host inventory. [Automated vulnerability remediation with Lightwell and Ansible](README-AAP-LightWell-AO.md) shows the application-container rebuild path.

- [Background](#background)
- [Architecture](#architecture)
- [Prerequisites](#prerequisites)
- [Implementation Walkthrough](#implementation-walkthrough)
- [Validation](#validation)
- [Day-2 Operations](#day-2-operations)
- [Next Steps](#next-steps)

## Background

RHTPA stores each SBOM under the name it was given at upload. This play joins on that name. `groups['targets']` supplies the Ansible side of the join: each host's `ansible_host` is a key, and the inventory hostname (`node1`, `node3`, `node4` in the reference inventory) is the value. An SBOM whose name is the inventory hostname, a filename, or an address you did not put in `ansible_host` drops out of `affected_hosts`.

The play makes two RHTPA calls. The vulnerability call uses `cve_id`:

```text
GET /api/v2/vulnerability?q=<cve_id>
```

The package call is fixed in `playbooks/correlate_cve.yml`:

```text
GET /api/v2/sbom/by-package?purl=pkg:pypi/cryptography@36.0.1
```

`affected_package` is copied into the report and onto the Controller hosts. It does not change the package URL. For this CVE the report label is `python-cryptography` and the query is the PyPI purl `pkg:pypi/cryptography@36.0.1`.

`production_hosts` lists affected hosts that are also members of an inventory group named `production`. The reference inventory has no such group, so that list is empty even when `environment_type` is `production`.

> **Warning:** Some report fields are lab constants.
>
> The play hard-codes `cvss_base_score` (`10.0`), `internet_facing` (`true`), `fix_available` (`false`), and `recommended_action` (`Apply compensating controls (CME mitigation)`). None is read from RHTPA. Treat the host list as the correlated result and these fields as placeholders. Before using the report for real prioritization, replace them with values from the RHTPA vulnerability response or your scanner.

RHTPA in the reference repository answers HTTP on port `8443` (`HTTP_SERVER_TLS_ENABLED` is `false`). `rhtpa_api_endpoint` in `inventory/group_vars/all/main.yml` is currently `https`. The play calls that URL with `ansible.builtin.uri`. Leave the scheme on `https` and the TLS handshake fails before RHTPA returns a status code. [Step 1](#step-1-set-the-rhtpa-api-scheme) corrects it.

The guide was developed against the reference lab in the source repository: RHTPA 2 (`rhtpa-trustification-service-rhel9` image, `/api/v2` endpoints) with PostgreSQL 16 and Keycloak as Podman containers on `node2`, RHEL 9 targets `node1`, `node3`, and `node4`, an execution environment built on `ee-minimal-rhel9`, and Ansible Automation Platform 2.6.

## Architecture

```mermaid
graph LR
  A[targets inventory] --> C[correlate_cve.yml]
  B[RHTPA API] --> C
  T[Keycloak token] --> C
  C --> D([Exposure report])
  C --> E[Controller inventory]
```

| Component | Role in the correlation |
|---|---|
| RHTPA | Answers the vulnerability query and `GET /api/v2/sbom/by-package`. |
| Keycloak | Issues a token for client `walker` with scope `openid read:document`. |
| Inventory group `targets` | Provides `ansible_host` values. Those strings must equal the stored SBOM names. |
| `playbooks/correlate_cve.yml` | Runs the queries on `localhost`, writes the report, then copies it to the `builders` group. |
| AAP Controller | Receives inventory `affected_hosts-<cve_id>` in organization `Default`. |

The join key is `ansible_host` because that is the name RHTPA stored. Correlating on inventory hostname would miss every SBOM in the reference data. The package URL is pinned in the play for this lab. A side effect is that a survey value cannot make the play query a component other than the one this CVE record describes. The cost is that every new component needs an edit to the playbook.

Product documentation: <a target="_blank" href="https://docs.redhat.com/en/documentation/red_hat_trusted_profile_analyzer">Red Hat Trusted Profile Analyzer</a>, <a target="_blank" href="https://docs.redhat.com/en/documentation/red_hat_ansible_automation_platform">Ansible Automation Platform</a>.

## Prerequisites

- **Operational impact:** Low. The play reads RHTPA, writes the exposure report, and creates one Controller inventory. It does not change packages or restart services on the targets.
- **Ansible Automation Platform:** 2.6 (tested). The API examples use the platform gateway path `/api/controller/v2`, available from AAP 2.5. Older controllers serve the same endpoints under `/api/v2`.
- SBOMs for the hosts you care about are already in RHTPA, and each SBOM `name` equals that host's `ansible_host`.
- The CVE is already in RHTPA. The play asserts `total > 0` on the vulnerability query and stops when the assertion fails.
- Keycloak can issue a client-credentials token for client `walker`, realm `trustification`, with scope `openid read:document`.
- Controller is reachable at `vault_controller_host`. `vault_controller_token` can create inventories and hosts in organization `Default`.
- The control node can reach the RHTPA and Keycloak URLs. The publish play SSHs to the `builders` group and writes `report_web_dir`.

### Collection

| Collection | Type | Purpose |
|---|---|---|
| <a target="_blank" href="https://console.redhat.com/ansible/automation-hub/repo/published/ansible/controller/">ansible.controller</a> | Certified | Creates the exposure inventory and adds the mapped hosts. |

`ansible.builtin.uri`, `set_fact`, `copy`, and `template` come with ansible-core. The job template that runs this play needs an execution environment that contains `ansible.controller`.

### Credentials

`playbooks/correlate_cve.yml` loads `vars/vault.yml` (Ansible Vault, no vault-id label). Decrypt with `--ask-vault-pass`.

| Secret | Variable | Who consumes it |
|---|---|---|
| Controller API | `vault_controller_host`, `vault_controller_token` | `ansible.controller.inventory` and `ansible.controller.host`. The host value is the Controller base URL, including `https://`. |
| OIDC client secret | `rhtpa_oidc_client_secret` | Token request. Set in `inventory/group_vars/all/main.yml`. Must match the `walker` client. |
| SSH to builders | `ansible_user` in the inventory, or the job's machine credential | The publish play uses `become: true`. The reference inventory uses `root`. |

> **Warning:** Lab client secret.
>
> `rhtpa_oidc_client_secret` is committed in `inventory/group_vars/all/main.yml`. Keep this lab on an isolated network. Move that value into `vars/vault.yml` before any shared environment.

### Variables the play reads

File: `inventory/group_vars/all/main.yml`.

| Variable | Value this play expects | Used for |
|---|---|---|
| `rhtpa_api_endpoint` | `http://{{ hostvars['node2']['ansible_host'] }}:8443` | Both RHTPA GET URLs. |
| `rhtpa_keycloak_url` | `http://{{ hostvars['node2']['ansible_host'] }}:8180` | Token URL. |
| `rhtpa_keycloak_realm` | `trustification` | Token path. |
| `rhtpa_oidc_client_id` | `walker` | Token form field `client_id`. |
| `demo_cve_id` | `CVE-2026-51234` | Default `cve_id`. Selects the vulnerability query and the report filename. |
| `demo_cve_package` | `python-cryptography` | Default `affected_package`. Report text. |
| `demo_cvss_vector` | `CVSS:3.1/AV:N/AC:L/PR:N/UI:N/S:C/C:H/I:H/A:H` | Report field. |
| `demo_cwe_ids` | `CWE-119`, `CWE-787` | Report field. |
| `report_output_dir` | `/tmp/demo-reports` | JSON and HTML on the control node. |
| `report_web_dir` | `/var/www/reports` | Copy destination on `builders`. |
| `report_server_url` | `http://{{ hostvars['node2']['ansible_host'] }}:8080` | URL printed after the copy. |

`rhtpa_api_endpoint` and `rhtpa_keycloak_url` both read `hostvars['node2']['ansible_host']`. The inventory hostname `node2` has to stay `node2`.

### Host map

`inventory/hosts.yml` is the inventory the play joins against. These three `ansible_host` values are the SBOM names the reference data uses:

```yaml
targets:
  hosts:
    node1:
      ansible_host: rhel01.nostromo.io
      environment_type: production
    node3:
      ansible_host: rhel03.nostromo.io
      environment_type: production
    node4:
      ansible_host: rhel04.nostromo.io
      environment_type: staging
```

| | Valid | Invalid |
|---|---|---|
| SBOM name | Equals `ansible_host` at correlation time (`rhel01.nostromo.io`) | An SBOM stored as `node1`, a filename, or an old address |
| API scheme | `http://<node2>:8443` | `https://<node2>:8443` while RHTPA TLS is off |
| Package query | Leave the play URL on `pkg:pypi/cryptography@36.0.1` | `-e affected_package=openssl` and expect a different RHTPA query |
| CVE id | `CVE-2026-51234`, already present in RHTPA | A new `cve_id` when the vulnerability query returns `total` 0 |
| Vault file | `vars/vault.yml` plus `--ask-vault-pass` (CLI) or a vault credential (Controller) | No vault password. Both plays load the encrypted `vars/vault.yml` and stop before the first task. |

## Implementation Walkthrough

### Step 1: Set the RHTPA API scheme

**Operational impact:** None. This edits a variable file in your clone.

The repository ships `rhtpa_api_endpoint` with `https`, but RHTPA in this lab serves plain HTTP on port `8443`. Edit `inventory/group_vars/all/main.yml` before the first run:

```yaml
# valid -- RHTPA in this repository is HTTP on port 8443
rhtpa_api_endpoint: "http://{{ hostvars['node2']['ansible_host'] }}:8443"

# invalid -- uri fails the TLS handshake before any HTTP status
rhtpa_api_endpoint: "https://{{ hostvars['node2']['ansible_host'] }}:8443"
```

If your RHTPA has TLS enabled, keep `https` and make sure the control node trusts the RHTPA certificate.

For Controller runs, commit and push the change. The job's inventory is sourced from `inventory/hosts.yml` in the project, so Controller reads `inventory/group_vars/all/main.yml` from Git, not from your local clone.

### Step 2: Confirm the inputs RHTPA will be joined on

**Operational impact:** None. Read-only API calls.

On the machine that will run the play, check the three facts the join uses. Set `NODE2` to `node2`'s `ansible_host` from `inventory/hosts.yml`.

```bash
export NODE2=<node2-ansible-host>
export RHTPA_CLIENT_SECRET="$(awk '/^rhtpa_oidc_client_secret:/ {print $2}' inventory/group_vars/all/main.yml | tr -d '"')"

TOKEN=$(curl -sf -X POST "http://${NODE2}:8180/realms/trustification/protocol/openid-connect/token" \
  -d "client_id=walker" \
  -d "client_secret=${RHTPA_CLIENT_SECRET}" \
  -d "grant_type=client_credentials" \
  -d "scope=openid read:document" \
  | python3 -c "import sys,json; print(json.load(sys.stdin)['access_token'])")

curl -sf "http://${NODE2}:8443/api/v2/vulnerability?q=CVE-2026-51234" \
  -H "Authorization: Bearer ${TOKEN}" \
  | python3 -c "import sys,json; d=json.load(sys.stdin); print('vuln', d.get('total'))"

curl -sf -G "http://${NODE2}:8443/api/v2/sbom/by-package" \
  --data-urlencode "purl=pkg:pypi/cryptography@36.0.1" \
  -H "Authorization: Bearer ${TOKEN}" \
  | python3 -c "import sys,json; d=json.load(sys.stdin); print('sbom', d.get('total')); print('\n'.join(i.get('name', '') for i in d.get('items', [])))"
```

Vulnerability `total` is greater than 0. The by-package names include `rhel01.nostromo.io`, `rhel03.nostromo.io`, and `rhel04.nostromo.io`. If the names differ from `ansible_host`, fix the inventory or load the SBOMs again under the current names before you run the play. Reloading SBOMs is outside this guide.

### Step 3: Run the correlation play

**Operational impact:** Low. Blast radius: one Controller inventory, two report files on the control node, and the same two files on `builders`. Targets are not contacted.

From the repository root:

```bash
ansible-playbook playbooks/correlate_cve.yml -i inventory/hosts.yml --ask-vault-pass
```

The first play runs on `localhost`.

1. `POST` the Keycloak token URL with `grant_type=client_credentials`, client `walker`, and scope `openid read:document`.
2. `GET /api/v2/vulnerability?q=<cve_id>` and assert `total > 0`.
3. `GET /api/v2/sbom/by-package?purl=pkg:pypi/cryptography@36.0.1`.
4. Build `host_lookup` from `groups['targets']` and keep SBOM names that are keys of that map.
5. Write `/tmp/demo-reports/exposure-report-<cve_id>.json` and the HTML report next to it.
6. Create Controller inventory `affected_hosts-<cve_id>` in organization `Default` and add each mapped host.

The mapping tasks are:

```yaml
- name: Extract SBOM source names from RHTPA results
  ansible.builtin.set_fact:
    sbom_source_names: "{{ rhtpa_sbom_results.json['items'] | map(attribute='name') | list }}"

- name: Build reverse lookup of ansible_host to inventory_hostname
  ansible.builtin.set_fact:
    host_lookup: >-
      {{
        dict(
          groups['targets']
          | map('extract', hostvars, 'ansible_host')
          | zip(groups['targets'])
        )
      }}

- name: Map RHTPA SBOM names to inventory hosts
  ansible.builtin.set_fact:
    affected_hosts: >-
      {{
        sbom_source_names
        | select('in', host_lookup.keys())
        | map('extract', host_lookup)
        | list
      }}
```

Each Controller host receives `ansible_host` from the source inventory, plus `cve_id`, `affected_package`, `cvss_base_score`, `node_role`, and `environment_type`.

The local report files are written before the Controller tasks. A Controller authentication failure leaves the JSON on the control node and skips the publish play.

The second play targets `builders` with `become: true`, creates `report_web_dir`, and copies the same report there. The reference path is `/var/www/reports/` on `node2`. Standing up the web server is outside this guide. The copy fails when that user cannot become or cannot create the path, and by then the Controller inventory already exists.

### Step 4: Launch CVE Correlation from Controller

**Operational impact:** Low. Same changes as Step 3, run as a Controller job.

`controller/configure.yml` in the repository creates this job template. Creating the rest of the demo project is outside this guide.

| Field | Value |
|---|---|
| Name | `CVE Correlation` |
| Organization | `Default` |
| Project | `Lightwell Patch Demo` |
| Playbook | `playbooks/correlate_cve.yml` |
| Inventory | `Demo Fleet`, sourced from the project's `inventory/hosts.yml` (inventory source `Demo Hosts`, update on launch). It supplies groups `targets` and `builders`, host `node2`, and `group_vars/all/main.yml`. |
| Credentials | `Demo Machine Credential` (reaches `builders`) and `VaultCreds` (password for `vars/vault.yml`, Vault ID empty) |
| Privilege escalation | Off on the template. The publish play sets `become: true` inside the playbook. |
| Variables | Prompt on launch |
| Execution environment | An image that includes `ansible.controller` (the repository's `execution-environment/` builds one) |

> **Warning:** Attach the vault credential by hand.
>
> `configure.yml` attaches only `Demo Machine Credential` to `CVE Correlation`. Without `VaultCreds` the job cannot decrypt `vars/vault.yml` and fails before the first task. Add it on the template, as `configure.yml` already does for `CME Recommend Controls`.

The template has no survey. Launch with no extra variables to use `demo_cve_id` and `demo_cve_package`. When you supply extra variables, only the fields below change. The package URL stays `pkg:pypi/cryptography@36.0.1`.

```yaml
cve_id: CVE-2026-51234
affected_package: python-cryptography
cvss_vector: CVSS:3.1/AV:N/AC:L/PR:N/UI:N/S:C/C:H/I:H/A:H
cwe_ids:
  - CWE-119
  - CWE-787
```

`cve_id` selects the vulnerability query, the report filename, and the Controller inventory name. `affected_package`, `cvss_vector`, and `cwe_ids` are written into the report.

From the Controller API, `CONTROLLER_HOST` is `vault_controller_host` with no trailing slash:

```bash
export CONTROLLER_HOST="https://aap.nostromo.io"
export CONTROLLER_TOKEN="<vault_controller_token>"

JOB_ID=$(curl -sk \
  -H "Authorization: Bearer ${CONTROLLER_TOKEN}" \
  "${CONTROLLER_HOST}/api/controller/v2/job_templates/?name=CVE%20Correlation" \
  | python3 -c "import sys,json; print(json.load(sys.stdin)['results'][0]['id'])")

curl -sk -X POST \
  -H "Authorization: Bearer ${CONTROLLER_TOKEN}" \
  -H "Content-Type: application/json" \
  "${CONTROLLER_HOST}/api/controller/v2/job_templates/${JOB_ID}/launch/" \
  -d '{}'
```

`-k` skips certificate verification and is for lab controllers with self-signed certificates only. Drop it, or pass `--cacert`, against a production controller. If that lookup returns HTTP 404, your controller predates AAP 2.5: repeat it against `/api/v2/job_templates/`. Poll `status` on `/api/controller/v2/jobs/<job_id>/` until it is `successful`.

## Validation

Successful play output:

```text
CVE CVE-2026-51234 found in RHTPA (1 advisory)
RHTPA returned 3 SBOMs containing python-cryptography. Mapped to inventory: node1, node3, node4
Created inventory 'affected_hosts-CVE-2026-51234' on Controller with 3 hosts: node1, node3, node4
```

The host list follows the order RHTPA returned, limited to names that matched `ansible_host`.

Then confirm the two results in the browser and in Controller. The screenshots below come from a reference-lab run launched with `cve_id=CVE-2026-31419` and `affected_package=kernel`. The hosts still come from the fixed purl query. `kernel` is only the label the report and inventory carry.

**Exposure report.** Open `<report_server_url>/exposure-report-<cve_id>.html`. The publish play copies the report there from `templates/exposure_report.html.j2`. The Affected Hosts table lists the inventory names with their `ansible_host`, and SBOM Sources Matched lists the names RHTPA returned:

![Sample CVE exposure report for CVE-2026-31419 showing three affected hosts](assets/images/exposure-report-sample.png)

**Controller inventory.** Under **Infrastructure → Inventories**, `affected_hosts-<cve_id>` exists in organization `Default` with the same host count. The description records the CVE, the package label, the run timestamp, the CVSS constant, and the number of hosts exposed:

![Controller inventory list showing affected_hosts-CVE-2026-31419 with 3 hosts](assets/images/exposure-inventory-list.png)

![Details of inventory affected_hosts-CVE-2026-31419 with total hosts 3](assets/images/exposure-inventory-details.png)

On the **Hosts** tab, each host carries `cve_id`, `affected_package`, and the `ansible_host` copied from the source inventory. Point the remediation job template at this inventory, or prompt for it on launch, so the job runs only against the hosts the SBOMs mapped.

### Sample exposure report (JSON)

The JSON that goes with the screenshots above. This JSON and the report image were rendered with the play's report tasks and template from that run's inputs. The play writes it with `to_nice_json`, so keys are sorted alphabetically:

```json
{
    "affected_count": 3,
    "affected_hosts": ["node1", "node3", "node4"],
    "affected_hosts_detail": [
        {"environment_type": "production", "fqdn": "rhel01.nostromo.io", "hostname": "node1"},
        {"environment_type": "production", "fqdn": "rhel03.nostromo.io", "hostname": "node3"},
        {"environment_type": "staging", "fqdn": "rhel04.nostromo.io", "hostname": "node4"}
    ],
    "affected_package": "kernel",
    "cve_id": "CVE-2026-31419",
    "cvss_base_score": 10.0,
    "cvss_vector": "CVSS:3.1/AV:N/AC:L/PR:N/UI:N/S:C/C:H/I:H/A:H",
    "cwe_ids": ["CWE-119", "CWE-787"],
    "environment_exposure": {
        "internet_facing": true,
        "production_hosts": []
    },
    "fix_available": false,
    "recommended_action": "Apply compensating controls (CME mitigation)",
    "remediation_layer": "OS",
    "rhtpa_advisory": "RHSA-2026:XXXX",
    "sbom_sources": ["rhel01.nostromo.io", "rhel03.nostromo.io", "rhel04.nostromo.io"],
    "timestamp": "2026-09-01T10:35:51Z"
}
```

`cvss_base_score`, `internet_facing`, `fix_available`, `recommended_action`, and `remediation_layer` are the play's constants. `production_hosts` is empty because the inventory has no `production` group (see [Background](#background)). `rhtpa_advisory` is the first advisory `document_id` on the RHTPA vulnerability record.

### Failure case: a CVE that is not in RHTPA

Confirm the guard stops the run before anything is written. Use an id that RHTPA does not hold:

```bash
ansible-playbook playbooks/correlate_cve.yml -i inventory/hosts.yml --ask-vault-pass \
  -e cve_id=CVE-1999-0000
```

The play fails at task **Confirm CVE exists in RHTPA** with `CVE CVE-1999-0000 not found in RHTPA -- upload the advisory first`. Because every host in the first play failed, the publish play does not run. Then check that nothing was created (`CONTROLLER_HOST` and `CONTROLLER_TOKEN` as in Step 4):

```bash
ls /tmp/demo-reports/exposure-report-CVE-1999-0000.json   # No such file or directory
curl -sk -H "Authorization: Bearer ${CONTROLLER_TOKEN}" \
  "${CONTROLLER_HOST}/api/controller/v2/inventories/?name=affected_hosts-CVE-1999-0000" \
  | python3 -c "import sys,json; print('inventories', json.load(sys.stdin)['count'])"   # inventories 0
```

### Troubleshooting

| Symptom | Where to look | Fix |
|---|---|---|
| `uri` fails with an SSL handshake or "wrong version number" before any HTTP status | `rhtpa_api_endpoint` | Set `http://{{ hostvars['node2']['ansible_host'] }}:8443`. `validate_certs: false` does not fix a server that is not speaking TLS. |
| `CVE CVE-2026-51234 not found in RHTPA -- upload the advisory first` | task **Confirm CVE exists in RHTPA** | The vulnerability query returned `total` 0. Load that CVE's advisory into RHTPA, then re-run. This play does not upload advisories. |
| `RHTPA returned 0 SBOMs` | by-package task URL | The play queries `pkg:pypi/cryptography@36.0.1` only. An RPM purl or a different version stays invisible until that URL is edited. |
| `RHTPA returned 3 SBOMs …` but `Mapped to inventory:` is empty | task **Display RHTPA correlation results** | `items[].name` matched no `ansible_host` in `groups['targets']`. Align the names and re-run. |
| `groups['targets']` is undefined, or `affected_hosts` is empty while the names look right | inventory for this run | CLI needs `-i inventory/hosts.yml`. In Controller, the job inventory has to be the one that contains `targets`. |
| `ansible.controller` returns 401 or 403 | tasks **Create dynamic inventory for affected hosts on Controller** and **Add affected hosts to CVE inventory** | `vault_controller_host` is the Controller base URL. The token can create inventories and hosts in organization `Default`. The execution node can reach that URL. |
| Local report exists and the job then fails on `builders` | play **Publish Exposure Report to Report Server** | The join already finished. The copy needs a writable `report_web_dir` and a user that can `become`. The reference user is `root`. |
| Report `production_hosts` is `[]` while hosts are marked production | `environment_exposure` in the play | Membership is `groups['production']`, which this inventory does not define. `environment_type` on the host is a separate field. |

> **Tip:** Read the RHTPA request log.
>
> `podman logs rhtpa-server` on the RHTPA host shows the path and status for `/api/v2/vulnerability` and `/api/v2/sbom/by-package`. Pair that with the `uri` body in the job log. A 403 body names the missing permission (`read.sbom`).

## Day-2 Operations

Re-running the play for the same `cve_id` overwrites the report files and ensures the Controller inventory exists. The host task adds the current `affected_hosts`. It does not remove hosts that were added on an earlier run and are absent from this RHTPA response. After a host is patched and its SBOM no longer matches the purl, delete that host from `affected_hosts-<cve_id>` or replace the inventory.

The join breaks when `ansible_host` changes after the SBOM was stored. RHTPA still returns the old name, and that name is no longer a key in `host_lookup`. Store the SBOM again under the new `ansible_host`, then correlate.

A new CVE id changes the vulnerability query, the report filename, and the inventory name. It does not change the package URL. Use a new `cve_id` only when that CVE is already in RHTPA and the exposed component is still `pkg:pypi/cryptography@36.0.1`. Any other component means editing the purl in `playbooks/correlate_cve.yml`.

### Running it on a schedule

SBOMs change as hosts are patched and rebuilt, so a report is only current as of its run. Add a Controller schedule to the `CVE Correlation` job template for each CVE you track, or call the launch endpoint from your advisory intake. The reference repository does the latter with Event-Driven Ansible: `rulebooks/cve_lifecycle.yml` (webhook) and `rulebooks/splunk_cve_alert.yml` launch the `SBOM Correlate and Mitigate` workflow, whose first node is `CVE Correlation`, passing `cve_id`, `cvss_vector`, and `cwe_ids` from the event. Combine a schedule with the stale-host cleanup above. Otherwise the inventory only grows.

### Cleaning up exposure inventories

Every distinct `cve_id` leaves an `affected_hosts-<cve_id>` inventory behind. List them to decide which to retire once remediation is closed:

```bash
curl -sk -H "Authorization: Bearer ${CONTROLLER_TOKEN}" \
  "${CONTROLLER_HOST}/api/controller/v2/inventories/?name__startswith=affected_hosts-" \
  | python3 -c "import sys,json; [print(i['id'], i['name'], i['total_hosts']) for i in json.load(sys.stdin)['results']]"
```

### Known issues

| Issue | Workaround |
|---|---|
| The repository ships `rhtpa_api_endpoint` as `https` | [Step 1](#step-1-set-the-rhtpa-api-scheme) |
| `rhtpa_oidc_client_secret` is committed in plain text | Move it to `vars/vault.yml` (see [Credentials](#credentials)) |
| `configure.yml` creates `CVE Correlation` without a vault credential | Attach `VaultCreds` (see [Step 4](#step-4-launch-cve-correlation-from-controller)) |
| The package URL is fixed to one purl | Edit `playbooks/correlate_cve.yml` per component |
| On ansible-core 2.19 or later, `affected_hosts_detail` stays a JSON string and the HTML host table renders one row per character | Use an execution environment with ansible-core earlier than 2.19, or build the list with a loop instead of a templated string |
| Re-runs never remove hosts | Delete stale hosts or the inventory after each remediation cycle |

## Next Steps

- Feed this inventory into remediation with [Automated vulnerability remediation with Lightwell and Ansible](README-AAP-LightWell-AO.md), which patches OS packages and rebuilds application containers.
- When no fix is available, follow the compensating-control path in [Automated CVE response and compliance verification with CME](README-CME.md), which this play names in `recommended_action`.
- Return to the [Security automation use cases](security-use-cases.md) to pick the next Crawl/Walk/Run step.
{% endraw %}
