# Kiểm thử Hộp đen — IU-028 (`is_reviewer`)

- **File nguồn:** `src/pretalx/person/rules.py` (dòng 16–25)
- **File test:** `kiemthu_tests/Integration_v2/don_vi/bo_test_hop_den/test_IU_028_is_reviewer.py`
- **Đặc tả:** [dac_ta.md](./dac_ta.md) · **Prompt:** [prompt_hop_den.md](./prompt_hop_den.md)
- **Cách sinh tài liệu:** bảng ở mục 1–3 được `tools/integration_v2/build_don_vi_reports.py` dựng từ docstring của từng hàm test (Kỹ thuật | Biến / Vùng | Precondition | Input | EO); cột RO và Result lấy từ `minh_chung/junit_hop_den.xml`. Vì vậy tài liệu và mã test luôn khớp 1–1.

## 0. Biến đầu vào và giá trị bình thường (từ docstring đầu tệp test)

IU-028 (is_reviewer) — Bộ test Hộp đen.

Biến đầu vào: user (đăng nhập / ẩn danh / None), obj (có event / event None / không có thuộc tính
event / None), kết quả user_reviewer_teams_in_event (stub). Biên: số đội reviewer có biên B = 0:
xét {0, 1, 2}. nom: user đăng nhập, obj có event, 1 đội reviewer.
Docstring mỗi test: Kỹ thuật | Biến / Vùng | Precondition | Input | EO

## 1. Phân tích giá trị biên (Biên mạnh & cận biên)

| Biến đầu vào | Điểm biên / cận biên đã xét |
|---|---|
| Số đội reviewer | 0 (B); 2 (B+2) |

## 2. Phân tích phân hoạch tương đương (Phân hoạch yếu)

| Biến đầu vào | Lớp tương đương đã chọn (P = hợp lệ, I = không hợp lệ) |
|---|---|
| All-nom (P1) | — |
| user | I1 (None); I2 (ẩn danh) |
| obj | I3 (None); I4 (không có thuộc tính event) |
| obj.event | I5 (None) |

## 3. Bảng Test Case Hộp đen (8 ca chạy, 8 Pass, 0 Fail)

| Test Case ID | Kỹ thuật | Biến / Vùng / Biên | Precondition | Input | EO | RO (Actual Output) | Result |
|---|---|---|---|---|---|---|---|
| `IU-028-BB-01` | Phân hoạch | All-nom (P1) | 1 đội reviewer | is_reviewer(user đăng nhập, obj có event) | True; gọi user_reviewer_teams_in_event(user, obj.event) | Đúng như kết quả mong đợi | **Pass** |
| `IU-028-BB-02` | Phân hoạch | user: I1 (None) | Không | is_reviewer(None, obj) | False; không gọi tra cứu đội | Đúng như kết quả mong đợi | **Pass** |
| `IU-028-BB-03` | Phân hoạch | user: I2 (ẩn danh) | Không | is_reviewer(user ẩn danh, obj) | False | Đúng như kết quả mong đợi | **Pass** |
| `IU-028-BB-04` | Phân hoạch | obj: I3 (None) | Không | is_reviewer(user, None) | False | Đúng như kết quả mong đợi | **Pass** |
| `IU-028-BB-05` | Phân hoạch | obj: I4 (không có thuộc tính event) | Không | is_reviewer(user, obj(name="x")) | False | Đúng như kết quả mong đợi | **Pass** |
| `IU-028-BB-06` | Phân hoạch | obj.event: I5 (None) | Không | is_reviewer(user, obj(event=None)) | False | Đúng như kết quả mong đợi | **Pass** |
| `IU-028-BB-07` | Biên | Số đội reviewer = 0 (B) | tra cứu → [] | is_reviewer(user, obj) | False | Đúng như kết quả mong đợi | **Pass** |
| `IU-028-BB-08` | Cận biên | Số đội reviewer = 2 (B+2) | tra cứu → [T1, T2] | is_reviewer(user, obj) | True | Đúng như kết quả mong đợi | **Pass** |
