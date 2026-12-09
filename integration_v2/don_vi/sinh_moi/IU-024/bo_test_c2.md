# IU-024 · `change_password_after_reset` — Bộ test Hộp trắng (C2)

- Source File: `src/pretalx/person/domain/user.py` (dòng 198–211)
- Test File: `kiemthu_tests/Integration_v2/don_vi/bo_test_c2/test_IU_024_change_password_after_reset.py`
- CFG: [cfg.txt](./cfg.txt) (`N = 7`, `E = 8`, `V(G) = 3`, `C2 = 4/4 (100.0%)`)
- Phủ câu lệnh của hàm: 7/7
- Cấu hình coverage: của pretalx (`pyproject.toml`)
- Số ca kiểm thử thực tế: **3 ca**
- Đường đi được dựng từ các cung coverage.py đo được khi chạy từng test (cùng cách với bước 8.1 của v2), không do người hay AI tự viết.

## 1. Đường đi kiểm thử

| Path | Test Case ID | Đường đi (theo số nút CFG) | Các nhánh C2 phủ |
|---|---|---|---|
| P1 | IU-024-WB-01 | `START → 1 → 2 → EXIT` | L201→L202 (Đúng) |
| P2 | IU-024-WB-02 | `START → 1 → 3 → 4 → EXIT` | L201→L203 (Sai); L208→L209 (Đúng) |
| P3 | IU-024-WB-03 | `START → 1 → 3 → 5 → EXIT` | L201→L203 (Sai); L208→L210 (Sai) |

## 2. Bảng Test Case Hộp trắng (C2)

| Test Case ID | Path | Test Function | Nhánh mục tiêu (thiết kế) | Input | Expected Output (EO) | Nhánh phủ (đo được) | Result |
|---|---|---|---|---|---|---|---|
| IU-024-WB-01 | P1 | `test_c2_p1_no_token` | L201→L202 (Đúng) | change_password_after_reset("", "p") | False | L201→L202 (Đúng) | Pass |
| IU-024-WB-02 | P2 | `test_c2_p2_user_not_found` | L201→L203 (Sai); L208→L209 (Đúng) | change_password_after_reset("t", "p"), truy vấn → None | False | L201→L203 (Sai); L208→L209 (Đúng) | Pass |
| IU-024-WB-03 | P3 | `test_c2_p3_user_found` | L201→L203 (Sai); L208→L210 (Sai) | change_password_after_reset("t", "p"), truy vấn → U | True; change_password(U, "p") | L201→L203 (Sai); L208→L210 (Sai) | Pass |
