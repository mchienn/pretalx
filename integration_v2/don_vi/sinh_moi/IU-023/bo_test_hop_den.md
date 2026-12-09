# Kiểm thử Hộp đen — IU-023 (`change_password`)

- **File nguồn:** `src/pretalx/person/domain/user.py` (dòng 178–194)
- **File test:** `kiemthu_tests/Integration_v2/don_vi/bo_test_hop_den/test_IU_023_change_password.py`
- **Đặc tả:** [dac_ta.md](./dac_ta.md) · **Prompt:** [prompt_hop_den.md](./prompt_hop_den.md)
- **Cách sinh tài liệu:** bảng ở mục 1–3 được `tools/integration_v2/build_don_vi_reports.py` dựng từ docstring của từng hàm test (Kỹ thuật | Biến / Vùng | Precondition | Input | EO); cột RO và Result lấy từ `minh_chung/junit_hop_den.xml`. Vì vậy tài liệu và mã test luôn khớp 1–1.

## 0. Biến đầu vào và giá trị bình thường (từ docstring đầu tệp test)

IU-023 (change_password) — Bộ test Hộp đen.

Biến đầu vào: user (email, locale), new_password (str), kết quả send_system_mail (stub: thành công /
ném lỗi). Hàm được gọi qua `__wrapped__` để bỏ decorator transaction.atomic của Django (không dùng
CSDL thật). Không có biên số → chỉ phân hoạch. nom: user email "a@x.org", locale "vi",
mật khẩu mới "Moi#2026".
Docstring mỗi test: Kỹ thuật | Biến / Vùng | Precondition | Input | EO

## 1. Phân tích giá trị biên (Biên mạnh & cận biên)

Không có biến mang biên số (chỉ bool, enum, đối tượng hoặc chuỗi tự do) – chỉ phân hoạch.

## 2. Phân tích phân hoạch tương đương (Phân hoạch yếu)

| Biến đầu vào | Lớp tương đương đã chọn (P = hợp lệ, I = không hợp lệ) |
|---|---|
| All-nom (P1) | — |
| send_system_mail | I1 (ném lỗi) |

## 3. Bảng Test Case Hộp đen (2 ca chạy, 2 Pass, 0 Fail)

| Test Case ID | Kỹ thuật | Biến / Vùng / Biên | Precondition | Input | EO | RO (Actual Output) | Result |
|---|---|---|---|---|---|---|---|
| `IU-023-BB-01` | Phân hoạch | All-nom (P1) | send_system_mail thành công | change_password(user(email="a@x.org", locale="vi"), "Moi#2026") | set_password("Moi#2026"); pw_reset_token/time = None; save(update_fields=["password", "pw_reset_token", "pw_reset_time"]); send_system_mail(subject=PASSWORD_CHANGED_SUBJECT, text=PASSWORD_CHANGED_TEXT, to="a@x.org", locale="vi", context_kwargs={"user": user}); log_action("pretalx.user.password.update") | Đúng như kết quả mong đợi | **Pass** |
| `IU-023-BB-02` | Phân hoạch | send_system_mail: I1 (ném lỗi) | send_system_mail → RuntimeError | change_password(user, "Moi#2026") | RuntimeError truyền ra; không ghi nhật ký | Đúng như kết quả mong đợi | **Pass** |
