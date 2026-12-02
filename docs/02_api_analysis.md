# Phân tích Chi tiết API & Bảo mật (HW06 – API Testing)

> **Hệ thống (SUT):** EShop (`http://localhost:3000`)
> **Phạm vi Features được chọn:**
> - **FR-06:** Product detail view (Pool A)
> - **FR-11:** Order history view (user) (Pool B)
> - **FR-17:** Coupon management (CRUD) (Pool C)
>
> **Nguồn đối chiếu thực tế:**
> - Đặc tả API: [api_specification.md](file:///home/hung/26-27/Kiem_thu/eshop-sut/api_specification.md)
> - Đặc tả Yêu cầu (SRS v2.0): [README.md](file:///home/hung/26-27/Kiem_thu/eshop-sut/README.md)
> - Source code Backend & DB: [backend/server.js](file:///home/hung/26-27/Kiem_thu/eshop-sut/backend/server.js), [backend/database.js](file:///home/hung/26-27/Kiem_thu/eshop-sut/backend/database.js)
> - Source code Frontend tham chiếu hành vi gọi API: [ProductDetail.jsx](file:///home/hung/26-27/Kiem_thu/eshop-sut/frontend-web/src/pages/ProductDetail.jsx), [Profile.jsx](file:///home/hung/26-27/Kiem_thu/eshop-sut/frontend-web/src/pages/Profile.jsx), [Checkout.jsx](file:///home/hung/26-27/Kiem_thu/eshop-sut/frontend-web/src/pages/Checkout.jsx), [frontend-admin/src/App.jsx](file:///home/hung/26-27/Kiem_thu/eshop-sut/frontend-admin/src/App.jsx), [frontend-mobile/App.js](file:///home/hung/26-27/Kiem_thu/eshop-sut/frontend-mobile/App.js)

---

## 1. API Inventory Tổng hợp (3 Features & Dependencies)

> **Quy ước ký hiệu trong bảng:**
> - **Spec:** Yêu cầu theo `api_specification.md` / `README.md`.
> - **Impl:** Trạng thái thực thi thực tế trong `backend/server.js`.

| Feature | Endpoint | Method | Authentication | Authorization | Purpose |
| --- | --- | --- | --- | --- | --- |
| **FR-06** *(Chính)* | `/api/products/:id` | `GET` | Không yêu cầu (Public) | Public | Lấy thông tin chi tiết của một sản phẩm theo `id` (`server.js#L159-L165`) |
| **FR-06** *(Liên quan)* | `/api/products` | `GET` | Không yêu cầu (Public) | Public | Lấy danh sách sản phẩm / tìm kiếm theo `?search=` để lấy danh mục/ID (`server.js#L141-L157`) |
| **FR-06** *(Liên quan)* | `/api/categories` | `GET` | Không yêu cầu (Public) | Public | Lấy danh sách danh mục sản phẩm để ánh xạ `category_id` (`server.js#L243-L247`) |
| **FR-06** *(Liên quan)* | `/api/cart` | `POST` | JWT (`Bearer <token>`) | Authenticated User (`req.user.id`) | Thêm sản phẩm với số lượng từ trang chi tiết vào giỏ hàng in-memory (`server.js#L290-L295`) |
| **FR-11** *(Chính)* | `/api/orders/my-orders` | `GET` | JWT (`Bearer <token>`) | Authenticated User (chỉ đơn của `req.user.id`) | Lấy danh sách lịch sử đơn hàng của user đang đăng nhập (`server.js#L311-L319`) |
| **FR-11** *(Chính)* | `/api/orders/:id` | `GET` | **Spec:** JWT / **Impl:** **Không kiểm tra** | **Spec:** Chủ sở hữu đơn hàng / **Impl:** **Public (IDOR)** | Lấy chi tiết một đơn hàng theo `id` (`server.js#L344-L349`) |
| **FR-11** *(Liên quan)* | `/api/orders/:id/cancel` | `PUT` | JWT (`Bearer <token>`) | Chủ sở hữu đơn hàng (`id` & `user_id = req.user.id`) | User hủy đơn hàng từ màn hình lịch sử đơn hàng (`server.js#L321-L342`) |
| **FR-11** *(Hỗ trợ data)* | `/api/checkout` | `POST` | JWT (`Bearer <token>`) | Authenticated User (`req.user.id`) | Tạo đơn hàng mới (`status='pending'`) phục vụ test FR-11 (`server.js#L297-L309`) |
| **FR-11** *(Hỗ trợ data)* | `/api/admin/orders` | `GET` | JWT (`Bearer <token>`) | **Spec:** Admin / **Impl:** Bất kỳ user nào có JWT | Lấy toàn bộ đơn hàng hệ thống — dùng đối chiếu rò rỉ/RBAC (`server.js#L510-L523`) |
| **FR-11** *(Hỗ trợ data)* | `/api/admin/orders/:id/status` | `PUT` | JWT (`Bearer <token>`) | **Spec:** Admin / **Impl:** Bất kỳ user nào có JWT | Chuyển trạng thái đơn hàng phục vụ test FR-11 (`server.js#L525-L568`) |
| **FR-17** *(Chính - R)* | `/api/coupons` | `GET` | JWT (`Bearer <token>`) | **Spec:** Admin (`role='admin'`) / **Impl:** Bất kỳ user nào có JWT | Lấy toàn bộ danh sách mã giảm giá (`server.js#L356-L360`) |
| **FR-17** *(Chính - C)* | `/api/admin/coupons` | `POST` | JWT (`Bearer <token>`) | **Spec:** Admin (`role='admin'`) / **Impl:** Bất kỳ user nào có JWT | Tạo mới mã giảm giá (`server.js#L457-L481`) |
| **FR-17** *(Chính - D)* | `/api/admin/coupons/:id` | `DELETE` | JWT (`Bearer <token>`) | **Spec:** Admin (`role='admin'`) / **Impl:** Bất kỳ user nào có JWT | Xóa mã giảm giá theo `id` (`server.js#L483-L488`) |
| **FR-17** *(Chính - U)* | *(Không tồn tại)* | `PUT`/`PATCH` | N/A | N/A | **Không có API Update Coupon** trong cả `api_specification.md` và `server.js` |
| **FR-17** *(Liên quan)* | `/api/apply-coupon` | `POST` | **Spec:** JWT (C4) / **Impl:** Không kiểm tra | Public (`user_id` trong body) | Kiểm tra logic hiệu lực coupon sau khi CRUD (`server.js#L363-L441`) |
| **FR-17** *(Liên quan)* | `/api/coupon-usage` | `POST` | JWT (`Bearer <token>`) | Authenticated User (`req.user.id`) | Ghi nhận lượt sử dụng coupon vào `coupon_usage` (`server.js#L444-L454`) |
| **Auth Dependency** | `/api/login` | `POST` | Không yêu cầu (Public) | Public | Đăng nhập lấy JWT token cho `user` / `admin` (`server.js#L32-L66`) |
| **Auth Dependency** | `/api/register` | `POST` | Không yêu cầu (Public) | Public | Đăng ký user phụ phục vụ test IDOR / tránh lockout (`server.js#L20-L30`) |
| **Auth Dependency** | `/api/users/me` | `PUT` | JWT (`Bearer <token>`) | Authenticated User (`req.user.id`) | Liên quan SEC-06: cho phép tự nâng `role` thành `admin` (`server.js#L118-L135`) |

---

## 2. Phân tích chi tiết từng Feature

### 2.1 FR-06 – Product detail view (Pool A)

#### A. Danh sách Endpoints & Thông số kỹ thuật

##### 1) `GET /api/products/:id` *(Endpoint chính)*
- **HTTP Method:** `GET` ([server.js#L159-L165](file:///home/hung/26-27/Kiem_thu/eshop-sut/backend/server.js#L159-L165), [api_specification.md#L84-L85](file:///home/hung/26-27/Kiem_thu/eshop-sut/api_specification.md#L84-L85))
- **Path Parameters:**
  - `id` (required): Mã sản phẩm (`products.id`, trong DB là `INTEGER PRIMARY KEY AUTOINCREMENT`). Express không ép kiểu `id`, truyền trực tiếp `req.params.id` dưới dạng chuỗi vào parameterized query.
- **Query Parameters:** Không có.
- **Request Headers:** Không yêu cầu (tùy chọn `Accept: application/json`).
- **Request Body:** Không có.
- **Authentication Requirements:** Không yêu cầu (Public endpoint).
- **Authorization Requirements:** Không yêu cầu (mọi client đều truy cập được).
- **Expected HTTP Status Codes:**
  - *Theo chuẩn REST / kỳ vọng hợp lý:* `200 OK` (tìm thấy sản phẩm), `404 Not Found` (không tìm thấy `id`), `400 Bad Request` (`id` sai định dạng số nguyên dương).
  - *Thực tế Implementation:* Luôn trả về `200 OK` ngay cả khi không tìm thấy (`!row` → `res.status(200).json({})`, dòng 161). Không có mã `400`, `404`, hay `500` (vì không xử lý `err`).
- **Response Schema:**
  - Khi tồn tại (`row` found):
    ```json
    {
      "id": 1,
      "name": "iPhone 15 Pro Max",
      "price": 30000000,
      "description": "Điện thoại cao cấp của Apple",
      "imageUrl": "https://placehold.co/300x300/png?text=iPhone+15",
      "category_id": 1
    }
    ```
    **Lưu ý kiểu dữ liệu thực tế:** Khi `row.id % 2 === 0` (ví dụ `id = 2`, `4`), backend thực hiện `row.price = row.price.toString()` nên `price` trả về là **`string`** (`"28000000"`), còn `id` lẻ trả về **`number`** (`30000000`).
  - Khi không tồn tại (`!row`): Trả về `{}` (HTTP `200`).
- **Database Interactions:**
  - `db.get("SELECT * FROM products WHERE id = ?", [req.params.id], ...)` — sử dụng Parameterized Query trên bảng `products` ([database.js#L64-L71](file:///home/hung/26-27/Kiem_thu/eshop-sut/backend/database.js#L64-L71)).
- **Error Handling:**
  - Callback `(err, row)` bỏ qua tham số `err` (nếu có lỗi DB sẽ throw hoặc đọc thuộc tính của `undefined`).
  - Không có validate `id` đầu vào (nếu gửi `abc`, `-1`, `0`, `999999`, SQLite trả `row = undefined` → HTTP `200 {}`).
- **Security Requirements liên quan:** `SEC-04` (dữ liệu `name`, `description`, `imageUrl` trả về cho client), `SEC-05` (Parameterized Query).

##### 2) Các Endpoints liên quan trong luồng FR-06
- **`GET /api/products`** ([server.js#L141-L157](file:///home/hung/26-27/Kiem_thu/eshop-sut/backend/server.js#L141-L157)):
  - **Query Parameters:** `search` (optional, string — tìm theo tên sản phẩm).
  - **Auth/Authz:** Public.
  - **DB & Error Handling:** Khi không có `search`, chạy `SELECT * FROM products`. Khi có `search`, nối chuỗi trực tiếp `SELECT * FROM products WHERE name LIKE '%${searchQuery}%'` (**Lỗ hổng SQL Injection**, vi phạm `SEC-05`), và nếu lỗi SQLite trả về `500` dạng HTML `<h1>Database Error</h1><p>${err.message}</p>`.
- **`GET /api/categories`** ([server.js#L243-L247](file:///home/hung/26-27/Kiem_thu/eshop-sut/backend/server.js#L243-L247)):
  - **Params/Headers/Body:** Không có. Public.
  - **Response (`200 OK`):** Mảng `[{ "id": 1, "name": "Điện thoại" }, ...]`.
- **`POST /api/cart`** ([server.js#L290-L295](file:///home/hung/26-27/Kiem_thu/eshop-sut/backend/server.js#L290-L295)):
  - **Headers:** `Authorization: Bearer <token>`, `Content-Type: application/json`.
  - **Body (theo `api_specification.md#L120-L127`):** `{"id": 1, "name": "Sản phẩm A", "price": 100000, "quantity": 2}`.
  - **Auth/Authz:** `authenticateToken` (User đã đăng nhập).
  - **Response (`200 OK`):** `{"message": "Added to cart"}` (`401` thiếu token, `403` token sai).
  - **DB Interactions:** Không tương tác SQLite; push trực tiếp `req.body` vào biến in-memory `userCarts[req.user.id]`.

#### B. Phân tích Nghiệp vụ chuyên sâu (FR-06)

| Khía cạnh phân tích | Trạng thái từ Spec & Implementation |
| --- | --- |
| **Product Identification** | Định danh duy nhất bằng `products.id` (`INTEGER PRIMARY KEY AUTOINCREMENT`). Không có `slug` hay `sku`. |
| **Product Information Retrieval** | `README.md` FR-06 yêu cầu hiển thị: **Ảnh lớn (`imageUrl`), Tên (`name`), Giá (`price`), Mô tả (`description`), Danh mục**. Thực tế `GET /api/products/:id` chỉ trả về `category_id` (số nguyên), **không join bảng `categories`** để lấy tên danh mục. |
| **Product Availability** | **`[UNSPECIFIED / NOT IMPLEMENTED]`** — Không có cột trạng thái tồn kho/khả dụng (`is_available`, `status`, `active`) trong bảng `products` và không có rule nào trong `README.md` / `api_specification.md` mô tả sản phẩm hết hàng hoặc ngừng kinh doanh. |
| **Price và Stock Information** | **Price:** Lưu `INTEGER` (VND, đơn vị `₫`). Có bug cố ý ở backend: `if (row.id % 2 === 0) row.price = row.price.toString()` làm sai kiểu JSON giữa sản phẩm chẵn/lẻ. Không có giá khuyến mãi hay thuế.<br>**Stock:** **`[UNSPECIFIED / NOT IMPLEMENTED]`** — Hệ thống **không có trường `stock` / số lượng tồn kho** trong CSDL lẫn API. `POST /api/cart` cũng không kiểm tra tồn kho. |
| **Invalid Product Identifiers** | **Spec:** Chưa định nghĩa cụ thể mã lỗi cho `GET /api/products/:id` khi `id` không tồn tại hoặc sai định dạng (`[UNSPECIFIED]` trong `api_specification.md`).<br>**Impl:** Mọi `id` không khớp (`0`, `-1`, `999999`, `"abc"`, SQLi payload) đều trả về `200 OK` với `{}` do sử dụng `?` parameter binding nhưng trả `res.status(200).json({})`. |
| **Product Visibility Rules** | **`[UNSPECIFIED / NOT IMPLEMENTED]`** — Không có cột `is_visible`, `is_published`, hay phân quyền xem sản phẩm theo role; mọi sản phẩm trong bảng `products` đều hiển thị công khai. |
| **Quantity khi Add to Cart** | `README.md` FR-06 yêu cầu ô nhập số lượng chỉ nhận **số nguyên dương, tối thiểu là 1**. Thực tế `POST /api/cart` không kiểm tra `quantity` (chấp nhận `<= 0`, float, chuỗi, `null`) và không gộp item trùng `id`. Frontend Web (`ProductDetail.jsx`) thậm chí không gọi `POST /api/cart` mà dùng state cục bộ kèm bug `clickCount === 0` bỏ qua click đầu tiên. |

#### C. Request & Response Examples (FR-06)

- **Request hợp lệ (`id` lẻ):** `GET http://localhost:3000/api/products/1`
  - **Response (`200 OK`):**
    ```json
    {
      "id": 1,
      "name": "iPhone 15 Pro Max",
      "price": 30000000,
      "description": "Điện thoại cao cấp của Apple",
      "imageUrl": "https://placehold.co/300x300/png?text=iPhone+15",
      "category_id": 1
    }
    ```
- **Request hợp lệ (`id` chẵn — Bug kiểu dữ liệu `price`):** `GET http://localhost:3000/api/products/2`
  - **Response (`200 OK`):**
    ```json
    {
      "id": 2,
      "name": "Samsung Galaxy S24 Ultra",
      "price": "28000000",
      "description": "Màn hình hiển thị xuất sắc, camera siêu zoom",
      "imageUrl": "https://placehold.co/300x300/png?text=Samsung+S24",
      "category_id": 1
    }
    ```
- **Request `id` không tồn tại:** `GET http://localhost:3000/api/products/9999`
  - **Response thực tế (`200 OK`):** `{}` *(Sai lệch kỳ vọng REST `404 Not Found`)*.

#### D. Sai khác giữa API Specification và Implementation (FR-06)

| Hạng mục | API Spec / SRS (`README.md`) | Implementation (`server.js`) |
| --- | --- | --- |
| `GET /api/products/:id` không tìm thấy | Chuẩn REST cần trả `404` báo không tìm thấy *(chưa ghi rõ mã lỗi trong `api_specification.md`)* | Trả `200 OK` với body `{}` ([server.js#L161](file:///home/hung/26-27/Kiem_thu/eshop-sut/backend/server.js#L161)) |
| Kiểu dữ liệu `price` | Giá sản phẩm là số nguyên dương (đồng nhất kiểu số) | Ép `price` thành `string` cho mọi sản phẩm có `id` chẵn ([server.js#L162](file:///home/hung/26-27/Kiem_thu/eshop-sut/backend/server.js#L162)) |
| Thông tin Danh mục | FR-06 yêu cầu hiển thị đầy đủ Danh mục | Chỉ trả về `category_id`, không trả tên danh mục |
| `GET /api/products?search=` | `SEC-05` yêu cầu Parameterized Query | Nối chuỗi SQL trực tiếp (SQLi) & trả HTML 500 error ([server.js#L144-L149](file:///home/hung/26-27/Kiem_thu/eshop-sut/backend/server.js#L144-L149)) |
| `POST /api/cart` | Số lượng nguyên dương `>= 1`; gộp sản phẩm trùng (FR-06, FR-07) | Không validate `req.body`, push trùng item vào `userCarts` ([server.js#L290-L295](file:///home/hung/26-27/Kiem_thu/eshop-sut/backend/server.js#L290-L295)) |

---

### 2.2 FR-11 – Order history view (user) (Pool B)

#### A. Danh sách Endpoints & Thông số kỹ thuật

##### 1) `GET /api/orders/my-orders` *(Endpoint chính)*
- **HTTP Method:** `GET` ([server.js#L311-L319](file:///home/hung/26-27/Kiem_thu/eshop-sut/backend/server.js#L311-L319), [api_specification.md#L139-L140](file:///home/hung/26-27/Kiem_thu/eshop-sut/api_specification.md#L139-L140))
- **Path Parameters:** Không có.
- **Query Parameters:** Không có (không hỗ trợ `page`, `limit`, `status`, `sort`).
- **Request Headers:** `Authorization: Bearer <token>` (bắt buộc).
- **Request Body:** Không có.
- **Authentication Requirements:** Bắt buộc qua `authenticateToken`.
- **Authorization Requirements:** Tự động giới hạn theo `req.user.id` từ payload JWT.
- **Expected HTTP Status Codes:**
  - `200 OK`: Trả về mảng đơn hàng (hoặc `[]` nếu rỗng).
  - `401 Unauthorized`: Thiếu header `Authorization` hoặc thiếu token (`{"error": "Unauthorized"}`).
  - `403 Forbidden`: Token không hợp lệ / sai chữ ký (`{"error": "Forbidden"}`).
- **Response Schema (`200 OK`):** Mảng các object đơn hàng:
  ```json
  [
    {
      "id": 1,
      "user_id": 2,
      "total_amount": 30000000,
      "status": "pending",
      "shipping_address": "456 Nguyen Hue, Q1, TP.HCM",
      "created_at": "2026-12-02 01:30:00"
    }
  ]
  ```
- **Database Interactions:**
  - `db.all("SELECT * FROM orders WHERE user_id = ? ORDER BY id DESC", [req.user.id], ...)` trên bảng `orders` ([database.js#L74-L81](file:///home/hung/26-27/Kiem_thu/eshop-sut/backend/database.js#L74-L81)).
- **Error Handling:** Không kiểm tra tham số `err` trong callback `db.all` (`server.js#L315`).
- **Security Requirements liên quan:** `SEC-02` (yêu cầu JWT hợp lệ), `SEC-04` (`shipping_address` có thể chứa HTML/XSS), `SEC-05` (Parameterized Query).

##### 2) `GET /api/orders/:id` *(Endpoint chi tiết đơn hàng)*
- **HTTP Method:** `GET` ([server.js#L344-L349](file:///home/hung/26-27/Kiem_thu/eshop-sut/backend/server.js#L344-L349), [api_specification.md#L142-L143](file:///home/hung/26-27/Kiem_thu/eshop-sut/api_specification.md#L142-L143))
- **Path Parameters:** `id` (required — mã đơn hàng `orders.id`).
- **Query Parameters / Request Body:** Không có.
- **Request Headers:**
  - *Theo `api_specification.md` mục 4:* `Authorization: Bearer <token>`.
  - *Thực tế Implementation:* **Không đọc header `Authorization`**.
- **Authentication Requirements:**
  - *Theo Spec:* Yêu cầu JWT (`SEC-02`).
  - *Thực tế:* **Không gắn `authenticateToken`** (Authentication Bypass).
- **Authorization Requirements:**
  - *Theo Spec (FR-11):* Chỉ xem được đơn hàng của chính mình.
  - *Thực tế:* **Không kiểm tra `user_id` ownership** (Lỗ hổng IDOR nghiêm trọng).
- **Expected HTTP Status Codes:**
  - *Spec kỳ vọng:* `200 OK` (chính chủ), `401`/`403` (chưa auth hoặc xem đơn người khác), `404 Not Found` (không tồn tại).
  - *Thực tế:* `200 OK` (trả về đơn của bất kỳ ai), `404 Not Found` (`{"error": "Order not found"}`).
- **Response Schema (`200 OK`):** Một object đơn hàng đơn lẻ (cùng các trường như phần tử của `/my-orders`).
- **Database Interactions:** `db.get("SELECT * FROM orders WHERE id = ?", [req.params.id], ...)`.
- **Error Handling:** Không kiểm tra `err` trong `db.get`.
- **Security Requirements liên quan:** `SEC-02`, `SEC-04`, `SEC-05`.

##### 3) `PUT /api/orders/:id/cancel` *(Thao tác từ màn hình Order History)*
- **HTTP Method:** `PUT` ([server.js#L321-L342](file:///home/hung/26-27/Kiem_thu/eshop-sut/backend/server.js#L321-L342), [api_specification.md#L145-L147](file:///home/hung/26-27/Kiem_thu/eshop-sut/api_specification.md#L145-L147))
- **Path Parameters:** `id` (required — `orders.id`).
- **Query Parameters / Request Body:** Không yêu cầu body (client Web/Mobile gửi `{}`).
- **Request Headers:** `Authorization: Bearer <token>` (bắt buộc).
- **Authentication & Authorization:** Bắt buộc `authenticateToken`; kiểm tra ownership qua `WHERE id = ? AND user_id = ?` (`[req.params.id, req.user.id]`).
- **Expected HTTP Status Codes:**
  - `200 OK`: `{"message": "Order canceled successfully"}`.
  - `400 Bad Request`: `{"error": "Cannot cancel this order."}` (chỉ khi `delivered` hoặc `canceled` — thực tế vẫn cho hủy khi `shipping`!).
  - `401 Unauthorized` / `403 Forbidden`: Thiếu hoặc sai JWT.
  - `404 Not Found`: `{"error": "Order not found"}` (khi `id` không tồn tại hoặc thuộc về user khác).
- **Database Interactions:** `SELECT * FROM orders WHERE id = ? AND user_id = ?` → `UPDATE orders SET status = 'canceled' WHERE id = ?`.
- **Security Requirements liên quan:** `SEC-02`, `SEC-05`.

##### 4) Endpoints hỗ trợ thiết lập Test Data cho FR-11
- **`POST /api/checkout`** ([server.js#L297-L309](file:///home/hung/26-27/Kiem_thu/eshop-sut/backend/server.js#L297-L309)): Yêu cầu JWT; nhận `{"total_amount": 200000, "shipping_address": "..."}`; chèn bản ghi mới vào `orders` với `status = 'pending'`; trả `200 OK {"message": "Checkout successful", "orderId": <id>}`. *(Lỗi nghiệp vụ FR-08: tin tưởng `total_amount` từ client, bỏ qua `items`, không xóa `userCarts`).*
- **`PUT /api/admin/orders/:id/status`** ([server.js#L525-L568](file:///home/hung/26-27/Kiem_thu/eshop-sut/backend/server.js#L525-L568)): Yêu cầu JWT (không check role admin); body `{"status": "confirmed"|"shipping"|"delivered"|"canceled"}`; cho phép chuyển trạng thái theo state machine ngoại trừ bug tại dòng 550 cho phép `canceled -> delivered`.
- **`GET /api/admin/orders`** ([server.js#L510-L523](file:///home/hung/26-27/Kiem_thu/eshop-sut/backend/server.js#L510-L523)): Yêu cầu JWT (không check role admin); trả về toàn bộ `orders` kèm `users.name as user_name`.

#### B. Phân tích Nghiệp vụ chuyên sâu (FR-11)

| Khía cạnh phân tích | Trạng thái từ Spec & Implementation |
| --- | --- |
| **Order Ownership** | - `GET /api/orders/my-orders`: Đảm bảo ownership bằng `WHERE user_id = req.user.id`.<br>- `PUT /api/orders/:id/cancel`: Đảm bảo ownership bằng `WHERE id = ? AND user_id = ?` (nếu `id` thuộc user khác sẽ trả `404 Order not found`).<br>- `GET /api/orders/:id`: **KHÔNG kiểm tra ownership** và không xác thực JWT → có thể truy cập đơn hàng của user khác. |
| **User Authentication** | Bắt buộc JWT Bearer Token ở `my-orders` và `cancel`. Bị bỏ sót hoàn toàn ở `GET /api/orders/:id`. |
| **Order Retrieval** | Trả về các cột của bảng `orders`: `id`, `user_id`, `total_amount`, `status`, `shipping_address`, `created_at`. **Không có danh sách sản phẩm (`order_items`)** vì schema không lưu chi tiết món hàng. Các giá trị `status` hợp lệ: `pending`, `confirmed`, `shipping`, `delivered`, `canceled`. |
| **Pagination và Sorting** | **`[NOT SUPPORTED / UNSPECIFIED]`** — Không hỗ trợ phân trang (`page`, `limit`, `offset`, `total`) và không hỗ trợ tham số sorting từ client. Backend cố định sắp xếp mới nhất trước bằng `ORDER BY id DESC` (`server.js#L313`). |
| **Truy cập Order History của User khác** | - Không có endpoint kiểu `/api/users/:id/orders`.<br>- Tuy nhiên, user khác có thể xem đơn hàng của nạn nhân thông qua **2 lỗ hổng**: (1) `GET /api/orders/:id` không xác thực & không check `user_id` (IDOR), và (2) `GET /api/admin/orders` không check `role === 'admin'` (Broken Function Level Authorization). |
| **Empty Order History** | Khi user chưa có đơn hàng nào (trạng thái mặc định ngay khi seed DB hoặc user mới đăng ký), `GET /api/orders/my-orders` trả về HTTP `200 OK` với mảng JSON rỗng `[]`. |

#### C. Request & Response Examples (FR-11)

- **Lấy lịch sử đơn hàng của user:** `GET http://localhost:3000/api/orders/my-orders` với header `Authorization: Bearer <user_jwt>`
  - **Response khi có đơn (`200 OK`):**
    ```json
    [
      {
        "id": 1,
        "user_id": 2,
        "total_amount": 30000000,
        "status": "pending",
        "shipping_address": "456 Nguyen Hue, Q1, TP.HCM",
        "created_at": "2026-12-02 01:30:00"
      }
    ]
    ```
  - **Response khi chưa có đơn (`200 OK`):** `[]`
  - **Response khi thiếu token (`401 Unauthorized`):** `{"error": "Unauthorized"}`
- **Hủy đơn hàng hợp lệ/lỗi (`PUT /api/orders/1/cancel`):**
  - **Response thành công (`200 OK`):** `{"message": "Order canceled successfully"}`
  - **Response khi đã `delivered` hoặc `canceled` (`400 Bad Request`):** `{"error": "Cannot cancel this order."}`

#### D. Sai khác giữa API Specification và Implementation (FR-11)

| Hạng mục | API Spec / SRS (`README.md`) | Implementation (`server.js`) |
| --- | --- | --- |
| Auth & Ownership trên `GET /api/orders/:id` | Yêu cầu `Bearer <token>`; chỉ xem đơn của chính mình (mục 4 `api_specification.md`, FR-11, SEC-02) | **Không có `authenticateToken`**, không kiểm tra `user_id` → IDOR công khai ([server.js#L344-L349](file:///home/hung/26-27/Kiem_thu/eshop-sut/backend/server.js#L344-L349)) |
| Điều kiện hủy đơn `PUT /api/orders/:id/cancel` | Chỉ hủy được khi `pending` hoặc `confirmed`; cấm user hủy khi `shipping` (FR-10, FR-11) | Chỉ chặn `delivered` và `canceled` → **cho phép user hủy đơn đang `shipping`** ([server.js#L329](file:///home/hung/26-27/Kiem_thu/eshop-sut/backend/server.js#L329)) |
| RBAC trên `GET /api/admin/orders` & `PUT .../status` | Chỉ Admin (`role = 'admin'`) (FR-12, SEC-03) | Chỉ check `authenticateToken`, user thường gọi được ([server.js#L510, #L525](file:///home/hung/26-27/Kiem_thu/eshop-sut/backend/server.js#L510)) |
| State transition `canceled -> delivered` | `canceled` là trạng thái kết thúc, không thể chuyển tiếp (FR-10) | Admin API cho phép `canceled -> delivered` ([server.js#L550-L551](file:///home/hung/26-27/Kiem_thu/eshop-sut/backend/server.js#L550-L551)) |

---

### 2.3 FR-17 – Coupon management (CRUD) (Pool C)

#### A. Danh sách Endpoints & Thông số kỹ thuật

> **Xác nhận phạm vi CRUD thực tế:** Cả [README.md#L213-L217](file:///home/hung/26-27/Kiem_thu/eshop-sut/README.md#L213-L217) (*"Admin có thể Thêm / Xem / Xóa mã giảm giá"*), [api_specification.md#L165-L167, #L201-L214](file:///home/hung/26-27/Kiem_thu/eshop-sut/api_specification.md#L165-L167) và [backend/server.js](file:///home/hung/26-27/Kiem_thu/eshop-sut/backend/server.js) đều **chỉ có Create, Read (list), Delete**. **Không có Update (`PUT`/`PATCH`) hay Read detail (`GET /api/coupons/:id`)**.

##### 1) `GET /api/coupons` *(Read — Danh sách mã giảm giá)*
- **HTTP Method:** `GET` ([server.js#L356-L360](file:///home/hung/26-27/Kiem_thu/eshop-sut/backend/server.js#L356-L360), [api_specification.md#L165-L167](file:///home/hung/26-27/Kiem_thu/eshop-sut/api_specification.md#L165-L167))
- **Path / Query Parameters / Request Body:** Không có.
- **Request Headers:** `Authorization: Bearer <token>` (bắt buộc).
- **Authentication Requirements:** `authenticateToken` (yêu cầu JWT hợp lệ).
- **Authorization Requirements:**
  - *Theo Spec (`api_specification.md#L165`, `README.md` FR-12/SEC-03):* Dành cho Admin (`role = 'admin'`).
  - *Thực tế Implementation:* **Không kiểm tra `req.user.role`** — mọi user đã đăng nhập đều đọc được.
- **Expected HTTP Status Codes:** `200 OK`, `401 Unauthorized`, `403 Forbidden` (token sai — *lẽ ra cũng phải trả `403` cho `role='user'`*).
- **Response Schema (`200 OK`):** Mảng các coupon trong bảng `coupons`:
  ```json
  [
    {
      "id": 1,
      "code": "SAVE10",
      "type": "percent",
      "discount_value": 10,
      "min_order_amount": 300000,
      "expired_at": "2099-12-31",
      "is_active": 1,
      "max_uses_per_user": 1
    }
  ]
  ```
- **Database Interactions:** `db.all("SELECT * FROM coupons", [], ...)`.
- **Error Handling:** Không kiểm tra `err` trong callback `db.all`.
- **Security Requirements liên quan:** `SEC-02`, `SEC-03`.

##### 2) `POST /api/admin/coupons` *(Create — Tạo mã giảm giá)*
- **HTTP Method:** `POST` ([server.js#L457-L481](file:///home/hung/26-27/Kiem_thu/eshop-sut/backend/server.js#L457-L481), [api_specification.md#L201-L213](file:///home/hung/26-27/Kiem_thu/eshop-sut/api_specification.md#L201-L213))
- **Path / Query Parameters:** Không có.
- **Request Headers:** `Authorization: Bearer <token>`, `Content-Type: application/json`.
- **Request Body:**
  ```json
  {
    "code": "TET2025",
    "type": "percent",
    "discount_value": 15,
    "min_order_amount": 200000,
    "expired_at": "2025-01-31",
    "max_uses_per_user": 1
  }
  ```
  - *Các trường theo `README.md` FR-17:* `code` (unique), `type` (`percent`/`fixed`), `discount_value` (> 0), `expired_at`, `min_order_amount` (>= 0), `max_uses_per_user` (>= 1).
  - *Lưu ý:* `is_active` không được nhận từ `req.body`, luôn lấy default `1` của SQLite.
- **Authentication & Authorization:**
  - *Spec:* JWT hợp lệ + `role = 'admin'`.
  - *Impl:* Chỉ `authenticateToken`, **không kiểm tra `req.user.role`**.
- **Expected HTTP Status Codes:**
  - *Spec / REST chuẩn:* `201 Created` (hoặc `200 OK` theo kiểu project), `400 Bad Request` (lỗi validation), `409 Conflict` / `400` (trùng `code`), `401`/`403` (auth/RBAC).
  - *Thực tế Implementation:* `200 OK` (`{"message": "Coupon created", "id": <newId>}`), `500 Internal Server Error` (khi SQLite báo lỗi, ví dụ trùng `code`: `{"error": "SQLITE_CONSTRAINT: UNIQUE constraint failed: coupons.code"}`), `401`/`403` (thiếu/sai token).
- **Database Interactions:**
  ```sql
  INSERT INTO coupons (code, type, discount_value, min_order_amount, expired_at, max_uses_per_user)
  VALUES (?, ?, ?, ?, ?, ?)
  ```
  với giá trị thứ 6 là `max_uses_per_user || 1`.
- **Error Handling:** Chỉ bắt lỗi `err` từ SQLite và trả `500` kèm raw `err.message`. Không validate bất kỳ field nào trước khi insert.
- **Security Requirements liên quan:** `SEC-02`, `SEC-03`, `SEC-04`, `SEC-05`.

##### 3) `DELETE /api/admin/coupons/:id` *(Delete — Xóa mã giảm giá)*
- **HTTP Method:** `DELETE` ([server.js#L483-L488](file:///home/hung/26-27/Kiem_thu/eshop-sut/backend/server.js#L483-L488), [api_specification.md#L214](file:///home/hung/26-27/Kiem_thu/eshop-sut/api_specification.md#L214))
- **Path Parameters:** `id` (required — `coupons.id`).
- **Query Parameters / Request Body:** Không có.
- **Request Headers:** `Authorization: Bearer <token>`.
- **Authentication & Authorization:**
  - *Spec:* JWT hợp lệ + `role = 'admin'`.
  - *Impl:* Chỉ `authenticateToken`, **không kiểm tra `req.user.role`**.
- **Expected HTTP Status Codes:**
  - *Spec / REST chuẩn:* `200 OK` / `204 No Content`, `404 Not Found` (nếu `id` không tồn tại), `401`/`403` (auth/RBAC).
  - *Thực tế Implementation:* `200 OK` (`{"message": "Coupon deleted"}`) cho **cả trường hợp xóa thành công lẫn `id` không tồn tại**, `500` nếu lỗi SQLite, `401`/`403` nếu thiếu/sai token.
- **Database Interactions:** `db.run("DELETE FROM coupons WHERE id = ?", [req.params.id], ...)`. Không kiểm tra `this.changes`, không cascade xóa ở `coupon_usage`.
- **Security Requirements liên quan:** `SEC-02`, `SEC-03`, `SEC-05`.

##### 4) Endpoints liên quan để xác minh nghiệp vụ Coupon (`POST /api/apply-coupon`, `POST /api/coupon-usage`)
- **`POST /api/apply-coupon`** ([server.js#L363-L441](file:///home/hung/26-27/Kiem_thu/eshop-sut/backend/server.js#L363-L441)): Public (không gắn `authenticateToken` dù C4 trong FR-09 yêu cầu JWT hợp lệ!); kiểm tra tồn tại & `is_active = 1`, `total_amount > coupon.min_order_amount` (sai dấu `>` thay vì `>=`), `new Date(coupon.expired_at) < new Date()`, `coupon_usage` với `user_id` từ body (`>= max_uses_per_user`), và tính giảm giá sai công thức cho `percent` (`Math.floor(total_amount * (1 - coupon.discount_value))`).
- **`POST /api/coupon-usage`** ([server.js#L444-L454](file:///home/hung/26-27/Kiem_thu/eshop-sut/backend/server.js#L444-L454)): Yêu cầu JWT; body `{"coupon_id": 1}`; insert vào `coupon_usage`.

#### B. Phân tích Nghiệp vụ chuyên sâu (FR-17)

| Khía cạnh phân tích | Trạng thái từ Spec & Implementation |
| --- | --- |
| **Create Coupon** | `POST /api/admin/coupons` bắt buộc trên Spec có 6 trường (`code`, `type`, `discount_value`, `expired_at`, `min_order_amount`, `max_uses_per_user`). Thực tế backend **không kiểm tra bắt buộc (`null`/rỗng)** bất kỳ trường nào (chỉ `frontend-admin` đặt `required` trên input HTML). |
| **Read Coupon** | Chỉ hỗ trợ đọc toàn bộ danh sách qua `GET /api/coupons`. Không có `GET /api/coupons/:id`, không có lọc/tìm kiếm/phân trang, không trả số lượt đã sử dụng từ `coupon_usage`. |
| **Update Coupon** | **`[NOT SUPPORTED]`** — Không tồn tại trong Spec lẫn Implementation (cả backend và `frontend-admin` chỉ có Thêm, Xem, Xóa). |
| **Delete Coupon** | `DELETE /api/admin/coupons/:id` xóa cứng bản ghi khỏi `coupons`. Không kiểm tra bản ghi có tồn tại trước khi trả `200 OK`, không xử lý tham chiếu `coupon_usage`. |
| **Duplicate Coupon Codes** | Cột `coupons.code` có ràng buộc `UNIQUE` ở SQLite (`database.js#L31`). Backend không bắt lỗi duplicate để trả `400`/`409` có nghĩa mà để lọt xuống `500` với thông báo kỹ thuật `SQLITE_CONSTRAINT`. Lưu ý: SQLite phân biệt hoa-thường (`SAVE10` vs `save10`) và cho phép nhiều dòng `NULL` nếu `code` bị bỏ trống (`[UNSPECIFIED]` về chuẩn hóa chữ hoa ở backend — chỉ thấy `toUpperCase()` ở `frontend-admin`). |
| **Discount Validation** | - FR-17 quy định: `type` thuộc `percent`/`fixed`, `discount_value > 0`, `min_order_amount >= 0`. Thực tế backend **không validate**: chấp nhận `discount_value <= 0`, `min_order_amount < 0`, số thực hoặc string, và `type` ngoài danh sách (ví dụ `"invalid"`).<br>- **`[UNSPECIFIED]`**: `README.md` FR-17 không nêu rõ giá trị trần tối đa cho `type = 'percent'` (ví dụ `<= 100` hay cho phép `> 100` dẫn tới `final_amount < 0`), và không nêu trần `discount_value` cho `fixed`. |
| **Expiration & Usage Limits** | - FR-17 quy định: `expired_at` là bắt buộc, `max_uses_per_user >= 1`.<br>- **`[UNSPECIFIED]`**: Tài liệu không quy định `POST /api/admin/coupons` có cho phép tạo coupon với `expired_at` trong quá khứ hay không (tuy nhiên các test case sẵn có trong `tests/test-cases/FR-17...` và `bug-report/#11.md`, `#15.md` coi việc tạo được mã có ngày hết hạn trong quá khứ là bug).<br>- Thực tế backend không validate định dạng ngày (`YYYY-MM-DD` vs ISO) và không chặn ngày quá khứ.<br>- Với `max_uses_per_user`: biểu thức `max_uses_per_user || 1` biến `0`, `""`, `null`, `undefined` thành `1` âm thầm, nhưng vẫn chấp nhận số âm như `-1`! |
| **Admin Authorization** | Vi phạm hoàn toàn FR-12 & SEC-03: cả `GET /api/coupons`, `POST /api/admin/coupons`, `DELETE /api/admin/coupons/:id` đều **cho phép user thường (`role = 'user'`) thực thi** chỉ cần có JWT hợp lệ. |

#### C. Request & Response Examples (FR-17)

- **Tạo coupon hợp lệ:** `POST http://localhost:3000/api/admin/coupons` (Header: `Authorization: Bearer <admin_jwt>`)
  ```json
  {
    "code": "SUMMER25",
    "type": "percent",
    "discount_value": 25,
    "min_order_amount": 200000,
    "expired_at": "2099-12-31",
    "max_uses_per_user": 2
  }
  ```
  - **Response (`200 OK`):** `{"message": "Coupon created", "id": 5}`
- **Tạo coupon trùng `code`:**
  - **Response thực tế (`500 Internal Server Error`):** `{"error": "SQLITE_CONSTRAINT: UNIQUE constraint failed: coupons.code"}`
- **Xóa coupon không tồn tại (`DELETE /api/admin/coupons/99999`):**
  - **Response thực tế (`200 OK`):** `{"message": "Coupon deleted"}` *(Sai lệch kỳ vọng `404 Not Found`)*.

#### D. Sai khác giữa API Specification và Implementation (FR-17)

| Hạng mục | API Spec / SRS (`README.md`) | Implementation (`server.js`) |
| --- | --- | --- |
| Quyền Admin (RBAC) | Bắt buộc `role = 'admin'` cho `/api/coupons` và `/api/admin/coupons*` (FR-12, SEC-03) | Chỉ kiểm tra `authenticateToken`, bỏ qua kiểm tra `role` |
| Validation đầu vào | `code` (duy nhất), `type` (percent/fixed), `discount_value` (> 0), `expired_at`, `min_order_amount` (>= 0), `max_uses_per_user` (>= 1) | Không có validation trên backend; chấp nhận giá trị âm, rỗng, null, sai `type`, ngày quá khứ |
| Xử lý trùng `code` & lỗi | Trả lỗi nghiệp vụ phù hợp (`400`/`409`) | Để SQLite ném exception và trả `500` với raw SQL error |
| Xóa ID không tồn tại | Trả `404 Not Found` (chuẩn REST) | Trả `200 OK {"message": "Coupon deleted"}` |
| Status code khi tạo mới | `201 Created` (hoặc `200` theo spec chung) | Trả `200 OK` |

---

## 3. Security Analysis & Mapping (`SEC-01` – `SEC-07`)

### 3.1 Bảng ánh xạ Security Requirements (`README.md` §9)

| Security ID | Yêu cầu bảo mật (SRS) | Endpoints áp dụng (trong phạm vi + Auth) | Trạng thái Implementation & Bằng chứng |
| --- | --- | --- | --- |
| **SEC-01** | Mật khẩu **không** được lưu dưới dạng plaintext | `POST /api/register`, `POST /api/login`, `POST /api/reset-password`, `GET /api/users/me` | **VI PHẠM:** Bảng `users` lưu mật khẩu plaintext (`database.js#L92-L93`), so sánh `===` (`server.js#L46`), và trả nguyên trường `password` trong response của `/api/login` (`#L52`) và `/api/users/me` (`#L114`). |
| **SEC-02** | Các API có tính bảo mật phải yêu cầu JWT Token hợp lệ | `POST /api/cart`, `GET /api/orders/my-orders`, `GET /api/orders/:id`, `PUT /api/orders/:id/cancel`, `GET /api/coupons`, `POST /api/admin/coupons`, `DELETE /api/admin/coupons/:id`, `POST /api/apply-coupon` | **VI PHẠM MỘT PHẦN:** `GET /api/orders/:id` (`#L344`), `POST /api/apply-coupon` (`#L363`) và `POST/PUT/DELETE /api/products` (`#L167-L196`) **không gọi `authenticateToken`**. JWT được ký không có `expiresIn` (`#L51`). |
| **SEC-03** | API Admin phải kiểm tra `role = 'admin'` trong Token, không chỉ kiểm tra tồn tại Token | `GET /api/coupons`, `POST /api/admin/coupons`, `DELETE /api/admin/coupons/:id`, `GET /api/admin/orders`, `PUT /api/admin/orders/:id/status` *(+ `/api/admin/users*`, `/api/categories*`, `/api/products*`)* | **VI PHẠM TOÀN BỘ:** Không có middleware check `req.user.role === 'admin'` ở bất kỳ route nào. User thường gọi được mọi Admin API. |
| **SEC-04** | Dữ liệu user nhập khi hiển thị trên UI phải được escape, không dùng `innerHTML` | `GET /api/products`, `GET /api/products/:id`, `GET /api/orders/my-orders`, `GET /api/orders/:id`, `GET /api/coupons` | **VI PHẠM:** Backend lưu raw input không sanitize; `Home.jsx#L64` (`search`), `App.jsx#L27` (`user.name`), `frontend-admin/src/App.jsx#L801` (`o.shipping_address`) dùng `dangerouslySetInnerHTML` → nguy cơ Stored/Reflected XSS khi API cho phép lưu/trả payload HTML. |
| **SEC-05** | Truy vấn CSDL phải dùng Parameterized Query, không nối chuỗi | Tất cả endpoint truy vấn SQLite | **ĐẠT** tại `GET /api/products/:id`, `orders/*`, `coupons*`. **VI PHẠM** tại `GET /api/products?search=...` (`server.js#L144` nối chuỗi trực tiếp ``WHERE name LIKE '%${searchQuery}%'``). |
| **SEC-06** | API cập nhật hồ sơ không được cho phép thay đổi `role` từ client | `PUT /api/users/me` (`server.js#L118-L135`) | **VI PHẠM NGHIÊM TRỌNG:** Cho phép gửi `{"role": "admin"}` trong body để leo thang đặc quyền, sau đó đăng nhập lại để nhận JWT với `role: "admin"`. |
| **SEC-07** | OTP đặt lại mật khẩu đủ entropy (tối thiểu 6 chữ số), có thời hạn, vô hiệu hóa sau dùng | `POST /api/forgot-password`, `POST /api/reset-password` | **VI PHẠM:** Chỉ sinh OTP **4 chữ số** (`1000..9999`, `#L72`), trả trực tiếp trong response, không có thời hạn hết hạn (đã vô hiệu hóa bằng `reset_token = NULL` sau khi dùng ở `#L90`). |

### 3.2 Tổng hợp các Nguy cơ Bảo mật Trọng tâm cần kiểm thử

1. **Authentication Bypass:**
   - `GET /api/orders/:id` không yêu cầu header `Authorization` (truy cập ẩn danh).
   - `POST /api/apply-coupon` không yêu cầu JWT dù FR-09 (C4) bắt buộc đăng nhập.
   - `POST/PUT/DELETE /api/products` cho phép thao tác ẩn danh không cần token.
2. **Authorization Bypass (Broken Function Level Authorization):**
   - `GET /api/coupons`, `POST /api/admin/coupons`, `DELETE /api/admin/coupons/:id` (FR-17) và `GET /api/admin/orders`, `PUT /api/admin/orders/:id/status` (liên quan FR-11) đều chấp nhận JWT của `role = 'user'`.
3. **IDOR (Insecure Direct Object Reference):**
   - `GET /api/orders/:id` không đối chiếu `order.user_id === req.user.id`, cho phép liệt kê (enumerate) và đọc đơn hàng của mọi người dùng khác theo ID tuần tự (`1, 2, 3, ...`).
   - *(Lưu ý đối chứng: `PUT /api/orders/:id/cancel` có đối chiếu `AND user_id = ?`, nên an toàn IDOR).*
4. **SQL Injection:**
   - `GET /api/products?search=` (endpoint tìm sản phẩm trước khi vào FR-06) dễ bị khai thác SQLi (ví dụ `' OR '1'='1` hoặc `' UNION SELECT ...` hoặc gây lỗi syntax trả stack/SQLite message qua HTML).
   - `GET /api/products/:id`, `orders/*`, `coupons*` dùng `?` binding nên chống được SQLi.
5. **Privilege Escalation:**
   - `PUT /api/users/me` với payload `{"name": "...", "shipping_address": "...", "phone": "...", "role": "admin"}` nâng quyền trực tiếp tài khoản `user` thành `admin` trong SQLite.
6. **Sensitive Information Disclosure:**
   - `POST /api/login` và `GET /api/users/me` lộ mật khẩu plaintext (`password`) và `reset_token`.
   - `POST /api/admin/coupons` (khi trùng `code`) và `GET /api/products?search=` (khi lỗi SQL) trả về thông báo lỗi thô của SQLite (`SQLITE_CONSTRAINT`, `SQLITE_ERROR`).
   - `GET /api/orders/:id` làm lộ `shipping_address`, `total_amount`, `user_id` của người dùng khác.
7. **Input Validation:**
   - `POST /api/admin/coupons` thiếu toàn bộ validation cho `code`, `type`, `discount_value`, `min_order_amount`, `expired_at`, `max_uses_per_user`.
   - `POST /api/cart` thiếu validation cho `id`, `price`, `quantity`.
   - `GET /api/products/:id` không kiểm tra định dạng ID số nguyên dương.

---

## 4. Tổng hợp các Business Rules & Chi tiết chưa rõ / chưa được đặc tả (`[UNSPECIFIED / UNCLEAR]`)

1. **FR-06 – HTTP Status Code cho `GET /api/products/:id` khi `id` không hợp lệ/không tồn tại:** `api_specification.md` không ghi rõ trả `400` hay `404` cho ID sai định dạng/không tồn tại (code thực tế trả `200 {}`).
2. **FR-06 – Stock & Availability:** Không có tài liệu hay cột DB nào quy định tồn kho (`stock`), trạng thái ngừng bán, hay ẩn sản phẩm (`is_visible`).
3. **FR-06 – Thuộc tính Danh mục trong response:** FR-06 yêu cầu hiển thị "Danh mục", nhưng `api_specification.md` không định nghĩa schema response cho `GET /api/products/:id` nên không rõ API phải trả `category_name` hay client tự gọi `GET /api/categories` để map `category_id`.
4. **FR-11 – Pagination, Filtering, Sorting & Order Items:** `api_specification.md` không đề cập phân trang/lọc theo `status`/sắp xếp tùy chọn, cũng không có schema chi tiết cho sản phẩm bên trong đơn hàng (`order_items`).
5. **FR-17 – Chuẩn hóa `code` & Giá trị biên `discount_value` / `expired_at`:**
   - Chưa rõ backend có bắt buộc `code` chỉ gồm chữ in hoa/không khoảng trắng hay phân biệt hoa-thường khi kiểm tra trùng (`SAVE10` vs `save10`).
   - Chưa rõ giới hạn trên của `discount_value` (ví dụ `type = 'percent'` có bắt buộc `<= 100` không; `type = 'fixed'` có giới hạn trần không).
   - Chưa rõ `README.md` FR-17 có cấm **tạo** coupon với `expired_at` ở quá khứ hay chỉ cấm **áp dụng** khi hết hạn (tuy nhiên các test case/bug report trước đó của dự án coi tạo coupon hết hạn trong quá khứ là lỗi).
   - Chưa rõ API xóa coupon đang có bản ghi trong `coupon_usage` phải xóa cascade hay từ chối xóa (`409 Conflict`).
6. **Chuẩn Status Code khi Create thành công:** `api_specification.md` §1.1 dùng `200 OK` cho `POST /api/register`, không quy định riêng cho `POST /api/admin/coupons` (`201 Created` vs `200 OK`).
