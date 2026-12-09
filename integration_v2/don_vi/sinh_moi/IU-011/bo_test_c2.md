# IU-011 · `get_mail_context` — Bộ test Hộp trắng (C2)

- Source File: `src/pretalx/mail/domain/context.py` (dòng 85–121)
- Test File: `kiemthu_tests/Integration_v2/don_vi/bo_test_c2/test_IU_011_get_mail_context.py`
- CFG: [cfg.txt](./cfg.txt) (`N = 18`, `E = 25`, `V(G) = 9`, `C2 = 14/14 (100.0%)`)
- Phủ câu lệnh của hàm: 21/21
- Cấu hình coverage: của pretalx (`pyproject.toml`)
- Số ca kiểm thử thực tế: **3 ca**
- Đường đi được dựng từ các cung coverage.py đo được khi chạy từng test (cùng cách với bước 8.1 của v2), không do người hay AI tự viết.

## 1. Đường đi kiểm thử

| Path | Test Case ID | Đường đi (theo số nút CFG) | Các nhánh C2 phủ |
|---|---|---|---|
| P1 | IU-011-WB-01 | `START → 1 → 3 → 6 → 7 → 14 → 16 → EXIT` | L102→L106 (Sai); L109→L119 (thoát vòng lặp); L119→L121 (Sai) |
| P2 | IU-011-WB-02 | `START → 1 → 2 → 3 → 4 → 5 → 6 → 7 → 8 → 9 → 7 → 14 → 15 → 16 → EXIT ; START → 1 → 2 → 3 → 4 → 5 → 6 → 7 → 8 → 9 → 10 → 9 → 7 → 14 → 15 → 16 → EXIT ; START → 1 → 2 → 3 → 4 → 5 → 6 → 7 → 8 → 9 → 10 → 11 → 12 → 9 → 7 → 14 → 15 → 16 → EXIT ; START → 1 → 2 → 3 → 4 → 5 → 6 → 7 → 8 → 9 → 10 → 11 → 13 → 9 → 7 → 14 → 15 → 16 → EXIT` | L102→L103 (Đúng); L104→L105 (Đúng); L109→L110 (lặp); L109→L119 (thoát vòng lặp); L113→L109 (thoát vòng lặp); L113→L114 (lặp); L114→L113 (Sai); L114→L115 (Đúng); L115→L116 (Đúng); L115→L118 (Sai); L119→L120 (Đúng) |
| P3 | IU-011-WB-03 | `START → 1 → 3 → 4 → 6 → 7 → 14 → 16 → EXIT` | L102→L103 (Đúng); L104→L106 (Sai); L109→L119 (thoát vòng lặp); L119→L121 (Sai) |

## 2. Bảng Test Case Hộp trắng (C2)

| Test Case ID | Path | Test Function | Nhánh mục tiêu (thiết kế) | Input | Expected Output (EO) | Nhánh phủ (đo được) | Result |
|---|---|---|---|---|---|---|---|
| IU-011-WB-01 | P1 | `test_c2_p1_no_submission_no_responses` | L102→L106 (Sai); L109→L119 (thoát vòng lặp); L119→L121 (Sai) | get_mail_context(event=E), tín hiệu → [] | placeholders = {}, context_args = {"event": E} | L102→L106 (Sai); L109→L119 (thoát vòng lặp); L119→L121 (Sai) | Pass |
| IU-011-WB-02 | P2 | `test_c2_p2_full` | L102→L103 (Đúng); L104→L105 (Đúng); L109→L110 (lặp); L113→L114 (lặp); L114→L115 (Đúng); L115→L116 (Đúng); L115→L118 (Sai); L114→L113 (Sai); L113→L109 (thoát vòng lặp); L119→L120 (Đúng) | get_mail_context(safe_extra_context={"k": mark_safe("v")}, event=E, submission=S(slot đủ), user=U); recipient_account → None; tín hiệu → [(r, [login(account, user), name(event), need_x(x)])] | values {"login": "", "k": "v"}; placeholders gồm "name"; context_args có "slot" | L102→L103 (Đúng); L104→L105 (Đúng); L109→L110 (lặp); L109→L119 (thoát vòng lặp); L113→L109 (thoát vòng lặp); L113→L114 (lặp); L114→L113 (Sai); L114→L115 (Đúng); L115→L116 (Đúng); L115→L118 (Sai); L119→L120 (Đúng) | Pass |
| IU-011-WB-03 | P3 | `test_c2_p3_slot_incomplete` | L102→L103 (Đúng); L104→L106 (Sai) | get_mail_context(event=E, submission=S(slot None)) | context_args không có "slot" | L102→L103 (Đúng); L104→L106 (Sai); L109→L119 (thoát vòng lặp); L119→L121 (Sai) | Pass |
