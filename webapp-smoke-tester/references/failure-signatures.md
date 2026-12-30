# Failure Signatures

Match the script's `FAIL` or `ERROR` line to a cause before changing the app.

| Script result | Typical cause | Next check |
| :--- | :--- | :--- |
| `ERROR connect` | Dev server is not running, or `base_url` uses the wrong port | Confirm the process and the port in the plan |
| `FAIL status` expected 200 got 404 | Route path drifted, or a base path prefix is missing | Compare `path` with the router table |
| `FAIL status` expected 200 got 302 | Auth redirect. The check hit a protected page with no session | Point the check at a public route, or mark the redirect as the expected status |
| `FAIL status` expected 200 got 500 | Unhandled exception on that route | Read the server log for the same path |
| `FAIL body` | Template or copy changed, or the check looks for a client-rendered string | Search the server-rendered source. Client-only text will not be in the HTML |
| `FAIL header` | Security header or content type regressed | Compare the header name case-insensitively; values are compared trimmed |

## What a smoke plan does not prove

- It does not click through a browser or run JavaScript.
- A `200` with the expected substring can still hide a broken client bundle.
- Authenticated flows need a session cookie. This skill does not collect or store one. If a check needs a cookie, put the cookie name in the plan only for a local server and keep the value out of git.

## Adding a check after a bug

Write the check so it fails on the current build and passes after the fix.

```json
{
  "name": "invoice detail shows number",
  "path": "/invoices/inv_1001",
  "expect_status": 200,
  "expect_body_contains": "INV-1001"
}
```

Keep fixture ids in the path. Avoid asserting full HTML blocks that change with formatting.
