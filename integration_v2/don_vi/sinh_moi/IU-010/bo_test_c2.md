# IU-010 · `user_reviewer_teams_in_event` — Bộ test Hộp trắng (C2)

- Source File: `src/pretalx/event/domain/queries/team.py` (dòng 75–82)
- Test File: `kiemthu_tests/Integration_v2/don_vi/bo_test_c2/test_IU_010_user_reviewer_teams_in_event.py`
- CFG: [cfg.txt](./cfg.txt) (`N = 3`, `E = 2`, `V(G) = 1`, `C2 = 0/0 (không có nhánh đo được)`)
- Phủ câu lệnh của hàm: 1/1
- Cấu hình coverage: của pretalx (`pyproject.toml`)
- Số ca kiểm thử thực tế: **1 ca**
- Đường đi được dựng từ các cung coverage.py đo được khi chạy từng test (cùng cách với bước 8.1 của v2), không do người hay AI tự viết.

## 1. Đường đi kiểm thử

| Path | Test Case ID | Đường đi (theo số nút CFG) | Các nhánh C2 phủ |
|---|---|---|---|
| P1 | IU-010-WB-01 | `START → 1 → EXIT` | — (không có nhánh đo được) |

## 2. Bảng Test Case Hộp trắng (C2)

| Test Case ID | Path | Test Function | Nhánh mục tiêu (thiết kế) | Input | Expected Output (EO) | Nhánh phủ (đo được) | Result |
|---|---|---|---|---|---|---|---|
| IU-010-WB-01 | P1 | `test_c2_p1_single_path` | Đường duy nhất | user_reviewer_teams_in_event(user[T thoả, T2 không reviewer], event) | [T] | — (không có nhánh đo được) | Pass |
