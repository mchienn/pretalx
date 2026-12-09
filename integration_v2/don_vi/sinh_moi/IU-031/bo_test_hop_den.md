# Kiểm thử Hộp đen — IU-031 (`send_access_code`)

- **File nguồn:** `src/pretalx/submission/domain/access_code.py` (dòng 56–79)
- **File test:** `kiemthu_tests/Integration_v2/don_vi/bo_test_hop_den/test_IU_031_send_access_code.py`
- **Đặc tả:** [dac_ta.md](./dac_ta.md) · **Prompt:** [prompt_hop_den.md](./prompt_hop_den.md)
- **Cách sinh tài liệu:** bảng ở mục 1–3 được `tools/integration_v2/build_don_vi_reports.py` dựng từ docstring của từng hàm test (Kỹ thuật | Biến / Vùng | Precondition | Input | EO); cột RO và Result lấy từ `minh_chung/junit_hop_den.xml`. Vì vậy tài liệu và mã test luôn khớp 1–1.

## 0. Biến đầu vào và giá trị bình thường (từ docstring đầu tệp test)

IU-031 (send_access_code) — Bộ test Hộp đen.

Biến đầu vào: access_code (event, log_action), user, recipient, subject, text; kết quả
speaker_by_email (hồ sơ / None); trạng thái mail sau khi gửi (DRAFT / SENDING / SENT).
speaker_by_email, build_trusted_mail, save_draft, send_draft, get_language → stub.
Không có biên số → chỉ phân hoạch. nom: không có hồ sơ speaker, mail chuyển SENT.
Docstring mỗi test: Kỹ thuật | Biến / Vùng | Precondition | Input | EO

## 1. Phân tích giá trị biên (Biên mạnh & cận biên)

Không có biến mang biên số (chỉ bool, enum, đối tượng hoặc chuỗi tự do) – chỉ phân hoạch.

## 2. Phân tích phân hoạch tương đương (Phân hoạch yếu)

| Biến đầu vào | Lớp tương đương đã chọn (P = hợp lệ, I = không hợp lệ) |
|---|---|
| All-nom | không có hồ sơ, mail SENT (P1) |
| speaker_by_email | P2 (có hồ sơ SP) |
| Trạng thái sau gửi | P3 (vẫn DRAFT – không gửi được); P4 (SENDING) |

## 3. Bảng Test Case Hộp đen (4 ca chạy, 4 Pass, 0 Fail)

| Test Case ID | Kỹ thuật | Biến / Vùng / Biên | Precondition | Input | EO | RO (Actual Output) | Result |
|---|---|---|---|---|---|---|---|
| `IU-031-BB-01` | Phân hoạch | All-nom: không có hồ sơ, mail SENT (P1) | speaker_by_email → None; trạng thái sau gửi SENT | send_access_code(code, user=ORGA, recipient="r@x.org", subject="Mã mời", text="Nội dung") | True; build_trusted_mail(event="EV", to="r@x.org", subject="Mã mời", text="Nội dung", locale="vi"); save_draft(to_speakers=None); send_draft(requestor=ORGA); log_action("pretalx.access_code.send", person=ORGA, orga=True, data={"email": "r@x.org"}) | Đúng như kết quả mong đợi | **Pass** |
| `IU-031-BB-02` | Phân hoạch | speaker_by_email: P2 (có hồ sơ SP) | trạng thái sau gửi SENT | send_access_code(code, …) | build_trusted_mail to=None; save_draft(to_speakers=[SP]); True | Đúng như kết quả mong đợi | **Pass** |
| `IU-031-BB-03` | Phân hoạch | Trạng thái sau gửi: P3 (vẫn DRAFT – không gửi được) | trạng thái DRAFT | send_access_code(code, …) | False; không ghi nhật ký | Đúng như kết quả mong đợi | **Pass** |
| `IU-031-BB-04` | Phân hoạch | Trạng thái sau gửi: P4 (SENDING) | trạng thái SENDING | send_access_code(code, …) | True; ghi nhật ký | Đúng như kết quả mong đợi | **Pass** |
