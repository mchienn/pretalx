# IU-008 · `build_login_redirect_url` — Bộ test Hộp trắng (C2)

- Source File: `src/pretalx/common/views/redirect.py` (dòng 76–89)
- Test File: `kiemthu_tests/Integration_v2/don_vi/bo_test_c2/test_IU_008_build_login_redirect_url.py`
- CFG: [cfg.txt](./cfg.txt) (`N = 10`, `E = 12`, `V(G) = 4`, `C2 = 6/6 (100.0%)`)
- Phủ câu lệnh của hàm: 10/10
- Cấu hình coverage: của pretalx (`pyproject.toml`)
- Số ca kiểm thử thực tế: **2 ca**
- Đường đi được dựng từ các cung coverage.py đo được khi chạy từng test (cùng cách với bước 8.1 của v2), không do người hay AI tự viết.

## 1. Đường đi kiểm thử

| Path | Test Case ID | Đường đi (theo số nút CFG) | Các nhánh C2 phủ |
|---|---|---|---|
| P1 | IU-008-WB-01 | `START → 1 → 2 → 4 → 6 → 8 → EXIT` | L79→L80 (Đúng); L84→L86 (Sai); L87→L89 (Sai) |
| P2 | IU-008-WB-02 | `START → 1 → 3 → 4 → 5 → 6 → 7 → 8 → EXIT` | L79→L82 (Sai); L84→L85 (Đúng); L87→L88 (Đúng) |

## 2. Bảng Test Case Hộp trắng (C2)

| Test Case ID | Path | Test Function | Nhánh mục tiêu (thiết kế) | Input | Expected Output (EO) | Nhánh phủ (đo được) | Result |
|---|---|---|---|---|---|---|---|
| IU-008-WB-01 | P1 | `test_c2_p1_no_event_no_extras` | L79→L80 (Đúng); L84→L86 (Sai); L87→L89 (Sai) | build_login_redirect_url(None, "/p/") | "/orga/login/?next=/p/" | L79→L80 (Đúng); L84→L86 (Sai); L87→L89 (Sai) | Pass |
| IU-008-WB-02 | P2 | `test_c2_p2_event_fragment_extra` | L79→L82 (Sai); L84→L85 (Đúng); L87→L88 (Đúng) | build_login_redirect_url(event, "/p/", fragment="f", orga=True, absolute=True, extra_params="a=1") | "https://h/orga/e/login/?next=/p/%23f&a=1" | L79→L82 (Sai); L84→L85 (Đúng); L87→L88 (Đúng) | Pass |
