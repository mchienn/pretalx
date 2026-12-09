# Kiểm thử Hộp đen — IU-001 (`RecoverView.form_valid`)

- **File nguồn:** `src/pretalx/cfp/views/auth.py` (dòng 126–134)
- **File test:** `kiemthu_tests/Integration_v2/don_vi/bo_test_hop_den/test_IU_001_RecoverView_form_valid.py`
- **Đặc tả:** [dac_ta.md](./dac_ta.md) · **Prompt:** [prompt_hop_den.md](./prompt_hop_den.md)
- **Cách sinh tài liệu:** bảng ở mục 1–3 được `tools/integration_v2/build_don_vi_reports.py` dựng từ docstring của từng hàm test (Kỹ thuật | Biến / Vùng | Precondition | Input | EO); cột RO và Result lấy từ `minh_chung/junit_hop_den.xml`. Vì vậy tài liệu và mã test luôn khớp 1–1.

## 0. Biến đầu vào và giá trị bình thường (từ docstring đầu tệp test)

IU-001 (RecoverView.form_valid) — Bộ test Hộp đen (phân hoạch yếu + biên mạnh).

Biến đầu vào: kết quả đổi mật khẩu `change_password_after_reset` (bool, stub), token trong URL
(str hoặc thiếu), mật khẩu trong form (str), slug sự kiện (str). Không có biến mang biên số
(bool / chuỗi tự do) → chỉ phân hoạch. nom: token "tok-123", mật khẩu "Matkhau#2026", slug "democon",
kết quả đổi mật khẩu True. Mỗi hàm test có docstring:
Kỹ thuật | Biến / Vùng | Precondition | Input | EO

## 1. Phân tích giá trị biên (Biên mạnh & cận biên)

Không có biến mang biên số (chỉ bool, enum, đối tượng hoặc chuỗi tự do) – chỉ phân hoạch.

## 2. Phân tích phân hoạch tương đương (Phân hoạch yếu)

| Biến đầu vào | Lớp tương đương đã chọn (P = hợp lệ, I = không hợp lệ) |
|---|---|
| All-nom | đổi mật khẩu thành công (P1) |
| Kết quả đổi mật khẩu | P2 (False – token sai/hết hạn) |
| Token trong URL | P3 (không có khoá token) |
| Slug sự kiện | P4 (slug khác "my-event-2026") |

## 3. Bảng Test Case Hộp đen (4 ca chạy, 4 Pass, 0 Fail)

| Test Case ID | Kỹ thuật | Biến / Vùng / Biên | Precondition | Input | EO | RO (Actual Output) | Result |
|---|---|---|---|---|---|---|---|
| `IU-001-BB-01` | Phân hoạch | All-nom: đổi mật khẩu thành công (P1) | change_password_after_reset → True | form_valid(view(token="tok-123", slug="democon"), form(password="Matkhau#2026")) | HTTP 302 tới "/democon/login/"; thêm 1 thông báo auth_reset_success; gọi change_password_after_reset("tok-123", "Matkhau#2026") 1 lần | Đúng như kết quả mong đợi | **Pass** |
| `IU-001-BB-02` | Phân hoạch | Kết quả đổi mật khẩu: P2 (False – token sai/hết hạn) | change_password_after_reset → False | form_valid(view(token="tok-123"), form()) | Trả kết quả token_invalid() ("TOKEN_INVALID"); không thêm thông báo thành công | Đúng như kết quả mong đợi | **Pass** |
| `IU-001-BB-03` | Phân hoạch | Token trong URL: P3 (không có khoá token) | change_password_after_reset → True | form_valid(view(kwargs={}), form()) | Gọi change_password_after_reset(None, "Matkhau#2026") | Đúng như kết quả mong đợi | **Pass** |
| `IU-001-BB-04` | Phân hoạch | Slug sự kiện: P4 (slug khác "my-event-2026") | change_password_after_reset → True | form_valid(view(slug="my-event-2026"), form()) | HTTP 302 tới "/my-event-2026/login/" | Đúng như kết quả mong đợi | **Pass** |
