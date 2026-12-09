# IU-019 · `mail_backend_for_event` — Bộ test Hộp trắng (C2)

- Source File: `src/pretalx/mail/domain/smtp.py` (dòng 39–57)
- Test File: `kiemthu_tests/Integration_v2/don_vi/bo_test_c2/test_IU_019_mail_backend_for_event.py`
- CFG: [cfg.txt](./cfg.txt) (`N = 5`, `E = 5`, `V(G) = 2`, `C2 = 2/2 (100.0%)`)
- Phủ câu lệnh của hàm: 3/3
- Cấu hình coverage: của pretalx (`pyproject.toml`)
- Số ca kiểm thử thực tế: **2 ca**
- Đường đi được dựng từ các cung coverage.py đo được khi chạy từng test (cùng cách với bước 8.1 của v2), không do người hay AI tự viết.

## 1. Đường đi kiểm thử

| Path | Test Case ID | Đường đi (theo số nút CFG) | Các nhánh C2 phủ |
|---|---|---|---|
| P1 | IU-019-WB-01 | `START → 1 → 2 → EXIT` | L46→L47 (Đúng) |
| P2 | IU-019-WB-02 | `START → 1 → 3 → EXIT` | L46→L57 (Sai) |

## 2. Bảng Test Case Hộp trắng (C2)

| Test Case ID | Path | Test Function | Nhánh mục tiêu (thiết kế) | Input | Expected Output (EO) | Nhánh phủ (đo được) | Result |
|---|---|---|---|---|---|---|---|
| IU-019-WB-01 | P1 | `test_c2_p1_custom` | L46→L47 (Đúng) | mail_backend_for_event(event(smtp_use_custom=True)) | CustomSMTPBackend(timeout=600, host="h", …) | L46→L47 (Đúng) | Pass |
| IU-019-WB-02 | P2 | `test_c2_p2_default` | L46→L57 (Sai) | mail_backend_for_event(event(smtp_use_custom=False)) | mailers.default | L46→L57 (Sai) | Pass |
