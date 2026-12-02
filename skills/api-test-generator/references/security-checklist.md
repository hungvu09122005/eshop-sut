# Security Testing Checklist (SEC-01 đến SEC-07 & OWASP API Top 10)

Tài liệu này là cơ sở để `api-test-generator` tự động sinh các kịch bản **Security Testing** cho mọi Endpoint dựa trên mức độ xác thực và vai trò truy cập.

---

## Ma trận Yêu cầu Bảo mật (SEC-01 .. SEC-07)

| Mã | Nhóm rủi ro (OWASP API Mapping) | Điều kiện áp dụng | Kịch bản kiểm thử bắt buộc sinh | Expected Status |
| :--- | :--- | :--- | :--- | :--- |
| **SEC-01** | **Authentication Enforcement** (API2: Broken Authentication) | Endpoint yêu cầu đăng nhập (`auth != none`) | 1. Gửi request **không có** header `Authorization`.<br>2. Gửi `Authorization: Bearer invalid.jwt.token`.<br>3. Gửi token sai định dạng (thiếu prefix `Bearer`) hoặc token đã hết hạn. | `401` |
| **SEC-02** | **Authorization & RBAC** (API5: Broken Function Level Authorization) | Endpoint giới hạn vai trò (`roles: ["admin"]`) | 1. Sử dụng JWT hợp lệ của **User thường** gọi Endpoint dành riêng cho **Admin** (Privilege Escalation). | `403` |
| **SEC-03** | **Object Ownership / IDOR / BOLA** (API1: Broken Object Level Authorization) | Endpoint có `:id` hoặc `user_id` thuộc sở hữu cá nhân (`idor_sensitive: true`) | 1. User A đăng nhập và truy cập/hủy/sửa tài nguyên (`orderId`, `profile`) thuộc về User B.<br>2. Truyền `user_id` giả mạo trong body khác với `req.user.id` trong JWT. | `403` hoặc `404` |
| **SEC-04** | **Input Sanitization & Injection** (API8: Security Misconfiguration / Injection) | Endpoint nhận tham số chuỗi qua `path`, `query`, hoặc `body` | 1. **SQL Injection:** `' OR 1=1--`, `1 UNION SELECT null--` vào path/query/body.<br>2. **XSS Payload:** `<script>alert(1)</script>` vào trường text (vd: `name`, `code`, `description`). | `400` / `404` (không crash `500`, không thực thi/lộ SQL error) |
| **SEC-05** | **Mass Assignment & Sensitive Data Exposure** (API3: Broken Object Property Level Auth) | Endpoint `POST`/`PUT`/`PATCH` hoặc trả về thông tin user/hệ thống | 1. Chèn thêm field nhạy cảm không khai báo vào body (vd: `"role": "admin"`, `"is_admin": true`, `"id": 999`).<br>2. Kiểm tra response không lộ `password`, `password_hash`, `secret`, hay stack trace. | `200`/`201` (bỏ qua field lạ) hoặc `400`; không bao giờ nâng quyền hay lộ secret |
| **SEC-06** | **Business Logic & Integrity Abuse** (API6: Unrestricted Access to Sensitive Business Flows) | Endpoint liên quan giá, số lượng, giảm giá, hạn mức | 1. Truyền giá trị âm (`price: -100`, `discount_value: -10`).<br>2. Dùng mã hết hạn, dùng vượt `max_uses_per_user`, hoặc giả mạo tổng tiền tính toán. | `400` / `409` / `422` |
| **SEC-07** | **Header, Method & Error Handling Security** (API8 / API9) | Mọi Endpoint | 1. Kiểm tra HTTP Method không được hỗ trợ (vd: `PATCH` hoặc `DELETE` trên endpoint chỉ đọc).<br>2. Kiểm tra phản hồi lỗi không rò rỉ đường dẫn hệ thống/SQL stack trace; đảm bảo header yêu cầu (như `X-Student-Id` khi thực thi tự động). | `404` / `405` / `400` |

---

## Payload Mẫu Tái Sử Dụng

- **SQLi Path/Query:** `1' OR '1'='1`, `1; DROP TABLE products;--`, `' UNION SELECT 1,2,3--`
- **XSS String:** `<script>alert('XSS')</script>`, `"><img src=x onerror=alert(1)>`
- **Mass Assignment Object:** `{"role": "admin", "is_admin": 1}`
- **Broken Auth Tokens:**
  - Missing header
  - `Bearer ` (rỗng)
  - `Bearer invalid_token_123`
  - `Basic dGVzdDp0ZXN0` (sai scheme)
