# Kiểm thử Hộp đen — IU-017 (`send_system_mail`)

- **File nguồn:** `src/pretalx/mail/domain/send.py` (dòng 156–190)
- **File test:** `kiemthu_tests/Integration_v2/don_vi/bo_test_hop_den/test_IU_017_send_system_mail.py`
- **Đặc tả:** [dac_ta.md](./dac_ta.md) · **Prompt:** [prompt_hop_den.md](./prompt_hop_den.md)
- **Cách sinh tài liệu:** bảng ở mục 1–3 được `tools/integration_v2/build_don_vi_reports.py` dựng từ docstring của từng hàm test (Kỹ thuật | Biến / Vùng | Precondition | Input | EO); cột RO và Result lấy từ `minh_chung/junit_hop_den.xml`. Vì vậy tài liệu và mã test luôn khớp 1–1.

## 0. Biến đầu vào và giá trị bình thường (từ docstring đầu tệp test)

IU-017 (send_system_mail) — Bộ test Hộp đen.

Biến đầu vào: subject, text, to (str), event, locale, context_kwargs, safe_extra_context (tuỳ chọn).
Phụ thuộc render_to_mail và send_transient → stub. Không biến nào có biên số → chỉ phân hoạch.
nom: subject "Đặt lại mật khẩu", text "Nhấn {url}", to "a@example.org", các tham số tuỳ chọn None.
Docstring mỗi test: Kỹ thuật | Biến / Vùng | Precondition | Input | EO

## 1. Phân tích giá trị biên (Biên mạnh & cận biên)

Không có biến mang biên số (chỉ bool, enum, đối tượng hoặc chuỗi tự do) – chỉ phân hoạch.

## 2. Phân tích phân hoạch tương đương (Phân hoạch yếu)

| Biến đầu vào | Lớp tương đương đã chọn (P = hợp lệ, I = không hợp lệ) |
|---|---|
| All-nom (P1) | — |
| Tham số tuỳ chọn | P2 (đều có) |
| render_to_mail | I1 (ném lỗi) |

## 3. Bảng Test Case Hộp đen (3 ca chạy, 3 Pass, 0 Fail)

| Test Case ID | Kỹ thuật | Biến / Vùng / Biên | Precondition | Input | EO | RO (Actual Output) | Result |
|---|---|---|---|---|---|---|---|
| `IU-017-BB-01` | Phân hoạch | All-nom (P1) | Không | send_system_mail(subject="Đặt lại mật khẩu", text="Nhấn {url}", to="a@example.org") | render_to_mail(subject_template, text_template, event=None, locale=None, context_kwargs=None, safe_extra_context=None); send_transient(mail có to="a@example.org", force_global_backend=True); trả None | Đúng như kết quả mong đợi | **Pass** |
| `IU-017-BB-02` | Phân hoạch | Tham số tuỳ chọn: P2 (đều có) | Không | send_system_mail(…, event=E, locale="vi", context_kwargs={"user": U}, safe_extra_context={"url": u}) | render_to_mail nhận đúng các giá trị đó; send_transient vẫn force_global_backend=True | Đúng như kết quả mong đợi | **Pass** |
| `IU-017-BB-03` | Phân hoạch | render_to_mail: I1 (ném lỗi) | render_to_mail → RuntimeError | send_system_mail(…) | RuntimeError được truyền ra; không gọi send_transient | Đúng như kết quả mong đợi | **Pass** |
