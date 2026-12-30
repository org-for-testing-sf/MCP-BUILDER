# TypeScript Server

New servers use `@modelcontextprotocol/server` (SDK v2). Tool schemas use Standard Schema, so Zod v4 fits. If `package.json` already depends on `@modelcontextprotocol/sdk`, stay on that v1 line until you schedule a migration. Do not import both in one project.

## Project

```text
orders-server/
├── package.json
├── tsconfig.json
└── src/server.ts
```

```bash
npm install @modelcontextprotocol/server zod
```

## stdio server

```typescript
import { McpServer } from "@modelcontextprotocol/server";
import { StdioServerTransport } from "@modelcontextprotocol/server/stdio";
import * as z from "zod/v4";

const server = new McpServer({ name: "orders", version: "1.0.0" });

server.registerTool(
  "list_orders",
  {
    description:
      "List orders for a customer, newest first. Use when the user asks for recent or open orders and the customer id is known.",
    inputSchema: z.object({
      customer_id: z.string().describe("Customer identifier, for example cust_123."),
      status: z.enum(["open", "paid", "cancelled"]).default("open"),
      limit: z.number().int().min(1).max(50).default(20),
      cursor: z.string().optional().describe("Opaque cursor from the previous page."),
    }),
  },
  async ({ customer_id, status, limit, cursor }) => {
    const url = new URL("/orders", process.env.ORDERS_API_BASE);
    url.searchParams.set("customer_id", customer_id);
    url.searchParams.set("status", status);
    url.searchParams.set("limit", String(limit));
    if (cursor) url.searchParams.set("cursor", cursor);

    const response = await fetch(url, {
      headers: { Authorization: `Bearer ${process.env.ORDERS_API_TOKEN}` },
    });
    if (!response.ok) {
      return {
        isError: true,
        content: [
          {
            type: "text",
            text: `customer_id ${customer_id} failed with HTTP ${response.status}. Check the id with list_customers, then retry list_orders.`,
          },
        ],
      };
    }
    return { content: [{ type: "text", text: await response.text() }] };
  },
);

async function main() {
  const transport = new StdioServerTransport();
  await server.connect(transport);
}

main();
```

## Rules for this stack

- Refuse to start when `ORDERS_API_BASE` or `ORDERS_API_TOKEN` is empty.
- Write logs with `console.error`. `console.log` writes to stdout and breaks stdio.
- Keep the upstream client in `src/orders-api.ts`. Tool handlers should only validate, call, and map errors.
- For a remote deployment, serve stateless Streamable HTTP with the SDK's HTTP transport and a framework adapter (`@modelcontextprotocol/express`, `@modelcontextprotocol/fastify`, or `@modelcontextprotocol/hono`). Do not invent a second protocol.

## Check

```bash
npm run build
npx @modelcontextprotocol/inspector
python3 scripts/validate_tool_manifest.py path/to/tools.json
```

v2 docs index: `https://ts.sdk.modelcontextprotocol.io/v2/llms.txt`. Protocol pages: fetch `https://modelcontextprotocol.io/` paths with a `.md` suffix when the site serves markdown.
