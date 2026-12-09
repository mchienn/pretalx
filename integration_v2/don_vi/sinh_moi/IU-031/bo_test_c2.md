# IU-031 · `send_access_code` — Bộ test Hộp trắng (C2)

- Source File: `src/pretalx/submission/domain/access_code.py` (dòng 56–79)
- Test File: `kiemthu_tests/Integration_v2/don_vi/bo_test_c2/test_IU_031_send_access_code.py`
- CFG: [cfg.txt](./cfg.txt) (`N = 5`, `E = 5`, `V(G) = 2`, `C2 = 2/2 (100.0%)`)
- Phủ câu lệnh của hàm: 9/9
- Cấu hình coverage: của pretalx (`pyproject.toml`)
- Số ca kiểm thử thực tế: **2 ca**
- Đường đi được dựng từ các cung coverage.py đo được khi chạy từng test (cùng cách với bước 8.1 của v2), không do người hay AI tự viết.

## 1. Đường đi kiểm thử

| Path | Test Case ID | Đường đi (theo số nút CFG) | Các nhánh C2 phủ |
|---|---|---|---|
| P1 | IU-031-WB-01 | `START → 1 → 2 → EXIT` | L74→L75 (Đúng) |
| P2 | IU-031-WB-02 | `START → 1 → 3 → EXIT` | L74→L76 (Sai) |

## 2. Bảng Test Case Hộp trắng (C2)

| Test Case ID | Path | Test Function | Nhánh mục tiêu (thiết kế) | Input | Expected Output (EO) | Nhánh phủ (đo được) | Result |
|---|---|---|---|---|---|---|---|
| IU-031-WB-01 | P1 | `test_c2_p1_still_draft` | L74→L75 (Đúng) | send_access_code(...), mail vẫn DRAFT | False | L74→L75 (Đúng) | Pass |
| IU-031-WB-02 | P2 | `test_c2_p2_sent` | L74→L76 (Sai) | send_access_code(...), mail chuyển SENT | True; ghi nhật ký | L74→L76 (Sai) | Pass |
