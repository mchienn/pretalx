# Kiểm thử Hộp đen — IU-019 (`mail_backend_for_event`)

- **File nguồn:** `src/pretalx/mail/domain/smtp.py` (dòng 39–57)
- **File test:** `kiemthu_tests/Integration_v2/don_vi/bo_test_hop_den/test_IU_019_mail_backend_for_event.py`
- **Đặc tả:** [dac_ta.md](./dac_ta.md) · **Prompt:** [prompt_hop_den.md](./prompt_hop_den.md)
- **Cách sinh tài liệu:** bảng ở mục 1–3 được `tools/integration_v2/build_don_vi_reports.py` dựng từ docstring của từng hàm test (Kỹ thuật | Biến / Vùng | Precondition | Input | EO); cột RO và Result lấy từ `minh_chung/junit_hop_den.xml`. Vì vậy tài liệu và mã test luôn khớp 1–1.

## 0. Biến đầu vào và giá trị bình thường (từ docstring đầu tệp test)

IU-019 (mail_backend_for_event) — Bộ test Hộp đen.

Biến đầu vào: event.mail_settings["smtp_use_custom"] (bool), force_custom (bool), các thông số
SMTP. CustomSMTPBackend và mailers.default → stub. Không có biên số → chỉ phân hoạch.
nom: smtp_use_custom True, force_custom False, host "smtp.example.org", port 587, user "u",
password "p", use_tls True, use_ssl False.
Docstring mỗi test: Kỹ thuật | Biến / Vùng | Precondition | Input | EO

## 1. Phân tích giá trị biên (Biên mạnh & cận biên)

Không có biến mang biên số (chỉ bool, enum, đối tượng hoặc chuỗi tự do) – chỉ phân hoạch.

## 2. Phân tích phân hoạch tương đương (Phân hoạch yếu)

| Biến đầu vào | Lớp tương đương đã chọn (P = hợp lệ, I = không hợp lệ) |
|---|---|
| All-nom | dùng SMTP riêng, không ép (P1) |
| force_custom | P2 (True, sự kiện không bật SMTP riêng) |
| smtp_use_custom | P3 (False, không ép) |
| Cả hai | P4 (smtp_use_custom=True, force_custom=True) |

## 3. Bảng Test Case Hộp đen (4 ca chạy, 4 Pass, 0 Fail)

| Test Case ID | Kỹ thuật | Biến / Vùng / Biên | Precondition | Input | EO | RO (Actual Output) | Result |
|---|---|---|---|---|---|---|---|
| `IU-019-BB-01` | Phân hoạch | All-nom: dùng SMTP riêng, không ép (P1) | Không | mail_backend_for_event(event(smtp_use_custom=True)) | CustomSMTPBackend(timeout=600, host="smtp.example.org", port=587, username="u", password="p", use_tls=True, use_ssl=False) | Đúng như kết quả mong đợi | **Pass** |
| `IU-019-BB-02` | Phân hoạch | force_custom: P2 (True, sự kiện không bật SMTP riêng) | Không | mail_backend_for_event(event(smtp_use_custom=False), force_custom=True) | CustomSMTPBackend với timeout=10 | Đúng như kết quả mong đợi | **Pass** |
| `IU-019-BB-03` | Phân hoạch | smtp_use_custom: P3 (False, không ép) | Không | mail_backend_for_event(event(smtp_use_custom=False)) | mailers.default | Đúng như kết quả mong đợi | **Pass** |
| `IU-019-BB-04` | Phân hoạch | Cả hai: P4 (smtp_use_custom=True, force_custom=True) | Không | mail_backend_for_event(event(True), force_custom=True) | CustomSMTPBackend với timeout=10 | Đúng như kết quả mong đợi | **Pass** |
