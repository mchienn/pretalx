# IU-025 · `deactivate_user` — Bộ test Hộp trắng (C2)

- Source File: `src/pretalx/person/domain/user.py` (dòng 50–101)
- Test File: `kiemthu_tests/Integration_v2/don_vi/bo_test_c2/test_IU_025_deactivate_user.py`
- CFG: [cfg.txt](./cfg.txt) (`N = 11`, `E = 13`, `V(G) = 4`, `C2 = 6/6 (100.0%)`)
- Phủ câu lệnh của hàm: 25/25
- Cấu hình coverage: của pretalx (`pyproject.toml`)
- Số ca kiểm thử thực tế: **2 ca**
- Đường đi được dựng từ các cung coverage.py đo được khi chạy từng test (cùng cách với bước 8.1 của v2), không do người hay AI tự viết.

## 1. Đường đi kiểm thử

| Path | Test Case ID | Đường đi (theo số nút CFG) | Các nhánh C2 phủ |
|---|---|---|---|
| P1 | IU-025-WB-01 | `START → 1 → 2 → 4 → 5 → 7 → 9 → EXIT` | L55→L57 (Sai); L90→L99 (thoát vòng lặp); L99→L101 (thoát vòng lặp) |
| P2 | IU-025-WB-02 | `START → 1 → 2 → 3 → 2 → 4 → 5 → 6 → 5 → 7 → 8 → 7 → 9 → EXIT` | L55→L56 (Đúng); L55→L57 (Sai); L90→L98 (lặp); L90→L99 (thoát vòng lặp); L99→L100 (lặp); L99→L101 (thoát vòng lặp) |

## 2. Bảng Test Case Hộp trắng (C2)

| Test Case ID | Path | Test Function | Nhánh mục tiêu (thiết kế) | Input | Expected Output (EO) | Nhánh phủ (đo được) | Result |
|---|---|---|---|---|---|---|---|
| IU-025-WB-01 | P1 | `test_c2_p1_no_loops` | L55→L57 (Sai); L90→L99 (thoát vòng lặp); L99→L101 (thoát vòng lặp) | deactivate_user(user không đội), không trùng email, không câu trả lời | Lưu; phát tín hiệu 1 lần | L55→L57 (Sai); L90→L99 (thoát vòng lặp); L99→L101 (thoát vòng lặp) | Pass |
| IU-025-WB-02 | P2 | `test_c2_p2_all_loops` | L55→L56 (Đúng); L55→L57 (Sai); L90→L98 (lặp); L90→L99 (thoát vòng lặp); L99→L100 (lặp); L99→L101 (thoát vòng lặp) | deactivate_user(user 1 đội), email trùng 1 lần, 1 câu trả lời | Câu trả lời bị xoá; gỡ khỏi đội | L55→L56 (Đúng); L55→L57 (Sai); L90→L98 (lặp); L90→L99 (thoát vòng lặp); L99→L100 (lặp); L99→L101 (thoát vòng lặp) | Pass |
