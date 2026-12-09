# Kiểm thử Hộp đen — IU-005 (`format_map`)

- **File nguồn:** `src/pretalx/common/text/formatting.py` (dòng 155–172)
- **File test:** `kiemthu_tests/Integration_v2/don_vi/bo_test_hop_den/test_IU_005_format_map.py`
- **Đặc tả:** [dac_ta.md](./dac_ta.md) · **Prompt:** [prompt_hop_den.md](./prompt_hop_den.md)
- **Cách sinh tài liệu:** bảng ở mục 1–3 được `tools/integration_v2/build_don_vi_reports.py` dựng từ docstring của từng hàm test (Kỹ thuật | Biến / Vùng | Precondition | Input | EO); cột RO và Result lấy từ `minh_chung/junit_hop_den.xml`. Vì vậy tài liệu và mã test luôn khớp 1–1.

## 0. Biến đầu vào và giá trị bình thường (từ docstring đầu tệp test)

IU-005 (format_map) — Bộ test Hộp đen.

Biến đầu vào: template (str / FormattedString / không phải str), context (dict / SafeFormatter),
raise_on_missing (bool), mode (MODE_PLAIN / MODE_HTML), formatter (lớp). Không biến nào có biên
số → chỉ phân hoạch. nom: template "Chào {name}", context {"name": "An"}, raise_on_missing=True,
mode=MODE_PLAIN, formatter=SafeFormatter.
Docstring mỗi test: Kỹ thuật | Biến / Vùng | Precondition | Input | EO

## 1. Phân tích giá trị biên (Biên mạnh & cận biên)

Không có biến mang biên số (chỉ bool, enum, đối tượng hoặc chuỗi tự do) – chỉ phân hoạch.

## 2. Phân tích phân hoạch tương đương (Phân hoạch yếu)

| Biến đầu vào | Lớp tương đương đã chọn (P = hợp lệ, I = không hợp lệ) |
|---|---|
| All-nom | template str, context dict (P1) |
| template | I1 (FormattedString); P2 (không phải str, số 5) |
| context | P3 (SafeFormatter) |
| formatter | I2 (khác SafeFormatter khi context là SafeFormatter) |
| raise_on_missing | P4 (True, thiếu placeholder); P5 (False, thiếu placeholder) |
| mode | P6 (MODE_HTML, giá trị có thẻ); P7 (MODE_PLAIN, giá trị có thẻ) |

## 3. Bảng Test Case Hộp đen (9 ca chạy, 9 Pass, 0 Fail)

| Test Case ID | Kỹ thuật | Biến / Vùng / Biên | Precondition | Input | EO | RO (Actual Output) | Result |
|---|---|---|---|---|---|---|---|
| `IU-005-BB-01` | Phân hoạch | All-nom: template str, context dict (P1) | Không | format_map("Chào {name}", {"name": "An"}) | FormattedString "Chào An" | Đúng như kết quả mong đợi | **Pass** |
| `IU-005-BB-02` | Phân hoạch | template: I1 (FormattedString) | Không | format_map(FormattedString("Chào {name}"), {"name": "An"}) | Ném SuspiciousOperation | Đúng như kết quả mong đợi | **Pass** |
| `IU-005-BB-03` | Phân hoạch | template: P2 (không phải str, số 5) | Không | format_map(5, {}) | FormattedString "5" | Đúng như kết quả mong đợi | **Pass** |
| `IU-005-BB-04` | Phân hoạch | context: P3 (SafeFormatter) | Không | format_map("Chào {name}", SafeFormatter({"name": "An"})) | FormattedString "Chào An" | Đúng như kết quả mong đợi | **Pass** |
| `IU-005-BB-05` | Phân hoạch | formatter: I2 (khác SafeFormatter khi context là SafeFormatter) | context = SafeFormatter | format_map("x", SafeFormatter({}), formatter=Sub) | Ném TypeError | Đúng như kết quả mong đợi | **Pass** |
| `IU-005-BB-06` | Phân hoạch | raise_on_missing: P4 (True, thiếu placeholder) | Không | format_map("Chào {ten}", {}) | Ném KeyError | Đúng như kết quả mong đợi | **Pass** |
| `IU-005-BB-07` | Phân hoạch | raise_on_missing: P5 (False, thiếu placeholder) | Không | format_map("Chào {ten}", {}, raise_on_missing=False) | Không ném lỗi, trả FormattedString | Đúng như kết quả mong đợi | **Pass** |
| `IU-005-BB-08` | Phân hoạch | mode: P6 (MODE_HTML, giá trị có thẻ) | Không | format_map("{x}", {"x": "<b>"}, mode=MODE_HTML) | "&lt;b&gt;" (giá trị được escape) | Đúng như kết quả mong đợi | **Pass** |
| `IU-005-BB-09` | Phân hoạch | mode: P7 (MODE_PLAIN, giá trị có thẻ) | Không | format_map("{x}", {"x": "<b>"}, mode=MODE_PLAIN) | "<b>" (giữ nguyên) | Đúng như kết quả mong đợi | **Pass** |
