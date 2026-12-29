# Agent Registry Skills Developer Catalog (`agent-registry-skills-dev`)

Reference repository providing production-ready implementations of **Agent Skills** conforming to the open [Agent Skills Specification](https://agentskills.io) and MuleSoft Agent Registry architecture (**ADR-021: Support Skills in Agent Registry**).

---

## What is an Agent Skill?

An **Agent Skill** is a task-specific procedural playbook extending AI agent capabilities through a standardized filesystem interface. Structurally, a Skill is an isolated directory containing:

1. **`SKILL.md` (Required)**: Structured YAML frontmatter (`name` and `description` at minimum, matching the enclosing directory name) and a markdown body detailing instructions, procedures, and operational guidelines.
2. **`scripts/` (Optional)**: Supporting executable code (e.g., Python, Bash, Node.js) for deterministic checks or automated operations.
3. **`references/` (Optional)**: Deep-dive documentation, domain schemas, error codes, and troubleshooting runbooks.
4. **`assets/` (Optional)**: Reusable templates, checklists, configuration fragments, and static assets.
5. **Tool Declarations (Optional)**: Model Context Protocol (`.mcp.json`) or script tool definitions.

Crucially, **a Skill is not an agent, not an MCP server, and not an API**. Skills are versioned, executable context playbooks that instruct agents on how to execute tasks and coordinate underlying tools.

---

## Skill Varieties in this Repository

This repository demonstrates **5 distinct varieties and folder structures** of skills:

```
agent-registry-skills-dev/
├── README.md
├── conventional-commit-helper/            # [Variety 1] Simple / Minimalist single-file skill
│   └── SKILL.md
│
├── api-incident-triage/                   # [Variety 2] Reference-heavy procedural playbook
│   ├── SKILL.md
│   └── references/
│       ├── severity-matrix.md
│       ├── http-5xx-runbook.md
│       └── escalation-paths.md
│
├── db-migration-verifier/                 # [Variety 3] Executable script-backed skill
│   ├── SKILL.md
│   ├── scripts/
│   │   ├── verify_migrations.py
│   │   └── check_lock_risk.sh
│   └── references/
│       └── dangerous-ddl-patterns.md
│
├── openapi-governance-linter/             # [Variety 4] Asset & template-driven governance skill
│   ├── SKILL.md
│   ├── assets/
│   │   ├── spectral-ruleset.yaml
│   │   └── api-design-checklist.json
│   ├── scripts/
│   │   └── lint_spec.py
│   └── references/
│       └── naming-standards.md
│
└── k8s-pod-troubleshooter/                # [Variety 5] Full-featured enterprise skill
    ├── SKILL.md
    ├── .mcp.json                          # Declared MCP tool dependencies (Kubernetes MCP)
    ├── assets/
    │   ├── triage-summary-template.md     # Incident report markdown template
    │   └── common-k8s-signatures.json     # Error pattern definitions
    ├── references/
    │   ├── oomkill-troubleshooting.md     # Memory issue runbook
    │   └── crashloopbackoff-guide.md     # Crashloop analysis guide
    └── scripts/
        ├── collect_diagnostics.py         # Pod log & event collector script
        └── parse_events.sh
```

---

## Detailed Skill Catalog

| Skill Name | Variety | Description | Bundled Subfolders / Assets |
| :--- | :--- | :--- | :--- |
| **`conventional-commit-helper`** | Single-file | Analyzes diffs and formats semantic conventional commits with breaking change detection. | Standalone `SKILL.md` |
| **`api-incident-triage`** | Reference-backed | Operational runbook for triaging production 5xx errors and latency regressions. | `references/` (`severity-matrix.md`, `http-5xx-runbook.md`, `escalation-paths.md`) |
| **`db-migration-verifier`** | Script-backed | Verifies SQL and Liquibase migrations for lock risks and zero-downtime safety. | `scripts/` (`verify_migrations.py`, `check_lock_risk.sh`), `references/` (`dangerous-ddl-patterns.md`) |
| **`openapi-governance-linter`** | Asset- & Script-backed | Lints OpenAPI 3.x specifications against enterprise naming, security, and schema rules. | `assets/` (`spectral-ruleset.yaml`, `api-design-checklist.json`), `scripts/` (`lint_spec.py`), `references/` (`naming-standards.md`) |
| **`k8s-pod-troubleshooter`** | Enterprise Full-Featured | Diagnoses unhealthy Kubernetes pods in CrashLoopBackOff, OOMKilled, or Pending states. | `.mcp.json`, `assets/` (templates & signatures), `references/` (guides), `scripts/` (diagnostics & events) |

---

## Official Guidelines & Authoring Rules

Every skill in this repository complies strictly with official authoring guidelines:

### 1. Directory & File Naming
- The directory name must match the `name` attribute in the `SKILL.md` frontmatter exactly.
- Names must be lowercase, alphanumeric, and hyphen-separated (e.g., `k8s-pod-troubleshooter`).
- The entrypoint file must be named `SKILL.md` (uppercase).

### 2. Frontmatter Standards
```yaml
---
name: <kebab-case-name>                 # Required: matches enclosing folder
description: <1-2 sentences>            # Required: third person, what it does AND when to use it
version: 1.0.0                          # Semver specification version
author: <team-or-org>                   # Author / Maintainer
license: Apache-2.0                     # SPDX license identifier
compatibility: <platforms/versions>     # Environment requirements
metadata:
  category: <category-slug>
  complexity: <simple|intermediate|complex>
  variety: <single-file|reference-backed|script-backed|asset-backed|full-featured>
tools:                                  # Optional tool declarations
  - name: <tool-name>
    type: <script|cli|mcp|api>
    description: <summary>
---
```

### 3. Progressive Disclosure
- `SKILL.md` acts as the orchestrator and decision tree.
- Complex background context, error codes, and lengthy runbooks live in `references/`.
- Reusable templates and static configurations live in `assets/`.
- Deterministic commands and automation live in `scripts/`.

---

## Agent Registry Ingestion Compatibility (ADR-021)

This repository is designed for automated ingestion via the **MuleSoft Agent Scanner Configuration Service** (`GitHubScannerService`):

- **Innermost Boundary Detection**: Each skill directory is scanned and packaged into an isolated `specification/skill.zip` and published as an independent Exchange asset.
- **Byte-Deterministic Bundling**: Scripts and files are normalized for reproducible hash reconciliation.
- **Dual Ingestion Parity**: Compatible with both automated GitHub repository scans and manual drag-and-drop `.zip` / `SKILL.md` uploads through the Omni UI.
