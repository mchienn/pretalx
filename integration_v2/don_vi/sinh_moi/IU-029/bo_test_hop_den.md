# Kiểm thử Hộp đen — IU-029 (`can_delete_access_code`)

- **File nguồn:** `src/pretalx/submission/domain/access_code.py` (dòng 18–20)
- **File test:** `kiemthu_tests/Integration_v2/don_vi/bo_test_hop_den/test_IU_029_can_delete_access_code.py`
- **Đặc tả:** [dac_ta.md](./dac_ta.md) · **Prompt:** [prompt_hop_den.md](./prompt_hop_den.md)
- **Cách sinh tài liệu:** bảng ở mục 1–3 được `tools/integration_v2/build_don_vi_reports.py` dựng từ docstring của từng hàm test (Kỹ thuật | Biến / Vùng | Precondition | Input | EO); cột RO và Result lấy từ `minh_chung/junit_hop_den.xml`. Vì vậy tài liệu và mã test luôn khớp 1–1.

## 0. Biến đầu vào và giá trị bình thường (từ docstring đầu tệp test)

IU-029 (can_delete_access_code) — Bộ test Hộp đen.

Biến đầu vào: access_code.submissions.exists() (bool, stub). Không có biên số → chỉ phân hoạch.
nom: chưa có đề xuất dùng mã.
Docstring mỗi test: Kỹ thuật | Biến / Vùng | Precondition | Input | EO

## 1. Phân tích giá trị biên (Biên mạnh & cận biên)

Không có biến mang biên số (chỉ bool, enum, đối tượng hoặc chuỗi tự do) – chỉ phân hoạch.

## 2. Phân tích phân hoạch tương đương (Phân hoạch yếu)

| Biến đầu vào | Lớp tương đương đã chọn (P = hợp lệ, I = không hợp lệ) |
|---|---|
| All-nom | chưa dùng (P1) |
| Đã dùng | P2 |

## 3. Bảng Test Case Hộp đen (2 ca chạy, 2 Pass, 0 Fail)

| Test Case ID | Kỹ thuật | Biến / Vùng / Biên | Precondition | Input | EO | RO (Actual Output) | Result |
|---|---|---|---|---|---|---|---|
| `IU-029-BB-01` | Phân hoạch | All-nom: chưa dùng (P1) | submissions.exists() → False | can_delete_access_code(code) | True | Đúng như kết quả mong đợi | **Pass** |
| `IU-029-BB-02` | Phân hoạch | Đã dùng: P2 | submissions.exists() → True | can_delete_access_code(code) | False | Đúng như kết quả mong đợi | **Pass** |
