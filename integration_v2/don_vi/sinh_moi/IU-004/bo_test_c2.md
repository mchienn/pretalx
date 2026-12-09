# IU-004 · `render_markdown_abslinks` — Bộ test Hộp trắng (C2)

- Source File: `src/pretalx/common/templatetags/rich_text.py` (dòng 352–355)
- Test File: `kiemthu_tests/Integration_v2/don_vi/bo_test_c2/test_IU_004_render_markdown_abslinks.py`
- CFG: [cfg.txt](./cfg.txt) (`N = 3`, `E = 2`, `V(G) = 1`, `C2 = 0/0 (không có nhánh đo được)`)
- Phủ câu lệnh của hàm: 1/1
- Cấu hình coverage: của pretalx (`pyproject.toml`)
- Số ca kiểm thử thực tế: **1 ca**
- Đường đi được dựng từ các cung coverage.py đo được khi chạy từng test (cùng cách với bước 8.1 của v2), không do người hay AI tự viết.

## 1. Đường đi kiểm thử

| Path | Test Case ID | Đường đi (theo số nút CFG) | Các nhánh C2 phủ |
|---|---|---|---|
| P1 | IU-004-WB-01 | `START → 1 → EXIT` | — (không có nhánh đo được) |

## 2. Bảng Test Case Hộp trắng (C2)

| Test Case ID | Path | Test Function | Nhánh mục tiêu (thiết kế) | Input | Expected Output (EO) | Nhánh phủ (đo được) | Result |
|---|---|---|---|---|---|---|---|
| IU-004-WB-01 | P1 | `test_c2_p1_single_path` | Đường duy nhất | render_markdown_abslinks("[a](https://x.org)") | href="https://x.org" | — (không có nhánh đo được) | Pass |
