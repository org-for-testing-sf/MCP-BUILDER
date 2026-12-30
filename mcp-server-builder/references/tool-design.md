# Tool Design

Design the tool list from user tasks, then map each tool onto one upstream call.

## Naming

- Prefix with a verb: `list_`, `get_`, `search_`, `create_`, `update_`, `cancel_`.
- Use the resource noun in the singular after `get_` and `create_`, and in the plural after `list_`.
- Keep one service prefix only when a server exposes more than one product (`billing_list_invoices`). A single-service server does not need the prefix.
- Never encode the HTTP method or path (`get_v1_orders_id`).

## Descriptions

Write two sentences:

1. What the tool returns or changes.
2. When the agent should call it, including the identifier it must already have.

Put an example value in each property description (`ord_123`, not "the id").

## Schemas

- `inputSchema.type` is `object`.
- Every property has `type` and `description`.
- `required` lists only properties the upstream API rejects when omitted.
- Use `enum` when the API accepts a closed set. Do not invent values.
- Bound integers with `minimum` and `maximum`. Default `limit` to 20 and cap it at 50 unless the API documents a different cap.

## Pagination

`list_*` and `search_*` tools accept:

| Field | Role |
| :--- | :--- |
| `limit` | Page size. Default 20. |
| `cursor` | Opaque token from the previous response. Omit on the first page. |

Return `next_cursor` as `null` when the page is the last one. Do not ask the agent to compute offsets unless the upstream API has no cursor.

## Annotations

Set these on every tool:

| Annotation | Set `true` when |
| :--- | :--- |
| `readOnlyHint` | The call does not create, update, or delete upstream state |
| `destructiveHint` | The call cancels, deletes, or is hard to undo |
| `idempotentHint` | Repeating the same arguments does not create a second effect |
| `openWorldHint` | The tool talks to a system outside the conversation |

## Errors

Return an actionable message, not the raw upstream body.

```text
customer_id "cust_999" was not found. Call list_customers with the email, then retry get_order.
```

Include the parameter name, the rejected value, and the tool to call next. Do not include tokens, stack traces, or upstream URLs that contain secrets.

## Response shape

Prefer a short JSON object with stable keys over a paragraph. Include the identifiers the next tool will need (`order_id`, `next_cursor`). Truncate long text fields and say they were truncated.
