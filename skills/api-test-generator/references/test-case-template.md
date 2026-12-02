# Chuẩn Định Dạng Test Case & Quy Tắc Kiểm Định (Template & Validation Rules)

## 1. Cấu trúc 11 Cột Bắt Buộc (Excel & JSON Schema)

Mỗi Test Case được sinh bởi `api-test-generator` PHẢI tuân thủ đúng schema 11 cột dưới đây để tương thích trực tiếp với quy trình Audit và Automation Postman/Newman của HW06:

| # | Tên cột | Kiểu dữ liệu | Mô tả & Quy tắc |
| :-: | :--- | :--- | :--- |
| 1 | `TC_ID` | String | Mã định danh duy nhất theo mẫu `<FEATURE>-TC-XXX` (vd: `FR17-TC-001`) |
| 2 | `Feature` | String | Mã feature viết hoa (vd: `FR06`, `FR11`, `FR17`) |
| 3 | `Endpoint` | String | `<METHOD> <path>` viết chuẩn (vd: `POST /api/admin/coupons`) |
| 4 | `Scenario` | String | Mô tả ngắn gọn, rõ ràng tình huống kiểm thử (duy nhất trong suite) |
| 5 | `Technique` | String | Tên một hoặc nhiều kỹ thuật ISTQB/Security cách nhau bởi dấu phẩy |
| 6 | `Preconditions` | String | Trạng thái hệ thống, tài khoản, token, dữ liệu DB cần có trước khi chạy |
| 7 | `Test Data` | String | Giá trị tham số cụ thể (Path, Query, Headers, JSON Body) dùng để tái hiện |
| 8 | `Steps` | String | Các bước thực hiện đánh số tuần tự (`1. ... \n2. ...`) |
| 9 | `Expected Status` | String/Int | Mã HTTP Status Code kỳ vọng (`200`, `201`, `400`, `401`, `403`, `404`, `409`, ...) |
| 10 | `Expected Result` | String | Hành vi, cấu trúc JSON response, giá trị trường dữ liệu và tác động DB kỳ vọng |
| 11 | `Priority` | Enum | Một trong 4 giá trị: `Critical`, `High`, `Medium`, `Low` |

---

## 2. Cấu trúc Workbook Excel (`.xlsx`)

File Excel xuất ra gồm 3 sheets:
1. **`<FEATURE>_Test_Cases`** (hoặc `Generated_Test_Cases` khi gộp nhiều feature): Bảng 11 cột chuẩn với header tô màu navy, wrap text, độ rộng cột tự động và lọc AutoFilter.
2. **`Coverage_Matrix`**: Ma trận thống kê độ phủ theo từng **Endpoint** và theo **Technique / Security Rule (`SEC-01`..`SEC-07`)**.
3. **`Summary`**: Tổng hợp số lượng Test Cases theo Priority, HTTP Status Code, Feature, và trạng thái Validation.

---

## 3. Quy Tắc Kiểm Định (Validation Gate Rules)

Script `scripts/validate_test_cases.py` thực thi các kiểm tra sau trên mọi bộ Test Case được sinh:

1. **Schema Completeness:** File có đủ 11 cột bắt buộc, không có ô rỗng ở bất kỳ cột nào.
2. **TC_ID Uniqueness & Format:** Toàn bộ `TC_ID` khớp regex `^[A-Z0-9_-]+-TC-\d{3,}$` và không trùng lặp.
3. **Endpoint Validity:** Mỗi `Endpoint` bắt đầu bằng HTTP method hợp lệ (`GET`, `POST`, `PUT`, `PATCH`, `DELETE`) và đường dẫn bắt đầu bằng `/`.
4. **Expected Status Validity:** `Expected Status` chứa mã HTTP hợp lệ trong khoảng `100..599` (cho phép ghi dạng `400` hoặc `400/404` nếu spec chấp nhận cả hai, nhưng từng số phải hợp lệ).
5. **Priority Enum:** Thuộc `{Critical, High, Medium, Low}`.
6. **Technique Classification:** Thuộc tập kỹ thuật chuẩn (`Equivalence Partitioning`, `Boundary Value Analysis`, `Decision Table Testing`, `State Transition Testing`, `Negative Testing`, `Security Testing`, `Schema Validation`, `Error Handling Testing`, `Positive Testing`).
7. **Duplicate Scenario Detection:** Không tồn tại hai Test Case trùng cả `(Endpoint, Scenario)` hoặc trùng hoàn toàn `(Endpoint, Test Data, Expected Status)`.
8. **Coverage Thresholds:** Bộ Test Case của một Feature phải có tối thiểu:
   - Ít nhất 1 Test Case **Positive / Happy Path** (`2xx`).
   - Ít nhất 1 Test Case **Schema Validation**.
   - Ít nhất 1 Test Case **Negative / Error Handling** (`4xx`).
   - Ít nhất 1 Test Case **Security Testing** (nếu Endpoint có yêu cầu auth/input).
