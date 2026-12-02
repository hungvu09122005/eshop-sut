---
name: api-test-generator
description: End-to-end automated API Test Case generation and validation skill. Reads structured API specifications (YAML/JSON) or Markdown API docs, analyzes endpoints, parameters, business rules, state transitions, and security risks (SEC-01..SEC-07), generates ISTQB-aligned API Test Cases (EP, BVA, Decision Table, State Transition, Negative, Schema Validation, Error Handling, Security), validates structural completeness, and exports formatted Excel (.xlsx), JSON, and Markdown deliverables.
---

# Skill: API Test Case Generator (`api-test-generator`)

## 1. Purpose & Capabilities

`api-test-generator` là một **Agent Skill có thể tái sử dụng**, giúp chuyển đổi một **API Specification** bất kỳ thành bộ **API Test Cases có cấu trúc, chuẩn ISTQB & OWASP API Security**, kèm script sinh tự động (`generate_test_cases.py`) và kiểm định chất lượng (`validate_test_cases.py`).

Skill này được thiết kế độc lập với ứng dụng cụ thể: chỉ cần cung cấp API Specification (YAML, JSON hoặc Markdown) của một hệ thống RESTful API, AI Agent hoặc kỹ sư QA có thể vận hành toàn bộ quy trình 10 bước để sinh ra bộ test cases sẵn sàng đưa vào Audit hoặc Automation (Postman/Newman).

---

## 2. Supported Inputs

Skill hỗ trợ đầy đủ 6 nhóm thông tin đầu vào:

| Input | Mô tả | Bắt buộc | Nguồn cung cấp |
| :--- | :--- | :---: | :--- |
| **API Specification** | Tài liệu đặc tả REST API (`.yaml`, `.yml`, `.json`, hoặc `.md`) | Có | File đặc tả OpenAPI/YAML/JSON hoặc `api_specification.md` |
| **Selected Feature** | Mã và tên Feature cần sinh test cases (vd: `FR06`, `FR17`) | Có | CLI `--feature` hoặc trường `feature` trong spec |
| **Endpoint Information** | HTTP Method, Path, Auth requirement, Allowed Roles, Response Schema | Có | Khai báo trong API Spec |
| **Parameters** | Path, Query, Header, Request Body fields (type, min/max, enum, pattern, required) | Có | Khai báo trong Endpoint schema |
| **Business Rules** | Quy tắc nghiệp vụ, điều kiện biên, tính toán, ràng buộc trạng thái (`BR-*`) | Khuyến nghị | Mục `business_rules` hoặc mô tả nghiệp vụ |
| **Security Requirements** | Yêu cầu bảo mật (`SEC-01`..`SEC-07`, AuthN/AuthZ/IDOR/Injection/Mass Assignment) | Khuyến nghị | Mục `security_requirements` + [security-checklist.md](references/security-checklist.md) |

---

## 3. When to Use & When Not to Use

### When to Use
- Cần thiết kế nhanh bộ API Test Cases toàn diện theo các kỹ thuật ISTQB cho một hoặc nhiều Feature REST API.
- Cần chuẩn hóa Test Cases sang định dạng Excel (`.xlsx`), JSON (`.json`), và Markdown (`.md`) phục vụ Audit hoặc chuyển đổi sang Postman Collection.
- Cần tự động bao phủ đầy đủ Negative Testing, Boundary Values, State Transitions, Schema Validation và Security Checks (`SEC-01`..`SEC-07`).

### When Not to Use
- Kiểm thử giao diện người dùng (GUI/UX) hoặc kiểm thử đơn vị mức hàm nội bộ (Unit Testing).
- Kiểm thử hiệu năng/tải đồng thời (Load/Stress/Spike Testing — sử dụng skill `jmeter-performance-engineering`).

---

## 4. Reference Knowledge Base

Trước khi thực thi hoặc mở rộng sinh test bằng AI, Agent PHẢI đọc các tài liệu tham chiếu đi kèm:
1. [references/testing-techniques.md](references/testing-techniques.md) — Quy tắc áp dụng Equivalence Partitioning, Boundary Value Analysis, Decision Table, State Transition, Negative, Schema Validation, Error Handling.
2. [references/security-checklist.md](references/security-checklist.md) — Ma trận kiểm thử bảo mật `SEC-01` đến `SEC-07` và payload mẫu.
3. [references/test-case-template.md](references/test-case-template.md) — Chuẩn schema 11 cột, quy ước đặt `TC_ID`, Priority, và quy tắc kiểm định chất lượng.

---

## 5. Processing Workflow (10 Bước Chuẩn Hóa)

Skill vận hành theo pipeline tuần tự 10 bước sau:

```text
[1. Read API Spec] ──► [2. Identify Endpoints] ──► [3. Extract Parameters]
                                                            │
   ┌────────────────────────────────────────────────────────┘
   ▼
[4. Equivalence Partitions] ──► [5. Boundary Values] ──► [6. State Transitions]
                                                                  │
   ┌──────────────────────────────────────────────────────────────┘
   ▼
[7. Identify Security Risks] ──► [8. Generate Test Cases]
                                          │
                                          ▼
                         [9. Validate Test Case Structure] ──► [10. Export (.xlsx/.json/.md)]
```

### Chi tiết từng bước
1. **Read API Specification:** Đọc file YAML/JSON (hoặc parse tự động cấu trúc Endpoint từ Markdown Spec nếu đầu vào là `.md`), chuẩn hóa về Internal Spec Model và lọc theo `Selected Feature`.
2. **Identify Endpoints:** Trích xuất danh sách endpoints (`METHOD /path`), yêu cầu Authentication (`none` / `bearer_jwt`), Authorization (`public` / `user` / `admin`), và response schema mong đợi.
3. **Extract Request Parameters:** Phân tách tất cả tham số theo vị trí (`path`, `query`, `header`, `body`), kiểu dữ liệu (`integer`, `number`, `string`, `boolean`, `enum`, `date`, `array`), `required`, `minimum`/`maximum`, `minLength`/`maxLength`, `pattern`.
4. **Determine Equivalence Partitions (EP):** Phân chia mỗi tham số thành phân vùng hợp lệ (Valid Partition) và các phân vùng không hợp lệ (Invalid Partitions: sai kiểu, rỗng, ngoài miền, format sai).
5. **Determine Boundary Values (BVA):** Với mỗi ràng buộc biên số học hoặc độ dài chuỗi/mảng, sinh giá trị tại `min - 1`, `min`, `min + 1`, `max - 1`, `max`, `max + 1`.
6. **Analyze State Transitions:** Nếu Endpoint hoặc Feature khai báo máy trạng thái (`states` + `transitions`, vd: `pending -> confirmed -> shipping -> delivered` hoặc `active <-> canceled`), sinh test cho các chuyển trạng thái hợp lệ, chuyển trạng thái bất hợp lệ (reverse/skip/terminal state), và thao tác lặp lại (idempotency/double transition).
7. **Identify Security Risks:** Đối chiếu từng Endpoint với `SEC-01`..`SEC-07` (AuthN 401, RBAC 403, IDOR/BOLA, SQLi/XSS Injection, Mass Assignment, Business Logic Tampering, Method/Header abuse).
8. **Generate Test Cases:** Tổng hợp kết quả bước 4–7 thành danh sách Test Cases có cấu trúc:
   - Positive / Happy Path & Schema Validation (`200`/`201`/`204`)
   - Equivalence Partitioning & Boundary Value Analysis
   - Business Rule / Decision Table Cases
   - State Transition Cases
   - Negative & Error Handling Cases (`400`/`404`/`409`)
   - Security Test Scenarios (`401`/`403`/`400`)
9. **Validate Test Case Structure:** Chạy [scripts/validate_test_cases.py](scripts/validate_test_cases.py) để kiểm tra:
   - Đủ 11 trường bắt buộc trên mọi Test Case.
   - `TC_ID` duy nhất theo pattern `<FEATURE>-TC-XXX`.
   - `Expected Status` là mã HTTP hợp lệ (`200..599`).
   - Không có kịch bản trùng lặp (`Scenario` + `Endpoint` + `Test Data`).
   - Đạt ngưỡng bao phủ Security, Schema Validation và Negative Testing.
10. **Export Results:** Xuất đồng thời:
    - **Excel Workbook (`.xlsx`)** với 3 sheets: `<FEATURE>_Test_Cases`, `Coverage_Matrix`, `Summary`.
    - **JSON Dataset (`.json`)** để tích hợp CI/CD hoặc sinh Postman Collection.
    - **Markdown Report (`.md`)** để rà soát nhanh và lưu trữ tài liệu.

---

## 6. Executable CLI Usage

### Bước A — Sinh Test Cases tự động từ API Spec

```bash
python3 skills/api-test-generator/scripts/generate_test_cases.py \
  --spec <path/to/api_spec.yaml|json|md> \
  --feature FR17 \
  --output-dir <output_directory>
```

Các tùy chọn hỗ trợ:
- `--spec`: Đường dẫn file đặc tả API (`.yaml`, `.yml`, `.json`, hoặc `.md`).
- `--feature`: Mã Feature cần lọc (vd: `FR06`, `FR11`, `FR17`). Nếu bỏ trống, sinh cho toàn bộ Features trong spec.
- `--output-dir`: Thư mục chứa kết quả xuất (`.xlsx`, `.json`, `.md`).
- `--min-cases`: Ngưỡng số test cases mục tiêu để cảnh báo nếu spec thiếu chi tiết (mặc định `10`).

### Bước B — Kiểm định (Validate) Bộ Test Cases đã sinh

```bash
python3 skills/api-test-generator/scripts/validate_test_cases.py \
  --input <output_directory>/<FEATURE>_generated_by_skill.xlsx \
  --report <output_directory>/<FEATURE>_validation_report.json
```

Validator trả về exit code `0` khi bộ test đạt chuẩn (`PASSED`) và exit code `1` kèm danh sách lỗi chi tiết khi phát hiện vi phạm cấu trúc hoặc thiếu độ phủ.

---

## 7. Data Integrity & Guardrails

1. **Không bịa đặt Endpoint hoặc Response Schema:** Mọi Endpoint, Field, Status Code phải bắt nguồn trực tiếp từ API Specification đầu vào.
2. **Không tự gán kết quả thực thi thực tế:** Skill chỉ sinh `Expected Status` và `Expected Result` theo thiết kế; tuyệt đối không điền `Actual Result = PASS/FAIL` khi chưa chạy API thực tế.
3. **Bắt buộc chạy bước Validate:** Mọi bộ Test Cases sinh ra đều phải đi qua `validate_test_cases.py` trước khi bàn giao.
