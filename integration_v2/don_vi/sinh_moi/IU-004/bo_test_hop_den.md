# Kiểm thử Hộp đen — IU-004 (`render_markdown_abslinks`)

- **File nguồn:** `src/pretalx/common/templatetags/rich_text.py` (dòng 352–355)
- **File test:** `kiemthu_tests/Integration_v2/don_vi/bo_test_hop_den/test_IU_004_render_markdown_abslinks.py`
- **Đặc tả:** [dac_ta.md](./dac_ta.md) · **Prompt:** [prompt_hop_den.md](./prompt_hop_den.md)
- **Cách sinh tài liệu:** bảng ở mục 1–3 được `tools/integration_v2/build_don_vi_reports.py` dựng từ docstring của từng hàm test (Kỹ thuật | Biến / Vùng | Precondition | Input | EO); cột RO và Result lấy từ `minh_chung/junit_hop_den.xml`. Vì vậy tài liệu và mã test luôn khớp 1–1.

## 0. Biến đầu vào và giá trị bình thường (từ docstring đầu tệp test)

IU-004 (render_markdown_abslinks) — Bộ test Hộp đen.

Biến đầu vào: `text` (str markdown). Độ dài chuỗi có biên B = 0: xét {0, 1}.
nom: "Xem [trang](https://example.com/a)".
Docstring mỗi test: Kỹ thuật | Biến / Vùng | Precondition | Input | EO

## 1. Phân tích giá trị biên (Biên mạnh & cận biên)

| Biến đầu vào | Điểm biên / cận biên đã xét |
|---|---|
| Độ dài text | 0 (B); 1 (B+1) |

## 2. Phân tích phân hoạch tương đương (Phân hoạch yếu)

| Biến đầu vào | Lớp tương đương đã chọn (P = hợp lệ, I = không hợp lệ) |
|---|---|
| All-nom | liên kết markdown tuyệt đối (P1) |
| text | P2 (URL trần); P3 (thẻ nguy hiểm) |

## 3. Bảng Test Case Hộp đen (5 ca chạy, 5 Pass, 0 Fail)

| Test Case ID | Kỹ thuật | Biến / Vùng / Biên | Precondition | Input | EO | RO (Actual Output) | Result |
|---|---|---|---|---|---|---|---|
| `IU-004-BB-01` | Phân hoạch | All-nom: liên kết markdown tuyệt đối (P1) | Không | render_markdown_abslinks("Xem [trang](https://example.com/a)") | Thẻ <a> có href="https://example.com/a", không có "/redirect/" | Đúng như kết quả mong đợi | **Pass** |
| `IU-004-BB-02` | Phân hoạch | text: P2 (URL trần) | Không | render_markdown_abslinks("Vào https://example.org nhé") | Có liên kết tới "https://example.org", không có "/redirect/" | Đúng như kết quả mong đợi | **Pass** |
| `IU-004-BB-03` | Phân hoạch | text: P3 (thẻ nguy hiểm) | Không | render_markdown_abslinks("<script>x()</script>") | Không chứa "<script>" | Đúng như kết quả mong đợi | **Pass** |
| `IU-004-BB-04` | Biên | Độ dài text = 0 (B) | Không | render_markdown_abslinks("") | "" | Đúng như kết quả mong đợi | **Pass** |
| `IU-004-BB-05` | Cận biên | Độ dài text = 1 (B+1) | Không | render_markdown_abslinks("y") | HTML chứa "y" | Đúng như kết quả mong đợi | **Pass** |
