# EShop HW06 — Postman & Newman API Testing Suite

Bộ kiểm thử API tự động cho 3 tính năng **FR-06**, **FR-11**, **FR-17** (gồm **144 Final Ready Test Cases** sau khi kiểm toán và mở rộng), được xây dựng bằng Postman Collection v2.1.0 và Newman CLI.

---

## 1. Cấu trúc Thư mục

```text
tests/postman/
├── collections/
│   └── EShop-HW06.postman_collection.json   # Collection chính (5 folders chuẩn)
├── environments/
│   └── EShop-HW06.postman_environment.json  # Environment (không chứa secrets / studentId mẫu)
├── data/
│   ├── fr06_test_data.csv                   # Data-driven cho FR06 (Positive, Boundary, Negative, Security)
│   ├── fr11_test_data.csv                   # Data-driven cho FR11 (Auth states, Roles, IDOR, States)
│   └── fr17_test_data.csv                   # Data-driven cho FR17 (CRUD, Boundaries, Roles, Duplicates)
├── scripts/
│   ├── pre_request_student_header.js        # Pre-request gắn & log X-Student-Id
│   ├── common_assertions.js                 # Global assertions & console logging
│   ├── test_data_management.js              # Helpers theo dõi & dọn dẹp tài nguyên tạo bởi test
│   └── run_newman.sh                        # Script chạy toàn bộ collection & data-driven qua Newman
└── README.md
```

---

## 2. Cấu trúc Postman Collection (`EShop-HW06`)

Collection gồm đúng 5 thư mục cấp 1:
1. `Common - Health Check` (2 requests kiểm tra backend `/api/products`, `/api/categories`)
2. `Common - Authentication` (`[AUTH-001]` Login Admin lưu `adminToken`, `[AUTH-002]` Login User lưu `userToken`)
3. `FR06 - Product Detail View` (`01_Setup`, `02_Test_Cases` [48 TCs], `03_Data_Driven_Templates`, `04_Cleanup`)
4. `FR11 - Order History View` (`01_Setup`, `02_Test_Cases` [46 TCs], `03_Data_Driven_Templates`, `04_Cleanup`)
5. `FR17 - Coupon Management` (`01_Setup`, `02_Test_Cases` [50 TCs], `03_Data_Driven_Templates`, `04_Cleanup`)

> **Lưu ý:** Trong môi trường hiện tại, không có Secret hay Student ID nào được hardcode trong Git. Bạn phải cung cấp `studentId`, `adminEmail`, `adminPassword`, `userEmail`, `userPassword` tại thời điểm chạy (qua Postman UI hoặc Newman `--env-var`).

---

## 3. Hướng dẫn Import & Thực thi

### Cách 1: Thực thi bằng Postman GUI (Collection Runner)
1. Mở Postman → **Import** → chọn:
   - [EShop-HW06.postman_collection.json](file:///home/hung/26-27/Kiem_thu/eshop-sut/tests/postman/collections/EShop-HW06.postman_collection.json)
   - [EShop-HW06.postman_environment.json](file:///home/hung/26-27/Kiem_thu/eshop-sut/tests/postman/environments/EShop-HW06.postman_environment.json)
2. Chọn Environment **EShop-HW06 Environment** ở góc trên bên phải.
3. Điền các giá trị **Current Value** (không lưu vào Initial Value nếu commit Git):
   - `baseUrl`: `http://localhost:3000`
   - `studentId`: `<MSSV của bạn>`
   - `adminEmail`, `adminPassword` (tài khoản Admin trong `backend/database.js`)
   - `userEmail`, `userPassword` (tài khoản User trong `backend/database.js`)
4. Mở **View → Show Postman Console** (hoặc `Ctrl+Alt+C`) để xem log xác nhận `X-Student-Id` cho từng request (phục vụ chụp screenshot bằng chứng).
5. Nhấn chuột phải vào Collection `EShop-HW06` → **Run collection** → chọn toàn bộ hoặc từng folder cần chạy.

### Cách 2: Thực thi bằng Newman CLI
Đảm bảo Backend EShop đang chạy tại `http://localhost:3000` (`cd backend && node server.js`):

```bash
# Chạy toàn bộ Collection (144 test cases + Setup/Cleanup)
newman run tests/postman/collections/EShop-HW06.postman_collection.json \
  -e tests/postman/environments/EShop-HW06.postman_environment.json \
  --env-var "studentId=<YOUR_STUDENT_ID>" \
  --env-var "adminEmail=<ADMIN_EMAIL>" \
  --env-var "adminPassword=<ADMIN_PASSWORD>" \
  --env-var "userEmail=<USER_EMAIL>" \
  --env-var "userPassword=<USER_PASSWORD>" \
  --reporters cli

# Chạy Data-Driven cho từng feature với Newman (-d)
# (Lưu ý: cần chạy Common - Authentication & 01_Setup hoặc cung cấp token nếu chạy riêng DD folder)
newman run tests/postman/collections/EShop-HW06.postman_collection.json \
  --folder "FR06 - Product Detail View" \
  -e tests/postman/environments/EShop-HW06.postman_environment.json \
  -d tests/postman/data/fr06_test_data.csv \
  --env-var "studentId=<YOUR_STUDENT_ID>" \
  --reporters cli
```

Hoặc dùng script wrapper:
```bash
STUDENT_ID=<YOUR_STUDENT_ID> ADMIN_EMAIL=<...> ADMIN_PASSWORD=<...> USER_EMAIL=<...> USER_PASSWORD=<...> \
  bash tests/postman/scripts/run_newman.sh
```

---

## 4. Postman Features Report (Khai báo trung thực các tính năng đã triển khai)

| Postman Feature | Trạng thái triển khai | Chi tiết thực tế trong `tests/postman/` |
| --- | :---: | --- |
| **Collections** | **Đã triển khai** | `EShop-HW06.postman_collection.json` (v2.1.0) gồm 5 folders chính và sub-folders `01_Setup`, `02_Test_Cases`, `03_Data_Driven_Templates`, `04_Cleanup`. |
| **Environments** | **Đã triển khai** | `EShop-HW06.postman_environment.json` chứa đủ 7 biến yêu cầu (`baseUrl`, `studentId`, `adminToken`, `userToken`, `productId`, `orderId`, `couponId`) + placeholders rỗng cho login runtime. |
| **Variables** | **Đã triển khai** | Sử dụng kết hợp Environment Variables (`baseUrl`, `studentId`, `adminToken`, `userToken`, `productId`, `orderId`, `couponId`), Collection Variables (`runId`, `cleanup*Ids`, `fr11*`, `fr17*`), và Iteration Data (`pm.iterationData`). |
| **Pre-request Scripts** | **Đã triển khai** | Collection-level Pre-request Script tự động gắn/ghi đè `X-Student-Id: {{studentId}}` cho mọi request và ghi Console Log; request-level Pre-request Script sinh `runId`, JWT giả mạo bằng `CryptoJS`, và điều hướng data-driven request. |
| **Post-response Scripts (Tests)** | **Đã triển khai** | Collection-level global assertions (`X-Student-Id` present, `responseTime < 2000ms`, console logging) và test assertions ánh xạ 1-1 theo `[TC_ID]` kiểm tra status code, JSON schema, data types, business rules, security (`SEC-01`..`SEC-07`), IDOR, RBAC, và cleanup sweep. |
| **Collection Runner / Newman** | **Đã triển khai** | Collection thiết kế chạy tuần tự qua Collection Runner hoặc Newman CLI kèm `01_Setup` cô lập và `04_Cleanup` tự động; hỗ trợ `run_newman.sh`. |
| **Data-driven Testing** | **Đã triển khai** | 3 file dữ liệu CSV ngoài (`fr06_test_data.csv`, `fr11_test_data.csv`, `fr17_test_data.csv`) và các template request trong `03_Data_Driven_Templates` đọc `pm.iterationData`. |
| **Mock Servers** | **Chưa triển khai** | Không cấu hình Postman Mock Server vì kiểm thử nhắm trực tiếp vào Backend SUT thật (`http://localhost:3000`). |
| **Monitors** | **Chưa triển khai** | Không cấu hình Postman Cloud Monitor (chạy cục bộ bằng Postman Desktop / Newman CLI). |
| **Workspaces** | **Chưa triển khai** | Không cấu hình/sync Postman Cloud Workspace; toàn bộ artifacts lưu dạng file JSON/CSV/JS chuẩn hóa trong Git repository. |
