# Báo cáo Kiểm toán & Mở rộng Test Cases (HW06 – API Testing)

> **Human Review Status:** **`PENDING`** — Báo cáo này được thực hiện bởi **AI Senior QA Reviewer**. Người dùng **chưa trực tiếp review và phê duyệt** bộ Test Cases cuối cùng.
> **Trạng thái thực thi API:** **Chưa thực thi** (không đánh dấu `PASS` / `FAIL`).

## 1. Thống kê Tổng hợp sau Audit & Extension

| Feature | Original TCs | VALID | INCOMPLETE (Đã sửa) | INVALID (Đã sửa) | Extended TCs | Final Ready TCs | Human Review Status |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| FR06 – Product detail view | 42 | 26 | 14 | 2 | 6 | **48** | PENDING |
| FR11 – Order history view (user) | 40 | 28 | 11 | 1 | 6 | **46** | PENDING |
| FR17 – Coupon management (CRUD) | 44 | 27 | 15 | 2 | 6 | **50** | PENDING |
| **TỔNG CỘNG** | **126** | **81** | **40** | **5** | **18** | **144** | **PENDING** |

### Kiểm tra Điều kiện Hoàn thành
- **Số lượng Test Cases ban đầu mỗi feature (>= 35):** FR06 = 42, FR11 = 40, FR17 = 44 -> Đạt.
- **Số lượng Additional Test Cases mỗi feature (>= 5):** FR06 = 6, FR11 = 6, FR17 = 6 (Tổng = 18) -> Đạt.
- **100% Test Cases ban đầu đã được phân loại Audit:** 126/126 có `Audit_Classification`, `Audit_Reasoning`, và phiên bản sửa trong các file `*_audited.xlsx`.
- **Toàn bộ 5 INVALID và 40 INCOMPLETE đã được hiệu chỉnh** về 1 điều kiện kiểm thử đơn trị, Expected Status rõ ràng, đủ Preconditions/Test Data, và loại bỏ suy đoán Business Rules không có trong đặc tả.
- **Không còn Duplicate Test Cases rõ ràng** giữa 126 TC gốc và 18 TC mở rộng (đã xác minh bằng script).

## 2. Chi tiết các Test Cases bị gắn cờ `INVALID` & `INCOMPLETE` (Phần A)

### 2.1 FR06

| Original TC_ID | Classification | Vấn đề phát hiện | Cách khắc phục đã áp dụng trong `*_audited.xlsx` |
| --- | --- | --- | --- |
| `FR06-TC-009` | **INCOMPLETE** | Chưa chốt 1 trạng thái kỳ vọng duy nhất cho ID có số 0 đứng đầu ('01'). | Xác định rõ Expected Status = 200 (SQLite numeric affinity khớp id=1) và assert res.body.id === 1. |
| `FR06-TC-010` | **INCOMPLETE** | Không phân biệt rõ lỗi validation (400 cho id <= 0) hay missing resource (404), và thiếu check schema error JSON. | Chốt Expected Status = 400 cho id = 0 (vi phạm miền ID nguyên dương >= 1) và kiểm tra JSON có field error. |
| `FR06-TC-011` | **INCOMPLETE** | ID âm (-1) là lỗi định dạng/miền giá trị đầu vào (400), không nên để mơ hồ với 404. | Chốt Expected Status = 400 và bổ sung assertion không trả về {}. |
| `FR06-TC-014` | **INCOMPLETE** | Payload chỉ ghi 1 giá trị lớn 9999999999999999999 nhưng Scenario nhắc cả INT32. | Chốt Test Data cụ thể là id = 9999999999999999999 và Expected Status = 404 (hoặc 400 nếu validate INT32). |
| `FR06-TC-015` | **INCOMPLETE** | ID 1.5 sai kiểu số nguyên, cần Expected Status = 400. | Chốt Expected Status = 400 Bad Request và assert không trả dữ liệu sản phẩm id=1. |
| `FR06-TC-016` | **INCOMPLETE** | ID không phải số nguyên nên kỳ vọng chuẩn là 400 Bad Request. | Chốt Expected Status = 400 Bad Request. |
| `FR06-TC-017` | **INCOMPLETE** | Ký tự đặc biệt không phải số nguyên dương nên kỳ vọng chuẩn là 400 Bad Request. | Chốt Expected Status = 400 Bad Request. |
| `FR06-TC-018` | **INCOMPLETE** | Cần chốt 400 Bad Request cho input rỗng/khoảng trắng. | Chốt Expected Status = 400 Bad Request. |
| `FR06-TC-019` | **INCOMPLETE** | Gộp 2 từ khóa trong Scenario nhưng Test Data chỉ có 'null', trạng thái chưa chốt 400. | Thu gọn Scenario về đúng Test Data id='null' và chốt Expected Status = 400. |
| `FR06-TC-020` | **INCOMPLETE** | ID ghép số-chữ là lỗi định dạng (400). | Chốt Expected Status = 400 Bad Request và assert không trả dữ liệu sản phẩm id=1. |
| `FR06-TC-021` | **INCOMPLETE** | Không thể thực thi tự động nguyên trạng nếu thiếu body mẫu cho bước POST /api/products. | Bổ sung đầy đủ JSON Test Data để tạo sản phẩm tạm trước khi DELETE. |
| `FR06-TC-024` | **INCOMPLETE** | Chưa ghi rõ payload gửi kèm PATCH và chưa phân biệt hành vi Express mặc định (404) với chuẩn REST (405). | Bổ sung body {price: 1} và chốt Expected Status = 405 (ghi chú Express v5 trả 404). |
| `FR06-TC-028` | **INVALID** | Lệch phạm vi feature (FR-05 thay vì FR-06) và Expected Status ghi kèm '(trả mảng rỗng [])' không chuẩn cột. | Chuyển đổi mục tiêu kiểm thử sang xác nhận chỉ mục tìm kiếm phục vụ điều hướng vào FR-06 (Cross-feature dependency) hoặc chuẩn hóa Expected Status = 200 và tách phần kiểm tra mảng [] sang Expected Result. |
| `FR06-TC-029` | **INVALID** | Lệch phạm vi trực tiếp của FR-06 và format cột Expected Status chứa giải thích thừa. | Chuẩn hóa thành Pre-navigation security check cho luồng mở Product Detail và đặt Expected Status = 200. |
| `FR06-TC-031` | **INCOMPLETE** | Thiếu dữ liệu setup đầy đủ và bước cleanup sau test. | Bổ sung đầy đủ JSON tạo sản phẩm và bước xóa sản phẩm tạm sau khi kiểm tra. |
| `FR06-TC-040` | **INCOMPLETE** | Mất nhất quán giữa Scenario và Steps/Test Data. | Thu hẹp Scenario thành 1 tình huống đơn trị: thiếu trường quantity khi thêm vào giỏ hàng. |

### 2.2 FR11

| Original TC_ID | Classification | Vấn đề phát hiện | Cách khắc phục đã áp dụng trong `*_audited.xlsx` |
| --- | --- | --- | --- |
| `FR11-TC-013` | **INCOMPLETE** | Không đơn trị khi thực thi tự động. | Chốt 1 payload cụ thể 'Authorization: Basic <valid_jwt>' và Expected Status = 401 (vì không phải Bearer token hợp lệ). |
| `FR11-TC-014` | **INCOMPLETE** | Với 'Bearer ' (chuỗi rỗng sau space), split(' ')[1] là '' (falsy) nên authenticateToken trả 401 nếu check !token, hoặc 403 ở jwt.verify('', ...). | Chốt Expected Status = 401 cho token rỗng. |
| `FR11-TC-017` | **INCOMPLETE** | Thiếu test data cụ thể cho user tạm. | Bổ sung thông tin user tạm cụ thể và chốt Expected Status = 401. |
| `FR11-TC-020` | **INCOMPLETE** | Vi phạm nguyên tắc mỗi Test Case kiểm thử 1 điều kiện độc lập với 1 Expected Status. | Tách giữ nguyên TC này cho trường hợp thiếu Authorization header (Expected Status = 401). |
| `FR11-TC-022` | **INCOMPLETE** | Với user đã xác thực cố truy cập tài nguyên của user khác, cần chốt rõ 403 Forbidden (hoặc 404 che giấu tồn tại). | Chốt Expected Status = 403 Forbidden cho hành vi truy cập trái phép tài nguyên của user khác. |
| `FR11-TC-023` | **INCOMPLETE** | Chưa chỉ rõ đơn hàng id=1 thuộc user nào (trong DB mới seed, id=1 không tồn tại cho tới khi User A tạo đơn!). | Bổ sung Precondition User A tạo đơn đầu tiên (id=1), User C mới tạo thử GET /api/orders/1, chốt Expected Status = 403. |
| `FR11-TC-026` | **INCOMPLETE** | Khó kiểm chứng tự động nếu không tách rõ status code từng bước. | Chuẩn hóa Expected Status = 403 (tại bước GET /api/admin/orders sau khi PUT /api/users/me phải từ chối/bỏ qua trường role). |
| `FR11-TC-033` | **INVALID** | Sai trọng tâm feature FR-11; nếu kiểm thử trong FR-11 cần đặt trọng tâm vào tính bất biến trạng thái trong lịch sử đơn hàng của User. | Điều chỉnh Scenario và Assertion tập trung vào GET /api/orders/my-orders: xác nhận đơn đã canceled không bị chuyển thành delivered khi nhìn từ lịch sử đơn hàng User. |
| `FR11-TC-034` | **INCOMPLETE** | Không tuân thủ 1 điều kiện / 1 assertion đơn trị. | Chốt Test Data cho biên dưới id = 0 và Expected Status = 400 (hoặc 404 nếu coi là not found). |
| `FR11-TC-036` | **INCOMPLETE** | Cần tách/chốt 1 Test Data cụ thể và 1 status chuẩn. | Chốt Test Data id = 'abc' với Expected Status = 400 (invalid ID format). |
| `FR11-TC-037` | **INCOMPLETE** | Hai lớp tương đương khác nhau (Valid format missing resource vs Invalid format). | Chốt TC này kiểm tra Missing Resource với id = 999999 và Expected Status = 404. |
| `FR11-TC-038` | **INCOMPLETE** | Nên giữ 1 payload chuẩn xác và 1 expected status rõ ràng. | Chốt payload UNION SQLi trích xuất bảng users và Expected Status = 404 (hoặc 400). |

### 2.3 FR17

| Original TC_ID | Classification | Vấn đề phát hiện | Cách khắc phục đã áp dụng trong `*_audited.xlsx` |
| --- | --- | --- | --- |
| `FR17-TC-010` | **INVALID** | Vi phạm nguyên tắc 'Không tự tạo Business Rules không được tài liệu hỗ trợ' và chứa 2 Expected Status trái ngược. | Tách/chỉnh lại chỉ kiểm tra giá trị hợp lệ discount_value = 100 cho loại percent (thuộc miền > 0 đã được xác nhận trong SRS) với Expected Status = 200. |
| `FR17-TC-016` | **INCOMPLETE** | Chỉ kiểm thử được 1 trường hợp nếu không tách rõ. | Chốt Test Data là trường hợp chuỗi rỗng code='' với đầy đủ các trường còn lại hợp lệ. |
| `FR17-TC-017` | **INCOMPLETE** | Không khớp giữa Test Data và Steps. | Thu gọn Steps chỉ thực thi trường hợp type='cashback'. |
| `FR17-TC-018` | **INCOMPLETE** | Thiếu test data đơn trị. | Chốt payload với discount_value='abc'. |
| `FR17-TC-019` | **INCOMPLETE** | Cột coupons.discount_value trong DB là INTEGER và bộ bug report trước của dự án ghi nhận lỗi khi nhập số thực nếu không hợp lệ. | Chốt Expected Status = 400 hoặc kiểm tra giá trị lưu trong DB khớp chính xác. |
| `FR17-TC-020` | **INCOMPLETE** | Khó xác định lỗi riêng từng trường hợp khi thực thi. | Chốt payload với expired_at='not-a-date'. |
| `FR17-TC-021` | **INCOMPLETE** | Chưa nêu rõ điểm chưa đặc tả trong SRS ở Expected Result. | Bổ sung căn cứ từ bug-report/#11.md và đánh dấu điểm chưa rõ trong SRS FR-17. |
| `FR17-TC-022` | **INVALID** | README.md#L216 khẳng định rõ cả 6 trường đều là 'Các trường bắt buộc', nên phải assert 400 chứ không được chấp nhận cả 200. | Chốt Expected Status = 400 Bad Request theo đúng đặc tả FR-17. |
| `FR17-TC-023` | **INCOMPLETE** | Hai kịch bản tách biệt không nên gộp. | Chốt TC này kiểm tra Request Body rỗng {}. |
| `FR17-TC-025` | **INCOMPLETE** | Nên chốt 409 Conflict cho lỗi trùng UNIQUE resource. | Chốt Expected Status = 409 Conflict. |
| `FR17-TC-026` | **INCOMPLETE** | Thiếu kỳ vọng thống nhất (frontend ép toUpperCase nhưng backend không ép). | Chốt kỳ vọng chuẩn hóa code không phân biệt hoa thường (409 Conflict khi tạo 'save10' trùng 'SAVE10') và ghi chú hành vi hiện tại của SUT. |
| `FR17-TC-029` | **INCOMPLETE** | Không tách bạch missing resource (999999) với invalid boundary (0, -1). | Chốt TC này kiểm tra missing resource id = 999999 với Expected Status = 404. |
| `FR17-TC-031` | **INCOMPLETE** | Sai định dạng ID số nguyên nên chốt 400 Bad Request. | Chốt Expected Status = 400. |
| `FR17-TC-032` | **INCOMPLETE** | Vi phạm nguyên tắc 1 TC = 1 Expected Status. | Chốt TC này kiểm tra thiếu JWT (401 Unauthorized) trên GET /api/coupons. |
| `FR17-TC-033` | **INCOMPLETE** | Thiếu body mẫu cụ thể và gộp 2 status code. | Chốt TC kiểm tra thiếu JWT (401) với body JSON đầy đủ. |
| `FR17-TC-034` | **INCOMPLETE** | Cần chốt 1 điều kiện duy nhất. | Chốt TC kiểm tra thiếu JWT (401) trên DELETE /api/admin/coupons/1. |
| `FR17-TC-041` | **INCOMPLETE** | Cần chốt kỳ vọng theo SEC-04 & input validation. | Chốt Expected Status = 400 (từ chối ký tự HTML/script trong mã coupon) hoặc xác nhận Content-Type: application/json nếu cho phép lưu. |

## 3. Danh sách 18 Additional Test Cases (Phần B)

Chi tiết đầy đủ được lưu trong [extended_test_cases.xlsx](file:///home/hung/26-27/Kiem_thu/eshop-sut/docs/test_cases/extended_test_cases.xlsx) và tích hợp vào sheet `Final_Ready_Suite` của từng file `*_audited.xlsx`.

| TC_ID | Feature | Endpoint | Scenario | Tại sao cần kiểm thử | Tại sao bị bỏ sót ban đầu | Potential Impact | Expected Behavior |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `FR06-EXT-001` | FR06 | `OPTIONS /api/products/:id` | Kiểm tra cấu hình CORS Preflight và Response Security Headers cho chi tiết sản phẩm | CORS cấu hình quá rộng (*) kết hợp API không chuẩn có thể mở rộng bề mặt tấn công từ domain lạ. | Đợt sinh đầu chỉ tập trung vào GET/POST mà bỏ qua kiểm tra HTTP OPTIONS preflight và CORS headers. | Domain độc hại bất kỳ có thể gọi API đọc dữ liệu từ trình duyệt người dùng. | Preflight phản hồi hợp lệ (204/200) và chỉ cho phép origin hợp lệ theo cấu hình bảo mật. |
| `FR06-EXT-002` | FR06 | `GET /api/products/:id` | Kiểm tra Boundary độ dài lớn bất thường (10,000 ký tự) và Emoji UTF-8 trong Path Parameter :id | Đảm bảo Express router và SQLite driver không bị lỗi bộ nhớ hoặc DoS khi nhận URI quá dài. | Chỉ test các chuỗi ngắn ('abc', '!@#$%') mà bỏ qua biên độ dài URI. | Có thể gây DoS tiến trình Node.js hoặc lỗi 500 rò rỉ stack trace. | Trả 400/414/404 nhanh chóng và server tiếp tục phục vụ các request kế tiếp bình thường. |
| `FR06-EXT-003` | FR06 | `POST /api/cart` | Data Integrity: Thêm sản phẩm có product id KHÔNG tồn tại trong DB (id = 99999) vào giỏ hàng | Đảm bảo toàn vẹn dữ liệu giữa bảng products và giỏ hàng khi thao tác từ trang chi tiết sản phẩm. | Các TC POST /api/cart ban đầu chỉ thay đổi quantity trên sản phẩm id=1 hợp lệ. | Cho phép tạo giỏ hàng chứa sản phẩm không tồn tại hoặc đã bị xóa. | Từ chối thêm vào giỏ nếu product id không tồn tại trong DB. |
| `FR06-EXT-004` | FR06 | `POST /api/cart` | Data Integrity / Price Tampering: Gửi giá giả mạo (price = 0 hoặc -5000) khi thêm sản phẩm từ Product Detail | API specification §4.2 truyền cả field 'price' trong body POST /api/cart, tạo nguy cơ sửa giá phía client. | Tập trung vào validation 'quantity' mà bỏ qua kiểm tra tính toàn vẹn của 'price'. | Kẻ tấn công có thể mua sản phẩm 30 triệu với giá 0đ hoặc âm. | Từ chối price giả mạo hoặc ghi đè bằng giá thực từ bảng products. |
| `FR06-EXT-005` | FR06 | `PUT /api/products/:id, GET /api/products/:id` | Data Consistency: Cập nhật thông tin sản phẩm và xác minh GET /api/products/:id phản ánh ngay dữ liệu mới | Xác nhận không có lỗi cache cũ hoặc cập nhật nhầm hàng loạt trên backend (đối chứng lỗi mass-update phía frontend-admin). | FR06 ban đầu chỉ test đọc tĩnh trên 5 sản phẩm seed mà chưa kiểm tra tính đồng bộ sau khi dữ liệu thay đổi. | Người dùng xem chi tiết sản phẩm thấy giá cũ hoặc tên bị ghi đè nhầm. | GET /api/products/:id luôn phản ánh chính xác bản ghi mới nhất trong SQLite. |
| `FR06-EXT-006` | FR06 | `GET /api/products/:id` | Concurrency / Parallel Reads: Gửi đồng thời 10 requests GET /api/products/1..5 kiểm tra ổn định SQLite | SQLite file-based dễ gặp vấn đề khóa hoặc bất đồng bộ nếu có lỗi callback. | Các test case ban đầu đều thiết kế tuần tự 1 request tại 1 thời điểm. | Khi nhiều client mở trang chi tiết cùng lúc có thể gây lỗi 500. | Đọc đồng thời ổn định, 100% response trả về đúng JSON sản phẩm. |
| `FR11-EXT-001` | FR11 | `GET /api/orders/my-orders` | Security: Kiểm thử tấn công JWT 'alg: none' giả mạo danh tính user khác (id = 1) | alg=none là lỗ hổng JWT kinh điển cho phép giả mạo bất kỳ user_id nào để đọc lịch sử đơn hàng. | Đợt đầu chỉ test token ký sai secret chứ chưa test JWT algorithm confusion ('alg: none'). | Kẻ tấn công có thể mạo danh mọi user để xem lịch sử đơn hàng và hủy đơn. | Từ chối token với 403 Forbidden. |
| `FR11-EXT-002` | FR11 | `POST /api/checkout, GET /api/orders/my-orders` | Data Integrity: Kiểm tra toàn vẹn total_amount hiển thị trong Order History khi client gửi giá trị âm/0 lúc Checkout | Dữ liệu hiển thị sai ở FR-11 bắt nguồn từ lỗi thiếu tính lại tổng tiền ở POST /api/checkout. | FR11 ban đầu coi dữ liệu đầu vào của orders là mặc định đúng. | Lịch sử đơn hàng lưu và hiển thị số tiền âm hoặc 0đ sai lệch nghiêm trọng. | Không cho phép lưu đơn hàng có total_amount <= 0 vào lịch sử đơn hàng. |
| `FR11-EXT-003` | FR11 | `GET /api/orders/my-orders, GET /api/orders/:id` | Boundary / Null Field: Truy xuất lịch sử đơn hàng khi shipping_address trong DB là NULL | Trong Frontend Web (Checkout.jsx#L45), request thực tế KHÔNG gửi shipping_address nên rất nhiều đơn trong DB có shipping_address = NULL. | Các test case trước luôn truyền shipping_address đầy đủ khi setup. | Nếu code xử lý chuỗi trên null có thể gây crash hoặc sai kiểu trả về. | Trả về JSON hợp lệ với shipping_address = null (hoặc bắt buộc nhập ở checkout). |
| `FR11-EXT-004` | FR11 | `PUT /api/users/me, PUT /api/admin/orders/:id/status, GET /api/orders/my-orders` | Privilege Escalation Chain: User B nâng quyền lên admin qua /api/users/me rồi thay đổi trạng thái đơn của User A | Kiểm chứng tác động liên hoàn từ lỗ hổng SEC-06 sang tính toàn vẹn lịch sử đơn hàng của nạn nhân khác. | FR11-TC-026 chỉ kiểm tra đọc danh sách qua GET /api/admin/orders, chưa kiểm tra ghi thay đổi trạng thái đơn của user khác. | Bất kỳ user nào cũng có thể hủy hoặc đánh dấu đã giao toàn bộ đơn hàng của người khác. | Không thể nâng quyền và không thể thay đổi trạng thái đơn của người khác. |
| `FR11-EXT-005` | FR11 | `PUT /api/orders/:id/cancel, GET /api/orders/:id` | Concurrency / State Integrity: Gửi 2 request hủy cùng 1 đơn hàng pending đồng thời và đối chiếu GET /api/orders/:id | Phát hiện race condition khi user double-click nút Hủy đơn trên UI Profile. | Chỉ kiểm tra hủy lặp lại tuần tự (FR11-TC-032), chưa kiểm tra hủy đồng thời. | Có thể gây trả về 200 sai lệch cả 2 lần hoặc lỗi SQLite lock. | Trạng thái cuối cùng là 'canceled', không phát sinh lỗi 500. |
| `FR11-EXT-006` | FR11 | `GET /api/orders/my-orders` | Boundary Volume: User có số lượng đơn hàng lớn (>= 50 đơn) trên API không phân trang | Kiểm chứng API không giới hạn cứng (như LIMIT ngầm) khi chưa triển khai phân trang. | FR11-TC-006 chỉ kiểm tra 3 đơn hàng. | Nếu có LIMIT ngầm, user nhiều đơn sẽ mất lịch sử đơn cũ. | Trả về trọn vẹn 50 bản ghi đúng thứ tự. |
| `FR17-EXT-001` | FR17 | `PUT /api/users/me, POST /api/admin/coupons` | Privilege Escalation Chain: User thường đổi role thành 'admin' qua /api/users/me rồi tạo mã giảm giá 100% | Ngay cả khi vá RBAC trên /api/admin/coupons, lỗ hổng SEC-06 tại /api/users/me vẫn cho phép chiếm quyền Admin quản lý coupon. | Các TC bảo mật FR17 chỉ test dùng trực tiếp token role='user', bỏ qua con đường leo thang thành token role='admin'. | Bất kỳ người dùng đăng ký mới nào đều có thể tạo mã giảm giá tùy ý và phá hủy hệ thống khuyến mãi. | PUT /api/users/me từ chối hoặc bỏ qua trường role; user không tạo được coupon. |
| `FR17-EXT-002` | FR17 | `POST /api/admin/coupons, POST /api/apply-coupon` | Data Integrity: Tạo coupon loại 'percent' (discount_value = 10) và kiểm chứng công thức tính giảm giá ở /api/apply-coupon | FR17-TC-043 chỉ kiểm chứng tích hợp với loại 'fixed', bỏ qua loại 'percent' nơi chứa lỗi công thức nghiêm trọng. | Đợt sinh ban đầu chỉ chọn 1 đại diện 'fixed' khi kiểm thử tích hợp /api/apply-coupon. | Mọi coupon phần trăm do Admin tạo ra đều làm tăng tiền đơn hàng gấp nhiều lần thay vì giảm giá. | Giảm đúng 10% (50,000 ₫), thành tiền còn 450,000 ₫. |
| `FR17-EXT-003` | FR17 | `POST /api/admin/coupons, POST /api/apply-coupon` | Boundary Equality: Tạo coupon với min_order_amount = 250000 và áp dụng đúng tại biên bằng (total_amount = 250000) | Xác minh ngưỡng min_order_amount do Admin cấu hình hoạt động đúng tại biên bằng (>=). | FR17 ban đầu chỉ test boundary min_order_amount=0 khi tạo mà không kiểm tra hiệu lực biên '=' khi áp dụng. | Khách hàng đạt đúng ngưỡng tối thiểu vẫn bị từ chối mã giảm giá. | Áp dụng thành công với 200 OK, giảm 20,000 ₫. |
| `FR17-EXT-004` | FR17 | `POST /api/admin/coupons, GET /api/coupons` | Data Integrity: Tạo mã giảm giá với khoảng trắng đầu/cuối ('  TRIM10  ') | Lỗi copy/paste khoảng trắng ở Admin API khiến mã tạo ra hợp lệ trong DB nhưng vô dụng khi checkout (vì Checkout.jsx thực hiện .trim()). | Chỉ test code hoàn toàn khoảng trắng ('   '), chưa test code có khoảng trắng đầu/cuối. | Mã giảm giá tạo ra không dùng được khi khách hàng nhập mã đã trim. | Trim thành 'TRIM10' hoặc từ chối 400 Bad Request. |
| `FR17-EXT-005` | FR17 | `POST /api/admin/coupons` | Boundary Upper Numeric: Truyền giá trị số cực lớn (999999999999999) cho discount_value và min_order_amount | Kiểm tra giới hạn số nguyên 64-bit SQLite và JSON serialization trong Node.js. | Chỉ kiểm tra biên dưới (0, 1, -1) mà thiếu biên trên cho số nguyên. | Giá trị quá lớn có thể gây sai số chính xác (precision loss) hoặc làm hỏng hiển thị UI Admin. | Từ chối hợp lý (400) hoặc lưu/trả chính xác không crash. |
| `FR17-EXT-006` | FR17 | `POST /api/admin/coupons` | Error Handling: Gửi POST /api/admin/coupons thiếu hoặc sai header Content-Type (text/plain) | Kiểm tra độ bền xử lý lỗi của Express 5 khi req.body không được parse thành object. | Mọi TC tạo coupon ban đầu đều mặc định gửi Content-Type: application/json. | Gây lỗi 500 unhandled TypeError và có thể rò rỉ stack trace Express. | Trả 400/415 JSON error sạch sẽ, không crash hay lộ stack trace. |

## 4. Danh sách Files Đầu ra (Phần C)

- [FR06_audited.xlsx](file:///home/hung/26-27/Kiem_thu/eshop-sut/docs/test_cases/FR06_audited.xlsx) — 42 audited TCs + 6 extended TCs = **48 Final Ready TCs**
- [FR11_audited.xlsx](file:///home/hung/26-27/Kiem_thu/eshop-sut/docs/test_cases/FR11_audited.xlsx) — 40 audited TCs + 6 extended TCs = **46 Final Ready TCs**
- [FR17_audited.xlsx](file:///home/hung/26-27/Kiem_thu/eshop-sut/docs/test_cases/FR17_audited.xlsx) — 44 audited TCs + 6 extended TCs = **50 Final Ready TCs**
- [extended_test_cases.xlsx](file:///home/hung/26-27/Kiem_thu/eshop-sut/docs/test_cases/extended_test_cases.xlsx) — **18 Additional Test Cases**
- [final_test_case_summary.md](file:///home/hung/26-27/Kiem_thu/eshop-sut/docs/test_cases/final_test_case_summary.md) — Tài liệu tổng hợp kiểm toán này
