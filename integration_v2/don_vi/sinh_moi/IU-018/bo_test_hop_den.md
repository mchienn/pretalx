# Kiểm thử Hộp đen — IU-018 (`deliver_persisted`)

- **File nguồn:** `src/pretalx/mail/domain/smtp.py` (dòng 241–274)
- **File test:** `kiemthu_tests/Integration_v2/don_vi/bo_test_hop_den/test_IU_018_deliver_persisted.py`
- **Đặc tả:** [dac_ta.md](./dac_ta.md) · **Prompt:** [prompt_hop_den.md](./prompt_hop_den.md)
- **Cách sinh tài liệu:** bảng ở mục 1–3 được `tools/integration_v2/build_don_vi_reports.py` dựng từ docstring của từng hàm test (Kỹ thuật | Biến / Vùng | Precondition | Input | EO); cột RO và Result lấy từ `minh_chung/junit_hop_den.xml`. Vì vậy tài liệu và mã test luôn khớp 1–1.

## 0. Biến đầu vào và giá trị bình thường (từ docstring đầu tệp test)

IU-018 (deliver_persisted) — Bộ test Hộp đen.

Biến đầu vào: mail.to (str / rỗng), danh sách speaker (mỗi speaker có/không email), reply_to,
cc, bcc (str / rỗng), event, prefixed_subject, attachments. delivery_text, delivery_html,
deliver_payload → stub. Biên: tổng số người nhận có biên B = 0: xét {0, 1, 2}.
nom: mail.to "a@x.org", 1 speaker có email "s@x.org", reply_to/cc/bcc rỗng.
Docstring mỗi test: Kỹ thuật | Biến / Vùng | Precondition | Input | EO

## 1. Phân tích giá trị biên (Biên mạnh & cận biên)

| Biến đầu vào | Điểm biên / cận biên đã xét |
|---|---|
| Số người nhận | 0 (B; to rỗng, speaker không email); 1 (B+1; chỉ speaker); 2 (B+2; to có 2 địa chỉ, không speaker) |

## 2. Phân tích phân hoạch tương đương (Phân hoạch yếu)

| Biến đầu vào | Lớp tương đương đã chọn (P = hợp lệ, I = không hợp lệ) |
|---|---|
| All-nom (P1) | — |
| speaker | P2 (không email) |
| reply_to/cc/bcc | P3 (danh sách phân tách dấu phẩy) |

## 3. Bảng Test Case Hộp đen (6 ca chạy, 6 Pass, 0 Fail)

| Test Case ID | Kỹ thuật | Biến / Vùng / Biên | Precondition | Input | EO | RO (Actual Output) | Result |
|---|---|---|---|---|---|---|---|
| `IU-018-BB-01` | Phân hoạch | All-nom (P1) | Không | deliver_persisted(mail(to="a@x.org", speaker s@x.org)) | deliver_payload(event="EV", to=["a@x.org", "s@x.org"], subject="[X] Tiêu đề", body="TEXT", html="HTML", reply_to=[], cc=[], bcc=[], attachments=["f"]); trả None | Đúng như kết quả mong đợi | **Pass** |
| `IU-018-BB-02` | Phân hoạch | speaker: P2 (không email) | Không | deliver_persisted(mail(to="a@x.org", speaker không email)) | deliver_payload to = ["a@x.org"] | Đúng như kết quả mong đợi | **Pass** |
| `IU-018-BB-03` | Phân hoạch | reply_to/cc/bcc: P3 (danh sách phân tách dấu phẩy) | Không | deliver_persisted(mail(reply_to="r@x.org", cc="c1@x.org,c2@x.org", bcc="b@x.org")) | reply_to ["r@x.org"], cc ["c1@x.org", "c2@x.org"], bcc ["b@x.org"] | Đúng như kết quả mong đợi | **Pass** |
| `IU-018-BB-04` | Biên | Số người nhận = 0 (B; to rỗng, speaker không email) | Không | deliver_persisted(mail(to="", speaker không email)) | Ném SendMailException "No reachable recipients for mail 5"; không gọi deliver_payload | Đúng như kết quả mong đợi | **Pass** |
| `IU-018-BB-05` | Cận biên | Số người nhận = 1 (B+1; chỉ speaker) | Không | deliver_persisted(mail(to="", speaker s@x.org)) | deliver_payload to = ["s@x.org"] | Đúng như kết quả mong đợi | **Pass** |
| `IU-018-BB-06` | Cận biên | Số người nhận = 2 (B+2; to có 2 địa chỉ, không speaker) | Không | deliver_persisted(mail(to="a@x.org,b@x.org", không speaker)) | deliver_payload to = ["a@x.org", "b@x.org"] | Đúng như kết quả mong đợi | **Pass** |
