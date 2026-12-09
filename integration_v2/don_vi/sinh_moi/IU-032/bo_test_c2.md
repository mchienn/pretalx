# IU-032 · `count_missing_answers` — Bộ test Hộp trắng (C2)

- Source File: `src/pretalx/submission/domain/queries/question.py` (dòng 185–208)
- Test File: `kiemthu_tests/Integration_v2/don_vi/bo_test_c2/test_IU_032_count_missing_answers.py`
- CFG: [cfg.txt](./cfg.txt) (`N = 9`, `E = 11`, `V(G) = 4`, `C2 = 6/6 (100.0%)`)
- Phủ câu lệnh của hàm: 13/13
- Cấu hình coverage: của pretalx (`pyproject.toml`)
- Số ca kiểm thử thực tế: **3 ca**
- Đường đi được dựng từ các cung coverage.py đo được khi chạy từng test (cùng cách với bước 8.1 của v2), không do người hay AI tự viết.

## 1. Đường đi kiểm thử

| Path | Test Case ID | Đường đi (theo số nút CFG) | Các nhánh C2 phủ |
|---|---|---|---|
| P1 | IU-032-WB-01 | `START → 1 → 2 → 3 → 4 → EXIT` | L195→L196 (Đúng); L200→L201 (Đúng) |
| P2 | IU-032-WB-02 | `START → 1 → 3 → 5 → 6 → EXIT` | L195→L199 (Sai); L200→L203 (Sai); L203→L204 (Đúng) |
| P3 | IU-032-WB-03 | `START → 1 → 3 → 5 → 7 → EXIT` | L195→L199 (Sai); L200→L203 (Sai); L203→L208 (Sai) |

## 2. Bảng Test Case Hộp trắng (C2)

| Test Case ID | Path | Test Function | Nhánh mục tiêu (thiết kế) | Input | Expected Output (EO) | Nhánh phủ (đo được) | Result |
|---|---|---|---|---|---|---|---|
| IU-032-WB-01 | P1 | `test_c2_p1_submission_with_filter` | L195→L196 (Đúng); L200→L201 (Đúng) | count_missing_answers(q(SUBMISSION, 1 trả lời), filter_talks=QS(3)) | 2 | L195→L196 (Đúng); L200→L201 (Đúng) | Pass |
| IU-032-WB-02 | P2 | `test_c2_p2_speaker_no_filter` | L195→L199 (Sai); L200→L203 (Sai); L203→L204 (Đúng) | count_missing_answers(q(SPEAKER, 1 trả lời)), submitters → 6 | 5 | L195→L199 (Sai); L200→L203 (Sai); L203→L204 (Đúng) | Pass |
| IU-032-WB-03 | P3 | `test_c2_p3_reviewer` | L195→L199 (Sai); L200→L203 (Sai); L203→L208 (Sai) | count_missing_answers(q(REVIEWER)) | 0 | L195→L199 (Sai); L200→L203 (Sai); L203→L208 (Sai) | Pass |
