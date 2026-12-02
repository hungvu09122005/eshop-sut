# Báo cáo Khảo sát Repository EShop (HW06 – API Testing)

> **Phạm vi:** Khảo sát toàn diện mã nguồn, cơ sở dữ liệu, tài liệu đặc tả, cơ chế bảo mật và hạ tầng kiểm thử hiện có của SUT **EShop**, tập trung vào 3 tính năng được chọn:
> - **FR-06:** Product detail view (Pool A)
> - **FR-11:** Order history view (user) (Pool B)
> - **FR-17:** Coupon management (CRUD) (Pool C)
>
> **Nguyên tắc:** Toàn bộ thông tin dưới đây được trích xuất trực tiếp từ source code và documentation thực tế trong repository, không suy đoán.

---

## 1. Repository Structure & Git Status

### 1.1 Cấu trúc thư mục chính

```text
eshop-sut/
├── README.md                       # System Requirements Specification (SRS v2.0)
├── api_specification.md            # Đặc tả Backend REST API (Base URL: http://localhost:3000)
├── setup_guide.md                  # Hướng dẫn cài đặt & khởi chạy SUT
├── run_servers.sh                  # Script bash khởi chạy nền (đang hardcode path macOS)
├── .gitignore                      # (Untracked) Ignore node_modules, dist, logs, reports/*, gói nộp HW05
├── backend/                        # Backend API (Node.js + Express + SQLite)
│   ├── package.json                # Dependencies & scripts
│   ├── database.js                 # Khởi tạo schema SQLite & seed data mặc định
│   ├── database.sqlite             # File CSDL SQLite vật lý
│   ├── server.js                   # Toàn bộ REST API endpoints & middleware (572 dòng)
│   ├── test_profile.js             # Script test nhanh /api/users/me (dùng axios, không có trong package.json)
│   └── scripts -> ../scripts       # Symlink trỏ tới thư mục scripts ở root
├── frontend-web/                   # Web khách hàng (React + Vite + Tailwind CSS, port 5173)
│   └── src/
│       ├── App.jsx
│       ├── context/{AuthContext.jsx, CartContext.jsx}
│       └── pages/{Home.jsx, Login.jsx, Register.jsx, ForgotPassword.jsx, ProductDetail.jsx, Cart.jsx, Checkout.jsx, Profile.jsx}
├── frontend-admin/                 # Web quản trị (React + Vite + Tailwind CSS, port 5174)
│   └── src/App.jsx                 # Toàn bộ UI Admin (Dashboard, Categories, Products/CSV, Coupons, Orders, Users)
├── frontend-mobile/                # App di động (React Native + Expo)
│   └── App.js                      # Toàn bộ UI Mobile (hardcode API_URL LAN IP)
├── scripts/                        # Utility scripts từ HW05
│   ├── seed_performance_users.js   # Nạp 500 perf_user_* từ data/users.csv vào SQLite
│   └── reset_account_lockout.js    # Reset login_attempts = 0, locked_until = NULL
├── data/                           # Bộ dữ liệu CSV từ HW05
│   ├── users.csv                   # 503 dòng (header + 2 user mặc định + 500 perf_user)
│   ├── products.csv                # 6 dòng (header + 5 sản phẩm mẫu)
│   └── checkout_data.csv           # 501 dòng (header + 500 mẫu địa chỉ & coupon)
├── tests/                          # Tài liệu test cases thủ công (HW02/HW03)
│   ├── README.md                   # Bảng tổng hợp 53 test cases (29 Pass, 15 Fail, 9 chưa chạy)
│   ├── test-cases/
│   │   ├── FR-06: Product detail view/   (TC-FR-06-1.md .. TC-FR-06-9.md)
│   │   ├── FR-11: Order history view/    (TC-FR-11-1.md .. TC-FR-11-5.md)
│   │   ├── FR-17: Coupon management (CRUD)/ (TC-FR-17-1.md .. TC-FR-17-30.md)
│   │   └── Mobile App/             (TC-MB-FR-06-1.md .. TC-MB-FR-06-9.md)
│   ├── test-runs/                  # Thư mục rỗng
│   └── test-summary/               # Thư mục rỗng
├── bug-report/                     # 15 file báo cáo lỗi (#1.md .. #15.md) cho FR-06, FR-11, FR-17
├── docs/
│   └── performance/                # 9 tài liệu HW05 (API_INVENTORY.md, LOAD_TEST.md, ...)
├── reports/                        # Báo cáo HTML JMeter (bị ignore bởi .gitignore)
├── agent-skills/                   # Agent skills (GUI, Usability, Bug Report, JMeter)
└── 23120268_*.jmx / *.jtl / *.pdf / *.zip  # Artifacts từ HW05
```

### 1.2 Trạng thái Git hiện tại (tránh ghi đè / mất dữ liệu)

- **Branch hiện tại:** `main` (đồng bộ với `origin/main` tại commit `e6cf923`).
- **Thay đổi chưa commit (Unstaged):**
  - `modified: backend/database.sqlite` — kích thước tăng từ `36,864` bytes lên `380,928` bytes. Kiểm tra thực tế cho thấy DB hiện tại đang chứa **502 users**, **4,031 orders**, **3 categories**, **5 products**, **4 coupons**, **0 coupon_usage** (dữ liệu tồn đọng từ các đợt chạy Load/Stress/Spike test HW05).
- **Untracked files:**
  - `.gitignore`
  - `2026.HW05.Performance Testing_En-1.pdf`
  - `23120268_HW05_AI_Performance_095.zip`
- **Lưu ý quan trọng:** Thư mục `docs/` hiện chỉ chứa `docs/performance/`. Không có file test automation nào bị xung đột khi tạo `docs/01_repository_analysis.md`. Tuy nhiên, **khởi chạy `node server.js` sẽ tự động ghi đè `backend/database.sqlite`** (xem mục 3.3).

---

## 2. Technology Stack

| Thành phần | Ngôn ngữ | Framework / Runtime | Thư viện & Phiên bản (`package.json`) | Cổng mặc định |
| --- | --- | --- | --- | --- |
| **Backend API** | JavaScript (CommonJS) | Node.js + **Express `^5.2.1`** | `sqlite3 ^6.0.1`, `jsonwebtoken ^9.0.3`, `body-parser ^2.2.2`, `cors ^2.8.6` | `3000` (`backend/server.js#L8`) |
| **Database** | SQLite 3 | File-based SQLite (`database.sqlite`) | Driver `sqlite3 ^6.0.1` (callback-based) | N/A (embedded) |
| **Frontend Web** | JavaScript / JSX (ESM) | React `^19.2.6` + Vite `^8.0.12` | `react-router-dom ^7.15.0`, `axios ^1.16.1`, `tailwindcss ^3.4.19` | `5173` |
| **Web Admin** | JavaScript / JSX (ESM) | React `^19.2.6` + Vite `^8.0.12` | `axios ^1.16.1`, `tailwindcss ^3.4.19` | `5174` |
| **Mobile App** | JavaScript / JSX | React Native `0.81.5` + Expo `~54.0.33` | `react 19.1.0`, `expo-status-bar ~3.0.9`, `fetch` API | `8081` (Metro) |

**Môi trường cục bộ đã xác minh:**
- Node.js: `v26.13.1`, npm: `11.2.0`
- Python: `3.14.4`
- Công cụ CLI khả dụng trên hệ thống: `newman` (`/home/hung/.nvm/versions/node/v26.13.1/bin/newman`), `curl`, `jq`, `docker`. (`pytest` chưa cài global).

---

## 3. Database Architecture

### 3.1 Schema & Bảng dữ liệu (`backend/database.js`)

Hệ thống sử dụng 6 bảng trong `backend/database.sqlite` (cộng `sqlite_sequence` cho `AUTOINCREMENT`):

1. **`categories`**
   - `id INTEGER PRIMARY KEY AUTOINCREMENT`
   - `name TEXT`
2. **`coupons`**
   - `id INTEGER PRIMARY KEY AUTOINCREMENT`
   - `code TEXT UNIQUE`
   - `type TEXT DEFAULT 'percent'`
   - `discount_value INTEGER`
   - `min_order_amount INTEGER DEFAULT 0`
   - `expired_at DATETIME`
   - `is_active INTEGER DEFAULT 1`
   - `max_uses_per_user INTEGER DEFAULT 1`
3. **`coupon_usage`**
   - `id INTEGER PRIMARY KEY AUTOINCREMENT`
   - `coupon_id INTEGER`
   - `user_id INTEGER`
   - `used_at DATETIME DEFAULT CURRENT_TIMESTAMP`
4. **`users`**
   - `id INTEGER PRIMARY KEY AUTOINCREMENT`
   - `name TEXT`
   - `email TEXT` *(Không có ràng buộc `UNIQUE`)*
   - `password TEXT` *(Lưu plaintext)*
   - `role TEXT DEFAULT 'user'`
   - `login_attempts INTEGER DEFAULT 0`
   - `locked_until DATETIME`
   - `reset_token TEXT`
   - `shipping_address TEXT`
   - `phone TEXT`
5. **`products`**
   - `id INTEGER PRIMARY KEY AUTOINCREMENT`
   - `name TEXT`
   - `price INTEGER`
   - `description TEXT`
   - `imageUrl TEXT`
   - `category_id INTEGER`
6. **`orders`**
   - `id INTEGER PRIMARY KEY AUTOINCREMENT`
   - `user_id INTEGER`
   - `total_amount INTEGER`
   - `status TEXT DEFAULT 'pending'`
   - `shipping_address TEXT`
   - `created_at DATETIME DEFAULT CURRENT_TIMESTAMP`

### 3.2 Mối quan hệ dữ liệu & Lưu trữ ngoài DB

```text
categories (1) ──< products (N)       [products.category_id -> categories.id]
users      (1) ──< orders (N)         [orders.user_id -> users.id]
users      (1) ──< coupon_usage (N)   [coupon_usage.user_id -> users.id]
coupons    (1) ──< coupon_usage (N)   [coupon_usage.coupon_id -> coupons.id]
```

**Các đặc điểm kiến trúc cần lưu ý:**
- **Không khai báo Foreign Key ở tầng DB:** Không có từ khóa `FOREIGN KEY ... REFERENCES` nào trong `CREATE TABLE` và không bật `PRAGMA foreign_keys = ON`. Hệ thống không kiểm tra tính toàn vẹn tham chiếu (ví dụ: xóa `coupon` không xóa `coupon_usage`, tạo `product` với `category_id` không tồn tại vẫn thành công).
- **Không có bảng `order_items`:** Bảng `orders` chỉ lưu `total_amount`, `status`, `shipping_address`, `created_at`. Danh sách sản phẩm (`items`) do client gửi lên ở `POST /api/checkout` bị bỏ qua hoàn toàn.
- **Giỏ hàng lưu In-Memory (`const userCarts = {}` tại `backend/server.js#L14`):** Không lưu vào SQLite và bị mất toàn bộ khi backend restart.

### 3.3 Seed Scripts & Cơ chế Reset DB tự động

- **Hành vi khởi tạo trong `backend/database.js#L117`:** Hàm `initDatabase()` được gọi **vô điều kiện** ở cấp module mỗi khi `server.js` thực thi `require("./database")`. Hàm này chạy `DROP TABLE IF EXISTS` cho cả 6 bảng, tạo lại bảng và chèn seed mặc định:
  - **2 Users:** `admin@eshop.com` / `Admin123!` (`role = 'admin'`, `id = 1`) và `test@eshop.com` / `Test1234!` (`role = 'user'`, `id = 2`). *(Lưu ý: `setup_guide.md#L105` ghi nhầm mật khẩu Admin là `admin123`, trong khi `README.md` và `database.js` đều dùng `Admin123!`.)*
  - **3 Categories:** `Điện thoại` (1), `Laptop` (2), `Phụ kiện` (3).
  - **5 Products:** iPhone 15 Pro Max (`30,000,000`, cat 1), Samsung Galaxy S24 Ultra (`28,000,000`, cat 1), MacBook Pro M3 (`45,000,000`, cat 2), AirPods Pro 2 (`6,000,000`, cat 3), Keychron Q1 (`4,000,000`, cat 3).
  - **4 Coupons:** `SAVE10` (`percent`, 10, min `300000`, `2099-12-31`, max 1), `BIGBUY` (`fixed`, 50000, min `500000`, `2099-12-31`, max 1), `VIP100` (`fixed`, 100000, min `300000`, `2099-12-31`, max 2), `EXPIRED` (`percent`, 20, min `100000`, `2020-01-01`, max 1).
  - **0 Orders**, **0 Coupon Usage**.
- **Seed Scripts bổ sung (`scripts/`):**
  - `scripts/seed_performance_users.js`: Nạp/cập nhật 500 tài khoản từ `data/users.csv` vào `backend/database.sqlite` và test `POST /api/login` với `perf_user_001@eshop.com`.
  - `scripts/reset_account_lockout.js`: Đặt lại `login_attempts = 0, locked_until = NULL` cho toàn bộ bảng `users`.

---

## 4. Authentication, Authorization & Security Mechanisms

### 4.1 Authentication & Token Lifecycle

- **Cơ chế:** Stateless JWT (`jsonwebtoken`), sử dụng secret hardcode `SECRET_KEY = "super_secret_key_that_should_not_be_here"` (`backend/server.js#L9`).
- **Tạo Token (`POST /api/login`, `server.js#L51`):**
  ```javascript
  const token = jwt.sign({ id: user.id, role: user.role }, SECRET_KEY);
  ```
  Token **không có thời hạn hết hạn (`expiresIn`)**.
- **Xác thực Mật khẩu:** Lưu trữ và so sánh **plaintext** (`user.password === password`, `server.js#L46`). `POST /api/register` không validate định dạng email, độ mạnh mật khẩu, hay tính duy nhất của email.
- **Khóa tài khoản (`POST /api/login`, `server.js#L53-L63`):** Mỗi lần sai tăng `login_attempts` lên **`+ 2`** (đặc tả FR-02 yêu cầu `+ 1`) và khóa **`180000` ms = 3 phút** khi `newAttempts >= 3` (đặc tả FR-02 yêu cầu **30 giây**).
- **Quên mật khẩu (`POST /api/forgot-password`, `server.js#L68-L85`):** Sinh mã `resetToken` **4 chữ số** (`1000..9999`) và trả thẳng trong JSON response; đặc tả FR-03/SEC-07 yêu cầu **6 chữ số** và có thời hạn.

### 4.2 User Roles, Permissions & Middleware

- **Roles trong hệ thống:** `'admin'` và `'user'` (giá trị mặc định khi tạo user mới là `'user'`).
- **Middleware duy nhất (`authenticateToken`, `backend/server.js#L100-L110`):**
  - Đọc `req.headers["authorization"]` theo dạng `Bearer <token>`.
  - Thiếu token → `401 {"error": "Unauthorized"}`.
  - `jwt.verify` lỗi → `403 {"error": "Forbidden"}`.
  - Thành công → gán `req.user = user` (`{ id, role, iat }`) và gọi `next()`.
- **Lỗ hổng Phân quyền (Broken Access Control / Missing RBAC):**
  - **Không có middleware kiểm tra `req.user.role === 'admin'`** ở bất kỳ route nào trên backend. Việc phân quyền Admin hiện chỉ kiểm tra ở phía UI (`frontend-admin/src/App.jsx#L65`).
  - Các route `/api/admin/*`, `/api/categories` (`POST/PUT/DELETE`), `/api/coupons` (`GET`) chỉ gắn `authenticateToken` → **User thường có JWT hợp lệ vẫn gọi được toàn bộ Admin API**.
  - Các route `POST /api/products`, `PUT /api/products/:id`, `DELETE /api/products/:id` và `GET /api/orders/:id` **không gắn `authenticateToken`** → **truy cập ẩn danh không cần token**.
  - `PUT /api/users/me` (`server.js#L119-L127`) cho phép client gửi `"role": "admin"` trong body để tự nâng quyền (Privilege Escalation).

### 4.3 Security Mechanisms khác

- **CORS:** `app.use(cors())` mở toàn bộ origin.
- **SQL Injection & Error Exposure:** `GET /api/products?search=...` nối chuỗi trực tiếp (`SELECT * FROM products WHERE name LIKE '%${searchQuery}%'`, `server.js#L144`) và trả về HTML raw error (`<h1>Database Error</h1><p>${err.message}</p>`).
- **Sensitive Data Exposure:** `POST /api/login` và `GET /api/users/me` trả về toàn bộ object `user` bao gồm trường `password` plaintext.
- **Thiếu phòng vệ:** Không có rate limiting, không có Helmet headers, không có input schema validation middleware.

---

## 5. Phân tích chi tiết API & Đối chiếu Spec vs Implementation

### 5.1 Tổng hợp các Source Files liên quan đến 3 Features đã chọn

| Feature | Backend Source | Frontend Web / Admin / Mobile | Docs & Test Cases hiện có |
| --- | --- | --- | --- |
| **FR-06: Product detail view** | `backend/server.js#L141-L165`, `#L243-L247`, `#L290-L295`; `backend/database.js#L64-L71` | `frontend-web/src/pages/ProductDetail.jsx`, `frontend-web/src/context/CartContext.jsx`, `frontend-mobile/App.js#L113-L153, #L536-L588` | `README.md#L83-L88`, `api_specification.md#L80-L85`, `tests/test-cases/FR-06: Product detail view/`, `bug-report/#1..#6.md` |
| **FR-11: Order history view (user)** | `backend/server.js#L311-L349`, `#L525-L568`; `backend/database.js#L74-L81` | `frontend-web/src/pages/Profile.jsx`, `frontend-mobile/App.js#L171-L184, #L312-L340` | `README.md#L141-L169`, `api_specification.md#L139-L148`, `tests/test-cases/FR-11: Order history view/`, `bug-report/#7.md` |
| **FR-17: Coupon management (CRUD)** | `backend/server.js#L356-L360`, `#L457-L488`; `backend/database.js#L29-L46` | `frontend-admin/src/App.jsx#L25-L32, #L51-L52, #L612-L775` | `README.md#L174-L180, #L213-L217`, `api_specification.md#L165-L167, #L201-L214`, `tests/test-cases/FR-17: Coupon management (CRUD)/`, `bug-report/#8..#15.md` |

---

### 5.2 FR-06: Product detail view (Pool A)

- **Endpoints liên quan:**
  - `GET /api/products/:id` (Public — `server.js#L159-L165`)
  - `GET /api/products` (Public, hỗ trợ `?search=` — `server.js#L141-L157`)
  - `GET /api/categories` (Public — `server.js#L243-L247`)
  - `POST /api/cart` (Auth required — `server.js#L290-L295`)

- **Sai khác giữa Đặc tả (`README.md` / `api_specification.md`) và Implementation:**
  1. **Mã HTTP & body khi sản phẩm không tồn tại (`GET /api/products/:id`):** Thực tế trả về `200 OK` với `{}` (`server.js#L161`), không trả về `404 Not Found`.
  2. **Kiểu dữ liệu `price` không nhất quán (`GET /api/products/:id`):** Với sản phẩm có `id` chẵn (`row.id % 2 === 0`, ví dụ `id = 2, 4`), backend ép `row.price = row.price.toString()` (kiểu `string`), trong khi `id` lẻ trả về `number` (`server.js#L162`).
  3. **Thiếu thông tin Danh mục (`category_name`):** FR-06 yêu cầu hiển thị Danh mục, nhưng `GET /api/products/:id` chỉ `SELECT * FROM products` nên chỉ trả về `category_id`, không join bảng `categories`.
  4. **Không xử lý lỗi SQLite:** Callback `(err, row)` không kiểm tra `err`.
  5. **Liên quan đến giỏ hàng từ màn hình Product Detail (`POST /api/cart`):**
     - `ProductDetail.jsx` trên Web lưu giỏ hàng ở client state (`CartContext.jsx`), **không gọi** `POST /api/cart`, đồng thời cố tình bỏ qua lần bấm đầu tiên (`clickCount === 0`, `ProductDetail.jsx#L22-L25`).
     - Ở tầng API, `POST /api/cart` không validate `quantity` (chấp nhận `<= 0`, số thực, chuỗi, hoặc thiếu trường) và push trực tiếp vào mảng `userCarts[userId]` (không cộng dồn số lượng khi trùng sản phẩm như FR-07 quy định).

---

### 5.3 FR-11: Order history view (user) (Pool B)

- **Endpoints liên quan:**
  - `GET /api/orders/my-orders` (Auth required — `server.js#L311-L319`)
  - `GET /api/orders/:id` (**Không có middleware Auth** — `server.js#L344-L349`)
  - `PUT /api/orders/:id/cancel` (Auth required — `server.js#L321-L342`)
  - *(Endpoints hỗ trợ tạo/chuyển trạng thái test data)*: `POST /api/checkout` (`server.js#L297-L309`), `PUT /api/admin/orders/:id/status` (`server.js#L525-L568`).

- **Sai khác giữa Đặc tả (`README.md` / `api_specification.md`) và Implementation:**
  1. **Lỗ hổng IDOR / Thiếu xác thực trên `GET /api/orders/:id`:**
     - `api_specification.md` mục 4 ghi rõ `*Yêu cầu Header: Authorization: Bearer <token>*` và FR-11 quy định *"Người dùng chỉ xem được đơn hàng của chính mình"*.
     - Thực tế `GET /api/orders/:id` (`server.js#L344-L349`) **không dùng `authenticateToken`** và **không kiểm tra `user_id`**. Bất kỳ ai (kể cả chưa đăng nhập) đều xem được đơn hàng của user khác.
  2. **Vi phạm Order State Machine ở `PUT /api/orders/:id/cancel`:**
     - FR-10/FR-11 quy định user chỉ được hủy đơn ở trạng thái `pending` hoặc `confirmed`; không được hủy khi đang `shipping`.
     - Thực tế `server.js#L329` chỉ chặn `delivered` và `canceled`, cho phép user hủy đơn khi đang `shipping` (chính source code có comment ghi chú lỗi này tại dòng 328).
  3. **Thiếu dữ liệu chi tiết sản phẩm trong đơn hàng:** Do không có bảng `order_items`, `GET /api/orders/my-orders` và `GET /api/orders/:id` chỉ trả về thông tin tổng hợp (`id`, `user_id`, `total_amount`, `status`, `shipping_address`, `created_at`).
  4. **Sai khác ở endpoint phụ trợ test data (`POST /api/checkout` & `PUT /api/admin/orders/:id/status`):**
     - `POST /api/checkout` tin tưởng `total_amount` từ client gửi lên thay vì tự tính lại (vi phạm FR-08).
     - `PUT /api/admin/orders/:id/status` cho phép chuyển từ `canceled` → `delivered` (`server.js#L550-L551`), vi phạm trạng thái kết thúc của FR-10.
  5. **Không xử lý lỗi DB:** Callback `db.all` / `db.get` / `db.run` trong các route orders không kiểm tra `err`.

---

### 5.4 FR-17: Coupon management (CRUD) (Pool C)

- **Endpoints liên quan:**
  - `GET /api/coupons` (Auth required, **không check role admin** — `server.js#L356-L360`)
  - `POST /api/admin/coupons` (Auth required, **không check role admin** — `server.js#L457-L481`)
  - `DELETE /api/admin/coupons/:id` (Auth required, **không check role admin** — `server.js#L483-L488`)
  - *(Lưu ý: `api_specification.md` và `README.md` FR-17 chỉ định nghĩa Thêm / Xem / Xóa — không có endpoint `PUT /api/admin/coupons/:id` hay `GET /api/coupons/:id`.)*
  - *(Endpoint liên quan gián tiếp)*: `POST /api/apply-coupon` (`server.js#L363-L441`) và `POST /api/coupon-usage` (`server.js#L444-L454`).

- **Sai khác giữa Đặc tả (`README.md` / `api_specification.md`) và Implementation:**
  1. **Thiếu kiểm tra quyền Admin (RBAC) ở cả 3 API:**
     - FR-12, SEC-03 và `api_specification.md` (§5.2, §6.4) yêu cầu `role = 'admin'` trong JWT.
     - Thực tế cả `GET /api/coupons`, `POST /api/admin/coupons`, `DELETE /api/admin/coupons/:id` chỉ chạy `authenticateToken` → **User thường có JWT hợp lệ vẫn xem, tạo và xóa coupon được**.
  2. **Không validate input khi tạo coupon (`POST /api/admin/coupons`):**
     - FR-17 yêu cầu: `code` (bắt buộc, duy nhất), `type` (`percent`/`fixed`), `discount_value` (dương > 0), `expired_at` (bắt buộc), `min_order_amount` (`>= 0`), `max_uses_per_user` (`>= 1`).
     - Thực tế backend không validate trường nào:
       - Chấp nhận `code` rỗng/null, `type` tùy ý (ngoài `percent`/`fixed`).
       - Chấp nhận `discount_value` âm, bằng `0`, số thực hoặc chuỗi.
       - Chấp nhận `min_order_amount` âm hoặc null.
       - Chấp nhận `expired_at` trong quá khứ, sai định dạng ngày hoặc null.
       - Chấp nhận `max_uses_per_user` âm; nếu truyền `0` hoặc `null`, biểu thức `max_uses_per_user || 1` tự gán thành `1`.
     - Khi trùng `code`, SQLite ném lỗi `SQLITE_CONSTRAINT` và backend trả về `500` thay vì `400`/`409`.
     - Tạo thành công trả về `200 OK` thay vì `201 Created`.
  3. **Xóa coupon không tồn tại vẫn trả `200 OK` (`DELETE /api/admin/coupons/:id`):**
     - Backend không kiểm tra `this.changes === 0`, nên xóa `:id` không tồn tại vẫn trả `200 {"message": "Coupon deleted"}` thay vì `404 Not Found`.
  4. **Không xử lý lỗi DB ở `GET /api/coupons`:** Callback `db.all` không kiểm tra `err`.
  5. **Sai khác ở endpoint liên quan (`POST /api/apply-coupon`):** Nếu kiểm thử tích hợp sau khi tạo coupon mới, cần lưu ý `POST /api/apply-coupon` không yêu cầu JWT, dùng `total_amount > min_order_amount` thay vì `>=`, và tính nhầm giảm giá `percent` là `total_amount * (1 - discount_value)` (`server.js#L400`).

---

## 6. Testing Infrastructure & Test Data hiện có

1. **Automated API/Unit Test Framework:** **Chưa có**. `backend/package.json` chỉ có script mặc định `"test": "echo \"Error: no test specified\" && exit 1"`. Không có Jest, Mocha, Supertest, Vitest, hay Pytest suite trong repo.
2. **Manual Test Cases (`tests/`):** Đã có sẵn **53 test cases** dạng Markdown từ các bài tập trước (HW02/HW03) cho đúng 3 tính năng đã chọn:
   - `FR-06`: 9 Web + 9 Mobile test cases.
   - `FR-11`: 5 test cases.
   - `FR-17`: 30 test cases.
   - `bug-report/`: 15 báo cáo lỗi (`#1.md`–`#15.md`) ghi nhận các bug GUI/Validation/Business logic tìm thấy trước đó.
3. **Performance Test Assets (HW05):**
   - `23120268_Load_20261118.jmx`, `23120268_Stress_20261118.jmx`, `23120268_Spike_20261118.jmx` và các file `.jtl`.
   - `docs/performance/API_INVENTORY.md` đã liệt kê chi tiết toàn bộ endpoints của SUT.
   - Bộ dữ liệu `data/*.csv` và scripts `scripts/seed_performance_users.js`, `scripts/reset_account_lockout.js`.
4. **Công cụ sẵn sàng trên máy để thực thi API Testing (HW06):**
   - `newman` (có sẵn trên PATH) hoặc Node.js scripts / Jest / Supertest / Python `requests` + `pytest` (tùy công cụ được chọn ở bước thiết kế kế hoạch).

---

## 7. Hướng dẫn khởi chạy SUT (Ứng dụng)

### 7.1 Kiểm tra tiên quyết trước khi chạy (Cảnh báo thực tế trên môi trường hiện tại)

1. **Port 3000 đang bị chiếm dụng:** Qua kiểm tra thực tế (`ss -tlnp` & `curl -i http://localhost:3000/api/products`), hiện đang có một tiến trình Vite khác (`node /app/node_modules/.bin/vite --host 0.0.0.0 --port 3000`, PID `4772`, chạy dưới quyền `root`) lắng nghe trên cổng `3000`. Nếu chạy `node server.js` trực tiếp lúc này sẽ gặp lỗi `EADDRINUSE` vì `backend/server.js#L8` hardcode `const PORT = 3000;` (không đọc `process.env.PORT`). Cần giải phóng port `3000` (hoặc xử lý xung đột port) trước khi chạy API test vào `http://localhost:3000`.
2. **Không dùng `run_servers.sh` nguyên bản:** File `run_servers.sh` chạy `killall node` và hardcode đường dẫn macOS `/Users/hanhtran/Downloads/EShop/...`.
3. **Rủi ro mất dữ liệu `backend/database.sqlite` khi khởi động Backend:** Vì `backend/database.js#L117` gọi `initDatabase()` mỗi lần `node server.js` khởi động, toàn bộ 502 users và 4,031 orders hiện có trong `backend/database.sqlite` sẽ bị `DROP TABLE` và reset về seed mặc định (2 users, 3 categories, 5 products, 4 coupons, 0 orders). Nếu cần giữ bản snapshot từ HW05, nên sao lưu file `backend/database.sqlite` trước khi khởi chạy `node server.js`.

### 7.2 Các lệnh chính xác để khởi chạy SUT

**1. Khởi chạy Backend API (bắt buộc cho API Testing):**
```bash
cd /home/hung/26-27/Kiem_thu/eshop-sut/backend
npm install          # Chỉ cần nếu node_modules chưa đầy đủ
node server.js       # Tự động chạy initDatabase() -> tạo & seed lại database.sqlite, listen port 3000
```
*(Nếu chỉ muốn reset/seed lại DB thủ công mà không chạy server: `cd /home/hung/26-27/Kiem_thu/eshop-sut/backend && node database.js`.)*

**2. (Tùy chọn) Nạp thêm 500 user từ bộ dữ liệu HW05 (sau khi Backend đã chạy):**
```bash
cd /home/hung/26-27/Kiem_thu/eshop-sut
node scripts/seed_performance_users.js
```

**3. (Tùy chọn) Mở khóa tài khoản nếu bị lockout trong quá trình test login sai:**
```bash
cd /home/hung/26-27/Kiem_thu/eshop-sut
node scripts/reset_account_lockout.js
```

**4. (Tùy chọn) Khởi chạy Frontend Web & Web Admin (nếu cần đối chiếu UI):**
```bash
# Terminal 2 - Frontend Web (http://localhost:5173)
cd /home/hung/26-27/Kiem_thu/eshop-sut/frontend-web && npm run dev

# Terminal 3 - Web Admin (http://localhost:5174)
cd /home/hung/26-27/Kiem_thu/eshop-sut/frontend-admin && npm run dev
```

---

## 8. Các khó khăn tiềm ẩn khi thực hiện API Testing

1. **Xung đột Port 3000 trong môi trường hiện tại:** Port `3000` đang bị tiến trình `root` (`vite --port 3000`) chiếm, trong khi `backend/server.js` hardcode `PORT = 3000` và không được phép sửa source code SUT. Cần dừng tiến trình đang giữ port `3000` hoặc kiểm tra quyền trước khi chạy suite.
2. **DB tự reset mỗi lần restart Server (`initDatabase()`):** Bất kỳ lần restart nào của `node server.js` đều xóa sạch dữ liệu cũ và reset ID tự tăng. Mặt tích cực là dễ đưa SUT về trạng thái sạch giữa các đợt test, nhưng đòi hỏi **test suite phải tự seed prerequisite data** (ví dụ: tạo đơn hàng qua `POST /api/checkout` và chuyển trạng thái qua `PUT /api/admin/orders/:id/status` để test FR-11, vì DB seed mặc định có **0 orders**).
3. **Nhiều bug có chủ đích (Intentional Bugs) gây sai lệch kỳ vọng giữa Spec và Implementation:**
   - **FR-06:** `GET /api/products/:id` trả `200 {}` cho ID không tồn tại và đổi `price` thành `string` cho ID chẵn (`id = 2, 4`). Nếu test assertion theo đúng Spec (`404` và `price` luôn là `number`), các test case này sẽ **Fail** (phát hiện bug của SUT). Cần phân tách rõ ràng giữa *Expected behavior theo Spec* và *Actual bug của SUT* khi thiết kế assertion.
   - **FR-11:** `GET /api/orders/:id` không có Auth/IDOR check; `PUT /api/orders/:id/cancel` cho phép hủy đơn `shipping`; `PUT /api/admin/orders/:id/status` cho phép `canceled -> delivered`.
   - **FR-17:** Thiếu RBAC (`user` thường tạo/xem/xóa coupon được), không validate đầu vào khi tạo coupon (giá trị âm, ngày quá khứ, rỗng, sai `type`), `DELETE` ID không tồn tại vẫn trả `200`, trùng `code` trả `500`.
4. **Cơ chế Lockout nhạy cảm (`+2` attempts, khóa `180s`):** Nếu test negative login dùng chung tài khoản `test@eshop.com` hoặc `admin@eshop.com` sai từ 2 lần trở lên (`2 * 2 = 4 >= 3`), tài khoản mặc định sẽ bị khóa 3 phút, làm fail toàn bộ các test case phía sau dùng tài khoản đó. Cần dùng tài khoản đăng ký riêng cho negative login test hoặc reset lockout.
5. **Thiếu `test_profile.js` dependency & `database.js` async serialization:** `initDatabase()` dùng `db.serialize` bất đồng bộ; nếu gửi request HTTP ngay mili-giây đầu tiên sau khi `node server.js` bật, cần đợi server in ra log và seed hoàn tất (hoặc có health/readiness check như `GET /api/products` trả về mảng 5 phần tử).
6. **Không có `PUT` / `GET :id` cho Coupon và không có `order_items`:** Cần tuân thủ đúng phạm vi API thực tế có trong `api_specification.md` và `server.js` (FR-17 chỉ có `GET /api/coupons`, `POST /api/admin/coupons`, `DELETE /api/admin/coupons/:id`), không tự suy đoán endpoint không tồn tại.
