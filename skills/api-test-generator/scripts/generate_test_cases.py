#!/usr/bin/env python3
"""Automated API Test Case Generator for the api-test-generator skill.

Implements the 10-step processing workflow:
  1. Read API Specification (YAML, JSON, or Markdown)
  2. Identify Endpoints (method, path, auth, roles, response schema)
  3. Extract Request Parameters (path, query, header, body fields)
  4. Determine Equivalence Partitions (valid & invalid partitions)
  5. Determine Boundary Values (min-1, min, min+1, max-1, max, max+1)
  6. Analyze State Transitions (valid, invalid/terminal, repeat actions)
  7. Identify Security Risks (SEC-01..SEC-07)
  8. Generate Structured Test Cases (ISTQB + Security + Schema)
  9. Validate Test Case Structure (via validate_test_cases)
 10. Export Results (.xlsx, .json, .md)
"""

from __future__ import annotations

import argparse
import copy
import json
import re
import sys
from collections import Counter
from pathlib import Path
from typing import Any

import openpyxl
import yaml
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from validate_test_cases import REQUIRED_COLUMNS, validate_suite  # noqa: E402


# ---------------------------------------------------------------------------
# Step 1: Read & Normalize API Specification (YAML / JSON / Markdown)
# ---------------------------------------------------------------------------

def _infer_type_from_value(value: Any) -> str:
    if isinstance(value, bool):
        return "boolean"
    if isinstance(value, int):
        return "integer"
    if isinstance(value, float):
        return "number"
    if isinstance(value, list):
        return "array"
    if isinstance(value, dict):
        return "object"
    return "string"


def _parse_markdown_spec(text: str, spec_name: str) -> dict[str, Any]:
    """Parse human-written Markdown API specifications (e.g. api_specification.md)."""
    features: dict[str, dict[str, Any]] = {}
    current_feature_code = "API"
    current_feature_name = "General API"
    current_auth_note = "none"
    current_role_note = ["public"]

    lines = text.splitlines()
    i = 0
    while i < len(lines):
        line = lines[i].strip()

        sec_match = re.match(r"^##\s+(\d+)\.\s+(.+)$", line)
        if sec_match:
            sec_num, sec_title = sec_match.groups()
            current_feature_code = f"SEC{sec_num.zfill(2)}"
            current_feature_name = sec_title.strip()
            current_auth_note = "bearer_jwt" if "admin" in sec_title.lower() else "none"
            current_role_note = ["admin"] if "admin" in sec_title.lower() else ["public"]
            features.setdefault(
                current_feature_code,
                {
                    "code": current_feature_code,
                    "name": current_feature_name,
                    "endpoints": [],
                    "business_rules": [],
                    "state_machine": {},
                },
            )
            i += 1
            continue

        if "Authorization: Bearer" in line:
            current_auth_note = "bearer_jwt"
            if "Admin" in line or "admin" in line:
                current_role_note = ["admin"]
            elif current_role_note == ["public"]:
                current_role_note = ["user", "admin"]

        ep_matches = re.findall(r"`(GET|POST|PUT|PATCH|DELETE)\s+(/[^`\s]+)`", line)
        if ep_matches:
            feat = features.setdefault(
                current_feature_code,
                {
                    "code": current_feature_code,
                    "name": current_feature_name,
                    "endpoints": [],
                    "business_rules": [],
                    "state_machine": {},
                },
            )
            # Look ahead briefly for JSON body snippet
            sample_body: dict[str, Any] = {}
            lookahead = i + 1
            while lookahead < min(len(lines), i + 25):
                nxt = lines[lookahead].strip()
                if nxt.startswith("## ") or nxt.startswith("### "):
                    break
                if nxt.startswith("```json"):
                    json_lines = []
                    k = lookahead + 1
                    while k < len(lines) and not lines[k].strip().startswith("```"):
                        json_lines.append(lines[k])
                        k += 1
                    try:
                        parsed = json.loads("\n".join(json_lines))
                        if isinstance(parsed, dict):
                            sample_body = parsed
                    except json.JSONDecodeError:
                        pass
                    break
                lookahead += 1

            for method, path in ep_matches:
                is_admin = "/admin" in path or "Admin" in line or current_role_note == ["admin"]
                auth_mode = "bearer_jwt" if (is_admin or current_auth_note == "bearer_jwt" or method != "GET") else "none"
                roles = ["admin"] if is_admin else (["user", "admin"] if auth_mode == "bearer_jwt" else ["public"])
                body_fields = [
                    {
                        "name": k,
                        "type": _infer_type_from_value(v),
                        "required": True,
                        "example": v,
                    }
                    for k, v in sample_body.items()
                ]
                feat["endpoints"].append(
                    {
                        "method": method,
                        "path": path,
                        "summary": f"{method} {path}",
                        "auth": auth_mode,
                        "roles": roles,
                        "idor_sensitive": ":id" in path and not is_admin and auth_mode == "bearer_jwt",
                        "body_schema": body_fields,
                        "success_status": 201 if method == "POST" else 200,
                        "response_schema": {"required_fields": []},
                    }
                )
        i += 1

    return {
        "api_name": spec_name,
        "base_url": "http://localhost:3000",
        "security_requirements": ["SEC-01", "SEC-02", "SEC-03", "SEC-04", "SEC-05", "SEC-06", "SEC-07"],
        "features": list(features.values()),
    }


def load_spec(spec_path: Path) -> dict[str, Any]:
    """Load an API Specification from YAML, JSON, or Markdown."""
    raw_text = spec_path.read_text(encoding="utf-8")
    suffix = spec_path.suffix.lower()

    if suffix == ".json":
        data = json.loads(raw_text)
    elif suffix in {".yaml", ".yml"}:
        data = yaml.safe_load(raw_text)
    elif suffix == ".md":
        data = _parse_markdown_spec(raw_text, spec_path.stem)
    else:
        raise ValueError(f"Unsupported spec extension '{suffix}'. Use .yaml, .yml, .json, or .md.")

    if not isinstance(data, dict):
        raise ValueError("Specification root must be a JSON/YAML object.")

    # Support single-feature root specs as well as multi-feature specs
    if "features" not in data and "endpoints" in data:
        data = {
            "api_name": data.get("api_name", spec_path.stem),
            "base_url": data.get("base_url", "http://localhost:3000"),
            "security_requirements": data.get("security_requirements", ["SEC-01", "SEC-02", "SEC-03", "SEC-04", "SEC-05", "SEC-06", "SEC-07"]),
            "features": [
                {
                    "code": data.get("feature", "API"),
                    "name": data.get("feature_name", data.get("api_name", spec_path.stem)),
                    "endpoints": data["endpoints"],
                    "business_rules": data.get("business_rules", []),
                    "state_machine": data.get("state_machine", {}),
                }
            ],
        }
    return data


# ---------------------------------------------------------------------------
# Steps 2 & 3: Endpoint Identification & Parameter Extraction
# ---------------------------------------------------------------------------

def extract_endpoint_context(endpoint: dict[str, Any]) -> dict[str, Any]:
    """Normalize endpoint metadata, path params, query params, headers, and body fields."""
    method = endpoint["method"].upper()
    path = endpoint["path"]
    params = copy.deepcopy(endpoint.get("parameters", []))

    # Auto-detect path parameters like :id or {id} if not explicitly declared
    declared_path_names = {p["name"] for p in params if p.get("location") == "path"}
    for match in re.findall(r"(?::([a-zA-Z_][a-zA-Z0-9_]*)|\{([a-zA-Z_][a-zA-Z0-9_]*)\})", path):
        pname = match[0] or match[1]
        if pname not in declared_path_names:
            params.append(
                {
                    "name": pname,
                    "location": "path",
                    "type": "integer",
                    "required": True,
                    "min": 1,
                    "example": 1,
                }
            )

    path_params = [p for p in params if p.get("location") == "path"]
    query_params = [p for p in params if p.get("location") == "query"]
    header_params = [p for p in params if p.get("location") == "header"]
    body_fields = copy.deepcopy(endpoint.get("body_schema", []))

    return {
        "method": method,
        "path": path,
        "endpoint_label": f"{method} {path}",
        "summary": endpoint.get("summary", f"{method} {path}"),
        "auth": endpoint.get("auth", "none"),
        "roles": endpoint.get("roles", ["public"]),
        "idor_sensitive": bool(endpoint.get("idor_sensitive", False)),
        "success_status": int(endpoint.get("success_status", 201 if method == "POST" else 200)),
        "not_found_applicable": bool(endpoint.get("not_found_applicable", bool(path_params))),
        "conflict_field": endpoint.get("conflict_field"),
        "required_headers": endpoint.get("required_headers", []),
        "response_schema": endpoint.get("response_schema", {}),
        "path_params": path_params,
        "query_params": query_params,
        "header_params": header_params,
        "body_fields": body_fields,
    }


def _default_precondition(ctx: dict[str, Any], role_override: str | None = None) -> str:
    parts = ["Backend EShop SUT đang chạy và database đã seed dữ liệu hợp lệ."]
    if ctx["auth"] != "none":
        role = role_override or ("admin" if ctx["roles"] == ["admin"] else "user")
        if role == "admin":
            parts.append("Đã đăng nhập tài khoản Admin để lấy JWT adminToken hợp lệ.")
        else:
            parts.append("Đã đăng nhập tài khoản User thường để lấy JWT userToken hợp lệ.")
    if ctx["path_params"]:
        parts.append("Tài nguyên mục tiêu (ví dụ id=1) tồn tại trong database.")
    return " ".join(parts)


def _baseline_body(body_fields: list[dict[str, Any]]) -> dict[str, Any]:
    payload: dict[str, Any] = {}
    for field in body_fields:
        if "example" in field:
            payload[field["name"]] = field["example"]
        elif field.get("enum"):
            payload[field["name"]] = field["enum"][0]
        elif field.get("type") in {"integer", "number"}:
            payload[field["name"]] = field.get("min", 1)
        elif field.get("type") == "boolean":
            payload[field["name"]] = True
        elif field.get("type") == "array":
            payload[field["name"]] = []
        else:
            payload[field["name"]] = f"valid_{field['name']}"
    return payload


def _format_test_data(
    ctx: dict[str, Any],
    path_override: dict[str, Any] | None = None,
    query_override: dict[str, Any] | None = None,
    body_override: dict[str, Any] | str | None = None,
    headers_note: str | None = None,
) -> str:
    chunks: list[str] = []
    if path_override is not None:
        chunks.append("Path: " + ", ".join(f"{k}={v!r}" for k, v in path_override.items()))
    elif ctx["path_params"]:
        chunks.append("Path: " + ", ".join(f"{p['name']}={p.get('example', 1)}" for p in ctx["path_params"]))

    if query_override:
        chunks.append("Query: " + "&".join(f"{k}={v}" for k, v in query_override.items()))

    if headers_note:
        chunks.append(f"Headers: {headers_note}")
    elif ctx["auth"] != "none":
        tok = "{{adminToken}}" if ctx["roles"] == ["admin"] else "{{userToken}}"
        chunks.append(f"Headers: Authorization: Bearer {tok}, X-Student-Id: {{{{studentId}}}}")
    else:
        chunks.append("Headers: X-Student-Id: {{studentId}}")

    if body_override is not None:
        if isinstance(body_override, str):
            chunks.append(f"Body (raw): {body_override}")
        else:
            chunks.append("Body (JSON): " + json.dumps(body_override, ensure_ascii=False))
    elif ctx["body_fields"]:
        chunks.append("Body (JSON): " + json.dumps(_baseline_body(ctx["body_fields"]), ensure_ascii=False))

    return "\n".join(chunks)


def _make_tc(
    feature_code: str,
    endpoint_label: str,
    scenario: str,
    technique: str,
    preconditions: str,
    test_data: str,
    steps: str,
    expected_status: int | str,
    expected_result: str,
    priority: str,
    category: str,
    security_tag: str = "",
) -> dict[str, Any]:
    return {
        "TC_ID": "",  # Assigned after deduplication
        "Feature": feature_code,
        "Endpoint": endpoint_label,
        "Scenario": scenario,
        "Technique": technique,
        "Preconditions": preconditions,
        "Test Data": test_data,
        "Steps": steps,
        "Expected Status": str(expected_status),
        "Expected Result": expected_result,
        "Priority": priority,
        "_category": category,
        "_security_tag": security_tag,
    }


# ---------------------------------------------------------------------------
# Steps 4, 5, 6, 7, 8: Test Design Technique Generators
# ---------------------------------------------------------------------------

def generate_positive_and_schema_cases(feature_code: str, ctx: dict[str, Any]) -> list[dict[str, Any]]:
    cases: list[dict[str, Any]] = []
    ep = ctx["endpoint_label"]
    status = ctx["success_status"]
    pre = _default_precondition(ctx)
    req_fields = ctx["response_schema"].get("required_fields", [])
    schema_desc = (
        f"Response JSON chứa đầy đủ các trường: {', '.join(req_fields)} đúng kiểu dữ liệu khai báo."
        if req_fields
        else "Response JSON hợp lệ, đúng Content-Type application/json và cấu trúc đặc tả."
    )

    cases.append(
        _make_tc(
            feature_code,
            ep,
            f"Thực thi thành công (Happy Path) & kiểm tra Response Schema cho {ep}",
            "Positive Testing, Schema Validation",
            pre,
            _format_test_data(ctx),
            f"1. Gửi request {ep} với dữ liệu hợp lệ.\n2. Kiểm tra HTTP status code và schema các trường trong JSON response.",
            status,
            f"Trả về HTTP {status}. {schema_desc}",
            "Critical",
            "Positive & Schema",
        )
    )

    # Enum valid values coverage
    for param in ctx["query_params"] + ctx["body_fields"]:
        enum_vals = param.get("enum") or []
        if len(enum_vals) > 1:
            alt_val = enum_vals[1]
            if param in ctx["query_params"]:
                td = _format_test_data(ctx, query_override={param["name"]: alt_val})
            else:
                body = _baseline_body(ctx["body_fields"])
                body[param["name"]] = alt_val
                td = _format_test_data(ctx, body_override=body)
            cases.append(
                _make_tc(
                    feature_code,
                    ep,
                    f"Chấp nhận giá trị enum hợp lệ '{param['name']}={alt_val}' trên {ep}",
                    "Equivalence Partitioning, Schema Validation",
                    pre,
                    td,
                    f"1. Gửi request {ep} với {param['name']}={alt_val!r}.\n2. Xác nhận API xử lý thành công và giữ đúng kiểu dữ liệu response.",
                    status,
                    f"Trả về HTTP {status}; dữ liệu phản ánh đúng phân vùng hợp lệ '{alt_val}'.",
                    "High",
                    "Equivalence Partitioning",
                )
            )

    # Optional query/search parameter empty result case for GET collection endpoints
    if ctx["method"] == "GET" and not ctx["path_params"]:
        for qp in ctx["query_params"]:
            cases.append(
                _make_tc(
                    feature_code,
                    ep,
                    f"Truy vấn tham số '{qp['name']}' không khớp dữ liệu trả về danh sách rỗng hợp lệ",
                    "Equivalence Partitioning, Schema Validation",
                    pre,
                    _format_test_data(ctx, query_override={qp["name"]: "__NON_EXISTENT_KEYWORD__"}),
                    f"1. Gửi request {ep}?{qp['name']}=__NON_EXISTENT_KEYWORD__.\n2. Kiểm tra kiểu dữ liệu response.",
                    200,
                    "Trả về HTTP 200 với mảng JSON rỗng [] (hoặc items: []), không trả 404 hay null.",
                    "Medium",
                    "Schema Validation",
                )
            )

    return cases


def _with_unique_conflict_value(ctx: dict[str, Any], body: dict[str, Any], suffix: str) -> dict[str, Any]:
    """Ensure valid mutation test cases avoid duplicate unique-key collisions."""
    cf = ctx.get("conflict_field")
    if cf and cf in body and isinstance(body[cf], str):
        updated = dict(body)
        updated[cf] = f"{body[cf]}_{suffix}"
        return updated
    return body


def generate_ep_and_bva_cases(feature_code: str, ctx: dict[str, Any]) -> list[dict[str, Any]]:
    cases: list[dict[str, Any]] = []
    ep = ctx["endpoint_label"]
    pre = _default_precondition(ctx)
    status = ctx["success_status"]

    # Path parameter EP & BVA
    for p in ctx["path_params"]:
        pname = p["name"]
        if p.get("type") in {"integer", "number"}:
            min_v = p.get("min", 1)
            invalid_below = min_v - 1
            cases.append(
                _make_tc(
                    feature_code,
                    ep,
                    f"[BVA] Path parameter '{pname}' tại biên không hợp lệ ({pname}={invalid_below})",
                    "Boundary Value Analysis, Negative Testing",
                    pre,
                    _format_test_data(ctx, path_override={pname: invalid_below}),
                    f"1. Gửi request với {pname}={invalid_below}.\n2. Kiểm tra mã lỗi và thông báo.",
                    "400/404",
                    f"Từ chối giá trị biên ngoài miền {pname}={invalid_below} với 400 hoặc 404, không trả 500.",
                    "High",
                    "Boundary Value Analysis",
                )
            )
            cases.append(
                _make_tc(
                    feature_code,
                    ep,
                    f"[EP] Path parameter '{pname}' sai kiểu dữ liệu (chuỗi ký tự 'abc')",
                    "Equivalence Partitioning, Error Handling Testing",
                    pre,
                    _format_test_data(ctx, path_override={pname: "abc"}),
                    f"1. Gửi request với {pname}='abc'.\n2. Kiểm tra hệ thống xử lý lỗi kiểu dữ liệu.",
                    "400/404",
                    "Trả về 400 Bad Request hoặc 404 Not Found với JSON error sạch, không sập server (500).",
                    "High",
                    "Equivalence Partitioning",
                )
            )

    # Body field EP & BVA
    base_body = _baseline_body(ctx["body_fields"])
    bva_seq = 0
    for field in ctx["body_fields"]:
        fname = field["name"]
        ftype = field.get("type", "string")

        # Boundary values for numeric fields
        if ftype in {"integer", "number"}:
            if "min" in field:
                mn = field["min"]
                step = 1 if ftype == "integer" else 0.01
                for val, label, valid_flag in [
                    (mn - step, "min - 1 (Invalid Lower Boundary)", False),
                    (mn, "min (Valid Lower Boundary)", True),
                    (mn + step, "min + 1 (Valid Inside Boundary)", True),
                ]:
                    if valid_flag and "max" in field and val > field["max"]:
                        continue
                    bva_seq += 1
                    b = dict(base_body)
                    b[fname] = round(val, 2) if isinstance(val, float) else val
                    if valid_flag:
                        b = _with_unique_conflict_value(ctx, b, f"BVA{bva_seq}")
                    exp_code = status if valid_flag else 400
                    cases.append(
                        _make_tc(
                            feature_code,
                            ep,
                            f"[BVA] Trường '{fname}' giá trị {label}: {b[fname]}",
                            "Boundary Value Analysis" + ("" if valid_flag else ", Negative Testing"),
                            pre,
                            _format_test_data(ctx, body_override=b),
                            f"1. Đặt {fname}={b[fname]} trong JSON body.\n2. Gửi {ep} và kiểm tra status code.",
                            exp_code,
                            f"{'Chấp nhận giá trị biên hợp lệ' if valid_flag else 'Từ chối giá trị dưới biên tối thiểu'} với HTTP {exp_code}.",
                            "High",
                            "Boundary Value Analysis",
                        )
                    )
            if "max" in field:
                mx = field["max"]
                step = 1 if ftype == "integer" else 0.01
                for val, label, valid_flag in [
                    (mx - step, "max - 1 (Valid Inside Boundary)", True),
                    (mx, "max (Valid Upper Boundary)", True),
                    (mx + step, "max + 1 (Invalid Upper Boundary)", False),
                ]:
                    if valid_flag and "min" in field and val < field["min"]:
                        continue
                    bva_seq += 1
                    b = dict(base_body)
                    b[fname] = round(val, 2) if isinstance(val, float) else val
                    if valid_flag:
                        b = _with_unique_conflict_value(ctx, b, f"BVA{bva_seq}")
                    exp_code = status if valid_flag else 400
                    cases.append(
                        _make_tc(
                            feature_code,
                            ep,
                            f"[BVA] Trường '{fname}' giá trị {label}: {b[fname]}",
                            "Boundary Value Analysis" + ("" if valid_flag else ", Negative Testing"),
                            pre,
                            _format_test_data(ctx, body_override=b),
                            f"1. Đặt {fname}={b[fname]} trong JSON body.\n2. Gửi {ep} và kiểm tra status code.",
                            exp_code,
                            f"{'Chấp nhận giá trị biên trên hợp lệ' if valid_flag else 'Từ chối giá trị vượt ngưỡng tối đa'} với HTTP {exp_code}.",
                            "High",
                            "Boundary Value Analysis",
                        )
                    )

            # Wrong data type for numeric field
            b_str = dict(base_body)
            b_str[fname] = "invalid_number"
            cases.append(
                _make_tc(
                    feature_code,
                    ep,
                    f"[EP] Trường số '{fname}' nhận kiểu chuỗi không hợp lệ",
                    "Equivalence Partitioning, Negative Testing",
                    pre,
                    _format_test_data(ctx, body_override=b_str),
                    f"1. Đặt {fname}='invalid_number'.\n2. Gửi {ep} và kiểm tra validation.",
                    400,
                    f"Trả về HTTP 400 Bad Request báo lỗi kiểu dữ liệu trường '{fname}'.",
                    "Medium",
                    "Equivalence Partitioning",
                )
            )

        # Boundary & EP for string fields
        elif ftype == "string":
            if "minLength" in field and field["minLength"] > 0:
                ml = field["minLength"]
                b_short = dict(base_body)
                b_short[fname] = "A" * max(0, ml - 1)
                cases.append(
                    _make_tc(
                        feature_code,
                        ep,
                        f"[BVA] Chuỗi '{fname}' ngắn hơn minLength={ml} (độ dài {len(b_short[fname])})",
                        "Boundary Value Analysis, Negative Testing",
                        pre,
                        _format_test_data(ctx, body_override=b_short),
                        f"1. Đặt '{fname}' có độ dài {len(b_short[fname])}.\n2. Gửi {ep}.",
                        400,
                        f"Từ chối với HTTP 400 vì '{fname}' ngắn hơn độ dài tối thiểu {ml}.",
                        "Medium",
                        "Boundary Value Analysis",
                    )
                )
            if "maxLength" in field:
                mxl = field["maxLength"]
                b_long = dict(base_body)
                b_long[fname] = "A" * (mxl + 1)
                cases.append(
                    _make_tc(
                        feature_code,
                        ep,
                        f"[BVA] Chuỗi '{fname}' vượt quá maxLength={mxl} (độ dài {mxl + 1})",
                        "Boundary Value Analysis, Negative Testing",
                        pre,
                        _format_test_data(ctx, body_override=b_long),
                        f"1. Đặt '{fname}' dài {mxl + 1} ký tự.\n2. Gửi {ep}.",
                        400,
                        f"Từ chối với HTTP 400 vì '{fname}' vượt quá độ dài tối đa {mxl}.",
                        "Medium",
                        "Boundary Value Analysis",
                    )
                )
            if field.get("enum"):
                b_enum = dict(base_body)
                b_enum[fname] = "INVALID_ENUM_OPTION"
                cases.append(
                    _make_tc(
                        feature_code,
                        ep,
                        f"[EP] Trường enum '{fname}' nhận giá trị ngoài danh sách cho phép",
                        "Equivalence Partitioning, Negative Testing",
                        pre,
                        _format_test_data(ctx, body_override=b_enum),
                        f"1. Đặt {fname}='INVALID_ENUM_OPTION'.\n2. Gửi {ep}.",
                        400,
                        f"Trả về HTTP 400 thông báo giá trị '{fname}' phải thuộc {field['enum']}.",
                        "High",
                        "Equivalence Partitioning",
                    )
                )
            if field.get("format") == "date":
                b_past = dict(base_body)
                b_past[fname] = "invalid-date-format"
                cases.append(
                    _make_tc(
                        feature_code,
                        ep,
                        f"[EP] Trường ngày '{fname}' sai định dạng YYYY-MM-DD",
                        "Equivalence Partitioning, Negative Testing",
                        pre,
                        _format_test_data(ctx, body_override=b_past),
                        f"1. Đặt {fname}='invalid-date-format'.\n2. Gửi {ep}.",
                        400,
                        f"Trả về HTTP 400 từ chối định dạng ngày không hợp lệ cho '{fname}'.",
                        "Medium",
                        "Equivalence Partitioning",
                    )
                )
            if field.get("required"):
                b_empty = dict(base_body)
                b_empty[fname] = ""
                cases.append(
                    _make_tc(
                        feature_code,
                        ep,
                        f"[EP] Trường chuỗi bắt buộc '{fname}' là chuỗi rỗng \"\"",
                        "Equivalence Partitioning, Negative Testing",
                        pre,
                        _format_test_data(ctx, body_override=b_empty),
                        f"1. Đặt {fname}=\"\".\n2. Gửi {ep}.",
                        400,
                        f"Trả về HTTP 400 Bad Request, không chấp nhận giá trị rỗng cho '{fname}'.",
                        "High",
                        "Negative Testing",
                    )
                )

    return cases


def generate_business_rule_cases(
    feature_code: str, feature_obj: dict[str, Any], endpoints_ctx: list[dict[str, Any]]
) -> list[dict[str, Any]]:
    cases: list[dict[str, Any]] = []
    default_ep = endpoints_ctx[0]["endpoint_label"] if endpoints_ctx else "GET /"
    ep_map = {ctx["endpoint_label"]: ctx for ctx in endpoints_ctx}

    for rule in feature_obj.get("business_rules", []):
        ep_label = rule.get("endpoint", default_ep)
        ctx = ep_map.get(ep_label, endpoints_ctx[0])
        pre = _default_precondition(ctx)
        td_raw = rule.get("test_data", _format_test_data(ctx))
        td = json.dumps(td_raw, ensure_ascii=False) if isinstance(td_raw, dict) else str(td_raw)
        exp_status = rule.get("expected_status", 400)
        rule_id = rule.get("id", "BR")
        cases.append(
            _make_tc(
                feature_code,
                ep_label,
                f"[{rule_id}] {rule.get('description', 'Kiểm tra quy tắc nghiệp vụ')}",
                "Decision Table Testing",
                pre,
                td,
                f"1. Chuẩn bị điều kiện theo {rule_id}.\n2. Gửi request {ep_label}.\n3. Kiểm tra HTTP status và kết quả tính toán/từ chối.",
                exp_status,
                rule.get("expected_result", f"Hệ thống xử lý đúng theo quy tắc {rule_id} với HTTP {exp_status}."),
                rule.get("priority", "High"),
                "Business Rules (Decision Table)",
            )
        )

    # Duplicate/Conflict rule when endpoint declares conflict_field
    for ctx in endpoints_ctx:
        if ctx.get("conflict_field"):
            cf = ctx["conflict_field"]
            base_body = _baseline_body(ctx["body_fields"])
            cases.append(
                _make_tc(
                    feature_code,
                    ctx["endpoint_label"],
                    f"Tạo bản ghi trùng khóa duy nhất '{cf}' gây xung đột dữ liệu",
                    "Decision Table Testing, Error Handling Testing",
                    _default_precondition(ctx) + f" Bản ghi có {cf}={base_body.get(cf)!r} đã tồn tại.",
                    _format_test_data(ctx, body_override=base_body),
                    f"1. Đảm bảo {cf} đã tồn tại.\n2. Gửi lại {ctx['endpoint_label']} với cùng {cf}.\n3. Kiểm tra HTTP status.",
                    "400/409",
                    f"Trả về HTTP 409 Conflict hoặc 400 Bad Request, không ghi đè hoặc tạo bản ghi trùng '{cf}'.",
                    "High",
                    "Error Handling",
                )
            )
    return cases


def generate_state_transition_cases(
    feature_code: str, feature_obj: dict[str, Any], endpoints_ctx: list[dict[str, Any]]
) -> list[dict[str, Any]]:
    cases: list[dict[str, Any]] = []
    sm = feature_obj.get("state_machine") or {}
    default_ep = endpoints_ctx[0]["endpoint_label"] if endpoints_ctx else "GET /"
    ep_map = {ctx["endpoint_label"]: ctx for ctx in endpoints_ctx}

    for tr in sm.get("transitions", []):
        ep_label = tr.get("endpoint", default_ep)
        ctx = ep_map.get(ep_label, endpoints_ctx[0])
        is_valid = bool(tr.get("valid", True))
        frm = tr.get("from", "Initial")
        to = tr.get("to", "Target")
        exp_status = tr.get("expected_status", ctx["success_status"] if is_valid else 400)
        td = tr.get("test_data")
        td_str = (
            _format_test_data(ctx, body_override=td)
            if isinstance(td, dict)
            else str(td or _format_test_data(ctx))
        )
        cases.append(
            _make_tc(
                feature_code,
                ep_label,
                f"[State Transition] Chuyển trạng thái {'hợp lệ' if is_valid else 'bất hợp lệ'}: {frm} -> {to}",
                "State Transition Testing" + ("" if is_valid else ", Negative Testing"),
                _default_precondition(ctx) + f" Tài nguyên hiện đang ở trạng thái '{frm}'.",
                td_str,
                f"1. Đảm bảo tài nguyên ở trạng thái '{frm}'.\n2. Gọi {ep_label} để chuyển sang '{to}'.\n3. Kiểm tra HTTP status và trạng thái mới trong DB.",
                exp_status,
                tr.get(
                    "expected_result",
                    f"{'Chuyển trạng thái thành công sang ' + to if is_valid else 'Từ chối chuyển trạng thái bất hợp lệ'} với HTTP {exp_status}.",
                ),
                "High",
                "State Transition",
            )
        )

    # Automatic repeat-delete / idempotency transition for DELETE endpoints when not already in state_machine
    explicit_delete_invalid = any(
        tr.get("endpoint", "").startswith("DELETE ") and not bool(tr.get("valid", True))
        for tr in sm.get("transitions", [])
    )
    if not explicit_delete_invalid:
        for ctx in endpoints_ctx:
            if ctx["method"] == "DELETE":
                cases.append(
                    _make_tc(
                        feature_code,
                        ctx["endpoint_label"],
                        f"[State Transition] Xóa lặp lại (Double Delete) tài nguyên đã bị xóa trên {ctx['endpoint_label']}",
                        "State Transition Testing, Error Handling Testing",
                        _default_precondition(ctx) + " Tài nguyên đích đã bị xóa trước đó.",
                        _format_test_data(ctx, path_override={p["name"]: 2 for p in ctx["path_params"]}) + "\nNote: Resource already deleted",
                        f"1. Xóa tài nguyên lần 1 thành công.\n2. Gửi tiếp {ctx['endpoint_label']} lần 2 với cùng ID.\n3. Kiểm tra HTTP status.",
                        404,
                        "Trả về HTTP 404 Not Found cho lần xóa thứ 2 vì tài nguyên không còn ở trạng thái Active.",
                        "High",
                        "State Transition",
                    )
                )
    return cases


def generate_negative_and_error_cases(feature_code: str, ctx: dict[str, Any]) -> list[dict[str, Any]]:
    cases: list[dict[str, Any]] = []
    ep = ctx["endpoint_label"]
    pre = _default_precondition(ctx)
    base_body = _baseline_body(ctx["body_fields"])

    # Missing each required body field
    for field in ctx["body_fields"]:
        if field.get("required"):
            fname = field["name"]
            b = {k: v for k, v in base_body.items() if k != fname}
            cases.append(
                _make_tc(
                    feature_code,
                    ep,
                    f"Thiếu trường bắt buộc '{fname}' trong Request Body",
                    "Negative Testing, Error Handling Testing",
                    pre,
                    _format_test_data(ctx, body_override=b),
                    f"1. Gửi {ep} với JSON body thiếu trường '{fname}'.\n2. Kiểm tra mã lỗi và message.",
                    400,
                    f"Trả về HTTP 400 Bad Request nêu rõ thiếu trường '{fname}', không tạo/sửa dữ liệu.",
                    "High",
                    "Negative & Error Handling",
                )
            )

    # Malformed JSON payload for write endpoints
    if ctx["method"] in {"POST", "PUT", "PATCH"} and ctx["body_fields"]:
        cases.append(
            _make_tc(
                feature_code,
                ep,
                f"Gửi JSON Body sai cú pháp (Malformed JSON) tới {ep}",
                "Negative Testing, Error Handling Testing",
                pre,
                _format_test_data(ctx, body_override="{invalid_json: "),
                f"1. Gửi {ep} với Content-Type: application/json nhưng body lỗi cú pháp.\n2. Kiểm tra phản hồi lỗi.",
                400,
                "Trả về HTTP 400 Bad Request, không trả 500 Internal Server Error và không lộ stack trace.",
                "Medium",
                "Negative & Error Handling",
            )
        )

    # Non-existent ID -> 404
    if ctx["not_found_applicable"] and ctx["path_params"]:
        p0 = ctx["path_params"][0]["name"]
        cases.append(
            _make_tc(
                feature_code,
                ep,
                f"Truy xuất tài nguyên không tồn tại ({p0}=999999) trên {ep}",
                "Negative Testing, Error Handling Testing",
                pre,
                _format_test_data(ctx, path_override={p0: 999999}),
                f"1. Gửi {ep} với {p0}=999999 không có trong DB.\n2. Kiểm tra HTTP status.",
                404,
                "Trả về HTTP 404 Not Found với thông báo không tìm thấy tài nguyên.",
                "High",
                "Negative & Error Handling",
            )
        )

    return cases


def generate_security_cases(
    feature_code: str, ctx: dict[str, Any], sec_reqs: set[str]
) -> list[dict[str, Any]]:
    cases: list[dict[str, Any]] = []
    ep = ctx["endpoint_label"]
    base_pre = _default_precondition(ctx)

    # SEC-01: Authentication Enforcement
    if "SEC-01" in sec_reqs and ctx["auth"] != "none":
        cases.append(
            _make_tc(
                feature_code,
                ep,
                f"[SEC-01] Gọi {ep} khi thiếu header Authorization",
                "Security Testing",
                "Backend đang chạy; không đính kèm header Authorization.",
                _format_test_data(ctx, headers_note="X-Student-Id: {{studentId}} (No Authorization header)"),
                f"1. Gửi {ep} không có Authorization header.\n2. Kiểm tra mã lỗi HTTP.",
                401,
                "Từ chối truy cập với HTTP 401 Unauthorized.",
                "Critical",
                "Security (SEC-01)",
                "SEC-01",
            )
        )
        cases.append(
            _make_tc(
                feature_code,
                ep,
                f"[SEC-01] Gọi {ep} với JWT Token giả mạo / sai chữ ký",
                "Security Testing",
                "Backend đang chạy; sử dụng token sai chữ ký.",
                _format_test_data(ctx, headers_note="Authorization: Bearer invalid.jwt.token, X-Student-Id: {{studentId}}"),
                f"1. Gửi {ep} với JWT không hợp lệ.\n2. Kiểm tra mã lỗi HTTP.",
                401,
                "Từ chối token không hợp lệ với HTTP 401 Unauthorized.",
                "Critical",
                "Security (SEC-01)",
                "SEC-01",
            )
        )

    # SEC-02: RBAC / Privilege Escalation
    if "SEC-02" in sec_reqs and ctx["roles"] == ["admin"]:
        cases.append(
            _make_tc(
                feature_code,
                ep,
                f"[SEC-02] User thường leo thang đặc quyền gọi Admin endpoint {ep}",
                "Security Testing",
                "Đã đăng nhập tài khoản User thường (role='user') để lấy userToken.",
                _format_test_data(ctx, headers_note="Authorization: Bearer {{userToken}}, X-Student-Id: {{studentId}}"),
                f"1. Dùng JWT của User thường gửi request {ep}.\n2. Kiểm tra HTTP status.",
                403,
                "Chặn leo thang đặc quyền với HTTP 403 Forbidden.",
                "Critical",
                "Security (SEC-02)",
                "SEC-02",
            )
        )

    # SEC-03: BOLA / IDOR
    if "SEC-03" in sec_reqs and ctx["idor_sensitive"]:
        cases.append(
            _make_tc(
                feature_code,
                ep,
                f"[SEC-03] IDOR/BOLA: User A truy cập hoặc thao tác tài nguyên của User B qua {ep}",
                "Security Testing",
                "User A và User B đều tồn tại; tài nguyên mục tiêu thuộc về User B.",
                _format_test_data(ctx, headers_note="Authorization: Bearer {{userToken_UserA}}, X-Student-Id: {{studentId}}"),
                f"1. Đăng nhập User A.\n2. Gửi {ep} trỏ tới ID tài nguyên của User B.\n3. Kiểm tra kiểm soát quyền sở hữu.",
                "403/404",
                "Ngăn truy cập chéo với HTTP 403 Forbidden hoặc 404 Not Found; tuyệt đối không trả dữ liệu User B.",
                "Critical",
                "Security (SEC-03)",
                "SEC-03",
            )
        )

    # SEC-04: SQLi & XSS Injection
    if "SEC-04" in sec_reqs:
        sqli_td = None
        if ctx["path_params"]:
            p0 = ctx["path_params"][0]["name"]
            sqli_td = _format_test_data(ctx, path_override={p0: "1' OR '1'='1"})
        elif ctx["query_params"]:
            q0 = ctx["query_params"][0]["name"]
            sqli_td = _format_test_data(ctx, query_override={q0: "' OR 1=1--"})
        elif ctx["body_fields"]:
            str_fields = [f["name"] for f in ctx["body_fields"] if f.get("type") == "string"]
            target_f = str_fields[0] if str_fields else ctx["body_fields"][0]["name"]
            b = _baseline_body(ctx["body_fields"])
            b[target_f] = "' OR 1=1--"
            sqli_td = _format_test_data(ctx, body_override=b)

        if sqli_td:
            cases.append(
                _make_tc(
                    feature_code,
                    ep,
                    f"[SEC-04] Kiểm thử SQL Injection payload trên {ep}",
                    "Security Testing, Negative Testing",
                    base_pre,
                    sqli_td,
                    f"1. Chèn payload SQLi (' OR 1=1--) vào tham số đầu vào của {ep}.\n2. Kiểm tra status code và nội dung response.",
                    "400/404",
                    "Không rò rỉ lỗi SQL/stack trace, không trả về dữ liệu bất thường hoặc HTTP 500.",
                    "High",
                    "Security (SEC-04)",
                    "SEC-04",
                )
            )

        str_fields = [f["name"] for f in ctx["body_fields"] if f.get("type") == "string"]
        if ctx["method"] in {"POST", "PUT", "PATCH"} and str_fields:
            b_xss = _baseline_body(ctx["body_fields"])
            b_xss[str_fields[0]] = "<script>alert('XSS')</script>"
            cases.append(
                _make_tc(
                    feature_code,
                    ep,
                    f"[SEC-04] Kiểm thử XSS payload trong trường '{str_fields[0]}' trên {ep}",
                    "Security Testing",
                    base_pre,
                    _format_test_data(ctx, body_override=b_xss),
                    f"1. Gửi {ep} với {str_fields[0]}='<script>alert(1)</script>'.\n2. Kiểm tra hệ thống từ chối hoặc sanitize an toàn.",
                    "400/201",
                    "Payload HTML/script bị từ chối (400) hoặc được sanitize/encode trước khi lưu và hiển thị.",
                    "High",
                    "Security (SEC-04)",
                    "SEC-04",
                )
            )

    # SEC-05: Mass Assignment
    if "SEC-05" in sec_reqs and ctx["method"] in {"POST", "PUT", "PATCH"} and ctx["body_fields"]:
        b_mass = _baseline_body(ctx["body_fields"])
        b_mass["role"] = "admin"
        b_mass["is_admin"] = True
        cases.append(
            _make_tc(
                feature_code,
                ep,
                f"[SEC-05] Mass Assignment: Chèn trường nhạy cảm (role='admin', is_admin=true) vào {ep}",
                "Security Testing",
                base_pre,
                _format_test_data(ctx, body_override=b_mass),
                f"1. Gửi {ep} kèm trường ngoài whitelist role='admin', is_admin=true.\n2. Kiểm tra response và DB.",
                "400/200",
                "Hệ thống từ chối (400) hoặc bỏ qua hoàn toàn trường lạ; không cho phép nâng quyền/ghi đè cột nhạy cảm.",
                "High",
                "Security (SEC-05)",
                "SEC-05",
            )
        )

    # SEC-06: Business Logic / Negative Financial or Quota Abuse
    if "SEC-06" in sec_reqs:
        sensitive_nums = [
            f for f in ctx["body_fields"]
            if f.get("type") in {"integer", "number"}
            and any(k in f["name"].lower() for k in ("price", "amount", "discount", "qty", "quantity", "uses"))
            and "min" not in f
        ]
        if sensitive_nums:
            f0 = sensitive_nums[0]
            b_neg = _baseline_body(ctx["body_fields"])
            b_neg[f0["name"]] = -100
            cases.append(
                _make_tc(
                    feature_code,
                    ep,
                    f"[SEC-06] Lạm dụng nghiệp vụ: Truyền giá trị âm cho '{f0['name']}' (-100) trên {ep}",
                    "Security Testing, Negative Testing",
                    base_pre,
                    _format_test_data(ctx, body_override=b_neg),
                    f"1. Gửi {ep} với {f0['name']}=-100.\n2. Kiểm tra validation nghiệp vụ.",
                    400,
                    f"Từ chối giá trị âm cho '{f0['name']}' với HTTP 400 Bad Request.",
                    "Critical",
                    "Security (SEC-06)",
                    "SEC-06",
                )
            )

    # SEC-07: Method Tampering / Header Security
    if "SEC-07" in sec_reqs:
        bad_method = "PATCH" if ctx["method"] != "PATCH" else "DELETE"
        cases.append(
            _make_tc(
                feature_code,
                ep,
                f"[SEC-07] Gửi HTTP Method không hỗ trợ ({bad_method}) tới {ctx['path']}",
                "Security Testing, Error Handling Testing",
                base_pre,
                f"Method override: {bad_method} {ctx['path']}\nHeaders: X-Student-Id: {{{{studentId}}}}",
                f"1. Gửi request {bad_method} {ctx['path']}.\n2. Kiểm tra phản hồi lỗi.",
                "404/405",
                "Trả về 405 Method Not Allowed hoặc 404 Not Found sạch sẽ, không trả stack trace.",
                "Low",
                "Security (SEC-07)",
                "SEC-07",
            )
        )

    return cases


# ---------------------------------------------------------------------------
# Step 8 & 10: Pipeline Orchestrator & Exporters (.xlsx, .json, .md)
# ---------------------------------------------------------------------------

def generate_for_feature(feature_obj: dict[str, Any], sec_reqs: set[str]) -> list[dict[str, Any]]:
    fcode = str(feature_obj.get("code", "API")).upper()
    endpoints = feature_obj.get("endpoints", [])
    endpoints_ctx = [extract_endpoint_context(ep) for ep in endpoints]

    raw_cases: list[dict[str, Any]] = []
    for ctx in endpoints_ctx:
        raw_cases.extend(generate_positive_and_schema_cases(fcode, ctx))
        raw_cases.extend(generate_ep_and_bva_cases(fcode, ctx))
        raw_cases.extend(generate_negative_and_error_cases(fcode, ctx))
        raw_cases.extend(generate_security_cases(fcode, ctx, sec_reqs))

    raw_cases.extend(generate_business_rule_cases(fcode, feature_obj, endpoints_ctx))
    raw_cases.extend(generate_state_transition_cases(fcode, feature_obj, endpoints_ctx))

    # Deduplicate by (Endpoint, Scenario)
    deduped: list[dict[str, Any]] = []
    seen: set[tuple[str, str]] = set()
    for tc in raw_cases:
        key = (tc["Endpoint"], tc["Scenario"].lower())
        if key not in seen:
            seen.add(key)
            deduped.append(tc)

    for idx, tc in enumerate(deduped, start=1):
        tc["TC_ID"] = f"{fcode}-TC-{idx:03d}"

    return deduped


def _style_worksheet(ws: openpyxl.worksheet.worksheet.Worksheet, col_widths: dict[int, int]) -> None:
    header_fill = PatternFill("solid", fgColor="1F4E78")
    header_font = Font(bold=True, color="FFFFFF", size=11)
    zebra_fill = PatternFill("solid", fgColor="F5F8FC")
    thin = Side(style="thin", color="D0D7DE")
    border = Border(left=thin, right=thin, top=thin, bottom=thin)

    for cell in ws[1]:
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        cell.border = border

    for r_idx in range(2, ws.max_row + 1):
        for c_idx in range(1, ws.max_column + 1):
            cell = ws.cell(row=r_idx, column=c_idx)
            cell.alignment = Alignment(vertical="top", wrap_text=True)
            cell.border = border
            if r_idx % 2 == 0:
                cell.fill = zebra_fill

    for col_idx, width in col_widths.items():
        ws.column_dimensions[get_column_letter(col_idx)].width = width
    ws.freeze_panes = "A2"
    ws.auto_filter.ref = ws.dimensions


def export_excel(
    output_path: Path, feature_label: str, cases: list[dict[str, Any]], spec_name: str
) -> None:
    wb = openpyxl.Workbook()
    ws_tc = wb.active
    sheet_name = f"{feature_label}_Test_Cases" if feature_label != "ALL" else "Generated_Test_Cases"
    ws_tc.title = sheet_name[:31]

    ws_tc.append(REQUIRED_COLUMNS)
    for tc in cases:
        ws_tc.append([tc[col] for col in REQUIRED_COLUMNS])

    _style_worksheet(
        ws_tc,
        {1: 15, 2: 10, 3: 28, 4: 44, 5: 30, 6: 38, 7: 44, 8: 40, 9: 15, 10: 46, 11: 12},
    )

    # Sheet 2: Coverage_Matrix
    ws_cov = wb.create_sheet("Coverage_Matrix")
    ws_cov.append(["Dimension", "Item", "Test Case Count", "Percentage"])
    total = max(1, len(cases))

    ep_counts = Counter(c["Endpoint"] for c in cases)
    for ep, cnt in sorted(ep_counts.items()):
        ws_cov.append(["Endpoint", ep, cnt, f"{cnt * 100 / total:.1f}%"])

    tech_counts: Counter[str] = Counter()
    for c in cases:
        for t in [x.strip() for x in c["Technique"].split(",") if x.strip()]:
            tech_counts[t] += 1
    for tech, cnt in tech_counts.most_common():
        ws_cov.append(["ISTQB / Security Technique", tech, cnt, f"{cnt * 100 / total:.1f}%"])

    sec_counts = Counter(c["_security_tag"] for c in cases if c.get("_security_tag"))
    for tag, cnt in sorted(sec_counts.items()):
        ws_cov.append(["Security Rule", tag, cnt, f"{cnt * 100 / total:.1f}%"])

    _style_worksheet(ws_cov, {1: 28, 2: 40, 3: 18, 4: 14})

    # Sheet 3: Summary
    ws_sum = wb.create_sheet("Summary")
    ws_sum.append(["Metric", "Value"])
    ws_sum.append(["API Specification", spec_name])
    ws_sum.append(["Feature Scope", feature_label])
    ws_sum.append(["Total Generated Test Cases", len(cases)])
    prio_counts = Counter(c["Priority"] for c in cases)
    for p in ["Critical", "High", "Medium", "Low"]:
        ws_sum.append([f"Priority - {p}", prio_counts.get(p, 0)])
    ws_sum.append(["Unique Endpoints Covered", len(ep_counts)])
    ws_sum.append(["Security Scenarios Count", sum(sec_counts.values())])
    _style_worksheet(ws_sum, {1: 34, 2: 42})

    output_path.parent.mkdir(parents=True, exist_ok=True)
    wb.save(output_path)


def export_json(output_path: Path, spec_name: str, feature_label: str, cases: list[dict[str, Any]]) -> None:
    clean_cases = [{col: tc[col] for col in REQUIRED_COLUMNS} for tc in cases]
    payload = {
        "api_specification": spec_name,
        "feature": feature_label,
        "total_test_cases": len(clean_cases),
        "test_cases": clean_cases,
    }
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")


def export_markdown(
    output_path: Path,
    spec_name: str,
    feature_label: str,
    cases: list[dict[str, Any]],
    validation_result: dict[str, Any],
) -> None:
    ep_counts = Counter(c["Endpoint"] for c in cases)
    prio_counts = Counter(c["Priority"] for c in cases)

    lines = [
        f"# Kết quả Sinh Test Cases Tự động — `{feature_label}` ({spec_name})",
        "",
        f"- **Tổng số Test Cases đã sinh:** `{len(cases)}`",
        f"- **Số Endpoints bao phủ:** `{len(ep_counts)}`",
        f"- **Validation Gate:** `{validation_result['status']}` (`{validation_result['error_count']}` errors, `{validation_result['warning_count']}` warnings)",
        f"- **Phân bổ Priority:** Critical={prio_counts['Critical']}, High={prio_counts['High']}, Medium={prio_counts['Medium']}, Low={prio_counts['Low']}",
        "",
        "## Danh sách Test Cases",
        "",
        "| TC_ID | Endpoint | Scenario | Technique | Expected Status | Priority |",
        "| :--- | :--- | :--- | :--- | :---: | :---: |",
    ]
    for tc in cases:
        scen = tc["Scenario"].replace("|", "\\|")
        lines.append(
            f"| {tc['TC_ID']} | `{tc['Endpoint']}` | {scen} | {tc['Technique']} | {tc['Expected Status']} | {tc['Priority']} |"
        )
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate & validate structured API test cases from an API specification.")
    parser.add_argument("--spec", required=True, help="Path to API Specification (.yaml, .yml, .json, or .md).")
    parser.add_argument("--feature", help="Feature code or name to filter (e.g. FR17). Omit to generate for all features.")
    parser.add_argument("--output-dir", required=True, help="Directory for generated Excel, JSON, Markdown, and validation outputs.")
    parser.add_argument("--min-cases", type=int, default=10, help="Recommended minimum test cases threshold for validation.")
    args = parser.parse_args()

    spec_path = Path(args.spec)
    if not spec_path.exists():
        print(f"ERROR: Spec file not found: {spec_path}", file=sys.stderr)
        return 1

    spec = load_spec(spec_path)
    sec_reqs = set(spec.get("security_requirements", ["SEC-01", "SEC-02", "SEC-03", "SEC-04", "SEC-05", "SEC-06", "SEC-07"]))
    features = spec.get("features", [])

    if args.feature:
        target = args.feature.strip().lower()
        selected = [
            f for f in features
            if str(f.get("code", "")).lower() == target or target in str(f.get("name", "")).lower()
        ]
        if not selected:
            available = [f.get("code") for f in features]
            print(f"ERROR: Feature '{args.feature}' not found in spec. Available: {available}", file=sys.stderr)
            return 1
        feature_label = str(selected[0].get("code", args.feature)).upper()
    else:
        selected = features
        feature_label = "ALL"

    all_cases: list[dict[str, Any]] = []
    for feat in selected:
        all_cases.extend(generate_for_feature(feat, sec_reqs))

    out_dir = Path(args.output_dir)
    xlsx_path = out_dir / f"{feature_label}_generated_by_skill.xlsx"
    json_path = out_dir / f"{feature_label}_generated_by_skill.json"
    md_path = out_dir / f"{feature_label}_generated_by_skill.md"
    val_path = out_dir / f"{feature_label}_validation_report.json"

    export_excel(xlsx_path, feature_label, all_cases, spec.get("api_name", spec_path.name))
    export_json(json_path, spec.get("api_name", spec_path.name), feature_label, all_cases)

    # Step 9: Validate generated Excel file automatically
    validation_result = validate_suite(xlsx_path, min_cases=args.min_cases)
    val_path.write_text(json.dumps(validation_result, ensure_ascii=False, indent=2), encoding="utf-8")
    export_markdown(md_path, spec.get("api_name", spec_path.name), feature_label, all_cases, validation_result)

    print(f"Feature           : {feature_label}")
    print(f"Generated Cases   : {len(all_cases)}")
    print(f"Validation Status : {validation_result['status']} ({validation_result['error_count']} errors, {validation_result['warning_count']} warnings)")
    print(f"Outputs           :\n  - {xlsx_path}\n  - {json_path}\n  - {md_path}\n  - {val_path}")

    return 0 if validation_result["status"] == "PASSED" else 1


if __name__ == "__main__":
    sys.exit(main())
