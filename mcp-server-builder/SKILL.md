---
name: mcp-server-builder
description: Designs and reviews Model Context Protocol servers that wrap an external API as a small set of well-described tools. Use when scaffolding an MCP server, naming tools, choosing stdio or Streamable HTTP, or writing read-only evaluations for a server.
version: 1.0.0
author: agent-platform
license: Apache-2.0
compatibility: MCP spec 2025-06-18 or later; Python mcp SDK; TypeScript @modelcontextprotocol/server (v2) or @modelcontextprotocol/sdk (existing v1 projects)
metadata:
  category: mcp-development
  complexity: complex
  variety: full-featured
tools:
  - name: validate_tool_manifest.py
    type: script
    description: Checks a tool manifest for naming, schema, pagination, and annotation rules
  - name: protocol-reference
    type: mcp
    required: false
    description: Optional local stdio server declaration in .mcp.json for exercising the tool surface while developing
---

# MCP Server Builder

Build an MCP server whose tools let an agent finish a real task against one upstream service. Prefer a small, complete tool surface over a thin wrapper for every HTTP route.

## When to Use

- When turning a REST or RPC API into tools an agent can call.
- When reviewing tool names, input schemas, or error text before publishing a server.
- When choosing stdio for a local server or Streamable HTTP for a remote one.
- When writing evaluations that prove an agent can answer a question with the tools.

## Build Flow

```
[Upstream API]
      │
      ▼
1. Inventory operations, auth, and pagination
      │
      ▼
2. Design tools ──────────────► references/tool-design.md
      │
      ▼
3. Choose transport ──────────► references/transport-selection.md
      │
      ├─ Python ───────────────► references/guides/python-fastmcp.md
      └─ TypeScript ───────────► references/guides/typescript-server.md
      │
      ▼
4. Validate the manifest ─────► scripts/validate_tool_manifest.py
      │
      ▼
5. Write 8–10 evaluations ────► references/evaluation-guide.md
```

## Procedure

1. **Inventory the API.** List the calls a person actually makes: list, get, create, update. Record auth (bearer, API key, OAuth), pagination (cursor or offset), idempotency keys, and rate limits. Drop admin and billing calls unless the user asked for them.
2. **Design tools before code.** One tool does one action. Names are `snake_case` with a verb prefix (`list_orders`, `get_order`). Read [references/tool-design.md](references/tool-design.md) and start from [assets/example-tool-manifest.json](assets/example-tool-manifest.json).
3. **Pick one transport.** Local single-user servers use stdio. Shared or remote servers use stateless Streamable HTTP. Decision table: [references/transport-selection.md](references/transport-selection.md). A sample client entry lives in [.mcp.json](.mcp.json).
4. **Implement in one language.** New TypeScript servers use `@modelcontextprotocol/server`. Stay on `@modelcontextprotocol/sdk` only when the repo already depends on it. Do not mix the two in one project.
5. **Validate the manifest** before writing more tools:

   ```bash
   python3 scripts/validate_tool_manifest.py assets/example-tool-manifest.json
   python3 scripts/validate_tool_manifest.py path/to/tools.json --strict
   ```

6. **Write evaluations** that are independent, read-only, and checkable. Template: [assets/evaluation-template.xml](assets/evaluation-template.xml). Rules: [references/evaluation-guide.md](references/evaluation-guide.md).

## Tool Quality Bar

| Check | Requirement |
| :--- | :--- |
| Name | `snake_case`, verb first, unique, 3–64 characters |
| Description | Says what the tool returns and when to call it |
| Schema | JSON Schema object; every property has a description |
| Lists | `list_*` and `search_*` accept `limit` and `cursor` |
| Annotations | `readOnlyHint` set; mutating tools also set `destructiveHint` |
| Errors | Name the bad parameter and the next valid call |

## Language Choice

| Situation | Use |
| :--- | :--- |
| New server, team writes TypeScript | [references/guides/typescript-server.md](references/guides/typescript-server.md) |
| New server, team writes Python | [references/guides/python-fastmcp.md](references/guides/python-fastmcp.md) |
| Repo already imports `@modelcontextprotocol/sdk` | Stay on that v1 package until a planned migration |
