# IU-027 · `shred_user` — Bộ test Hộp trắng (C2)

- Source File: `src/pretalx/person/domain/user.py` (dòng 105–131)
- Test File: `kiemthu_tests/Integration_v2/don_vi/bo_test_c2/test_IU_027_shred_user.py`
- CFG: [cfg.txt](./cfg.txt) (`N = 8`, `E = 9`, `V(G) = 3`, `C2 = 4/4 (100.0%)`)
- Phủ câu lệnh của hàm: 11/11
- Cấu hình coverage: của pretalx (`pyproject.toml`)
- Số ca kiểm thử thực tế: **2 ca**
- Đường đi được dựng từ các cung coverage.py đo được khi chạy từng test (cùng cách với bước 8.1 của v2), không do người hay AI tự viết.

## 1. Đường đi kiểm thử

| Path | Test Case ID | Đường đi (theo số nút CFG) | Các nhánh C2 phủ |
|---|---|---|---|
| P1 | IU-027-WB-01 | `START → 1 → 2 → EXIT` | L110→L119 (Đúng) |
| P2 | IU-027-WB-02 | `START → 1 → 3 → 4 → 5 → 4 → 6 → EXIT` | L110→L122 (Sai); L125→L128 (lặp); L125→L129 (thoát vòng lặp) |

## 2. Bảng Test Case Hộp trắng (C2)

| Test Case ID | Path | Test Function | Nhánh mục tiêu (thiết kế) | Input | Expected Output (EO) | Nhánh phủ (đo được) | Result |
|---|---|---|---|---|---|---|---|
| IU-027-WB-01 | P1 | `test_c2_p1_blocked` | L110→L119 (Đúng) | shred_user(user có đề xuất) | Ném UserDeletionError | L110→L119 (Đúng) | Pass |
| IU-027-WB-02 | P2 | `test_c2_p2_delete_with_review` | L110→L122 (Sai); L125→L128 (lặp); L125→L129 (thoát vòng lặp) | shred_user(user không ràng buộc, 1 câu trả lời review) | review.delete(skip_log=True); user.delete() | L110→L122 (Sai); L125→L128 (lặp); L125→L129 (thoát vòng lặp) | Pass |
