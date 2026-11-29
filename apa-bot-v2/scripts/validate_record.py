#!/usr/bin/env python3
"""Validate one APA Bot V2 worksheet record against schema and safety rules."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator, FormatChecker


def load_json(path: Path) -> Any:
    with path.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def semantic_errors(record: dict[str, Any]) -> list[str]:
    errors: list[str] = []

    def walk(value: Any, location: str = "$") -> None:
        if isinstance(value, dict):
            if value.get("status") == "verified" and not value.get("evidence"):
                errors.append(f"{location}: verified status requires evidence")
            if value.get("status") == "PASS" and not value.get("evidence"):
                errors.append(f"{location}: PASS status requires evidence")
            for key, child in value.items():
                walk(child, f"{location}.{key}")
        elif isinstance(value, list):
            for index, child in enumerate(value):
                walk(child, f"{location}[{index}]")

    walk(record)

    qa = record.get("qa", {})
    checks = qa.get("checks", [])
    critical_not_pass = [
        item for item in checks
        if item.get("severity") == "critical" and item.get("status") != "PASS"
    ]
    any_blocked = any(item.get("status") == "BLOCKED" for item in checks)
    any_not_run = any(item.get("status") == "NOT_RUN" for item in checks)
    any_review = any(item.get("status") == "REVIEW" for item in checks)

    if qa.get("overall_status") == "PASS":
        if critical_not_pass:
            errors.append("qa.overall_status: PASS is not allowed while a critical check is not PASS")
        if any(item.get("status") != "PASS" for item in checks):
            errors.append("qa.overall_status: PASS requires every listed check to PASS")

    if any_blocked and qa.get("overall_status") != "BLOCKED":
        errors.append("qa.overall_status: must be BLOCKED when any check is BLOCKED")
    elif any_not_run and qa.get("overall_status") == "PASS":
        errors.append("qa.overall_status: cannot be PASS while a check is NOT_RUN")
    elif any_review and qa.get("overall_status") == "PASS":
        errors.append("qa.overall_status: cannot be PASS while a check is REVIEW")

    publication = record.get("publication", {})
    release_status = publication.get("release_status")
    owner_approved = publication.get("owner_approved")
    if release_status in {"approved", "published"} and owner_approved is not True:
        errors.append("publication: approved/published requires explicit owner_approved=true")
    if release_status == "published" and qa.get("overall_status") != "PASS":
        errors.append("publication: published requires qa.overall_status=PASS")
    if release_status == "published" and record.get("record_status") != "approved":
        errors.append("publication: published requires record_status=approved")

    return errors


def validate(schema_path: Path, record_path: Path) -> list[str]:
    try:
        schema = load_json(schema_path)
        record = load_json(record_path)
    except (OSError, json.JSONDecodeError) as exc:
        return [f"Could not read JSON input: {exc}"]

    try:
        Draft202012Validator.check_schema(schema)
    except Exception as exc:  # jsonschema exposes several schema error classes
        return [f"Schema is invalid: {exc}"]

    validator = Draft202012Validator(schema, format_checker=FormatChecker())
    errors = [
        f"{'/'.join(str(part) for part in issue.absolute_path) or '$'}: {issue.message}"
        for issue in validator.iter_errors(record)
    ]
    if isinstance(record, dict):
        errors.extend(semantic_errors(record))
    else:
        errors.append("Record root must be a JSON object")
    return sorted(set(errors))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--schema", type=Path, required=True)
    parser.add_argument("--record", type=Path, required=True)
    args = parser.parse_args()

    errors = validate(args.schema, args.record)
    if errors:
        print("BLOCKED: worksheet record validation failed")
        for error in errors:
            print(f"- {error}")
        return 1

    print("PASS: JSON Schema and semantic safety checks passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
