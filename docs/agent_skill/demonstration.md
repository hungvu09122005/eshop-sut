# Demonstration Workflow — Agent Skill `api-test-generator`

## 1. Selected API & Input Specification

Để minh họa đầy đủ 10 bước xử lý (từ Equivalence Partitioning, Boundary Value Analysis, Decision Table, State Transition cho tới Security Testing `SEC-01`..`SEC-07`), tài liệu này chọn **FR17 – Coupon Management (CRUD)** với 3 endpoints đại diện cho cả thao tác đọc, tạo mới và xóa:
- `GET /api/coupons` (Admin)
- `POST /api/admin/coupons` (Admin)
- `DELETE /api/admin/coupons/:id` (Admin)

### Input Specification
File đặc tả đầu vào được lưu tại: [fr17_coupon_api_spec.yaml](file:///home/hung/26-27/Kiem_thu/eshop-sut/docs/agent_skill/demo/fr17_coupon_api_spec.yaml), bao gồm đủ 6 nhóm thông tin:
1. **API Specification:** Tên API, Base URL (`http://localhost:3000`), định dạng YAML chuẩn.
2. **Selected Feature:** `FR17 – Coupon Management (CRUD)`.
3. **Endpoint Information:** Method, Path, Auth (`bearer_jwt`), Role (`admin`), `conflict_field: code`, `response_schema.required_fields`.
4. **Parameters:** `code` (`minLength: 3, maxLength: 32`), `type` (`enum: [percent, fixed]`), `discount_value` (`min: 1, max: 100`), `min_order_amount` (`min: 0`), `expired_at` (`format: date`), `max_uses_per_user` (`min: 1, max: 100`), và path param `id` (`integer, min: 1`).
5. **Business Rules (`BR-17-01`..`BR-17-03`):** Giới hạn phần trăm `<= 100%`, chặn ngày hết hạn quá khứ, hỗ trợ loại `fixed`.
6. **State Machine & Security Requirements:** Vòng đời `non_existent -> active -> deleted` (và chặn chuyển ngược `deleted -> active`), cùng các quy tắc `SEC-01`, `SEC-02`, `SEC-04`, `SEC-05`, `SEC-06`, `SEC-07`.

---

## 2. Hướng dẫn Thực thi Skill

### Bước 1: Sinh Test Cases từ API Specification
```bash
python3 skills/api-test-generator/scripts/generate_test_cases.py \
  --spec docs/agent_skill/demo/fr17_coupon_api_spec.yaml \
  --feature FR17 \
  --output-dir docs/agent_skill/demo/output \
  --min-cases 35
```

### Bước 2: Chạy Kiểm định Độc lập (Validation Gate)
```bash
python3 skills/api-test-generator/scripts/validate_test_cases.py \
  --input docs/agent_skill/demo/output/FR17_generated_by_skill.xlsx \
  --report docs/agent_skill/demo/output/FR17_validation_report.json \
  --min-cases 35
```

*(Skill cũng hỗ trợ chạy trực tiếp trên Markdown Spec thô, ví dụ: `--spec api_specification.md --feature SEC05`.)*

---

## 3. Generated Test Cases (Kết quả Sinh thực tế)

Quá trình thực thi lệnh trên đã sinh thành công **60 Distinct Test Cases** cho **3 Endpoints** của `FR17` tại:
- Excel 3 sheets (`FR17_Test_Cases`, `Coverage_Matrix`, `Summary`): [FR17_generated_by_skill.xlsx](file:///home/hung/26-27/Kiem_thu/eshop-sut/docs/agent_skill/demo/output/FR17_generated_by_skill.xlsx)
- Dữ liệu JSON chuẩn hóa: [FR17_generated_by_skill.json](file:///home/hung/26-27/Kiem_thu/eshop-sut/docs/agent_skill/demo/output/FR17_generated_by_skill.json)
- Bảng tóm tắt Markdown: [FR17_generated_by_skill.md](file:///home/hung/26-27/Kiem_thu/eshop-sut/docs/agent_skill/demo/output/FR17_generated_by_skill.md)

### Thống kê phân bổ theo Kỹ thuật & Endpoint (đọc từ output thực tế)

| Chiều thống kê | Chi tiết | Số lượng |
| :--- | :--- | ---: |
| **Tổng Test Cases** | `FR17-TC-001` .. `FR17-TC-060` | **60** |
| **Theo Endpoint** | `GET /api/coupons`: `5` · `POST /api/admin/coupons`: `44` · `DELETE /api/admin/coupons/:id`: `11` | **60** |
| **Theo Priority** | `Critical`: `14` · `High`: `36` · `Medium`: `7` · `Low`: `3` | **60** |
| **Theo HTTP Status kỳ vọng** | `200`: `4` · `201`: `15` · `400`: `29` · `401`: `6` · `403`: `3` · `404`: `9` · `405`: `3` · `409`: `1` | *(bao gồm status kép `400/404`, `404/405`)* |
| **Theo Kỹ thuật (ISTQB & Security)** | `Negative Testing`: `25`, `Boundary Value Analysis`: `18`, `Security Testing`: `16`, `Error Handling Testing`: `11`, `Equivalence Partitioning`: `10`, `Schema Validation`: `4`, `Decision Table Testing`: `4`, `Positive Testing`: `3`, `State Transition Testing`: `3` | — |

---

## 4. Validation Results

Kết quả từ [FR17_validation_report.json](file:///home/hung/26-27/Kiem_thu/eshop-sut/docs/agent_skill/demo/output/FR17_validation_report.json):
- **Validation Status:** `PASSED` (exit code `0`)
- **Total Test Cases Validated:** `60`
- **Errors:** `0`
- **Warnings:** `0`
- **Các tiêu chí đã vượt qua:** Đủ 11 cột bắt buộc, không có ô rỗng, 60/60 `TC_ID` đúng chuẩn `FR17-TC-XXX` và duy nhất, toàn bộ Endpoint & HTTP Status hợp lệ, không trùng lặp `(Endpoint, Scenario)`, bao phủ đủ `Positive (2xx)`, `Negative (4xx)`, `Schema Validation` và `Security Testing`.

---

## 5. Kịch bản Quay Demonstration Video (Dành cho Sinh viên tự quay & Upload)

Thời lượng gợi ý: **3–5 phút** (quay toàn màn hình kèm audio/subtitle ngắn gọn):

1. **Cảnh 1 — Giới thiệu Cấu trúc Skill (0:00 – 0:45):**
   - Mở cây thư mục [skills/api-test-generator/](file:///home/hung/26-27/Kiem_thu/eshop-sut/skills/api-test-generator/SKILL.md) trên IDE/terminal.
   - Cho xem nhanh [SKILL.md](file:///home/hung/26-27/Kiem_thu/eshop-sut/skills/api-test-generator/SKILL.md) (10-step workflow) và 3 file tham chiếu trong `references/`.
2. **Cảnh 2 — Trình bày Input API Specification (0:45 – 1:20):**
   - Mở [fr17_coupon_api_spec.yaml](file:///home/hung/26-27/Kiem_thu/eshop-sut/docs/agent_skill/demo/fr17_coupon_api_spec.yaml), chỉ rõ 3 endpoints của FR17, constraints `min`/`max`/`enum`/`date`, `business_rules`, `state_machine` và `security_requirements`.
3. **Cảnh 3 — Thực thi Skill qua Terminal (1:20 – 2:20):**
   - Xóa tạm thư mục `docs/agent_skill/demo/output` (hoặc chạy sang thư mục mới) và gõ trực tiếp 2 lệnh ở Mục 2 (`generate_test_cases.py` và `validate_test_cases.py`).
   - Phóng to dòng output terminal hiển thị: `Generated Cases: 60` và `Validation Status: PASSED (0 errors, 0 warnings)`.
4. **Cảnh 4 — Kiểm tra Output Excel & Validation Report (2:20 – 3:30):**
   - Mở file [FR17_generated_by_skill.xlsx](file:///home/hung/26-27/Kiem_thu/eshop-sut/docs/agent_skill/demo/output/FR17_generated_by_skill.xlsx) bằng LibreOffice Calc / Excel, lướt qua cả 3 sheets (`FR17_Test_Cases`, `Coverage_Matrix`, `Summary`).
   - Mở [FR17_validation_report.json](file:///home/hung/26-27/Kiem_thu/eshop-sut/docs/agent_skill/demo/output/FR17_validation_report.json) xác nhận `status: "PASSED"`.
5. **Cảnh 5 — Tổng kết Architecture Diagram (3:30 – 4:00):**
   - Hiển thị sơ đồ **Architecture Diagram do bạn tự vẽ** (dựa trên hướng dẫn trong [design.md](file:///home/hung/26-27/Kiem_thu/eshop-sut/docs/agent_skill/design.md#L66-L130)) và kết thúc video.
