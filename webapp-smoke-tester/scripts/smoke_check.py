#!/usr/bin/env python3
"""Run or validate a local web app smoke plan.

A plan is JSON with base_url and checks. By default each check is requested
and compared to expect_status, expect_body_contains, and an optional header.
--validate-only checks the plan without opening a socket.
"""

from __future__ import annotations

import argparse
import json
import sys
import urllib.error
import urllib.request
from typing import Any
from urllib.parse import urlparse

ALLOWED_HOSTS = {"127.0.0.1", "localhost"}
ALLOWED_METHODS = {"GET", "HEAD"}


def load_plan(path: str) -> dict[str, Any]:
    with open(path, encoding="utf-8") as handle:
        data = json.load(handle)
    if not isinstance(data, dict):
        raise ValueError("plan root must be a JSON object")
    return data


def validate_plan(plan: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    base_url = plan.get("base_url")
    if not isinstance(base_url, str):
        errors.append("base_url must be a string.")
    else:
        parsed = urlparse(base_url)
        if parsed.scheme != "http" or parsed.hostname not in ALLOWED_HOSTS:
            errors.append("base_url must be http://127.0.0.1 or http://localhost, with an optional port.")
        if parsed.username or parsed.password or parsed.query or parsed.fragment:
            errors.append("base_url must not include userinfo, a query, or a fragment.")
        if parsed.path not in ("", "/"):
            errors.append("base_url must not include a path. Put paths on each check.")

    checks = plan.get("checks")
    if not isinstance(checks, list) or not checks:
        errors.append("checks must be a non-empty array.")
        return errors

    seen: set[str] = set()
    for index, check in enumerate(checks):
        label = f"checks[{index}]"
        if not isinstance(check, dict):
            errors.append(f"{label} must be an object.")
            continue
        name = check.get("name")
        if not isinstance(name, str) or not name.strip():
            errors.append(f"{label}.name must be a non-empty string.")
        elif name in seen:
            errors.append(f"Duplicate check name '{name}'.")
        else:
            seen.add(name)
            label = name

        path = check.get("path")
        if not isinstance(path, str) or not path.startswith("/") or "://" in path:
            errors.append(f"{label}.path must start with '/' and must not be an absolute URL.")

        method = check.get("method", "GET")
        if method not in ALLOWED_METHODS:
            errors.append(f"{label}.method must be GET or HEAD.")

        status = check.get("expect_status")
        if not isinstance(status, int) or not (100 <= status <= 599):
            errors.append(f"{label}.expect_status must be an integer from 100 to 599.")

        if "expect_body_contains" in check and not isinstance(check["expect_body_contains"], str):
            errors.append(f"{label}.expect_body_contains must be a string.")

        header = check.get("expect_header")
        if header is not None:
            if not isinstance(header, dict):
                errors.append(f"{label}.expect_header must be an object.")
            elif not isinstance(header.get("name"), str) or not header["name"].strip():
                errors.append(f"{label}.expect_header.name must be a non-empty string.")
            elif "value_contains" in header and not isinstance(header["value_contains"], str):
                errors.append(f"{label}.expect_header.value_contains must be a string.")

        if "follow_redirects" in check and not isinstance(check["follow_redirects"], bool):
            errors.append(f"{label}.follow_redirects must be a boolean.")

    return errors


def evaluate_response(
    check: dict[str, Any],
    status: int,
    body: str,
    headers: dict[str, str],
) -> list[str]:
    failures: list[str] = []
    expected = check["expect_status"]
    if status != expected:
        failures.append(f"FAIL status expected {expected} got {status}")

    needle = check.get("expect_body_contains")
    if isinstance(needle, str) and needle not in body:
        failures.append(f"FAIL body missing {needle!r}")

    header = check.get("expect_header")
    if isinstance(header, dict):
        actual = headers.get(header["name"].lower(), "")
        expected_part = header.get("value_contains", "")
        if expected_part.lower() not in actual.lower():
            failures.append(
                f"FAIL header {header['name']} missing {expected_part!r} (got {actual!r})"
            )
    return failures


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, hdrs, newurl):  # type: ignore[no-untyped-def]
        return None


def request_check(base_url: str, check: dict[str, Any], timeout: float) -> tuple[int, str, dict[str, str]]:
    url = base_url.rstrip("/") + check["path"]
    method = check.get("method", "GET")
    request = urllib.request.Request(url, method=method)
    handlers: list[Any] = []
    if not check.get("follow_redirects", False):
        handlers.append(_NoRedirect())
    opener = urllib.request.build_opener(*handlers)
    try:
        with opener.open(request, timeout=timeout) as response:
            raw = response.read() if method != "HEAD" else b""
            header_map = {key.lower(): value for key, value in response.headers.items()}
            return response.status, raw.decode("utf-8", errors="replace"), header_map
    except urllib.error.HTTPError as exc:
        raw = exc.read() if method != "HEAD" else b""
        header_map = {key.lower(): value for key, value in exc.headers.items()}
        return exc.code, raw.decode("utf-8", errors="replace"), header_map


def run_plan(plan: dict[str, Any], timeout: float) -> list[dict[str, Any]]:
    results: list[dict[str, Any]] = []
    for check in plan["checks"]:
        try:
            status, body, headers = request_check(plan["base_url"], check, timeout)
        except urllib.error.URLError as exc:
            results.append(
                {
                    "name": check["name"],
                    "ok": False,
                    "failures": [f"ERROR connect {exc.reason}"],
                }
            )
            continue
        failures = evaluate_response(check, status, body, headers)
        results.append({"name": check["name"], "ok": not failures, "status": status, "failures": failures})
    return results


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Validate and run a local web smoke plan.")
    parser.add_argument("plan", nargs="?", help="Path to the smoke plan JSON.")
    parser.add_argument("--validate-only", action="store_true", help="Check the plan and do not request URLs.")
    parser.add_argument("--json", action="store_true", help="Print results as JSON.")
    parser.add_argument("--timeout", type=float, default=5.0, help="Per-request timeout in seconds.")
    parser.add_argument("--self-test", action="store_true", help="Run built-in matcher checks and exit.")
    args = parser.parse_args(argv)

    if args.self_test:
        return run_self_test()
    if not args.plan:
        parser.error("plan path is required unless --self-test is set")

    try:
        plan = load_plan(args.plan)
    except (OSError, json.JSONDecodeError, ValueError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2

    errors = validate_plan(plan)
    if errors:
        for error in errors:
            print(f"ERROR plan: {error}", file=sys.stderr)
        return 2
    if args.validate_only:
        print(f"OK plan {args.plan} ({len(plan['checks'])} checks)")
        return 0

    results = run_plan(plan, args.timeout)
    failed = [item for item in results if not item["ok"]]
    if args.json:
        json.dump({"passed": len(results) - len(failed), "failed": len(failed), "results": results}, sys.stdout, indent=2)
        sys.stdout.write("\n")
    else:
        for item in results:
            if item["ok"]:
                print(f"PASS {item['name']} ({item['status']})")
            else:
                detail = "; ".join(item["failures"])
                print(f"FAIL {item['name']}: {detail}")
        print(f"{len(results) - len(failed)} passed, {len(failed)} failed")
    return 1 if failed else 0


def run_self_test() -> int:
    check = {
        "name": "health",
        "expect_status": 200,
        "expect_body_contains": "ok",
        "expect_header": {"name": "content-type", "value_contains": "text/plain"},
    }
    failures = evaluate_response(check, 500, "nope", {"content-type": "text/html"})
    kinds = {item.split()[1] for item in failures}
    if kinds != {"status", "body", "header"}:
        print(f"SELF-TEST FAILED: {failures}", file=sys.stderr)
        return 1
    if evaluate_response(check, 200, "ok", {"content-type": "text/plain; charset=utf-8"}):
        print("SELF-TEST FAILED: matching response was rejected", file=sys.stderr)
        return 1
    bad_plan = validate_plan({"base_url": "https://example.com", "checks": []})
    if not bad_plan:
        print("SELF-TEST FAILED: bad plan was accepted", file=sys.stderr)
        return 1
    print("SELF-TEST OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
