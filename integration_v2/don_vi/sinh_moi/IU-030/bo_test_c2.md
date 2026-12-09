# IU-030 · `redeem_access_code` — Bộ test Hộp trắng (C2)

- Source File: `src/pretalx/submission/domain/access_code.py` (dòng 24–36)
- Test File: `kiemthu_tests/Integration_v2/don_vi/bo_test_c2/test_IU_030_redeem_access_code.py`
- CFG: [cfg.txt](./cfg.txt) (`N = 5`, `E = 5`, `V(G) = 2`, `C2 = 2/2 (100.0%)`)
- Phủ câu lệnh của hàm: 5/5
- Cấu hình coverage: của pretalx (`pyproject.toml`)
- Số ca kiểm thử thực tế: **2 ca**
- Đường đi được dựng từ các cung coverage.py đo được khi chạy từng test (cùng cách với bước 8.1 của v2), không do người hay AI tự viết.

## 1. Đường đi kiểm thử

| Path | Test Case ID | Đường đi (theo số nút CFG) | Các nhánh C2 phủ |
|---|---|---|---|
| P1 | IU-030-WB-01 | `START → 1 → 2 → EXIT` | L31→L32 (Đúng) |
| P2 | IU-030-WB-02 | `START → 1 → 3 → EXIT` | L31→L33 (Sai) |

## 2. Bảng Test Case Hộp trắng (C2)

| Test Case ID | Path | Test Function | Nhánh mục tiêu (thiết kế) | Input | Expected Output (EO) | Nhánh phủ (đo được) | Result |
|---|---|---|---|---|---|---|---|
| IU-030-WB-01 | P1 | `test_c2_p1_invalid` | L31→L32 (Đúng) | redeem_access_code(code), bản ghi khoá None | Ném SubmissionError | L31→L32 (Đúng) | Pass |
| IU-030-WB-02 | P2 | `test_c2_p2_valid` | L31→L33 (Sai) | redeem_access_code(code), bản ghi còn lượt | update 1 lần; refresh_from_db(fields=["redeemed"]) | L31→L33 (Sai) | Pass |
