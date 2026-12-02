# Design Document — AI Agent Skill `api-test-generator`

## 1. Problem Statement

Trong kiểm thử API truyền thống, việc phân tích thủ công tài liệu đặc tả API (API Specification), xác định đầy đủ các phân vùng tương đương (Equivalence Partitions), giá trị biên (Boundary Values), chuyển trạng thái (State Transitions), quy tắc nghiệp vụ (Business Rules) và các kịch bản bảo mật (`SEC-01`..`SEC-07`) tốn nhiều thời gian, dễ bỏ sót trường hợp biên hoặc lỗi phân quyền (RBAC/IDOR), đồng thời định dạng Test Case thiếu đồng nhất giữa các thành viên.

Ngược lại, nếu chỉ dùng LLM sinh Test Cases bằng prompt tự do mà không có quy trình chuẩn, tri thức kỹ thuật ISTQB và lớp kiểm định cấu trúc (Validation Gate), đầu ra dễ gặp các vấn đề:
- Bịa đặt endpoint hoặc trường dữ liệu không có trong đặc tả.
- Bỏ sót kịch bản kiểm thử âm (Negative), thiếu kiểm thử bảo mật hoặc trùng lặp kịch bản.
- Không xuất được ngay sang định dạng Excel/JSON chuẩn hóa để đưa vào Audit và CI/CD Automation (Postman/Newman).

Vì vậy, cần xây dựng một **Agent Skill có thể tái sử dụng (`api-test-generator`)** kết hợp giữa hướng dẫn tri thức kiểm thử cho AI Agent (`SKILL.md` + `references/`) và pipeline xử lý xác định bằng Python (`scripts/`) có khả năng đọc nhiều định dạng API Spec, sinh test có cấu trúc, tự kiểm định và xuất báo cáo đa định dạng.

---

## 2. Objectives

1. **Tự động hóa có kiểm soát:** Chuyển đổi API Specification (YAML, JSON, Markdown) thành bộ API Test Cases chuẩn 11 cột (`TC_ID`, `Feature`, `Endpoint`, `Scenario`, `Technique`, `Preconditions`, `Test Data`, `Steps`, `Expected Status`, `Expected Result`, `Priority`).
2. **Bao phủ đa kỹ thuật ISTQB & OWASP API Security:** Áp dụng nhất quán Equivalence Partitioning, Boundary Value Analysis, Decision Table Testing, State Transition Testing, Negative Testing, Schema Validation, Error Handling Testing, và Security Testing (`SEC-01`..`SEC-07`).
3. **Tính tái sử dụng & độc lập SUT:** Không hardcode cho riêng EShop; hoạt động với mọi REST API tuân theo đặc tả đầu vào.
4. **Đảm bảo chất lượng đầu ra (Built-in Validation Gate):** Tự động kiểm tra tính đầy đủ, tính duy nhất của `TC_ID`, trùng lặp kịch bản và độ phủ kỹ thuật trước khi xuất bàn giao.
5. **Sẵn sàng tích hợp hạ tầng kiểm thử:** Xuất đồng thời Excel 3 sheets (`.xlsx`), JSON (`.json`), và Markdown (`.md`).

---

## 3. System Architecture & Components

### 3.1 Mô tả từng Component

Hệ thống Skill `skills/api-test-generator/` gồm **6 Components chính** chia làm 3 tầng (Knowledge Layer, Generation Engine Layer, Quality & Export Layer):

1. **Component 1 — Skill Orchestrator (`SKILL.md`)**
   - *Vai trò:* Điểm vào cho AI Agent; định nghĩa phạm vi áp dụng, 6 loại Input đầu vào, pipeline 10 bước, lệnh CLI và nguyên tắc Data Integrity.
2. **Component 2 — Knowledge Reference Base (`references/*.md`)**
   - *Thành phần con:* `testing-techniques.md`, `security-checklist.md`, `test-case-template.md`.
   - *Vai trò:* Cung cấp bảng luật EP/BVA/Decision Table/State Transition, ma trận bảo mật `SEC-01`..`SEC-07` (kèm payload SQLi/XSS/Mass Assignment), và chuẩn schema 11 cột.
3. **Component 3 — Specification Ingestion & Normalization Engine (`load_spec`, `extract_endpoint_context` trong `generate_test_cases.py`)**
   - *Vai trò:* Đọc file `.yaml`/`.yml`/`.json` hoặc parse file Markdown (`.md`), chuẩn hóa về mô hình nội bộ thống nhất gồm: Features, Endpoints, Auth/Roles, Parameters (`path`, `query`, `header`, `body`), Business Rules và State Machine.
4. **Component 4 — Multi-Technique Test Synthesis Engine (`generate_*_cases` trong `generate_test_cases.py`)**
   - *Vai trò:* Chạy 6 bộ sinh chuyên biệt (Positive & Schema, EP & BVA, Business Rules/Decision Table, State Transition, Negative & Error Handling, Security `SEC-01`..`SEC-07`), sau đó khử trùng lặp (Deduplication) và cấp mã `TC_ID` tuần tự.
5. **Component 5 — Quality & Validation Gate (`validate_test_cases.py`)**
   - *Vai trò:* Đọc file `.xlsx`/`.json` đã sinh và kiểm tra toàn bộ 8 luật chất lượng (đủ 11 cột, regex/duy nhất `TC_ID`, endpoint hợp lệ, HTTP status `100..599`, priority enum, technique chuẩn, không trùng scenario, ngưỡng phủ `2xx`/`4xx`/`Schema`/`Security`).
6. **Component 6 — Multi-Format Exporter (`export_excel`, `export_json`, `export_markdown`)**
   - *Vai trò:* Đóng gói bộ test cases thành Excel 3 sheets (`<FEATURE>_Test_Cases`, `Coverage_Matrix`, `Summary`), dữ liệu JSON cho automation/CI, báo cáo tóm tắt Markdown và báo cáo kiểm định JSON.

### 3.2 Relationships giữa các Components

- **Orchestrator (`SKILL.md`) → Knowledge Base (`references/`):** Đọc luật phân loại kỹ thuật, security checklist và template schema để định hướng thiết kế hoặc mở rộng rule.
- **Orchestrator (`SKILL.md`) → Ingestion Engine (`generate_test_cases.py`):** Truyền tham số `--spec`, `--feature`, `--output-dir`, `--min-cases`.
- **Ingestion Engine → Synthesis Engine:** Cung cấp cấu trúc chuẩn hóa (`endpoint_context`, `business_rules`, `state_machine`, `security_requirements`) cho các hàm sinh Test Cases theo từng kỹ thuật.
- **Synthesis Engine → Exporter → Validation Gate (`validate_test_cases.py`):** Xuất file `.xlsx`/`.json`, ngay sau đó gọi trực tiếp hàm `validate_suite()` để xác nhận đạt chuẩn (bước 9) trước khi tạo báo cáo `.md` và trả exit code.
- **Validation Gate → User / CI Pipeline:** Trả `status = PASSED` (exit `0`) hoặc `FAILED` (exit `1`) kèm danh sách lỗi/cảnh báo chi tiết tại `<FEATURE>_validation_report.json`.

---

## 4. Architecture Diagram (Mermaid Draft & Hướng dẫn Sinh viên Tự vẽ)

> **Quy định học thuật:** Theo yêu cầu HW06, **Architecture Diagram cuối cùng phải do chính sinh viên tự thiết kế và vẽ** (không dùng hình do AI render sẵn làm sản phẩm nộp cuối cùng). Đoạn Mermaid dưới đây chỉ đóng vai trò **bản nháp tham khảo (Draft Blueprint)** thể hiện luồng dữ liệu và quan hệ giữa các component để bạn tự vẽ lại thành sơ đồ hoàn chỉnh.

### 4.1 Mermaid Source (Bản nháp tham khảo)

```mermaid
flowchart TD
    subgraph Inputs["Input Artifacts"]
        I1["API Spec (YAML / JSON / MD)"]
        I2["Selected Feature & Business Rules"]
        I3["Security Reqs (SEC-01..SEC-07)"]
    end

    subgraph Knowledge["Knowledge & Governance Layer"]
        S["SKILL.md (Orchestrator)"]
        R1["references/testing-techniques.md"]
        R2["references/security-checklist.md"]
        R3["references/test-case-template.md"]
        S --- R1
        S --- R2
        S --- R3
    end

    subgraph Engine["scripts/generate_test_cases.py"]
        P1["Step 1-3: Spec Ingestion & Param Extractor"]
        P2["Step 4-5: EP & BVA Analyzer"]
        P3["Step 6-7: State Transition & Security Analyzer"]
        P4["Step 8: Test Case Synthesizer & Deduplicator"]
        P1 --> P2 --> P4
        P1 --> P3 --> P4
    end

    subgraph Gate["Quality & Export Layer"]
        V["Step 9: scripts/validate_test_cases.py"]
        E["Step 10: Exporters (.xlsx / .json / .md)"]
        P4 --> E --> V
    end

    subgraph Outputs["Deliverables"]
        O1["Excel Workbook (3 Sheets)"]
        O2["JSON Suite + Validation Report"]
        O3["Markdown Summary"]
    end

    I1 & I2 & I3 --> P1
    Knowledge -. "Rules & Schema" .-> Engine
    Knowledge -. "Validation Rules" .-> V
    E --> O1 & O2 & O3
    V --> O2
```

### 4.2 Hướng dẫn Sinh viên Tự vẽ Architecture Diagram Hoàn chỉnh

Bạn có thể sử dụng **Draw.io (diagrams.net)**, **Excalidraw**, hoặc **Lucidchart** để tự thiết kế sơ đồ nộp bài theo các bước sau:

1. **Thiết lập 4 phân vùng ngang hoặc dọc (Swimlanes/Containers):**
   - Khung 1 (Trái): **Inputs** (API Spec `.yaml`/`.json`/`.md`, Feature Filter, Business Rules, Security Requirements `SEC-01..SEC-07`).
   - Khung 2 (Trên cùng hoặc Cột phụ): **Skill Knowledge Layer** gồm `SKILL.md` và 3 file trong `references/` (dùng mũi tên nét đứt `-->` biểu diễn tham chiếu quy tắc).
   - Khung 3 (Trung tâm): **Core Processing Pipeline (`generate_test_cases.py`)** vẽ rõ các khối xử lý tuần tự từ Bước 1 đến Bước 8 (Spec Loader → Endpoint/Param Extractor → nhánh song song `EP/BVA`, `Decision Table`, `State Transition`, `Security` → Synthesizer & Deduplicator).
   - Khung 4 (Phải): **Validation Gate & Export (`validate_test_cases.py`)** vẽ nút rẽ nhánh hình thoi `PASSED / FAILED`: nếu `PASSED` → xuất bộ deliverable `.xlsx` (3 sheets), `.json`, `.md`; nếu `FAILED` → trả danh sách lỗi chi tiết về console & validation report.
2. **Quy ước trực quan nên áp dụng:**
   - Hình chữ nhật bo góc cho Processing Module; hình trụ/tài liệu cho Input/Output files; hình thoi cho cổng kiểm định `Validation Gate`.
   - Ghi chú tên file thực tế (`SKILL.md`, `generate_test_cases.py`, `validate_test_cases.py`) ở từng khối.
   - Đánh số thứ tự `1..10` lên các mũi tên chính để khớp với mục Processing Workflow.
   - Thêm khung nhỏ ghi **Student ID / Author & Date** ở góc dưới sơ đồ trước khi export `.png`/`.svg`.

---

## 5. Processing Workflow (10 Bước)

1. **Read API Specification:** Đọc tệp `.yaml`/`.json`/`.md`, chuẩn hóa schema về danh sách Features.
2. **Identify Endpoints:** Xác định HTTP Method, Path, Authentication mode, Roles cho phép, IDOR sensitivity và Response Schema.
3. **Extract Request Parameters:** Tách `path`, `query`, `header`, `body` fields kèm kiểu dữ liệu, `required`, `min`/`max`, `minLength`/`maxLength`, `enum`, `format`.
4. **Determine Equivalence Partitions:** Sinh giá trị hợp lệ (baseline & từng nhánh enum) và các phân vùng không hợp lệ (sai kiểu, rỗng, ngoài enum, sai format ngày).
5. **Determine Boundary Values:** Sinh các giá trị biên `min-1`, `min`, `min+1`, `max-1`, `max`, `max+1` cho mọi ràng buộc số và độ dài chuỗi.
6. **Analyze State Transitions:** Sinh các chuyển trạng thái hợp lệ, chuyển trạng thái bất hợp lệ (reverse/skip/terminal) và thao tác lặp lại (như double `DELETE`).
7. **Identify Security Risks:** Ánh xạ `SEC-01`..`SEC-07` cho từng endpoint (thiếu token/token giả `401`, leo thang quyền admin `403`, IDOR `403`/`404`, SQLi/XSS, Mass Assignment, giá trị âm nghiệp vụ, method không hợp lệ).
8. **Generate Test Cases:** Tổng hợp các case với đầy đủ 11 cột, khử trùng lặp theo `(Endpoint, Scenario)` và cấp `TC_ID` chuẩn `<FEATURE>-TC-XXX`.
9. **Validate Test Case Structure:** Gọi `validate_test_cases.py` kiểm tra schema, trùng lặp, HTTP status, độ phủ `2xx`/`4xx`/`Schema`/`Security`.
10. **Export Results:** Xuất file Excel 3 sheets (`*_Test_Cases`, `Coverage_Matrix`, `Summary`), file JSON, file báo cáo Markdown và file Validation Report JSON.

---

## 6. Input / Output Specification

### Input
- **Structured YAML/JSON Spec (Khuyến nghị):** Khai báo `api_name`, `base_url`, `security_requirements`, `features[].code`, `endpoints[]` (`method`, `path`, `auth`, `roles`, `idor_sensitive`, `conflict_field`, `parameters`, `body_schema`, `response_schema`), `business_rules[]`, `state_machine`.
- **Markdown Spec (Hỗ trợ fallback):** Tự động nhận diện tiêu đề section, cặp `` `METHOD /path` ``, JSON body mẫu và ghi chú `Authorization: Bearer` / `Admin` (đã kiểm chứng trên `api_specification.md`).

### Output
1. `<FEATURE>_generated_by_skill.xlsx`: Workbook 3 sheets (chi tiết Test Cases 11 cột, Coverage Matrix, Summary).
2. `<FEATURE>_generated_by_skill.json`: Dữ liệu có cấu trúc phục vụ import/automation.
3. `<FEATURE>_generated_by_skill.md`: Bảng tóm tắt và danh sách Test Cases dạng Markdown.
4. `<FEATURE>_validation_report.json`: Kết quả kiểm định chi tiết (`status`, `errors`, `warnings`, phân bố `techniques`/`priorities`).

---

## 7. Error Handling

| Tình huống lỗi | Cách xử lý của Skill | Exit Code |
| :--- | :--- | :---: |
| File `--spec` không tồn tại hoặc phần mở rộng không hợp lệ | In thông báo lỗi rõ ràng ra `stderr` và dừng ngay | `1` |
| YAML/JSON cú pháp hỏng | Ném exception parser với vị trí lỗi cụ thể | `1` |
| `--feature` truyền vào không khớp feature nào trong spec | Thông báo feature không tồn tại kèm danh sách feature hiện có trong spec | `1` |
| Kết quả sinh vi phạm Validation Gate (thiếu cột, trùng `TC_ID`, thiếu `2xx`/`4xx`/`Schema`) | Vẫn ghi report để người dùng rà soát lỗi, đánh dấu `status: FAILED` | `1` |
| Input file không có trường `business_rules` hoặc `state_machine` | Graceful degradation: vẫn sinh đầy đủ các kỹ thuật còn lại (EP/BVA/Negative/Schema/Security/Conflict/Double-Delete) mà không crash | `0` |

---

## 8. Limitations

1. **Phụ thuộc độ chi tiết của Spec đầu vào:** Nếu sử dụng Markdown spec sơ sài không ghi `min`/`max`, `enum`, hay `business_rules`, script chỉ suy luận được các thông tin cơ bản (kiểu dữ liệu từ JSON mẫu, auth/admin, SQLi/XSS/Mass Assignment/Missing fields) thay vì BVA/Decision Table đầy đủ.
2. **Chưa tự đọc ngược mã nguồn Backend (AST):** Script tập trung hoàn toàn vào *Specification-based (Black-box) testing*; các hành vi sai lệch trong implementation cần kết hợp thêm bước AI/QA review với source code.
3. **Chưa tự động chạy HTTP request trực tiếp:** `api-test-generator` dừng ở bước thiết kế và kiểm định Test Cases; việc thực thi trực tiếp lên SUT được chuyển giao cho Postman/Newman pipeline.

---

## 9. Future Improvements

1. **Hỗ trợ trực tiếp OpenAPI 3.0 / Swagger (`openapi.yaml`) & Postman Collection Export:** Sinh thẳng file `.postman_collection.json` từ `*_generated_by_skill.json`.
2. **Pairwise / Combinatorial Parameter Testing:** Tích hợp thuật toán All-Pairs khi một endpoint có nhiều tham số lọc/query tổ hợp nhau.
3. **LLM Hybrid Spec Enricher:** Cho phép AI Agent tự đọc mã nguồn backend/controller để bổ sung các `business_rules` và `min`/`max` còn thiếu vào file YAML trước khi chạy generator.
4. **Diff-aware Incremental Generation:** Chỉ tái sinh Test Cases cho các endpoint thay đổi giữa 2 phiên bản API Spec.
