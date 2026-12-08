{% raw %}
<div class="guide-header">

<h1>Self-healing VMs on OpenShift</h1>

<span class="guide-type-badge guide-type-badge--solution"><i class="fas fa-check-circle" aria-hidden="true"></i> Solution Guide</span>

</div>

<style>
  div#toc {
    display: none;
  }
</style>

<div class="guide-hero-callout guide-hero-partner guide-hero-partner--openshift" role="img" aria-label="Ansible Automation Platform and Red Hat OpenShift">
  <img src="assets/images/logos/aap-ansible-icon.png" alt="" class="guide-hero-callout__icon" width="36" height="36">
  <span class="guide-hero-partner__plus" aria-hidden="true">+</span>
  <span class="guide-hero-partner__partner card-partner-logo-set">
    <img src="assets/images/logos/Logo-Red_Hat-OpenShift-A-Standard-RGB.Large_logo.jpeg" alt="Red Hat OpenShift" class="card-partner-logo card-partner-logo--light" width="106" height="36">
    <img src="assets/images/logos/Logo-Red_Hat-OpenShift-A-Reverse-RGB.Large_logo.jpeg" alt="" class="card-partner-logo card-partner-logo--dark" aria-hidden="true" width="106" height="36">
  </span>
</div>

## Overview

When a virtual machine on OpenShift Virtualization becomes unhealthy -- guest agent down, workload probe failing, node pressure, or storage attach issues -- teams still default to tickets and console access. Mean time to recovery stays high because detection, decision, and remediation live in different tools. This guide shows how **Event-Driven Ansible (EDA)**, **OpenShift**, and **Ansible Automation Platform (AAP)** form a closed loop: platform and guest signals trigger rulebooks, approved job templates remediate or evacuate the VM, and every step is audited in Controller.

<div class="guide-outcome">
<strong>Outcome:</strong> Self-healing VM infrastructure on OpenShift Virtualization -- EDA consumes health events, AAP runs governed remediations (restart, reconfigure, migrate, notify), and operators retain RBAC and approval gates.
</div>

- [Background](#background)
- [Solution](#solution)
- [Prerequisites](#prerequisites)
- [Self-healing VM workflow](#self-healing-vm-workflow)
- [Solution Walkthrough](#solution-walkthrough)
- [Validation](#validation)
- [Maturity Path](#maturity-path)
- [Summary](#summary)
- [Next Steps](#next-steps)

## Background

**OpenShift Virtualization** runs VMs as Kubernetes-native workloads. That means the same event fabric that watches pods and nodes can watch **VirtualMachine** and **VirtualMachineInstance** health. Alone, those events only page a human. Paired with **EDA**, they become triggers. Paired with **AAP**, they become **governed automation**: restart the guest, recreate a failed volume attach, cordon and evacuate, or open a change with full context.

Self-healing here does **not** mean unconstrained AI. It means:

1. Detect a known unhealthy state from OpenShift or monitoring
2. Match it in an EDA rulebook
3. Run an **approved** AAP job (or workflow with approval)
4. Verify the VM returns to Ready / guest-healthy

Start with high-confidence remediations (restart VMI, re-apply cloud-init config). Expand to migration and capacity actions as trust grows.

## Solution

### Executive summary

Self-healing VMs on OpenShift combine three Red Hat strengths. **OpenShift Virtualization** exposes VM lifecycle and health through the Kubernetes API and platform alerting. **Event-Driven Ansible** subscribes to those signals -- for example a VMI that never reaches Running, a guest agent heartbeat loss, or a node NotReady that hosts critical VMs -- and evaluates them in rulebooks without polling scripts. **Ansible Automation Platform** then executes the remediation your platform team already trusts: restart or recreate the VMI, apply a guest playbook, trigger a live migration away from a failing node, or enrich a ServiceNow/incident ticket before any destructive step. The result is self-healing infrastructure that is still auditable: every action is a Controller job with RBAC, credentials, and history. Crawl with manually launched jobs; Walk with EDA plus approvals; Run with broader automatic recovery inside policy.

### Components

- **OpenShift Virtualization** -- VM plane and API events
- **Event-Driven Ansible** -- rulebooks on health and lifecycle signals
- **Ansible Automation Platform** -- job templates, workflows, credentials, audit
- **Dynamic inventory** -- current VM targets sourced from the cluster, refreshed on every launch
- **Optional observability / ITSM** -- extra context and ticket updates

### Who Benefits

| Persona | Challenge | What They Gain |
|---------|-----------|----------------|
| **Virt / Platform Admin** | Unhealthy VMs wait on manual recovery | Automated restart/migrate paths with audit |
| **SRE** | VM incidents lack a standard runbook in automation | EDA + AAP patterns aligned to OpenShift events |
| **IT Manager** | Hard to show MTTR improvement for VM estates | Measurable job outcomes and maturity path |

**Recommended Demos and Self-Paced Labs:**

- Interactive walkthrough: <a target="_blank" href="https://app.arcade.software/share/Ce4FwI060iaYltYJYLHq">Managing OpenShift VMs with AAP</a>
- Interactive walkthrough: <a target="_blank" href="https://app.arcade.software/share/NHQztyi9saczG39JyMdz">Patching Red Hat Enterprise Linux VMs</a>

## Prerequisites

### Ansible Automation Platform

- **Ansible Automation Platform 2.5+** recommended (EDA + Controller); 2.4 minimum for Controller-only Crawl paths

### Featured Ansible Content Collections

| Collection | Type | Purpose |
|-----------|------|---------|
| <a target="_blank" href="https://console.redhat.com/ansible/automation-hub/repo/published/ansible/eda/">ansible.eda</a> | Certified | Rulebooks and Alertmanager / Kubernetes event sources |
| <a target="_blank" href="https://console.redhat.com/ansible/automation-hub/repo/published/kubernetes/core/">kubernetes.core</a> | Certified | VirtualMachine / VMI, snapshot, and migration objects |
| <a target="_blank" href="https://console.redhat.com/ansible/automation-hub/repo/published/redhat/openshift_virtualization/">redhat.openshift_virtualization</a> | Certified | `kubevirt_vm`, `kubevirt_vm_info`, and the inventory plugin |
| <a target="_blank" href="https://console.redhat.com/ansible/automation-hub/repo/published/ansible/controller/">ansible.controller</a> | Certified | Optional configuration-as-code for templates |

### External Systems

| System | Required | Purpose |
|--------|----------|---------|
| OpenShift cluster with Virtualization | Yes | VM platform under management |
| OpenShift credential in AAP | Yes | Bearer-token API access from the EE and the inventory source |
| Dynamic inventory source | Yes | Current VM targets for platform and guest remediations |
| Alertmanager (OpenShift monitoring) | Yes | Health signals into EDA |
| `VolumeSnapshotClass` for the VM storage class | For the snapshot gate | Pre-remediation restore points |
| Guest OS credentials | Optional | In-guest remediation jobs |
| ITSM (for example ServiceNow) | Optional | Ticket enrichment on notify-only paths |

> **Warning:** Remediation interrupts workloads.
>
> A restart, evacuation, or instance-type swap affects a running VM. Prove every remediation in a lab namespace first, keep approval gates on the destructive ones through Walk, and do not enable automatic action on a signal you have not seen fire correctly.

**Operational Impact:** High -- automated restart or migration affects running workloads; use approvals in Walk.

## Self-healing VM workflow

```mermaid
graph LR
  Evt([OpenShift / health event]) --> EDA[EDA rulebook]
  EDA --> Gate{Approval?}
  Gate -->|auto or approved| Snap[Snapshot restore point]
  Snap --> Act[Restart / evacuate / resize]
  Act --> Ver{Verify VM healthy}
  Ver -->|healthy| Done([Audit + notify])
  Ver -->|still unhealthy| Roll[Restore snapshot]
  Roll --> Esc([Escalate to operator])
```

An OpenShift or monitoring event reaches EDA. The rulebook selects a remediation path, optionally pausing for approval. AAP takes a restore point, mutates the VM or guest, and verifies the result. A healthy VM closes the loop with an audit record; a VM that is still unhealthy is restored to its pre-remediation state and handed to an operator rather than retried blindly.

## Solution Walkthrough

The walkthrough builds the loop in the order you should deploy it: targets and permissions first, then the approved actions, then the safety gate, then the events that fire them, and only then the verification and rollback that make automatic action defensible.

### Step 1: Build the VM inventory and credential path

**Operational Impact:** Low

Self-healing needs two things before any rulebook exists: a current list of VMs, and an identity allowed to act on them. A dynamic inventory sourced from OpenShift Virtualization supplies both -- platform objects for API-level remediation and guest hosts for in-guest fixes -- and refreshes on every job launch, so a VM created an hour ago is already a valid target.

In Automation controller, go to **Automation Execution → Infrastructure → Inventories**, create an inventory, then add a source:

| Setting | Value |
|---------|-------|
| Name | OpenShift Virtual Machines |
| Source | OpenShift Virtualization |
| Credential | OpenShift credential (bearer token) |
| Execution environment | EE containing the collections listed in Prerequisites |
| Update on launch | Enabled |
| Cache timeout | 0 seconds |

Scope the source to the namespaces you intend to heal:

```yaml
namespaces:
  - vms-prod
  - vms-staging
```

> **RBAC:** Credential injection.
>
> The AAP OpenShift credential injects `K8S_AUTH_HOST`, `K8S_AUTH_API_KEY`, and `K8S_AUTH_VERIFY_SSL` into the job environment. The `kubernetes.core` and `redhat.openshift_virtualization` modules read them automatically, so no auth parameters appear in the playbooks below. Only raw `ansible.builtin.uri` calls to the kubevirt subresource API need them passed explicitly.

Grant the service account behind that credential only the verbs the remediations use. The subresource verbs are easy to miss and are the most common cause of a `403` at remediation time:

```yaml
---
apiVersion: rbac.authorization.k8s.io/v1
kind: Role
metadata:
  name: aap-self-heal
  namespace: vms-prod
rules:
  - apiGroups: ["kubevirt.io"]
    resources: ["virtualmachines", "virtualmachineinstances"]
    verbs: ["get", "list", "watch", "patch", "update"]
  - apiGroups: ["subresources.kubevirt.io"]
    resources:
      - "virtualmachines/restart"
      - "virtualmachines/start"
      - "virtualmachines/stop"
    verbs: ["update"]
  - apiGroups: ["kubevirt.io"]
    resources: ["virtualmachineinstancemigrations"]
    verbs: ["get", "list", "create"]
  - apiGroups: ["snapshot.kubevirt.io"]
    resources: ["virtualmachinesnapshots", "virtualmachinerestores"]
    verbs: ["get", "list", "create"]
```

### Step 2: Map signals to approved actions

**Operational Impact:** Low

Decide what the platform is allowed to do before EDA can do it. Each row below is a contract: a signal, the single action it may trigger, the blast radius of that action, and whether a human stands in the way. Everything later in this guide implements one of these rows.

| Signal | Remediation | Job template | Blast radius | Snapshot first | Gate |
|--------|-------------|--------------|--------------|----------------|------|
| VMI restarting or migrating repeatedly | Graceful VM restart | VM Self-Heal -- Restart | One VM, seconds of downtime | Yes | None at Run |
| Node NotReady with running VMs | Live migrate VMs off the node | VM Self-Heal -- Evacuate Node | Every VM on the node | No (no disk mutation) | Approval |
| Sustained CPU or memory pressure | Swap to a larger instance type | VM Self-Heal -- Resize | One VM, restart on error | Yes | Approval |
| Any other kubevirt alert | Log and enrich a ticket | VM Self-Heal -- Notify | None | No | None |

> **Tip:** Keep the unknown path loud.
>
> The notify row is not filler. It is how you discover the signals worth automating next, and it keeps an unmatched alert from disappearing silently.

### Step 3: Build the approved remediation library

**Operational Impact:** Medium

Rather than one playbook per action, use a single entry playbook that runs a named task file. Each job template then differs only by its `task_file` and variables, which keeps the approved action list short, reviewable, and easy to grant RBAC against.

```yaml
---
- name: Run an approved VM remediation
  hosts: localhost
  connection: local
  gather_facts: false
  vars:
    ocp_host: "{{ lookup('env', 'K8S_AUTH_HOST') }}"
    ocp_token: "{{ lookup('env', 'K8S_AUTH_API_KEY') }}"
    ocp_verify_ssl: "{{ lookup('env', 'K8S_AUTH_VERIFY_SSL') | default(true, true) | bool }}"
  tasks:
    - name: Verify an approved task file was requested
      ansible.builtin.assert:
        that:
          - task_file is defined
          - task_file | length > 0
        fail_msg: >-
          No task_file supplied. This playbook runs approved remediation
          task files only.

    - name: Run the requested remediation
      ansible.builtin.include_tasks:
        file: "tasks/{{ task_file }}"
```

**Restart a VM (`tasks/restart_vm.yml`).** The kubevirt subresource API asks the VirtualMachine controller for an ordered shutdown and restart. This is the correct restart path -- patching `spec.running` on an already-running VM does nothing.

```yaml
---
- name: Get the VirtualMachine to restart
  redhat.openshift_virtualization.kubevirt_vm_info:
    namespace: "{{ vm_namespace }}"
    name: "{{ vm_name }}"
  register: vm_info

- name: Fail fast if the VM does not exist
  ansible.builtin.assert:
    that:
      - vm_info.resources | length == 1
    fail_msg: "VirtualMachine {{ vm_name }} not found in {{ vm_namespace }}."

- name: Restart the VM through the kubevirt subresource API
  ansible.builtin.uri:
    url: >-
      {{ ocp_host }}/apis/subresources.kubevirt.io/v1/namespaces/{{ vm_namespace }}/virtualmachines/{{ vm_name }}/restart
    method: PUT
    headers:
      Authorization: "Bearer {{ ocp_token }}"
    validate_certs: "{{ ocp_verify_ssl }}"
    status_code:
      - 202
  changed_when: true

- name: Wait for the VMI to return to Running
  kubernetes.core.k8s_info:
    api_version: kubevirt.io/v1
    kind: VirtualMachineInstance
    name: "{{ vm_name }}"
    namespace: "{{ vm_namespace }}"
  register: vmi_state
  until: >-
    vmi_state.resources | length > 0
    and vmi_state.resources[0].status.phase == "Running"
  retries: 30
  delay: 10
```

> **Tip:** When a graceful restart does not clear the fault.
>
> If the guest is wedged and the subresource call does not bring the VMI back, delete the VMI with `kubernetes.core.k8s` (`state: absent`, `kind: VirtualMachineInstance`) and let the VirtualMachine controller recreate it. Treat that as a harder action: it is an immediate power cycle with no ordered shutdown.

**Change power state (`tasks/power_vm.yml`).** The same subresource pattern covers stop and start, which the evacuation and restore paths both need.

```yaml
---
- name: Validate the requested power action
  ansible.builtin.assert:
    that:
      - vm_power_action in ['start', 'stop']
    fail_msg: "vm_power_action must be start or stop."

- name: Change VM power state through the subresource API
  ansible.builtin.uri:
    url: >-
      {{ ocp_host }}/apis/subresources.kubevirt.io/v1/namespaces/{{ vm_namespace }}/virtualmachines/{{ vm_name }}/{{ vm_power_action }}
    method: PUT
    headers:
      Authorization: "Bearer {{ ocp_token }}"
    validate_certs: "{{ ocp_verify_ssl }}"
    status_code:
      - 202
  changed_when: true
```

**Evacuate a node (`tasks/evacuate_node.yml`).** Live migration moves running VMs off a failing node without a guest restart.

```yaml
---
- name: Find every running VMI on the target node
  kubernetes.core.k8s_info:
    api_version: kubevirt.io/v1
    kind: VirtualMachineInstance
  register: all_vmis

- name: Select the VMIs to migrate
  ansible.builtin.set_fact:
    vmis_to_migrate: >-
      {{ all_vmis.resources
         | selectattr('status.nodeName', 'defined')
         | selectattr('status.nodeName', 'equalto', target_node)
         | selectattr('status.phase', 'equalto', 'Running')
         | list }}

- name: Report the evacuation plan
  ansible.builtin.debug:
    msg: >-
      Node {{ target_node }}: migrating {{ vmis_to_migrate | length }} VMs --
      {{ vmis_to_migrate | map(attribute='metadata.name') | list | join(', ') }}

- name: Request live migration for each VMI
  kubernetes.core.k8s:
    state: present
    definition:
      apiVersion: kubevirt.io/v1
      kind: VirtualMachineInstanceMigration
      metadata:
        generateName: "{{ item.metadata.name }}-evacuate-"
        namespace: "{{ item.metadata.namespace }}"
      spec:
        vmiName: "{{ item.metadata.name }}"
  loop: "{{ vmis_to_migrate }}"
  loop_control:
    label: "{{ item.metadata.name }}"

- name: Wait for each VM to land on another node
  kubernetes.core.k8s_info:
    api_version: kubevirt.io/v1
    kind: VirtualMachineInstance
    name: "{{ item.metadata.name }}"
    namespace: "{{ item.metadata.namespace }}"
  register: migrated_vmi
  until: >-
    migrated_vmi.resources | length > 0
    and migrated_vmi.resources[0].status.phase == "Running"
    and migrated_vmi.resources[0].status.nodeName != target_node
  retries: 60
  delay: 10
  loop: "{{ vmis_to_migrate }}"
  loop_control:
    label: "{{ item.metadata.name }}"
```

Create one job template per approved action. All of them point at the same playbook:

| Job template | `task_file` | Required variables | Approval node |
|--------------|-------------|--------------------|---------------|
| VM Self-Heal -- Restart | `restart_vm.yml` | `vm_name`, `vm_namespace` | None |
| VM Self-Heal -- Power | `power_vm.yml` | `vm_name`, `vm_namespace`, `vm_power_action` | None |
| VM Self-Heal -- Evacuate Node | `evacuate_node.yml` | `target_node` | Required |
| VM Self-Heal -- Resize | `resize_vm.yml` | `vm_name`, `vm_namespace`, `instance_type` | Required |
| VM Self-Heal -- Notify | `notify.yml` | `alert_payload` | None |

Each template uses the OpenShift credential from Step 1 and the OpenShift Virtual Machines inventory.

### Step 4: Take a restore point before acting

**Operational Impact:** Medium

Automatic remediation is only defensible if it is reversible. Before any action that can change disk state, snapshot the VM and carry the snapshot name forward so the verification step has something to roll back to.

```yaml
---
- name: Get the VirtualMachine to snapshot
  redhat.openshift_virtualization.kubevirt_vm_info:
    namespace: "{{ vm_namespace }}"
    name: "{{ vm_name }}"
  register: vm_info

- name: Create a pre-remediation snapshot
  kubernetes.core.k8s:
    state: present
    definition:
      apiVersion: snapshot.kubevirt.io/v1beta1
      kind: VirtualMachineSnapshot
      metadata:
        generateName: "{{ vm_name }}-preheal-"
        namespace: "{{ vm_namespace }}"
        labels:
          created-by: aap-self-heal
        ownerReferences:
          - apiVersion: kubevirt.io/v1
            kind: VirtualMachine
            name: "{{ vm_info.resources[0].metadata.name }}"
            uid: "{{ vm_info.resources[0].metadata.uid }}"
            blockOwnerDeletion: false
      spec:
        source:
          apiGroup: kubevirt.io
          kind: VirtualMachine
          name: "{{ vm_info.resources[0].metadata.name }}"
    wait: true
    wait_timeout: 300
    wait_condition:
      type: Ready
      status: "True"
  register: preheal_snapshot
  when: vm_info.resources | length == 1

- name: Publish the snapshot name to later workflow nodes
  ansible.builtin.set_stats:
    data:
      preheal_snapshot_name: "{{ preheal_snapshot.result.metadata.name }}"
  when: preheal_snapshot.changed
```

The `ownerReferences` block ties the snapshot to the VM, so deleting the VM cleans up its restore points. `set_stats` makes the generated name available to the verification and rollback nodes in the same workflow.

> **Warning:** The gate needs a VolumeSnapshotClass.
>
> `VirtualMachineSnapshot` never reaches `Ready` if the VM's storage class has no matching `VolumeSnapshotClass`. Confirm one exists before you enable the gate, and skip the gate for remediations that do not touch disk state, such as node evacuation.

> **Tip:** Snapshot API version.
>
> This guide uses `snapshot.kubevirt.io/v1beta1`, current for OpenShift Virtualization 4.14 and later. Older clusters serve `v1alpha1`. Check with `oc api-resources --api-group=snapshot.kubevirt.io`.

### Step 5: Wire EDA to the remediation library

**Operational Impact:** Medium

The rulebook is where signals become actions. Two sources cover the signal types that matter: Alertmanager for the platform's own alerting, and the Kubernetes API for VMI events that never reach Alertmanager.

Point the OpenShift monitoring stack at the EDA endpoint first:

```yaml
receivers:
  - name: eda-receiver
    webhook_configs:
      - url: "http://eda-activation.ansible-eda.svc:8000/endpoint"
        send_resolved: true

route:
  receiver: default
  routes:
    - match_re:
        alertname: "KubeVirt.*|KubeNode.*"
      receiver: eda-receiver
      group_wait: 30s
      group_interval: 5m
      repeat_interval: 1h
```

Then build the rulebook. Every rule maps to a job template from Step 3, throttles so one flapping VM cannot launch a queue of jobs, and passes exactly the variables that template expects:

```yaml
---
- name: Self-heal OpenShift Virtualization VMs
  hosts: all

  sources:
    - ansible.eda.alertmanager:
        host: 0.0.0.0
        port: 8000

    - ansible.eda.k8s:
        api_version: v1
        kind: Event
        namespace: "{{ watch_namespace | default('vms-prod') }}"
        field_selector: "involvedObject.kind=VirtualMachineInstance"

  rules:
    - name: Restart a VM that keeps migrating or failing
      condition: >-
        event.alerts is defined
        and event.alerts | length > 0
        and event.alerts[0].status == "firing"
        and event.alerts[0].labels.alertname == "KubeVirtVMIExcessiveMigrations"
      throttle:
        once_within: 10 minutes
        group_by:
          - event.alerts[0].labels.name
          - event.alerts[0].labels.namespace
      action:
        run_job_template:
          name: "VM Self-Heal -- Restart"
          organization: Default
          job_args:
            extra_vars:
              vm_name: "{{ event.alerts[0].labels.name }}"
              vm_namespace: "{{ event.alerts[0].labels.namespace }}"
              task_file: restart_vm.yml
              alert_name: "{{ event.alerts[0].labels.alertname }}"

    - name: Evacuate VMs from a node that went NotReady
      condition: >-
        event.alerts is defined
        and event.alerts | length > 0
        and event.alerts[0].status == "firing"
        and event.alerts[0].labels.alertname == "KubeNodeNotReady"
      throttle:
        once_within: 15 minutes
        group_by:
          - event.alerts[0].labels.node
      action:
        run_job_template:
          name: "VM Self-Heal -- Evacuate Node (Approval)"
          organization: Default
          job_args:
            extra_vars:
              target_node: "{{ event.alerts[0].labels.node }}"
              task_file: evacuate_node.yml
              alert_name: "{{ event.alerts[0].labels.alertname }}"

    - name: Log any other kubevirt alert for review
      condition: >-
        event.alerts is defined
        and event.alerts | length > 0
        and event.alerts[0].status == "firing"
        and event.alerts[0].labels.alertname is match("KubeVirt.*", ignorecase=true)
      action:
        run_job_template:
          name: "VM Self-Heal -- Notify"
          organization: Default
          job_args:
            extra_vars:
              alert_payload: "{{ event.alerts[0] | to_json }}"
              task_file: notify.yml
```

The rulebook and the job templates share a variable contract. If these drift, the rule fires and the job fails on an undefined variable:

| Rulebook `extra_vars` | Consumed by | Source label |
|-----------------------|-------------|--------------|
| `vm_name` | `restart_vm.yml`, snapshot, verify | `alerts[0].labels.name` |
| `vm_namespace` | `restart_vm.yml`, snapshot, verify | `alerts[0].labels.namespace` |
| `target_node` | `evacuate_node.yml` | `alerts[0].labels.node` |
| `task_file` | entry playbook dispatch | Set per rule |
| `alert_payload` | `notify.yml` | Whole alert object |

> **Warning:** Confirm alert names against your cluster.
>
> Alert names vary by OpenShift Virtualization version, and a rule that matches nothing fails silently. List what your cluster actually ships before trusting a condition: `oc get prometheusrules -n openshift-cnv -o jsonpath='{range .items[*].spec.groups[*].rules[*]}{.alert}{"\n"}{end}' | sort -u`

### Step 6: Verify the result, and roll back when it fails

**Operational Impact:** High

A remediation that reports success is not the same as a healthy VM. Verify independently, and treat a failed verification as a signal to restore and escalate rather than retry.

```yaml
---
- name: Verify VM health after remediation
  hosts: localhost
  connection: local
  gather_facts: false
  tasks:
    - name: Wait for the VMI to report Running
      kubernetes.core.k8s_info:
        api_version: kubevirt.io/v1
        kind: VirtualMachineInstance
        name: "{{ vm_name }}"
        namespace: "{{ vm_namespace }}"
      register: vmi_health
      until: >-
        vmi_health.resources | length > 0
        and vmi_health.resources[0].status.phase == "Running"
      retries: 30
      delay: 10

    - name: Confirm the guest agent is reporting
      ansible.builtin.assert:
        that:
          - vmi_health.resources[0].status.guestOSInfo is defined
          - vmi_health.resources[0].status.guestOSInfo.id is defined
        fail_msg: >-
          Guest agent not reporting on {{ vm_name }} after remediation.
        success_msg: >-
          Guest healthy on {{ vm_name }}
          ({{ vmi_health.resources[0].status.guestOSInfo.id | default('unknown') }}).

    - name: Confirm the VM has a network address
      ansible.builtin.assert:
        that:
          - vmi_health.resources[0].status.interfaces | length > 0
          - vmi_health.resources[0].status.interfaces[0].ipAddress is defined
        fail_msg: "No interface with an IP address on {{ vm_name }}."

    - name: Record the verification result on the VM
      kubernetes.core.k8s:
        state: present
        merge_type: strategic-merge-patch
        definition:
          apiVersion: kubevirt.io/v1
          kind: VirtualMachine
          metadata:
            name: "{{ vm_name }}"
            namespace: "{{ vm_namespace }}"
            annotations:
              self-heal-last-verified: "{{ now(utc=true).isoformat() }}"
              self-heal-last-result: "healthy"
```

When verification fails, restore the snapshot taken in Step 4. A restore requires the VM to be stopped, so the task stops it, restores, and starts it again:

```yaml
---
- name: Stop the VM before restoring
  redhat.openshift_virtualization.kubevirt_vm:
    name: "{{ vm_name }}"
    namespace: "{{ vm_namespace }}"
    state: present
    run_strategy: Halted
    wait: true

- name: Restore the pre-remediation snapshot
  kubernetes.core.k8s:
    state: present
    definition:
      apiVersion: snapshot.kubevirt.io/v1beta1
      kind: VirtualMachineRestore
      metadata:
        generateName: "{{ vm_name }}-rollback-"
        namespace: "{{ vm_namespace }}"
      spec:
        target:
          apiGroup: kubevirt.io
          kind: VirtualMachine
          name: "{{ vm_name }}"
        virtualMachineSnapshotName: "{{ preheal_snapshot_name }}"
    wait: true
    wait_timeout: 600
    wait_condition:
      type: Ready
      status: "True"

- name: Start the VM again
  redhat.openshift_virtualization.kubevirt_vm:
    name: "{{ vm_name }}"
    namespace: "{{ vm_namespace }}"
    state: present
    run_strategy: Always
    wait: true
```

Wire the pieces together as a Controller workflow so the failure edge is explicit:

1. **Snapshot** -- restore point, publishes `preheal_snapshot_name`
2. **Remediate** -- the job template the rule selected
3. **Verify** -- on success, the loop is closed and the job history is the audit record
4. **Restore** -- on verification failure only
5. **Notify** -- always runs after restore, so a human picks up a VM automation could not heal

### Step 7: Extend to capacity, and escalate trust

**Operational Impact:** Medium

Not every unhealthy VM needs a restart. Sustained resource pressure is better answered by giving the VM more capacity, which an instance-type swap does without rebuilding the VM:

```yaml
---
- name: Swap the VM to a larger instance type
  redhat.openshift_virtualization.kubevirt_vm:
    name: "{{ vm_name }}"
    namespace: "{{ vm_namespace }}"
    state: present
    run_strategy: RestartOnError
    instancetype:
      name: "{{ instance_type }}"
      revisionName: ""
  register: resize_result

- name: Wait for the VM to settle on the new instance type
  kubernetes.core.k8s_info:
    api_version: kubevirt.io/v1
    kind: VirtualMachineInstance
    name: "{{ vm_name }}"
    namespace: "{{ vm_namespace }}"
  register: resized_vmi
  until: >-
    resized_vmi.resources | length > 0
    and resized_vmi.resources[0].status.phase == "Running"
  retries: 30
  delay: 10
```

Setting `revisionName: ""` clears the pinned instance-type revision so the VM picks up the new definition.

Whatever the action, cap how often automation may apply it to the same VM. An annotation counter turns an endless restart loop into an escalation:

```yaml
- name: Read the remediation counter
  ansible.builtin.set_fact:
    self_heal_count: >-
      {{ vm_info.resources[0].metadata.annotations['self-heal-count']
         | default('0') | int }}

- name: Escalate instead of remediating again
  ansible.builtin.fail:
    msg: >-
      {{ vm_name }} has been remediated {{ self_heal_count }} times and still
      reports unhealthy. Automation is stopping; this needs an operator.
  when: self_heal_count | int >= max_remediation_attempts | default(3) | int
```

Then raise automation's authority one level at a time:

| Trust level | What EDA does | Move on when |
|-------------|---------------|--------------|
| **Notify only** | Runs the notify template; no changes | Every alert you see would have triggered the right action |
| **Approve then act** | Triggers a workflow with an approval node | Approvers stop finding false positives |
| **Auto with limits** | Acts directly, with throttles and the attempt counter | A month of clean runs on that pattern |
| **Broad self-healing** | Adds node-level actions such as evacuation | Verification and rollback have proven themselves under load |

> **Tip:** Escalate per pattern, not per platform.
>
> A restart rule can earn automatic action long before node evacuation does. Keep each signal at its own trust level.

## Validation

Validate the loop in the order it runs: permissions, then the remediation on its own, then the event that triggers it.

### Test

Confirm the service account can reach the subresource API, which is the permission most often missing:

```bash
# Should print yes
oc auth can-i update virtualmachines --subresource=restart -n vms-prod \
  --as=system:serviceaccount:vms-prod:aap-self-heal

# Snapshot support for the VM storage class
oc get volumesnapshotclass
oc api-resources --api-group=snapshot.kubevirt.io
```

Run the remediation by hand before any rule points at it. In Automation controller, launch **VM Self-Heal -- Restart** with `vm_name` and `vm_namespace`, then watch the VM:

```bash
oc get vmi rhel9-vm1 -n vms-prod -o wide
oc get virtualmachinesnapshot -n vms-prod -l created-by=aap-self-heal
```

Finally, replay an alert at the EDA endpoint and confirm the rule fires exactly once:

```bash
curl -X POST http://eda-activation.ansible-eda.svc:8000/endpoint \
  -H "Content-Type: application/json" \
  -d '{
    "alerts": [{
      "status": "firing",
      "labels": {
        "alertname": "KubeVirtVMIExcessiveMigrations",
        "name": "rhel9-vm1",
        "namespace": "vms-prod",
        "severity": "warning"
      }
    }]
  }'
```

Confirm the resulting job in **Automation Execution → Jobs**, filtered on the template name. To script that check, query the Controller API with a token instead:

```bash
curl -sk -H "Authorization: Bearer ${CONTROLLER_TOKEN}" \
  "https://${CONTROLLER_HOST}/api/v2/jobs/?name=VM+Self-Heal+--+Restart&order_by=-created&page_size=1"
```

### Expected Result

```text
$ oc auth can-i update virtualmachines --subresource=restart -n vms-prod \
    --as=system:serviceaccount:vms-prod:aap-self-heal
yes

$ oc get vmi rhel9-vm1 -n vms-prod -o wide
NAME        AGE   PHASE     IP            NODENAME     READY
rhel9-vm1   3m    Running   10.128.2.41   worker-02    True

$ oc get virtualmachinesnapshot -n vms-prod -l created-by=aap-self-heal
NAME                     SOURCEKIND       SOURCENAME   PHASE       READYTOUSE
rhel9-vm1-preheal-8rk2d  VirtualMachine   rhel9-vm1    Succeeded   true
```

| Check | Pass criteria | Typical time |
|-------|---------------|--------------|
| Subresource RBAC | `oc auth can-i` returns `yes` | Immediate |
| Snapshot gate | `READYTOUSE` is `true` | Under 2 minutes |
| Restart remediation | Subresource call returns `202`; VMI back to `Running` | 1 to 3 minutes |
| Verification | Guest agent reports and the VMI has an IP | Under 1 minute after Running |
| EDA rule | One job per replayed alert, inside the throttle window | Under 60 seconds |
| Rollback path | Forced verification failure produces a `VirtualMachineRestore` that reaches `Ready` | Under 10 minutes |

### Troubleshooting

| Symptom | Likely Cause | Fix |
|---------|-------------|-----|
| Rule never fires | Alert name does not exist on this cluster, or Alertmanager is not routed to EDA | List real names with the `prometheusrules` query in Step 5; replay the payload with `curl` |
| Restart returns `403` | Service account lacks the subresource verb | Add `virtualmachines/restart` under `subresources.kubevirt.io` as in Step 1 |
| Restart returns `404` | Wrong namespace, VM name, or subresource API version | Confirm with `oc get vm -n <namespace>`; check `oc api-resources --api-group=subresources.kubevirt.io` |
| Job fails on an undefined variable | Rulebook `extra_vars` drifted from the template | Reconcile against the variable contract table in Step 5 |
| Snapshot never reaches `Ready` | No `VolumeSnapshotClass` for the VM storage class | Create one for your CSI driver, or skip the gate for non-disk remediations |
| Inventory is empty | `namespaces` source variable or credential scope is wrong | Re-sync the source; confirm the service account can list VMs in those namespaces |
| Same VM remediated repeatedly | Missing throttle or attempt counter | Add `throttle.once_within` with `group_by`, and the annotation guard from Step 7 |
| Remediation succeeds but the VM stays unhealthy | Root cause is storage or node, not the guest | Let verification fail, restore the snapshot, and escalate instead of retrying |

## Maturity Path

| Maturity | Description |
|----------|-------------|
| **Crawl** | Operators run approved VM remediation jobs from AAP manually |
| **Walk** | EDA triggers remediations with approval on migrate/destructive actions |
| **Run** | Broader auto-heal set, node evacuate, and verification with escalation policy |

## Summary

Self-healing VMs on OpenShift use EDA to listen, AAP to act under governance, and OpenShift Virtualization as the platform that makes VM health observable as API events. The loop this guide builds is deliberately conservative: a dynamic inventory keeps targets current, a least-privilege service account bounds what automation may do, an approved remediation library keeps the action list short and reviewable, a snapshot gate makes disk-changing actions reversible, and independent verification decides whether the incident is closed or handed back to an operator with the VM restored to where it started. That combination is what makes automatic action defensible in production -- not the speed of the restart, but the fact that every step is bounded, audited, and undoable.

## Next Steps

1. Read the category foundation: [Virtualization automation with Ansible](README-Virtualization.md).
2. Watch <a target="_blank" href="https://app.arcade.software/share/Ce4FwI060iaYltYJYLHq">Managing OpenShift VMs with AAP</a> and <a target="_blank" href="https://app.arcade.software/share/NHQztyi9saczG39JyMdz">Patching Red Hat Enterprise Linux VMs</a> to see the job templates in action.
3. For broader event-driven patterns across the VM estate, see [Event-driven remediation](README-Virtualization-Use-Case-09-Event-Driven-Remediation.md).
4. Align guest and OS remediation with [AIOps automation with Ansible](README-AIOps.md) when VM issues are part of a broader ops loop.
5. Add monitoring and ITSM partners from the catalog when enrichment or ticketing is required.
{% endraw %}
