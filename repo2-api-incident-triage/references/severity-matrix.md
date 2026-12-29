# Incident Severity Matrix

| Severity | Definition | Impact Scope | Response SLA | Update Frequency |
| :--- | :--- | :--- | :--- | :--- |
| **SEV-1 (Critical)** | Core service or API is entirely offline, security breach, or widespread data corruption. | Affects > 25% of all active API consumers or core revenue path. | Immediate (under 5 min) | Every 15 minutes |
| **SEV-2 (Major)** | Major business capability severely impaired with no viable workaround. | Affects 5%–25% of users, or latency > 5x SLO for critical endpoints. | Under 15 min | Every 30 minutes |
| **SEV-3 (Moderate)** | Non-critical functionality degraded; viable workaround exists. | Affects < 5% of users or non-critical peripheral services. | Under 1 hour | Every 2 hours |
| **SEV-4 (Minor)** | Minor inconvenience, cosmetic defect, or documentation error. | Single tenant edge-case or non-blocking defect. | Next business day | On resolution |

## Escalation Triggers

An incident must be automatically upgraded to a higher severity if:
1. Two or more independent services begin cascading failures.
2. The incident root cause remains unidentified after 45 minutes of active investigation.
3. Database replication lag or disk usage exceeds critical safety thresholds (> 90%).
