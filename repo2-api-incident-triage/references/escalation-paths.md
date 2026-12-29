# Incident Escalation Paths & Communication

## Escalation Channels by Service Tier

| Subsystem | Primary On-Call Group | Slack Channel | PagerDuty Schedule |
| :--- | :--- | :--- | :--- |
| **Edge & Ingress (Gateway, CDN)** | SRE-Edge | `#incident-edge-ops` | `pd-sre-edge-oncall` |
| **Core API Services** | Backend Platform | `#incident-core-api` | `pd-core-api-oncall` |
| **Data & Storage (Postgres, Redis, Kafka)** | Data Engineering | `#incident-data-infra` | `pd-data-infra-oncall` |
| **Authentication & IAM** | Security / IAM | `#incident-security` | `pd-iam-oncall` |

## Communication Templates

### Initial Stakeholder Notification (SEV-1 / SEV-2)
```text
[INCIDENT ALERT - <SEVERITY>]
Service: <Service Name>
Impact: <Brief description of customer/API impact>
Identified At: <Timestamp UTC>
Incident Commander: <Name / Handle>
Status: Investigating / Mitigating
Bridge Link: <Zoom/Meet Link>
Next Update: <Timestamp in 15/30 mins>
```

### Resolution Summary
```text
[INCIDENT RESOLVED - <SEVERITY>]
Service: <Service Name>
Outage Duration: <Minutes>
Root Cause: <1-2 sentences on primary cause>
Remediation Action: <What action stopped the impact>
Follow-up Items: Post-mortem ticket link (<Jira/GUS ID>)
```
