---
name: webapp-smoke-tester
description: Runs a small HTTP smoke plan against a local web app and classifies status, body, and header failures. Use when checking a dev server after a change, verifying health and key routes, or turning a bug report into a repeatable smoke plan.
version: 1.0.0
author: quality-engineering
license: Apache-2.0
compatibility: Python 3.11+; any local HTTP server
metadata:
  category: quality-engineering
  complexity: intermediate
  variety: asset-and-script-backed
tools:
  - name: smoke_check.py
    type: script
    description: Validates a smoke plan and optionally requests each path, comparing status and body
---

# Web App Smoke Tester

Check that a local web app still serves its critical routes after a change. A smoke plan is a JSON file of named HTTP checks. The script validates the plan, then requests each path and compares status code and a body substring.

## When to Use

- When a dev server is already running and a change should be checked before review.
- When a bug report names a URL and an expected status or a phrase on the page.
- When adding a health route and the routes a login or checkout flow depends on.
- When a failure needs a signature match before deeper debugging.

## Plan Shape

Start from [assets/smoke-plan.example.json](assets/smoke-plan.example.json).

```json
{
  "base_url": "http://127.0.0.1:3000",
  "checks": [
    {
      "name": "health",
      "path": "/health",
      "expect_status": 200,
      "expect_body_contains": "ok"
    }
  ]
}
```

`base_url` must be `http://127.0.0.1` or `http://localhost` with an optional port. Paths start with `/`. This skill checks a server you already started. It does not discover routes or submit credentials.

## Procedure

1. **Write or update the plan.** One check per route a user hits on the way to the feature: health, the page itself, and one API call the page makes. Keep the list under 15 checks.
2. **Validate the plan** before requesting anything:

   ```bash
   python3 scripts/smoke_check.py assets/smoke-plan.example.json --validate-only
   ```

3. **Run the checks** against the running server:

   ```bash
   python3 scripts/smoke_check.py path/to/smoke-plan.json
   python3 scripts/smoke_check.py path/to/smoke-plan.json --json
   ```

4. **Classify failures** with [references/failure-signatures.md](references/failure-signatures.md). Fix the first connection or 5xx failure before chasing missing body text.
5. **Re-run the same plan** after the fix. Do not add checks until the original plan passes.

## Reading Results

| Result | Meaning |
| :--- | :--- |
| `PASS` | Status matched and every required substring was present |
| `FAIL status` | HTTP status differed from `expect_status` |
| `FAIL body` | Status matched but `expect_body_contains` was absent |
| `FAIL header` | `expect_header` was set and the header was missing or different |
| `ERROR connect` | Nothing accepted the TCP connection |

Exit code `0` means every check passed. Exit code `1` means at least one check failed. Exit code `2` means the plan itself is invalid.

## Scope

- Assert status, a body substring, and an optional response header.
- Follow redirects only when the check sets `"follow_redirects": true`. Default is off, so an unexpected `302` stays visible.
- Timeout each request at 5 seconds.
