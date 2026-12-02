# Hướng dẫn Kỹ thuật Thiết kế Test API (ISTQB Techniques Reference)

Tài liệu này quy định cách `api-test-generator` ánh xạ các tham số, quy tắc nghiệp vụ và trạng thái trong API Specification sang Test Cases theo chuẩn ISTQB.

---

## 1. Equivalence Partitioning (EP)

Mỗi tham số đầu vào (`path`, `query`, `header`, `body`) được chia thành tối thiểu 1 **Valid Partition** và các **Invalid Partitions** tùy thuộc kiểu dữ liệu:

| Kiểu dữ liệu | Valid Partition(s) | Invalid Partitions |
| :--- | :--- | :--- |
| `integer` / `number` | Giá trị nguyên/thực trong `[min, max]` | Số âm (`< min`), vượt ngưỡng (`> max`), chuỗi ký tự (`"abc"`), số thực cho trường `integer` (`1.5`), `null`, rỗng |
| `string` | Chuỗi độ dài `[minLength, maxLength]` khớp `pattern` | Chuỗi rỗng `""`, toàn khoảng trắng `"   "`, vượt `maxLength`, sai định dạng (nếu có `pattern`/`format`), kiểu số `12345` |
| `email` | Định dạng `user@domain.com` hợp lệ | Thiếu `@`, thiếu domain (`user@`), khoảng trắng, chuỗi rỗng |
| `enum` | Từng giá trị liệt kê trong `enum` | Giá trị không nằm trong `enum` (vd: `"UNKNOWN_STATUS"`), phân biệt hoa/thường nếu strict |
| `boolean` | `true`, `false` | Chuỗi `"yes"`, số `2`, `null` |
| `date` / `datetime` | Ngày hợp lệ `YYYY-MM-DD` / ISO-8601 trong phạm vi hiệu lực | Ngày quá khứ (khi yêu cầu tương lai), tháng/ngày không tồn tại (`2025-02-30`), sai format (`31/01/2025`) |
| `id` (Path/FK) | ID số nguyên dương tồn tại trong DB (`>= 1`) | `0`, số âm (`-1`), chuỗi không phải số (`"abc"`), ID không tồn tại (`999999`) |
| `array` | Mảng `[minItems, maxItems]` với phần tử đúng schema | Mảng rỗng `[]` (nếu `minItems >= 1`), sai kiểu thành object `{}` hoặc `null` |

---

## 2. Boundary Value Analysis (BVA)

Áp dụng **BVA 3 giá trị** cho mọi ràng buộc số học và độ dài:
- **Biên dưới (`min`):**
  - `min - 1`: Invalid Boundary (kỳ vọng `400 Bad Request` / `422 Unprocessable Entity`)
  - `min`: Valid Lower Boundary (kỳ vọng `200`/`201`)
  - `min + 1`: Valid Inside Boundary (khi `min + 1 <= max`)
- **Biên trên (`max`):**
  - `max - 1`: Valid Inside Boundary
  - `max`: Valid Upper Boundary (kỳ vọng `200`/`201`)
  - `max + 1`: Invalid Upper Boundary (kỳ vọng `400 Bad Request` / `422`)

Ví dụ với `discount_value` (`type: "percent"`, `min = 1`, `max = 100`):
- Kiểm thử `0` (Invalid), `1` (Valid), `100` (Valid), `101` (Invalid).

---

## 3. Decision Table Testing

Áp dụng cho Endpoint có từ **2 điều kiện kết hợp** trong `business_rules` (ví dụ: áp dụng coupon phụ thuộc `is_expired`, `total_amount >= min_order_amount`, `usage_count < max_uses_per_user`, `type: percent | fixed`):
- Lập tổ hợp điều kiện (True/False) quyết định hành vi hệ thống:
  - Tất cả điều kiện thỏa mãn → `200 OK` / `201 Created` với kết quả tính toán chính xác.
  - Vi phạm từng điều kiện đơn lẻ trong khi các điều kiện khác hợp lệ → `400 Bad Request` hoặc `409 Conflict` kèm thông báo lỗi tương ứng.
  - Xung đột logic nghiệp vụ (vd: `discount_type = fixed` và `discount_amount > total_amount`) → kiểm tra chặn âm tiền (`final_amount >= 0`).

---

## 4. State Transition Testing

Áp dụng khi Resource có trường trạng thái (`status`) hoặc hành động thay đổi vòng đời:
1. **Valid Transitions:** Mỗi cung hợp lệ `State_A --(Action/Endpoint)--> State_B` được sinh ít nhất 1 test case xác nhận chuyển trạng thái thành công (`200`) và phản ánh đúng trạng thái mới.
2. **Invalid / Illegal Transitions:**
   - Chuyển từ **Terminal State** (vd: `delivered`, `canceled`) sang trạng thái khác → kỳ vọng `400`/`409`.
   - Nhảy cóc bước bị cấm (nếu spec quy định thứ tự) → kỳ vọng `400`.
3. **Repeat / Idempotency Action:** Thực hiện lại cùng hành động thay đổi trạng thái 2 lần liên tiếp (vd: hủy đơn đã hủy, xóa resource đã xóa → kỳ vọng `400`/`404`/`409`).

---

## 5. Negative Testing & Error Handling

- **Missing Required Parameters:** Loại bỏ từng tham số `required: true` ra khỏi Request Body/Query → kỳ vọng `400 Bad Request` và thông báo thiếu trường cụ thể.
- **Malformed Payload / Wrong Content-Type:** Payload không phải JSON hợp lệ hoặc `Content-Type: text/plain` → kỳ vọng `400`/`415`.
- **Resource Not Found:** Truy cập/Sửa/Xóa với ID hợp lệ về kiểu nhưng không tồn tại trong DB → kỳ vọng `404 Not Found`.
- **Conflict / Duplicate Resource:** Tạo trùng khóa duy nhất (vd: `code` coupon hoặc `email` đã tồn tại) → kỳ vọng `400`/`409`.
- **Safe Error Response:** Thông điệp lỗi trả về JSON có cấu trúc chuẩn (`error` / `message`), **không** trả về `500 Internal Server Error` cho lỗi client và **không** làm lộ stack trace SQL/code.

---

## 6. Schema Validation Testing

Mọi Test Case thành công (`200`/`201`) cần xác minh Response Schema:
1. Đủ tất cả các trường bắt buộc khai báo trong `response_schema.required_fields`.
2. Đúng kiểu dữ liệu (`number`, `string`, `boolean`, `array`, `object`) trên mọi biến thể đầu vào (tránh lỗi lúc trả số lúc trả chuỗi).
3. Cấu trúc rỗng hợp lệ (vd: danh sách rỗng trả về `[]` kèm `200 OK`, không trả `null` hay `404`).

---

## 7. Quy tắc Phân loại Priority

| Priority | Điều kiện gán |
| :--- | :--- |
| **Critical** | Happy Path chính của nghiệp vụ, Authentication (`SEC-01`), Authorization/RBAC (`SEC-02`), IDOR (`SEC-03`), Integrity của dữ liệu tài chính/giá/tồn kho |
| **High** | Business Rules cốt lõi, Boundary Values quan trọng, Injection/Mass Assignment (`SEC-04`, `SEC-05`), State Transition chính, Not Found (`404`) |
| **Medium** | Invalid data type, missing optional/non-core negative cases, Schema consistency mở rộng, sorting/pagination edge cases |
| **Low** | Kiểm thử header phụ, format mô tả lỗi chi tiết, trường tùy chọn độ dài biên |
