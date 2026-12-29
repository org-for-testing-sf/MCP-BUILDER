#!/usr/bin/env python3
"""Kubernetes Pod Diagnostic Collector.

Parses pod JSON (from kubectl get pod <pod> -o json) to extract:
- Current pod and container lifecycle phase
- Previous container termination states (exit code, reason, timestamp)
- Restart counts and backoff status
- Resource limits vs requests
"""

import argparse
import json
import sys
from typing import Any, Dict


def analyze_pod_json(data: Dict[str, Any]) -> Dict[str, Any]:
    metadata = data.get("metadata", {})
    status = data.get("status", {})
    spec = data.get("spec", {})

    pod_name = metadata.get("name", "unknown")
    namespace = metadata.get("namespace", "unknown")
    phase = status.get("phase", "unknown")

    container_statuses = status.get("containerStatuses", [])
    containers_spec = {c["name"]: c for c in spec.get("containers", [])}

    report = {
        "pod": pod_name,
        "namespace": namespace,
        "phase": phase,
        "node": spec.get("nodeName", "unassigned"),
        "containers": [],
    }

    for cs in container_statuses:
        c_name = cs.get("name")
        c_spec = containers_spec.get(c_name, {})
        resources = c_spec.get("resources", {})

        state_info = cs.get("state", {})
        waiting = state_info.get("waiting")
        running = state_info.get("running")
        terminated = state_info.get("terminated")

        last_state = cs.get("lastState", {}).get("terminated")

        c_info = {
            "name": c_name,
            "ready": cs.get("ready", False),
            "restartCount": cs.get("restartCount", 0),
            "image": cs.get("image"),
            "requests": resources.get("requests", {}),
            "limits": resources.get("limits", {}),
        }

        if waiting:
            c_info["status"] = "Waiting"
            c_info["waitingReason"] = waiting.get("reason")
            c_info["waitingMessage"] = waiting.get("message")
        elif running:
            c_info["status"] = "Running"
            c_info["startedAt"] = running.get("startedAt")
        elif terminated:
            c_info["status"] = "Terminated"
            c_info["exitCode"] = terminated.get("exitCode")
            c_info["reason"] = terminated.get("reason")
        else:
            c_info["status"] = "Unknown"

        if last_state:
            c_info["lastTermination"] = {
                "exitCode": last_state.get("exitCode"),
                "reason": last_state.get("reason"),
                "startedAt": last_state.get("startedAt"),
                "finishedAt": last_state.get("finishedAt"),
            }

        report["containers"].append(c_info)

    return report


def main() -> int:
    parser = argparse.ArgumentParser(description="Parse Kubernetes pod JSON for troubleshooting diagnostics.")
    parser.add_argument("file", nargs="?", default="-", help="JSON file containing pod data (default: stdin)")
    args = parser.parse_args()

    if args.file == "-":
        if sys.stdin.isatty():
            print("Error: Expecting pod JSON via stdin or specify a file path.", file=sys.stderr)
            return 1
        raw_text = sys.stdin.read()
    else:
        try:
            with open(args.file, "r", encoding="utf-8") as f:
                raw_text = f.read()
        except Exception as exc:
            print(f"Error opening file '{args.file}': {exc}", file=sys.stderr)
            return 1

    try:
        data = json.loads(raw_text)
    except json.JSONDecodeError as exc:
        print(f"Invalid JSON: {exc}", file=sys.stderr)
        return 1

    report = analyze_pod_json(data)
    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
