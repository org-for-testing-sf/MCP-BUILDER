# Sample Skills

Five skills for exercising a skill importer. Each directory is one skill: a `SKILL.md` playbook plus the references, scripts, and assets that playbook names. They follow the PLATFORM-SKILLS layout (`SKILL.md`, `references/`, `scripts/`, `assets/`, optional `.mcp.json`).

The workflows are original. `mcp-server-builder` is the closest in purpose to the public [mcp-builder](https://github.com/anthropics/skills/tree/main/skills/mcp-builder) skill: a phased guide, language notes, and a checker script.

## Layout

```
.
├── README.md
├── mcp-server-builder/
│   ├── SKILL.md
│   ├── .mcp.json
│   ├── assets/
│   ├── references/
│   │   └── guides/
│   └── scripts/
├── webapp-smoke-tester/
│   ├── SKILL.md
│   ├── assets/
│   ├── references/
│   └── scripts/
├── spreadsheet-model-review/
│   ├── SKILL.md
│   ├── assets/
│   ├── references/
│   └── scripts/
├── accessibility-markup-review/
│   ├── SKILL.md
│   ├── assets/
│   ├── references/
│   └── scripts/
└── release-notes-drafter/
    └── SKILL.md
```

## Catalog

| Skill | Owner | What it does | Bundled files |
| :--- | :--- | :--- | :--- |
| `mcp-server-builder` | agent-platform | Designs an MCP server: tool names, transport, language guides, manifest checks, and read-only evaluations. | `.mcp.json`, `assets/`, `references/`, `scripts/` |
| `webapp-smoke-tester` | quality-engineering | Validates and runs a localhost HTTP smoke plan. | `assets/`, `references/`, `scripts/` |
| `spreadsheet-model-review` | data-platform | Reviews a CSV export for duplicate headers, ragged rows, and mixed types. | `assets/`, `references/`, `scripts/` |
| `accessibility-markup-review` | frontend-platform | Scans HTML for missing labels, names, and non-interactive click targets. | `assets/`, `references/`, `scripts/` |
| `release-notes-drafter` | developer-experience | Drafts customer-facing release notes from a merged change list. | `SKILL.md` only |

## Checks

From the repo root:

```bash
python3 mcp-server-builder/scripts/validate_tool_manifest.py mcp-server-builder/assets/example-tool-manifest.json
python3 mcp-server-builder/scripts/validate_tool_manifest.py --self-test

python3 webapp-smoke-tester/scripts/smoke_check.py webapp-smoke-tester/assets/smoke-plan.example.json --validate-only
python3 webapp-smoke-tester/scripts/smoke_check.py --self-test

python3 spreadsheet-model-review/scripts/review_workbook.py spreadsheet-model-review/assets/sample-ledger.csv
python3 spreadsheet-model-review/scripts/review_workbook.py --self-test

python3 accessibility-markup-review/scripts/scan_markup.py accessibility-markup-review/assets/sample-page.html
python3 accessibility-markup-review/scripts/scan_markup.py --self-test
```

The ledger and the sample page are supposed to fail the review. The manifest and the smoke plan are supposed to pass validation.
