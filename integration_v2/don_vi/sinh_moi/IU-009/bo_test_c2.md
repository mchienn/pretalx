# IU-009 · `get_login_redirect` — Bộ test Hộp trắng (C2)

- Source File: `src/pretalx/common/views/redirect.py` (dòng 92–113)
- Test File: `kiemthu_tests/Integration_v2/don_vi/bo_test_c2/test_IU_009_get_login_redirect.py`
- CFG: [cfg.txt](./cfg.txt) (`N = 7`, `E = 8`, `V(G) = 3`, `C2 = 4/4 (100.0%)`)
- Phủ câu lệnh của hàm: 10/10
- Cấu hình coverage: của pretalx (`pyproject.toml`)
- Số ca kiểm thử thực tế: **2 ca**
- Đường đi được dựng từ các cung coverage.py đo được khi chạy từng test (cùng cách với bước 8.1 của v2), không do người hay AI tự viết.

## 1. Đường đi kiểm thử

| Path | Test Case ID | Đường đi (theo số nút CFG) | Các nhánh C2 phủ |
|---|---|---|---|
| P1 | IU-009-WB-01 | `START → 1 → 2 → 3 → 4 → EXIT` | L100→L103 (Đúng); L111→L112 (Đúng) |
| P2 | IU-009-WB-02 | `START → 1 → 3 → 5 → EXIT` | L100→L104 (Sai); L111→L113 (Sai) |

## 2. Bảng Test Case Hộp trắng (C2)

| Test Case ID | Path | Test Function | Nhánh mục tiêu (thiết kế) | Input | Expected Output (EO) | Nhánh phủ (đo được) | Result |
|---|---|---|---|---|---|---|---|
| IU-009-WB-01 | P1 | `test_c2_p1_htmx_with_current` | L100→L103 (Đúng); L111→L112 (Đúng) | get_login_redirect(GET "/f?x=1") với is_htmx=True, current="/cur/" | htmx_redirect("/login/"); next_url "/cur/", extra_params "" | L100→L103 (Đúng); L111→L112 (Đúng) | Pass |
| IU-009-WB-02 | P2 | `test_c2_p2_not_htmx` | L100→L104 (Sai); L111→L113 (Sai) | get_login_redirect(GET "/f?x=1") với is_htmx=False | HTTP 302 tới "/login/"; next_url "/f", extra_params "x=1" | L100→L104 (Sai); L111→L113 (Sai) | Pass |
