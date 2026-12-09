# IU-016 · `render_to_mail` — Bộ test Hộp trắng (C2)

- Source File: `src/pretalx/mail/domain/render.py` (dòng 61–102)
- Test File: `kiemthu_tests/Integration_v2/don_vi/bo_test_c2/test_IU_016_render_to_mail.py`
- CFG: [cfg.txt](./cfg.txt) (`N = 5`, `E = 5`, `V(G) = 2`, `C2 = 0/0 (không có nhánh đo được)`)
- Phủ câu lệnh của hàm: 11/11
- Cấu hình coverage: của pretalx (`pyproject.toml`)
- Số ca kiểm thử thực tế: **2 ca**
- Đường đi được dựng từ các cung coverage.py đo được khi chạy từng test (cùng cách với bước 8.1 của v2), không do người hay AI tự viết.

## 1. Đường đi kiểm thử

| Path | Test Case ID | Đường đi (theo số nút CFG) | Các nhánh C2 phủ |
|---|---|---|---|
| P1 | IU-016-WB-01 | `START → 1 → 2 → EXIT` | — (không có nhánh đo được) |
| P2 | IU-016-WB-02 | `START → 1 → 2 → EXIT ; START → 1 → 3 → EXIT` | — (không có nhánh đo được) |

## 2. Bảng Test Case Hộp trắng (C2)

| Test Case ID | Path | Test Function | Nhánh mục tiêu (thiết kế) | Input | Expected Output (EO) | Nhánh phủ (đo được) | Result |
|---|---|---|---|---|---|---|---|
| IU-016-WB-01 | P1 | `test_c2_p1_ok` | Đường render thành công | render_to_mail(subject_template="s", text_template="t") | QueuedMail subject "s", text "t", text_html "B" | — (không có nhánh đo được) | Pass |
| IU-016-WB-02 | P2 | `test_c2_p2_keyerror` | Đường ngoại lệ KeyError | render_to_mail(...), format_map ném KeyError | Ném SendMailException | — (không có nhánh đo được) | Pass |
