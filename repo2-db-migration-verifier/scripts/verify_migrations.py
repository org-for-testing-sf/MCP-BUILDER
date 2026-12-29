#!/usr/bin/env python3
"""Database Migration Safety Verifier.

Analyzes SQL and Liquibase migration scripts for hazardous DDL patterns
that cause full table locks, downtime, or backward incompatibility.
"""

import argparse
import json
import os
import re
import sys
from typing import Any, Dict, List

# Hazardous DDL Regex Patterns (PostgreSQL / MySQL focused)
HAZARDS = [
    {
        "id": "DDL-001",
        "severity": "HIGH",
        "description": "Adding a column with NOT NULL without a DEFAULT value or in a single transaction",
        "pattern": re.compile(
            r"ALTER\s+TABLE\s+[\w\.\"]+\s+ADD\s+(?:COLUMN\s+)?[\w\.\"]+\s+[\w\(\)]+\s+NOT\s+NULL(?!\s+DEFAULT)",
            re.IGNORECASE,
        ),
        "remediation": "Add the column as NULL first, backfill existing rows in batches, then alter column to set NOT NULL.",
    },
    {
        "id": "DDL-002",
        "severity": "HIGH",
        "description": "Creating an index without CONCURRENTLY (causes ACCESS EXCLUSIVE table lock in PostgreSQL)",
        "pattern": re.compile(
            r"CREATE\s+(?:UNIQUE\s+)?INDEX\s+(?!CONCURRENTLY)",
            re.IGNORECASE,
        ),
        "remediation": "Use 'CREATE INDEX CONCURRENTLY' outside of a multi-statement transaction block.",
    },
    {
        "id": "DDL-003",
        "severity": "CRITICAL",
        "description": "Dropping a column directly (violates expand-contract and breaks running app versions)",
        "pattern": re.compile(
            r"ALTER\s+TABLE\s+[\w\.\"]+\s+DROP\s+(?:COLUMN\s+)?[\w\.\"]+",
            re.IGNORECASE,
        ),
        "remediation": "Follow the expand-contract pattern: deprecate in code first, verify 0 traffic, then drop in a subsequent release.",
    },
    {
        "id": "DDL-004",
        "severity": "MEDIUM",
        "description": "Adding a foreign key constraint without NOT VALID (blocks writes while scanning full table)",
        "pattern": re.compile(
            r"ALTER\s+TABLE\s+[\w\.\"]+\s+ADD\s+CONSTRAINT\s+[\w\.\"]+\s+FOREIGN\s+KEY[^\;]+;",
            re.IGNORECASE,
        ),
        "filter": lambda text: "NOT VALID" not in text.upper(),
        "remediation": "Add foreign key with 'NOT VALID' (instant lock), then run 'VALIDATE CONSTRAINT' in a separate statement.",
    },
    {
        "id": "DDL-005",
        "severity": "HIGH",
        "description": "Renaming a column or table directly",
        "pattern": re.compile(
            r"ALTER\s+TABLE\s+[\w\.\"]+\s+RENAME\s+(?:COLUMN\s+)?",
            re.IGNORECASE,
        ),
        "remediation": "Do not rename columns directly. Add a new column, dual-write, migrate, and drop the old one.",
    },
]


def check_file(file_path: str) -> List[Dict[str, Any]]:
    findings = []
    try:
        with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
            content = f.read()
    except Exception as exc:
        return [{"file": file_path, "error": str(exc)}]

    lines = content.splitlines()

    for hazard in HAZARDS:
        for match in hazard["pattern"].finditer(content):
            if "filter" in hazard and not hazard["filter"](match.group(0)):
                continue
            # Calculate line number
            start_pos = match.start()
            line_no = content.count("\n", 0, start_pos) + 1
            matched_text = match.group(0).strip().replace("\n", " ")
            if len(matched_text) > 80:
                matched_text = matched_text[:77] + "..."

            findings.append(
                {
                    "file": file_path,
                    "line": line_no,
                    "id": hazard["id"],
                    "severity": hazard["severity"],
                    "description": hazard["description"],
                    "matched": matched_text,
                    "remediation": hazard["remediation"],
                }
            )

    return findings


def scan_target(target_path: str) -> List[Dict[str, Any]]:
    all_findings = []
    if os.path.isfile(target_path):
        return check_file(target_path)

    for root, _, files in os.walk(target_path):
        for file in files:
            if file.endswith((".sql", ".xml")):
                full_path = os.path.join(root, file)
                all_findings.extend(check_file(full_path))

    return all_findings


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Verify database migration scripts for hazardous locking patterns."
    )
    parser.add_argument("target", help="SQL file or directory containing migration scripts")
    parser.add_argument("--json", action="store_true", help="Output findings as JSON")
    args = parser.parse_args()

    if not os.path.exists(args.target):
        print(f"Error: Target path '{args.target}' does not exist.", file=sys.stderr)
        return 1

    findings = scan_target(args.target)

    if args.json:
        print(json.dumps(findings, indent=2))
    else:
        if not findings:
            print(f"[OK] No hazardous migration patterns detected in '{args.target}'.")
            return 0

        print(f"\n[!] Detected {len(findings)} potential migration hazard(s):\n")
        for f in findings:
            severity = f.get("severity", "INFO")
            print(f"  [{severity}] {f.get('id')}: {f.get('description')}")
            print(f"    Location:    {f.get('file')}:{f.get('line')}")
            print(f"    Code snippet: {f.get('matched')}")
            print(f"    Remediation:  {f.get('remediation')}\n")

    return 1 if any(f.get("severity") in ("HIGH", "CRITICAL") for f in findings) else 0


if __name__ == "__main__":
    sys.exit(main())
