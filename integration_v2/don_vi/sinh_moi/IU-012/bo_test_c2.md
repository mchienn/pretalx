# IU-012 · `save_draft` — Bộ test Hộp trắng (C2)

- Source File: `src/pretalx/mail/domain/queue.py` (dòng 25–59)
- Test File: `kiemthu_tests/Integration_v2/don_vi/bo_test_c2/test_IU_012_save_draft.py`
- CFG: [cfg.txt](./cfg.txt) (`N = 19`, `E = 26`, `V(G) = 9`, `C2 = 16/16 (100.0%)`)
- Phủ câu lệnh của hàm: 19/19
- Cấu hình coverage: của pretalx (`pyproject.toml`)
- Số ca kiểm thử thực tế: **3 ca**
- Đường đi được dựng từ các cung coverage.py đo được khi chạy từng test (cùng cách với bước 8.1 của v2), không do người hay AI tự viết.

## 1. Đường đi kiểm thử

| Path | Test Case ID | Đường đi (theo số nút CFG) | Các nhánh C2 phủ |
|---|---|---|---|
| P1 | IU-012-WB-01 | `START → 1 → 7 → 9 → 10 → EXIT` | L31→L44 (Sai); L44→L46 (Sai); L46→L47 (Đúng) |
| P2 | IU-012-WB-02 | `START → 1 → 2 → 3 → 4 → 3 → 6 → 7 → 9 → 11 → 12 → 13 → 14 → 15 → 16 → 17 → EXIT ; START → 1 → 2 → 3 → 4 → 5 → 3 → 6 → 7 → 9 → 11 → 12 → 13 → 14 → 15 → 16 → 17 → EXIT` | L31→L32 (Đúng); L33→L34 (lặp); L33→L43 (thoát vòng lặp); L34→L33 (Sai); L34→L35 (Đúng); L44→L46 (Sai); L46→L48 (Sai); L48→L49 (Đúng); L55→L56 (Đúng); L57→L58 (Đúng) |
| P3 | IU-012-WB-03 | `START → 1 → 7 → 8 → 9 → 11 → 13 → 15 → 17 → EXIT` | L31→L44 (Sai); L44→L45 (Đúng); L46→L48 (Sai); L48→L54 (Sai); L55→L57 (Sai); L57→L59 (Sai) |

## 2. Bảng Test Case Hộp trắng (C2)

| Test Case ID | Path | Test Function | Nhánh mục tiêu (thiết kế) | Input | Expected Output (EO) | Nhánh phủ (đo được) | Result |
|---|---|---|---|---|---|---|---|
| IU-012-WB-01 | P1 | `test_c2_p1_no_recipients` | L31→L44 (Sai); L44→L46 (Sai); L46→L47 (Đúng) | save_draft(mail(to="")) | None; không lưu | L31→L44 (Sai); L44→L46 (Sai); L46→L47 (Đúng) | Pass |
| IU-012-WB-02 | P2 | `test_c2_p2_speakers_mixed_attachments_submissions` | L31→L32 (Đúng); L33→L34 (lặp); L34→L35 (Đúng); L34→L33 (Sai); L33→L43 (thoát vòng lặp); L44→L46 (Sai); L46→L48 (Sai); L48→L49 (Đúng); L55→L56 (Đúng); L57→L58 (Đúng) | save_draft(mail(to=""), to_speakers=[sp(""), sp("a@x")], submissions=["S1"], attachments=["f"]) | Trả mail; to_speakers.add(sp_a); submissions.add("S1"); attachments ["f"] | L31→L32 (Đúng); L33→L34 (lặp); L33→L43 (thoát vòng lặp); L34→L33 (Sai); L34→L35 (Đúng); L44→L46 (Sai); L46→L48 (Sai); L48→L49 (Đúng); L55→L56 (Đúng); L57→L58 (Đúng) | Pass |
| IU-012-WB-03 | P3 | `test_c2_p3_to_only` | L31→L44 (Sai); L44→L45 (Đúng); L46→L48 (Sai); L48→L54 (Sai); L55→L57 (Sai); L57→L59 (Sai) | save_draft(mail, to="b@x") | Trả mail; mail.to = "b@x"; không add speaker/submission | L31→L44 (Sai); L44→L45 (Đúng); L46→L48 (Sai); L48→L54 (Sai); L55→L57 (Sai); L57→L59 (Sai) | Pass |
