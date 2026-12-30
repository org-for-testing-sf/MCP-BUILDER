# Transport Selection

Pick one transport per server. Do not expose the same tool twice under different transports in the first version.

## Decision

| Need | Transport |
| :--- | :--- |
| Developer runs the server on their machine | stdio |
| Secrets stay in the local environment | stdio |
| Several people or agents share one deployment | Streamable HTTP |
| The process should scale without session affinity | Stateless Streamable HTTP |
| The client is a desktop app that spawns a subprocess | stdio |

## stdio

- The client launches the process and speaks JSON-RPC on stdin/stdout.
- Logs go to stderr. Anything written to stdout corrupts the protocol stream.
- Read tokens from the environment. Do not put them in tool arguments.
- One process serves one user. That is the right model for a local API token.

## Streamable HTTP

- Bind a single MCP endpoint. Keep the server stateless: no in-memory session map required to finish a tool call.
- Authenticate every request. Bearer tokens or OAuth access tokens belong in the `Authorization` header, not in tool arguments.
- Reject unexpected `Host` headers when the process sits behind a framework adapter.
- Return the same error shape for auth failures (`401`) and for tool-level failures so the client can tell them apart.

## What not to add yet

- Server-sent progress notifications, unless a single call regularly runs longer than 10 seconds.
- Resources and prompts, until the tool list is validated and the evaluations pass.
- A second language port of the same server.

## Local client entry

`.mcp.json` at the skill root shows a read-only stdio entry for an orders server. Copy that shape into the real project and point `command` at the built server. Leave write tools out of the read-only entry.
