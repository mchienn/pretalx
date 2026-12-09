# Kiểm thử Hộp đen — IU-027 (`shred_user`)

- **File nguồn:** `src/pretalx/person/domain/user.py` (dòng 105–131)
- **File test:** `kiemthu_tests/Integration_v2/don_vi/bo_test_hop_den/test_IU_027_shred_user.py`
- **Đặc tả:** [dac_ta.md](./dac_ta.md) · **Prompt:** [prompt_hop_den.md](./prompt_hop_den.md)
- **Cách sinh tài liệu:** bảng ở mục 1–3 được `tools/integration_v2/build_don_vi_reports.py` dựng từ docstring của từng hàm test (Kỹ thuật | Biến / Vùng | Precondition | Input | EO); cột RO và Result lấy từ `minh_chung/junit_hop_den.xml`. Vì vậy tài liệu và mã test luôn khớp 1–1.

## 0. Biến đầu vào và giá trị bình thường (từ docstring đầu tệp test)

IU-027 (shred_user) — Bộ test Hộp đen.

Biến đầu vào: user; 4 điều kiện chặn xoá (có đề xuất / có đội / có câu trả lời speaker / có câu
trả lời đề xuất – mỗi cái bool, stub CSDL); số câu trả lời review (stub). actions_by, Feedback,
tín hiệu delete_user → stub. Gọi qua `__wrapped__`. Biên: số câu trả lời review B = 0: xét {0, 1, 2}.
nom: không có điều kiện chặn, 1 câu trả lời review.
Docstring mỗi test: Kỹ thuật | Biến / Vùng | Precondition | Input | EO

## 1. Phân tích giá trị biên (Biên mạnh & cận biên)

| Biến đầu vào | Điểm biên / cận biên đã xét |
|---|---|
| Số câu trả lời review | 0 (B); 2 (B+2) |

## 2. Phân tích phân hoạch tương đương (Phân hoạch yếu)

| Biến đầu vào | Lớp tương đương đã chọn (P = hợp lệ, I = không hợp lệ) |
|---|---|
| All-nom | không có điều kiện chặn (P1) |
| Điều kiện chặn | I1–I4 (có đề xuất / đội / câu trả lời speaker / câu trả lời đề xuất; mỗi ca đúng 1 điều kiện) [tham số: sub]; I1–I4 (có đề xuất / đội / câu trả lời speaker / câu trả lời đề xuất; mỗi ca đúng 1 điều kiện) [tham số: teams]; I1–I4 (có đề xuất / đội / câu trả lời speaker / câu trả lời đề xuất; mỗi ca đúng 1 điều kiện) [tham số: ans_speaker]; I1–I4 (có đề xuất / đội / câu trả lời speaker / câu trả lời đề xuất; mỗi ca đúng 1 điều kiện) [tham số: ans_sub] |

## 3. Bảng Test Case Hộp đen (7 ca chạy, 7 Pass, 0 Fail)

| Test Case ID | Kỹ thuật | Biến / Vùng / Biên | Precondition | Input | EO | RO (Actual Output) | Result |
|---|---|---|---|---|---|---|---|
| `IU-027-BB-01` | Phân hoạch | All-nom: không có điều kiện chặn (P1) | 1 câu trả lời review | shred_user(user) | Xoá nhật ký; actions_by(user).update(person=None); delete_files; review.delete(skip_log=True); Feedback.delete(); tín hiệu delete_user(user, db_delete=True); user.delete() | Đúng như kết quả mong đợi | **Pass** |
| `IU-027-BB-02` | Phân hoạch | Điều kiện chặn: I1–I4 (có đề xuất / đội / câu trả lời speaker / câu trả lời đề xuất; mỗi ca đúng 1 điều kiện) [tham số: sub] | đúng 1 điều kiện là True | shred_user(user) | Ném UserDeletionError chứa "Cannot delete user <a@x.org>"; không xoá người dùng | Đúng như kết quả mong đợi | **Pass** |
| `IU-027-BB-03` | Phân hoạch | Điều kiện chặn: I1–I4 (có đề xuất / đội / câu trả lời speaker / câu trả lời đề xuất; mỗi ca đúng 1 điều kiện) [tham số: teams] | đúng 1 điều kiện là True | shred_user(user) | Ném UserDeletionError chứa "Cannot delete user <a@x.org>"; không xoá người dùng | Đúng như kết quả mong đợi | **Pass** |
| `IU-027-BB-04` | Phân hoạch | Điều kiện chặn: I1–I4 (có đề xuất / đội / câu trả lời speaker / câu trả lời đề xuất; mỗi ca đúng 1 điều kiện) [tham số: ans_speaker] | đúng 1 điều kiện là True | shred_user(user) | Ném UserDeletionError chứa "Cannot delete user <a@x.org>"; không xoá người dùng | Đúng như kết quả mong đợi | **Pass** |
| `IU-027-BB-05` | Phân hoạch | Điều kiện chặn: I1–I4 (có đề xuất / đội / câu trả lời speaker / câu trả lời đề xuất; mỗi ca đúng 1 điều kiện) [tham số: ans_sub] | đúng 1 điều kiện là True | shred_user(user) | Ném UserDeletionError chứa "Cannot delete user <a@x.org>"; không xoá người dùng | Đúng như kết quả mong đợi | **Pass** |
| `IU-027-BB-06` | Biên | Số câu trả lời review = 0 (B) | Không | shred_user(user) | Vẫn xoá người dùng | Đúng như kết quả mong đợi | **Pass** |
| `IU-027-BB-07` | Cận biên | Số câu trả lời review = 2 (B+2) | Không | shred_user(user) | Cả 2 câu trả lời được delete(skip_log=True) | Đúng như kết quả mong đợi | **Pass** |
