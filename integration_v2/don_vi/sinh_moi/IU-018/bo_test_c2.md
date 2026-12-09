# IU-018 · `deliver_persisted` — Bộ test Hộp trắng (C2)

- Source File: `src/pretalx/mail/domain/smtp.py` (dòng 241–274)
- Test File: `kiemthu_tests/Integration_v2/don_vi/bo_test_c2/test_IU_018_deliver_persisted.py`
- CFG: [cfg.txt](./cfg.txt) (`N = 10`, `E = 12`, `V(G) = 4`, `C2 = 6/6 (100.0%)`)
- Phủ câu lệnh của hàm: 8/8
- Cấu hình coverage: của pretalx (`pyproject.toml`)
- Số ca kiểm thử thực tế: **2 ca**
- Đường đi được dựng từ các cung coverage.py đo được khi chạy từng test (cùng cách với bước 8.1 của v2), không do người hay AI tự viết.

## 1. Đường đi kiểm thử

| Path | Test Case ID | Đường đi (theo số nút CFG) | Các nhánh C2 phủ |
|---|---|---|---|
| P1 | IU-018-WB-01 | `START → 1 → 2 → 6 → 7 → EXIT` | L250→L259 (thoát vòng lặp); L259→L260 (Đúng) |
| P2 | IU-018-WB-02 | `START → 1 → 2 → 3 → 4 → 2 → 6 → 8 → EXIT ; START → 1 → 2 → 3 → 5 → 2 → 6 → 8 → EXIT` | L250→L251 (lặp); L250→L259 (thoát vòng lặp); L251→L252 (Đúng); L251→L254 (Sai); L259→L264 (Sai) |

## 2. Bảng Test Case Hộp trắng (C2)

| Test Case ID | Path | Test Function | Nhánh mục tiêu (thiết kế) | Input | Expected Output (EO) | Nhánh phủ (đo được) | Result |
|---|---|---|---|---|---|---|---|
| IU-018-WB-01 | P1 | `test_c2_p1_no_recipients` | L250→L259 (thoát vòng lặp); L259→L260 (Đúng) | deliver_persisted(mail(to="", không speaker)) | Ném SendMailException | L250→L259 (thoát vòng lặp); L259→L260 (Đúng) | Pass |
| IU-018-WB-02 | P2 | `test_c2_p2_speakers_mixed` | L250→L251 (lặp); L251→L252 (Đúng); L251→L254 (Sai); L250→L259 (thoát vòng lặp); L259→L264 (Sai) | deliver_persisted(mail(to="", speaker có email "s@x", speaker không email)) | deliver_payload to ["s@x"] | L250→L251 (lặp); L250→L259 (thoát vòng lặp); L251→L252 (Đúng); L251→L254 (Sai); L259→L264 (Sai) | Pass |
