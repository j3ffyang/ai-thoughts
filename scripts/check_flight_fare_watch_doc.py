#!/usr/bin/env python3
"""Check the flight-fare-watch design doc against the code it documents.

The doc claims to mirror scripts/watch.py. This script fails when the claim stops
being true: a flag, field, endpoint, alias, exit code, or output key that exists in
the code but not in the doc, or a default that no longer matches.

Usage:
    python3 scripts/check_flight_fare_watch_doc.py [--doc PATH] [--source PATH]
"""

from __future__ import annotations

import argparse
import ast
import json
import pathlib
import re
import sys

REPO = pathlib.Path(__file__).resolve().parent.parent
DEFAULT_DOC = REPO / "docs" / "261214-flight-fare-watch-design.md"
DEFAULT_SOURCE = REPO / ".opencode" / "skills" / "flight-fare-watch" / "scripts" / "watch.py"


def parse_source(text: str, source_path: pathlib.Path) -> dict:
    tree = ast.parse(text)

    flags: dict[str, str] = {}
    for node in ast.walk(tree):
        if isinstance(node, ast.Call) and getattr(node.func, "attr", "") == "add_argument":
            if not node.args or not isinstance(node.args[0], ast.Constant):
                continue
            name = node.args[0].value
            if not isinstance(name, str) or not name.startswith("--"):
                continue
            keywords = {k.arg: k.value for k in node.keywords}
            action = keywords.get("action")
            is_store_true = isinstance(action, ast.Constant) and action.value == "store_true"
            flags[name] = _default_text(keywords.get("default"), is_store_true)
        else:
            pass

    fields: dict[str, list[str]] = {}
    for node in ast.walk(tree):
        if isinstance(node, ast.ClassDef) and node.name in ("Offer", "Leg", "Scan"):
            fields[node.name] = [
                n.target.id for n in node.body if isinstance(n, ast.AnnAssign)
            ]

    endpoints = {
        node.value
        for node in ast.walk(tree)
        if isinstance(node, ast.Constant)
        and isinstance(node.value, str)
        and node.value.startswith("http")
    }

    aliases: dict[str, str] = {}
    payload_keys: list[str] = []
    exit_values: dict[str, int] = {}
    order = ["EXIT_OK", "EXIT_PARTIAL", "EXIT_NOTHING", "EXIT_INPUT"]
    for node in ast.walk(tree):
        if not isinstance(node, ast.Assign):
            continue
        for target in node.targets:
            pass
            if isinstance(target, ast.Name) and target.id == "payload":
                if isinstance(node.value, ast.Dict):
                    payload_keys = [
                        k.value for k in node.value.keys if isinstance(k, ast.Constant)
                    ]
            if isinstance(target, ast.Tuple):
                names = [e.id for e in target.elts if isinstance(e, ast.Name)]
                if names[:4] == order and isinstance(node.value, ast.Tuple):
                    exit_values = {
                        name: node.value.elts[index].value
                        for index, name in enumerate(order)
                        if index < len(node.value.elts)
                    }
    alias_path = source_path.parent.parent / "reference" / "airlines.json"
    try:
        aliases = json.loads(alias_path.read_text())
    except (OSError, ValueError):
        aliases = {}

    return {
        "flags": flags,
        "fields": fields,
        "endpoints": endpoints,
        "aliases": aliases,
        "payload_keys": payload_keys,
        "exit_values": exit_values,
    }


def _default_text(node, is_store_true: bool = False) -> str:
    if node is None:
        return "off" if is_store_true else "required"
    try:
        value = ast.literal_eval(node)
    except Exception:  # noqa: BLE001
        return "?"
    if value is None:
        return "none"
    if value is True:
        return "on"
    if value is False:
        return "off"
    if value == "":
        return "none"
    return str(value)


def check(source: dict, doc: str) -> list[tuple[str, str]]:
    """Return a list of (kind, message) failures."""
    failures: list[tuple[str, str]] = []
    lowered = doc.lower()

    for flag, default in source["flags"].items():
        if flag not in doc:
            failures.append(("flag", f"{flag} missing from doc"))
            continue
        row = ""
        for line in doc.splitlines():
            if not line.lstrip().startswith("|"):
                continue
            cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
            only_flags = re.fullmatch(r"`?--[a-z-]+`?(?:, `?--[a-z-]+`?)?", cells[0] or "")
            if only_flags and flag in cells[0]:
                row = line
                break
        needle = default.lower()
        if needle not in row.lower().replace("`", ""):
            failures.append(("default", f"{flag} default {default!r} not in its row"))

    for class_name, names in source["fields"].items():
        for field_name in names:
            if not re.search(rf"\b{re.escape(field_name)}\b", doc):
                failures.append(("field", f"{class_name}.{field_name} missing from doc"))

    for endpoint in sorted(source["endpoints"]):
        if endpoint not in doc:
            failures.append(("endpoint", f"{endpoint} missing from doc"))

    if not source["aliases"]:
        failures.append(("alias", "reference/airlines.json is missing or empty"))
    else:
        if "airlines.json" not in doc:
            failures.append(("alias", "doc does not name reference/airlines.json"))
        if f"{len(source['aliases'])} entries" not in doc:
            failures.append(("alias", f"doc does not state {len(source['aliases'])} entries"))

    for key in source["payload_keys"]:
        if f"`{key}`" not in doc and key not in doc:
            failures.append(("json", f"output key {key!r} missing from doc"))

    for name, value in source["exit_values"].items():
        if f"`{value}`" not in doc:
            failures.append(("exit", f"exit value {value} ({name}) missing from doc"))
    return failures


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--doc", default=str(DEFAULT_DOC))
    parser.add_argument("--source", default=str(DEFAULT_SOURCE))
    args = parser.parse_args(argv)

    doc_path, source_path = pathlib.Path(args.doc), pathlib.Path(args.source)
    for path in (doc_path, source_path):
        if not path.exists():
            print(f"error: {path} does not exist", file=sys.stderr)
            return 2

    source = parse_source(source_path.read_text(), source_path)
    doc = doc_path.read_text()
    failures = check(source, doc)

    counts = {
        "flags": len(source["flags"]),
        "fields": sum(len(v) for v in source["fields"].values()),
        "endpoints": len(source["endpoints"]),
        "aliases": len(source["aliases"]),
        "json keys": len(source["payload_keys"]),
        "exit values": len(source["exit_values"]),
    }
    checked = ", ".join(f"{k}={v}" for k, v in counts.items())

    if failures:
        print(f"drift: {len(failures)} problem(s). Checked {checked}")
        for kind, message in failures:
            print(f"  {kind:<9} {message}")
        return 1

    print(f"ok: doc matches code. Checked {checked}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
