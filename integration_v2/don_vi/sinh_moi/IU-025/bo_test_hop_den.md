# Kiểm thử Hộp đen — IU-025 (`deactivate_user`)

- **File nguồn:** `src/pretalx/person/domain/user.py` (dòng 50–101)
- **File test:** `kiemthu_tests/Integration_v2/don_vi/bo_test_hop_den/test_IU_025_deactivate_user.py`
- **Đặc tả:** [dac_ta.md](./dac_ta.md) · **Prompt:** [prompt_hop_den.md](./prompt_hop_den.md)
- **Cách sinh tài liệu:** bảng ở mục 1–3 được `tools/integration_v2/build_don_vi_reports.py` dựng từ docstring của từng hàm test (Kỹ thuật | Biến / Vùng | Precondition | Input | EO); cột RO và Result lấy từ `minh_chung/junit_hop_den.xml`. Vì vậy tài liệu và mã test luôn khớp 1–1.

## 0. Biến đầu vào và giá trị bình thường (từ docstring đầu tệp test)

IU-025 (deactivate_user) — Bộ test Hộp đen.

Biến đầu vào: user (thông tin cá nhân, profiles, teams), số lần email ngẫu nhiên bị trùng
(stub User.objects), số câu trả lời chứa dữ liệu cá nhân (stub Answer), số đội của người dùng.
get_random_string và tín hiệu delete_user → stub. Gọi qua `__wrapped__`.
Biên: số đội có biên B = 0: xét {0, 1, 2}; số lần trùng email B = 0: xét {0, 1}.
nom: không trùng email, 1 câu trả lời cá nhân, 1 đội.
Docstring mỗi test: Kỹ thuật | Biến / Vùng | Precondition | Input | EO

## 1. Phân tích giá trị biên (Biên mạnh & cận biên)

| Biến đầu vào | Điểm biên / cận biên đã xét |
|---|---|
| Số lần trùng email | 1 (B+1) |
| Số đội | 0 (B); 2 (B+2) |

## 2. Phân tích phân hoạch tương đương (Phân hoạch yếu)

| Biến đầu vào | Lớp tương đương đã chọn (P = hợp lệ, I = không hợp lệ) |
|---|---|
| All-nom (P1) | — |
| Câu trả lời cá nhân | P2 (không có) |

## 3. Bảng Test Case Hộp đen (5 ca chạy, 5 Pass, 0 Fail)

| Test Case ID | Kỹ thuật | Biến / Vùng / Biên | Precondition | Input | EO | RO (Actual Output) | Result |
|---|---|---|---|---|---|---|---|
| `IU-025-BB-01` | Phân hoạch | All-nom (P1) | không trùng email; 1 câu trả lời cá nhân; 1 đội | deactivate_user(user) | email "deleted_user_R00000000000@localhost"; name "Deleted User"; is_active/is_superuser/is_administrator False; locale "en"; timezone "UTC"; token/mốc/pending/ảnh = None; UNVERIFIED; set_unusable_password, delete_files, save được gọi; profiles.update không đụng code/guid/origin/has_arrived…; câu trả lời bị xoá; gỡ khỏi đội; tín hiệu delete_user(user, db_delete=True) | Đúng như kết quả mong đợi | **Pass** |
| `IU-025-BB-02` | Cận biên | Số lần trùng email = 1 (B+1) | email ngẫu nhiên đầu đã tồn tại | deactivate_user(user) | email lấy chuỗi ngẫu nhiên thứ hai "deleted_user_R00000000001@localhost" | Đúng như kết quả mong đợi | **Pass** |
| `IU-025-BB-03` | Phân hoạch | Câu trả lời cá nhân: P2 (không có) | Không | deactivate_user(user) | Không lỗi; vẫn phát tín hiệu delete_user | Đúng như kết quả mong đợi | **Pass** |
| `IU-025-BB-04` | Biên | Số đội = 0 (B) | Không | deactivate_user(user không đội) | Không gỡ đội nào; vẫn lưu và phát tín hiệu | Đúng như kết quả mong đợi | **Pass** |
| `IU-025-BB-05` | Cận biên | Số đội = 2 (B+2) | Không | deactivate_user(user 2 đội) | Gỡ người dùng khỏi cả 2 đội | Đúng như kết quả mong đợi | **Pass** |
