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

When a virtual machine on OpenShift Virtualization becomes unhealthy, the problem is often inside the guest: a service that failed to come back, configuration that drifted, or packages that are overdue for patching. Teams still default to tickets and console access for those, so mean time to recovery stays high because detection, decision, and remediation live in different tools. This guide shows how **Ansible Automation Platform (AAP)** and **OpenShift Virtualization** form a closed loop: health signals reach an Event-Driven Ansible rulebook, approved job templates carry out the remediation, and every step is audited in AAP.

<div class="guide-outcome">
<strong>Outcome:</strong> Self-healing VM infrastructure on OpenShift Virtualization. AAP consumes health events, runs governed remediations such as patching, configuration re-apply, and controlled restarts, and operators retain RBAC and approval gates.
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

**OpenShift Virtualization** runs VMs as Kubernetes-native workloads. That means the same event fabric that watches pods and nodes can watch **VirtualMachine** and **VirtualMachineInstance** health. Alone, those events only page a human. Paired with **AAP**, they become governed automation: patch the guest, re-apply a configuration that drifted, restart a VM that stopped responding, or open a change with full context before anything destructive happens.

Self-healing here does not mean unconstrained automation. It means:

1. Detect a known unhealthy state from OpenShift or monitoring
2. Match it in a rulebook
3. Run an **approved** AAP job, or a workflow with approval
4. Verify the VM returns to Ready and guest-healthy

Start with high-confidence remediations such as re-applying a managed configuration file. Expand to patching and capacity changes as trust grows.

### What AAP should automate, and what it should not

OpenShift already self-heals the platform. It reschedules workloads, handles node failure, and restarts infrastructure pods without help. Automation that duplicates those behaviors adds risk and no value, and two systems acting on the same fault at the same time is worse than either acting alone.

| Condition | Who handles it |
|-----------|----------------|
| VM pod not ready, failed scheduling, node NotReady | OpenShift Virtualization and the cluster |
| Storage attach failures and volume rescheduling | OpenShift and the CSI driver |
| Guest service failed or configuration drifted | AAP |
| Missing security patches on the guest | AAP |
| Guest unresponsive and needing a controlled reboot | AAP |
| Capacity change for a VM under sustained pressure | AAP |

The rest of this guide automates the bottom four rows and deliberately routes the top two to a notification path instead.

## Solution

### Executive summary

Self-healing VMs on OpenShift combine two Red Hat strengths. **OpenShift Virtualization** exposes VM lifecycle and health through the Kubernetes API and platform alerting. **Ansible Automation Platform** subscribes to those signals with Event-Driven Ansible rulebooks, which evaluate conditions without polling scripts, and then runs the remediation your platform team already trusts: patch the guest inside a maintenance window, re-apply a configuration that drifted, restart a VM that stopped responding, change capacity for a VM under pressure, or enrich an incident ticket before any destructive step. The result is self-healing infrastructure that is still auditable, because every action is an AAP job with RBAC, credentials, and history. Crawl with manually launched jobs, Walk with event-triggered jobs plus approvals, and Run with broader automatic recovery inside policy.

### Components

- **OpenShift Virtualization** for the VM plane and API events
- **Ansible Automation Platform** for rulebooks, job templates, workflows, credentials, and audit
- **Dynamic inventory** for current VM targets, refreshed on every launch
- **Optional observability and ITSM** for extra context and ticket updates

### Who Benefits

| Persona | Challenge | What They Gain |
|---------|-----------|----------------|
| **Virt / Platform Admin** | Unhealthy VMs wait on manual recovery | Automated guest and configuration recovery with audit |
| **SRE** | VM incidents lack a standard runbook in automation | AAP patterns aligned to OpenShift events |
| **IT Manager** | Hard to show MTTR improvement for VM estates | Measurable job outcomes and maturity path |

**Recommended Demos and Self-Paced Labs:**

- Interactive walkthrough: <a target="_blank" href="https://app.arcade.software/share/Ce4FwI060iaYltYJYLHq">Managing OpenShift VMs with AAP</a>
- Interactive walkthrough: <a target="_blank" href="https://app.arcade.software/share/NHQztyi9saczG39JyMdz">Patching Red Hat Enterprise Linux VMs</a>

## Prerequisites

### Ansible Automation Platform

- **Ansible Automation Platform 2.5+** with Automation controller and Event-Driven Ansible enabled

### Featured Ansible Content Collections

| Collection | Type | Purpose |
|-----------|------|---------|
| <a target="_blank" href="https://console.redhat.com/ansible/automation-hub/repo/published/ansible/eda/">ansible.eda</a> | Certified | Rulebooks and Alertmanager event sources |
| <a target="_blank" href="https://console.redhat.com/ansible/automation-hub/repo/published/kubernetes/core/">kubernetes.core</a> | Certified | VirtualMachine, VMI, and snapshot objects |
| <a target="_blank" href="https://console.redhat.com/ansible/automation-hub/repo/published/redhat/openshift_virtualization/">redhat.openshift_virtualization</a> | Certified | `kubevirt_vm`, `kubevirt_vm_info`, and the inventory plugin |
| <a target="_blank" href="https://console.redhat.com/ansible/automation-hub/repo/published/redhat/rhel_system_roles/">redhat.rhel_system_roles</a> | Certified | Guest OS configuration on RHEL VMs |
| <a target="_blank" href="https://console.redhat.com/ansible/automation-hub/repo/published/ansible/controller/">ansible.controller</a> | Certified | Optional configuration-as-code for templates |

### External Systems

| System | Required | Purpose |
|--------|----------|---------|
| OpenShift cluster with Virtualization | Yes | VM platform under management |
| OpenShift credential in AAP | Yes | API access from the execution environment and the inventory source |
| Dynamic inventory source | Yes | Current VM targets for platform and guest remediations |
| Guest OS credential | Yes | In-guest patching and configuration remediation |
| Alertmanager, part of OpenShift monitoring | Yes | Health signals into the rulebook |
| `VolumeSnapshotClass` for the VM storage class | For the snapshot gate | Pre-remediation restore points |
| ITSM such as ServiceNow | Optional | Ticket enrichment on notify-only paths |

> **Warning:** Remediation interrupts workloads.
>
> Patching, a reboot, or an instance-type swap affects a running VM. Prove every remediation in a lab namespace first, keep approval gates on the destructive ones through Walk, and never enable automatic action on a signal you have not watched fire correctly.

## Self-healing VM workflow

```mermaid
graph LR
  Evt([OpenShift / health event]) --> Rule[AAP rulebook]
  Rule --> Gate{Approval?}
  Gate -->|auto or approved| Snap[Snapshot restore point]
  Snap --> Act[Patch / reconfigure / restart]
  Act --> Ver{Verify VM healthy}
  Ver -->|healthy| Done([Audit + notify])
  Ver -->|still unhealthy| Roll[Restore snapshot]
  Roll --> Esc([Escalate to operator])
```

An OpenShift or monitoring event reaches the rulebook. The rulebook selects a remediation path, optionally pausing for approval. AAP takes a restore point, remediates the VM or guest, and verifies the result. A healthy VM closes the loop with an audit record. A VM that is still unhealthy is restored to its pre-remediation state and handed to an operator rather than retried blindly.

## Solution Walkthrough

The walkthrough builds the loop in the order you should deploy it: targets and permissions first, then the approved actions, then the safety gate, then the events that fire them, and only then the verification and rollback that make automatic action defensible.

### Step 1: Build the VM inventory in AAP

Self-healing needs a current list of VMs before any rulebook exists. A dynamic inventory sourced from OpenShift Virtualization supplies both platform objects for API-level remediation and guest hosts for in-guest fixes, and it refreshes on every job launch, so a VM created an hour ago is already a valid target.

In Automation controller, go to **Automation Execution → Infrastructure → Inventories**, create an inventory, then add a source:

| Setting | Value |
|---------|-------|
| Name | OpenShift Virtual Machines |
| Source | OpenShift Virtualization |
| Credential | OpenShift credential |
| Execution environment | Execution environment containing the collections listed in Prerequisites |
| Update on launch | Enabled |
| Cache timeout | 0 seconds |

Scope the source to the namespaces you intend to heal:

```yaml
namespaces:
  - vms-prod
  - vms-staging
```

Attach the same OpenShift credential to every job template built later in this guide. The credential supplies the API endpoint and bearer token to the job, so the `kubernetes.core` and `redhat.openshift_virtualization` modules authenticate with no auth parameters in the playbooks.

### Step 2: Grant cluster permissions in OpenShift

This step happens on the cluster, not in AAP. The service account behind the OpenShift credential needs permission for exactly the actions the remediations perform, and nothing more. The subresource verbs are easy to miss and are the most common cause of a `403` at remediation time.

Apply this with `oc` against each namespace you listed in Step 1:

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
  - apiGroups: ["snapshot.kubevirt.io"]
    resources: ["virtualmachinesnapshots", "virtualmachinerestores"]
    verbs: ["get", "list", "create"]
```

> **RBAC:** Keep the role namespaced.
>
> A namespaced `Role` plus a `RoleBinding` per healed namespace keeps automation out of namespaces nobody approved. Reach for a `ClusterRole` only when you genuinely heal the whole estate, and review it the way you would review production access.

### Step 3: Map signals to approved actions

Decide what automation is allowed to do before anything can trigger it. Each row below is a contract: a signal, the single action it may trigger, the blast radius of that action, and whether a human stands in the way. Everything later in this guide implements one of these rows.

| Signal | Remediation | Job template | Blast radius | Snapshot first | Gate |
|--------|-------------|--------------|--------------|----------------|------|
| Managed configuration drifted or its service stopped | Re-apply configuration and restart the service | VM Self-Heal Reapply Config | One service on one VM | No | None at Run |
| Guest security updates overdue | Patch inside a maintenance window | VM Self-Heal Patch | One VM, possible reboot | Yes | Approval |
| Guest not responding while the VM still runs | Controlled VM restart | VM Self-Heal Restart | One VM, seconds of downtime | Yes | None at Run |
| Sustained CPU or memory pressure | Swap to a larger instance type | VM Self-Heal Resize | One VM, restart on error | Yes | Approval |
| Anything the cluster owns, such as scheduling or node failure | Log and enrich a ticket | VM Self-Heal Notify | None | No | None |

> **Tip:** Keep the unknown path loud.
>
> The notify row is not filler. It is how you discover which signals are worth automating next, and it keeps an alert that nothing matched from disappearing silently.

### Step 4: Build the approved remediation library

Rather than one playbook per action, use entry playbooks that run a named task file. Each job template then differs only by its `task_file` and variables, which keeps the approved action list short, reviewable, and easy to grant RBAC against.

Platform actions run against the cluster API:

```yaml
---
- name: Run an approved VM remediation
  hosts: localhost
  connection: local
  gather_facts: false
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

Guest actions run against hosts from the dynamic inventory, so they need their own entry playbook. Set the job template's **Limit** to the VM you are healing:

```yaml
---
- name: Run an approved guest remediation
  hosts: all
  become: true
  gather_facts: true
  tasks:
    - name: Run the requested remediation
      ansible.builtin.include_tasks:
        file: "tasks/{{ task_file }}"
```

**Re-apply a configuration that drifted (`tasks/reapply_config.yml`).** This is the highest confidence remediation in the library and the right place to start, because it is idempotent and its blast radius is one service.

```yaml
---
- name: Re-apply the managed configuration file
  ansible.builtin.template:
    src: "{{ config_template }}"
    dest: "{{ config_path }}"
    owner: root
    group: root
    mode: "0644"
  register: config_state

- name: Restart the service when configuration drifted
  ansible.builtin.service:
    name: "{{ guest_service }}"
    state: restarted
  when: config_state.changed

- name: Make sure the service is enabled and running
  ansible.builtin.service:
    name: "{{ guest_service }}"
    state: started
    enabled: true
```

**Patch the guest (`tasks/patch_vm.yml`).** Pair this with the snapshot gate in Step 5, because patching changes disk state.

```yaml
---
- name: Apply available security updates
  ansible.builtin.dnf:
    name: "*"
    state: latest
    security: true
    update_cache: true
  register: patch_result

- name: Reboot when the kernel was updated
  ansible.builtin.reboot:
    reboot_timeout: 600
  when: patch_result.results | select('search', 'kernel') | list | length > 0

- name: Collect service state after patching
  ansible.builtin.service_facts:

- name: Assert the application service returned
  ansible.builtin.assert:
    that:
      - ansible_facts.services[guest_service].state == 'running'
    fail_msg: "{{ guest_service }} is not running after patching."
```

**Restart a VM (`tasks/restart_vm.yml`).** The kubevirt subresource API asks the VirtualMachine controller for an ordered shutdown and restart. This is the correct restart path, because patching `spec.running` on an already running VM does nothing. The OpenShift credential attached to the job template supplies the API host and token.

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
      {{ OCP_HOST }}/apis/subresources.kubevirt.io/v1/namespaces/{{ vm_namespace }}/virtualmachines/{{ vm_name }}/restart
    method: PUT
    headers:
      Authorization: "Bearer {{ OCP_BEARER_TOKEN }}"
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
> If the guest is wedged and the subresource call does not bring the VMI back, delete the VMI with `kubernetes.core.k8s` (`state: absent`, `kind: VirtualMachineInstance`) and let the VirtualMachine controller recreate it. Treat that as a harder action, because it is an immediate power cycle with no ordered shutdown.

Create one job template per approved action. Platform actions use the first entry playbook, guest actions use the second:

| Job template | Entry playbook | `task_file` | Required variables | Approval node |
|--------------|----------------|-------------|--------------------|---------------|
| VM Self-Heal Reapply Config | Guest | `reapply_config.yml` | `guest_service`, `config_template`, `config_path` | None |
| VM Self-Heal Patch | Guest | `patch_vm.yml` | `guest_service` | Required |
| VM Self-Heal Restart | Platform | `restart_vm.yml` | `vm_name`, `vm_namespace` | None |
| VM Self-Heal Resize | Platform | `resize_vm.yml` | `vm_name`, `vm_namespace`, `instance_type` | Required |
| VM Self-Heal Notify | Platform | `notify.yml` | `alert_payload` | None |

Every template uses the OpenShift Virtual Machines inventory and the OpenShift credential from Step 1. Guest templates also need the guest OS credential.

### Step 5: Take a restore point before acting

Automatic remediation is only defensible if it is reversible. Before any action that can change disk state, such as patching, snapshot the VM and carry the snapshot name forward so the verification step has something to roll back to.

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
> `VirtualMachineSnapshot` never reaches `Ready` if the VM storage class has no matching `VolumeSnapshotClass`. Confirm one exists before you enable the gate, and skip the gate for remediations that do not touch disk state, such as re-applying a configuration file.

> **Tip:** Snapshot API version.
>
> This guide uses `snapshot.kubevirt.io/v1beta1`, current for OpenShift Virtualization 4.14 and later. Older clusters serve `v1alpha1`. Check with `oc api-resources --api-group=snapshot.kubevirt.io`.

### Step 6: Trigger remediations from health events

The rulebook is where signals become actions. Rather than hardcoding vendor alert names, have each alert declare the remediation it wants through a label. The alerting rule stays in OpenShift where the signal lives, the rulebook stays small, and adding a remediation never means editing a condition.

Define the alert with a `remediation` label in a `PrometheusRule`:

```yaml
---
apiVersion: monitoring.coreos.com/v1
kind: PrometheusRule
metadata:
  name: vm-guest-health
  namespace: vms-prod
spec:
  groups:
    - name: vm-guest-health
      rules:
        - alert: VMGuestServiceDown
          expr: up{job="vm-guests"} == 0
          for: 5m
          labels:
            severity: warning
            remediation: reapply-config
            vm_name: "{{ $labels.instance }}"
            vm_namespace: vms-prod
          annotations:
            summary: "Managed service stopped responding on {{ $labels.instance }}"
```

Point the monitoring stack at the rulebook endpoint:

```yaml
receivers:
  - name: aap-eda-receiver
    webhook_configs:
      - url: "http://eda-activation.ansible-eda.svc:8000/endpoint"
        send_resolved: true

route:
  receiver: default
  routes:
    - matchers:
        - remediation =~ ".+"
      receiver: aap-eda-receiver
      group_wait: 30s
      group_interval: 5m
      repeat_interval: 1h
```

Then route on the label. Every rule maps to a job template from Step 4, throttles so one flapping VM cannot launch a queue of jobs, and passes exactly the variables that template expects:

```yaml
---
- name: Self-heal OpenShift Virtualization VMs
  hosts: all

  sources:
    - ansible.eda.alertmanager:
        host: 0.0.0.0
        port: 8000

  rules:
    - name: Re-apply a configuration that drifted
      condition: >-
        event.alerts is defined
        and event.alerts | length > 0
        and event.alerts[0].status == "firing"
        and event.alerts[0].labels.remediation == "reapply-config"
      throttle:
        once_within: 10 minutes
        group_by:
          - event.alerts[0].labels.vm_name
      action:
        run_job_template:
          name: "VM Self-Heal Reapply Config"
          organization: Default
          job_args:
            limit: "{{ event.alerts[0].labels.vm_name }}"
            extra_vars:
              task_file: reapply_config.yml
              guest_service: "{{ event.alerts[0].labels.service | default('httpd') }}"

    - name: Restart a guest that stopped responding
      condition: >-
        event.alerts is defined
        and event.alerts | length > 0
        and event.alerts[0].status == "firing"
        and event.alerts[0].labels.remediation == "restart-vm"
      throttle:
        once_within: 15 minutes
        group_by:
          - event.alerts[0].labels.vm_name
          - event.alerts[0].labels.vm_namespace
      action:
        run_job_template:
          name: "VM Self-Heal Restart"
          organization: Default
          job_args:
            extra_vars:
              task_file: restart_vm.yml
              vm_name: "{{ event.alerts[0].labels.vm_name }}"
              vm_namespace: "{{ event.alerts[0].labels.vm_namespace }}"

    - name: Patch a guest through the approval workflow
      condition: >-
        event.alerts is defined
        and event.alerts | length > 0
        and event.alerts[0].status == "firing"
        and event.alerts[0].labels.remediation == "patch-vm"
      action:
        run_job_template:
          name: "VM Self-Heal Patch (Approval)"
          organization: Default
          job_args:
            limit: "{{ event.alerts[0].labels.vm_name }}"
            extra_vars:
              task_file: patch_vm.yml
              guest_service: "{{ event.alerts[0].labels.service | default('httpd') }}"

    - name: Log anything automation does not own
      condition: >-
        event.alerts is defined
        and event.alerts | length > 0
        and event.alerts[0].status == "firing"
        and event.alerts[0].labels.remediation is not defined
      action:
        run_job_template:
          name: "VM Self-Heal Notify"
          organization: Default
          job_args:
            extra_vars:
              task_file: notify.yml
              alert_payload: "{{ event.alerts[0] | to_json }}"
```

The rulebook and the job templates share a variable contract. If these drift, the rule fires and the job fails on an undefined variable:

| Alert label | Becomes | Consumed by |
|-------------|---------|-------------|
| `remediation` | Rule selector | Rulebook conditions |
| `vm_name` | Job limit or `vm_name` | Guest templates, `restart_vm.yml`, snapshot, verify |
| `vm_namespace` | `vm_namespace` | `restart_vm.yml`, snapshot, verify |
| `service` | `guest_service` | `reapply_config.yml`, `patch_vm.yml` |
| No `remediation` label | `alert_payload` | `notify.yml` |

> **Warning:** Do not label what the cluster already heals.
>
> Leave the `remediation` label off alerts for pod scheduling, node readiness, and storage attach. Those reach the notify path, which is what you want: OpenShift recovers the platform while AAP records that it happened. Two systems acting on the same fault is worse than either acting alone.

> **Tip:** Built-in alerts can be routed the same way.
>
> To add a shipped kubevirt alert to the loop, confirm the name first with `oc get prometheusrules -n openshift-cnv -o jsonpath='{range .items[*].spec.groups[*].rules[*]}{.alert}{"\n"}{end}' | sort -u`, then route it with its own `remediation` label.

### Step 7: Verify the result, and roll back when it fails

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

When verification fails, restore the snapshot taken in Step 5. A restore requires the VM to be stopped, so the task stops it, restores, and starts it again:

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

Wire the pieces together as a workflow template so the failure edge is explicit:

1. **Snapshot** takes the restore point and publishes `preheal_snapshot_name`
2. **Remediate** runs the job template the rule selected
3. **Verify** closes the loop on success, and the job history is the audit record
4. **Restore** runs on verification failure only
5. **Notify** always runs after a restore, so a human picks up a VM automation could not heal

### Step 8: Reuse the loop for day-2 work, and escalate trust

Once the loop exists, the same governed path is worth using for work that is not strictly healing. A VM under sustained resource pressure is not broken, it is undersized, and the right answer is a capacity change rather than a recovery action. Running it through the same snapshot, verification, and approval machinery means a routine right-sizing inherits the controls you built for incidents, and nothing in the estate changes a VM outside that path.

An instance-type swap adds capacity without rebuilding the VM:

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

Setting `revisionName` to an empty string clears the pinned instance-type revision so the VM picks up the new definition.

Whatever the action, cap how often automation may apply it to the same VM. An annotation counter turns an endless remediation loop into an escalation:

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
      reports unhealthy. Automation is stopping, and this needs an operator.
  when: self_heal_count | int >= max_remediation_attempts | default(3) | int
```

Then raise automation's authority one level at a time:

| Trust level | What automation does | Move on when |
|-------------|----------------------|--------------|
| **Notify only** | Runs the notify template, changes nothing | Every alert you see would have triggered the right action |
| **Approve then act** | Triggers a workflow with an approval node | Approvers stop finding false positives |
| **Auto with limits** | Acts directly, with throttles and the attempt counter | A month of clean runs on that pattern |
| **Broad self-healing** | Adds the higher-impact actions such as patching | Verification and rollback have proven themselves under load |

> **Tip:** Escalate per pattern, not per platform.
>
> Re-applying a configuration file can earn automatic action long before patching does. Keep each signal at its own trust level.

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

Confirm the inventory found the VMs, then run a remediation by hand before any rule points at it. In Automation controller, launch **VM Self-Heal Reapply Config** with a limit, then **VM Self-Heal Restart** with `vm_name` and `vm_namespace`, and watch the VM:

```bash
oc get vmi rhel9-vm1 -n vms-prod -o wide
oc get virtualmachinesnapshot -n vms-prod -l created-by=aap-self-heal
```

Finally, replay an alert at the rulebook endpoint and confirm the rule fires exactly once:

```bash
curl -X POST http://eda-activation.ansible-eda.svc:8000/endpoint \
  -H "Content-Type: application/json" \
  -d '{
    "alerts": [{
      "status": "firing",
      "labels": {
        "alertname": "VMGuestServiceDown",
        "remediation": "reapply-config",
        "vm_name": "rhel9-vm1",
        "vm_namespace": "vms-prod",
        "service": "httpd",
        "severity": "warning"
      }
    }]
  }'
```

Confirm the resulting job in **Automation Execution → Jobs**, filtered on the template name. To script that check, query the AAP API with a token instead:

```bash
curl -sk -H "Authorization: Bearer ${CONTROLLER_TOKEN}" \
  "https://${CONTROLLER_HOST}/api/v2/jobs/?name=VM+Self-Heal+Reapply+Config&order_by=-created&page_size=1"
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
NAME                      SOURCEKIND       SOURCENAME   PHASE       READYTOUSE
rhel9-vm1-preheal-8rk2d   VirtualMachine   rhel9-vm1    Succeeded   true
```

| Check | Pass criteria | Typical time |
|-------|---------------|--------------|
| Subresource RBAC | `oc auth can-i` returns `yes` | Immediate |
| Inventory sync | Healed namespaces list their VMs as hosts | Under 1 minute |
| Configuration remediation | Service running, second run reports no change | Under 1 minute |
| Snapshot gate | `READYTOUSE` is `true` | Under 2 minutes |
| Restart remediation | Subresource call returns `202`, VMI back to `Running` | 1 to 3 minutes |
| Verification | Guest agent reports and the VMI has an IP | Under 1 minute after Running |
| Rulebook | One job per replayed alert, inside the throttle window | Under 60 seconds |
| Rollback path | A forced verification failure produces a `VirtualMachineRestore` that reaches `Ready` | Under 10 minutes |

### Troubleshooting

| Symptom | Likely Cause | Fix |
|---------|-------------|-----|
| Rule never fires | Alert carries no `remediation` label, or the route does not match | Replay the payload with `curl`, then check the Alertmanager route matchers |
| Restart returns `403` | Service account lacks the subresource verb | Add `virtualmachines/restart` under `subresources.kubevirt.io` as in Step 2 |
| Restart returns `404` | Wrong namespace, VM name, or subresource API version | Confirm with `oc get vm -n <namespace>` and `oc api-resources --api-group=subresources.kubevirt.io` |
| Guest template cannot reach the VM | Missing guest credential, or the limit matched no host | Attach the guest OS credential, then re-sync the inventory and check the limit |
| Job fails on an undefined variable | Alert labels drifted from the template variables | Reconcile against the variable contract table in Step 6 |
| Snapshot never reaches `Ready` | No `VolumeSnapshotClass` for the VM storage class | Create one for your CSI driver, or skip the gate for remediations that do not touch disk |
| Inventory is empty | `namespaces` source variable or credential scope is wrong | Re-sync the source, then confirm the service account can list VMs in those namespaces |
| Same VM remediated repeatedly | Missing throttle or attempt counter | Add `throttle.once_within` with `group_by`, plus the annotation guard from Step 8 |
| Automation and the cluster both react | A platform-owned alert carries a `remediation` label | Remove the label so the alert reaches the notify path |

## Maturity Path

| Maturity | Description |
|----------|-------------|
| **Crawl** | Operators run approved VM remediation jobs from AAP manually |
| **Walk** | Health events trigger remediations, with approval on patching and capacity changes |
| **Run** | Broader auto-heal set with verification, rollback, and an escalation policy |

## Summary

Self-healing VMs on OpenShift use AAP to listen, decide, and act under governance, with OpenShift Virtualization as the platform that makes VM health observable as API events. The division of labor matters as much as the automation: OpenShift recovers the platform, and AAP recovers the guest. The loop this guide builds is deliberately conservative. A dynamic inventory keeps targets current, a least-privilege service account bounds what automation may do, an approved remediation library keeps the action list short and reviewable, a snapshot gate makes disk-changing actions reversible, and independent verification decides whether the incident is closed or handed back to an operator with the VM restored to where it started. That combination is what makes automatic action defensible in production, not the speed of the remediation but the fact that every step is bounded, audited, and undoable.

## Next Steps

1. Read the category foundation: [Virtualization automation with Ansible](README-Virtualization.md).
2. Watch <a target="_blank" href="https://app.arcade.software/share/Ce4FwI060iaYltYJYLHq">Managing OpenShift VMs with AAP</a> and <a target="_blank" href="https://app.arcade.software/share/NHQztyi9saczG39JyMdz">Patching Red Hat Enterprise Linux VMs</a> to see the job templates in action.
3. For broader event-driven patterns across the VM estate, see [Event-driven remediation](README-Virtualization-Use-Case-09-Event-Driven-Remediation.md).
4. Align guest and OS remediation with [AIOps automation with Ansible](README-AIOps.md) when VM issues are part of a broader ops loop.
5. Add monitoring and ITSM partners from the catalog when enrichment or ticketing is required.
{% endraw %}
