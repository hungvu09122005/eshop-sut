# Báo cáo Tích hợp CI/CD & API Testing Automation (HW06 – GitHub Actions)

> **Lưu ý trung thực:** Các kiểm chứng dưới đây đã được **chạy xác minh thực tế trên máy cục bộ** (Local Newman Execution); **GitHub Actions trên cloud chưa được thực thi** vì các commit chưa được push lên GitHub repository từ xa. Tuyệt đối không tuyên bố GitHub Actions đã chạy thành công trước khi bạn push và quan sát kết quả thực tế trên tab **Actions**.

---

## 1. Workflow Architecture

Pipeline CI/CD được định nghĩa tại [.github/workflows/api-testing.yml](file:///home/hung/26-27/Kiem_thu/eshop-sut/.github/workflows/api-testing.yml), thực thi theo mô hình Ephemeral Self-Contained Runner (`ubuntu-latest`):

```text
[Git Push / PR / Manual Dispatch]
        │
        ▼
[1. Checkout Repo] ──► [2. Setup Node.js 20] ──► [3. Install backend & Newman/htmlextra]
        │
        ▼
[4. Validate GitHub Secrets (fail fast, no secret echo)]
        │
        ▼
[5. Start EShop Backend (node server.js) on :3000] ──► [6. Health Check Loop (GET /api/products)]
        │
        ▼
[7. Run Newman & Generate HTML/JSON Reports (reports/ci/)]
        │   ├── Exit 0 (All Assertions PASS) ──► Workflow PASS
        │   └── Exit 1 (Any Assertion FAIL)  ──► Workflow FAIL (Step 8 prints safe backend logs)
        ▼
[9. Stop Backend (always)] ──► [10. Upload Newman Reports Artifact (always, 14 days)]
```

### Tách biệt Collection cho CI Gate & Full Audit
- **CI Smoke/Regression Suite (`smoke`, mặc định trên `push`/`pull_request`):** [EShop-HW06-CI-Smoke.postman_collection.json](file:///home/hung/26-27/Kiem_thu/eshop-sut/tests/postman/collections/EShop-HW06-CI-Smoke.postman_collection.json) — Bao gồm `Common - Health Check`, `Common - Authentication`, `01_Setup`, **73 Test Cases** đã xác minh PASS thực tế trên SUT không chỉnh sửa (`18 FR06 + 33 FR11 + 22 FR17`), và `04_Cleanup`. Dùng làm **CI Gate** để **RUN 1 – PASS** đạt `100%` pass một cách trung thực mà không phải sửa source code SUT hay làm giả assertion.
- **Full Audit Suite (`full`, tùy chọn qua `workflow_dispatch`):** [EShop-HW06.postman_collection.json](file:///home/hung/26-27/Kiem_thu/eshop-sut/tests/postman/collections/EShop-HW06.postman_collection.json) — Chạy toàn bộ **144 Test Cases** (bao gồm 71 TC phát hiện 24 lỗi cố ý của SUT) khi cần chạy quét toàn diện thủ công.

---

## 2. Execution Steps (trong `.github/workflows/api-testing.yml`)

1. **Checkout Repository:** `actions/checkout@v4`.
2. **Setup Node.js Runtime:** `actions/setup-node@v4` với `node-version: '20'` và cache npm dựa trên `backend/package-lock.json`.
3. **Install Backend & Newman Dependencies:** Chạy `cd backend && npm ci` và cài global `newman`, `newman-reporter-htmlextra`.
4. **Validate Required GitHub Secrets:** Kiểm tra đủ 5 biến secrets không rỗng trước khi chạy (không in giá trị secret ra log).
5. **Start EShop SUT Backend:** Chạy nền `node server.js > /tmp/eshop-backend.log 2>&1 &` (tự động reset & seed SQLite sạch trên runner, lắng nghe `:3000`).
6. **Wait for Application Healthy State:** Lặp tối đa 30 lần (1 giây/lần) gọi `curl` tới `http://localhost:3000/api/products` cho tới khi `Content-Type` chứa `application/json`.
7. **Execute Newman & Generate HTML/JSON Reports:** Chạy `newman run` với reporters `cli,htmlextra,json`, xuất `reports/ci/api_test_report.html` và `reports/ci/api_test_results.json`. Không dùng `continue-on-error: true` nên bất kỳ assertion nào thất bại sẽ làm step trả exit code `1` và đánh dấu Workflow **FAIL**.
8. **Print Backend Logs on Failure (`if: failure()`):** In 50 dòng cuối `/tmp/eshop-backend.log` để hỗ trợ debug.
9. **Stop EShop SUT Backend (`if: always()`):** Dừng tiến trình nền bằng PID.
10. **Upload Newman Reports as Workflow Artifacts (`if: always()`):** Dùng `actions/upload-artifact@v4` upload thư mục `reports/ci/` với tên `newman-api-test-reports-<run_number>`, giữ 14 ngày (upload cả khi workflow FAIL).

---

## 3. Configuration & Environment Variables / GitHub Secrets

Trước khi push lên GitHub, cần cấu hình trong **Repository Settings → Secrets and variables → Actions → New repository secret**:

| GitHub Secret Name | Biến môi trường Newman (`--env-var`) | Giá trị sử dụng (tài khoản mặc định SUT) |
| --- | --- | --- |
| `STUDENT_ID` | `studentId` | MSSV của bạn (ví dụ `23120268`) |
| `ESHOP_ADMIN_EMAIL` | `adminEmail` | `admin@eshop.com` |
| `ESHOP_ADMIN_PASSWORD` | `adminPassword` | Mật khẩu tài khoản Admin mặc định trong `backend/database.js` |
| `ESHOP_USER_EMAIL` | `userEmail` | `test@eshop.com` |
| `ESHOP_USER_PASSWORD` | `userPassword` | Mật khẩu tài khoản User mặc định trong `backend/database.js` |

*(Biến `baseUrl` được gán cố định `http://localhost:3000` trong workflow; không có password hoặc JWT token nào được lưu trong repository.)*

---

## 4. Kết quả Kiểm chứng Cục bộ (Local Pre-push Verification)

> Được thực thi cục bộ bằng Newman `6.2.3` vào ngày `2026-12-02` trên bản `backend/server.js` chạy ở `:3300`:

| Lần chạy cục bộ | File Collection | Trạng thái | Requests (Exec / Fail) | Assertions (Exec / Fail) | Exit Code | Báo cáo cục bộ |
| --- | --- | :---: | ---: | ---: | ---: | --- |
| **Local RUN 1 – PASS** | `EShop-HW06-CI-Smoke.postman_collection.json` | **PASS** | 232 / 0 | 322 / 0 | **`0`** | [smoke_pass_report.html](file:///home/hung/26-27/Kiem_thu/eshop-sut/reports/ci_demo_pass/smoke_pass_report.html) |
| **Local RUN 2 – FAIL** | `EShop-HW06-CI-Smoke.postman_collection.json` *(sửa 1 kỳ vọng ở `FR06-TC-001`)* | **FAIL** | 232 / 0 | 322 / **1** | **`1`** | [smoke_fail_report.html](file:///home/hung/26-27/Kiem_thu/eshop-sut/reports/ci_demo_fail/smoke_fail_report.html) |

- **Assertion cố tình tạo Failure ở RUN 2:** Tại request `[FR06-TC-001] Lấy chi tiết sản phẩm hợp lệ với ID lẻ tại biên dưới (id = 1)`, assertion `[FR06-TC-001] Valid product detail schema & values (id=1)` được sửa tạm từ:
  `pm.expect(d.name).to.eql("iPhone 15 Pro Max");`
  thành:
  `pm.expect(d.name).to.eql("iPhone 15 Pro Max [CI_DEMO_FAIL]");`
- **Lỗi thu được khi chạy RUN 2:** `AssertionError: expected 'iPhone 15 Pro Max' to deeply equal 'iPhone 15 Pro Max [CI_DEMO_FAIL]'`.
- **Đã khôi phục:** Expectation trong [EShop-HW06-CI-Smoke.postman_collection.json](file:///home/hung/26-27/Kiem_thu/eshop-sut/tests/postman/collections/EShop-HW06-CI-Smoke.postman_collection.json) đã được khôi phục nguyên trạng về `"iPhone 15 Pro Max"`.

---

## 5. Cách tái hiện Hai Lần Chạy (2 Commits riêng biệt trên GitHub Actions)

Hiện tại repository đang ở trạng thái sạch của **RUN 1 – PASS** để bạn commit & push lần 1 trước khi thực hiện commit FAIL lần 2:

### Bước 1: Commit 1 & Push (RUN 1 – PASS)
```bash
git add .github/workflows/api-testing.yml \
  tests/postman/ scripts/ docs/ .gitignore
git commit -m "ci(api): add GitHub Actions Newman workflow and HW06 test suites (RUN 1 - PASS)"
git push origin main
```
- **Expected Outcome (RUN 1):** Workflow `EShop HW06 API Testing (Newman)` chạy màu xanh (**Success**, exit code `0`), `322/322` assertions PASS, upload artifact `newman-api-test-reports-<run_number>`.

### Bước 2: Commit 2 & Push (RUN 2 – FAIL)
Sửa đúng 1 dòng kỳ vọng trong `tests/postman/collections/EShop-HW06-CI-Smoke.postman_collection.json` (không sửa bất kỳ code backend nào):
```bash
python3 - <<'EOF'
p = 'tests/postman/collections/EShop-HW06-CI-Smoke.postman_collection.json'
s = open(p).read()
old = 'pm.expect(d.name).to.eql(\\"iPhone 15 Pro Max\\");'
new = 'pm.expect(d.name).to.eql(\\"iPhone 15 Pro Max [CI_DEMO_FAIL]\\");'
assert old in s
open(p, 'w').write(s.replace(old, new, 1))
EOF

git add tests/postman/collections/EShop-HW06-CI-Smoke.postman_collection.json
git commit -m "test(ci-demo): deliberately fail FR06-TC-001 name expectation (RUN 2 - FAIL)"
git push origin main
```
- **Expected Outcome (RUN 2):** Workflow chạy màu đỏ (**Failure**, exit code `1`) tại bước `7. Execute Newman & Generate HTML/JSON Reports`, báo `AssertionError` ở `[FR06-TC-001]`, vẫn chạy bước 8–10 (`if: always()`) để upload artifact HTML report chứa bằng chứng 1 failure.

### Bước 3: Commit 3 — Khôi phục Test Expectation chính xác
```bash
python3 - <<'EOF'
p = 'tests/postman/collections/EShop-HW06-CI-Smoke.postman_collection.json'
s = open(p).read()
bad = 'pm.expect(d.name).to.eql(\\"iPhone 15 Pro Max [CI_DEMO_FAIL]\\");'
orig = 'pm.expect(d.name).to.eql(\\"iPhone 15 Pro Max\\");'
assert bad in s
open(p, 'w').write(s.replace(bad, orig, 1))
EOF

git add tests/postman/collections/EShop-HW06-CI-Smoke.postman_collection.json
git commit -m "test(ci): restore exact FR06-TC-001 expectation after RUN 2 demo"
git push origin main
```
- **Expected Outcome (After Restore):** Workflow quay lại trạng thái xanh (**Success**).

---

## 6. Evidence bạn cần chụp từ GitHub Actions

1. **GitHub Secrets Configuration:** Ảnh màn hình trang *Settings → Secrets and variables → Actions* hiển thị 5 secrets đã cấu hình (`STUDENT_ID`, `ESHOP_ADMIN_EMAIL`, `ESHOP_ADMIN_PASSWORD`, `ESHOP_USER_EMAIL`, `ESHOP_USER_PASSWORD`) — giá trị được che kín.
2. **RUN 1 – PASS:**
   - Danh sách Actions hiển thị Commit 1 trạng thái **Green Checkmark (Success)**.
   - Log bước `7. Execute Newman` hiển thị bảng tóm tắt `0 failed` và danh sách checks với `X-Student-Id`.
   - Mục **Artifacts** hiển thị `newman-api-test-reports-<run_number>` và ảnh mở file `api_test_report.html`.
3. **RUN 2 – FAIL:**
   - Danh sách Actions hiển thị Commit 2 trạng thái **Red Cross (Failure)**.
   - Log bước `7. Execute Newman` hiển thị `1 failed` tại `[FR06-TC-001] Valid product detail schema & values (id=1)` và exit code `1`.
   - Ảnh tải/mở `api_test_report.html` từ artifact của RUN 2 hiển thị 1 failure thực tế.
4. **Restore Commit (Commit 3):** Ảnh trạng thái Workflow quay lại **Green (Success)** sau khi khôi phục expectation.
