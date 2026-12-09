# Kiểm thử Hộp đen — IU-012 (`save_draft`)

- **File nguồn:** `src/pretalx/mail/domain/queue.py` (dòng 25–59)
- **File test:** `kiemthu_tests/Integration_v2/don_vi/bo_test_hop_den/test_IU_012_save_draft.py`
- **Đặc tả:** [dac_ta.md](./dac_ta.md) · **Prompt:** [prompt_hop_den.md](./prompt_hop_den.md)
- **Cách sinh tài liệu:** bảng ở mục 1–3 được `tools/integration_v2/build_don_vi_reports.py` dựng từ docstring của từng hàm test (Kỹ thuật | Biến / Vùng | Precondition | Input | EO); cột RO và Result lấy từ `minh_chung/junit_hop_den.xml`. Vì vậy tài liệu và mã test luôn khớp 1–1.

## 0. Biến đầu vào và giá trị bình thường (từ docstring đầu tệp test)

IU-012 (save_draft) — Bộ test Hộp đen.

Biến đầu vào: mail.to ban đầu (rỗng / có), to (None / chuỗi), to_speakers (None / danh sách;
mỗi speaker có/không email), submissions (None / danh sách), attachments (None / danh sách).
Biên: số speaker có email trong to_speakers có biên B = 0 (không còn người nhận): xét {0, 1, 2}.
nom: mail.to = "", to = "a@example.org", to_speakers None, submissions None, attachments None.
Docstring mỗi test: Kỹ thuật | Biến / Vùng | Precondition | Input | EO

## 1. Phân tích giá trị biên (Biên mạnh & cận biên)

| Biến đầu vào | Điểm biên / cận biên đã xét |
|---|---|
| Số speaker có email | 0 (B; 1 speaker không email, mail.to rỗng); 1 (B+1); 2 (B+2, kèm 1 speaker không email) |

## 2. Phân tích phân hoạch tương đương (Phân hoạch yếu)

| Biến đầu vào | Lớp tương đương đã chọn (P = hợp lệ, I = không hợp lệ) |
|---|---|
| All-nom | to là chuỗi, không speaker (P1) |
| to | P2 (None, mail.to đã có) |
| Người nhận | I1 (mail.to rỗng, to None, không speaker) |
| attachments | P3 (danh sách) |
| submissions | P4 (danh sách 2 đề xuất) |

## 3. Bảng Test Case Hộp đen (8 ca chạy, 8 Pass, 0 Fail)

| Test Case ID | Kỹ thuật | Biến / Vùng / Biên | Precondition | Input | EO | RO (Actual Output) | Result |
|---|---|---|---|---|---|---|---|
| `IU-012-BB-01` | Phân hoạch | All-nom: to là chuỗi, không speaker (P1) | Không | save_draft(mail(to=""), to="a@example.org") | Trả mail; mail.to = "a@example.org"; save(force_insert=True) 1 lần | Đúng như kết quả mong đợi | **Pass** |
| `IU-012-BB-02` | Phân hoạch | to: P2 (None, mail.to đã có) | mail.to = "b@example.org" | save_draft(mail(to="b@example.org")) | Trả mail; mail.to giữ "b@example.org" | Đúng như kết quả mong đợi | **Pass** |
| `IU-012-BB-03` | Phân hoạch | Người nhận: I1 (mail.to rỗng, to None, không speaker) | Không | save_draft(mail(to="")) | Trả None; không gọi save | Đúng như kết quả mong đợi | **Pass** |
| `IU-012-BB-04` | Phân hoạch | attachments: P3 (danh sách) | Không | save_draft(mail, to="a@example.org", attachments=[{"name": "f.pdf"}]) | mail.attachments = [{"name": "f.pdf"}] | Đúng như kết quả mong đợi | **Pass** |
| `IU-012-BB-05` | Phân hoạch | submissions: P4 (danh sách 2 đề xuất) | Không | save_draft(mail, to="a@example.org", submissions=[s1, s2]) | mail.submissions.add(s1, s2) | Đúng như kết quả mong đợi | **Pass** |
| `IU-012-BB-06` | Biên | Số speaker có email = 0 (B; 1 speaker không email, mail.to rỗng) | Không | save_draft(mail(to=""), to_speakers=[sp(email="")]) | Trả None; speaker ghi nhật ký "pretalx.mail.skipped" (orga=True, data {"subject": "Tiêu đề"}); không lưu | Đúng như kết quả mong đợi | **Pass** |
| `IU-012-BB-07` | Cận biên | Số speaker có email = 1 (B+1) | Không | save_draft(mail(to=""), to_speakers=[sp1(email="s1@example.org")]) | Trả mail; to_speakers.add(sp1) | Đúng như kết quả mong đợi | **Pass** |
| `IU-012-BB-08` | Cận biên | Số speaker có email = 2 (B+2, kèm 1 speaker không email) | Không | save_draft(mail(to=""), to_speakers=(sp1, sp_no_mail, sp2)) | Trả mail; to_speakers.add(sp1, sp2); sp_no_mail ghi nhật ký skipped | Đúng như kết quả mong đợi | **Pass** |
