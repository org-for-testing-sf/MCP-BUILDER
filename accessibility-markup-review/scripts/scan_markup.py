#!/usr/bin/env python3
"""Scan an HTML file for missing names, labels, and non-interactive click targets.

Findings include a 1-based line number from the parser. assets/sample-page.html
is intentionally non-compliant.
"""

from __future__ import annotations

import argparse
import json
import sys
from html.parser import HTMLParser
from typing import Any

VOID_TAGS = {
    "area", "base", "br", "col", "embed", "hr", "img", "input",
    "link", "meta", "param", "source", "track", "wbr",
}
LABELED_CONTROLS = {"input", "select", "textarea"}
SKIP_INPUT_TYPES = {"hidden", "button", "submit", "reset"}


class MarkupCollector(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.elements: list[dict[str, Any]] = []
        self.stack: list[dict[str, Any]] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        self._start(tag, attrs)

    def handle_startendtag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        self._start(tag, attrs, void=True)

    def _start(self, tag: str, attrs: list[tuple[str, str | None]], void: bool = False) -> None:
        attr_map = {(key or "").lower(): "" if value is None else value for key, value in attrs}
        element = {
            "tag": tag.lower(),
            "attrs": attr_map,
            "text": "",
            "line": self.getpos()[0],
        }
        self.elements.append(element)
        if element["tag"] not in VOID_TAGS and not void:
            self.stack.append(element)

    def handle_endtag(self, tag: str) -> None:
        tag = tag.lower()
        while self.stack:
            element = self.stack.pop()
            if element["tag"] == tag:
                break

    def handle_data(self, data: str) -> None:
        text = data.strip()
        if text and self.stack:
            self.stack[-1]["text"] += text + " "


def accessible_name(element: dict[str, Any]) -> str:
    attrs = element["attrs"]
    for key in ("aria-label",):
        if attrs.get(key, "").strip():
            return attrs[key].strip()
    if attrs.get("aria-labelledby", "").strip():
        return attrs["aria-labelledby"].strip()
    return element.get("text", "").strip()


def review_elements(elements: list[dict[str, Any]]) -> list[dict[str, Any]]:
    findings: list[dict[str, Any]] = []
    label_targets = {
        element["attrs"].get("for", "").strip()
        for element in elements
        if element["tag"] == "label" and element["attrs"].get("for", "").strip()
    }

    def add(rule: str, line: int, message: str) -> None:
        findings.append({"rule": rule, "line": line, "message": message})

    for element in elements:
        tag = element["tag"]
        attrs = element["attrs"]
        line = element["line"]

        if tag == "html" and not attrs.get("lang", "").strip():
            add("A11Y-001", line, "html element has no lang attribute.")

        if tag == "img" and "alt" not in attrs:
            add("A11Y-002", line, "img has no alt attribute.")

        if tag in LABELED_CONTROLS:
            input_type = attrs.get("type", "").lower()
            if tag == "input" and input_type in SKIP_INPUT_TYPES:
                continue
            control_id = attrs.get("id", "").strip()
            has_label = bool(control_id and control_id in label_targets)
            if not has_label and not accessible_name(element):
                add("A11Y-003", line, f"{tag} has no associated label or accessible name.")

        if tag in {"button", "a"} and not accessible_name(element):
            add("A11Y-004", line, f"{tag} has no text or accessible name.")

        if tag in {"div", "span"} and "onclick" in attrs:
            add("A11Y-005", line, f"{tag} uses onclick. Use a button or a link.")

    return findings


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Scan HTML for common accessibility markup failures.")
    parser.add_argument("html_path", nargs="?", help="Path to an HTML file.")
    parser.add_argument("--json", action="store_true", help="Print findings as JSON.")
    parser.add_argument("--self-test", action="store_true", help="Run built-in checks and exit.")
    args = parser.parse_args(argv)

    if args.self_test:
        return run_self_test()
    if not args.html_path:
        parser.error("html path is required unless --self-test is set")

    try:
        with open(args.html_path, encoding="utf-8") as handle:
            document = handle.read()
    except OSError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2

    collector = MarkupCollector()
    collector.feed(document)
    findings = review_elements(collector.elements)
    if args.json:
        json.dump({"findings": findings}, sys.stdout, indent=2)
        sys.stdout.write("\n")
    elif findings:
        for item in findings:
            print(f"{item['rule']} line {item['line']}: {item['message']}")
        print(f"{len(findings)} finding(s)")
    else:
        print(f"OK {args.html_path}")
    return 1 if findings else 0


def run_self_test() -> int:
    document = """
    <html>
      <img src="a.png">
      <input type="text" name="q">
      <button></button>
      <div onclick="go()"></div>
    </html>
    """
    collector = MarkupCollector()
    collector.feed(document)
    rules = {item["rule"] for item in review_elements(collector.elements)}
    expected = {"A11Y-001", "A11Y-002", "A11Y-003", "A11Y-004", "A11Y-005"}
    if rules != expected:
        print(f"SELF-TEST FAILED: got {sorted(rules)}", file=sys.stderr)
        return 1

    clean = """
    <html lang="en">
      <label for="q">Search</label>
      <input id="q" type="text" name="q">
      <button type="submit">Search</button>
      <img src="rule.png" alt="">
    </html>
    """
    collector = MarkupCollector()
    collector.feed(clean)
    if review_elements(collector.elements):
        print("SELF-TEST FAILED: clean document produced findings", file=sys.stderr)
        return 1
    print("SELF-TEST OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
