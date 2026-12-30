#!/usr/bin/env python3
"""Validate an MCP tool manifest against the server-builder rules.

The manifest is a JSON document with name, version, and tools. See
assets/tool-manifest.schema.json and assets/example-tool-manifest.json.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from typing import Any

NAME_RE = re.compile(r"^[a-z][a-z0-9_]{2,63}$")
SERVER_RE = re.compile(r"^[a-z][a-z0-9-]{1,62}$")
VERSION_RE = re.compile(r"^\d+\.\d+\.\d+$")
LIST_PREFIXES = ("list_", "search_")


def load_manifest(path: str) -> dict[str, Any]:
    with open(path, encoding="utf-8") as handle:
        data = json.load(handle)
    if not isinstance(data, dict):
        raise ValueError("manifest root must be a JSON object")
    return data


def check_manifest(manifest: dict[str, Any]) -> list[dict[str, str]]:
    findings: list[dict[str, str]] = []

    def add(severity: str, rule: str, message: str) -> None:
        findings.append({"severity": severity, "rule": rule, "message": message})

    name = manifest.get("name")
    if not isinstance(name, str) or not SERVER_RE.match(name):
        add("ERROR", "MCP-001", "Server name must match ^[a-z][a-z0-9-]{1,62}$.")

    version = manifest.get("version")
    if not isinstance(version, str) or not VERSION_RE.match(version):
        add("ERROR", "MCP-002", "Version must be semver (major.minor.patch).")

    tools = manifest.get("tools")
    if not isinstance(tools, list) or not tools:
        add("ERROR", "MCP-003", "Manifest must include a non-empty tools array.")
        return findings

    seen: set[str] = set()
    for index, tool in enumerate(tools):
        label = f"tools[{index}]"
        if not isinstance(tool, dict):
            add("ERROR", "MCP-004", f"{label} must be an object.")
            continue

        tool_name = tool.get("name")
        if not isinstance(tool_name, str) or not NAME_RE.match(tool_name):
            add("ERROR", "MCP-005", f"{label}.name must be snake_case, 3-64 chars, verb first.")
            tool_name = str(tool_name)
        elif tool_name in seen:
            add("ERROR", "MCP-006", f"Duplicate tool name '{tool_name}'.")
        else:
            seen.add(tool_name)
        label = tool_name or label

        description = tool.get("description")
        if not isinstance(description, str) or not (20 <= len(description) <= 1024):
            add("ERROR", "MCP-007", f"{label} description must be 20-1024 characters.")

        schema = tool.get("inputSchema")
        properties: dict[str, Any] = {}
        if not isinstance(schema, dict) or schema.get("type") != "object":
            add("ERROR", "MCP-008", f"{label} inputSchema.type must be 'object'.")
        else:
            raw_properties = schema.get("properties")
            if not isinstance(raw_properties, dict):
                add("ERROR", "MCP-009", f"{label} inputSchema.properties must be an object.")
            else:
                properties = raw_properties
                for prop_name, prop in properties.items():
                    if not isinstance(prop, dict) or "type" not in prop or not prop.get("description"):
                        add(
                            "ERROR",
                            "MCP-010",
                            f"{label}.{prop_name} needs type and description.",
                        )
            required = schema.get("required", [])
            if required is None:
                required = []
            if not isinstance(required, list) or any(not isinstance(item, str) for item in required):
                add("ERROR", "MCP-011", f"{label} inputSchema.required must be an array of strings.")
            else:
                missing = [item for item in required if item not in properties]
                if missing:
                    add("ERROR", "MCP-012", f"{label} required fields not in properties: {missing}.")

        if isinstance(tool_name, str) and tool_name.startswith(LIST_PREFIXES):
            if "limit" not in properties or "cursor" not in properties:
                add("ERROR", "MCP-013", f"{label} must accept limit and cursor.")

        annotations = tool.get("annotations")
        if not isinstance(annotations, dict) or not isinstance(annotations.get("readOnlyHint"), bool):
            add("ERROR", "MCP-014", f"{label} annotations.readOnlyHint must be a boolean.")
        elif annotations.get("readOnlyHint") is False and not isinstance(annotations.get("destructiveHint"), bool):
            add("ERROR", "MCP-015", f"{label} is mutating and must set destructiveHint.")

    return findings


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Validate an MCP tool manifest.")
    parser.add_argument("manifest", nargs="?", help="Path to the tool manifest JSON.")
    parser.add_argument("--strict", action="store_true", help="Treat warnings as failures.")
    parser.add_argument("--json", action="store_true", help="Print findings as JSON.")
    parser.add_argument("--self-test", action="store_true", help="Run built-in checks and exit.")
    args = parser.parse_args(argv)

    if args.self_test:
        return run_self_test()

    if not args.manifest:
        parser.error("manifest path is required unless --self-test is set")

    try:
        manifest = load_manifest(args.manifest)
    except (OSError, json.JSONDecodeError, ValueError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2

    findings = check_manifest(manifest)
    errors = [item for item in findings if item["severity"] == "ERROR"]
    warnings = [item for item in findings if item["severity"] == "WARNING"]

    if args.json:
        json.dump({"errors": len(errors), "warnings": len(warnings), "findings": findings}, sys.stdout, indent=2)
        sys.stdout.write("\n")
    elif findings:
        for item in findings:
            print(f"{item['severity']} {item['rule']}: {item['message']}")
    else:
        print(f"OK {manifest.get('name')}@{manifest.get('version')} ({len(manifest.get('tools', []))} tools)")

    if errors or (args.strict and warnings):
        return 1
    return 0


def run_self_test() -> int:
    broken = {
        "name": "Orders",
        "version": "1",
        "tools": [
            {
                "name": "ListOrders",
                "description": "short",
                "inputSchema": {"type": "object", "properties": {"q": {"type": "string"}}},
                "annotations": {},
            }
        ],
    }
    findings = check_manifest(broken)
    rules = {item["rule"] for item in findings}
    expected = {"MCP-001", "MCP-002", "MCP-005", "MCP-007", "MCP-010", "MCP-014"}
    missing = expected - rules
    if missing:
        print(f"SELF-TEST FAILED, missing rules: {sorted(missing)}", file=sys.stderr)
        return 1
    print(f"SELF-TEST OK ({len(findings)} findings on the broken fixture)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
