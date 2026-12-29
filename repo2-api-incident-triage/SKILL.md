---
name: repo2-api-incident-triage
description: Rapid incident diagnosis and remediation playbook for production API failures, error spikes, and latency regressions. Use when investigating 5xx errors, high API latency, service degradation, or triaging production outages.
version: 1.2.0
author: agent-registry
license: Apache-2.0
compatibility: Cloud & on-premise REST/gRPC API microservices
metadata:
  category: site-reliability-engineering
  complexity: intermediate
  variety: reference-backed
---

# API Incident Triage Playbook

A structured operational playbook for site reliability engineers and backend developers to triage, contain, and remediate production API incidents.

## When to Use

- When production error rates for an API endpoint exceed the 1% threshold.
- When p95/p99 response latency exceeds established service level objectives (SLOs).
- When investigating HTTP 500, 502, 503, or 504 surges across microservices or API gateways.
- When determining incident severity and identifying necessary escalation routes.

## Triage Workflow

```
[Alarm / Alert Triggered]
           │
           ▼
  1. Assess Severity ──────────► See references/severity-matrix.md
           │
           ▼
  2. Immediate Containment
     - Shed load / rate-limit traffic
     - Enable circuit breakers
     - Roll back recent deployments
           │
           ▼
  3. Root Cause Investigation ──► See references/http-5xx-runbook.md
     - Inspect Gateway edge status
     - Check upstream dependencies
     - Inspect JVM/Node heap & thread pool
           │
           ▼
  4. Escalate & Notify ────────► See references/escalation-paths.md
```

## Step 1: Rapid Severity Classification

Determine the incident tier based on business impact and error volume. Refer to [references/severity-matrix.md](references/severity-matrix.md) for full definitions:

- **SEV-1 (Critical)**: Complete outage or data corruption affecting >25% of traffic. Response SLA: 5 minutes.
- **SEV-2 (Major)**: Critical feature degraded, high error rate (5-25%), no workaround. Response SLA: 15 minutes.
- **SEV-3 (Moderate)**: Minor feature impaired, partial degradation with workaround. Response SLA: 1 hour.
- **SEV-4 (Low)**: Cosmetic issue, minimal business impact. Response SLA: 1 business day.

## Step 2: Containment Measures (Mitigate First, Debug Second)

Before digging into stack traces, reduce user-facing failure impact:
1. **Canary / Blue-Green Rollback**: If a deployment occurred within the past 2 hours, roll back immediately.
2. **Circuit Breaking**: If an external SaaS or database is failing, open circuit breakers to return graceful degraded responses.
3. **Traffic Shaping**: Apply rate-limiting at the ingress gateway to shed non-essential traffic.

## Step 3: Investigation Protocols

Consult [references/http-5xx-runbook.md](references/http-5xx-runbook.md) for error-specific diagnostic steps:
- **500 Internal Server Error**: Unhandled exception in application logic or database query timeout.
- **502 Bad Gateway**: Upstream container crashed, port mismatch, or network disconnection.
- **503 Service Unavailable**: Connection pool exhausted, thread pool starvation, or maintenance mode.
- **504 Gateway Timeout**: Slow database query, downstream third-party hang, or network latency.

## Step 4: Communication & Hand-off

Notify stakeholders and open the incident bridge following [references/escalation-paths.md](references/escalation-paths.md). Post status updates every 15 minutes for SEV-1 and every 30 minutes for SEV-2 until resolution.
