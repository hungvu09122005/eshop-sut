# Kết quả Sinh Test Cases Tự động — `FR17` (EShop Coupon Management API (Demo Spec for HW06))

- **Tổng số Test Cases đã sinh:** `60`
- **Số Endpoints bao phủ:** `3`
- **Validation Gate:** `PASSED` (`0` errors, `0` warnings)
- **Phân bổ Priority:** Critical=14, High=36, Medium=7, Low=3

## Danh sách Test Cases

| TC_ID | Endpoint | Scenario | Technique | Expected Status | Priority |
| :--- | :--- | :--- | :--- | :---: | :---: |
| FR17-TC-001 | `GET /api/coupons` | Thực thi thành công (Happy Path) & kiểm tra Response Schema cho GET /api/coupons | Positive Testing, Schema Validation | 200 | Critical |
| FR17-TC-002 | `GET /api/coupons` | [SEC-01] Gọi GET /api/coupons khi thiếu header Authorization | Security Testing | 401 | Critical |
| FR17-TC-003 | `GET /api/coupons` | [SEC-01] Gọi GET /api/coupons với JWT Token giả mạo / sai chữ ký | Security Testing | 401 | Critical |
| FR17-TC-004 | `GET /api/coupons` | [SEC-02] User thường leo thang đặc quyền gọi Admin endpoint GET /api/coupons | Security Testing | 403 | Critical |
| FR17-TC-005 | `GET /api/coupons` | [SEC-07] Gửi HTTP Method không hỗ trợ (PATCH) tới /api/coupons | Security Testing, Error Handling Testing | 404/405 | Low |
| FR17-TC-006 | `POST /api/admin/coupons` | Thực thi thành công (Happy Path) & kiểm tra Response Schema cho POST /api/admin/coupons | Positive Testing, Schema Validation | 201 | Critical |
| FR17-TC-007 | `POST /api/admin/coupons` | Chấp nhận giá trị enum hợp lệ 'type=fixed' trên POST /api/admin/coupons | Equivalence Partitioning, Schema Validation | 201 | High |
| FR17-TC-008 | `POST /api/admin/coupons` | [BVA] Chuỗi 'code' ngắn hơn minLength=3 (độ dài 2) | Boundary Value Analysis, Negative Testing | 400 | Medium |
| FR17-TC-009 | `POST /api/admin/coupons` | [BVA] Chuỗi 'code' vượt quá maxLength=32 (độ dài 33) | Boundary Value Analysis, Negative Testing | 400 | Medium |
| FR17-TC-010 | `POST /api/admin/coupons` | [EP] Trường chuỗi bắt buộc 'code' là chuỗi rỗng "" | Equivalence Partitioning, Negative Testing | 400 | High |
| FR17-TC-011 | `POST /api/admin/coupons` | [EP] Trường enum 'type' nhận giá trị ngoài danh sách cho phép | Equivalence Partitioning, Negative Testing | 400 | High |
| FR17-TC-012 | `POST /api/admin/coupons` | [EP] Trường chuỗi bắt buộc 'type' là chuỗi rỗng "" | Equivalence Partitioning, Negative Testing | 400 | High |
| FR17-TC-013 | `POST /api/admin/coupons` | [BVA] Trường 'discount_value' giá trị min - 1 (Invalid Lower Boundary): 0.99 | Boundary Value Analysis, Negative Testing | 400 | High |
| FR17-TC-014 | `POST /api/admin/coupons` | [BVA] Trường 'discount_value' giá trị min (Valid Lower Boundary): 1 | Boundary Value Analysis | 201 | High |
| FR17-TC-015 | `POST /api/admin/coupons` | [BVA] Trường 'discount_value' giá trị min + 1 (Valid Inside Boundary): 1.01 | Boundary Value Analysis | 201 | High |
| FR17-TC-016 | `POST /api/admin/coupons` | [BVA] Trường 'discount_value' giá trị max - 1 (Valid Inside Boundary): 99.99 | Boundary Value Analysis | 201 | High |
| FR17-TC-017 | `POST /api/admin/coupons` | [BVA] Trường 'discount_value' giá trị max (Valid Upper Boundary): 100 | Boundary Value Analysis | 201 | High |
| FR17-TC-018 | `POST /api/admin/coupons` | [BVA] Trường 'discount_value' giá trị max + 1 (Invalid Upper Boundary): 100.01 | Boundary Value Analysis, Negative Testing | 400 | High |
| FR17-TC-019 | `POST /api/admin/coupons` | [EP] Trường số 'discount_value' nhận kiểu chuỗi không hợp lệ | Equivalence Partitioning, Negative Testing | 400 | Medium |
| FR17-TC-020 | `POST /api/admin/coupons` | [BVA] Trường 'min_order_amount' giá trị min - 1 (Invalid Lower Boundary): -1 | Boundary Value Analysis, Negative Testing | 400 | High |
| FR17-TC-021 | `POST /api/admin/coupons` | [BVA] Trường 'min_order_amount' giá trị min (Valid Lower Boundary): 0 | Boundary Value Analysis | 201 | High |
| FR17-TC-022 | `POST /api/admin/coupons` | [BVA] Trường 'min_order_amount' giá trị min + 1 (Valid Inside Boundary): 1 | Boundary Value Analysis | 201 | High |
| FR17-TC-023 | `POST /api/admin/coupons` | [EP] Trường số 'min_order_amount' nhận kiểu chuỗi không hợp lệ | Equivalence Partitioning, Negative Testing | 400 | Medium |
| FR17-TC-024 | `POST /api/admin/coupons` | [EP] Trường ngày 'expired_at' sai định dạng YYYY-MM-DD | Equivalence Partitioning, Negative Testing | 400 | Medium |
| FR17-TC-025 | `POST /api/admin/coupons` | [EP] Trường chuỗi bắt buộc 'expired_at' là chuỗi rỗng "" | Equivalence Partitioning, Negative Testing | 400 | High |
| FR17-TC-026 | `POST /api/admin/coupons` | [BVA] Trường 'max_uses_per_user' giá trị min - 1 (Invalid Lower Boundary): 0 | Boundary Value Analysis, Negative Testing | 400 | High |
| FR17-TC-027 | `POST /api/admin/coupons` | [BVA] Trường 'max_uses_per_user' giá trị min (Valid Lower Boundary): 1 | Boundary Value Analysis | 201 | High |
| FR17-TC-028 | `POST /api/admin/coupons` | [BVA] Trường 'max_uses_per_user' giá trị min + 1 (Valid Inside Boundary): 2 | Boundary Value Analysis | 201 | High |
| FR17-TC-029 | `POST /api/admin/coupons` | [BVA] Trường 'max_uses_per_user' giá trị max - 1 (Valid Inside Boundary): 99 | Boundary Value Analysis | 201 | High |
| FR17-TC-030 | `POST /api/admin/coupons` | [BVA] Trường 'max_uses_per_user' giá trị max (Valid Upper Boundary): 100 | Boundary Value Analysis | 201 | High |
| FR17-TC-031 | `POST /api/admin/coupons` | [BVA] Trường 'max_uses_per_user' giá trị max + 1 (Invalid Upper Boundary): 101 | Boundary Value Analysis, Negative Testing | 400 | High |
| FR17-TC-032 | `POST /api/admin/coupons` | [EP] Trường số 'max_uses_per_user' nhận kiểu chuỗi không hợp lệ | Equivalence Partitioning, Negative Testing | 400 | Medium |
| FR17-TC-033 | `POST /api/admin/coupons` | Thiếu trường bắt buộc 'code' trong Request Body | Negative Testing, Error Handling Testing | 400 | High |
| FR17-TC-034 | `POST /api/admin/coupons` | Thiếu trường bắt buộc 'type' trong Request Body | Negative Testing, Error Handling Testing | 400 | High |
| FR17-TC-035 | `POST /api/admin/coupons` | Thiếu trường bắt buộc 'discount_value' trong Request Body | Negative Testing, Error Handling Testing | 400 | High |
| FR17-TC-036 | `POST /api/admin/coupons` | Thiếu trường bắt buộc 'expired_at' trong Request Body | Negative Testing, Error Handling Testing | 400 | High |
| FR17-TC-037 | `POST /api/admin/coupons` | Gửi JSON Body sai cú pháp (Malformed JSON) tới POST /api/admin/coupons | Negative Testing, Error Handling Testing | 400 | Medium |
| FR17-TC-038 | `POST /api/admin/coupons` | [SEC-01] Gọi POST /api/admin/coupons khi thiếu header Authorization | Security Testing | 401 | Critical |
| FR17-TC-039 | `POST /api/admin/coupons` | [SEC-01] Gọi POST /api/admin/coupons với JWT Token giả mạo / sai chữ ký | Security Testing | 401 | Critical |
| FR17-TC-040 | `POST /api/admin/coupons` | [SEC-02] User thường leo thang đặc quyền gọi Admin endpoint POST /api/admin/coupons | Security Testing | 403 | Critical |
| FR17-TC-041 | `POST /api/admin/coupons` | [SEC-04] Kiểm thử SQL Injection payload trên POST /api/admin/coupons | Security Testing, Negative Testing | 400/404 | High |
| FR17-TC-042 | `POST /api/admin/coupons` | [SEC-04] Kiểm thử XSS payload trong trường 'code' trên POST /api/admin/coupons | Security Testing | 400/201 | High |
| FR17-TC-043 | `POST /api/admin/coupons` | [SEC-05] Mass Assignment: Chèn trường nhạy cảm (role='admin', is_admin=true) vào POST /api/admin/coupons | Security Testing | 400/200 | High |
| FR17-TC-044 | `POST /api/admin/coupons` | [SEC-07] Gửi HTTP Method không hỗ trợ (PATCH) tới /api/admin/coupons | Security Testing, Error Handling Testing | 404/405 | Low |
| FR17-TC-045 | `DELETE /api/admin/coupons/:id` | Thực thi thành công (Happy Path) & kiểm tra Response Schema cho DELETE /api/admin/coupons/:id | Positive Testing, Schema Validation | 200 | Critical |
| FR17-TC-046 | `DELETE /api/admin/coupons/:id` | [BVA] Path parameter 'id' tại biên không hợp lệ (id=0) | Boundary Value Analysis, Negative Testing | 400/404 | High |
| FR17-TC-047 | `DELETE /api/admin/coupons/:id` | [EP] Path parameter 'id' sai kiểu dữ liệu (chuỗi ký tự 'abc') | Equivalence Partitioning, Error Handling Testing | 400/404 | High |
| FR17-TC-048 | `DELETE /api/admin/coupons/:id` | Truy xuất tài nguyên không tồn tại (id=999999) trên DELETE /api/admin/coupons/:id | Negative Testing, Error Handling Testing | 404 | High |
| FR17-TC-049 | `DELETE /api/admin/coupons/:id` | [SEC-01] Gọi DELETE /api/admin/coupons/:id khi thiếu header Authorization | Security Testing | 401 | Critical |
| FR17-TC-050 | `DELETE /api/admin/coupons/:id` | [SEC-01] Gọi DELETE /api/admin/coupons/:id với JWT Token giả mạo / sai chữ ký | Security Testing | 401 | Critical |
| FR17-TC-051 | `DELETE /api/admin/coupons/:id` | [SEC-02] User thường leo thang đặc quyền gọi Admin endpoint DELETE /api/admin/coupons/:id | Security Testing | 403 | Critical |
| FR17-TC-052 | `DELETE /api/admin/coupons/:id` | [SEC-04] Kiểm thử SQL Injection payload trên DELETE /api/admin/coupons/:id | Security Testing, Negative Testing | 400/404 | High |
| FR17-TC-053 | `DELETE /api/admin/coupons/:id` | [SEC-07] Gửi HTTP Method không hỗ trợ (PATCH) tới /api/admin/coupons/:id | Security Testing, Error Handling Testing | 404/405 | Low |
| FR17-TC-054 | `POST /api/admin/coupons` | [BR-17-01] Khi type='percent', discount_value phải nằm trong [1, 100]; vượt quá 100% bị từ chối. | Decision Table Testing | 400 | Critical |
| FR17-TC-055 | `POST /api/admin/coupons` | [BR-17-02] Không cho phép tạo coupon với ngày hết hạn trong quá khứ. | Decision Table Testing | 400 | High |
| FR17-TC-056 | `POST /api/admin/coupons` | [BR-17-03] Hỗ trợ tạo mã giảm giá loại 'fixed' hợp lệ với số tiền cố định. | Decision Table Testing | 201 | Critical |
| FR17-TC-057 | `POST /api/admin/coupons` | Tạo bản ghi trùng khóa duy nhất 'code' gây xung đột dữ liệu | Decision Table Testing, Error Handling Testing | 400/409 | High |
| FR17-TC-058 | `POST /api/admin/coupons` | [State Transition] Chuyển trạng thái hợp lệ: non_existent -> active | State Transition Testing | 201 | High |
| FR17-TC-059 | `DELETE /api/admin/coupons/:id` | [State Transition] Chuyển trạng thái hợp lệ: active -> deleted | State Transition Testing | 200 | High |
| FR17-TC-060 | `DELETE /api/admin/coupons/:id` | [State Transition] Chuyển trạng thái bất hợp lệ: deleted -> active | State Transition Testing, Negative Testing | 404 | High |
