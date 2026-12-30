# Python Server (FastMCP)

Use this guide for a new Python server. The package is `mcp`. The entrypoint is one module that registers tools and runs over stdio.

## Project

```text
orders_server/
├── pyproject.toml
└── src/orders_server/server.py
```

Depend on `mcp`. Pin it in `pyproject.toml`. Keep the HTTP client (`httpx` is a solid default) in a separate module from tool registration.

## Server module

```python
import os
import httpx
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("orders")
BASE = os.environ["ORDERS_API_BASE"]
TOKEN = os.environ["ORDERS_API_TOKEN"]


def client() -> httpx.Client:
    return httpx.Client(
        base_url=BASE,
        headers={"Authorization": f"Bearer {TOKEN}"},
        timeout=10.0,
    )


@mcp.tool()
def list_orders(customer_id: str, status: str = "open", limit: int = 20, cursor: str | None = None) -> str:
    """List orders for a customer, newest first.

    Use when the user asks for recent or open orders and the customer id is known.
    """
    params = {"customer_id": customer_id, "status": status, "limit": limit}
    if cursor:
        params["cursor"] = cursor
    response = client().get("/orders", params=params)
    response.raise_for_status()
    return response.text


if __name__ == "__main__":
    mcp.run()
```

## Rules for this stack

- Read `ORDERS_API_BASE` and `ORDERS_API_TOKEN` from the environment at startup. Fail fast if either is missing.
- Docstrings become the tool description. Include when to call the tool.
- Type hints become the input schema. Use `Literal[...]` for enums and default values for optional fields.
- Catch `httpx.HTTPStatusError` and raise a message that names the parameter and the next tool. Do not return the raw response body when it may contain secrets.
- Log to stderr only.

## Check

```bash
python -m py_compile src/orders_server/server.py
python3 scripts/validate_tool_manifest.py path/to/tools.json
```

Then connect with MCP Inspector (`npx @modelcontextprotocol/inspector`) and call `list_orders` against fixture data.
