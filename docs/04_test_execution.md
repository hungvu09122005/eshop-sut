# Báo cáo Thực thi Kiểm thử API (HW06 – Newman Execution & Failure Analysis)

> **Trạng thái Thực thi:** **HOÀN TẤT THỰC THI** (đã sửa lỗi Test Infrastructure sau lần chạy 1 và thực thi lại toàn bộ ở lần chạy 2).
> **Nguyên tắc trung thực:** Không thay đổi Expected Results để làm Test Cases PASS; mọi lỗi của SUT đều được giữ nguyên trạng thái `FAIL` và phân tích nguyên nhân gốc rễ.

---

## 1. Execution Date & Testing Environment

- **Execution Date:** `2026-12-02` (`2026-12-02T09:08` – `2026-12-02T09:12+07:00`)
- **Testing Environment:**
  - **OS:** Linux (`uid=1000(hung)`)
  - **Runtime:** Node.js `v26.13.1`, npm `11.2.0`
  - **Test Runner:** `newman@6.2.3` + `newman-reporter-htmlextra@1.23.1`
  - **Student ID (`X-Student-Id`):** `23120268` (được điền trong [EShop-HW06.postman_environment.json](file:///home/hung/26-27/Kiem_thu/eshop-sut/tests/postman/environments/EShop-HW06.postman_environment.json))
  - **Tài khoản mặc định sử dụng:** Admin `admin@eshop.com`, User `test@eshop.com` (được truyền lúc chạy qua env-var, không hardcode secret trong Git)
  - **Database:** `backend/database.sqlite` đã được reset về dữ liệu seed mặc định (`2` users, `3` categories, `5` products, `4` coupons, `0` orders) thông qua `initDatabase()` trong [backend/database.js](file:///home/hung/26-27/Kiem_thu/eshop-sut/backend/database.js)
  - **Backend SUT Endpoint:** `http://localhost:3300` — Chạy nguyên bản mã nguồn [backend/server.js](file:///home/hung/26-27/Kiem_thu/eshop-sut/backend/server.js) qua wrapper khởi chạy trên cổng `3300` do cổng `3000` trên host đang bị tiến trình `root` PID `4772` (`/app` Vite) chiếm dụng (không sửa đổi source code ứng dụng trong Git).

---

## 2. Quá trình Kiểm tra & Sửa lỗi Test Infrastructure (Validation)

### Lần chạy 1 (Phát hiện vấn đề Test Infrastructure)
Khi chạy `run_fr06.sh`, `run_fr11.sh`, `run_fr17.sh`, `run_all.sh`, quá trình rà soát JSON kết quả phát hiện **2 vấn đề thuộc Test Infrastructure** trong [EShop-HW06.postman_collection.json](file:///home/hung/26-27/Kiem_thu/eshop-sut/tests/postman/collections/EShop-HW06.postman_collection.json):
1. **Data-Driven templates chạy nhầm khi không truyền `-d`:** `FR06-DD-02`, `FR11-DD-01`, `FR17-DD-01` thuộc thư mục `03_Data_Driven_Templates` vẫn chạy với `pm.iterationData` rỗng khi chạy collection thông thường, gây `401` giả.
   - **Khắc phục:** Bổ sung `if (!pm.iterationData.has("tc_ref")) { pm.execution.skipRequest(); return; }` ở pre-request của các request thuộc `03_Data_Driven_Templates`.
2. **Async `pm.test(..., function (done) { pm.sendRequest(...) })` trong Newman:** Sandbox Postman không chờ tham số `done` bên trong `pm.test()`, khiến các assertion nằm bên trong callback `pm.sendRequest(...)` của `FR06-TC-041`, `FR06-EXT-004`, `FR11-TC-026`, `FR17-EXT-001` không được Newman ghi nhận.
   - **Khắc phục:** Chuyển `pm.test(...)` vào bên trong callback của `pm.sendRequest(...)` (ở cấp top-level của test script) và loại bỏ `function (done)`.

### Lần chạy 2 (Chính thức sau khi sửa Test Infrastructure)
Thực thi lại toàn bộ 4 script (`run_fr06.sh`, `run_fr11.sh`, `run_fr17.sh`, `run_all.sh`). Tất cả async assertions và skip guard đều hoạt động chính xác.

---

## 3. Thống kê Kết quả Thực thi (Lần chạy 2 — Chính thức)

### 3.1 Tổng hợp theo Test Cases (`02_Test_Cases`)

| Scope / Suite | Number of Executed Tests | Passed Tests | Failed Tests | Skipped / Blocked Tests | Pass Rate (TC) |
| --- | ---: | ---: | ---: | ---: | ---: |
| **FR06 – Product Detail View** | 48 | 18 | 30 | 0 | 37.5% |
| **FR11 – Order History View** | 46 | 33 | 13 | 0 | 71.7% |
| **FR17 – Coupon Management** | 50 | 22 | 28 | 0 | 44.0% |
| **Combined Collection (`EShop-HW06`)** | **144** | **73** | **71** | **0** | **50.7%** |

*(Ghi chú: 4 request template trong `03_Data_Driven_Templates` được skip có chủ đích bởi `pm.execution.skipRequest()` vì đây là lần chạy Collection không kèm `-d` CSV; 100% 144 Test Cases trong `02_Test_Cases` đã thực thi đầy đủ.)*

### 3.2 Tổng hợp theo Newman Requests & Assertions

| Report Scope | Iterations | Total Requests (gồm Setup/Cleanup/sub-requests) | Network Failed Requests | Total Assertions | Passed Assertions | Failed Assertions |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| **FR06** | 1 | 78 | 0 | 236 | 191 | 45 |
| **FR11** | 1 | 147 | 0 | 181 | 166 | 15 |
| **FR17** | 1 | 114 | 0 | 187 | 156 | 31 |
| **Combined** | **1** | **331** | **0** | **572** | **481** | **91** |

- **Kiểm tra `X-Student-Id: 23120268`:** Assertion `[GLOBAL] Mandatory X-Student-Id header is attached` đạt **100% PASS** trên toàn bộ requests.
- **Kiểm tra Cleanup sau khi chạy:** DB `backend/database.sqlite` giữ nguyên đúng `2` users, `5` products, `3` categories, `4` coupons (không còn dữ liệu tạm từ FR06/FR17 hay user tạm từ FR11).

---

## 4. Failure Analysis Chi tiết (71 Failed Test Cases)

Toàn bộ **71 Test Cases thất bại** (91 assertion failures) đều bắt nguồn từ **Application Bug** thực tế trong hệ thống EShop, không phải lỗi test data hay môi trường.

### 4.1 FR06 – Product Detail View (30 Failed TCs / 45 Failed Assertions)

| Nhóm TC_ID Thất bại | Request & Response thực tế | Expected Result | Root Cause & Classification |
| --- | --- | --- | --- |
| `FR06-TC-002`, `FR06-TC-004` (2 TCs) | `GET /api/products/2`, `GET /api/products/4` → `200 OK` với `price: "28000000"`, `price: "6000000"` (string) | `price` phải đồng nhất kiểu `number` như sản phẩm `id` lẻ | **Application Bug** — [backend/server.js#L162](file:///home/hung/26-27/Kiem_thu/eshop-sut/backend/server.js#L162) cố tình ép `row.price = row.price.toString()` khi `row.id % 2 === 0`. |
| `FR06-TC-010`..`FR06-TC-021`, `FR06-TC-026`, `FR06-TC-027`, `FR06-TC-030`, `FR06-TC-032`, `FR06-EXT-002` (17 TCs) | `GET /api/products/{0,-1,6,999999,...,1.5,abc,deleted,SQLi,traversal,%00,2000_chars}` → đều trả `200 OK` với body `{}` | `400 Bad Request` (sai định dạng/biên `<= 0`) hoặc `404 Not Found` (không tồn tại) kèm JSON `{"error": ...}` | **Application Bug** — [backend/server.js#L161](file:///home/hung/26-27/Kiem_thu/eshop-sut/backend/server.js#L161) trả `res.status(200).json({})` khi `!row` và không kiểm tra định dạng số nguyên dương của `:id`. |
| `FR06-TC-024` (1 TC) | `PATCH /api/products/1` → `404 Not Found` (HTML `Cannot PATCH /api/products/1`) | `405 Method Not Allowed` | **Application Bug** — Express router thiếu handler `405` cho HTTP method không hỗ trợ trên endpoint đang tồn tại `/api/products/:id`. |
| `FR06-TC-028`, `FR06-TC-029` (2 TCs) | `GET /api/products?search=' OR '1'='1` → `200 OK` trả về toàn bộ 8 sản phẩm; `GET /api/products?search='` → `500` HTML `<h1>Database Error</h1><p>SQLITE_ERROR: unrecognized token...</p>` | `200 OK` với `[]` (`application/json`), không bị SQLi và không lộ HTML lỗi SQL | **Application Bug** — [backend/server.js#L144-L149](file:///home/hung/26-27/Kiem_thu/eshop-sut/backend/server.js#L144-L149) nối chuỗi SQL trực tiếp (vi phạm `SEC-05`) và trả raw HTML lỗi DB. |
| `FR06-TC-036`..`FR06-TC-040`, `FR06-EXT-003` (6 TCs) | `POST /api/cart` với `quantity = 0, -1, 1.5, "abc"`, thiếu `quantity`, hoặc `id = 99999` → đều trả `200 OK {"message": "Added to cart"}` | `400 Bad Request` / `404 Not Found` kèm `{"error": ...}` | **Application Bug** — [backend/server.js#L290-L295](file:///home/hung/26-27/Kiem_thu/eshop-sut/backend/server.js#L290-L295) không validate `quantity` (FR-06 yêu cầu nguyên dương `>= 1`) và không kiểm tra sản phẩm có tồn tại trong DB. |
| `FR06-TC-041` (1 TC) | `POST /api/cart` thêm `id=1` 2 lần (`qty=1` rồi `qty=2`) → `GET /api/cart` trả mảng `length = 2` | Mảng `length = 1` với `quantity = 3` (FR-07) | **Application Bug** — [backend/server.js#L293](file:///home/hung/26-27/Kiem_thu/eshop-sut/backend/server.js#L293) thực hiện `userCarts[userId].push(req.body)` mà không kiểm tra trùng `id` để cộng dồn. |
| `FR06-EXT-004` (1 TC) | `POST /api/cart` với `price = 0` → `200 OK` và `GET /api/cart` lưu `price: 0` | Từ chối `400` hoặc server tự tra giá `30000000` từ DB | **Application Bug** — Server tin tưởng hoàn toàn trường `price` do client gửi lên mà không đối chiếu bảng `products`. |

### 4.2 FR11 – Order History View (13 Failed TCs / 15 Failed Assertions)

| Nhóm TC_ID Thất bại | Request & Response thực tế | Expected Result | Root Cause & Classification |
| --- | --- | --- | --- |
| `FR11-TC-013` (1 TC) | `GET /api/orders/my-orders` với header `Authorization: Basic <valid_jwt>` → `200 OK` trả danh sách đơn | `401 Unauthorized` vì không dùng scheme `Bearer` | **Application Bug** — [backend/server.js#L102](file:///home/hung/26-27/Kiem_thu/eshop-sut/backend/server.js#L102) dùng `authHeader.split(" ")[1]` mà không kiểm tra prefix `Bearer `. |
| `FR11-TC-017` (1 TC) | `GET /api/orders/my-orders` dùng JWT của user đã bị xóa khỏi DB → `200 OK []` | `401 Unauthorized` | **Application Bug** — `authenticateToken` ([server.js#L105](file:///home/hung/26-27/Kiem_thu/eshop-sut/backend/server.js#L105)) dùng stateless JWT và không kiểm tra user còn tồn tại trong bảng `users`. |
| `FR11-TC-018`, `FR11-TC-019`, `FR11-TC-022`, `FR11-TC-023` (4 TCs) | `GET /api/orders/:id` không token (`TC-018`), token sai (`TC-019`), token User B xem đơn User A (`TC-022`), token User rỗng xem đơn User A (`TC-023`) → đều trả `200 OK` kèm đầy đủ đơn hàng | `401` (thiếu token), `403` (token sai / truy cập đơn người khác — `SEC-02`, FR-11) | **Application Bug** — [backend/server.js#L344-L349](file:///home/hung/26-27/Kiem_thu/eshop-sut/backend/server.js#L344-L349) thiếu cả middleware `authenticateToken` lẫn điều kiện `AND user_id = ?` (lỗ hổng Authentication Bypass + IDOR nghiêm trọng). |
| `FR11-TC-025` (1 TC) | User thường (`role='user'`) gọi `GET /api/admin/orders` → `200 OK` xem được toàn bộ đơn hàng hệ thống | `403 Forbidden` (FR-12, `SEC-03`) | **Application Bug** — [backend/server.js#L510](file:///home/hung/26-27/Kiem_thu/eshop-sut/backend/server.js#L510) chỉ gắn `authenticateToken`, không kiểm tra `req.user.role === 'admin'`. |
| `FR11-TC-026`, `FR11-EXT-004` (2 TCs) | User thường gửi `PUT /api/users/me` với `{"role": "admin"}` → login lại → gọi `GET /api/admin/orders` (`TC-026`) và `PUT /api/admin/orders/:id/status` trên đơn User A (`EXT-004`) đều trả `200 OK` | `403 Forbidden` (`SEC-06` cấm sửa `role` qua hồ sơ) | **Application Bug** — [backend/server.js#L119-L127](file:///home/hung/26-27/Kiem_thu/eshop-sut/backend/server.js#L119-L127) cho phép client tự cập nhật cột `role` trong DB (Privilege Escalation). |
| `FR11-TC-030` (1 TC) | User gửi `PUT /api/orders/:id/cancel` khi đơn ở trạng thái `shipping` → `200 OK {"message": "Order canceled successfully"}` | `400 Bad Request` (FR-10/FR-11 cấm user hủy đơn `shipping`) | **Application Bug** — [backend/server.js#L329](file:///home/hung/26-27/Kiem_thu/eshop-sut/backend/server.js#L329) chỉ chặn `delivered` và `canceled`, bỏ sót `shipping`. |
| `FR11-TC-033` (1 TC) | `PUT /api/admin/orders/:id/status` chuyển đơn `canceled -> delivered` → `200 OK` | `400 Bad Request` (trạng thái kết thúc `canceled` không được chuyển tiếp) | **Application Bug** — [backend/server.js#L550-L551](file:///home/hung/26-27/Kiem_thu/eshop-sut/backend/server.js#L550-L551) có điều kiện sai cố ý `if (currentStatus === "canceled" && status === "delivered") isValidTransition = true;`. |
| `FR11-TC-036` (1 TC) | `GET /api/orders/abc` → `404 Not Found {"error": "Order not found"}` | `400 Bad Request` cho định dạng ID không phải số nguyên | **Application Bug** — [backend/server.js#L344](file:///home/hung/26-27/Kiem_thu/eshop-sut/backend/server.js#L344) không kiểm tra kiểu số nguyên của `:id` trước khi truy vấn DB. |
| `FR11-EXT-002` (1 TC) | `POST /api/checkout` với `total_amount: -1000` → `200 OK`, ghi nhận đơn âm vào lịch sử | `400 Bad Request` (FR-08 không chấp nhận `total_amount` âm/giả mạo) | **Application Bug** — [backend/server.js#L297-L309](file:///home/hung/26-27/Kiem_thu/eshop-sut/backend/server.js#L297-L309) lưu thẳng `req.body.total_amount` vào bảng `orders` không kiểm tra. |

### 4.3 FR17 – Coupon Management (28 Failed TCs / 31 Failed Assertions)

| Nhóm TC_ID Thất bại | Request & Response thực tế | Expected Result | Root Cause & Classification |
| --- | --- | --- | --- |
| `FR17-TC-008`, `009`, `012`, `014`..`023`, `026`, `041`, `FR17-EXT-004` (16 TCs) | `POST /api/admin/coupons` với giá trị `0`/âm (`discount_value`, `min_order_amount`, `max_uses_per_user`), `code` rỗng/`'save10'`/`<script>`/`'  TRIM10  '`, `type='cashback'`, `discount_value='abc'`/`10.5`, `expired_at='not-a-date'`/`'2020-01-01'`, body `{}`, thiếu field bắt buộc → đều trả `200 OK {"message": "Coupon created", "id": ...}` | `400 Bad Request` (hoặc `409` cho `'save10'`) | **Application Bug** — [backend/server.js#L457-L481](file:///home/hung/26-27/Kiem_thu/eshop-sut/backend/server.js#L457-L481) hoàn toàn không có input validation/trim/case-normalization cho bất kỳ trường nào và dùng `max_uses_per_user || 1` nuốt giá trị `0`. |
| `FR17-TC-025` (1 TC) | `POST /api/admin/coupons` với `code: "SAVE10"` → `500 Internal Server Error` `{"error": "SQLITE_CONSTRAINT: UNIQUE constraint failed: coupons.code"}` | `409 Conflict` kèm thông báo nghiệp vụ sạch | **Application Bug** — Backend không bắt lỗi duplicate `SQLITE_CONSTRAINT` mà để lọt xuống HTTP `500` kèm tên bảng/cột DB. |
| `FR17-TC-029`, `030`, `031`, `039` (4 TCs) | `DELETE /api/admin/coupons/{999999, deletedId, abc, 1 OR 1=1}` → đều trả `200 OK {"message": "Coupon deleted"}` | `404 Not Found` (ID không tồn tại) / `400 Bad Request` (sai định dạng) | **Application Bug** — [backend/server.js#L483-L488](file:///home/hung/26-27/Kiem_thu/eshop-sut/backend/server.js#L483-L488) không kiểm tra `this.changes === 0` và không validate định dạng số nguyên của `:id`. |
| `FR17-TC-035`, `036`, `037` (3 TCs) | User thường (`role='user'`) gọi `GET /api/coupons`, `POST /api/admin/coupons`, `DELETE /api/admin/coupons/:id` → đều trả `200 OK` | `403 Forbidden` (FR-12, `SEC-03`) | **Application Bug** — [backend/server.js#L356, #L457, #L483](file:///home/hung/26-27/Kiem_thu/eshop-sut/backend/server.js#L356) chỉ gắn `authenticateToken`, thiếu kiểm tra `req.user.role === 'admin'`. |
| `FR17-EXT-001` (1 TC) | User thường tự nâng `role='admin'` qua `PUT /api/users/me` rồi tạo coupon `FREE100` → `200 OK` | `403 Forbidden` (`SEC-06`) | **Application Bug** — Lỗ hổng `PUT /api/users/me` cho phép leo thang đặc quyền sang `admin` để quản lý coupon. |
| `FR17-EXT-002` (1 TC) | Tạo coupon `10%` hợp lệ rồi gọi `POST /api/apply-coupon` trên `500,000` → trả `discount_amount: -4500000`, `final_amount: 5000000` | `discount_amount: 50000`, `final_amount: 450000` (FR-09) | **Application Bug** — [backend/server.js#L400](file:///home/hung/26-27/Kiem_thu/eshop-sut/backend/server.js#L400) tính sai công thức `Math.floor(total_amount * (1 - coupon.discount_value))` thay vì `total_amount * coupon.discount_value / 100`. |
| `FR17-EXT-003` (1 TC) | Tạo coupon `min_order_amount = 250000`, áp dụng `total_amount = 250000` → trả `400` ("Đơn hàng chưa đủ giá trị tối thiểu") | `200 OK` với `discount_amount: 20000` (FR-09 C3: `>=`) | **Application Bug** — [backend/server.js#L379](file:///home/hung/26-27/Kiem_thu/eshop-sut/backend/server.js#L379) dùng `total_amount > coupon.min_order_amount` thay vì `>=`. |
| `FR17-EXT-006` (1 TC) | `POST /api/admin/coupons` với `Content-Type: text/plain` → `500 Internal Server Error` (Backend log: `TypeError: Cannot destructure property 'code' of 'req.body' as it is undefined. at server.js:459:5`) | `400 Bad Request` / `415 Unsupported Media Type` | **Application Bug** — [backend/server.js#L459](file:///home/hung/26-27/Kiem_thu/eshop-sut/backend/server.js#L459) destructure trực tiếp `req.body` khi `req.body` là `undefined`. |

### 4.4 Bằng chứng từ Backend Logs

Kiểm tra log của tiến trình Backend SUT ghi nhận các lỗi unhandled/parse thực tế khớp với quá trình chạy Newman:
- `SyntaxError: Expected ',' or '}' after property value in JSON at position 17` (từ `FR17-TC-024` gửi malformed JSON — `body-parser` bắt và trả `400`).
- `TypeError: Cannot destructure property 'code' of 'req.body' as it is undefined. at /home/hung/26-27/Kiem_thu/eshop-sut/backend/server.js:459:5` (từ `FR17-EXT-006` gửi `Content-Type: text/plain`, trả `500`).

---

## 5. Newman Commands đã thực thi

```bash
export BASE_URL=http://localhost:3300
export STUDENT_ID=23120268
export ADMIN_EMAIL=admin@eshop.com
export ADMIN_PASSWORD='<admin_password>'
export USER_EMAIL=test@eshop.com
export USER_PASSWORD='<user_password>'

bash scripts/run_fr06.sh
bash scripts/run_fr11.sh
bash scripts/run_fr17.sh
bash scripts/run_all.sh
```

---

## 6. Report Locations

- **FR06 HTML Report:** [reports/FR06/FR06_report.html](file:///home/hung/26-27/Kiem_thu/eshop-sut/reports/FR06/FR06_report.html) (`1.3M`)
- **FR06 Raw JSON:** [reports/FR06/FR06_results.json](file:///home/hung/26-27/Kiem_thu/eshop-sut/reports/FR06/FR06_results.json) (`5.5M`)
- **FR11 HTML Report:** [reports/FR11/FR11_report.html](file:///home/hung/26-27/Kiem_thu/eshop-sut/reports/FR11/FR11_report.html) (`1.2M`)
- **FR11 Raw JSON:** [reports/FR11/FR11_results.json](file:///home/hung/26-27/Kiem_thu/eshop-sut/reports/FR11/FR11_results.json) (`5.9M`)
- **FR17 HTML Report:** [reports/FR17/FR17_report.html](file:///home/hung/26-27/Kiem_thu/eshop-sut/reports/FR17/FR17_report.html) (`1.3M`)
- **FR17 Raw JSON:** [reports/FR17/FR17_results.json](file:///home/hung/26-27/Kiem_thu/eshop-sut/reports/FR17/FR17_results.json) (`6.4M`)
- **Combined HTML Report:** [reports/combined/combined_report.html](file:///home/hung/26-27/Kiem_thu/eshop-sut/reports/combined/combined_report.html) (`3.5M`)
- **Combined Raw JSON:** [reports/combined/combined_results.json](file:///home/hung/26-27/Kiem_thu/eshop-sut/reports/combined/combined_results.json) (`18M`)
- **Shell Scripts:** [scripts/run_fr06.sh](file:///home/hung/26-27/Kiem_thu/eshop-sut/scripts/run_fr06.sh), [scripts/run_fr11.sh](file:///home/hung/26-27/Kiem_thu/eshop-sut/scripts/run_fr11.sh), [scripts/run_fr17.sh](file:///home/hung/26-27/Kiem_thu/eshop-sut/scripts/run_fr17.sh), [scripts/run_all.sh](file:///home/hung/26-27/Kiem_thu/eshop-sut/scripts/run_all.sh)
