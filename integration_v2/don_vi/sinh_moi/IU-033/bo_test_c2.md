# IU-033 · `question_scope_speakers` — Bộ test Hộp trắng (C2)

- Source File: `src/pretalx/submission/domain/queries/question.py` (dòng 111–115)
- Test File: `kiemthu_tests/Integration_v2/don_vi/bo_test_c2/test_IU_033_question_scope_speakers.py`
- CFG: [cfg.txt](./cfg.txt) (`N = 5`, `E = 5`, `V(G) = 2`, `C2 = 2/2 (100.0%)`)
- Phủ câu lệnh của hàm: 3/3
- Cấu hình coverage: của pretalx (`pyproject.toml`)
- Số ca kiểm thử thực tế: **2 ca**
- Đường đi được dựng từ các cung coverage.py đo được khi chạy từng test (cùng cách với bước 8.1 của v2), không do người hay AI tự viết.

## 1. Đường đi kiểm thử

| Path | Test Case ID | Đường đi (theo số nút CFG) | Các nhánh C2 phủ |
|---|---|---|---|
| P1 | IU-033-WB-01 | `START → 1 → 2 → EXIT` | L113→L114 (Đúng) |
| P2 | IU-033-WB-02 | `START → 1 → 3 → EXIT` | L113→L115 (Sai) |

## 2. Bảng Test Case Hộp trắng (C2)

| Test Case ID | Path | Test Function | Nhánh mục tiêu (thiết kế) | Input | Expected Output (EO) | Nhánh phủ (đo được) | Result |
|---|---|---|---|---|---|---|---|
| IU-033-WB-01 | P1 | `test_c2_p1_none` | L113→L114 (Đúng) | question_scope_speakers(E) | Kết quả submitters_for_event(E, include_bare=True) | L113→L114 (Đúng) | Pass |
| IU-033-WB-02 | P2 | `test_c2_p2_filtered` | L113→L115 (Sai) | question_scope_speakers(E, ["S"]) | "FILTERED" (đã filter + distinct) | L113→L115 (Sai) | Pass |
