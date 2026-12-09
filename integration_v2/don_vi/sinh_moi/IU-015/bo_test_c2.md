# IU-015 · `delivery_html_body` — Bộ test Hộp trắng (C2)

- Source File: `src/pretalx/mail/domain/render.py` (dòng 151–172)
- Test File: `kiemthu_tests/Integration_v2/don_vi/bo_test_c2/test_IU_015_delivery_html_body.py`
- CFG: [cfg.txt](./cfg.txt) (`N = 5`, `E = 5`, `V(G) = 2`, `C2 = 0/0 (không có nhánh đo được)`)
- Phủ câu lệnh của hàm: 2/2
- Cấu hình coverage: của pretalx (`pyproject.toml`)
- Số ca kiểm thử thực tế: **2 ca**
- Đường đi được dựng từ các cung coverage.py đo được khi chạy từng test (cùng cách với bước 8.1 của v2), không do người hay AI tự viết.

## 1. Đường đi kiểm thử

| Path | Test Case ID | Đường đi (theo số nút CFG) | Các nhánh C2 phủ |
|---|---|---|---|
| P1 | IU-015-WB-01 | `START → 1 → 2 → EXIT` | — (không có nhánh đo được) |
| P2 | IU-015-WB-02 | `START → 1 → 3 → EXIT` | — (không có nhánh đo được) |

## 2. Bảng Test Case Hộp trắng (C2)

| Test Case ID | Path | Test Function | Nhánh mục tiêu (thiết kế) | Input | Expected Output (EO) | Nhánh phủ (đo được) | Result |
|---|---|---|---|---|---|---|---|
| IU-015-WB-01 | P1 | `test_c2_p1_prerendered` | Đường text_html có sẵn (dòng bị loại khỏi đo) | delivery_html_body(mail(text_html="<p>x</p>")) | "<p>x</p>" | — (không có nhánh đo được) | Pass |
| IU-015-WB-02 | P2 | `test_c2_p2_fallback` | Đường dự phòng | delivery_html_body(mail(text_html=None, text="t")) | "MD" (render_markdown_abslinks) | — (không có nhánh đo được) | Pass |
