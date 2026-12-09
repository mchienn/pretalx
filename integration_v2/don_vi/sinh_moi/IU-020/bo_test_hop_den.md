# Kiểm thử Hộp đen — IU-020 (`CustomSMTPBackend.__init__`)

- **File nguồn:** `src/pretalx/mail/smtp.py` (dòng 94–97)
- **File test:** `kiemthu_tests/Integration_v2/don_vi/bo_test_hop_den/test_IU_020_CustomSMTPBackend__init.py`
- **Đặc tả:** [dac_ta.md](./dac_ta.md) · **Prompt:** [prompt_hop_den.md](./prompt_hop_den.md)
- **Cách sinh tài liệu:** bảng ở mục 1–3 được `tools/integration_v2/build_don_vi_reports.py` dựng từ docstring của từng hàm test (Kỹ thuật | Biến / Vùng | Precondition | Input | EO); cột RO và Result lấy từ `minh_chung/junit_hop_den.xml`. Vì vậy tài liệu và mã test luôn khớp 1–1.

## 0. Biến đầu vào và giá trị bình thường (từ docstring đầu tệp test)

IU-020 (CustomSMTPBackend.__init__) — Bộ test Hộp đen.

Biến đầu vào: các tham số keyword host, port, username, password, use_tls, use_ssl, timeout.
Không có biên số được đặc tả → chỉ phân hoạch. nom: host "smtp.example.org", port 587,
username "u", password "p", use_tls True, use_ssl False, timeout 600.
Docstring mỗi test: Kỹ thuật | Biến / Vùng | Precondition | Input | EO

## 1. Phân tích giá trị biên (Biên mạnh & cận biên)

Không có biến mang biên số (chỉ bool, enum, đối tượng hoặc chuỗi tự do) – chỉ phân hoạch.

## 2. Phân tích phân hoạch tương đương (Phân hoạch yếu)

| Biến đầu vào | Lớp tương đương đã chọn (P = hợp lệ, I = không hợp lệ) |
|---|---|
| All-nom (P1) | — |
| use_tls/use_ssl | P2 (chỉ SSL, cổng 465); I1 (cùng True) |

## 3. Bảng Test Case Hộp đen (3 ca chạy, 3 Pass, 0 Fail)

| Test Case ID | Kỹ thuật | Biến / Vùng / Biên | Precondition | Input | EO | RO (Actual Output) | Result |
|---|---|---|---|---|---|---|---|
| `IU-020-BB-01` | Phân hoạch | All-nom (P1) | Không | CustomSMTPBackend(host="smtp.example.org", port=587, username="u", password="p", use_tls=True, use_ssl=False, timeout=600) | alias "event"; các thuộc tính đúng như truyền vào; chưa có kết nối (connection None) | Đúng như kết quả mong đợi | **Pass** |
| `IU-020-BB-02` | Phân hoạch | use_tls/use_ssl: P2 (chỉ SSL, cổng 465) | Không | CustomSMTPBackend(…, port=465, use_tls=False, use_ssl=True) | use_ssl True, use_tls False, port 465 | Đúng như kết quả mong đợi | **Pass** |
| `IU-020-BB-03` | Phân hoạch | use_tls/use_ssl: I1 (cùng True) | Không | CustomSMTPBackend(…, use_tls=True, use_ssl=True) | Ném InvalidMailer (ImproperlyConfigured) | Đúng như kết quả mong đợi | **Pass** |
