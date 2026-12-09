# Kiểm thử Hộp đen — IU-010 (`user_reviewer_teams_in_event`)

- **File nguồn:** `src/pretalx/event/domain/queries/team.py` (dòng 75–82)
- **File test:** `kiemthu_tests/Integration_v2/don_vi/bo_test_hop_den/test_IU_010_user_reviewer_teams_in_event.py`
- **Đặc tả:** [dac_ta.md](./dac_ta.md) · **Prompt:** [prompt_hop_den.md](./prompt_hop_den.md)
- **Cách sinh tài liệu:** bảng ở mục 1–3 được `tools/integration_v2/build_don_vi_reports.py` dựng từ docstring của từng hàm test (Kỹ thuật | Biến / Vùng | Precondition | Input | EO); cột RO và Result lấy từ `minh_chung/junit_hop_den.xml`. Vì vậy tài liệu và mã test luôn khớp 1–1.

## 0. Biến đầu vào và giá trị bình thường (từ docstring đầu tệp test)

IU-010 (user_reviewer_teams_in_event) — Bộ test Hộp đen.

Biến đầu vào: danh sách đội `user.cached_teams` (số đội), và với mỗi đội: is_reviewer (bool),
organiser_id (trùng/khác), all_events (bool), limit_event_pks (chứa/không chứa event.pk); event
(organiser_id=1, pk=10). Biên: số đội có biên B = 0 → xét {0, 1, 2} (−1 bất khả thi).
nom: 1 đội reviewer, cùng tổ chức, all_events=True.
Docstring mỗi test: Kỹ thuật | Biến / Vùng | Precondition | Input | EO

## 1. Phân tích giá trị biên (Biên mạnh & cận biên)

| Biến đầu vào | Điểm biên / cận biên đã xét |
|---|---|
| Số đội | 0 (B); 2 (B+2, một đội thoả một không) |

## 2. Phân tích phân hoạch tương đương (Phân hoạch yếu)

| Biến đầu vào | Lớp tương đương đã chọn (P = hợp lệ, I = không hợp lệ) |
|---|---|
| All-nom | 1 đội reviewer cùng tổ chức, mọi sự kiện (P1) |
| is_reviewer | P2 (False) |
| organiser_id | P3 (khác tổ chức) |
| limit_event_pks | P4 (giới hạn, chứa event.pk); P5 (giới hạn, không chứa event.pk) |

## 3. Bảng Test Case Hộp đen (7 ca chạy, 7 Pass, 0 Fail)

| Test Case ID | Kỹ thuật | Biến / Vùng / Biên | Precondition | Input | EO | RO (Actual Output) | Result |
|---|---|---|---|---|---|---|---|
| `IU-010-BB-01` | Phân hoạch | All-nom: 1 đội reviewer cùng tổ chức, mọi sự kiện (P1) | Không | user_reviewer_teams_in_event(user[T1], event) | [T1] | Đúng như kết quả mong đợi | **Pass** |
| `IU-010-BB-02` | Phân hoạch | is_reviewer: P2 (False) | Không | user_reviewer_teams_in_event(user[T(rev=False)], event) | [] | Đúng như kết quả mong đợi | **Pass** |
| `IU-010-BB-03` | Phân hoạch | organiser_id: P3 (khác tổ chức) | Không | user_reviewer_teams_in_event(user[T(org=2)], event) | [] | Đúng như kết quả mong đợi | **Pass** |
| `IU-010-BB-04` | Phân hoạch | limit_event_pks: P4 (giới hạn, chứa event.pk) | Không | user_reviewer_teams_in_event(user[T(all_events=False, pks={10})], event) | [T] | Đúng như kết quả mong đợi | **Pass** |
| `IU-010-BB-05` | Phân hoạch | limit_event_pks: P5 (giới hạn, không chứa event.pk) | Không | user_reviewer_teams_in_event(user[T(all_events=False, pks={11})], event) | [] | Đúng như kết quả mong đợi | **Pass** |
| `IU-010-BB-06` | Biên | Số đội = 0 (B) | Không | user_reviewer_teams_in_event(user[], event) | [] | Đúng như kết quả mong đợi | **Pass** |
| `IU-010-BB-07` | Cận biên | Số đội = 2 (B+2, một đội thoả một không) | Không | user_reviewer_teams_in_event(user[T1, T2(rev=False)], event) | [T1] (giữ thứ tự) | Đúng như kết quả mong đợi | **Pass** |
