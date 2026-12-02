# Báo cáo Điều tra Lỗi & GitHub Issue Drafts (HW06 – Bug Analysis)

> **Phạm vi điều tra:** Toàn bộ **71 Test Cases thất bại** (91 assertion failures) trong lần chạy Newman chính thức ([docs/04_test_execution.md](file:///home/hung/26-27/Kiem_thu/eshop-sut/docs/04_test_execution.md), [reports/combined/combined_results.json](file:///home/hung/26-27/Kiem_thu/eshop-sut/reports/combined/combined_results.json)).
> **Lưu ý:** Không tạo GitHub Issues tự động trên GitHub; tài liệu này cung cấp đầy đủ bằng chứng, hướng dẫn tái hiện (`curl`), và **GitHub Issue Drafts** để người dùng kiểm tra, chụp ảnh màn hình và tự tạo issue thực tế.

---

## 1. Tổng hợp Phân loại Kết quả Điều tra

| Chỉ số | Số lượng | Chi tiết |
| --- | ---: | --- |
| **Tổng Test Cases thất bại được điều tra** | **71** | FR06: `30`, FR11: `13`, FR17: `28` |
| **Genuine Application Bugs (sau gộp trùng root cause)** | **24** | FR06: `7`, FR11: `9`, FR17: `8` (bao phủ đủ 71/71 TC thất bại) |
| **False Positives** | **0** | Không có failure nào do kỳ vọng test sai sau bước Audit & sửa Test Infrastructure |
| **Unresolved Failures** | **0** | 100% failures đã xác minh được nguyên nhân gốc rễ trong source code & DB |

### Bảng Danh mục 24 Genuine Bugs

| Bug ID | Feature | Title | Endpoint | Severity | Priority | Failed TCs liên quan |
| --- | --- | --- | --- | --- | --- | --- |
| `BUG-FR06-01` | FR06 | `GET /api/products/:id` trả kiểu `string` cho `price` với sản phẩm ID chẵn | `GET /api/products/:id` | Medium | High | `FR06-TC-002`, `004` |
| `BUG-FR06-02` | FR06 | `GET /api/products/:id` trả `200 OK {}` thay vì `404` khi sản phẩm không tồn tại | `GET /api/products/:id` | High | Critical | `FR06-TC-012`, `013`, `014`, `021` |
| `BUG-FR06-03` | FR06 | `GET /api/products/:id` không validate định dạng ID và ép kiểu `1%00` thành ID `1` | `GET /api/products/:id` | Medium | High | `FR06-TC-010`, `011`, `015`–`020`, `026`, `027`, `030`, `032`, `FR06-EXT-002` |
| `BUG-FR06-04` | FR06 | `PATCH /api/products/:id` trả HTML `404` thay vì `405 Method Not Allowed` JSON | `PATCH /api/products/:id` | Low | Low | `FR06-TC-024` |
| `BUG-FR06-05` | FR06 | Lỗ hổng SQL Injection và rò rỉ HTML DB Error `500` trên `GET /api/products?search=` | `GET /api/products` | Critical | Critical | `FR06-TC-028`, `029` |
| `BUG-FR06-06` | FR06 | `POST /api/cart` thiếu validate `quantity`, sản phẩm tồn tại và tin tưởng `price` từ client | `POST /api/cart` | Critical | Critical | `FR06-TC-036`–`040`, `FR06-EXT-003`, `004` |
| `BUG-FR06-07` | FR06 | `POST /api/cart` tạo dòng trùng thay vì cộng dồn số lượng cùng sản phẩm | `POST /api/cart` | Medium | Medium | `FR06-TC-041` |
| `BUG-FR11-01` | FR11 | `GET /api/orders/:id` thiếu xác thực JWT và kiểm tra quyền sở hữu (Authentication Bypass + IDOR) | `GET /api/orders/:id` | Critical | Critical | `FR11-TC-018`, `019`, `022`, `023` |
| `BUG-FR11-02` | FR11 | `authenticateToken` chấp nhận scheme `Authorization: Basic <jwt>` thay vì bắt buộc `Bearer` | `GET /api/orders/my-orders` *(Global Auth)* | Medium | High | `FR11-TC-013` |
| `BUG-FR11-03` | FR11 | JWT của tài khoản đã bị xóa khỏi DB vẫn truy cập được API được bảo vệ | `GET /api/orders/my-orders` | Medium | Medium | `FR11-TC-017` |
| `BUG-FR11-04` | FR11 | `GET /api/admin/orders` thiếu kiểm tra `role = 'admin'`, lộ toàn bộ đơn hàng cho user thường | `GET /api/admin/orders` | Critical | Critical | `FR11-TC-025` |
| `BUG-FR11-05` | FR11 | Lỗ hổng Privilege Escalation qua `PUT /api/users/me` cho phép tự đổi `role='admin'` để thao tác đơn người khác | `PUT /api/users/me`, `PUT /api/admin/orders/:id/status` | Critical | Critical | `FR11-TC-026`, `FR11-EXT-004` |
| `BUG-FR11-06` | FR11 | `PUT /api/orders/:id/cancel` cho phép User hủy đơn hàng đang ở trạng thái `shipping` | `PUT /api/orders/:id/cancel` | High | Critical | `FR11-TC-030` |
| `BUG-FR11-07` | FR11 | `PUT /api/admin/orders/:id/status` cho phép chuyển trạng thái kết thúc `canceled` sang `delivered` | `PUT /api/admin/orders/:id/status` | High | High | `FR11-TC-033` |
| `BUG-FR11-08` | FR11 | `GET /api/orders/:id` trả `404` thay vì `400` khi `:id` không phải số nguyên | `GET /api/orders/:id` | Low | Medium | `FR11-TC-036` |
| `BUG-FR11-09` | FR11 | `POST /api/checkout` chấp nhận `total_amount` âm (`-1000`) ghi vào lịch sử đơn hàng | `POST /api/checkout` | Critical | High | `FR11-EXT-002` |
| `BUG-FR17-01` | FR17 | Toàn bộ API quản lý Coupon thiếu kiểm tra `role = 'admin'` (Broken Function Level Authorization) | `GET /api/coupons`, `POST/DELETE /api/admin/coupons*` | Critical | Critical | `FR17-TC-035`, `036`, `037` |
| `BUG-FR17-02` | FR17 | Chuỗi Privilege Escalation từ `PUT /api/users/me` cho phép user thường tạo coupon `100%` | `PUT /api/users/me`, `POST /api/admin/coupons` | Critical | Critical | `FR17-EXT-001` |
| `BUG-FR17-03` | FR17 | `POST /api/admin/coupons` thiếu toàn bộ validation, trim và chuẩn hóa hoa/thường cho đầu vào | `POST /api/admin/coupons` | High | Critical | `FR17-TC-008`, `009`, `012`, `014`–`023`, `026`, `041`, `FR17-EXT-004` |
| `BUG-FR17-04` | FR17 | `POST /api/admin/coupons` trả `500` kèm `SQLITE_CONSTRAINT` khi trùng `code` thay vì `409 Conflict` | `POST /api/admin/coupons` | Medium | High | `FR17-TC-025` |
| `BUG-FR17-05` | FR17 | `DELETE /api/admin/coupons/:id` trả `200 OK` dù ID không tồn tại hoặc sai định dạng | `DELETE /api/admin/coupons/:id` | Medium | High | `FR17-TC-029`, `030`, `031`, `039` |
| `BUG-FR17-06` | FR17 | `POST /api/admin/coupons` crash `500 TypeError` khi gửi `Content-Type: text/plain` (lộ stack trace) | `POST /api/admin/coupons` | High | High | `FR17-EXT-006` |
| `BUG-FR17-07` | FR17 | `POST /api/apply-coupon` tính sai công thức phần trăm (`1 - discount_value`) tạo giảm giá âm | `POST /api/apply-coupon` | Critical | Critical | `FR17-EXT-002` |
| `BUG-FR17-08` | FR17 | `POST /api/apply-coupon` dùng `>` thay vì `>=` khi kiểm tra `min_order_amount` | `POST /api/apply-coupon` | High | High | `FR17-EXT-003` |

---

## 2. Chi tiết 24 Bug Reports

### 2.1 Nhóm FR06 – Product Detail View

---

#### BUG-FR06-01
- **Bug ID:** `BUG-FR06-01`
- **Title:** `GET /api/products/:id` trả kiểu dữ liệu `string` cho trường `price` đối với sản phẩm có ID chẵn
- **Related Feature:** FR06 – Product detail view (`FR06-TC-002`, `FR06-TC-004`)
- **Affected Endpoint:** `GET /api/products/:id`
- **Severity:** Medium | **Priority:** High
- **Preconditions:** Backend SUT đang chạy; tồn tại sản phẩm `id = 2` và `id = 4` với cột `price INTEGER` trong `backend/database.sqlite`.
- **Reproduction Steps:**
  1. Gửi request `GET /api/products/2`.
  2. Kiểm tra kiểu dữ liệu trường `price` trong JSON response.
- **Request Details:**
  ```bash
  curl -i -H "X-Student-Id: 23120268" http://localhost:3000/api/products/2
  ```
- **Expected Result:** HTTP `200 OK`, `price` có kiểu `number` (`28000000`) nhất quán với sản phẩm `id` lẻ (`id = 1` trả `30000000`).
- **Actual Result:** HTTP `200 OK`, `"price": "28000000"` (kiểu `string`).
- **Evidence:**
  - Source code [backend/server.js#L162](file:///home/hung/26-27/Kiem_thu/eshop-sut/backend/server.js#L162): `if (row.id % 2 === 0) row.price = row.price.toString();`
  - Newman output (`FR06-TC-002`): `expected '28000000' to be a number`.
- **Potential Impact:** Gây lỗi tính toán hoặc ép kiểu phía client/ứng dụng tích hợp khi xử lý giá trị số.

---

#### BUG-FR06-02
- **Bug ID:** `BUG-FR06-02`
- **Title:** `GET /api/products/:id` trả về `200 OK` với object rỗng `{}` thay vì `404 Not Found` khi sản phẩm không tồn tại
- **Related Feature:** FR06 – Product detail view (`FR06-TC-012`, `FR06-TC-013`, `FR06-TC-014`, `FR06-TC-021`)
- **Affected Endpoint:** `GET /api/products/:id`
- **Severity:** High | **Priority:** Critical
- **Preconditions:** Backend SUT đang chạy; sản phẩm `id = 6` hoặc `999999` không có trong bảng `products`.
- **Reproduction Steps:**
  1. Gửi request `GET /api/products/999999` (hoặc `GET /api/products/6`).
  2. Quan sát HTTP status code và JSON body trả về.
- **Request Details:**
  ```bash
  curl -i -H "X-Student-Id: 23120268" http://localhost:3000/api/products/999999
  ```
- **Expected Result:** HTTP `404 Not Found` kèm JSON thông báo lỗi (ví dụ `{"error": "Product not found"}`).
- **Actual Result:** HTTP `200 OK` với body `{}`.
- **Evidence:**
  - Source code [backend/server.js#L161](file:///home/hung/26-27/Kiem_thu/eshop-sut/backend/server.js#L161): `if (!row) return res.status(200).json({});`
  - Tham chiếu [ProductDetail.jsx#L35](file:///home/hung/26-27/Kiem_thu/eshop-sut/frontend-web/src/pages/ProductDetail.jsx#L35): ghi nhận `"Sản phẩm không tồn tại (Lỗi trắng trang do data rỗng)"`.
- **Potential Impact:** Client và hệ thống giám sát hiểu nhầm request thành công (`200 OK`), gây lỗi trắng trang hoặc hiển thị `NaN ₫` trên giao diện.

---

#### BUG-FR06-03
- **Bug ID:** `BUG-FR06-03`
- **Title:** `GET /api/products/:id` không validate định dạng số nguyên dương của `:id` và ép kiểu `1%00` thành sản phẩm `id = 1`
- **Related Feature:** FR06 – Product detail view (`FR06-TC-010`, `011`, `015`–`020`, `026`, `027`, `030`, `032`, `FR06-EXT-002`)
- **Affected Endpoint:** `GET /api/products/:id`
- **Severity:** Medium | **Priority:** High
- **Preconditions:** Backend SUT đang chạy; bảng `products` có `id = 1`.
- **Reproduction Steps:**
  1. Gửi `GET /api/products/abc`, `GET /api/products/-1`, `GET /api/products/0`, `GET /api/products/1.5`.
  2. Gửi `GET /api/products/1%00` (null byte).
- **Request Details:**
  ```bash
  curl -i -H "X-Student-Id: 23120268" http://localhost:3000/api/products/abc
  curl -i -H "X-Student-Id: 23120268" "http://localhost:3000/api/products/1%00"
  ```
- **Expected Result:** HTTP `400 Bad Request` kèm thông báo lỗi định dạng ID hợp lệ.
- **Actual Result:** Trả về `200 OK {}` cho `0`, `-1`, `1.5`, `abc`, `1abc`, `..%2F..`, và chuỗi 2000 ký tự; riêng `1%00` trả về `200 OK` dữ liệu sản phẩm `id = 1` (`iPhone 15 Pro Max`).
- **Evidence:** [backend/server.js#L159-L165](file:///home/hung/26-27/Kiem_thu/eshop-sut/backend/server.js#L159-L165) truyền thẳng `req.params.id` vào SQLite không qua regex `/^\d+$/`.
- **Potential Impact:** Bỏ qua kiểm tra đầu vào tại biên API và xử lý nhất quán lỗi `400`.

---

#### BUG-FR06-04
- **Bug ID:** `BUG-FR06-04`
- **Title:** `PATCH /api/products/:id` trả về HTML `404` thay vì `405 Method Not Allowed` JSON
- **Related Feature:** FR06 – Product detail view (`FR06-TC-024`)
- **Affected Endpoint:** `PATCH /api/products/:id`
- **Severity:** Low | **Priority:** Low
- **Preconditions:** Backend SUT đang chạy; route `/api/products/:id` đã đăng ký `GET`, `PUT`, `DELETE`.
- **Reproduction Steps:**
  1. Gửi `PATCH /api/products/1` với body `{"price": 1}` và `Content-Type: application/json`.
- **Request Details:**
  ```bash
  curl -i -X PATCH -H "Content-Type: application/json" -H "X-Student-Id: 23120268" -d '{"price":1}' http://localhost:3000/api/products/1
  ```
- **Expected Result:** HTTP `405 Method Not Allowed` (JSON).
- **Actual Result:** HTTP `404 Not Found` với body HTML `<!DOCTYPE html>...<pre>Cannot PATCH /api/products/1</pre>`.
- **Evidence:** Express router mặc định trong [backend/server.js](file:///home/hung/26-27/Kiem_thu/eshop-sut/backend/server.js) không có middleware xử lý `405` cho phương thức không hỗ trợ.
- **Potential Impact:** API REST trả về HTML thay vì JSON chuẩn, gây lỗi JSON parser ở phía client.

---

#### BUG-FR06-05
- **Bug ID:** `BUG-FR06-05`
- **Title:** Lỗ hổng SQL Injection và rò rỉ thông báo lỗi SQLite dạng HTML (`500`) trên `GET /api/products?search=`
- **Related Feature:** FR06 *(Pre-navigation từ tìm kiếm sang Product Detail)* (`FR06-TC-028`, `FR06-TC-029`)
- **Affected Endpoint:** `GET /api/products?search=`
- **Severity:** Critical | **Priority:** Critical
- **Preconditions:** Backend SUT đang chạy; `SEC-05` yêu cầu Parameterized Query.
- **Reproduction Steps:**
  1. Gửi `GET /api/products?search=%27%20OR%20%271%27%3D%271`.
  2. Gửi `GET /api/products?search=%27`.
- **Request Details:**
  ```bash
  curl -i -H "X-Student-Id: 23120268" "http://localhost:3000/api/products?search=%27%20OR%20%271%27%3D%271"
  curl -i -H "X-Student-Id: 23120268" "http://localhost:3000/api/products?search=%27"
  ```
- **Expected Result:** HTTP `200 OK` với mảng rỗng `[]` (`application/json`) vì không có sản phẩm nào khớp chuỗi tìm kiếm.
- **Actual Result:** Payload `' OR '1'='1` dump toàn bộ sản phẩm trong bảng (`200 OK`); payload `'` trả về `500 Internal Server Error` với HTML `<h1>Database Error</h1><p>SQLITE_ERROR: unrecognized token: "'"</p>`.
- **Evidence:** [backend/server.js#L144-L149](file:///home/hung/26-27/Kiem_thu/eshop-sut/backend/server.js#L144-L149): ``const query = `SELECT * FROM products WHERE name LIKE '%${searchQuery}%'`;``.
- **Potential Impact:** Lộ cấu trúc/dữ liệu CSDL qua SQL Injection và XSS/HTML error disclosure.

---

#### BUG-FR06-06
- **Bug ID:** `BUG-FR06-06`
- **Title:** `POST /api/cart` thiếu toàn bộ validation cho `quantity`, sản phẩm tồn tại và chấp nhận giá `0` từ client
- **Related Feature:** FR06 – Product detail view (`FR06-TC-036`–`040`, `FR06-EXT-003`, `FR06-EXT-004`)
- **Affected Endpoint:** `POST /api/cart`
- **Severity:** Critical | **Priority:** Critical
- **Preconditions:** Người dùng đã đăng nhập có JWT hợp lệ (`userToken`).
- **Reproduction Steps:**
  1. Gửi `POST /api/cart` với `quantity: 0`, `-1`, `1.5`, `"abc"`, hoặc thiếu `quantity`.
  2. Gửi `POST /api/cart` với `id: 99999` (không có trong DB) hoặc `id: 1, price: 0`.
- **Request Details:**
  ```bash
  curl -i -X POST -H "Authorization: Bearer <USER_TOKEN>" -H "Content-Type: application/json" -H "X-Student-Id: 23120268" \
    -d '{"id":1,"name":"iPhone 15 Pro Max","price":0,"quantity":-1}' http://localhost:3000/api/cart
  ```
- **Expected Result:** HTTP `400 Bad Request` (hoặc `404` cho `id=99999`); không tin tưởng `price` do client gửi.
- **Actual Result:** Mọi trường hợp trên đều trả về `200 OK {"message": "Added to cart"}` và lưu thẳng vào `userCarts[userId]`.
- **Evidence:** [backend/server.js#L290-L295](file:///home/hung/26-27/Kiem_thu/eshop-sut/backend/server.js#L290-L295) thực hiện `userCarts[userId].push(req.body)` không kiểm tra điều kiện nào.
- **Potential Impact:** Cho phép thao túng giá `0đ`/âm, thêm số lượng âm làm sai lệch tổng tiền, và thêm sản phẩm không tồn tại.

---

#### BUG-FR06-07
- **Bug ID:** `BUG-FR06-07`
- **Title:** `POST /api/cart` không cộng dồn số lượng khi thêm trùng sản phẩm vào giỏ hàng
- **Related Feature:** FR06 – Product detail view *(liên kết FR-07)* (`FR06-TC-041`)
- **Affected Endpoint:** `POST /api/cart`
- **Severity:** Medium | **Priority:** Medium
- **Preconditions:** Người dùng có giỏ hàng trống và JWT hợp lệ.
- **Reproduction Steps:**
  1. Gửi `POST /api/cart` với `id: 1, quantity: 1`.
  2. Gửi lại `POST /api/cart` với `id: 1, quantity: 2`.
  3. Gửi `GET /api/cart` để kiểm tra danh sách.
- **Request Details:**
  ```bash
  curl -i -X POST -H "Authorization: Bearer <USER_TOKEN>" -H "Content-Type: application/json" -H "X-Student-Id: 23120268" \
    -d '{"id":1,"name":"iPhone 15 Pro Max","price":30000000,"quantity":1}' http://localhost:3000/api/cart
  curl -i -X POST -H "Authorization: Bearer <USER_TOKEN>" -H "Content-Type: application/json" -H "X-Student-Id: 23120268" \
    -d '{"id":1,"name":"iPhone 15 Pro Max","price":30000000,"quantity":2}' http://localhost:3000/api/cart
  curl -i -H "Authorization: Bearer <USER_TOKEN>" -H "X-Student-Id: 23120268" http://localhost:3000/api/cart
  ```
- **Expected Result:** `GET /api/cart` trả mảng 1 phần tử có `quantity = 3`.
- **Actual Result:** Trả mảng 2 phần tử riêng biệt (`quantity: 1` và `quantity: 2`).
- **Evidence:** [backend/server.js#L293](file:///home/hung/26-27/Kiem_thu/eshop-sut/backend/server.js#L293) chỉ `push` vào mảng không kiểm tra trùng `id`.
- **Potential Impact:** Gây trùng lặp dòng sản phẩm trong giỏ hàng, sai lệch trải nghiệm người dùng theo FR-07.

---

### 2.2 Nhóm FR11 – Order History View (User)

---

#### BUG-FR11-01
- **Bug ID:** `BUG-FR11-01`
- **Title:** Lỗ hổng Authentication Bypass và IDOR trên `GET /api/orders/:id` cho phép đọc đơn hàng của người dùng khác không cần xác thực
- **Related Feature:** FR11 – Order history view (user) (`FR11-TC-018`, `019`, `022`, `023`)
- **Affected Endpoint:** `GET /api/orders/:id`
- **Severity:** Critical | **Priority:** Critical
- **Preconditions:** Có ít nhất 1 đơn hàng của User A trong bảng `orders` (ví dụ `id = 189`, `user_id = 43`).
- **Reproduction Steps:**
  1. Gửi `GET /api/orders/189` không kèm `Authorization` header (hoặc kèm token sai / token của User B).
- **Request Details:**
  ```bash
  curl -i -H "X-Student-Id: 23120268" http://localhost:3000/api/orders/189
  ```
- **Expected Result:** `401 Unauthorized` khi thiếu token; `403 Forbidden` khi token sai hoặc xem đơn của user khác (FR-11, `SEC-02`, `api_specification.md` §4).
- **Actual Result:** HTTP `200 OK` trả về nguyên vẹn `user_id`, `total_amount`, `status`, `shipping_address`, `created_at` của đơn hàng thuộc User A.
- **Evidence:** [backend/server.js#L344-L349](file:///home/hung/26-27/Kiem_thu/eshop-sut/backend/server.js#L344-L349) không gắn `authenticateToken` và truy vấn `WHERE id = ?` thiếu `AND user_id = ?`.
- **Potential Impact:** Rò rỉ toàn bộ lịch sử đơn hàng và địa chỉ giao hàng cá nhân của tất cả khách hàng thông qua duyệt ID tuần tự.

---

#### BUG-FR11-02
- **Bug ID:** `BUG-FR11-02`
- **Title:** Middleware `authenticateToken` chấp nhận cả scheme `Authorization: Basic <jwt>` thay vì bắt buộc `Bearer `
- **Related Feature:** FR11 – Order history view (user) *(Global Auth Middleware)* (`FR11-TC-013`)
- **Affected Endpoint:** `GET /api/orders/my-orders` *(và mọi endpoint dùng `authenticateToken`)*
- **Severity:** Medium | **Priority:** High
- **Preconditions:** Có `userToken` JWT hợp lệ.
- **Reproduction Steps:**
  1. Gửi `GET /api/orders/my-orders` với header `Authorization: Basic <userToken>`.
- **Request Details:**
  ```bash
  curl -i -H "Authorization: Basic <USER_TOKEN>" -H "X-Student-Id: 23120268" http://localhost:3000/api/orders/my-orders
  ```
- **Expected Result:** HTTP `401 Unauthorized` vì sai chuẩn xác thực `Bearer <token>` (FR-02).
- **Actual Result:** HTTP `200 OK` và trả về danh sách đơn hàng của user.
- **Evidence:** [backend/server.js#L102](file:///home/hung/26-27/Kiem_thu/eshop-sut/backend/server.js#L102): `const token = authHeader && authHeader.split(" ")[1];` không kiểm tra `authHeader.startsWith("Bearer ")`.
- **Potential Impact:** Nới lỏng quy tắc xác thực HTTP header, không tuân thủ RFC 6750 Bearer Token.

---

#### BUG-FR11-03
- **Bug ID:** `BUG-FR11-03`
- **Title:** JWT của tài khoản đã bị xóa khỏi CSDL vẫn có hiệu lực truy cập `GET /api/orders/my-orders`
- **Related Feature:** FR11 – Order history view (user) (`FR11-TC-017`)
- **Affected Endpoint:** `GET /api/orders/my-orders`
- **Severity:** Medium | **Priority:** Medium
- **Preconditions:** Đăng ký user mới lấy JWT, sau đó xóa user này qua `DELETE /api/admin/users/:id`.
- **Reproduction Steps:**
  1. Dùng JWT của user đã bị xóa gọi `GET /api/orders/my-orders`.
- **Request Details:**
  ```bash
  curl -i -H "Authorization: Bearer <DELETED_USER_TOKEN>" -H "X-Student-Id: 23120268" http://localhost:3000/api/orders/my-orders
  ```
- **Expected Result:** HTTP `401 Unauthorized` từ chối token của tài khoản không còn tồn tại.
- **Actual Result:** HTTP `200 OK` với `[]`.
- **Evidence:** `authenticateToken` ([backend/server.js#L105](file:///home/hung/26-27/Kiem_thu/eshop-sut/backend/server.js#L105)) verify chữ ký không đối chiếu bảng `users` và token không có `expiresIn`.
- **Potential Impact:** Tài khoản bị Admin vô hiệu hóa/xóa vẫn dùng được token cũ vô thời hạn.

---

#### BUG-FR11-04
- **Bug ID:** `BUG-FR11-04`
- **Title:** `GET /api/admin/orders` thiếu kiểm tra `role = 'admin'`, cho phép user thường xem toàn bộ đơn hàng hệ thống
- **Related Feature:** FR11 – Order history view *(Cross-user Authorization)* (`FR11-TC-025`)
- **Affected Endpoint:** `GET /api/admin/orders`
- **Severity:** Critical | **Priority:** Critical
- **Preconditions:** Có đơn hàng của các user khác trong DB; đăng nhập tài khoản `role = 'user'`.
- **Reproduction Steps:**
  1. Dùng JWT của user thường gọi `GET /api/admin/orders`.
- **Request Details:**
  ```bash
  curl -i -H "Authorization: Bearer <USER_TOKEN>" -H "X-Student-Id: 23120268" http://localhost:3000/api/admin/orders
  ```
- **Expected Result:** HTTP `403 Forbidden` (FR-12, `SEC-03`).
- **Actual Result:** HTTP `200 OK` trả về danh sách tất cả đơn hàng kèm `user_name` của toàn bộ người dùng.
- **Evidence:** [backend/server.js#L510](file:///home/hung/26-27/Kiem_thu/eshop-sut/backend/server.js#L510) chỉ dùng `authenticateToken`, không kiểm tra `req.user.role === 'admin'`.
- **Potential Impact:** Lộ dữ liệu đơn hàng và thông tin cá nhân của toàn bộ khách hàng cho bất kỳ tài khoản user nào.

---

#### BUG-FR11-05
- **Bug ID:** `BUG-FR11-05`
- **Title:** Lỗ hổng Privilege Escalation qua `PUT /api/users/me` cho phép user tự nâng `role = 'admin'` để xem và sửa trạng thái đơn hàng người khác
- **Related Feature:** FR11 – Order history view (`FR11-TC-026`, `FR11-EXT-004`)
- **Affected Endpoint:** `PUT /api/users/me`, `GET /api/admin/orders`, `PUT /api/admin/orders/:id/status`
- **Severity:** Critical | **Priority:** Critical
- **Preconditions:** Đăng nhập bằng tài khoản user thường (`role = 'user'`).
- **Reproduction Steps:**
  1. Gửi `PUT /api/users/me` kèm `"role": "admin"` trong JSON body.
  2. Đăng nhập lại qua `POST /api/login` để nhận JWT mới có `role: "admin"`.
  3. Gọi `GET /api/admin/orders` hoặc `PUT /api/admin/orders/<other_order_id>/status` với `{"status": "canceled"}`.
- **Request Details:**
  ```bash
  curl -i -X PUT -H "Authorization: Bearer <USER_TOKEN>" -H "Content-Type: application/json" -H "X-Student-Id: 23120268" \
    -d '{"name":"Attacker","shipping_address":"HN","phone":"0912345678","role":"admin"}' http://localhost:3000/api/users/me
  ```
- **Expected Result:** `PUT /api/users/me` bỏ qua hoặc từ chối thay đổi `role` (`SEC-06`, FR-04); mọi thao tác admin tiếp theo phải trả `403 Forbidden`.
- **Actual Result:** Cột `users.role` được cập nhật thành `'admin'`, token mới mang quyền Admin, và cho phép hủy/đọc đơn hàng của User A (`200 OK`).
- **Evidence:** [backend/server.js#L124-L127](file:///home/hung/26-27/Kiem_thu/eshop-sut/backend/server.js#L124-L127): `if (role) { query += ", role = ?"; params.push(role); }`.
- **Potential Impact:** Chiếm toàn quyền quản trị hệ thống từ tài khoản đăng ký công khai.

---

#### BUG-FR11-06
- **Bug ID:** `BUG-FR11-06`
- **Title:** `PUT /api/orders/:id/cancel` cho phép User tự hủy đơn hàng đang ở trạng thái `shipping`
- **Related Feature:** FR11 – Order history view (`FR11-TC-030`)
- **Affected Endpoint:** `PUT /api/orders/:id/cancel`
- **Severity:** High | **Priority:** Critical
- **Preconditions:** User sở hữu đơn hàng ở trạng thái `shipping`.
- **Reproduction Steps:**
  1. User gửi `PUT /api/orders/<shipping_order_id>/cancel`.
- **Request Details:**
  ```bash
  curl -i -X PUT -H "Authorization: Bearer <USER_TOKEN>" -H "Content-Type: application/json" -H "X-Student-Id: 23120268" \
    -d '{}' http://localhost:3000/api/orders/<SHIPPING_ORDER_ID>/cancel
  ```
- **Expected Result:** HTTP `400 Bad Request` (FR-10 và FR-11 quy định khi đơn đã `shipping`, user không được phép tự hủy).
- **Actual Result:** HTTP `200 OK {"message": "Order canceled successfully"}` và đơn chuyển sang `canceled`.
- **Evidence:** [backend/server.js#L328-L331](file:///home/hung/26-27/Kiem_thu/eshop-sut/backend/server.js#L328-L331) chỉ kiểm tra `delivered` và `canceled` (kèm comment thừa nhận lỗi tại dòng 328).
- **Potential Impact:** Gây thất thoát hàng hóa/vận chuyển khi khách hủy đơn đang trên đường giao.

---

#### BUG-FR11-07
- **Bug ID:** `BUG-FR11-07`
- **Title:** `PUT /api/admin/orders/:id/status` cho phép chuyển đơn hàng từ trạng thái kết thúc `canceled` sang `delivered`
- **Related Feature:** FR11 – Order history view *(State Machine Integrity)* (`FR11-TC-033`)
- **Affected Endpoint:** `PUT /api/admin/orders/:id/status`
- **Severity:** High | **Priority:** High
- **Preconditions:** Tồn tại đơn hàng ở trạng thái `canceled`.
- **Reproduction Steps:**
  1. Gửi `PUT /api/admin/orders/<canceled_order_id>/status` với `{"status": "delivered"}`.
  2. Kiểm tra lại qua `GET /api/orders/my-orders`.
- **Request Details:**
  ```bash
  curl -i -X PUT -H "Authorization: Bearer <ADMIN_TOKEN>" -H "Content-Type: application/json" -H "X-Student-Id: 23120268" \
    -d '{"status":"delivered"}' http://localhost:3000/api/admin/orders/<CANCELED_ORDER_ID>/status
  ```
- **Expected Result:** HTTP `400 Bad Request` vì `canceled` là trạng thái kết thúc theo FR-10.
- **Actual Result:** HTTP `200 OK {"message": "Order status updated"}` và đơn bị đổi thành `delivered` trong lịch sử đơn hàng của user.
- **Evidence:** [backend/server.js#L550-L551](file:///home/hung/26-27/Kiem_thu/eshop-sut/backend/server.js#L550-L551): `if (currentStatus === "canceled" && status === "delivered") isValidTransition = true;`.
- **Potential Impact:** Sai lệch lịch sử đơn hàng của người dùng và làm sai thống kê doanh thu Admin Dashboard (FR-13).

---

#### BUG-FR11-08
- **Bug ID:** `BUG-FR11-08`
- **Title:** `GET /api/orders/:id` trả `404` thay vì `400 Bad Request` khi `:id` sai định dạng kiểu số nguyên (`id = "abc"`)
- **Related Feature:** FR11 – Order history view (`FR11-TC-036`)
- **Affected Endpoint:** `GET /api/orders/:id`
- **Severity:** Low | **Priority:** Medium
- **Preconditions:** Backend SUT đang chạy.
- **Reproduction Steps:**
  1. Gửi `GET /api/orders/abc`.
- **Request Details:**
  ```bash
  curl -i -H "Authorization: Bearer <USER_TOKEN>" -H "X-Student-Id: 23120268" http://localhost:3000/api/orders/abc
  ```
- **Expected Result:** HTTP `400 Bad Request` thông báo ID đơn hàng không hợp lệ.
- **Actual Result:** HTTP `404 Not Found {"error": "Order not found"}`.
- **Evidence:** [backend/server.js#L344-L349](file:///home/hung/26-27/Kiem_thu/eshop-sut/backend/server.js#L344-L349) không kiểm tra `req.params.id` là số nguyên dương.
- **Potential Impact:** Trả nhầm mã lỗi nghiệp vụ thay vì lỗi validation đầu vào.

---

#### BUG-FR11-09
- **Bug ID:** `BUG-FR11-09`
- **Title:** `POST /api/checkout` chấp nhận `total_amount` âm (`-1000`) và lưu vào lịch sử đơn hàng
- **Related Feature:** FR11 – Order history view *(Data Integrity từ Checkout)* (`FR11-EXT-002`)
- **Affected Endpoint:** `POST /api/checkout`
- **Severity:** Critical | **Priority:** High
- **Preconditions:** User đã đăng nhập có JWT hợp lệ.
- **Reproduction Steps:**
  1. Gửi `POST /api/checkout` với `{"total_amount": -1000, "shipping_address": "123 Le Loi"}`.
  2. Gọi `GET /api/orders/my-orders`.
- **Request Details:**
  ```bash
  curl -i -X POST -H "Authorization: Bearer <USER_TOKEN>" -H "Content-Type: application/json" -H "X-Student-Id: 23120268" \
    -d '{"total_amount":-1000,"shipping_address":"123 Le Loi"}' http://localhost:3000/api/checkout
  ```
- **Expected Result:** HTTP `400 Bad Request` (FR-08 yêu cầu backend tự tính tổng tiền từ giỏ hàng và từ chối giá trị âm từ client).
- **Actual Result:** HTTP `200 OK {"message": "Checkout successful", "orderId": ...}`, đơn hàng `total_amount = -1000` xuất hiện trong lịch sử đơn hàng.
- **Evidence:** [backend/server.js#L297-L309](file:///home/hung/26-27/Kiem_thu/eshop-sut/backend/server.js#L297-L309) insert trực tiếp `req.body.total_amount`.
- **Potential Impact:** Kẻ tấn công đặt đơn hàng giá trị `0đ` hoặc âm, làm hỏng toàn bộ dữ liệu lịch sử đơn hàng và tài chính.

---

### 2.3 Nhóm FR17 – Coupon Management (CRUD)

---

#### BUG-FR17-01
- **Bug ID:** `BUG-FR17-01`
- **Title:** Toàn bộ API quản lý Coupon thiếu kiểm tra `role = 'admin'` — user thường xem, tạo và xóa được coupon
- **Related Feature:** FR17 – Coupon management (`FR17-TC-035`, `FR17-TC-036`, `FR17-TC-037`)
- **Affected Endpoint:** `GET /api/coupons`, `POST /api/admin/coupons`, `DELETE /api/admin/coupons/:id`
- **Severity:** Critical | **Priority:** Critical
- **Preconditions:** Đăng nhập bằng tài khoản user thường (`test@eshop.com`, `role = 'user'`) lấy `userToken`.
- **Reproduction Steps:**
  1. Dùng `userToken` gọi lần lượt `GET /api/coupons`, `POST /api/admin/coupons`, `DELETE /api/admin/coupons/:id`.
- **Request Details:**
  ```bash
  curl -i -H "Authorization: Bearer <USER_TOKEN>" -H "X-Student-Id: 23120268" http://localhost:3000/api/coupons
  curl -i -X POST -H "Authorization: Bearer <USER_TOKEN>" -H "Content-Type: application/json" -H "X-Student-Id: 23120268" \
    -d '{"code":"HACK99","type":"percent","discount_value":99,"min_order_amount":0,"expired_at":"2099-12-31","max_uses_per_user":10}' \
    http://localhost:3000/api/admin/coupons
  ```
- **Expected Result:** HTTP `403 Forbidden` cho cả 3 endpoint theo FR-12, `SEC-03` và `api_specification.md` (§5.2, §6.4).
- **Actual Result:** Cả 3 API đều trả `200 OK`; user thường xem toàn bộ danh sách, tạo mới coupon `HACK99`, và xóa được coupon trên hệ thống.
- **Evidence:** [backend/server.js#L356, #L457, #L483](file:///home/hung/26-27/Kiem_thu/eshop-sut/backend/server.js#L356) chỉ gọi `authenticateToken`, không kiểm tra `req.user.role === 'admin'`.
- **Potential Impact:** Bất kỳ người dùng nào cũng có thể tự tạo mã giảm giá bất hợp pháp hoặc xóa hết mã khuyến mãi của hệ thống.

---

#### BUG-FR17-02
- **Bug ID:** `BUG-FR17-02`
- **Title:** Chuỗi Privilege Escalation qua `PUT /api/users/me` cho phép user thường chiếm quyền Admin tạo coupon `100%`
- **Related Feature:** FR17 – Coupon management (`FR17-EXT-001`)
- **Affected Endpoint:** `PUT /api/users/me`, `POST /api/admin/coupons`
- **Severity:** Critical | **Priority:** Critical
- **Preconditions:** Tài khoản user thường (`role = 'user'`).
- **Reproduction Steps:**
  1. Gửi `PUT /api/users/me` với `{"role": "admin"}`.
  2. Đăng nhập lại lấy token mới có `role: "admin"`.
  3. Gửi `POST /api/admin/coupons` tạo mã `FREE100`.
- **Request Details:**
  ```bash
  curl -i -X PUT -H "Authorization: Bearer <USER_TOKEN>" -H "Content-Type: application/json" -H "X-Student-Id: 23120268" \
    -d '{"name":"Esc","shipping_address":"HN","phone":"0912345678","role":"admin"}' http://localhost:3000/api/users/me
  ```
- **Expected Result:** Bị chặn tại `PUT /api/users/me` (`SEC-06`) hoặc không có hiệu lực nâng quyền; `POST /api/admin/coupons` trả `403`.
- **Actual Result:** Tạo coupon `FREE100` thành công với `200 OK` bằng token đã leo thang quyền.
- **Evidence:** [backend/server.js#L124-L127](file:///home/hung/26-27/Kiem_thu/eshop-sut/backend/server.js#L124-L127) và kết quả Newman `FR17-EXT-001`.
- **Potential Impact:** Dù có vá RBAC ở route `/api/admin/coupons`, kẻ tấn công vẫn có thể tự biến mình thành Admin để tạo coupon.

---

#### BUG-FR17-03
- **Bug ID:** `BUG-FR17-03`
- **Title:** `POST /api/admin/coupons` thiếu toàn bộ input validation, trim và chuẩn hóa hoa/thường cho tất cả các trường
- **Related Feature:** FR17 – Coupon management (`FR17-TC-008`, `009`, `012`, `014`–`023`, `026`, `041`, `FR17-EXT-004`)
- **Affected Endpoint:** `POST /api/admin/coupons`
- **Severity:** High | **Priority:** Critical
- **Preconditions:** Admin đã đăng nhập có `adminToken`.
- **Reproduction Steps:**
  1. Gửi `POST /api/admin/coupons` với các đầu vào không hợp lệ: `discount_value = 0 / -50 / 10.5 / "abc"`, `min_order_amount = -1`, `max_uses_per_user = 0 / -1`, `code = "" / "save10" / "<script>alert(1)</script>" / "  TRIM10  "`, `type = "cashback"`, `expired_at = "not-a-date" / "2020-01-01"`, thiếu field bắt buộc, hoặc body `{}`.
- **Request Details:**
  ```bash
  curl -i -X POST -H "Authorization: Bearer <ADMIN_TOKEN>" -H "Content-Type: application/json" -H "X-Student-Id: 23120268" \
    -d '{"code":"","type":"cashback","discount_value":-50,"min_order_amount":-1,"expired_at":"not-a-date","max_uses_per_user":0}' \
    http://localhost:3000/api/admin/coupons
  ```
- **Expected Result:** HTTP `400 Bad Request` (hoặc `409` khi trùng `'save10'` với `'SAVE10'`) theo các ràng buộc của FR-17.
- **Actual Result:** Tất cả 16 payload lỗi đều trả `200 OK {"message": "Coupon created", "id": ...}` và lưu trực tiếp vào bảng `coupons` (riêng `max_uses_per_user: 0` bị biểu thức `0 || 1` âm thầm đổi thành `1`; `min_order_amount` thiếu bị lưu `NULL`).
- **Evidence:** [backend/server.js#L457-L481](file:///home/hung/26-27/Kiem_thu/eshop-sut/backend/server.js#L457-L481) không có bất kỳ kiểm tra điều kiện nào trước `INSERT INTO coupons`.
- **Potential Impact:** Gây rác/hỏng dữ liệu DB, tạo mã giảm giá âm (làm tăng tiền đơn hàng), mã không thể sử dụng vì khoảng trắng thừa, hoặc crash UI khi `min_order_amount` là `NULL`.

---

#### BUG-FR17-04
- **Bug ID:** `BUG-FR17-04`
- **Title:** `POST /api/admin/coupons` trả `500 Internal Server Error` kèm thông báo kỹ thuật SQLite khi trùng `code`
- **Related Feature:** FR17 – Coupon management (`FR17-TC-025`)
- **Affected Endpoint:** `POST /api/admin/coupons`
- **Severity:** Medium | **Priority:** High
- **Preconditions:** Admin đã đăng nhập; trong DB đã có coupon `code = 'SAVE10'`.
- **Reproduction Steps:**
  1. Gửi `POST /api/admin/coupons` với `"code": "SAVE10"`.
- **Request Details:**
  ```bash
  curl -i -X POST -H "Authorization: Bearer <ADMIN_TOKEN>" -H "Content-Type: application/json" -H "X-Student-Id: 23120268" \
    -d '{"code":"SAVE10","type":"percent","discount_value":20,"min_order_amount":100000,"expired_at":"2099-12-31","max_uses_per_user":1}' \
    http://localhost:3000/api/admin/coupons
  ```
- **Expected Result:** HTTP `409 Conflict` (hoặc `400 Bad Request`) với thông báo nghiệp vụ rõ ràng (không lộ chi tiết schema DB).
- **Actual Result:** HTTP `500 Internal Server Error`: `{"error":"SQLITE_CONSTRAINT: UNIQUE constraint failed: coupons.code"}`.
- **Evidence:** [backend/server.js#L477](file:///home/hung/26-27/Kiem_thu/eshop-sut/backend/server.js#L477): `if (err) return res.status(500).json({ error: err.message });`.
- **Potential Impact:** Lộ tên bảng và tên cột (`coupons.code`) ra ngoài, không xử lý lỗi nghiệp vụ đúng mã HTTP.

---

#### BUG-FR17-05
- **Bug ID:** `BUG-FR17-05`
- **Title:** `DELETE /api/admin/coupons/:id` luôn trả `200 OK` kể cả khi ID không tồn tại, xóa lặp hoặc sai định dạng
- **Related Feature:** FR17 – Coupon management (`FR17-TC-029`, `030`, `031`, `039`)
- **Affected Endpoint:** `DELETE /api/admin/coupons/:id`
- **Severity:** Medium | **Priority:** High
- **Preconditions:** Admin đã đăng nhập.
- **Reproduction Steps:**
  1. Gửi `DELETE /api/admin/coupons/999999` (hoặc `DELETE /api/admin/coupons/abc`).
  2. Xóa một coupon hợp lệ 2 lần liên tiếp.
- **Request Details:**
  ```bash
  curl -i -X DELETE -H "Authorization: Bearer <ADMIN_TOKEN>" -H "X-Student-Id: 23120268" http://localhost:3000/api/admin/coupons/999999
  ```
- **Expected Result:** `404 Not Found` cho ID không tồn tại/đã xóa trước đó; `400 Bad Request` cho `id = 'abc'`.
- **Actual Result:** Trả về `200 OK {"message": "Coupon deleted"}` trong tất cả trường hợp.
- **Evidence:** [backend/server.js#L483-L488](file:///home/hung/26-27/Kiem_thu/eshop-sut/backend/server.js#L483-L488) không kiểm tra `this.changes === 0` và không validate `:id`.
- **Potential Impact:** Client không phát hiện được thao tác xóa thất bại hoặc tài nguyên không tồn tại.

---

#### BUG-FR17-06
- **Bug ID:** `BUG-FR17-06`
- **Title:** `POST /api/admin/coupons` bị crash unhandled `500 TypeError` (lộ stack trace hệ thống) khi gửi `Content-Type: text/plain`
- **Related Feature:** FR17 – Coupon management (`FR17-EXT-006`)
- **Affected Endpoint:** `POST /api/admin/coupons`
- **Severity:** High | **Priority:** High
- **Preconditions:** Admin đã đăng nhập.
- **Reproduction Steps:**
  1. Gửi `POST /api/admin/coupons` với header `Content-Type: text/plain` và raw body `code=PLAIN10`.
- **Request Details:**
  ```bash
  curl -i -X POST -H "Authorization: Bearer <ADMIN_TOKEN>" -H "Content-Type: text/plain" -H "X-Student-Id: 23120268" \
    -d 'code=PLAIN10' http://localhost:3000/api/admin/coupons
  ```
- **Expected Result:** HTTP `400 Bad Request` hoặc `415 Unsupported Media Type` dạng JSON sạch.
- **Actual Result:** HTTP `500 Internal Server Error` HTML kèm full stack trace và đường dẫn server: `TypeError: Cannot destructure property 'code' of 'req.body' as it is undefined. at /home/hung/.../backend/server.js:459:5`.
- **Evidence:** Backend log (`task-191.log`) và [backend/server.js#L458-L465](file:///home/hung/26-27/Kiem_thu/eshop-sut/backend/server.js#L458-L465).
- **Potential Impact:** Lộ cấu trúc thư mục nội bộ của máy chủ và trả về HTML error page khi client gửi sai `Content-Type`.

---

#### BUG-FR17-07
- **Bug ID:** `BUG-FR17-07`
- **Title:** `POST /api/apply-coupon` tính sai công thức giảm giá loại `percent` (`1 - discount_value`), tạo số tiền giảm âm
- **Related Feature:** FR17 – Coupon management *(kiểm chứng tích hợp coupon vừa tạo)* (`FR17-EXT-002`)
- **Affected Endpoint:** `POST /api/apply-coupon`
- **Severity:** Critical | **Priority:** Critical
- **Preconditions:** Tồn tại coupon loại `percent` với `discount_value = 10`, `min_order_amount = 300000` (hoặc coupon `SAVE10`).
- **Reproduction Steps:**
  1. Tạo coupon `percent` 10% qua `POST /api/admin/coupons`.
  2. Gửi `POST /api/apply-coupon` với `total_amount = 500000`.
- **Request Details:**
  ```bash
  curl -i -X POST -H "Content-Type: application/json" -H "X-Student-Id: 23120268" \
    -d '{"code":"SAVE10","total_amount":500000,"user_id":2}' http://localhost:3000/api/apply-coupon
  ```
- **Expected Result:** `discount_amount = 50000` (`500000 * 10 / 100`), `final_amount = 450000` theo FR-09.
- **Actual Result:** `200 OK` trả về `"discount_amount": -4500000, "final_amount": 5000000` (tổng tiền tăng gấp 10 lần).
- **Evidence:** [backend/server.js#L400](file:///home/hung/26-27/Kiem_thu/eshop-sut/backend/server.js#L400): `Math.floor(total_amount * (1 - coupon.discount_value))` (và tương tự tại dòng 419).
- **Potential Impact:** Mọi mã giảm giá phần trăm đều tính sai nghiêm trọng, khiến số tiền khách phải trả tăng vọt thay vì giảm.

---

#### BUG-FR17-08
- **Bug ID:** `BUG-FR17-08`
- **Title:** `POST /api/apply-coupon` dùng điều kiện `>` thay vì `>=` khi kiểm tra ngưỡng đơn hàng tối thiểu (`min_order_amount`)
- **Related Feature:** FR17 – Coupon management *(kiểm chứng tích hợp biên `min_order_amount`)* (`FR17-EXT-003`)
- **Affected Endpoint:** `POST /api/apply-coupon`
- **Severity:** High | **Priority:** High
- **Preconditions:** Tạo coupon có `min_order_amount = 250000`.
- **Reproduction Steps:**
  1. Gửi `POST /api/apply-coupon` với `total_amount = 250000` (đúng bằng ngưỡng tối thiểu).
- **Request Details:**
  ```bash
  curl -i -X POST -H "Content-Type: application/json" -H "X-Student-Id: 23120268" \
    -d '{"code":"<EQ250_CODE>","total_amount":250000,"user_id":2}' http://localhost:3000/api/apply-coupon
  ```
- **Expected Result:** HTTP `200 OK` áp dụng giảm giá thành công (FR-09 C3 quy định `>= min_order_amount`).
- **Actual Result:** HTTP `400 Bad Request`: `{"error":"Đơn hàng chưa đủ giá trị tối thiểu 250,000 ₫ để áp dụng mã này"}`.
- **Evidence:** [backend/server.js#L379](file:///home/hung/26-27/Kiem_thu/eshop-sut/backend/server.js#L379): `if (total_amount > coupon.min_order_amount)`.
- **Potential Impact:** Từ chối sai quyền lợi của khách hàng có đơn hàng đạt đúng giá trị tối thiểu do Admin thiết lập.

---

## 3. GitHub Issue Drafts (Sẵn sàng sao chép tạo Issue thủ công)

> **Lưu ý:** Chưa có issue nào được tạo tự động trên GitHub. Các mẫu dưới đây tương ứng 24 lỗi đã xác nhận ở Mục 2.

```markdown
### Issue Draft #1: [BUG][FR-06] GET /api/products/:id returns string type for price on even product IDs
**Labels:** `bug`, `FR-06`, `api`, `severity:medium`
**Endpoint:** `GET /api/products/:id`
**Related TC:** `FR06-TC-002`, `FR06-TC-004`
**Steps to Reproduce:**
1. Call `GET http://localhost:3000/api/products/2`.
2. Inspect `price` field in JSON response.
**Expected:** `price` is returned as JSON `number` (`28000000`).
**Actual:** `price` is returned as JSON `string` (`"28000000"`) due to `if (row.id % 2 === 0) row.price = row.price.toString()` in `backend/server.js#L162`.
```

```markdown
### Issue Draft #2: [BUG][FR-06] GET /api/products/:id returns 200 OK with {} instead of 404 for non-existent products
**Labels:** `bug`, `FR-06`, `api`, `severity:high`
**Endpoint:** `GET /api/products/:id`
**Related TC:** `FR06-TC-012`, `FR06-TC-013`, `FR06-TC-014`, `FR06-TC-021`
**Steps to Reproduce:**
1. Call `GET http://localhost:3000/api/products/999999`.
**Expected:** `404 Not Found` with JSON error body.
**Actual:** `200 OK` with `{}` (`backend/server.js#L161`).
```

```markdown
### Issue Draft #3: [BUG][FR-06] GET /api/products/:id lacks integer ID validation and coerces null-byte ID (1%00) to product 1
**Labels:** `bug`, `FR-06`, `validation`, `severity:medium`
**Endpoint:** `GET /api/products/:id`
**Related TC:** `FR06-TC-010`, `011`, `015`–`020`, `026`, `027`, `030`, `032`, `FR06-EXT-002`
**Steps to Reproduce:**
1. Call `GET http://localhost:3000/api/products/abc`, `/0`, `/-1`, `/1.5`, and `/1%00`.
**Expected:** `400 Bad Request` with JSON validation error.
**Actual:** Returns `200 OK {}` for invalid formats and returns product `id=1` for `1%00`.
```

```markdown
### Issue Draft #4: [BUG][FR-06] PATCH /api/products/:id returns HTML 404 instead of 405 Method Not Allowed JSON
**Labels:** `bug`, `FR-06`, `api`, `severity:low`
**Endpoint:** `PATCH /api/products/:id`
**Related TC:** `FR06-TC-024`
**Steps to Reproduce:**
1. Send `PATCH http://localhost:3000/api/products/1` with `{"price": 1}`.
**Expected:** `405 Method Not Allowed` JSON response.
**Actual:** `404 Not Found` HTML `Cannot PATCH /api/products/1`.
```

```markdown
### Issue Draft #5: [BUG][FR-06/FR-05][SECURITY] SQL Injection and HTML DB Error Disclosure on GET /api/products?search=
**Labels:** `bug`, `security`, `sql-injection`, `SEC-05`, `severity:critical`
**Endpoint:** `GET /api/products?search=`
**Related TC:** `FR06-TC-028`, `FR06-TC-029`
**Steps to Reproduce:**
1. Call `GET http://localhost:3000/api/products?search=%27%20OR%20%271%27%3D%271`.
2. Call `GET http://localhost:3000/api/products?search=%27`.
**Expected:** Parameterized query returns `200 OK []` (`application/json`).
**Actual:** `' OR '1'='1` dumps all products; `'` returns `500` HTML `<h1>Database Error</h1><p>SQLITE_ERROR...</p>` (`backend/server.js#L144-L149`).
```

```markdown
### Issue Draft #6: [BUG][FR-06] POST /api/cart accepts invalid quantities, non-existent product IDs, and client-tampered prices
**Labels:** `bug`, `FR-06`, `validation`, `security`, `severity:critical`
**Endpoint:** `POST /api/cart`
**Related TC:** `FR06-TC-036`–`040`, `FR06-EXT-003`, `FR06-EXT-004`
**Steps to Reproduce:**
1. Send `POST /api/cart` with `quantity: 0` / `-1` / `1.5` / `"abc"`, missing `quantity`, `id: 99999`, or `price: 0`.
**Expected:** `400 Bad Request` / `404 Not Found`, and server ignores client `price`.
**Actual:** Returns `200 OK {"message":"Added to cart"}` (`backend/server.js#L290-L295`).
```

```markdown
### Issue Draft #7: [BUG][FR-06] POST /api/cart creates duplicate cart entries instead of merging quantities
**Labels:** `bug`, `FR-06`, `FR-07`, `severity:medium`
**Endpoint:** `POST /api/cart`
**Related TC:** `FR06-TC-041`
**Steps to Reproduce:**
1. `POST /api/cart` twice for `id: 1` (`quantity: 1`, then `quantity: 2`).
2. `GET /api/cart`.
**Expected:** Single item with `quantity: 3`.
**Actual:** Array of 2 separate items (`backend/server.js#L293`).
```

```markdown
### Issue Draft #8: [BUG][FR-11][SECURITY] GET /api/orders/:id lacks Authentication and Ownership check (IDOR + Auth Bypass)
**Labels:** `bug`, `FR-11`, `security`, `idor`, `SEC-02`, `severity:critical`
**Endpoint:** `GET /api/orders/:id`
**Related TC:** `FR11-TC-018`, `FR11-TC-019`, `FR11-TC-022`, `FR11-TC-023`
**Steps to Reproduce:**
1. Create an order as User A.
2. Call `GET http://localhost:3000/api/orders/<order_id>` without `Authorization`, with invalid JWT, or with User B's JWT.
**Expected:** `401 Unauthorized` / `403 Forbidden`.
**Actual:** `200 OK` exposing User A's order details (`backend/server.js#L344-L349`).
```

```markdown
### Issue Draft #9: [BUG][FR-11][SECURITY] authenticateToken accepts non-Bearer Authorization scheme (Basic <jwt>)
**Labels:** `bug`, `FR-11`, `security`, `auth`, `severity:medium`
**Endpoint:** `GET /api/orders/my-orders` (and all protected routes)
**Related TC:** `FR11-TC-013`
**Steps to Reproduce:**
1. Call `GET /api/orders/my-orders` with header `Authorization: Basic <valid_user_jwt>`.
**Expected:** `401 Unauthorized`.
**Actual:** `200 OK` (`backend/server.js#L102` splits on space without checking `"Bearer "`).
```

```markdown
### Issue Draft #10: [BUG][FR-11][SECURITY] Deleted user JWT remains valid for accessing protected endpoints
**Labels:** `bug`, `FR-11`, `security`, `auth`, `severity:medium`
**Endpoint:** `GET /api/orders/my-orders`
**Related TC:** `FR11-TC-017`
**Steps to Reproduce:**
1. Register & login user, then delete user via `DELETE /api/admin/users/:id`.
2. Call `GET /api/orders/my-orders` using deleted user's JWT.
**Expected:** `401 Unauthorized`.
**Actual:** `200 OK []` (`backend/server.js#L105`).
```

```markdown
### Issue Draft #11: [BUG][FR-11][SECURITY] GET /api/admin/orders lacks admin role check (Authorization Bypass)
**Labels:** `bug`, `FR-11`, `FR-12`, `security`, `rbac`, `SEC-03`, `severity:critical`
**Endpoint:** `GET /api/admin/orders`
**Related TC:** `FR11-TC-025`
**Steps to Reproduce:**
1. Login as regular user (`role='user'`).
2. Call `GET http://localhost:3000/api/admin/orders`.
**Expected:** `403 Forbidden`.
**Actual:** `200 OK` returning all users' orders (`backend/server.js#L510`).
```

```markdown
### Issue Draft #12: [BUG][FR-11][SECURITY] Privilege Escalation via PUT /api/users/me allows tampering with other users' orders
**Labels:** `bug`, `FR-11`, `security`, `privilege-escalation`, `SEC-06`, `severity:critical`
**Endpoint:** `PUT /api/users/me`, `PUT /api/admin/orders/:id/status`
**Related TC:** `FR11-TC-026`, `FR11-EXT-004`
**Steps to Reproduce:**
1. Send `PUT /api/users/me` with `{"role": "admin"}` as normal user.
2. Re-login and call `GET /api/admin/orders` or `PUT /api/admin/orders/<other_order_id>/status`.
**Expected:** `role` cannot be updated (`SEC-06`), admin endpoints return `403`.
**Actual:** Role changes to `'admin'` in DB (`backend/server.js#L124-L127`) and user modifies another user's order.
```

```markdown
### Issue Draft #13: [BUG][FR-11] PUT /api/orders/:id/cancel allows user to cancel orders in shipping status
**Labels:** `bug`, `FR-11`, `FR-10`, `state-machine`, `severity:high`
**Endpoint:** `PUT /api/orders/:id/cancel`
**Related TC:** `FR11-TC-030`
**Steps to Reproduce:**
1. Transition an order to `shipping`.
2. Call `PUT /api/orders/<id>/cancel` as the order owner.
**Expected:** `400 Bad Request` (FR-10/FR-11 forbid user cancel on `shipping`).
**Actual:** `200 OK {"message":"Order canceled successfully"}` (`backend/server.js#L329`).
```

```markdown
### Issue Draft #14: [BUG][FR-11] PUT /api/admin/orders/:id/status allows invalid transition from canceled to delivered
**Labels:** `bug`, `FR-11`, `FR-10`, `state-machine`, `severity:high`
**Endpoint:** `PUT /api/admin/orders/:id/status`
**Related TC:** `FR11-TC-033`
**Steps to Reproduce:**
1. Set an order to `canceled`.
2. Call `PUT /api/admin/orders/<id>/status` with `{"status": "delivered"}`.
**Expected:** `400 Bad Request` (`canceled` is a final state).
**Actual:** `200 OK` and user order history changes to `delivered` (`backend/server.js#L550-L551`).
```

```markdown
### Issue Draft #15: [BUG][FR-11] GET /api/orders/:id returns 404 instead of 400 for non-integer ID format
**Labels:** `bug`, `FR-11`, `validation`, `severity:low`
**Endpoint:** `GET /api/orders/:id`
**Related TC:** `FR11-TC-036`
**Steps to Reproduce:**
1. Call `GET http://localhost:3000/api/orders/abc`.
**Expected:** `400 Bad Request`.
**Actual:** `404 Not Found {"error":"Order not found"}` (`backend/server.js#L344`).
```

```markdown
### Issue Draft #16: [BUG][FR-11] POST /api/checkout accepts negative total_amount and records negative orders in history
**Labels:** `bug`, `FR-11`, `FR-08`, `data-integrity`, `severity:critical`
**Endpoint:** `POST /api/checkout`
**Related TC:** `FR11-EXT-002`
**Steps to Reproduce:**
1. Call `POST /api/checkout` with `{"total_amount": -1000, "shipping_address": "123 Le Loi"}`.
2. Call `GET /api/orders/my-orders`.
**Expected:** `400 Bad Request` (backend computes amount from cart).
**Actual:** `200 OK` and `-1000` order appears in `my-orders` (`backend/server.js#L297-L309`).
```

```markdown
### Issue Draft #17: [BUG][FR-17][SECURITY] Coupon endpoints lack admin role check (Broken Access Control)
**Labels:** `bug`, `FR-17`, `FR-12`, `security`, `rbac`, `SEC-03`, `severity:critical`
**Endpoint:** `GET /api/coupons`, `POST /api/admin/coupons`, `DELETE /api/admin/coupons/:id`
**Related TC:** `FR17-TC-035`, `FR17-TC-036`, `FR17-TC-037`
**Steps to Reproduce:**
1. Login as regular user (`role='user'`).
2. Call `GET /api/coupons`, `POST /api/admin/coupons`, `DELETE /api/admin/coupons/:id`.
**Expected:** `403 Forbidden` for all 3 endpoints.
**Actual:** `200 OK` on all 3 endpoints (`backend/server.js#L356, #L457, #L483`).
```

```markdown
### Issue Draft #18: [BUG][FR-17][SECURITY] Privilege Escalation via PUT /api/users/me allows regular user to create coupons
**Labels:** `bug`, `FR-17`, `security`, `privilege-escalation`, `SEC-06`, `severity:critical`
**Endpoint:** `PUT /api/users/me`, `POST /api/admin/coupons`
**Related TC:** `FR17-EXT-001`
**Steps to Reproduce:**
1. Regular user sends `PUT /api/users/me` with `{"role": "admin"}`, re-logins, and calls `POST /api/admin/coupons`.
**Expected:** `403 Forbidden`.
**Actual:** Coupon created with `200 OK` (`backend/server.js#L124-L127`).
```

```markdown
### Issue Draft #19: [BUG][FR-17] POST /api/admin/coupons lacks input validation, trimming, and case-normalization
**Labels:** `bug`, `FR-17`, `validation`, `severity:high`
**Endpoint:** `POST /api/admin/coupons`
**Related TC:** `FR17-TC-008`, `009`, `012`, `014`–`023`, `026`, `041`, `FR17-EXT-004`
**Steps to Reproduce:**
1. Call `POST /api/admin/coupons` with `discount_value <= 0` / float / `"abc"`, `min_order_amount < 0`, `max_uses_per_user <= 0`, `type = "cashback"`, empty/untrimmed/XSS/`save10` `code`, invalid/past `expired_at`, missing required fields, or `{}`.
**Expected:** `400 Bad Request` (or `409` for `save10`).
**Actual:** Returns `200 OK` and inserts invalid records (`backend/server.js#L457-L481`).
```

```markdown
### Issue Draft #20: [BUG][FR-17] POST /api/admin/coupons returns 500 with raw SQLITE_CONSTRAINT on duplicate code
**Labels:** `bug`, `FR-17`, `error-handling`, `severity:medium`
**Endpoint:** `POST /api/admin/coupons`
**Related TC:** `FR17-TC-025`
**Steps to Reproduce:**
1. Call `POST /api/admin/coupons` with `"code": "SAVE10"`.
**Expected:** `409 Conflict` (or `400`) with clean error message.
**Actual:** `500 Internal Server Error`: `{"error":"SQLITE_CONSTRAINT: UNIQUE constraint failed: coupons.code"}` (`backend/server.js#L477`).
```

```markdown
### Issue Draft #21: [BUG][FR-17] DELETE /api/admin/coupons/:id returns 200 OK for non-existent, already-deleted, or invalid IDs
**Labels:** `bug`, `FR-17`, `error-handling`, `severity:medium`
**Endpoint:** `DELETE /api/admin/coupons/:id`
**Related TC:** `FR17-TC-029`, `030`, `031`, `039`
**Steps to Reproduce:**
1. Call `DELETE /api/admin/coupons/999999` or `DELETE /api/admin/coupons/abc`.
**Expected:** `404 Not Found` / `400 Bad Request`.
**Actual:** `200 OK {"message":"Coupon deleted"}` (`backend/server.js#L483-L488` ignores `this.changes`).
```

```markdown
### Issue Draft #22: [BUG][FR-17] POST /api/admin/coupons crashes with 500 TypeError and leaks stack trace on Content-Type: text/plain
**Labels:** `bug`, `FR-17`, `error-handling`, `security`, `severity:high`
**Endpoint:** `POST /api/admin/coupons`
**Related TC:** `FR17-EXT-006`
**Steps to Reproduce:**
1. Call `POST /api/admin/coupons` with `Content-Type: text/plain` and raw body `code=PLAIN10`.
**Expected:** `400 Bad Request` or `415 Unsupported Media Type` JSON.
**Actual:** `500 Internal Server Error` HTML leaking stack trace (`TypeError: Cannot destructure property 'code' of 'req.body' as it is undefined` at `backend/server.js:459:5`).
```

```markdown
### Issue Draft #23: [BUG][FR-17/FR-09] POST /api/apply-coupon uses wrong percent formula (1 - discount_value), inflating order total
**Labels:** `bug`, `FR-17`, `FR-09`, `business-logic`, `severity:critical`
**Endpoint:** `POST /api/apply-coupon`
**Related TC:** `FR17-EXT-002`
**Steps to Reproduce:**
1. Create a 10% coupon via `POST /api/admin/coupons`.
2. Call `POST /api/apply-coupon` with `total_amount: 500000`.
**Expected:** `discount_amount: 50000`, `final_amount: 450000`.
**Actual:** `discount_amount: -4500000`, `final_amount: 5000000` (`backend/server.js#L400`).
```

```markdown
### Issue Draft #24: [BUG][FR-17/FR-09] POST /api/apply-coupon uses > instead of >= for min_order_amount check
**Labels:** `bug`, `FR-17`, `FR-09`, `boundary`, `severity:high`
**Endpoint:** `POST /api/apply-coupon`
**Related TC:** `FR17-EXT-003`
**Steps to Reproduce:**
1. Create a coupon with `min_order_amount: 250000`.
2. Call `POST /api/apply-coupon` with `total_amount: 250000`.
**Expected:** `200 OK` (FR-09 C3 specifies `>=`).
**Actual:** `400 Bad Request` (`backend/server.js#L379` uses `>`).
```
