# IU-022 · `speaker_by_email` — Bộ test Hộp trắng (C2)

- Source File: `src/pretalx/person/domain/queries/profile.py` (dòng 16–29)
- Test File: `kiemthu_tests/Integration_v2/don_vi/bo_test_c2/test_IU_022_speaker_by_email.py`
- CFG: [cfg.txt](./cfg.txt) (`N = 5`, `E = 5`, `V(G) = 2`, `C2 = 2/2 (100.0%)`)
- Phủ câu lệnh của hàm: 5/5
- Cấu hình coverage: của pretalx (`pyproject.toml`)
- Số ca kiểm thử thực tế: **2 ca**
- Đường đi được dựng từ các cung coverage.py đo được khi chạy từng test (cùng cách với bước 8.1 của v2), không do người hay AI tự viết.

## 1. Đường đi kiểm thử

| Path | Test Case ID | Đường đi (theo số nút CFG) | Các nhánh C2 phủ |
|---|---|---|---|
| P1 | IU-022-WB-01 | `START → 1 → 2 → 3 → EXIT` | L27→L28 (Đúng) |
| P2 | IU-022-WB-02 | `START → 1 → 3 → EXIT` | L27→L29 (Sai) |

## 2. Bảng Test Case Hộp trắng (C2)

| Test Case ID | Path | Test Function | Nhánh mục tiêu (thiết kế) | Input | Expected Output (EO) | Nhánh phủ (đo được) | Result |
|---|---|---|---|---|---|---|---|
| IU-022-WB-01 | P1 | `test_c2_p1_found` | L27→L28 (Đúng) | speaker_by_email(E, "a@x") với 1 hồ sơ khớp | Hồ sơ có event = E | L27→L28 (Đúng) | Pass |
| IU-022-WB-02 | P2 | `test_c2_p2_not_found` | L27→L29 (Sai) | speaker_by_email(E, "a@x") không hồ sơ | None | L27→L29 (Sai) | Pass |
