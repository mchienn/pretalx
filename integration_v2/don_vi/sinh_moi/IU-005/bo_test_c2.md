# IU-005 · `format_map` — Bộ test Hộp trắng (C2)

- Source File: `src/pretalx/common/text/formatting.py` (dòng 155–172)
- Test File: `kiemthu_tests/Integration_v2/don_vi/bo_test_c2/test_IU_005_format_map.py`
- CFG: [cfg.txt](./cfg.txt) (`N = 12`, `E = 15`, `V(G) = 5`, `C2 = 8/8 (100.0%)`)
- Phủ câu lệnh của hàm: 10/10
- Cấu hình coverage: của pretalx (`pyproject.toml`)
- Số ca kiểm thử thực tế: **4 ca**
- Đường đi được dựng từ các cung coverage.py đo được khi chạy từng test (cùng cách với bước 8.1 của v2), không do người hay AI tự viết.

## 1. Đường đi kiểm thử

| Path | Test Case ID | Đường đi (theo số nút CFG) | Các nhánh C2 phủ |
|---|---|---|---|
| P1 | IU-005-WB-01 | `START → 1 → 2 → EXIT` | L158→L159 (Đúng) |
| P2 | IU-005-WB-02 | `START → 1 → 3 → 4 → 5 → 9 → 10 → EXIT` | L158→L162 (Sai); L162→L163 (Đúng); L164→L171 (Sai) |
| P3 | IU-005-WB-03 | `START → 1 → 3 → 5 → 6 → 7 → EXIT` | L158→L162 (Sai); L162→L164 (Sai); L164→L165 (Đúng); L165→L166 (Đúng) |
| P4 | IU-005-WB-04 | `START → 1 → 3 → 5 → 6 → 8 → 10 → EXIT` | L158→L162 (Sai); L162→L164 (Sai); L164→L165 (Đúng); L165→L169 (Sai) |

## 2. Bảng Test Case Hộp trắng (C2)

| Test Case ID | Path | Test Function | Nhánh mục tiêu (thiết kế) | Input | Expected Output (EO) | Nhánh phủ (đo được) | Result |
|---|---|---|---|---|---|---|---|
| IU-005-WB-01 | P1 | `test_c2_p1_formatted_string` | L158→L159 (Đúng) | format_map(FormattedString("a"), {}) | Ném SuspiciousOperation | L158→L159 (Đúng) | Pass |
| IU-005-WB-02 | P2 | `test_c2_p2_non_str_mapping` | L158→L162 (Sai); L162→L163 (Đúng); L164→L171 (Sai) | format_map(42, {}) | "42" | L158→L162 (Sai); L162→L163 (Đúng); L164→L171 (Sai) | Pass |
| IU-005-WB-03 | P3 | `test_c2_p3_safeformatter_wrong_formatter` | L162→L164 (Sai); L164→L165 (Đúng); L165→L166 (Đúng) | format_map("x", SafeFormatter({}), formatter=Sub) | Ném TypeError | L158→L162 (Sai); L162→L164 (Sai); L164→L165 (Đúng); L165→L166 (Đúng) | Pass |
| IU-005-WB-04 | P4 | `test_c2_p4_safeformatter_ok` | L164→L165 (Đúng); L165→L169 (Sai) | format_map("{a}", SafeFormatter({"a": "<i>"}), mode=MODE_HTML) | "&lt;i&gt;" | L158→L162 (Sai); L162→L164 (Sai); L164→L165 (Đúng); L165→L169 (Sai) | Pass |
