# Kiểm thử Hộp đen — IU-003 (`render_mail_body`)

- **File nguồn:** `src/pretalx/common/templatetags/rich_text.py` (dòng 358–366)
- **File test:** `kiemthu_tests/Integration_v2/don_vi/bo_test_hop_den/test_IU_003_render_mail_body.py`
- **Đặc tả:** [dac_ta.md](./dac_ta.md) · **Prompt:** [prompt_hop_den.md](./prompt_hop_den.md)
- **Cách sinh tài liệu:** bảng ở mục 1–3 được `tools/integration_v2/build_don_vi_reports.py` dựng từ docstring của từng hàm test (Kỹ thuật | Biến / Vùng | Precondition | Input | EO); cột RO và Result lấy từ `minh_chung/junit_hop_den.xml`. Vì vậy tài liệu và mã test luôn khớp 1–1.

## 0. Biến đầu vào và giá trị bình thường (từ docstring đầu tệp test)

IU-003 (render_mail_body) — Bộ test Hộp đen.

Biến đầu vào: `text` (str markdown). Biến độ dài chuỗi có biên B = 0 (rỗng): xét {0, 1}
(độ dài -1 bất khả thi). nom: "Xin chào **Nam**" (độ dài 16).
Docstring mỗi test: Kỹ thuật | Biến / Vùng | Precondition | Input | EO

## 1. Phân tích giá trị biên (Biên mạnh & cận biên)

| Biến đầu vào | Điểm biên / cận biên đã xét |
|---|---|
| Độ dài text | 0 (B); 1 (B+1) |

## 2. Phân tích phân hoạch tương đương (Phân hoạch yếu)

| Biến đầu vào | Lớp tương đương đã chọn (P = hợp lệ, I = không hợp lệ) |
|---|---|
| All-nom | markdown thường (P1) |
| text | P2 (có thẻ nguy hiểm) |

## 3. Bảng Test Case Hộp đen (4 ca chạy, 4 Pass, 0 Fail)

| Test Case ID | Kỹ thuật | Biến / Vùng / Biên | Precondition | Input | EO | RO (Actual Output) | Result |
|---|---|---|---|---|---|---|---|
| `IU-003-BB-01` | Phân hoạch | All-nom: markdown thường (P1) | Không | render_mail_body("Xin chào **Nam**") | HTML chứa "<strong>Nam</strong>" | Đúng như kết quả mong đợi | **Pass** |
| `IU-003-BB-02` | Phân hoạch | text: P2 (có thẻ nguy hiểm) | Không | render_mail_body("a<script>alert(1)</script>") | Kết quả không chứa thẻ "<script>" | Đúng như kết quả mong đợi | **Pass** |
| `IU-003-BB-03` | Biên | Độ dài text = 0 (B) | Không | render_mail_body("") | "" (chuỗi rỗng) | Đúng như kết quả mong đợi | **Pass** |
| `IU-003-BB-04` | Cận biên | Độ dài text = 1 (B+1) | Không | render_mail_body("x") | HTML chứa "x" | Đúng như kết quả mong đợi | **Pass** |
