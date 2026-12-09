# Kiểm thử Hộp đen — IU-015 (`delivery_html_body`)

- **File nguồn:** `src/pretalx/mail/domain/render.py` (dòng 151–172)
- **File test:** `kiemthu_tests/Integration_v2/don_vi/bo_test_hop_den/test_IU_015_delivery_html_body.py`
- **Đặc tả:** [dac_ta.md](./dac_ta.md) · **Prompt:** [prompt_hop_den.md](./prompt_hop_den.md)
- **Cách sinh tài liệu:** bảng ở mục 1–3 được `tools/integration_v2/build_don_vi_reports.py` dựng từ docstring của từng hàm test (Kỹ thuật | Biến / Vùng | Precondition | Input | EO); cột RO và Result lấy từ `minh_chung/junit_hop_den.xml`. Vì vậy tài liệu và mã test luôn khớp 1–1.

## 0. Biến đầu vào và giá trị bình thường (từ docstring đầu tệp test)

IU-015 (delivery_html_body) — Bộ test Hộp đen.

Biến đầu vào: mail.text_html (str / rỗng / None), mail.text (str). render_markdown_abslinks là
phụ thuộc → stub. Độ dài text_html có biên B = 0: xét {0, 1} (rỗng vẫn khác None).
nom: text_html "<p>Đã render</p>", text "**md**".
Docstring mỗi test: Kỹ thuật | Biến / Vùng | Precondition | Input | EO

## 1. Phân tích giá trị biên (Biên mạnh & cận biên)

| Biến đầu vào | Điểm biên / cận biên đã xét |
|---|---|
| Độ dài text_html | 0 (B, chuỗi rỗng); 1 (B+1) |

## 2. Phân tích phân hoạch tương đương (Phân hoạch yếu)

| Biến đầu vào | Lớp tương đương đã chọn (P = hợp lệ, I = không hợp lệ) |
|---|---|
| All-nom | text_html có (P1) |
| text_html | P2 (None) |

## 3. Bảng Test Case Hộp đen (4 ca chạy, 4 Pass, 0 Fail)

| Test Case ID | Kỹ thuật | Biến / Vùng / Biên | Precondition | Input | EO | RO (Actual Output) | Result |
|---|---|---|---|---|---|---|---|
| `IU-015-BB-01` | Phân hoạch | All-nom: text_html có (P1) | Không | delivery_html_body(mail(text_html="<p>Đã render</p>", text="**md**")) | SafeString "<p>Đã render</p>"; không gọi render_markdown_abslinks | Đúng như kết quả mong đợi | **Pass** |
| `IU-015-BB-02` | Phân hoạch | text_html: P2 (None) | Không | delivery_html_body(mail(text_html=None, text="**md**")) | "MD:**md**" (kết quả render_markdown_abslinks(text)) | Đúng như kết quả mong đợi | **Pass** |
| `IU-015-BB-03` | Biên | Độ dài text_html = 0 (B, chuỗi rỗng) | Không | delivery_html_body(mail(text_html="", text="**md**")) | SafeString ""; không gọi render_markdown_abslinks | Đúng như kết quả mong đợi | **Pass** |
| `IU-015-BB-04` | Cận biên | Độ dài text_html = 1 (B+1) | Không | delivery_html_body(mail(text_html="x", text="**md**")) | SafeString "x" | Đúng như kết quả mong đợi | **Pass** |
