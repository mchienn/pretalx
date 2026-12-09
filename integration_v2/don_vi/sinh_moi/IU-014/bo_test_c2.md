# IU-014 · `delivery_html` — Bộ test Hộp trắng (C2)

- Source File: `src/pretalx/mail/domain/render.py` (dòng 175–195)
- Test File: `kiemthu_tests/Integration_v2/don_vi/bo_test_c2/test_IU_014_delivery_html.py`
- CFG: [cfg.txt](./cfg.txt) (`N = 6`, `E = 7`, `V(G) = 3`, `C2 = 4/4 (100.0%)`)
- Phủ câu lệnh của hàm: 8/8
- Cấu hình coverage: của pretalx (`pyproject.toml`)
- Số ca kiểm thử thực tế: **3 ca**
- Đường đi được dựng từ các cung coverage.py đo được khi chạy từng test (cùng cách với bước 8.1 của v2), không do người hay AI tự viết.

## 1. Đường đi kiểm thử

| Path | Test Case ID | Đường đi (theo số nút CFG) | Các nhánh C2 phủ |
|---|---|---|---|
| P1 | IU-014-WB-01 | `START → 1 → 4 → EXIT` | L181→L185 (Sai) |
| P2 | IU-014-WB-02 | `START → 1 → 2 → 3 → 4 → EXIT` | L181→L182 (Đúng); L183→L184 (Đúng) |
| P3 | IU-014-WB-03 | `START → 1 → 2 → 4 → EXIT` | L181→L182 (Đúng); L183→L185 (Sai) |

## 2. Bảng Test Case Hộp trắng (C2)

| Test Case ID | Path | Test Function | Nhánh mục tiêu (thiết kế) | Input | Expected Output (EO) | Nhánh phủ (đo được) | Result |
|---|---|---|---|---|---|---|---|
| IU-014-WB-01 | P1 | `test_c2_p1_no_event` | L181→L185 (Sai) | delivery_html(mail(event=None, locale="en")) | "H"; signature None | L181→L185 (Sai) | Pass |
| IU-014-WB-02 | P2 | `test_c2_p2_event_sig_prefix` | L181→L182 (Đúng); L183→L184 (Đúng) | delivery_html(mail(event chữ ký "-- Ký tên")) | signature "Ký tên" | L181→L182 (Đúng); L183→L184 (Đúng) | Pass |
| IU-014-WB-03 | P3 | `test_c2_p3_event_sig_plain` | L181→L182 (Đúng); L183→L185 (Sai) | delivery_html(mail(event chữ ký "Ký tên")) | signature "Ký tên" | L181→L182 (Đúng); L183→L185 (Sai) | Pass |
