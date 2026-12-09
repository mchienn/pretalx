# Kiểm thử Hộp đen — IU-014 (`delivery_html`)

- **File nguồn:** `src/pretalx/mail/domain/render.py` (dòng 175–195)
- **File test:** `kiemthu_tests/Integration_v2/don_vi/bo_test_hop_den/test_IU_014_delivery_html.py`
- **Đặc tả:** [dac_ta.md](./dac_ta.md) · **Prompt:** [prompt_hop_den.md](./prompt_hop_den.md)
- **Cách sinh tài liệu:** bảng ở mục 1–3 được `tools/integration_v2/build_don_vi_reports.py` dựng từ docstring của từng hàm test (Kỹ thuật | Biến / Vùng | Precondition | Input | EO); cột RO và Result lấy từ `minh_chung/junit_hop_den.xml`. Vì vậy tài liệu và mã test luôn khớp 1–1.

## 0. Biến đầu vào và giá trị bình thường (từ docstring đầu tệp test)

IU-014 (delivery_html) — Bộ test Hộp đen.

Biến đầu vào: mail.event (None / có), chữ ký (có tiền tố "-- " / không), primary_color (có / rỗng),
mail.locale (RTL / không), mail.subject. delivery_html_body và get_template được thay bằng stub
ghi lại ngữ cảnh render. Không biến nào có biên số → chỉ phân hoạch.
nom: event có chữ ký "Ban tổ chức", màu "#112233", locale "vi", subject "Xin chào".
Docstring mỗi test: Kỹ thuật | Biến / Vùng | Precondition | Input | EO

## 1. Phân tích giá trị biên (Biên mạnh & cận biên)

Không có biến mang biên số (chỉ bool, enum, đối tượng hoặc chuỗi tự do) – chỉ phân hoạch.

## 2. Phân tích phân hoạch tương đương (Phân hoạch yếu)

| Biến đầu vào | Lớp tương đương đã chọn (P = hợp lệ, I = không hợp lệ) |
|---|---|
| All-nom (P1) | — |
| event | P2 (None) |
| Chữ ký | P3 (có tiền tố "-- ") |
| primary_color | P4 (rỗng) |
| locale | P5 (RTL "ar") |

## 3. Bảng Test Case Hộp đen (5 ca chạy, 5 Pass, 0 Fail)

| Test Case ID | Kỹ thuật | Biến / Vùng / Biên | Precondition | Input | EO | RO (Actual Output) | Result |
|---|---|---|---|---|---|---|---|
| `IU-014-BB-01` | Phân hoạch | All-nom (P1) | Không | delivery_html(mail(event có, chữ ký "Ban tổ chức", màu "#112233", locale "vi")) | "HTML" render từ "mail/mailwrapper.html"; body "<p>BODY</p>", color "#112233", signature "Ban tổ chức", rtl False, subject "Xin chào" | Đúng như kết quả mong đợi | **Pass** |
| `IU-014-BB-02` | Phân hoạch | event: P2 (None) | Không | delivery_html(mail(event=None)) | signature None; color = settings.DEFAULT_EVENT_PRIMARY_COLOR | Đúng như kết quả mong đợi | **Pass** |
| `IU-014-BB-03` | Phân hoạch | Chữ ký: P3 (có tiền tố "-- ") | Không | delivery_html(mail(chữ ký " -- Ban tổ chức ")) | signature "Ban tổ chức" | Đúng như kết quả mong đợi | **Pass** |
| `IU-014-BB-04` | Phân hoạch | primary_color: P4 (rỗng) | Không | delivery_html(mail(màu "")) | color = settings.DEFAULT_EVENT_PRIMARY_COLOR | Đúng như kết quả mong đợi | **Pass** |
| `IU-014-BB-05` | Phân hoạch | locale: P5 (RTL "ar") | Không | delivery_html(mail(locale="ar")) | rtl True | Đúng như kết quả mong đợi | **Pass** |
