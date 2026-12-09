# Kiểm thử Hộp đen — IU-024 (`change_password_after_reset`)

- **File nguồn:** `src/pretalx/person/domain/user.py` (dòng 198–211)
- **File test:** `kiemthu_tests/Integration_v2/don_vi/bo_test_hop_den/test_IU_024_change_password_after_reset.py`
- **Đặc tả:** [dac_ta.md](./dac_ta.md) · **Prompt:** [prompt_hop_den.md](./prompt_hop_den.md)
- **Cách sinh tài liệu:** bảng ở mục 1–3 được `tools/integration_v2/build_don_vi_reports.py` dựng từ docstring của từng hàm test (Kỹ thuật | Biến / Vùng | Precondition | Input | EO); cột RO và Result lấy từ `minh_chung/junit_hop_den.xml`. Vì vậy tài liệu và mã test luôn khớp 1–1.

## 0. Biến đầu vào và giá trị bình thường (từ docstring đầu tệp test)

IU-024 (change_password_after_reset) — Bộ test Hộp đen.

Biến đầu vào: token (str / rỗng / None), new_password, người dùng tìm được theo token còn hạn
(stub User.objects), change_password (stub). Gọi qua `__wrapped__` (bỏ transaction.atomic).
Biên: độ dài token có biên B = 0: xét {0, 1}; mốc hạn = now() − 1 ngày được kiểm qua tham số lọc.
nom: token "tok-123", tìm thấy người dùng.
Docstring mỗi test: Kỹ thuật | Biến / Vùng | Precondition | Input | EO

## 1. Phân tích giá trị biên (Biên mạnh & cận biên)

| Biến đầu vào | Điểm biên / cận biên đã xét |
|---|---|
| Độ dài token | 0 (B, ""); 1 (B+1, "a") |

## 2. Phân tích phân hoạch tương đương (Phân hoạch yếu)

| Biến đầu vào | Lớp tương đương đã chọn (P = hợp lệ, I = không hợp lệ) |
|---|---|
| All-nom | token hợp lệ, tìm thấy người dùng (P1) |
| token | I1 (None) |
| Người dùng theo token | P2 (không tìm thấy / hết hạn) |

## 3. Bảng Test Case Hộp đen (5 ca chạy, 5 Pass, 0 Fail)

| Test Case ID | Kỹ thuật | Biến / Vùng / Biên | Precondition | Input | EO | RO (Actual Output) | Result |
|---|---|---|---|---|---|---|---|
| `IU-024-BB-01` | Phân hoạch | All-nom: token hợp lệ, tìm thấy người dùng (P1) | now() = 2026-06-15 12:00 UTC | change_password_after_reset("tok-123", "Moi#2026") | True; change_password(U, "Moi#2026"); lọc pw_reset_token="tok-123", pw_reset_time__gte=2026-06-14 12:00 UTC | Đúng như kết quả mong đợi | **Pass** |
| `IU-024-BB-02` | Phân hoạch | token: I1 (None) | Không | change_password_after_reset(None, "Moi#2026") | False; không truy vấn, không đổi mật khẩu | Đúng như kết quả mong đợi | **Pass** |
| `IU-024-BB-03` | Phân hoạch | Người dùng theo token: P2 (không tìm thấy / hết hạn) | truy vấn → None | change_password_after_reset("tok-old", "Moi#2026") | False; không đổi mật khẩu | Đúng như kết quả mong đợi | **Pass** |
| `IU-024-BB-04` | Biên | Độ dài token = 0 (B, "") | Không | change_password_after_reset("", "Moi#2026") | False; không truy vấn | Đúng như kết quả mong đợi | **Pass** |
| `IU-024-BB-05` | Cận biên | Độ dài token = 1 (B+1, "a") | tìm thấy người dùng | change_password_after_reset("a", "Moi#2026") | True | Đúng như kết quả mong đợi | **Pass** |
