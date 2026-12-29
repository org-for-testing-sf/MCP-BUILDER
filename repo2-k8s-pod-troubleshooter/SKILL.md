---
name: repo2-k8s-pod-troubleshooter
description: Diagnoses and troubleshoots unhealthy Kubernetes pods in CrashLoopBackOff, OOMKilled, ImagePullBackOff, or Pending states. Use when debugging failing pods, checking container exit codes, parsing pod logs, or analyzing Kubernetes events.
version: 2.1.0
author: agent-registry
license: Apache-2.0
compatibility: Kubernetes 1.25+, OpenShift 4.12+
metadata:
  category: cloud-infrastructure
  complexity: complex
  variety: full-featured-enterprise
tools:
  - name: collect_diagnostics.py
    type: script
    description: Python diagnostic collector that parses pod YAML, restart counts, and previous termination reasons
  - name: parse_events.sh
    type: script
    description: Shell script extracting warning events, backoffs, and scheduling failures for a namespace
  - name: kubernetes-mcp
    type: mcp
    required: false
    description: Model Context Protocol server exposing read-only cluster inspection endpoints (pods, logs, events)
---

# Kubernetes Pod Troubleshooter

Enterprise diagnostics and remediation skill for recovering unhealthy Kubernetes workloads and triaging container lifecycle failures.

## When to Use

- When pods enter `CrashLoopBackOff`, `OOMKilled`, `Error`, or `Terminating` states.
- When newly deployed pods are stuck in `Pending` or `ImagePullBackOff`.
- When investigating unexpected container restarts in production clusters.
- When generating structured incident post-mortems for cluster failures.

## Diagnostic Flowchart

```
                 [Pod Degraded / Not Ready]
                              │
               ┌──────────────┴──────────────┐
               ▼                             ▼
       [CrashLoopBackOff]               [Pending]
               │                             │
    Exit Code 137? (OOMKilled)      Node Unschedulable?
         │           │                     │
       Yes           No                 Inspect
        │            │               Node Resources,
   See oomkill     Check Exit Code   Taints/Tolerations,
   guide in        in crashloop      PVC Mounts
   references/     guide
```

## Integrated Tools & Dependencies

1. **MCP Server Integration (`.mcp.json`)**:
   - Declares access to the cluster's read-only Kubernetes MCP server for dynamic queries (`get_pod_status`, `get_pod_logs`, `list_events`).

2. **Diagnostic Collector (`scripts/collect_diagnostics.py`)**:
   - Parses `kubectl get pod -o json` outputs to pinpoint exit codes, restart reasons, and last state changes:
     ```bash
     kubectl get pod my-app-58b9cf6d-abcd -n default -o json | python3 scripts/collect_diagnostics.py
     ```

3. **Event Parser (`scripts/parse_events.sh`)**:
   - Isolates warning events and schedule failures in the target namespace:
     ```bash
     ./scripts/parse_events.sh <namespace>
     ```

## Failure Mode Reference Guides

- **Out of Memory (OOMKilled)**: Consult [references/oomkill-troubleshooting.md](references/oomkill-troubleshooting.md) for JVM heap alignment, Linux cgroup memory limits, and leak isolation.
- **CrashLoopBackOff & Exit Codes**: Consult [references/crashloopbackoff-guide.md](references/crashloopbackoff-guide.md) to decode exit codes `1`, `137`, `139`, and `143`.
- **Known Signatures**: Compare container error messages against [assets/common-k8s-signatures.json](assets/common-k8s-signatures.json).

## Incident Reporting

When remediation is complete, format the findings using the template at [assets/triage-summary-template.md](assets/triage-summary-template.md).
