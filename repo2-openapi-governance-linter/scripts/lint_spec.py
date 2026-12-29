#!/usr/bin/env python3
"""OpenAPI Governance Linter Script.

Validates OpenAPI specifications (JSON or YAML) against enterprise design,
naming, and security standards.
"""

import argparse
import json
import os
import re
import sys
from typing import Any, Dict, List

# Basic YAML loader with json fallback
def load_spec(file_path: str) -> Dict[str, Any]:
    with open(file_path, "r", encoding="utf-8") as f:
        content = f.read()

    # Try JSON first
    try:
        return json.loads(content)
    except json.JSONDecodeError:
        pass

    # Try PyYAML if installed
    try:
        import yaml
        return yaml.safe_load(content)
    except ImportError:
        pass

    # Minimal fallback parser for simple YAML structures
    raise RuntimeError(
        "PyYAML is not installed and file is not JSON. Install PyYAML (`pip install pyyaml`) or provide a JSON spec."
    )


def lint_openapi(spec: Dict[str, Any], file_path: str) -> List[Dict[str, Any]]:
    findings = []

    # Check OpenAPI version
    version = spec.get("openapi") or spec.get("swagger")
    if not version:
        findings.append({
            "rule": "API-000",
            "severity": "ERROR",
            "message": "Missing 'openapi' or 'swagger' root version field.",
            "path": "/"
        })

    paths = spec.get("paths", {})
    if not paths:
        findings.append({
            "rule": "API-000",
            "severity": "ERROR",
            "message": "Specification defines no 'paths'.",
            "path": "/paths"
        })
        return findings

    # Check root security
    root_security = spec.get("security", [])

    for path_str, path_item in paths.items():
        if not isinstance(path_item, dict):
            continue

        # Rule 1: Check path kebab-case
        segments = [s for s in path_str.split("/") if s]
        for seg in segments:
            if seg.startswith("{") and seg.endswith("}"):
                # Path parameter - camelCase or snake_case allowed
                continue
            if not re.match(r"^[a-z0-9]+(-[a-z0-9]+)*$", seg):
                findings.append({
                    "rule": "API-001",
                    "severity": "ERROR",
                    "message": f"Path segment '{seg}' is not lowercase kebab-case in '{path_str}'",
                    "path": f"/paths{path_str}"
                })

        # Inspect operations
        for method in ("get", "post", "put", "patch", "delete"):
            op = path_item.get(method)
            if not isinstance(op, dict):
                continue

            op_path = f"/paths{path_str}/{method}"

            # Rule 2: Summary & Description
            if not op.get("summary"):
                findings.append({
                    "rule": "API-004",
                    "severity": "WARNING",
                    "message": f"Missing 'summary' in {method.upper()} {path_str}",
                    "path": op_path
                })
            if not op.get("description"):
                findings.append({
                    "rule": "API-004",
                    "severity": "WARNING",
                    "message": f"Missing 'description' in {method.upper()} {path_str}",
                    "path": op_path
                })

            # Rule 3: Security on Mutating Operations
            if method in ("post", "put", "patch", "delete"):
                op_sec = op.get("security", root_security)
                if not op_sec:
                    findings.append({
                        "rule": "API-002",
                        "severity": "ERROR",
                        "message": f"Mutating operation {method.upper()} {path_str} has no security scheme declared",
                        "path": op_path
                    })

            # Rule 4: Responses
            responses = op.get("responses", {})
            has_2xx = any(str(code).startswith("2") for code in responses.keys())
            has_4xx = any(str(code).startswith("4") for code in responses.keys())

            if not has_2xx:
                findings.append({
                    "rule": "API-003",
                    "severity": "ERROR",
                    "message": f"{method.upper()} {path_str} has no 2xx success response defined",
                    "path": f"{op_path}/responses"
                })
            if not has_4xx:
                findings.append({
                    "rule": "API-003",
                    "severity": "WARNING",
                    "message": f"{method.upper()} {path_str} has no 4xx client error response defined",
                    "path": f"{op_path}/responses"
                })

    return findings


def main() -> int:
    parser = argparse.ArgumentParser(description="Lint OpenAPI spec against governance rules.")
    parser.add_argument("spec_file", help="Path to OpenAPI spec (.json or .yaml)")
    parser.add_argument("--json", action="store_true", help="Output results in JSON format")
    args = parser.parse_args()

    if not os.path.exists(args.spec_file):
        print(f"Error: File '{args.spec_file}' not found.", file=sys.stderr)
        return 1

    try:
        spec = load_spec(args.spec_file)
    except Exception as exc:
        print(f"Error loading spec: {exc}", file=sys.stderr)
        return 1

    findings = lint_openapi(spec, args.spec_file)

    if args.json:
        print(json.dumps(findings, indent=2))
    else:
        if not findings:
            print(f"[PASS] '{args.spec_file}' conforms to all OpenAPI governance rules!")
            return 0

        print(f"\n[!] OpenAPI Governance Report for '{args.spec_file}':\n")
        errors = [f for f in findings if f["severity"] == "ERROR"]
        warns = [f for f in findings if f["severity"] == "WARNING"]

        print(f"  Summary: {len(errors)} Error(s), {len(warns)} Warning(s)\n")
        for item in findings:
            print(f"  [{item['severity']}] {item['rule']} ({item['path']}):")
            print(f"    {item['message']}\n")

    return 1 if any(f["severity"] == "ERROR" for f in findings) else 0


if __name__ == "__main__":
    sys.exit(main())
