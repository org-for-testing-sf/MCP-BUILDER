---
name: repo2-openapi-governance-linter
description: Lints and governs OpenAPI 3.x and Swagger definitions against enterprise API design standards, security baselines, and URL conventions. Use when reviewing API specifications, checking REST endpoint conventions, or running Spectral rulesets.
version: 2.0.0
author: agent-registry
license: Apache-2.0
compatibility: OpenAPI 3.0, OpenAPI 3.1, Swagger 2.0
metadata:
  category: api-governance
  complexity: intermediate
  variety: asset-and-script-backed
tools:
  - name: lint_spec.py
    type: script
    description: Python script validating OpenAPI YAML/JSON specs against governance rules
---

# OpenAPI Governance Linter

Enforces enterprise-grade API style guidelines, security requirements, and semantic accuracy across RESTful service specifications.

## When to Use

- When reviewing a newly authored or modified OpenAPI (`openapi.yaml`, `openapi.json`, or Swagger) file.
- When validating that URL paths use `kebab-case` and plural resource nouns.
- When ensuring every operation defines explicit 4xx and 5xx error response schemas.
- When verifying that security schemes (`OAuth2`, `bearerAuth`) are properly assigned to endpoints.

## Bundled Assets & Tools

This skill bundles production-ready governance assets:

1. **`assets/spectral-ruleset.yaml`**: Standard Spectral ruleset enforcing:
   - Operation descriptions, tags, and summary completeness.
   - Resource path kebab-case convention (e.g., `/user-accounts`, not `/userAccounts` or `/user_accounts`).
   - Standard HTTP response codes (`200`/`201`, `400`, `401`, `403`, `404`, `500`).
   - Explicit security scheme requirements for mutating verbs (`POST`, `PUT`, `PATCH`, `DELETE`).

2. **`assets/api-design-checklist.json`**: Machine-readable checklist scoring API design maturity.

3. **`scripts/lint_spec.py`**: Lightweight, standalone Python evaluator executing core rules without requiring an external Node.js/npm Spectral install.
   ```bash
   python3 scripts/lint_spec.py path/to/openapi.yaml
   python3 scripts/lint_spec.py path/to/openapi.json --json
   ```

4. **`references/naming-standards.md`**: Guide to URI path conventions, plural nouns, query parameter naming, and error payloads (RFC 7807 / RFC 9457).

## Core Governance Rules

| Rule ID | Severity | Constraint |
| :--- | :--- | :--- |
| `API-001` | ERROR | All URI paths must use plural nouns and `kebab-case` (e.g., `/order-items`, not `/orderItem`). |
| `API-002` | ERROR | Every mutating operation (`POST`, `PUT`, `PATCH`, `DELETE`) must declare a `security` requirement. |
| `API-003` | ERROR | Every operation must declare at least one 2xx and one 4xx or 5xx response. |
| `API-004` | WARNING | Operations must provide both `summary` and `description` fields. |
| `API-005` | WARNING | Error responses (4xx, 5xx) should adhere to RFC 7807 `application/problem+json` or enterprise error schema. |
