#!/usr/bin/env python3
"""Automated API Test Case Validator for the api-test-generator skill.

Validates generated Excel (.xlsx) or JSON (.json) API test suites against the
11-column schema, TC_ID uniqueness, HTTP status codes, priority enums, ISTQB
technique tags, duplicate scenario detection, and coverage thresholds.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter
from pathlib import Path
from typing import Any

import openpyxl

REQUIRED_COLUMNS = [
    "TC_ID",
    "Feature",
    "Endpoint",
    "Scenario",
    "Technique",
    "Preconditions",
    "Test Data",
    "Steps",
    "Expected Status",
    "Expected Result",
    "Priority",
]

VALID_PRIORITIES = {"Critical", "High", "Medium", "Low"}
VALID_HTTP_METHODS = {"GET", "POST", "PUT", "PATCH", "DELETE", "HEAD", "OPTIONS"}
TC_ID_PATTERN = re.compile(r"^[A-Z0-9_-]+-TC-\d{3,}$")
ENDPOINT_PATTERN = re.compile(r"^(GET|POST|PUT|PATCH|DELETE|HEAD|OPTIONS)\s+/\S*$")

KNOWN_TECHNIQUES = {
    "Positive Testing",
    "Equivalence Partitioning",
    "Boundary Value Analysis",
    "Decision Table Testing",
    "State Transition Testing",
    "Negative Testing",
    "Security Testing",
    "Schema Validation",
    "Error Handling Testing",
}


def load_test_cases(input_path: Path) -> tuple[list[str], list[dict[str, Any]]]:
    """Load test cases and headers from an .xlsx or .json file."""
    suffix = input_path.suffix.lower()
    if suffix == ".json":
        with input_path.open("r", encoding="utf-8") as fh:
            payload = json.load(fh)
        rows = payload.get("test_cases", payload) if isinstance(payload, dict) else payload
        if not isinstance(rows, list):
            raise ValueError("JSON input must be a list or contain a 'test_cases' list.")
        headers = list(rows[0].keys()) if rows else []
        return headers, [{k: ("" if v is None else str(v)) for k, v in r.items()} for r in rows]

    if suffix == ".xlsx":
        wb = openpyxl.load_workbook(input_path, data_only=True)
        target_sheet = None
        for name in wb.sheetnames:
            if name.endswith("_Test_Cases") or name == "Generated_Test_Cases" or name == "Final_Ready_Suite":
                target_sheet = wb[name]
                break
        if target_sheet is None:
            target_sheet = wb.active

        all_rows = list(target_sheet.iter_rows(values_only=True))
        if not all_rows:
            return [], []

        headers = ["" if c is None else str(c).strip() for c in all_rows[0]]
        records: list[dict[str, Any]] = []
        for raw_row in all_rows[1:]:
            if all(cell is None or str(cell).strip() == "" for cell in raw_row):
                continue
            record = {}
            for idx, col_name in enumerate(headers):
                val = raw_row[idx] if idx < len(raw_row) else None
                record[col_name] = "" if val is None else str(val).strip()
            records.append(record)
        return headers, records

    raise ValueError(f"Unsupported input format '{suffix}'. Expected .xlsx or .json.")


def _parse_status_codes(raw_status: str) -> list[int]:
    """Extract numeric HTTP status codes from strings like '200' or '400/404'."""
    tokens = [tok.strip() for tok in re.split(r"[/,|]", raw_status) if tok.strip()]
    codes: list[int] = []
    for tok in tokens:
        if not tok.isdigit():
            raise ValueError(f"Non-numeric HTTP status token '{tok}'")
        code = int(tok)
        if code < 100 or code > 599:
            raise ValueError(f"Out-of-range HTTP status code {code}")
        codes.append(code)
    if not codes:
        raise ValueError("Empty Expected Status")
    return codes


def validate_suite(input_path: Path, min_cases: int = 1) -> dict[str, Any]:
    """Run all structural and coverage validation rules on a test suite file."""
    headers, records = load_test_cases(input_path)
    errors: list[str] = []
    warnings: list[str] = []

    missing_cols = [c for c in REQUIRED_COLUMNS if c not in headers]
    if missing_cols:
        errors.append(f"Missing required columns: {missing_cols}")

    if not records:
        errors.append("Test suite contains 0 test case rows.")

    if len(records) < min_cases:
        warnings.append(f"Test case count ({len(records)}) is below recommended threshold ({min_cases}).")

    seen_ids: dict[str, int] = {}
    seen_scenarios: dict[tuple[str, str], str] = {}
    seen_signatures: dict[tuple[str, str, str], str] = {}

    technique_counts: Counter[str] = Counter()
    priority_counts: Counter[str] = Counter()
    status_counts: Counter[str] = Counter()
    feature_counts: Counter[str] = Counter()

    has_positive_2xx = False
    has_negative_4xx = False
    has_schema = False
    has_security = False

    for idx, row in enumerate(records, start=2):
        tc_id = row.get("TC_ID", "").strip()
        row_label = tc_id or f"Row {idx}"

        for col in REQUIRED_COLUMNS:
            if not row.get(col, "").strip():
                errors.append(f"[{row_label}] Empty required field '{col}'.")

        if tc_id:
            if not TC_ID_PATTERN.match(tc_id):
                errors.append(f"[{row_label}] Invalid TC_ID format (expected '<FEATURE>-TC-XXX').")
            if tc_id in seen_ids:
                errors.append(f"[{row_label}] Duplicate TC_ID (already defined at row {seen_ids[tc_id]}).")
            else:
                seen_ids[tc_id] = idx

        endpoint = row.get("Endpoint", "").strip()
        if endpoint and not ENDPOINT_PATTERN.match(endpoint):
            errors.append(f"[{row_label}] Invalid Endpoint '{endpoint}' (expected '<METHOD> /path').")

        raw_status = row.get("Expected Status", "").strip()
        if raw_status:
            try:
                codes = _parse_status_codes(raw_status)
                for c in codes:
                    status_counts[str(c)] += 1
                    if 200 <= c < 300:
                        has_positive_2xx = True
                    if 400 <= c < 500:
                        has_negative_4xx = True
            except ValueError as exc:
                errors.append(f"[{row_label}] Invalid Expected Status '{raw_status}': {exc}")

        priority = row.get("Priority", "").strip()
        if priority:
            if priority not in VALID_PRIORITIES:
                errors.append(f"[{row_label}] Invalid Priority '{priority}'. Allowed: {sorted(VALID_PRIORITIES)}")
            else:
                priority_counts[priority] += 1

        feature = row.get("Feature", "").strip()
        if feature:
            feature_counts[feature] += 1

        raw_techs = row.get("Technique", "").strip()
        if raw_techs:
            techs = [t.strip() for t in raw_techs.split(",") if t.strip()]
            for tech in techs:
                technique_counts[tech] += 1
                if tech == "Schema Validation":
                    has_schema = True
                if tech == "Security Testing":
                    has_security = True
                if tech not in KNOWN_TECHNIQUES:
                    warnings.append(f"[{row_label}] Non-standard technique name '{tech}'.")

        scenario = row.get("Scenario", "").strip()
        test_data = row.get("Test Data", "").strip()
        if endpoint and scenario:
            key = (endpoint, scenario.lower())
            if key in seen_scenarios:
                errors.append(
                    f"[{row_label}] Duplicate scenario with {seen_scenarios[key]} on '{endpoint}'."
                )
            else:
                seen_scenarios[key] = row_label

        if endpoint and test_data and raw_status:
            sig = (endpoint, test_data, raw_status)
            if sig in seen_signatures:
                warnings.append(
                    f"[{row_label}] Identical (Endpoint, Test Data, Expected Status) to {seen_signatures[sig]}."
                )
            else:
                seen_signatures[sig] = row_label

    if records:
        if not has_positive_2xx:
            errors.append("Coverage gap: suite contains no positive (2xx) test case.")
        if not has_negative_4xx:
            errors.append("Coverage gap: suite contains no negative/client-error (4xx) test case.")
        if not has_schema:
            errors.append("Coverage gap: suite contains no 'Schema Validation' test case.")
        if not has_security:
            warnings.append("Coverage note: suite contains no 'Security Testing' test case.")

    passed = len(errors) == 0
    return {
        "input_file": str(input_path),
        "status": "PASSED" if passed else "FAILED",
        "total_test_cases": len(records),
        "error_count": len(errors),
        "warning_count": len(warnings),
        "errors": errors,
        "warnings": warnings,
        "summary": {
            "features": dict(feature_counts),
            "priorities": dict(priority_counts),
            "techniques": dict(technique_counts),
            "expected_statuses": dict(status_counts),
        },
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate generated API test cases (.xlsx or .json).")
    parser.add_argument("--input", required=True, help="Path to generated .xlsx or .json file.")
    parser.add_argument("--report", help="Optional path to write JSON validation report.")
    parser.add_argument("--min-cases", type=int, default=1, help="Minimum expected test cases.")
    args = parser.parse_args()

    input_path = Path(args.input)
    if not input_path.exists():
        print(f"ERROR: File not found: {input_path}", file=sys.stderr)
        return 1

    result = validate_suite(input_path, min_cases=args.min_cases)

    if args.report:
        report_path = Path(args.report)
        report_path.parent.mkdir(parents=True, exist_ok=True)
        with report_path.open("w", encoding="utf-8") as fh:
            json.dump(result, fh, ensure_ascii=False, indent=2)

    print(f"Validation Status : {result['status']}")
    print(f"Input File        : {result['input_file']}")
    print(f"Total Test Cases  : {result['total_test_cases']}")
    print(f"Errors / Warnings : {result['error_count']} / {result['warning_count']}")
    print(f"Techniques Covered: {result['summary']['techniques']}")

    if result["errors"]:
        print("\nErrors:")
        for err in result["errors"]:
            print(f"  - {err}")
    if result["warnings"]:
        print("\nWarnings:")
        for warn in result["warnings"]:
            print(f"  - {warn}")

    return 0 if result["status"] == "PASSED" else 1


if __name__ == "__main__":
    sys.exit(main())
