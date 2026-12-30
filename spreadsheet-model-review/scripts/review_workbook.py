#!/usr/bin/env python3
"""Review a CSV export for headers, ragged rows, empty columns, and mixed types.

Row numbers are 1-based and count the header as row 1. The sample at
assets/sample-ledger.csv is intentionally dirty.
"""

from __future__ import annotations

import argparse
import csv
import json
import re
import sys
from collections import Counter
from typing import Any

DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
NUMBER_RE = re.compile(r"^-?\d+(\.\d+)?$")


def classify(value: str) -> str:
    text = value.strip()
    if text == "":
        return "empty"
    if DATE_RE.match(text):
        return "date"
    if NUMBER_RE.match(text):
        return "number"
    return "text"


def review_rows(rows: list[list[str]]) -> list[dict[str, Any]]:
    findings: list[dict[str, Any]] = []

    def add(rule: str, message: str, row: int | None = None) -> None:
        item: dict[str, Any] = {"rule": rule, "message": message}
        if row is not None:
            item["row"] = row
        findings.append(item)

    if not rows:
        add("CSV-001", "File has no rows.")
        return findings

    headers = [cell.strip() for cell in rows[0]]
    if not any(headers):
        add("CSV-002", "Header row is empty.", row=1)

    counts = Counter(header for header in headers if header)
    for header, count in counts.items():
        if count > 1:
            add("CSV-003", f"Duplicate header '{header}' appears {count} times.", row=1)
    for index, header in enumerate(headers, start=1):
        if header == "":
            add("CSV-004", f"Column {index} has a blank header.", row=1)

    width = len(headers)
    column_types: list[Counter[str]] = [Counter() for _ in range(width)]
    data_rows = 0

    for row_number, row in enumerate(rows[1:], start=2):
        if all(cell.strip() == "" for cell in row):
            add("CSV-005", "Blank data row.", row=row_number)
            continue
        data_rows += 1
        if len(row) != width:
            add(
                "CSV-006",
                f"Row has {len(row)} fields; header has {width}.",
                row=row_number,
            )
        for index in range(width):
            value = row[index] if index < len(row) else ""
            column_types[index][classify(value)] += 1

    if data_rows == 0:
        add("CSV-007", "File has a header but no data rows.")

    for index, types in enumerate(column_types):
        header = headers[index] if index < len(headers) and headers[index] else f"column {index + 1}"
        occupied = sum(types.values())
        if occupied and types.get("empty", 0) == occupied:
            add("CSV-008", f"Column '{header}' is empty.")
            continue
        kinds = {kind for kind, count in types.items() if kind != "empty" and count}
        if len(kinds) > 1:
            summary = ", ".join(f"{kind}={types[kind]}" for kind in sorted(kinds))
            add("CSV-009", f"Column '{header}' mixes types ({summary}).")

    return findings


def read_csv(path: str) -> list[list[str]]:
    with open(path, encoding="utf-8", newline="") as handle:
        return [row for row in csv.reader(handle)]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Review a CSV export for structural problems.")
    parser.add_argument("csv_path", nargs="?", help="Path to a UTF-8 CSV file.")
    parser.add_argument("--json", action="store_true", help="Print findings as JSON.")
    parser.add_argument("--self-test", action="store_true", help="Run built-in checks and exit.")
    args = parser.parse_args(argv)

    if args.self_test:
        return run_self_test()
    if not args.csv_path:
        parser.error("csv path is required unless --self-test is set")

    try:
        rows = read_csv(args.csv_path)
    except OSError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2

    findings = review_rows(rows)
    if args.json:
        json.dump(
            {"rows": len(rows), "findings": findings},
            sys.stdout,
            indent=2,
        )
        sys.stdout.write("\n")
    elif findings:
        for item in findings:
            location = f" row {item['row']}" if "row" in item else ""
            print(f"{item['rule']}{location}: {item['message']}")
        print(f"{len(findings)} finding(s)")
    else:
        data_rows = max(len(rows) - 1, 0)
        print(f"OK {args.csv_path} ({data_rows} data rows)")
    return 1 if findings else 0


def run_self_test() -> int:
    rows = [
        ["account", "amount", "amount"],
        ["ops", "10", ""],
        ["sales", "n/a", ""],
        ["", "", ""],
    ]
    rules = {item["rule"] for item in review_rows(rows)}
    expected = {"CSV-003", "CSV-005", "CSV-008", "CSV-009"}
    if rules != expected:
        print(f"SELF-TEST FAILED: got {sorted(rules)}", file=sys.stderr)
        return 1
    if review_rows([["id", "amount"], ["a", "1"], ["b", "2"]]):
        print("SELF-TEST FAILED: clean file produced findings", file=sys.stderr)
        return 1
    print("SELF-TEST OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
