# Kiểm thử Hộp đen — IU-007 (`is_htmx`)

- **File nguồn:** `src/pretalx/common/views/helpers.py` (dòng 27–28)
- **File test:** `kiemthu_tests/Integration_v2/don_vi/bo_test_hop_den/test_IU_007_is_htmx.py`
- **Đặc tả:** [dac_ta.md](./dac_ta.md) · **Prompt:** [prompt_hop_den.md](./prompt_hop_den.md)
- **Cách sinh tài liệu:** bảng ở mục 1–3 được `tools/integration_v2/build_don_vi_reports.py` dựng từ docstring của từng hàm test (Kỹ thuật | Biến / Vùng | Precondition | Input | EO); cột RO và Result lấy từ `minh_chung/junit_hop_den.xml`. Vì vậy tài liệu và mã test luôn khớp 1–1.

## 0. Biến đầu vào và giá trị bình thường (từ docstring đầu tệp test)

IU-007 (is_htmx) — Bộ test Hộp đen.

Biến đầu vào: header `HX-Request` của request (str / rỗng / không có). Độ dài giá trị header có
biên B = 0: xét {0, 1} (độ dài -1 bất khả thi). nom: "true".
Docstring mỗi test: Kỹ thuật | Biến / Vùng | Precondition | Input | EO

## 1. Phân tích giá trị biên (Biên mạnh & cận biên)

| Biến đầu vào | Điểm biên / cận biên đã xét |
|---|---|
| Độ dài giá trị header | 0 (B); 1 (B+1) |

## 2. Phân tích phân hoạch tương đương (Phân hoạch yếu)

| Biến đầu vào | Lớp tương đương đã chọn (P = hợp lệ, I = không hợp lệ) |
|---|---|
| All-nom | có header "true" (P1) |
| Header | P2 (không có) |

## 3. Bảng Test Case Hộp đen (4 ca chạy, 4 Pass, 0 Fail)

| Test Case ID | Kỹ thuật | Biến / Vùng / Biên | Precondition | Input | EO | RO (Actual Output) | Result |
|---|---|---|---|---|---|---|---|
| `IU-007-BB-01` | Phân hoạch | All-nom: có header "true" (P1) | Không | is_htmx(GET / với HX-Request: "true") | True | Đúng như kết quả mong đợi | **Pass** |
| `IU-007-BB-02` | Phân hoạch | Header: P2 (không có) | Không | is_htmx(GET / không header) | False | Đúng như kết quả mong đợi | **Pass** |
| `IU-007-BB-03` | Biên | Độ dài giá trị header = 0 (B) | Không | is_htmx(GET / với HX-Request: "") | False | Đúng như kết quả mong đợi | **Pass** |
| `IU-007-BB-04` | Cận biên | Độ dài giá trị header = 1 (B+1) | Không | is_htmx(GET / với HX-Request: "1") | True | Đúng như kết quả mong đợi | **Pass** |
