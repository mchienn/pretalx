# Kiểm thử Hộp đen — IU-013 (`build_trusted_mail`)

- **File nguồn:** `src/pretalx/mail/domain/render.py` (dòng 105–116)
- **File test:** `kiemthu_tests/Integration_v2/don_vi/bo_test_hop_den/test_IU_013_build_trusted_mail.py`
- **Đặc tả:** [dac_ta.md](./dac_ta.md) · **Prompt:** [prompt_hop_den.md](./prompt_hop_den.md)
- **Cách sinh tài liệu:** bảng ở mục 1–3 được `tools/integration_v2/build_don_vi_reports.py` dựng từ docstring của từng hàm test (Kỹ thuật | Biến / Vùng | Precondition | Input | EO); cột RO và Result lấy từ `minh_chung/junit_hop_den.xml`. Vì vậy tài liệu và mã test luôn khớp 1–1.

## 0. Biến đầu vào và giá trị bình thường (từ docstring đầu tệp test)

IU-013 (build_trusted_mail) — Bộ test Hộp đen.

Biến đầu vào: event (None), to (str / None), subject (str, độ dài), text (str), locale (str / None).
Biên: độ dài subject, ngưỡng 200 ký tự → xét {199, 200, 201}. nom: subject "Mời bạn gửi đề xuất"
(19 ký tự), to "a@example.org", text "Nội dung", locale "vi", event None.
Docstring mỗi test: Kỹ thuật | Biến / Vùng | Precondition | Input | EO

## 1. Phân tích giá trị biên (Biên mạnh & cận biên)

| Biến đầu vào | Điểm biên / cận biên đã xét |
|---|---|
| Độ dài subject | 199 (B-1); 200 (B); 201 (B+1) |

## 2. Phân tích phân hoạch tương đương (Phân hoạch yếu)

| Biến đầu vào | Lớp tương đương đã chọn (P = hợp lệ, I = không hợp lệ) |
|---|---|
| All-nom (P1) | — |
| to, locale | P2 (None) |

## 3. Bảng Test Case Hộp đen (5 ca chạy, 5 Pass, 0 Fail)

| Test Case ID | Kỹ thuật | Biến / Vùng / Biên | Precondition | Input | EO | RO (Actual Output) | Result |
|---|---|---|---|---|---|---|---|
| `IU-013-BB-01` | Phân hoạch | All-nom (P1) | Không | build_trusted_mail(event=None, to="a@example.org", subject="Mời bạn gửi đề xuất", text="Nội dung", locale="vi") | QueuedMail chưa lưu; to, subject, text, locale đúng như vào; subject và text là SafeString; text_html None | Đúng như kết quả mong đợi | **Pass** |
| `IU-013-BB-02` | Phân hoạch | to, locale: P2 (None) | Không | build_trusted_mail(event=None, to=None, subject=…, text=…, locale=None) | to = None, locale = None | Đúng như kết quả mong đợi | **Pass** |
| `IU-013-BB-03` | Cận biên | Độ dài subject = 199 (B-1) | Không | build_trusted_mail(subject="a"*199, …) | subject giữ nguyên 199 ký tự | Đúng như kết quả mong đợi | **Pass** |
| `IU-013-BB-04` | Biên | Độ dài subject = 200 (B) | Không | build_trusted_mail(subject="a"*200, …) | subject giữ nguyên 200 ký tự | Đúng như kết quả mong đợi | **Pass** |
| `IU-013-BB-05` | Cận biên | Độ dài subject = 201 (B+1) | Không | build_trusted_mail(subject="a"*201, …) | subject = "a"*198 + "…" (199 ký tự) | Đúng như kết quả mong đợi | **Pass** |
